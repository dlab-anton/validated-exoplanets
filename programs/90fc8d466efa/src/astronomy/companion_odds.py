"""Known nearby stars, conditioned on the original TRICERATOPS trials.

Preserve existing weights except for measured passband replacements.
Apply the mission pixel evidence before the velocity update.
"""
import copy
import contextlib
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import tempfile

import companions
import listed_field
import listed_pixels
from listed_field import position
from fpp import need


def contrasts(group, host, kp, tess):
    """Return the published alternatives in order of preference, in magnitudes."""
    for a in group:
        if listed_field.band(a) in ({"T"} if tess else {"G","Kp"}):
            return a["band"], [a["dmag"]]
    for a in group:
        b, m = a["band"], a["dmag"]
        if b in ("LP600", "692") and not tess:
            return b, [m]
    if tess:
        for a in group:
            if a["band"].split(":")[0] in ("I","832","TESS"):
                return "red speckle proxy for T", [a["dmag"]]
        # A narrow Br-gamma contrast is a proxy for K_s, not a T magnitude.
        # Bracket with the extrema of T - Ks on the published dwarf sequence
        # in the strict colour domain of Stassun et al. 2019 equation 1.
        for a in group:
            if a["band"].lower().startswith(("brgamma","kcont","ks:")) and math.isfinite(host["Kmag"]):
                import triceratops.funcs as funcs
                x = funcs.mamajek_column("BpRp")
                color = funcs.mamajek_column("GKs")-.00522555*x**3+.0891337*x**2-.633923*x+.0324473
                valid = [float(y) for w,y in zip(x,color) if -.2<w<3.5 and math.isfinite(y)]
                dm = host["Kmag"]+a["dmag"]-host["Tmag"]
                return "Ks proxy, dwarf colour extrema", [dm+min(valid),dm+max(valid)]
        return None, []
    near_ir = {a["band"]:a["dmag"] for a in group}
    if kp and kp[0] is not None and {"J","K"} <= near_ir.keys():
        j,k = host["Jmag"]+near_ir["J"], host["Kmag"]+near_ir["K"]
        if math.isfinite(j-k):
            x = j-k
            dwarf = .314377+3.85667*x+3.176111*x**2-25.3126*x**3+40.7221*x**4-19.2112*x**5
            giant = .42443603+3.7937617*x-2.3267277*x**2+1.4602553*x**3
            return "Furlan 10 dwarf and giant", sorted([k+dwarf-kp[0],k+giant-kp[0]])
    for a in group:
        if a["band"] == "F146":
            # Skydex Program 1087, authors' two cases. Neither bounds a bluer star.
            return "Roman equal and red", [a["dmag"], a["dmag"]+1.2]
    if kp and kp[0] is not None:
        for a in group:
            if a["band"] in ("i","i'") and 13 < kp[0] < 16 and 13 < kp[0]+a["dmag"]/.947 < 16:
                return "Furlan 9", [a["dmag"]/.947]
        for a in group:
            b = a["band"].rstrip("'s")
            if b not in ("J","K"):
                continue
            x = host[b+"mag"] + a["dmag"]
            if not math.isfinite(x) or x <= 10:
                continue
            # Furlan et al. 2017 §4.3.1 eq. 11. Use the larger quoted
            # single-band uncertainty in both directions, not as a hard bound.
            if b == "J":
                c = (.1918+.08156*x if x > 16.7 else
                     -398.04666+149.08127*x-21.952130*x**2+1.5968619*x**3-.057478947*x**4+.00082033223*x**5)
            else:
                c = (-2.7284+.3311*x if x > 15.4 else
                     -643.05169+246.00603*x-37.136501*x**2+2.7802622*x**3-.10349091*x**4+.0015364343*x**5)
            return "Furlan 11 "+b, [x+c-kp[0]+shift for shift in (-.8,0,.8)]
    return None, []


