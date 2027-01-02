"""Candidate credit and search detections have different meanings."""
from datetime import date
from functools import lru_cache
from pathlib import Path
import json
import os
import re
from urllib.parse import parse_qs


def day(value):
    try:
        return date.fromisoformat(str(value)).isoformat()
    except ValueError:
        return ""


def limited(hit):
    return (hit.get("date_uncertain") or hit.get("precision")=="upper limit"
            or str(hit.get("date_source","")).lower() in
            ("modified","date modified","lastmod","ctoi lastmod","updated","updated_at","rowupdate"))


def interval(h):
    value = str(h.get("when") or "")
    exact = day(value)
    year = bool(re.fullmatch(r"[1-9]\d{3}", value))
    upper = exact or (value+"-12-31" if year else "")
    lower = "" if limited(h) else exact or (value+"-01-01" if year else "")
    return max(lower, day(h.get("created"))), day(h.get("bound")) or upper


def bounds(hits):
    """Keep the publication date of a witness distinct from the issue of a number."""
    origins = {}
    for h in hits:
        h["lower"], h["upper"] = interval(h)
        if h.get("kind") != "candidate" or not h.get("designation"):
            continue
        number = h["designation"]
        src = h["source"].removeprefix("prior.json:")
        if src in ("nea_koi","nea_koi25","nea_toi","exofop_toi","exofop_ctoi"):
            h["issuer"] = True
            if number.startswith("KOI-"):
                h["who"] = "Kepler project"
            elif number.startswith("TOI-"):
                h["who"] = "TESS project"
            origins.setdefault(number, []).append(h)
    for number, group in origins.items():
        issuer = min(group, key=lambda h: (limited(h), h["upper"] or "9999", h["who"]))
        # A dated publication under a KOI is itself public evidence of Kepler's
        # numbered candidate. Credit that report to the project. It does not
        # tell us when the archive created its entry.
        if limited(issuer) and number.startswith(("KOI-", "TOI-")):
            witnesses = [h for h in hits if h.get("designation")==number and h.get("upper")
                         and h["level"]=="CANDIDATE" and not limited(h)
                         and h["source"].removeprefix("prior.json:") in
                         ("papers_vizier","viz_kepler","viz_tess","papers_arxiv")]
            if witnesses:
                issuer = min(witnesses, key=lambda h: (h["upper"], h["who"]))
                issuer.setdefault("reported_by", issuer["who"])
                issuer.update(who=group[0]["who"], numbered_report=True)
        for h in hits:
            if h.get("designation") != number or h is issuer or h.get("issuer"):
                continue
            if h["upper"] and h["upper"] < issuer["lower"]:
                continue  # a contradiction is not proof of a later listing
            h["after"] = number
            h["lower"] = max(h["lower"], issuer["lower"])


def together(hits):
    """The rows of one lister for one signal have one limit: the smallest. A table often lies here a second time as a copy
    without a day, and a copy is no older listing. The day on which a TOI or CTOI number was given out is the earliest
    for every row of its lister with that number. Only the search calls this: public evidence keeps the limits it was judged by."""
    told = [h for h in hits if h.get("kind")=="candidate" and h.get("level") in ("CANDIDATE","VALIDATED") and not h.get("is_copy")]
    for h in told:
        if not limited(h):
            continue
        same = [x for x in told if identity(x)==identity(h) and not limited(x) and x.get("upper")
                and (x.get("numbered_report") or not x.get("assumed"))]
        upper = min((x["upper"] for x in same), default="")
        if upper and (not h["upper"] or upper < h["upper"]) and upper >= h["lower"]:
            h["bound"] = h["upper"] = upper
        number = h.get("designation") or ""
        issued = min((day(x.get("when")) for x in same if x.get("issuer") and h.get("issuer") and number.startswith(("TOI-","CTOI-"))
                      and x.get("designation")==number and day(x.get("when"))), default="")
        if h["lower"] < issued <= h["upper"]:
            h.update(created=issued, creation_source=number, lower=issued)


def one_listing(hits):
    """A CTOI number has one lister and one day, and it reaches me by the star's page, by the table of all CTOIs and by the copies of
    both in the search. These rows are one listing, told by the row that names the user. Only the search calls this, as with together()."""
    groups = {}
    for h in hits:
        h["who"] = re.sub(r"^(\w[\w'-]+) (?:[A-Z]\.? ?){1,3} et al\. (?=\d{4})", r"\1 et al. ", h["who"])    # one paper, with and without the initials
        number = re.search(r"\b(\d+\.\d\d)\b", " ".join(str(h.get(k) or "") for k in ("designation", "who", "place", "row"))
                           if str(h.get("designation")).startswith("CTOI-") else str(h.get("who")))
        if h.get("source", "").removeprefix("prior.json:") in ("exofop", "exofop_ctoi") and h.get("date_source") == "ctoi_created" and number \
                and day(h.get("when")) and not limited(h):
            groups.setdefault((number[1], h["when"]), []).append(h)
    for same in groups.values():
        named = {u[1].casefold() for h in same if (u := re.match(r"ExoFOP user (\S+)", h["who"]))}
        if len(named) == 1:
            told = min((h for h in same if h["who"].startswith("ExoFOP user ")), key=lambda h: (h["who"], h.get("place") or h.get("row") or ""))
            for h in same:
                if h is not told:
                    h["is_copy"] = True
    return [h for h in hits if not h.get("is_copy")]


