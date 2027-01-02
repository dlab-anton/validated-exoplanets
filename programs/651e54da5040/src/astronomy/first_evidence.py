"""Candidate credit and search detections have different meanings."""
from datetime import date
from functools import lru_cache
from pathlib import Path
import json
import os
import re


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


def contenders(hits):
    candidates = [h for h in hits if h.get("relation","same")=="same"
                  and h.get("kind","candidate")=="candidate" and not h.get("is_copy")
                  and h.get("level")!="SEEN"]
    numbers = {h.get("designation") for h in candidates if h.get("issuer") or h.get("numbered_report")}
    candidates = [h for h in candidates if not h.get("after") or h["after"] not in numbers]
    cutoff = min((u for h in candidates if (u := interval(h)[1])), default="")
    return [h for h in candidates if not cutoff or max(interval(h)[0], h.get("lower","")) <= cutoff]


def priority(hits):
    """A limit may rule a row out, but cannot establish its own priority."""
    possible = contenders(hits)
    if not possible:
        return None, ""
    def verified(h):
        lower, upper = interval(h)
        return upper and lower and lower <= upper and not limited(h) and h.get("precision","exact") in ("exact","year")
    winner = min((h for h in possible if verified(h)), key=lambda h: (interval(h)[1],h["who"]), default=None)
    for h in possible:
        if winner and label(h) == label(winner):
            continue
        if not verified(h):
            ref = h.get("date_source") or h.get("row") or h.get("place") or h.get("source")
            return None, f"{h['who']} at {ref} has only an upper limit of {interval(h)[1] or 'unknown date'}"
        return None, f"unresolved date tie between {winner['who']} and {h['who']}"
    return winner, ""


def decide(hits, missing, ours="", searched=None, required=(), as_of="", sky=False, ratios=(), release=""):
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
    winner, reason = priority(found)
    if state == "LISTED":
        if not winner:
            state = "UNKNOWN"
        else:
            found.insert(0, found.pop(found.index(winner)))
    if state == "UNKNOWN" and reason:
        gaps.add(reason)
    if state == "UNKNOWN" and not reason:
        reason = "Incomplete search: " + ", ".join(sorted(gaps))
    earlier = any(h["kind"]=="candidate" and h["timing"]=="earlier" for h in found)
    return dict(state=state, earlier=earlier, reason=reason, sky=sky, ratios=sorted(set(ratios)), release=release, hits=found, missing=sorted(gaps), ours=ours, as_of=as_of,
                count=len(required), required=sorted(required), searched=searched)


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
            "created", "creation_source", "reported_by", "epoch_check", "after", "issuer",
            "numbered_report", "lower", "upper") if key in hit}
        source = hit.get("source", "").removeprefix("prior.json:")
        row = public_text(hit.get("place") or hit.get("row") or hit.get("part"))
        url = hit.get("url") or hit.get("address") or ""
        yield dict(fields, source=source, relation="same", row=row,
                   address=url if url.startswith(("http://", "https://")) else row)


def from_search(search, required, *, ours="", release="", seed=None, missing=()):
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
    return decide(hits, missing, searched=searched, required=required, ours=ours, release=release,
                  as_of=proof.get("checked_at", "")[:10], ratios=["same", "half", "double"] if proof else [])


def lookup(record, number, **options):
    import first_lister
    ids, period, err = first_lister.star_ids_from_record(record, number)
    search = first_lister.check_signal(ids, period, err, record=record, **options)
    signals = json.loads((record/"signals.json").read_text()).get("signals") or []
    signal = next((s for s in signals if str(s["number"]).zfill(2) == number), {})
    missing = [] if signal else ["signal row missing from signals.json"]
    result = from_search(search, options.get("lists") or first_lister.default_lists(),
                         seed=signal.get("listed_by"), missing=missing)
    name = f"{ids['name']}.{number}" if ids.get("name") else signal.get("name")
    if not name:
        raise ValueError(f"Missing signal name for number {number}")
    return dict(result, signal=name, period=period)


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
    return list(dict.fromkeys(label(h) for h in result["hits"] if h["kind"] == kind))


def other_listings(candidates):
    records = [who.removeprefix("Zenodo record ") for who in candidates if who.startswith("Zenodo record ")]
    people = [who for who in candidates if not who.startswith("Zenodo record ")]
    if len(records) == 1:
        people.append("Zenodo record " + records.pop())
    return people, records