def resolve(data, main, fpp, record=None, gaia=None):
    stars = main["stars"]
    need(data["version"] == 1 and str(data["tic"]) == str(stars[0]["ID"]), "wrong companions.json target or version")
    pending = []
    for group in data["companions"]:
        need(all(a["source"].casefold() != "exofop" for a in group),
             "rebuild companions.json from published observations only")
        need(group and len({a["gaia"] for a in group if a.get("gaia")}) <= 1,
             "empty or conflicting companion group")
        for a in group:
            need(a["source"] and a["address"] and re.fullmatch("[a-f0-9]{64}",a["sha256"])
                 and a.get("row") is not None and a["band"] and 0<a["sep_arcsec"]<math.inf
                 and (isinstance(a["dmag"],(int,float)) and math.isfinite(a["dmag"]) or
                      (a["band"]=="G" and companions.number(a.get("absolute_G")) is not None))
                 and all(0 < v < math.inf for v in (a.get("stellar_ratio"),a.get("radius_solar"),
                     (a.get("factor") or {}).get("relative_radius")) if v is not None)
                 and (a["pa_deg"] is None or 0<=a["pa_deg"]<=360)
                 and all(a[k] is None or 0<=a[k]<math.inf for k in ("dmag_error","sep_error_arcsec","pa_error_deg")),
                 "invalid companion measurement or provenance")
    cat = listed_field.catalogue(record,stars,gaia or {})
    result = listed_field.associations(data["companions"],stars,cat)
    output = []
    for key, group in result.items():
        match = next((s for s in stars[1:] if s["ID"]==key),None)
        measured = [x for x in group if x["dmag"] is not None]
        how, dm = contrasts(measured, stars[0], data.get("kp"), main["light"]=="T")
        change = match and listed_field.replacement(measured,stars[0],match,cat,main["light"])
        if change:
            how, dm = "measured "+change["band"], [change["dmag"]]
        if not dm and match:
            col = "Tmag" if main["light"]=="T" else "GAIAmag"
            how, dm = "catalogue "+col, [match[col]-stars[0][col]]
        if (not dm or not all(map(math.isfinite,dm))
                or (not match and not any(x["pa_deg"] is not None for x in group))):
            pending.append(group[0]["row"])
            continue
        a = next((a for a in group if a["pa_deg"] is not None),group[0])
        confirmed = bool(match and listed_field.verified(group,stars[0],match,cat))
        output.append(dict(id=key, catalogued=bool(match), verified=confirmed,
                           gaia=match and match.get("gaia"),
                           published=[x["factor"] for x in group if x.get("factor")],
                           stellar_ratios=[x["stellar_ratio"] for x in group if x.get("stellar_ratio")],
                           radii_solar=[x["radius_solar"] for x in group if x.get("radius_solar")],
                           photometry=[dict(row=x["row"], band=x["band"], dmag=x["dmag"]) for x in group],
                           sep_arcsec=a["sep_arcsec"], pa_deg=a["pa_deg"],
                           method=how, contrasts=dm, replace=bool(change), rows=[q["row"] for q in group]))
    return output, pending


def visibility(components, main, gaia, fpp):
    primary = main["stars"][0]
    home = fpp.moved(primary,2000.)
    reached = max((fpp.apart(home,fpp.moved(g,2000.)) for g in gaia.values()),default=0.)
    col = "Tmag" if main["light"]=="T" else "GAIAmag"
    for c in components:
        if c["catalogued"] or c["pa_deg"] is None:
            continue
        faintest = primary[col]+max(c["contrasts"])
        if fpp.should_be_seen(c["sep_arcsec"],faintest,reached):
            c["excluded"] = (f'Gaia has no star at {c["sep_arcsec"]:g} arcsec and PA {c["pa_deg"]:g} degrees '
                             f'within its {reached:.2f} arcsec field, although even the faintest case '
                             f'({main["light"]} = {faintest:.3f}) is brighter than {fpp.SEEN:g}.')
    return [c for c in components if not c.get("excluded")]