def contenders(hits):
    candidates = [h for h in hits if h.get("relation","same")=="same"
                  and h.get("kind","candidate")=="candidate" and not h.get("is_copy")
                  and h.get("level")!="SEEN"]
    numbers = {h.get("designation") for h in candidates if h.get("issuer") or h.get("numbered_report")}
    candidates = [h for h in candidates if not h.get("after") or h["after"] not in numbers]
    cutoff = min((u for h in candidates if (u := interval(h)[1])), default="")
    return [h for h in candidates if not cutoff or max(interval(h)[0], h.get("lower","")) <= cutoff]


def dated_elsewhere(h, hits):
    """The same listing stands in another table with its exact day: a paper under its year, a numbered candidate under the day I saved the list."""
    def exact(g):    # a CTOI number has one lister, also in a row of its list that names nobody
        return ((label(g)==label(h) or g.get("issuer") and h.get("issuer") and str(h.get("designation")).startswith("CTOI-"))
                and day(g.get("when")) and not limited(g))
    if limited(h):
        return bool(h.get("designation")) and any(exact(g) and g.get("designation")==h["designation"]
                                                  and g["when"] <= interval(h)[1] for g in hits)
    return bool(re.fullmatch(r"\d{4}", str(h.get("when")))) and " et al. " in label(h) and any(
        exact(g) and g["when"][:4]==h["when"] for g in hits)


def collected(h, hits):
    """A collection of published planets names the year of the publication, and a dated candidate of that year or earlier is the older listing."""
    years = [g["collection_year"] for g in hits if g.get("collection_year") and g["source"].removeprefix("prior.json:")==h["source"].removeprefix("prior.json:")]
    return bool(years) and any(interval(g)[1][:4] <= min(years) for g in hits if g.get("kind","candidate")=="candidate" and g.get("relation","same")=="same"
                               and g.get("level")!="SEEN" and not g.get("is_copy") and interval(g)[1] and not limited(g))


def identity(h, links=None):
    """The index records a deposit's own repository, never a repository it cites."""
    repo = h.get("listing_repo")
    if links and (record := re.search(r"\bZenodo record (\d+)\b", h["who"])):
        repo = links.get(record[1], repo)
    return repo + " on GitHub" if repo else label(h)


def rank(h, preferred=""):
    upper = interval(h)[1]
    return (not upper or bool(limited(h)), upper or "9999",
            bool(preferred and not spoken(h, ", " + preferred + ", ")),
            bool(h.get("listing_repo")), label(h), h.get("row", ""))


def representatives(hits, preferred=""):
    """One address per lister, retaining input order across different listers."""
    hits = list(hits)
    linked = {identity(h) for h in hits if h.get("listing_repo")}
    if not linked:
        return hits  # a frozen search keeps exactly the witnesses it compared
    best = {}
    for h in hits:
        key = (identity(h), h.get("kind"))
        if key[0] in linked and (key not in best or rank(h, preferred) < rank(best[key], preferred)):
            best[key] = h
    return [h for h in hits if best.get((identity(h), h.get("kind")), h) is h]


def priority(hits, preferred=""):
    """A limit may rule a row out, but cannot establish its own priority."""
    possible = contenders(hits)
    possible = [h for h in possible if not dated_elsewhere(h, hits) and not collected(h, hits)]
    if not possible:
        return None, ""
    def verified(h):
        lower, upper = interval(h)
        return upper and lower and lower <= upper and not limited(h) and h.get("precision","exact") in ("exact","year")
    winner = min(representatives((h for h in possible if verified(h)), preferred),
                 key=lambda h: (interval(h)[1], h["who"]), default=None)
    for h in possible:
        if winner and identity(h) == identity(winner):
            continue
        if not verified(h):
            ref = h.get("date_source") or h.get("row") or h.get("place") or h.get("source")
            return None, f"{h['who']} at {ref} has only an upper limit of {interval(h)[1] or 'unknown date'}"
        return None, f"unresolved date tie between {winner['who']} and {h['who']}"
    return winner, ""