def sentence(name, result):
    state = result["state"]
    if state == "NOT FOUND":
        noun = "list" if result["count"] == 1 else "lists"
        return f"- {name} was not found in {result['count']} {noun} I searched as of {result['as_of']}."
    candidates = list(dict.fromkeys(label(h) for h in contenders(result["hits"])))
    detections = names(result, "detection")
    if state == "LISTED":
        hit = result["hits"][0]
        when = hit["when"]
        action = "listed" if hit["timing"] == "later" else "first listed"
        if hit["level"] == "VALIDATED":
            action = "validated"
        who = label(hit)
        if who.endswith(" et al. "+str(when)[:4]):
            who = who.rsplit(" et al.",1)[0]+" and co-authors"
        if who in ("Kepler project", "TESS project"):
            who = "the "+who
        line = f"- {name} was {action} by {who}"
        if hit.get("numbered_report"):
            line += f" (reported in {when})" if not day(when) else f" (reported on {when})"
        else:
            line += f" on {when}" if day(when) else f" in {when}"
        if hit["timing"] == "later":
            line += f", after my publication on {result['ours']}"
        line += "."
        records = []
    elif candidates:
        people, records = other_listings(candidates)
        if people:
            text = ", ".join(people[:-1])+" and "+people[-1] if len(people)>1 else people[0]
            line = f"- I found {name} listed by {text}."
        else:
            line = f"- I found {name} listed in Zenodo records " + ", ".join(records) + "."
            records = []
    else:
        records = []
        line = f"- {name} was not in any public candidate list I searched."
    if records:
        line += " I also found it in Zenodo records " + ", ".join(records) + "."
    if candidates and state != "LISTED":
        line += " I could not settle the order."
    if detections:
        def search(who):
            years = [str(h["when"])[:4] for h in result["hits"] if h["kind"]=="detection"
                     and label(h)==who and h.get("when") and not limited(h)]
            return who + (" ("+min(years)+")" if years and min(years) not in who else "")
        labels = list(map(search,detections))
        text = ", ".join(labels[:-1])+" and "+labels[-1] if len(labels)>1 else labels[0]
        searches = "that search" if len(labels)==1 else "those searches"
        line += f" {text} detected the signal without calling it a candidate in {searches}."
    if (not candidates and detections) or (result["release"] and day(result["ours"]) and not result["earlier"]):
        line += " I know of no earlier report of it as a planet candidate."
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
    listed = sorted({str(r["first_listed_by"]).split(" (")[0] for r in rows if r.get("first_listed_by")})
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
        hits = result["hits"][:1] if result["state"] == "LISTED" else contenders(result["hits"])
        candidates.update(label(h) for h in hits if h.get("timing") != "later")
        detections.update(names(result, "detection"))
    if len(rows) > 8 or len(candidates | detections) > 4:
        return len(candidates)


def skydex(rows):
    """Use the page credit for small groups and point to the table for longer ones."""
    count = compact_source_count(rows)
    if count is not None:
        if count:
            noun = "source" if count == 1 else "sources"
            return [f"I found candidate listings from {count} earlier {noun}; each is named in `catalog.csv`. "
                    "The planet pages distinguish detections from candidate listings."]
        return ["I give the listing status and candidate sources for each planet in `catalog.csv`. "
                "Each planet page also names any searches that detected the signal without listing a candidate."]
    lines = []
    for row in rows:
        planet, who = row["planet"], row.get("first_listed_by")
        result = row.get("first_evidence")
        if result is not None:
            lines.append(sentence(planet, result))
        elif who:
            action = "listed" if row.get("first_listing_state") == "UNKNOWN" else "first listed"
            lines.append(f"- {planet} was {action} by {who}.")
        else:
            lines.append(f"- {planet} was not in any public candidate list I searched.")
    return lines


def validate(result):
    rebuilt = decide(**{k: result[k] for k in
                       ("hits", "missing", "ours", "searched", "required", "as_of", "sky", "ratios", "release")})
    if "signal" in result:
        rebuilt.update(signal=result["signal"], period=result["period"])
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
    if actual != [sentence(name, result)]:
        raise ValueError(f"{name} credit disagrees with record")


@lru_cache(maxsize=1)
def _snapshot(path, modified):
    return {item["signal"]: item for item in json.loads(path.read_text()).values()}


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
    challenge(name, result, live)


def challenge(name, result, live):
    """An inconclusive search cannot erase a positive row or veto a release."""
    for hit in rows(live):
        if result["release"] and day(result["ours"]) and interval(hit)[0] > result["ours"]:
            continue
        kind = hit.get("kind", "candidate")
        if label(hit) not in names(result, kind):
            raise ValueError(f"{name}: missing {kind} credit for {hit['who']}")
        if result["state"] == "LISTED" and kind == "candidate":
            winner = result["hits"][0]
            if hit.get("after") and any(h.get("designation")==hit["after"] and
                                         (h.get("issuer") or h.get("numbered_report")) for h in result["hits"]):
                continue
            if label(hit) != label(winner) and priority([winner, hit])[0] != winner:
                raise ValueError(f"{name}: disputed priority against {hit['who']}")


def credit_for(name, result):
    """Only a settled first listing has a date in the summary."""
    listed = result["state"] == "LISTED"
    who = label(result["hits"][0]) if listed else ", ".join(dict.fromkeys(label(h) for h in contenders(result["hits"])))
    return dict(state=result["state"], who=who or None,
                when=result["hits"][0].get("when") if listed else None, **{"as": name})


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


DETAILS = ("first_listing_level", "first_listing_day", "first_listing_source")


def details(result):
    """Summary fields for new tables. Unknown orders have no winning day."""
    if result is None:
        return {}
    if result["state"] == "LISTED":
        rows = result["hits"][:1]
    else:
        rows = contenders(result["hits"]) or result["hits"]
    levels = ", ".join(sorted({r["level"] for r in rows}))
    sources = ", ".join(sorted({r["source"] for r in rows}))
    when = rows[0]["when"] if result["state"] == "LISTED" else ""
    return dict(zip(DETAILS, (levels, when, sources)))


def first_rows(root, as_of=""):
    """Signals without a known earlier dated claim. Preserve search uncertainty."""
    for path in sorted(root.glob("stars/*/record/how.json")):
        for nn, entry in json.loads(path.read_text())["signals"].items():
            if "first_evidence" not in entry:
                continue  # no retrospective change to historical credit
            result = validate(entry["first_evidence"])
            cutoff = day(as_of) or (day(result["ours"]) if result["release"] else "") or day(result["as_of"])
            dated = [h for h in result["hits"] if h["kind"]=="candidate" and h["upper"] and not limited(h)]
            if dated and (not cutoff or any(h["upper"] < cutoff for h in dated)):
                continue
            name = result.get("signal") or entry["listed_first"].get("as") or path.parents[1].name+"."+nn
            yield dict(planet=name, comparison_day=cutoff, first_listing_state=result["state"],
                       first_listed_by=credit_for(name,result)["who"], **details(result))