def fields(main, d, record, components, fpp):
    """Calculate aperture shares with all added stars present, in the measured masks."""
    import numpy as np
    stars = copy.deepcopy(main["stars"])
    primary = stars[0]
    col = "Tmag" if main["light"]=="T" else "GAIAmag"
    for c in components:
        if c["catalogued"]:
            continue
        dx,dy = position(c) if c["pa_deg"] is not None else (0.,0.)
        other = dict.fromkeys(fpp.TIC,math.nan)
        other.update(ID=c["id"],gaia="",what="",sep=c["sep_arcsec"],bound=False,bound_why="",
                     pmra=primary["pmra"],pmdec=primary["pmdec"],ra=primary["ra"]+dx/(3600*math.cos(math.radians(primary["dec"]))),
                     dec=primary["dec"]+dy/3600,Tmag=primary["Tmag"]+min(c["contrasts"]))
        stars.append(other)
    aps = fpp.apertures(d["used"],record,stars) if len(stars)>len(main["stars"]) else main["apertures"]
    def ready(job):
        with tempfile.TemporaryDirectory() as folder:
            return fpp.prepare(job,Path(folder))[0].stars.set_index("ID")
    base = ready(main)
    old = base.fluxratio / base.fluxratio.iloc[0]
    for c in components:
        c["old_ratio"] = float(old.get(c["id"],0.))
        c["cases"] = []
    # Relative to the primary the throughput ratio is independent of
    # the other stars. Use the brightest case of each in the light budget.
    for j in range(max((len(c["contrasts"]) for c in components),default=0)):
        for c in components:
            star = next(s for s in stars if s["ID"]==c["id"])
            star[col] = primary[col]+(c["contrasts"][j] if j<len(c["contrasts"]) else min(c["contrasts"]))
        tab = ready(dict(main,stars=stars,apertures=aps,out=[]))
        for c in components:
            if j>=len(c["contrasts"]):
                continue
            row = tab.loc[c["id"]]
            ratio = float(row.fluxratio/tab.fluxratio.iloc[0])
            need(math.isfinite(ratio) and ratio>0,"listed source has no aperture light")
            pars = [float(row[k]) for k in ("mass","rad","Teff")]
            c["cases"].append(dict(dm=c["contrasts"][j],ratio=ratio,share=float(row.fluxratio),
                stellar=[v if np.isfinite(v) else None for v in pars]))
    extra = sum(max(0.,max(t["ratio"] for t in c["cases"])-c["old_ratio"]) for c in components)
    share = float(base.fluxratio.iloc[0])
    return dilution(extra,share,main["corrected"]), share


def dilution(extra, host_share, corrected):
    """Ciardi (2015) eq. 5. Extra flux is measured in units of the primary.
    Restore the original aperture denominator before adding extra light.
    """
    total = 1/host_share + extra
    return math.sqrt(1+extra*host_share if corrected else total)


def host_radii(components, primary, stellar_radius):
    """Furlan (2017) eqs. 5–7. The common total flux cancels in RB/RA.
    Keep conditional sizes even for a host cleared by the pixels. The solar
    defaults for the odds are not measurements of missing stellar radii.
    """
    largest, unknown = primary, []
    for c in components:
        if c.get("excluded"):
            unknown.append(c["id"])
            continue
        for case in c["cases"]:
            q = case["ratio"]
            possible = not c.get("host_exclusion") and case["required_depth"] <= 1
            case["possible_host"] = possible
            case["earth_per_solar_radius"] = primary / stellar_radius / math.sqrt(q)
            rad = case["stellar"][1]
            sizes = [primary*x["relative_radius"] for x in c.get("published",())]
            sizes.extend(primary*r/math.sqrt(q) for r in c.get("stellar_ratios",()))
            sizes.extend(r*case["earth_per_solar_radius"] for r in c.get("radii_solar",()))
            if rad and rad > 0:
                sizes.append(case["earth_per_solar_radius"] * rad)
            case["radius_earth"] = max(sizes,default=None)
            if possible:
                if sizes:
                    largest = max(largest,*sizes)
                elif c["id"] not in unknown:
                    unknown.append(c["id"])
    return largest, unknown