def decide(hits, missing, ours="", searched=None, required=(), as_of="", sky=False, ratios=(), release="", preferred=""):
    """hits are attributed, same-signal rows. Keep aliases outside this set."""
    searched = searched or {}
    gaps = set(missing)
    required = set(required)
    if not required or not day(as_of):
        gaps.add("search manifest")
    if not sky or set(ratios) != {"same", "half", "double", "third", "triple"}:
        gaps.add("sky or period coverage")
    if ours and not release:
        gaps.add("release evidence")
    for name in required:
        entry = searched.get(name, {})
        if entry.get("complete") is not True or entry.get("unread") or not (day(entry.get("day")) or
                re.fullmatch("[a-f0-9]{64}", entry.get("sha256") or "")):
            gaps.add(name)
    if ours and not day(ours):
        gaps.add("public date")
    found = []
    for h in hits:
        if h.get("is_copy") or ("level" in h and h["level"] is None):
            continue
        h = dict(h)
        if h.get("level") not in ("SEEN","CANDIDATE","VALIDATED"):
            h["level"] = "SEEN" if h.get("kind")=="detection" else "CANDIDATE"
            if not h.get("kind"):
                h["assumed"] = True
        h["kind"] = "detection" if h["level"]=="SEEN" else "candidate"
        for key in ("issuer", "after", "numbered_report"):
            h.pop(key, None)
        if "reported_by" in h:
            h["who"] = h.pop("reported_by")
        if (h.get("kind") not in ("candidate", "detection") or not h.get("who")
                or not h.get("row") or h.get("relation") != "same"):
            gaps.add(h.get("who") or "unverified row")
            continue
        when = day(h.get("when"))
        if limited(h):
            when = ""
        lower, upper = interval(h)
        timing = ("unknown" if not day(ours) or not release else
                  "later" if lower > ours else "same day" if when == ours else
                  "earlier" if upper and upper < ours and not limited(h) else "unknown")
        precision = ("upper limit" if limited(h) else
                     "exact" if when else "year" if re.fullmatch(r"\d{4}", str(h.get("when"))) else "unknown")
        found.append(dict(h, timing=timing, precision=precision, address=h.get("address") or h.get("url") or h["row"],
                          source=h.get("source") or h["who"]))
    bounds(found)
    found.sort(key=lambda h: (h["kind"], h["upper"] or "9999", h["who"], h["row"]))
    state = ("LISTED" if found and found[0]["kind"] == "candidate" else
             "DETECTED ONLY" if found else "UNKNOWN" if gaps else "NOT FOUND")
    winner, reason = priority(found, preferred)
    if winner:
        found.insert(0, found.pop(found.index(winner)))
    if state == "UNKNOWN":
        reason = "Incomplete search: " + ", ".join(sorted(gaps))
    earlier = any(h["kind"]=="candidate" and h["timing"]=="earlier" for h in found)
    return dict(state=state, earlier=earlier, reason=reason, sky=sky, ratios=sorted(set(ratios)), release=release, hits=found, missing=sorted(gaps), ours=ours, as_of=as_of,
                count=len(required), required=sorted(required), searched=searched,
                **({"preferred": preferred} if preferred else {}))


def public_text(value):
    if not isinstance(value, str):
        return value
    # Error messages can include local cache or staging filenames.
    return re.sub(r"(?<![\w:/])/(?:home|mnt|tmp|root|var)/[^\s]+", "[local file]", " ".join(value.split()))


def rows(search):
    """Project only public fields. Do not copy excerpts, private paths or aliases."""
    for hit in search.get("same_hits", search.get("hits", ())):
        if hit.get("is_copy") or hit.get("relation", "same") != "same":
            continue
        fields = {key: public_text(hit[key]) for key in (
            "kind", "who", "when", "precision", "date_source", "date_uncertain",
            "period", "checksum", "bound", "level", "assumed", "designation", "disposition",
            "created", "creation_source", "reported_by", "epoch_check", "after", "issuer", "multiple", "repository", "collection_year",
            "numbered_report", "lower", "upper", "listing_repo") if key in hit}
        source = hit.get("source", "").removeprefix("prior.json:")
        row = public_text(hit.get("place") or hit.get("row") or hit.get("part"))
        url = hit.get("url") or hit.get("address") or ""
        yield dict(fields, source=source, relation="same", row=row,
                   address=url if url.startswith(("http://", "https://")) else row)


def from_search(search, required, *, ours="", release="", seed=None, missing=(), preferred=""):
    proof = search.get("proof") or {}
    searched = {x["id"]: dict(complete=True, day=x["at"][:10], sha256=x["sha256"], rows=x.get("rows"))
                for x in proof.get("lists", [])}
    hits = list(rows(search))
    missing = list(missing)
    if not proof:
        why = search.get("reason") or "no search receipt"
        missing.append(public_text(why))
    if seed and seed != "this project" and not any(h["source"] == seed for h in hits):
        missing.append(f"unverified source in signals.json: {seed}")
    # check_signal searches identifiers and three period ratios. It cannot
    # certify a complete sky search, even when every shelf was readable.
    return decide(hits, missing, searched=searched, required=required, ours=ours, release=release, preferred=preferred,
                  as_of=proof.get("checked_at", "")[:10], ratios=["same", "half", "double"] if proof else [])


def lookup(record, number, **options):
    import first_lister
    ids, period, err = first_lister.star_ids_from_record(record, number)
    search = first_lister.check_signal(ids, period, err, record=record, **options)
    signals = json.loads((record/"signals.json").read_text()).get("signals") or []
    signal = next((s for s in signals if str(s["number"]).zfill(2) == number), {})
    missing = [] if signal else ["signal row missing from signals.json"]
    asked = first_lister.expected(options.get("lists") or first_lister.default_lists(), [x["at"] for x in (search.get("proof") or {}).get("lists", ())])
    previous = record/"how.json"
    entry = json.loads(previous.read_text()).get("signals", {}).get(number, {}) if previous.is_file() else {}
    preferred = (entry.get("listed_first") or {}).get("who") or ""
    ours, release = publication(record, number)
    result = from_search(search, asked, preferred=preferred, ours=ours, release=release,
                         seed=signal.get("listed_by"), missing=missing)
    name = f"{ids['name']}.{number}" if ids.get("name") else signal.get("name")
    if not name:
        raise ValueError(f"Missing signal name for number {number}")
    old = record/"prior_old.json"
    again = old.is_file() and number in (json.loads(old.read_text()).get("signals") or {})
    other = first_lister.namesake(ids, period, options.get("shelf"))
    return dict(result, signal=name, period=period, here=HERE[again], **(dict(namesake=other) if other else {}))


