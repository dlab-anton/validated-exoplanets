"""Match imaging measurements against the same local field used by the odds."""
import csv
from datetime import date
import math

import companions
import fpp
from field_geometry import apart


def catalogue(record, stars, gaia):
    """Attach errors only for the matching calculation. Leave the job key alone."""
    phot, places = {}, {}
    if record is not None:
        for name in ("tic", "gaia_dr4" if (record/"gaia_dr4_neighbours.csv").exists() else "gaia_dr3"):
            path = record/(name+"_neighbours.csv")
            if not path.is_file():
                continue
            with path.open(newline="") as stream:
                for r in csv.DictReader(line for line in stream if not line.startswith("#")):
                    if name == "tic":
                        phot[r.get("ID")] = r
                    else:
                        places[r.get("source_id")] = r
    result = {}
    for s in stars:
        t = phot.get(s["ID"], {})
        g = places.get(s.get("gaia"), {})
        at = gaia.get(s.get("gaia"), s)
        def error(key, fallback):
            return companions.number(g.get(key) if g else t.get(fallback, s.get(key)))
        result[s["ID"]] = dict(at=at, errors=(error("ra_error","e_RA"),error("dec_error","e_Dec")),
                               phot=t)
    return result


def epoch(a):
    if a.get("date"):
        day = date.fromisoformat(a["date"])
        jan = date(day.year,1,1)
        return day.year+(day-jan)/(date(day.year+1,1,1)-jan)
    return a.get("epoch") or 2016.   # as in the original association, when undated


def place(info, year):
    s = info["at"]
    years = abs(year-s.get("epoch",2000.))
    errors = []
    for e, axis in zip(info["errors"], ("pmra_err","pmdec_err")):
        motion = companions.number(s.get(axis))
        errors.append(None if e is None or (years and motion is None)
                      else math.hypot(e, years*(motion or 0))/1000)
    return fpp.moved(s,year), errors


def band(a):
    name = a["band"].split(":")[0]
    # The ExoFOP Kp imaging filter is K prime.
    if name == "Kp" and a["source"] == "ExoFOP":
        return "K'"
    return {"Kepler":"Kp", "TESS":"T", "Gaia G":"G", "Ks":"K"}.get(name,name)


def contrast(a, host, other, cat):
    col = {"T":"Tmag","G":"GAIAmag","Kp":"Kpmag","J":"Jmag","K":"Kmag","H":"Hmag"}.get(band(a))
    if not col:
        return None, None
    mags, errs = [], []
    for s in (host, other):
        row = cat[s["ID"]]["phot"]
        mag = companions.number(s.get(col, row.get(col)))
        if mag is None:
            return None, None
        mags.append(mag)
        errs.append(companions.number(row.get("e_"+col,s.get("e_"+col))))
    return mags[1]-mags[0], None if None in errs else math.hypot(*errs)


def replacement(group, host, other, cat, light):
    allowed = {"T"} if light == "T" else {"Kp","G"}
    changes = []
    for a in group:
        if band(a) not in allowed or a["dmag_error"] is None or a["source"] in ("zenodo_files","176 catalogue hypothesis"):
            continue
        mag, err = contrast(a,host,other,cat)
        if err is not None and abs(mag-a["dmag"]) > err+a["dmag_error"]:
            changes.append(a)
    if changes:
        best = min(changes,key=lambda a:a["dmag_error"])
        fpp.need(all(abs(a["dmag"]-best["dmag"]) <= a["dmag_error"]+best["dmag_error"] for a in changes),
                 "ambiguous measured contrasts for "+other["ID"])
        return best


def candidates(group, stars, cat):
    ids = {a["gaia"] for a in group if a.get("gaia")}
    named = {s["ID"] for s in stars[1:] if s.get("gaia") in ids}
    if named:
        return named
    host = stars[0]
    exact_phot, phot, precise, near = set(), set(), set(), set()
    for a in group:
        year = epoch(a)
        home, he = place(cat[host["ID"]],year)
        for s in stars[1:]:
            pos, se = place(cat[s["ID"]],year)
            xy = apart(home,pos)
            rho = math.hypot(*xy)
            dist = abs(rho-a["sep_arcsec"]) if a["pa_deg"] is None else math.dist(xy,position(a))
            # Propagate the two astrometric errors and the polar measurement
            # along the residual, allowing the quoted intervals to overlap.
            exact = False
            if None not in he+se and a["sep_error_arcsec"] is not None and (a["pa_deg"] is None or a["pa_error_deg"] is not None):
                if a["pa_deg"] is None:
                    u,v = (x/rho for x in xy) if rho else (1.,0.)
                    im = a["sep_error_arcsec"]
                else:
                    x,y = position(a)
                    u,v = ((xy[0]-x)/dist,(xy[1]-y)/dist) if dist else (1.,0.)
                    im = math.hypot((u*x+v*y)/a["sep_arcsec"]*a["sep_error_arcsec"],
                                    (u*y-v*x)*math.radians(a["pa_error_deg"]))
                exact = dist <= im+math.hypot(u*he[0],v*he[1],u*se[0],v*se[1])
            if not exact and dist >= fpp.SAME_PLACE:
                continue
            dm, err = contrast(a,host,s,cat)
            # Photometry can distinguish two position matches. A single place
            # match may itself be the brightness discrepancy under test.
            agree = dm is not None and a["dmag"] is not None and abs(dm-a["dmag"]) <= (
                fpp.LIKE if None in (err,a["dmag_error"]) else err+a["dmag_error"])
            if a["pa_deg"] is None and not agree:
                continue
            near.add(s["ID"])
            if exact:
                precise.add(s["ID"])
            if agree:
                phot.add(s["ID"])
                if exact:
                    exact_phot.add(s["ID"])
    return exact_phot or (precise | phot) or near