def evaluate(job, case, seed, scale, fpp, plain=False):
    """Same NTP, NEB, NEBx2P kernels, priors and cadence as fpp_fast.run_calc_probs_fast."""
    import numpy as np
    import fpp_fast
    _, ml, _ = fpp.loaded()
    fast = ml._fast and not plain and not fpp._plain_requested()
    fn = ml._fast[1] if fast else vars(ml)
    np.random.seed(seed)
    mass, radius, temp = [v if v is not None else default for v,default in zip(case["stellar"], (1.,1.,5777.))]
    args = (np.asarray(job["time"]), 1+scale*(np.asarray(job["flux"])-1), job["err"]*scale,
            float(job["period"]), mass,radius,temp,0.,job["draws"],True,job["mission"],False,job["exposure"],job["nsamples"])
    with contextlib.nullcontext() if fast else fpp_fast.plain_mode():
        scores = [fn["lnZ_TTP"](*args), *fn["lnZ_TEB"](*args)]
    z = [float(x["lnZ"]) for x in scores]
    need(all(x==-math.inf or math.isfinite(x) for x in z),"invalid listed-star evidence")
    return z


def replace_weights(raw, contributions, fpp):
    """A changed magnitude can lower the weight. Re-normalize from all stored
    log evidences, avoiding subtraction of a nearly dominant old source."""
    out = copy.deepcopy(raw)
    detail = out["_detail"]
    own = {k:r["ln_z_used"] for k,r in detail["scenarios"].items() if r["ln_z_used"] is not None}
    for who,case,z,prior in contributions:
        plain = prior+math.log(case["pixel"])
        used = plain-math.log(case["ratio"])
        total = fpp._lse(z)
        tp = own.get("TP")
        detail["rivals"][who] = dict(share=case["share"],pixel=case["pixel"],
            ln_w_raw=fpp._fin(total),ln_w=fpp._fin(total+used),ln_w_plain=fpp._fin(total+plain),
            ln_odds_vs_tp=fpp._fin(total+used-tp) if tp is not None else None,
            scenarios={k:dict(ln_z=fpp._fin(v),ln_z_used=fpp._fin(v+used))
                       for k,v in zip(("NTP","NEB","NEBx2P"),z)})
    for tail in ("","_plain"):
        rivals = detail["rivals"].values()
        near = fpp._lse([r["ln_w"+tail] for r in rivals if r.get("ln_w"+tail) is not None])
        total = fpp._lse([*own.values(),near])
        need(math.isfinite(total),"no evidence after replacing listed contrast")
        detail["ln_evidence"+tail] = total
        out["nfpp"+tail] = math.exp(near-total)
        out["fpp"+tail] = math.exp(fpp._lse([near,*[v for k,v in own.items() if k not in fpp.PLANET]])-total)
        for r in rivals:
            w = r.get("ln_w"+tail)
            r["nfpp"+tail] = math.exp(w-total) if w is not None else 0.
        if not tail:
            out.update(ln_evidence=total,neighbours=out["nfpp"])
            out.update({k:math.exp(own[k]-total) if k in own else 0. for k in fpp.OWN})
    return out