# What I did with a signal that somebody else listed first. Evidence without it is of an older page, which keeps its wording.
HERE = ("newly validated here", "validated here again")


def label(hit):
    """Use one readable name for a paper, catalogue or repository across its rows."""
    who = hit["who"]
    source = hit.get("source", "")
    if source.startswith("git_") and who.startswith(source+" "):
        repo = re.search(r"github\.com/([^/]+/[^/]+)", hit.get("address", ""))
        return (repo[1] if repo else source[4:]) + " on GitHub"
    if who.startswith("auto_fpp "):
        return "the auto-fpp catalogue"
    if who.startswith(("TESS project (", "nea_toi ", "exofop_toi ")):
        return "TESS project"
    if match := re.search(r"(?:Skydex|skydex_files) findings/code/([^/]+)/", who):
        return f"the Skydex entry {match[1]}"
    if source == "code" and ": " in who:
        return who.split(": ", 1)[0]
    if re.match(r"nea_koi(25)? ", who):
        return "Kepler project"
    if who.startswith("exofop planet_parameters "):
        return "ExoFOP"
    if who.startswith("Zenodo record "):
        return who.split(" (", 1)[0]
    return re.sub(r" \((?:VizieR |arXiv:)[^)]*\)$", "", who)


def names(result, kind):
    hits = (h for h in result["hits"] if h["kind"] == kind)
    return list(dict.fromkeys(label(h) for h in representatives(hits, result.get("preferred", ""))))


def joint_rows(hits, preferred=""):
    """One representative per possible lister. Keep every witness in hits."""
    def order(h):
        upper = interval(h)[1]
        return (not upper or bool(limited(h)), upper or "9999", label(h), h.get("row", ""))
    # A prior.json row may have lost the attribution in the public export.
    # Recover only a name backed by the very same shelf and table row.
    hits = list(hits)
    shelf = {(h["source"], h["row"]): h["who"] for h in hits
             if h.get("source") and h.get("row") and h.get("kind") == "candidate"}
    seen, chosen = set(), []
    for h in sorted(representatives(contenders(hits), preferred), key=order):
        source = h.get("source", "")
        row = h.get("row", "").removeprefix("prior.json:")
        if h["who"] == f"{source} {row}" and (source, f"{source}:{row}") in shelf:
            h = dict(h, who=shelf[source, f"{source}:{row}"])
        who = re.sub(r" \(community candidate(?:, [^)]*)?\)$", "", label(h))
        key = who.removesuffix(" on GitHub").casefold()
        if key not in seen:
            chosen.append(h)
            seen.add(key)
    return chosen


def listers(result):
    if result["state"] != "LISTED":
        return []
    return joint_rows(result["hits"], result.get("preferred", "")) if result["reason"] else result["hits"][:1]


def further(result):
    """Everybody else who called it a candidate, after the first. A table that only uses the number of a list, or does not say what it lists, is none."""
    if result["state"] != "LISTED" or result["reason"]:
        return []
    seen, out = {identity(result["hits"][0])}, []
    for hit in representatives((h for h in result["hits"][1:] if not h.get("after") and not h.get("assumed")),
                               result.get("preferred", "")):
        if hit["kind"] == "candidate" and identity(hit) not in seen and not dated_elsewhere(hit, result["hits"]):
            seen.add(identity(hit))
            # A copy of a table without a day can stand before the dated row that gave it its limit.
            out.append(next((h for h in result["hits"] if limited(hit) and not limited(h) and h["kind"] == "candidate"
                             and label(h) == label(hit) and h["upper"] == hit["upper"]), hit))
    return out


def reference(hit, result):
    """The entry of one listing in the numbered references of a paper. Without an address, its place in the lists."""
    return f"{dated_label(hit, day(result['as_of']))}. {place(hit['address'].removeprefix('prior.json:'))}"


def place(address):
    """A question to the tables of NASA is no address for a reader, and no line of a paper holds it. The table is named instead."""
    site, asked, question = address.partition("/TAP/sync?")
    table = re.search(r"\bfrom\s+(\w+)", " ".join(parse_qs(question).get("query", ())), re.I) if asked else None
    return f"Table {table[1]}, {site}" if table else address


# The name that the licence of a repository asks for.
CREDIT = dict.fromkeys(("ogienet/marion-survey", "ogienet/marion-survey on GitHub"), "the Marion Survey (Jason Peyton) on GitHub")
CREDIT |= dict.fromkeys(("bayesianexoplanets/bayesianexoplanets.github.io", "bayesianexoplanets/bayesianexoplanets.github.io on GitHub"),
                        "the Bayesian Exoplanets catalogue (Robnik, Seljak and colleagues)")