def position(a):
    pa = math.radians(a["pa_deg"])
    return a["sep_arcsec"]*math.sin(pa), a["sep_arcsec"]*math.cos(pa)


def associations(groups, stars, cat):
    options = [candidates(g,stars,cat) for g in groups]
    keys_by_group = {}
    # Older input files sometimes split observations in different bands.
    # Join only unambiguous matches, before testing visibility or dilution.
    for i,g in enumerate(groups):
        if options[i]:
            continue
        matches = [j for j in range(i) if not options[j] and any(
            companions.same(a,b) for a in g for b in groups[j])]
        keys = {keys_by_group[j] for j in matches} if matches else set()
        fpp.need(len(keys) <= 1, f"ambiguous repeat observation for {g[0]['row']}")
        keys_by_group[i] = next(iter(keys),str(-1-i))
    # Distinct detections made in one frame in the same filter cannot
    # borrow one another's counterpart.
    for i,g in enumerate(groups):
        if len(options[i]) > 1:
            for j,h in enumerate(groups):
                if i != j and len(options[j]) == 1 and any(
                        a.get("date") and a["date"] == b.get("date") and a["sha256"] == b["sha256"]
                        and a["band"] == b["band"] and not companions.same(a,b) for a in g for b in h):
                    options[i] -= options[j]
            fpp.need(len(options[i]) == 1, f"ambiguous field match for {g[0]['row']}: {sorted(options[i])}")
    result = {}
    for i,g in enumerate(groups):
        if not options[i]:
            for j,h in enumerate(groups):
                if i == j or keys_by_group[i] == keys_by_group.get(j):
                    continue
                # One list that gives both, in one filter and with brightnesses
                # that differ by more than their errors, saw two stars.
                if any(a["sha256"] == b["sha256"] and a["band"] == b["band"]
                       and None not in (a["dmag"], b["dmag"], a["dmag_error"], b["dmag_error"])
                       and abs(a["dmag"]-b["dmag"]) > a["dmag_error"]+b["dmag_error"] for a in g for b in h):
                    continue
                for a in g:
                    for b in h:
                        ea,eb = a["sep_error_arcsec"],b["sep_error_arcsec"]
                        if None in (ea,eb) or abs(a["sep_arcsec"]-b["sep_arcsec"]) > ea+eb:
                            continue
                        if None not in (a["pa_deg"], b["pa_deg"], a["pa_error_deg"], b["pa_error_deg"]) and companions.delta(a["pa_deg"],b["pa_deg"]) > a["pa_error_deg"]+b["pa_error_deg"]:
                            continue
                        if band(a)==band(b) and None not in (a["dmag_error"],b["dmag_error"]) and abs(a["dmag"]-b["dmag"]) > a["dmag_error"]+b["dmag_error"]:
                            continue
                        fpp.need(False, f"ambiguous listed counterpart at {a['sep_arcsec']} arcsec, PA {a['pa_deg']} vs {b['pa_deg']} deg, possible IDs {sorted(options[j])}")
        key = next(iter(options[i]),keys_by_group.get(i))
        result.setdefault(key,[]).extend(g)
    return result


def comparison(a, host, star, cat):
    """Absolute sky residual and signed field minus paper magnitude residual."""
    year = epoch(a)
    home, _ = place(cat[host["ID"]], year)
    companion, _ = place(cat[star["ID"]], year)
    xy = apart(home, companion)
    residual = (abs(math.hypot(*xy)-a["sep_arcsec"]) if a["pa_deg"] is None
                else math.dist(xy, position(a)))
    consistent = (residual < fpp.SAME_PLACE and
                  (not a.get("gaia") or star.get("gaia") == a["gaia"]) and
                  (not a.get("tic_id") or star["ID"] == a["tic_id"]))
    delta = None
    if a.get("absolute_G") is not None:
        plx = companions.number(cat[host["ID"]]["at"].get("plx"))
        g = companions.number(cat[star["ID"]]["at"].get("g"))
        if plx and plx > 0 and g is not None:
            delta = g + 5*math.log10(plx) - 10 - a["absolute_G"]
        agrees = delta is not None and abs(delta) < fpp.LIKE
    else:
        dm, error = contrast(a, host, star, cat)
        if dm is not None and a["dmag"] is not None:
            delta = dm - a["dmag"]
        limit = fpp.LIKE if None in (error,a["dmag_error"]) else error+a["dmag_error"]
        agrees = delta is not None and abs(delta) <= limit
    return residual, delta, consistent, agrees


def verified(group, host, star, cat):
    """A named identifier alone cannot verify an association."""
    return bool(group) and all(all(comparison(a, host, star, cat)[2:]) for a in group)