def combine(raw, contributions, fpp):
    """Each contribution is (ID, case, raw ln Zs, neighbour prior adjustment)."""
    if any(case.get("replace") for _,case,_,_ in contributions):
        return replace_weights(raw,contributions,fpp)
    out = copy.deepcopy(raw)
    detail = out["_detail"]
    rivals = detail["rivals"]
    for tail in ("","_plain"):
        log_total = detail["ln_evidence"+tail]
        changes = []
        for who, case, z, prior in contributions:
            r = rivals.setdefault(who,dict(nfpp=0.,nfpp_plain=0.,scenarios={}))
            before = r.get("ln_w"+tail)
            factor = prior+math.log(case.get("pixel",1.))-(0. if tail else math.log(case["ratio"]))
            after = fpp._lse(z)+factor
            if before is not None and after<=before or after==-math.inf:
                continue
            # add max(0, new - old) in log space
            changes.append(after if before is None else after+math.log(-math.expm1(before-after)))
            r["ln_w"+tail] = after
            if not tail:
                if "pixel" in case:
                    r["pixel"] = case["pixel"]
                r.update(share=case["share"],ln_w_raw=fpp._fin(fpp._lse(z)),
                         scenarios={name:dict(ln_z=fpp._fin(v),ln_z_used=fpp._fin(v+factor))
                                    for name,v in zip(("NTP","NEB","NEBx2P"),z)})
                tp = detail["scenarios"]["TP"]["ln_z_used"]
                r["ln_odds_vs_tp"] = after-tp if tp is not None else None
        if not changes:
            continue
        new = fpp._lse([log_total,*changes])
        kept = math.exp(log_total-new)
        added = math.exp(fpp._lse(changes)-new)
        for key in ("fpp"+tail,"nfpp"+tail):
            out[key] = max(raw[key], min(1.,raw[key]*kept+added))
        detail["ln_evidence"+tail] = new
        for r in rivals.values():
            w = r.get("ln_w"+tail)
            r["nfpp"+tail] = min(1.,math.exp(w-new)) if w is not None else 0.
        if not tail:
            out["ln_evidence"] = new
            out["neighbours"] = out["nfpp"]
            for k in fpp.OWN:
                out[k] *= kept
    return out


def calculate(path, main, d, raw, fpp):
    """Freeze the baseline trial plan. Pick the least favourable mean per star,
    never cherry-pick individual Monte Carlo draws."""
    data = json.loads(path.read_text())
    gaia = d.get("gaia",{})
    all_stars, pending = resolve(data,main,fpp,path.parent,gaia)
    # A positive published detection cannot be vetoed by expected Gaia completeness.
    # Use the same ten-pixel field as fpp.look. Report wider rows separately.
    reach = 10*(20.25 if main["light"] == "T" else 4)
    components = [c for c in all_stars if c["sep_arcsec"] <= reach or c["catalogued"]]
    radius = fpp.value(d["planet"],"planet_radius")
    need(radius and radius>0 and (all_stars or pending or data["incomplete"]),"no usable listed source or fitted radius")
    correction, host_share = fields(main,d,path.parent,components,fpp) if components else (1.,1.)
    listed_pixels.apply(path.parent,d,components)
    results, meta = score_cases(path,main,raw,fpp,components,pending,data,radius,correction,host_share)
    meta["outside_field"] = [c for c in all_stars if c not in components]
    # A source outside the sampled field has no likelihood or measured flux veto.
    meta["missing"].extend(c["rows"][0] for c in meta["outside_field"])
    meta["max_radius_earth"], meta["unknown_hosts"] = host_radii(
        components,meta["radius_earth"],main["host"]["rad"])
    meta["unverified"] = [c["id"] for c in components if c["catalogued"] and not c["verified"]]
    meta["aperture_primary_share"] = host_share
    meta["mission_corrected"] = main.get("corrected")
    return results, meta