def known_by_day(h):
    """A limit from a source that has only its year is told as the year."""
    upper = interval(h)[1]
    return upper[:4] if h.get("when") == upper[:4] or str(h.get("bound") or "").endswith("-12-31") else upper


def dated_label(h, known_by=""):
    """known_by: a limit that is only the day of our own search says nothing about the lister."""
    who = CREDIT.get(label(h), label(h))
    upper = interval(h)[1]
    if not upper or (limited(h) and known_by and upper >= known_by):
        return f"{who} (date unknown)"
    if limited(h) or h.get("precision") == "unknown":
        return f"{who} (by {known_by_day(h)}, exact date unknown)"
    year = str(h["when"])[:4]
    return who if who.endswith(" "+year) else f"{who} ({year})"


def joint_sentence(name, result):
    rows = listers(result)
    parts = [dated_label(h, day(result["as_of"])) for h in rows[:3]]
    if len(rows) > 3:
        parts.append(f"{len(rows)-3} more listed in catalog.csv")
    text = ", ".join(parts[:-1]) + " and " + parts[-1] if len(parts)>1 else parts[0]
    ours = day(result["ours"])
    if any(not h["upper"] or (ours and h["upper"] >= ours) for h in rows):
        line = f"{name} was also reported by {text}."
    else:
        line = f"{name} was reported earlier by {text}."
    if len(rows)>1:
        line += " The order of the reports is unknown."
    return line


def named(hit):
    who = label(hit)
    who = f"{who} on GitHub" if hit.get("source") == "code" and re.fullmatch(r"[\w.-]+/[\w.-]+", who) else who
    return CREDIT.get(who, who)


# Nobody can search everything. Who was first is said of the lists that I searched, in every text that names a first lister.
SCOPE = "In the lists I searched, "


def first_claim(whose, by, were=False):
    """The one sentence that calls somebody the first. Star pages, tables, batch pages, Skydex and Zenodo take it from here."""
    return f"{SCOPE}{whose} {'were' if were else 'was'} first listed by {by}"


PUT_ASIDE = "put it aside: "    # what follows in “ ” are the words of that search


def unscoped(text):
    """The words of a page that was made before these sentences named the lists."""
    return text.replace(SCOPE, "")


def ratio(hit):
    return {2: "at twice this period", .5: "at half this period"}.get(hit.get("multiple"), "")


def listed_on(hit):
    """One further lister, with the day."""
    who, when = named(hit), str(hit.get("when") or "")
    told = ("exact date unknown" if limited(hit) or not when else
            f"{when} (UTC)" if day(when) else "" if who.endswith(" "+when) else when)
    notes = ", ".join(filter(None, (told, ratio(hit), hit["address"] if hit["source"] == "talk_posts" else "")))
    return f"{who}, {notes}" if notes else who


def sentence(name, result, short=False):
    """short: without the further listers, for a page with little room."""
    state = result["state"]
    if state == "NOT FOUND":
        noun = "list" if result["count"] == 1 else "lists"
        return f"- {name} was not found in {result['count']} {noun} I searched as of {result['as_of']}."
    detections = names(result, "detection")
    if state == "LISTED":    # whoever listed it did call it a candidate, whatever another file of the same work says
        named_already = listers(result) + (further(result) if result.get("here") and not short else [])
        named_keys = {identity(h) for h in named_already}
        detections = [who for who in detections if not any(
            label(h) == who and identity(h) in named_keys for h in result["hits"] if h["kind"] == "detection")]
    if state == "LISTED" and result["reason"]:
        line = "- " + joint_sentence(name, result)
    elif state == "LISTED":
        hit = result["hits"][0]
        when = hit["when"]
        action = "listed" if hit["timing"] == "later" else "first listed"
        if hit["level"] == "VALIDATED":
            action = "validated"
        here = result.get("here")
        who = named(hit) if here else label(hit)
        if who.endswith(" et al. "+str(when)[:4]):
            who = who.rsplit(" et al.",1)[0]+" and co-authors"
        if who in ("Kepler project", "TESS project"):
            who = "the "+who
        line = "- "+(first_claim(name, who) if action == "first listed" else f"{name} was {action} by {who}")
        if hit.get("numbered_report"):
            line += f" (reported in {when})" if not day(when) else f" (reported on {when})"
        else:
            line += f" on {when}" if day(when) else f" in {when}"
            notes = ["UTC"]*bool(day(when)) + [hit["address"]]*(hit["source"] == "talk_posts")
            line += f" ({', '.join(notes)})" if here and notes else ""
        if ratio(hit):
            line += ", "+ratio(hit)
        if hit["timing"] == "later":
            line += f", after my publication on {result['ours']}"
        elif here and not any(h["level"] == "VALIDATED" for h in result["hits"]):
            line += f"; {here}"
        line += "."
        if here and not short and (others := further(result)):
            more = [listed_on(h) for h in others[:3]]
            if len(others) > 3:
                more.append(f"{len(others)-3} more in the star's record")
            line += " Also listed by " + "; ".join(more) + "."
    else:
        line = f"- {name} was not in any public candidate list I searched."
    if detections:
        def search(who):
            # Each run of the mission's search has a name with a time stamp. For a reader it is one search, without a year.
            if who.startswith(("the mission's own search of the sectors ", "the TESS mission's own signal search")):
                return "the TESS mission's own signal search"
            years = [str(h["when"])[:4] for h in result["hits"] if h["kind"]=="detection"
                     and label(h)==who and h.get("when") and not limited(h)]
            return who + (" ("+min(years)+")" if years and min(years) not in who else "")
        labels = list(dict.fromkeys(map(search,detections)))
        text = ", ".join(labels[:-1])+" and "+labels[-1] if len(labels)>1 else labels[0]
        line += f" {text[0].upper() if text.startswith('the ') else text[0]}{text[1:]} detected the signal{' too' if state == 'LISTED' else ''}."    # A list of detections says nothing about candidates: the same search can call it one in another table (Coughlin et al. 2016, six stars of batch 13).
    # A search that found the signal and then put it aside says so in its own words. The reader sees them beside the detection.
    for who, words in dict.fromkeys((label(h), h["set_aside"]) for h in result["hits"] if h["kind"] == "detection" and h.get("set_aside")):
        line += f" {who} {PUT_ASIDE}“{words}”{' (SNR, the signal-to-noise ratio)' if re.search(r"\bSNR\b", words) else ''}."
    if state == "DETECTED ONLY" or (state == "LISTED" and not result["reason"] and
                                     result["hits"][0]["timing"] == "later"):
        line += " I know of no earlier report of it as a planet candidate."
    if (other := result.get("namesake")) and not short:
        day_ = f"{'created' if other['precision'] == 'exact' else 'last changed'} on {other['day']}"
        line += (f" An entry in ExoFOP with the same number, by user {other['user']} ({day_}), is another signal on the same star. "
                 f"It is one dip without a period, {other['days_off']:.1f} days from the nearest transit of this planet.")
    return line


EXPANSIONS = {
    "ExoFOP": "the Exoplanet Follow-up Observing Program (ExoFOP)",
    "TESS": "the Transiting Exoplanet Survey Satellite (TESS)",
}


def page_sentence(name, result, explained):
    line = sentence(name, result)
    for short, full in EXPANSIONS.items():
        if short not in explained and re.search(rf"\b{short}\b", line):
            line = re.sub(rf"\b{short}\b", full, line, count=1)
            explained.add(short)
    return line


def found_by(rows):
    if len(rows) == 1 and (note := rows[0].get("first_listing_note")):
        return note if len(note) <= 300 else "See the candidate lists in catalog.csv"
    listed = sorted({str(r["first_listed_by"]) if r.get("first_listing_note") else
                     str(r["first_listed_by"]).split(" (")[0] for r in rows if r.get("first_listed_by")})
    if not any(r.get("first_listing_state") for r in rows):
        return "; ".join(listed)[:300] or "the lists named in the catalogue"
    if not listed:
        return "No candidate listing found in the lists I searched"
    text = ", ".join(listed)
    return text if len(text) <= 300 else "See the candidate lists in catalog.csv"


def compact_source_count(rows):
    """For a short credit, count only candidate sources named in catalog.csv."""
    candidates, detections = set(), set()
    for row in rows:
        result = row.get("first_evidence")
        if result is None:
            if who := row.get("first_listed_by"):
                candidates.add(who)
            continue
        hits = listers(result)
        candidates.update(label(h) for h in hits if h.get("timing") != "later")
        detections.update(names(result, "detection"))
    if len(rows) == 1 and (rows[0].get("first_listing_note") or
                           (rows[0].get("first_evidence") or {}).get("reason")):
        return None
    if len(rows) > 8 or len(candidates | detections) > 4:
        return len(candidates)


def skydex(rows):
    """Use the page credit for small groups and point to the table for longer ones."""
    count = compact_source_count(rows)
    if count is not None:
        if count:
            noun = "source" if count == 1 else "sources"
            earlier = "" if any((r.get("first_evidence") or {}).get("reason") for r in rows) else "earlier "
            return [f"I found candidate listings from {count} {earlier}{noun}; each is named in `catalog.csv`. "
                    "The planet pages distinguish detections from candidate listings."]
        return ["I give the listing status and candidate sources for each planet in `catalog.csv`. "
                "Each planet page also names any searches that detected the signal."]
    lines = []
    for row in rows:
        planet, who = row["planet"], row.get("first_listed_by")
        result = row.get("first_evidence")
        if result is not None:
            lines.append(sentence(planet, result, short=True))
        elif who:
            if row.get("first_listing_note"):
                lines.append(f"- {planet} " + row["first_listing_note"].removeprefix("The signal "))
                continue
            lines.append(f"- {planet} was listed by {who}." if row.get("first_listing_state") == "UNKNOWN" else f"- {first_claim(planet, who)}.")
        else:
            lines.append(f"- {planet} was not in any public candidate list I searched.")
    return lines