def score_cases(path,main,raw,fpp,components,pending,data,radius,correction,host_share):
    scale = correction**2
    trials = [[] for _ in raw]
    for c in components:
        alternatives = []
        if c["id"] in main.get("out",[]):
            c["host_exclusion"] = "excluded in the original field (see neighbour check)"
        c["pixel_factor"] = (main.get("pixels") or {}).get(c["id"],c.get("pixel"))
        for case in c["cases"]:
            ratio = case["ratio"]
            case["required_depth"] = main["depth"]*scale/ratio
            if c.get("host_exclusion"):
                continue
            if (c["catalogued"] and not c.get("replace")
                    and all(c["id"] in r["_detail"]["rivals"] for r in raw)):
                continue
            if case["required_depth"]>1 and not c.get("replace"):
                continue
            contributions = []
            for r in raw:
                # Same job seed and draw count, one common stream across colour cases.
                plain = (r.get("scorer") or "").startswith("plain")
                detail = r["_detail"]
                old = detail["rivals"].get(c["id"],{})
                case["pixel"] = (old.get("pixel", (main.get("pixels") or {}).get(c["id"],1.))
                                 if c["catalogued"] else c["pixel"])
                case["replace"] = c.get("replace",False)
                z = (evaluate(main,case,r["seed"],scale/ratio,fpp,plain)
                     if case["required_depth"]<=1 else [-math.inf]*3)
                bg = [detail["scenarios"][s] for s in ("DTP","DEB","DEBx2P","BTP","BEB","BEBx2P")]
                prior = next((s["ln_z_used"]-s["ln_z"] for s in bg if None not in (s["ln_z_used"],s["ln_z"])),None)
                need(prior is not None or not main.get("unseen"), "cannot recover the neighbour prior adjustment")
                prior = prior or 0.
                contributions.append((c["id"],case.copy(),z,prior))
            means = [combine(r,[a],fpp) for r,a in zip(raw,contributions)]
            case["nfpp"] = statistics.fmean(x["nfpp"] for x in means)
            case["fpp"] = statistics.fmean(x["fpp"] for x in means)
            alternatives.append((case,contributions))
        if alternatives:
            case, contributions = max(alternatives,key=lambda pair:pair[0]["nfpp"])
            c["used_dm"] = case["dm"]
            for row, values in zip(trials,contributions):
                row.append(values)
    results = [combine(r,add,fpp) for r,add in zip(raw,trials)]
    for c in components:
        if (not c.get("host_exclusion") and
                (not c["cases"] or not all(case["required_depth"] > 1 for case in c["cases"])) and
                (not results or not all(c["id"] in r["_detail"]["rivals"] for r in results))):
            pending.append(c["rows"][0])
    return results, dict(input_sha256=companions.sha(path), components=components, missing=pending,
        incomplete=len(data["incomplete"]), radius_factor=correction, radius_earth=radius*correction,
        original_radius_earth=radius, draws=main["draws"], seeds=[x["seed"] for x in raw])


BASE = "without listed companions"


def install(runs, updated, meta, fpp):
    """Keep the baseline under its own key so a restart never adds the star twice."""
    previous = runs.keys["main"]
    code = b"".join(Path(p).read_bytes() for p in
                    (__file__, companions.__file__, listed_field.__file__, listed_pixels.__file__))
    key = hashlib.sha256(previous.encode()+code+json.dumps(meta,sort_keys=True).encode()).hexdigest()[:16]
    rows, old = [], []
    for r in updated:
        seed = r["seed"]
        original = runs.rows["main",seed]
        before, after = (fpp.without(t,runs.gone) for t in (original,r))
        # without() has a discontinuous .9 guard. Never allow it to start
        # discounting binaries solely because a new host was introduced.
        if runs.gone and not any(c.get("replace") for c in meta.get("components",[])) and any(after[k]<before[k] for k in fpp.verdict.CHANCES):
            # The two sets of maxima need not form a single posterior.
            # Keep the raw trial, show the envelope and block validation.
            meta.setdefault("velocity_guard",[]).append(dict(seed=seed,
                before={k:before[k] for k in fpp.verdict.CHANCES},
                after={k:after[k] for k in fpp.verdict.CHANCES}))
            after = dict(after, **{k:max(before[k], after[k]) for k in fpp.verdict.CHANCES})
        old.append(before)
        rows.append(after)
        runs.rows[BASE,seed] = dict(original,run=BASE)
        runs.rows["main",seed] = r
    runs.keys[BASE], runs.keys["main"] = previous, key
    m,lo,hi = fpp.mean_range([r["fpp"] for r in old])
    baseline = dict(what=BASE,kind="without evidence",range=[lo,hi],trials=len(old),
                    sentence="The original field, before adding the listed stars.",
                    **{k:statistics.fmean(x[k] for x in old) for k in fpp.verdict.CHANCES})
    return rows,baseline