def validate(result):
    rebuilt = decide(preferred=result.get("preferred", ""), **{k: result[k] for k in
                       ("hits", "missing", "ours", "searched", "required", "as_of", "sky", "ratios", "release")})
    if "signal" in result:
        rebuilt.update(signal=result["signal"], period=result["period"])
    if result.get("here") in HERE:
        rebuilt["here"] = result["here"]
    if result.get("namesake"):
        rebuilt["namesake"] = result["namesake"]
    if rebuilt != result:
        raise ValueError("inconsistent search evidence")
    return result


def check(name, result, page, listed_by=None):
    validate(result)
    if result.get("signal", name) != name:
        raise ValueError(f"{name} has another signal's evidence")
    if listed_by and listed_by != "this project" and not any(
            h.get("source") == listed_by for h in result["hits"]) and (
            f"unverified source in signals.json: {listed_by}" not in result["missing"]):
        raise ValueError(f"{name} has an unresolved listing in signals.json")
    for short, full in EXPANSIONS.items():
        page = page.replace(full, short)
    lines = page.split("## Who found it", 1)[-1].split("\n## ", 1)[0].splitlines()
    actual = [s for s in lines if name in s and (s.startswith("- ") or
              re.search(r"\b(?:first|listed|detected|candidate list)\b", s, re.I))]
    told = sentence(name, result)
    if actual not in ([told], [unscoped(told)]):
        raise ValueError(f"{name} credit disagrees with record")


@lru_cache(maxsize=1)
def _snapshot(path, modified):
    return {item["signal"]: item for item in json.loads(path.read_text()).values()}


def publication(record, number):
    """Use the original release of this signal, never a neighbour or a later revision."""
    path = Path(record)/"prior_old.json"
    if path.is_file():
        old = (json.loads(path.read_text()).get("signals") or {}).get(number) or {}
        if old.get("doi") and day(old.get("first_published")):
            return day(old["first_published"]), old["doi"]
    return "", ""


def contradiction(search, ours):
    """A tie has no winning day. Test each possible listing on its own bounds."""
    hits = search.get("joint") or [search.get("row") or search]
    parts = []
    for h in hits:
        if day(ours) and interval(h)[0] > ours:
            continue
        when = h.get("when") or "unknown date"
        where = h.get("row") or h.get("place") or h.get("where") or "unknown row"
        parts.append(f"{label(h)} {'by' if limited(h) else 'on'} {when} at {where}")
    return ", ".join(parts)


def challenge_record(record, number, name, result, **options):
    """Compare to the sealed search in a batch, or to an independent shelf otherwise."""
    import first_lister
    ids, period, err = first_lister.star_ids_from_record(record, number)
    if result.get("period", period) != period:
        raise ValueError(f"{name}: period differs from credit search")
    if root := os.environ.get("AUTOLAB_FROZEN"):
        path = Path(root).parent/"first_evidence.json"
        if path.is_file():
            frozen = _snapshot(path, path.stat().st_mtime_ns)
            if name in frozen:
                if frozen[name] != result:
                    raise ValueError(f"{name}: credit differs from frozen search")
                return
    live = first_lister.check_signal(ids, period, err, record=record, **options)
    ours, release = publication(record, number)
    challenge(name, dict(result, ours=ours, release=release) if ours and not result["release"] else result, live)


def judged_as(hit):
    return hit["row"], str(hit.get("when") or ""), hit.get("kind", "candidate"), hit.get("level")


def challenge(name, result, live):
    """An inconclusive search cannot erase a positive row or veto a release."""
    additional = []
    credited = listers(result)
    judged = set(map(judged_as, result["hits"]))
    fresh = list(rows(live))
    def key(h):
        return identity(h, live.get("listing_links"))
    known = {key(h).lower() for h in result["hits"] if h["kind"] == "candidate"}
    first = min((upper for h in credited if (upper := interval(h)[1])), default="")
    for hit in fresh:
        if result["release"] and day(result["ours"]) and interval(hit)[0] > result["ours"]:
            continue
        if judged_as(hit) in judged:
            continue    # the record already weighed this very row, whatever name today's search gives it
        if hit.get("repository") in known:
            continue    # an entry of Skydex, by a lister whose own repository has its credit
        kind = hit.get("kind", "candidate")
        if kind == "candidate" and first and max(interval(hit)[0], hit.get("lower", "")) > first:
            continue    # listed after the first listing, so the credit stands
        if not any(key(hit) == key(h) for h in result["hits"] if h["kind"] == kind):
            raise ValueError(f"{name}: missing {kind} credit for {hit['who']}")
        if result["state"] == "LISTED" and kind == "candidate":
            if hit.get("after") and any(h.get("designation")==hit["after"] and
                                         (h.get("issuer") or h.get("numbered_report")) for h in result["hits"]):
                continue
            if result["reason"]:
                additional.append(hit)
            elif key(hit) != key(credited[0]) and priority([credited[0], hit])[0] != credited[0]:
                raise ValueError(f"{name}: disputed priority against {hit['who']}")
    if additional:
        # A new earlier date can also break a tie between known names.
        combined = result["hits"] + additional
        winner, _ = priority(combined)
        current = [winner] if winner else joint_rows(combined)
        if {key(h) for h in current} != {key(h) for h in credited}:
            raise ValueError(f"{name}: disputed joint priority")


def spoken(hit, by):
    """The credit names this lister, as a label or in a sentence that gives the day between the person and the record."""
    whole = label(hit)
    if hit.get("source") == "notes" and (hit.get("address") or "").startswith("https://doi.org/"):
        doi = hit["address"].removeprefix("https://doi.org/")
        if re.search(r"(?i)(?:doi:|doi\.org/)" + re.escape(doi) + r"(?=[),\s]|$)", by):
            return True
    if f", {whole}, " in by:
        return True
    parts = re.sub(r" \(community candidate[^)]*\)", "", whole).split(" in ", 1)
    if len(parts)==2 and not re.match(r"Zenodo record \d+$|arXiv:\d", parts[1]):
        return False
    return bool(len(parts)==2 or whole.startswith("ExoFOP user ")) and all(re.search(r"(?<![\w.])"+re.escape(x)+r"(?![\w]|\.\d)", by) for x in parts)


def credited_names(who, search):
    """Read a historical label in either direction, even if only one address is still live."""
    by = ", " + (who or "") + ", "
    links = search.get("listing_links", {})
    fresh = list(rows(search)) + list(search.get("joint", ()))
    named = {identity(h, links) for h in fresh if spoken(h, by) or
             (h.get("listing_repo") and spoken({"who": identity(h)}, by))}
    for rid in re.findall(r"\bZenodo record (\d+)\b", by):
        if rid in links:
            named.add(identity({"who": "Zenodo record " + rid}, links))
    return named


def missing_joint(credit, search):
    """A historical page with one name must still face the independent shelf."""
    upper = interval(credit)[1]
    named = credited_names(credit.get("who"), search)
    return [label(h) for h in representatives(search.get("joint", ()), credit.get("who") or "")
            if (not upper or interval(h)[0] <= upper) and identity(h) not in named]


def credit_for(name, result):
    """Only a settled first listing has a date in the summary."""
    rows = listers(result)
    who = ", ".join(label(h) for h in rows)
    return dict(state=result["state"], who=who or None,
                when=rows[0].get("when") if rows and not result["reason"] else None, **{"as": name})


def bind(signals):
    """Inputs from the offline search. starfolder.make copies these to how.json."""
    out = {}
    for number, signal in signals.items():
        entry = dict(signal)
        if "listing_search" in entry:
            search = entry.pop("listing_search")
            entry["first_evidence"] = decide(**search)
        out[number] = entry
    return out


def verify(star, name, number, credit):
    """Check the public record, raw seed, and rendered sentence before sealing."""
    rec = star / "record"
    how = json.loads((rec / "how.json").read_text())
    stored = how["signals"][number]
    if credit != stored["listed_first"]:
        raise ValueError(f"{name} summary disagrees with how.json")
    if "first_evidence" not in stored:
        return None  # Historical rows keep their original checks and CSV shape.
    result = stored["first_evidence"]
    if not isinstance(result, dict):
        raise ValueError(f"{name} invalid first_evidence")
    raw = json.loads((rec / "signals.json").read_text()).get("signals") or []
    matches = [x for x in raw if str(x["number"]).zfill(2) == number]
    if len(matches) > 1 or (not matches and "signal row missing from signals.json" not in result["missing"]):
        raise ValueError(f"{name} missing or duplicate signal")
    check(name, result, (star / "README.md").read_text(), matches[0].get("listed_by") if matches else None)
    expected = credit_for(name, result)
    if any(credit.get(k) != expected[k] for k in ("state", "who", "when")) or credit.get("as", name) != name:
        raise ValueError(f"{name} inconsistent listing credit")
    return result["state"]


DETAILS = ("first_listing_level", "first_listing_day", "first_listing_source", "first_listing_note")


def details(result):
    """Summary fields for new tables. Unknown orders have no winning day."""
    if result is None:
        return {}
    rows = listers(result) or result["hits"]
    levels = ", ".join(sorted({r["level"] for r in rows}))
    sources = ", ".join(sorted({r["source"] for r in rows}))
    when = credit_for("", result)["when"] or ""
    note = joint_sentence("The signal", result) if rows and result["state"] == "LISTED" and result["reason"] else ""
    return dict(zip(DETAILS, (levels, when, sources, note)))


def first_rows(root, as_of=""):
    """Omit claims that could predate ours, including undated candidates."""
    for path in sorted(root.glob("stars/*/record/how.json")):
        for nn, entry in json.loads(path.read_text())["signals"].items():
            if "first_evidence" not in entry:
                continue  # no retrospective change to historical credit
            result = validate(entry["first_evidence"])
            cutoff = day(as_of) or (day(result["ours"]) if result["release"] else "") or day(result["as_of"])
            if any(not cutoff or h["lower"] < cutoff or (result["reason"] and h["lower"] == cutoff)
                   for h in contenders(result["hits"])):
                continue
            name = result.get("signal") or entry["listed_first"].get("as") or path.parents[1].name+"."+nn
            yield dict(planet=name, comparison_day=cutoff, first_listing_state=result["state"],
                       first_listed_by=credit_for(name,result)["who"], **details(result))
