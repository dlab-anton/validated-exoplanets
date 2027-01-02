"""One paper for many planets: the catalogue of a bulk run. No model takes part, and nothing is uploaded.

  tools/volume --alone FOLDER [...] [--workers N]     the same programs once more for every planet that passed, without anything that others uploaded about its star
  tools/volume FOLDER [...] --out OUT [--telescope TESS|K2|Kepler]     tables, text and one page for each planet

FOLDER is one of tools/many --bulk. It is only read, but for FOLDER/without_uploads, where --alone works on copies.

OUT/  planets.csv   one line for each validated planet: the main table
      stars.csv     one line for each of their stars
      odds.csv      every other cause with its share, with the uploads and without
      light.csv     which light curves of which telescope, sector by sector
      uploads.csv   what others uploaded to ExoFOP about these stars and was at hand here: who, which instrument, when, and what it was used for
      examined.csv  every signal that was examined, and where it ended
      columns.csv   what each column means, with its unit
      sheets.pdf    one page for each planet, to look at
      paper.pdf     the text. Every number in it is filled in by this program

Part 1 of the catalogue are the planets whose validation holds without any upload of others: either there is none, or the same programs came to the same verdict with an ExoFOP page from which all of them had been
taken out. Part 2 are the others. ExoFOP asks that whoever uploaded data is contacted before they are used (policy of 27 March 2023), so the two are kept apart.
"""
import argparse, html
from concurrent.futures import ThreadPoolExecutor
import csv
import datetime
import glob
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import bulk
import answer
import first_lister
import image_rights
from listing_dates import k2_hits, public_day, row_day, same_period
import pipe as pp
import verdict

ALONE = "without_uploads"
UPLOADED = ("imaging", "spectroscopy", "time_series", "files", "stellar_companions")    # the sections of the ExoFOP page that hold nothing else
BY_USERS = r"\(User uploaded\)"    # so the page itself heads the values of users among those of the projects
NEW = ("star", "star.json", "explanation.json", "settle.json", "followup", "followup.json", "verdict.json", "logs", "log.txt", "steps.json", "again.json", "words.json", "words.program.json", "put_aside", "paper", "two_minute", "tess_alone", "k2_alone", "kepler_alone", "references.bib")    # made anew for the twin, or not needed there
FREE = ("NO UPLOADS", "NONE USED", "VALIDATED")
num, val = verdict.number, lambda d, k, part="value": (((d or {}).get("values") or {}).get(k) or {}).get(part)


# ---------------------------------------------------------------- the same programs, without what others uploaded
def page_of(record):
    """The star's own page of ExoFOP. A star under two catalogue numbers has a page for each, and the lower number need not be its own."""
    found = sorted(Path(record).glob("exofop_*.json"))
    who = Path(record)/"identity.json"
    tic = str(json.loads(who.read_text()).get("tic") or "") if len(found) > 1 and who.is_file() else ""
    p = next((x for x in found if tic.isdigit() and x.stem == f"exofop_{int(tic):010d}"), found[0] if found else None)
    return (p, json.loads(p.read_text())) if p else (None, {})


def by_blocks(rows):
    """The values of the page stand in blocks, each with a line that names its source. [(line, its values)]"""
    out = []
    for r in rows or []:
        if "prov" in r:
            out.append((r, []))
        elif out:
            out[-1][1].append(r)
    return out


def stripped(page):
    """The page of ExoFOP without anything that a user uploaded about the star: (page, {section: how many}). The list of the candidates stays, also a candidate that a user listed: it says where to look, and is credited."""
    out, gone = dict(page), {}
    for k in UPLOADED:
        if page.get(k):
            gone[k] = len(page[k])
        out[k] = [] if isinstance(page.get(k), list) else page.get(k)
    blocks = by_blocks(page.get("stellar_parameters"))
    theirs = [some for head, some in blocks if re.search(BY_USERS, str(head.get("prov_title")))]
    if any(theirs):
        gone["stellar_parameters"] = sum(map(len, theirs))
    if blocks:
        out["stellar_parameters"] = [x for head, some in blocks if not re.search(BY_USERS, str(head.get("prov_title"))) for x in (head, *some)]
    projects = r"(?i)project$|^epic$|^tic$|^$"
    mags = page.get("magnitudes") or []
    kept = [m for m in mags if re.search(projects, str(m.get("muser") or ""))]
    if len(kept) < len(mags):
        gone["magnitudes"] = len(mags)-len(kept)
        out["magnitudes"] = kept
    return out, gone


def touched(record, gone):
    """Did the programs of this record have any of the uploads in hand? A file that lies in the archive and was not opened here changed nothing: light curves that others made of the same public pixels, or the sheet of a list."""
    if set(gone)-{"files"}:
        return True
    book = verdict.read(Path(record)/"followup/requests.json") or {}
    files = [Path(record)/x["file"] for x in book.values() if x.get("file")]
    remarks = [p for p in files if p.name.endswith("_remarks.csv") and p.is_file()]
    return any("target.php" not in u and "exofop" in u and x.get("file") and not x["file"].endswith("_remarks.csv") for u, x in book.items()) or any(len(p.read_text().strip().splitlines()) > 1 for p in remarks)


def twin(record, to):
    """A record like this one whose ExoFOP page never had an upload. The light, the catalogues and the search for earlier work are the same files."""
    record, to = Path(record).resolve(), Path(to)
    old, page = page_of(record)
    need(old, f"{record} has no page of ExoFOP")
    clean, _ = stripped(page)
    shutil.rmtree(to, ignore_errors=True)
    (to/"followup").mkdir(parents=True)
    for p in sorted(record.iterdir()):
        if p.name in NEW or p == old or re.match(r"(?:planet|fpp|followup|measured|blind|second_look)_", p.name):
            continue
        if p.name == "data":    # a folder of links and no linked folder: tools/measure looks below real folders only
            (to/"data").mkdir()
            for f in p.iterdir():
                (to/"data"/f.name).symlink_to(f)
        else:
            (to/p.name).symlink_to(p) if p.is_dir() else shutil.copyfile(p, to/p.name)
    body = json.dumps(clean)
    (to/old.name).write_text(body)
    from observers import PAGE, REMARKS    # the two questions that tools/followup asks first. Their answers lie here already, so the archive is not asked
    import prior
    tic = str(page["basic_info"]["tic_id"])
    book = {}
    for form, what, name, text in ((PAGE, "page of the star on ExoFOP, without uploads", f"exofop_{tic}.json", body), (REMARKS, "remarks on the star, all left out", f"exofop_{tic}_remarks.csv", "ID,TIC ID,Username,Groupname,TAG ID,Lastmod,notes\n")):
        (to/"followup"/name).write_text(text)
        url = prior.question(form, id=tic)["url"]
        book[url] = dict(what=what, url=url, at=pp.now(), status=200, tries=0, bytes=len(text), sha256=None, error=None, file=f"followup/{name}", sha256_here=hashlib.sha256(text.encode()).hexdigest())
    (to/"followup/requests.json").write_text(json.dumps(book, indent=1)+"\n")
    return to


def star_values(record):
    """What the later steps read of the star. Without its spectra a star can come out another one."""
    s = verdict.read(Path(record)/"star.json") or {}
    return {k: v.get("value") for k, v in (s.get("values") or {}).items()}


def alone(record, star, numbers, say=print, run=pp.run, again=False):
    """The verdict on these signals without any upload of others. {number: dict(state, fpp, nfpp, period_wrong, radius, why)}; state is a verdict, or NO UPLOADS if there was nothing to take out, NONE USED if there was but nobody opened it, or ERROR."""
    record = Path(record).absolute()    # not resolved: a folder of links to the records of others gets the twins, and not theirs
    _, gone = stripped(page_of(record)[1])
    used = touched(record, gone)
    if not gone and not used:
        return {n: dict(state="NO UPLOADS") for n in numbers}
    if not used:
        return {n: dict(state="NONE USED") for n in numbers}
    to = record.parent/ALONE/record.name
    done = verdict.read(to/"alone.json")
    if done and not again and set(numbers) <= set(done["signals"]) and not any(x["state"] == "ERROR" for x in done["signals"].values()):
        return done["signals"]
    twin(record, to)
    fault, same = {}, False
    go = lambda step, nn=None, row=None, quick=False: run(step, to, star, nn, row, (), quick, say=lambda *_: None)
    if not go("star"):
        fault = {n: "the star could not be worked out" for n in numbers}
    elif same := star_values(to) == star_values(record):    # the same star: then the light and the fit are the same questions with the same answers, and only what follows is asked anew
        for p in [record/"explanation.json", *(p for n in numbers for p in record.glob(f"planet_{n}*"))]:
            (to/p.name).unlink(missing_ok=True)
            shutil.copyfile(p, to/p.name)
    elif not go("explain"):
        fault = {n: f"the light could not be worked out: {pp.state(to).get('explain', {}).get('why')}" for n in numbers}
    rows = dict(pp.signals(to))
    for n in numbers:
        if n not in fault and not same and not (n in rows and go("measure", n, rows[n])):
            fault[n] = f"not measured: {pp.state(to).get(f'measure {n}', {}).get('why')}"
    left = [n for n in numbers if n not in fault]
    if left and not go("followup", left[0]):
        fault.update({n: "followup" for n in left})
    for n in left:
        if n not in fault and not go("fpp", n, rows[n], quick="stop"):
            fault[n] = f"no odds: {pp.state(to).get(f'fpp {n}', {}).get('why')}"
    go("verdict")
    judged = (verdict.read(to/"verdict.json") or {}).get("signals", {})
    out = {}
    for n in numbers:
        j = judged.get(n)
        if n in fault or not j:
            out[n] = dict(state="ERROR", why=str(fault.get(n) or "no verdict")[:300])
            continue
        odds = verdict.read(to/f"fpp_{n}.json")
        out[n] = dict(state=j["verdict"], fpp=j["odds"]["used"], fpp_alone=j["odds"]["alone"], nfpp=val(odds, "nfpp_plain"), period_wrong=j["odds"]["wrong_period"], radius=val(verdict.read(to/f"planet_{n}.json"), "planet_radius"),
                      why="; ".join(f"{r['rule']}: {r['why'][:160]}" for r in j["rules"] if r.get("decides", True) and r["state"] != verdict.YES))
    (to/"alone.json").write_text(json.dumps(dict(what_this_is="The verdict of the same programs on a page of ExoFOP from which every upload was taken out.", taken_out=gone, same_star=same, at=pp.now(), signals=out), indent=1)+"\n")
    say(f"{record.name}: "+", ".join(f"{n} {x['state']}" for n, x in out.items()))
    return out


# ---------------------------------------------------------------- one planet, one line
def place(folder, star):
    return Path(folder)/re.sub(r"[^a-z0-9]", "", star.lower())


def passed(folders):
    """[(folder, record, line of the bulk run, the record's own verdict)] of the signals that the verdict of their own record calls validated. The last folder that has a signal counts."""
    out = {}
    for folder in folders:
        for x in bulk.last_lines(folder).values():
            r = place(folder, x["star"])
            j = (verdict.read(r/"verdict.json") or {}).get("signals", {}).get(x.get("number") or "")
            if x["end"] in ("PASSED", "WAITS") and j and j["verdict"] == "VALIDATED" and (r/f"planet_{x['number']}.json").is_file():
                out[x["signal"]] = (Path(folder), r, x, j)
    return sorted(out.values(), key=lambda t: natural(t[2]["signal"]))


def natural(name):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", name)]


def first_listed_state(record, number, *, shelf=None, index_path=None, lists=None, mirrors=None, check_shelf=True):
    """Three-state first-lister check: LISTED, NOBODY (with proof), or UNKNOWN (with reason/question)."""
    rec = Path(record)
    nn = str(number).zfill(2)
    _, page = page_of(rec)
    s = next((s for s in (verdict.read(rec/"signals.json") or {}).get("signals", []) if str(s.get("number")).zfill(2) == nn), {})
    names = {re.sub(r"[^a-z0-9.]", "", n.lower()) for n in [s.get("name"), *(s.get("names") or [])] if n}
    is_ = lambda n: re.sub(r"[^a-z0-9.]", "", str(n or "").lower()) in names
    ids, p_rec, p_err = first_lister.star_ids_from_record(rec, nn)
    said, period = [], p_rec or verdict.number(s, "period")
    fallback = []
    listed = {str(q.get("name")): float(q["per"]) for q in page.get("planet_parameters") or [] if re.fullmatch(r"[\d.]+", str(q.get("per") or ""))}
    for t in page.get("ctois") or []:    # by its period, and by its number where the list gives no period: numbers of the two lists can be swapped (TOI-6257)
        t = dict(t, ctoi=str(t.get("ctoi") or "").split(" (now")[0])    # ExoFOP writes "TIC 237204346.01 (now TOI 6257.01)"
        p = listed.get(t["ctoi"]) or t.get("per")
        if same_period(p, period) if p and period else is_(t["ctoi"]) or any(is_(q.get("toi")) and q.get("ctoi") == t["ctoi"] for q in page.get("tois") or []):
            paper = re.search(r"\d{4}[A-Za-z&.]+[\w.]+", str(t.get("paper") or ""))
            said.append((row_day(t) or "9", f"ExoFOP user {t.get('cuser')} (community candidate{', '+paper[0] if paper else ''})", t.get("ctoi")))
    for t in page.get("tois") or []:
        p = listed.get(t.get("toi")) or t.get("per")
        if same_period(p, period) if p and period else is_(t.get("toi")):
            said.append((row_day(t) or "9", f"TESS project ({t.get('source')})", t.get("toi")))
    for x in s.get("listings") or []:
        p = x.get("period")
        if isinstance(p, dict):
            p = p.get("value")
        if p and period and not same_period(p, period):
            continue
        fallback.append(x["by"])
        if x["source"] == "k2pandc":
            who = html.unescape(x["by"].split(":", 1)[-1]).strip()    # the archive writes Castro Gonz&aacute;lez
            said.append((public_day(who, (re.search(r"(?:19|20)\d\d", who) or ["9"])[0]), who, x["name"]))
        elif x["source"] in ("cumulative", "q1_q17_dr25_koi") or "keplerproject" in x["by"]:
            said.append((row_day(x) or "9", "Kepler project", x["name"]))
        elif x["source"] == "toi" and row_day(x):
            said.append((row_day(x), "TESS project (TOI)", x["name"]))
    if not check_shelf and period:
        for hit in k2_hits(first_lister.normalize_star_ids(ids)[1], period):
            said.append((hit["when"], hit["who"], s.get("name")))
    named = (verdict.read(rec/"first_named.json") or {}).get(nn)
    if named:
        named = dict(named, when=public_day(named["who"], named.get("when")))
    who_off, when_off, as_off, where_off = None, None, s.get("name"), None
    if named and (not said or str(named.get("when") or "9") < min(said)[0]):    # in no official list, or a public work named the signal before the lists did
        who_off, when_off, as_off, where_off = named["who"], named.get("when"), s.get("name"), "first_named.json"
    elif said:
        day, who_off, as_off = min(said)
        when_off = day if day != "9" else None
        where_off = "official_list"
    else:
        by_fallback = "; ".join(dict.fromkeys(fallback)) or None
        if by_fallback:
            who_off, when_off, as_off, where_off = by_fallback, None, s.get("name"), "signals.json"

    if check_shelf:
        fl = first_lister.check_signal(ids, period, p_err, record=rec, shelf=shelf, index_path=index_path, lists=lists, mirrors=mirrors)
        if fl["state"] == first_lister.UNKNOWN or fl.get("joint"):
            return dict(fl, **{"as": as_off})
        when_off = public_day(who_off, when_off, fl["same_hits"])
        older = first_lister.check_older_lister(who_off, when_off, fl)
        if older or (not who_off and fl["state"] == first_lister.LISTED):
            row = older or next((hit for hit in fl["same_hits"] if hit["place"] == fl["where"]), None)
            return dict(fl, who=row["who"] if older else fl["who"], when=row["when"] if older else fl["when"],
                        where=row["place"] if older else fl["where"], row=row, from_shelf=True,
                        **{"as": s.get("name")})
        if not who_off:
            return dict(fl, **{"as": as_off})
    if who_off:
        return {"state": first_lister.LISTED, "who": who_off, "when": when_off,
                "as": as_off, "where": where_off, "from_shelf": False,
                "alias_hits": fl["alias_hits"] if check_shelf else [],
                "proof": fl["proof"] if check_shelf else None,
                "reason": f"listed by {who_off}", "question": None}

    # No official listing or first_named.json: must ask the shelf & prior.json (never assume NOBODY)
    if not check_shelf:
        stored = ((verdict.read(rec/"first_lister.json") or {}).get("signals") or {}).get(nn) or {}
        ok_p, why_p = first_lister.valid_nobody_proof(stored.get("proof"), required_lists=lists)
        if stored.get("state") == first_lister.NOBODY and ok_p:
            return {
                "state": first_lister.NOBODY,
                "who": None,
                "when": None,
                "as": as_off,
                "where": None,
                "from_shelf": False,
                "older_lister": None,
                "alias_hits": stored.get("alias_hits") or [],
                "proof": stored.get("proof"),
                "reason": stored.get("reason") or "verified NOBODY from stored first_lister.json",
                "question": None,
            }
        return {
            "state": first_lister.UNKNOWN,
            "who": None,
            "when": None,
            "as": as_off,
            "where": None,
            "from_shelf": False,
            "older_lister": None,
            "alias_hits": [],
            "proof": None,
            "reason": f"no official listing and shelf check skipped ({why_p})",
            "question": "Check public lists on the shelf before marking this signal unlisted.",
        }


def credit(record, number, **options):
    """A live credit decision needs the reading, even for a named candidate."""
    rec = Path(record)
    try:
        for name in ("identity.json", "signals.json", "prior.json"):
            doc = answer.read(rec / name).require().value
            if not isinstance(doc, dict) or (name == "prior.json" and not ("hits" in doc or "sources" in doc)):
                return answer.UNKNOWN(f"{rec / name}: invalid reading")
        st = first_listed_state(rec, number, **options)
        if st["state"] == first_lister.UNKNOWN:
            return answer.UNKNOWN(st["question"] or st["reason"])
        if st["state"] == first_lister.NOBODY:
            return answer.NOTHING(st["proof"]["lists"])
        if st["state"] == first_lister.LISTED and st.get("who"):
            return answer.FOUND({k: st[k] for k in ("who", "when", "where", "as", "row", "joint") if k in st})
        return answer.UNKNOWN(f"{rec}: invalid credit")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return answer.UNKNOWN(f"{rec}: {exc}")


def first_listed(record, number, *, shelf=None, index_path=None, lists=None, mirrors=None, check_shelf=True):
    """Who had the candidate first, as far as the lists say: (who, when, where).

    Returns (None, None, name) ONLY when state is verified NOBODY. Raises ValueError on UNKNOWN.
    """
    st = first_listed_state(record, number, shelf=shelf, index_path=index_path, lists=lists, mirrors=mirrors, check_shelf=check_shelf)
    if st["state"] == first_lister.UNKNOWN:
        raise ValueError(f"{Path(record).name} {number}: first lister UNKNOWN: {st['question'] or st['reason']}")
    return st["who"], st["when"], st["as"]


WORD = {"SETTLED": "as listed", "CORRECTED": "listed period corrected: wrong in a late digit"}


def corrected(line, record, number):
    x = (line.get("settle") or {})
    y = ((verdict.read(record/"settle.json") or {}).get("signals") or {}).get(number) or {}
    k = y.get("orbits") or x.get("orbits")
    if k and k != 1:
        return f"listed period corrected: only every {k}th dip was listed" if k > 1 else f"listed period corrected: {1/k:.3g} times too short"
    return WORD.get(y.get("state") or x.get("state"), "as listed")


def exam_of(line, record):
    """By which exam the period is certified, and why (not). From the line of the bulk run; an older line does not have it, and is then judged by the kind of light alone."""
    if line.get("exam"):
        return line["exam"], line.get("exam_why") or ""
    kind, _ = bulk.rests_on(verdict.read(record/"data.json") or {})
    return bulk.certified(kind, dict(period=1., hours=1.), None, "", bulk.unlike_the_exam(record))


def uploads_of(record, number, include_images=True):
    """Everything that others uploaded about the star and that this program had in hand, line by line, and what it was used for."""
    _, page = page_of(record)
    follow = verdict.read(record/f"followup_{number}.json") or verdict.read(record/"followup.json") or {}
    odds = verdict.read(record/f"fpp_{number}.json") or {}
    star = verdict.read(record/"star.json")
    seen = {o.get("day_archive") or o.get("day"): o for o in follow.get("observations", [])}
    said = {(s.get("day"), (s.get("instrument") or "").lower()) for s in follow.get("spectra", []) if s.get("stated")}
    warm = str(val(star, "star_temperature", "how") or "")
    out = []
    # The archive's page also lists uncited images, accounts and notes.
    if include_images:
        image_rights.validate(record, odds)
        for i in odds.get("image_sources") or []:
            out.append(dict(kind="image", uploader="", telescope=i["telescope"], instrument=i["instrument"],
                            filter=i.get("filter"), date=i["date"], tag=i.get("exofop_fid"),
                            note=i.get("exofop_url"), used_for=image_rights.sentence(dict(image_sources=[i]))))
    for x in page.get("spectroscopy") or []:
        key = ((x.get("sdate") or "").strip()[:10], (x.get("sinst") or "").lower())
        used = [w for w, on in (("temperature of the star", re.search(r"spectr", warm) and str(x.get("sinst")) in str(val(star, "star_temperature", "source"))), ("its speed was compared", key in said)) if on]
        out.append(dict(kind="spectrum", uploader=x.get("specuser"), telescope=x.get("stel"), instrument=x.get("sinst"), filter="", date=key[0], tag=x.get("stag"), note=x.get("snotes"), used_for="; ".join(used) or "seen, not used"))
    for x in page.get("time_series") or []:
        day = (x.get("tsdate") or "")[:10]
        o = seen.get(day)
        used = "excludes neighbours in the odds" if o and verdict.clears(o) and "in an aperture without a neighbour" in json.dumps(odds) else f"read: {o.get('seen')}" if o else "seen, not used"
        out.append(dict(kind="ground light curve", uploader=x.get("tsuser"), telescope=x.get("tstel"), instrument=x.get("tscam"), filter=x.get("tsfilt"), date=day, tag=x.get("tstag"), note=x.get("tsnotes"), used_for=used))
    return [dict(x, note=re.sub(r"\s+", " ", str(x["note"] or "")).strip()[:200]) for x in out]


def companions(record, odds):
    """From where the limits on unseen companions of the star come, in words."""
    star, follow = verdict.read(record/"star.json"), verdict.read(record/"followup.json") or {}
    did = {c["what"]: c["why"] for c in (odds or {}).get("checks", []) if c["state"] == "OK"}
    out = []
    ruwe = verdict.read(record/"catalogues.json") or {}
    r = num_text((((ruwe.get("gaia_dr4") or {}).get("all_source_astrometry") or {}).get("ruwe")) or ((ruwe.get("gaia_dr3") or {}).get("star") or {}).get("ruwe"))
    if r is not None:
        out.append(f"Gaia astrometry (RUWE {r:.2f})")
    if "companions that Gaia would have shown" in did:
        out.append("pairs that Gaia would have told apart")
    if "a pair of stars ruled out by speeds" in did:
        m = re.search(r"speed of the star (\d+) times", did["a pair of stars ruled out by speeds"])
        out.append(f"Gaia speeds ({m[1]} visits)" if m else "Gaia speeds")
    images = [i for i in follow.get("images", []) if i.get("contrast_curve")]
    if images:
        out.append("images ("+", ".join(sorted({f"{i.get('instrument') or i.get('telescope')}" for i in images}))+")")
    return "; ".join(out), r


def num_text(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


COLUMNS = (    # name, unit, meaning. The order is that of the table
    ("signal", "", "name of the candidate in the list that was examined"), ("star", "", "name of the star"), ("tic", "", "number in the TESS Input Catalog"), ("part", "", "1: the validation holds without any upload of others; 2: it was not shown to"),
    ("telescope", "", "telescope whose light carries the signal"), ("light", "", "kinds of light curves, with their number"),
    *((f"period{e}", "d", f"orbital period{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    *((f"epoch{e}", "BJD_TDB" if not e else "d", f"middle of a transit{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    *((f"duration{e}", "h", f"length of the transit, from first to last contact{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    *((f"depth{e}", "ppm", f"depth of the fitted transit{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    *((f"radius_ratio{e}", "", f"radius of the planet over that of the star{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    *((f"impact{e}", "", f"where the planet crosses: 0 the middle of the star, 1 its edge{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    *((f"radius{e}", "R_Earth", f"radius of the planet{m}") for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
    ("orbit", "AU", "size of the orbit"), ("insolation", "S_Earth", "light that the planet receives"), ("temperature", "K", "equilibrium temperature without reflection"),
    ("transits", "", "transits that were watched"), ("signal_noise", "", "depth over its error, with the noise as it was measured"), ("odd_even", "sigma", "difference between odd and even transits"), ("second_dip_chance", "", "chance that noise alone makes the strongest dip outside the transits"),
    ("period_listed", "d", "period in the list"), ("period_word", "", "is the listed period the right one? If not, what was wrong"), ("period_wrong", "", "chance that the period is another one, after the correction learned from planted planets"),
    ("second_program", "", "does a second program, with older rules and blind on the same light, settle the same period?"), ("exam", "", "is the period covered by an exam with planted planets whose truth nobody knew, and was that passed?"), ("exam_why", "", "why, or why not"),
    ("on_target", "", "chance that the light is lost by the star itself and not by a star beside it, from the pixels"), ("offset", "arcsec", "distance between the star and the place of the lost light"), ("offset_err", "arcsec", "its error"),
    ("neighbours_left", "", "known neighbours that the pixels do not exclude. The odds count them"), ("fpp", "", "chance of another cause (TRICERATOPS), as it was used"), ("fpp_upper", "", "its upper end over the draws"),
    ("fpp_single", "", "the same before other planets of the star are counted in its favour"), ("family", "", "factor from the other planets of the star, where there are any"), ("nfpp", "", "part of the known neighbours in it"),
    ("alone", "", "verdict of the same programs without any upload of others. If it is VALIDATED every number of this line and the sheet are of that run; NO UPLOADS: there was none; NONE USED: the programs opened none"), ("alone_fpp", "", "chance of another cause without them"), ("alone_nfpp", "", "part of the known neighbours without them"),
    ("companion_limits", "", "from where the limits on unseen companions of the star come"), ("listed_first_by", "", "who listed the candidate first, as far as the lists say"), ("listed_since", "", "since when"), ("listed_as", "", "under which name"),
    ("uploads", "", "uploads of others about this star that were at hand (uploads.csv)"), ("look", "", "what a person should look at on the sheet of this planet"), ("sheet", "", "its page in sheets.pdf"))
STARS = (("star", "", "name of the star"), ("tic", "", "number in the TESS Input Catalog"), ("gaia_dr4", "", "source_id in Gaia DR4"), ("gaia_dr3", "", "source_id in Gaia DR3"), ("epic", "", "number in the K2 catalogue"), ("kic", "", "number in the Kepler catalogue"), ("ra", "deg", "right ascension"), ("dec", "deg", "declination"),
         ("tess_mag", "mag", "brightness for TESS"), ("ruwe", "", "how well one star fits the astrometry of Gaia"), *((f"{k}{e}", u, f"{w}{m}") for k, u, w in (("distance", "pc", "distance"), ("temperature", "K", "temperature"), ("radius", "R_Sun", "radius"), ("mass", "M_Sun", "mass"), ("density", "g/cm3", "density")) for e, m in (("", ""), ("_plus", ", upper error"), ("_minus", ", lower error"))),
         ("temperature_from", "", "from what the temperature follows"), ("planets", "", "validated planets in this catalogue"))
ODDS = (("signal", "", "name of the candidate"), ("run", "", "main: the odds that this catalogue prints; without uploads: for planets of part 2, the same without any upload of others"), ("cause", "", "what else could make the dip"), ("share", "", "its share of the probability"))
LIGHT = (("star", "", "name of the star"), ("telescope", "", "telescope"), ("sector", "", "sector, campaign or quarter"), ("maker", "", "who made the light curve"), ("cadence", "s", "time between two measurements"), ("file", "", "name of the file in the archive"))
UPLOADS = (("star", "", "name of the star"), ("kind", "", "image, spectrum or ground light curve"), ("uploader", "", "account at ExoFOP"), ("telescope", "", "telescope"), ("instrument", "", "instrument"), ("filter", "", "filter"), ("date", "", "day of the observation (UT)"), ("tag", "", "tag of the upload at ExoFOP"),
           ("note", "", "note of the uploader, often with the leader of the programme"), ("used_for", "", "what it was used for here"))
EXAMINED = (("signal", "", "name of the candidate"), ("star", "", "name of the star"), ("end", "", "VALIDATED, STOPPED: a rule does not hold, WAITS: an archive owes an answer, ERROR: a fault of the programs, OPEN: not yet at the end"), ("stage", "", "where it ended"), ("why", "", "the rule or the reason"))
TABLES = dict(planets=COLUMNS, stars=STARS, odds=ODDS, light=LIGHT, uploads=UPLOADS, examined=EXAMINED)


def look_at(p, v, row):
    """What the programs let pass and a person should look at all the same. No verdict hangs on it."""
    out = []
    if row["on_target"] is not None and row["on_target"] < .5:
        some = p.get("sources") or []
        me, other = next((x for x in some if x["target"]), None), max((x for x in some if not x["target"]), key=lambda x: x["chance"], default=None)
        ratio = math.exp(min(50, other["ln_like"]-me["ln_like"])) if me and other else None    # what the pixels alone say. The rest of the chance is how often such stars make such dips
        out.append(f"the pixels cannot tell the star from another one {other['arcsec']:.1f} arcsec away, which fits them {ratio:.2g} times as well; the odds decide" if ratio else f"the pixels do not single out the star ({row['on_target']:.2f})")
    if row["neighbours_left"] and (row["on_target"] is None or row["on_target"] < .99):    # where all stars were asked together and the target won, the ones that could not be excluded one by one are answered
        out.append(f"{row['neighbours_left']:.0f} known neighbour{'s' if row['neighbours_left'] > 1 else ''} not excluded by the pixels")
    if row["odd_even"] is not None and row["odd_even"] > 2:
        out.append(f"odd and even transits differ by {row['odd_even']:.1f} sigma")
    for r in v["rules"]:
        if not r.get("decides", True) and r["state"] == verdict.NO:
            out.append(f"{r['rule']}: {r['why'][:110]}")
    if row["transits"] is not None and row["transits"] <= 3:
        out.append(f"only {row['transits']:.0f} transits")
    if (row["family"] or 1) > 1 and (row["fpp_single"] or 0) >= verdict.FPP:
        out.append("passes only with the other planets of its star")
    return "; ".join(out)


def three(d, key, to):
    return {to: val(d, key), f"{to}_plus": val(d, key, "err_plus"), f"{to}_minus": val(d, key, "err_minus")}


def basis(record, number):
    """From which files is this planet printed? (record, its verdict, what the twin says). If it holds without any upload of others, its numbers, its sheet and its star are those of the twin: a part of the catalogue that rests on nobody's
    data may not print a value that does."""
    record = Path(record)
    said = (verdict.read(record.parent/ALONE/record.name/"alone.json") or {}).get("signals", {}).get(number)
    if not said:
        gone = stripped(page_of(record)[1])[1]
        said = dict(state="NO UPLOADS" if not gone else "NOT ASKED" if touched(record, gone) else "NONE USED")
    twin_ = record.parent/ALONE/record.name
    from_ = twin_ if said["state"] == "VALIDATED" else record
    return from_, verdict.read(from_/"verdict.json")["signals"][number], said


def planet_row(folder, record, line, v):
    n, whole = line["number"], record
    record, v, sheet_alone = basis(record, n)
    p, odds, data = verdict.read(record/f"planet_{n}.json"), verdict.read(record/f"fpp_{n}.json"), verdict.read(record/"data.json") or {}
    kind, curves = bulk.rests_on(data)
    x = (p.get("explained") or {})
    exam, why = exam_of(line, whole)
    who, when, name = first_listed(record, n)
    limits, _ = companions(record, odds)
    listed = next((s.get("period") for s in (verdict.read(record/"signals.json") or {}).get("signals", []) if str(s.get("number")).zfill(2) == n), None)
    o = v["odds"]
    row = dict(signal=line["signal"], star=line["star"], tic=line.get("tic"), part=1 if sheet_alone["state"] in FREE else 2, telescope="+".join(sorted({s["name"].split()[0] for s in p.get("sectors", [])})) or kind, light="; ".join(f"{k} x{c}" for k, c in curves.items()),
               **three(p, "period", "period"), **three(p, "epoch", "epoch"), **three(p, "duration", "duration"), **three(p, "depth", "depth"), **three(p, "radius_ratio", "radius_ratio"), **three(p, "impact_parameter", "impact"), **three(p, "planet_radius", "radius"),
               orbit=val(p, "orbit_au"), insolation=val(p, "insolation"), temperature=val(p, "temperature"), transits=val(p, "transits_watched") or val(p, "transits_used"), signal_noise=verdict.strength(p)[0], odd_even=val(p, "odd_even_sigma"), second_dip_chance=val(p, "eclipse_chance"),
               period_listed=listed, period_word=corrected(line, record, n), period_wrong=o.get("wrong_period"), second_program="yes" if (x.get("honest") or {}).get("second_opinion") else "no", exam=exam, exam_why=why,
               on_target=val(p, "source_target"), offset=val(p, "offset"), offset_err=val(p, "offset", "err_plus"), neighbours_left=val(p, "neighbours_not_excluded"), fpp=o["used"], fpp_upper=o["upper"], fpp_single=o["alone"], family=o.get("factor"), nfpp=val(odds, "nfpp_plain"),
               alone=sheet_alone["state"], alone_fpp=sheet_alone.get("fpp"), alone_nfpp=sheet_alone.get("nfpp"), companion_limits=limits, listed_first_by=who, listed_since=when, listed_as=name, uploads=len(uploads_of(whole, n, whole == record)))
    image_rights.page_inputs(record, odds, [verdict.read(record/name) or {} for name in ("followup.json", f"followup_{n}.json")])
    if odds.get("image_sources"):
        row["image_odds"] = dict(image_sources=odds["image_sources"], depends_on=odds["depends_on"])
    row["look"] = look_at(p, v, row)
    return row


def star_row(record, line, planets):
    who, s, cat = verdict.read(record/"identity.json") or {}, verdict.read(record/"star.json"), verdict.read(record/"catalogues.json") or {}
    _, ruwe = companions(record, None)
    one = lambda x: ";".join(map(str, x)) if isinstance(x, list) else x
    how = str(val(s, "star_temperature", "how") or "")
    return dict(star=line["star"], tic=who.get("tic"), gaia_dr4=who.get("gaia_dr4_source_id"), gaia_dr3=who.get("gaia_dr3_source_id"), epic=one(who.get("epic")), kic=one(who.get("kic")), ra=who.get("ra_deg"), dec=who.get("dec_deg"), tess_mag=who.get("tess_mag"), ruwe=ruwe,
                **{f"{k}{e}": val(s, f"star_{k}", part) for k in ("distance", "temperature", "radius", "mass", "density") for e, part in (("", "value"), ("_plus", "err_plus"), ("_minus", "err_minus"))},
                temperature_from=how+(f" ({val(s, 'star_temperature', 'source')})" if "spectr" in how else ""), planets=planets)


CAUSES = {"TP": "a planet of the star itself", "EB": "an eclipsing pair: the star itself and a companion", "PTP": "a planet of the star, which has an unseen companion", "PEB": "an eclipsing pair with a third star", "STP": "a planet of an unseen companion", "SEB": "an eclipsing pair that is an unseen companion",
          "DTP": "a planet of the star, with a star behind it in the light", "DEB": "an eclipsing pair, with a star behind it in the light", "BTP": "a planet of a star behind", "BEB": "an eclipsing pair behind", "neighbours": "a known neighbour"}
NOT_THIS = ("TP", "PTP", "DTP")    # a planet of the target all the same: they do not count against it


def odds_rows(signal, odds, run):
    out = []
    for k, w in CAUSES.items():
        some = [val(odds, f"share_{k}"), val(odds, f"share_{k}x2P")]
        if some[0] is not None:
            out.append(dict(signal=signal, run=run, cause=w, share=sum(x or 0 for x in some)))
    return out


def light_rows(record, star):
    data = verdict.read(record/"data.json") or {}
    return [dict(star=star, telescope=f["mission"], sector=f.get("no"), maker=f["maker"], cadence=f.get("cadence_s"), file=f["name"]) for f in data.get("files", []) if f["what"] == "light curve" and not f.get("error")]


def write(path, columns, rows):
    form = lambda x: "" if x is None else f"{x:.10g}" if isinstance(x, float) else x
    with Path(path).open("w", newline="") as f:
        w = csv.DictWriter(f, [c[0] for c in columns], lineterminator="\n")
        w.writeheader()
        w.writerows({c[0]: form(r.get(c[0])) for c in columns} for r in rows)


# ---------------------------------------------------------------- one page for each planet
def pm(d, key, form, unit=""):
    v, up, down = (val(d, key, k) for k in ("value", "err_plus", "err_minus"))
    if v is None:
        return "not measured"
    if up is None or down is None:
        return f"{v:{form}}{unit}"
    err = max(up, down, 1e-300)
    n = max(0, 1-math.floor(math.log10(err)))
    return f"{v:.{n}f} ± {err:.{n}f}{unit}" if abs(up-down) < .15*err else f"{v:.{n}f} +{up:.{n}f} −{down:.{n}f}{unit}"


def rows_in(path):
    with Path(path).open(newline="") as f:
        return [{k: num_text(v) for k, v in r.items()} for r in csv.DictReader(f)]


def sheet(record, row, v, number, page):
    n = number
    p, odds, star = verdict.read(record/f"planet_{n}.json"), verdict.read(record/f"fpp_{n}.json"), verdict.read(record/"star.json")
    fold, model = (rows_in(record/f"planet_{n}_{k}.csv") for k in ("fold", "model"))
    kept = [t for t in p.get("transits", []) if t.get("state") == "kept" and t.get("depth_ppm") is not None and t.get("depth_err_ppm")]
    pair = lambda k: [val(p, k), val(p, k, "err_plus")] if val(p, k) is not None and val(p, k, "err_plus") is not None else None
    word = next((c["why"] for c in p.get("checks", []) if c["what"] == "which star loses the light"), next((c["why"] for c in p.get("checks", []) if "lost light comes" in c["what"]), ""))
    offset = dict(ra=val(p, "offset_ra"), dec=val(p, "offset_dec"), ra_err=val(p, "offset_ra", "err_plus"), dec_err=val(p, "offset_dec", "err_plus")) if val(p, "offset_ra") is not None and val(p, "offset_dec", "err_plus") else None
    others = [o for o in odds_rows(row["signal"], odds, "main") if not any(o["cause"] == CAUSES[k] for k in NOT_THIS)]
    alone_ = {"NO UPLOADS": "nobody uploaded anything", "NONE USED": "none was opened", "NOT ASKED": "not worked out", "VALIDATED": "all numbers here are without them"}.get(row["alone"], f"FPP {row['alone_fpp']:.2g}, {row['alone'].lower()}" if row["alone_fpp"] is not None else row["alone"].lower())
    if row.get("image_odds"):
        alone_ = f"Without any image the chance of another cause is {image_rights.without(odds)}."
    values = [("Period (days)", pm(p, "period", ".6f")), ("Middle of a transit (BJD, TDB)", pm(p, "epoch", ".4f")), ("Length (hours)", pm(p, "duration", ".2f")), ("Depth (ppm)", pm(p, "depth", ".0f")), ("Radius (Earth radii)", pm(p, "planet_radius", ".2f")), ("Where it crosses (0 centre, 1 edge)", pm(p, "impact_parameter", ".2f")),
              ("Star: temperature (K)", pm(star, "star_temperature", ".0f")), ("Star: radius (Suns)", pm(star, "star_radius", ".2f")), ("Signal over noise, as measured", f"{row['signal_noise']:.1f}" if row["signal_noise"] else "not measured"), ("Chance of a second dip by noise", f"{row['second_dip_chance']:.2g}" if row["second_dip_chance"] is not None else "not asked"),
              ("Chance that the period is another one", f"{row['period_wrong']:.2g}" if row["period_wrong"] is not None else "not asked"), ("Second program settles it too", row["second_program"]), ("Chance of another cause (FPP)", f"{row['fpp']:.2g}"+(f" (alone {row['fpp_single']:.2g})" if (row["family"] or 1) > 1 else "")), ("Part of known neighbours (NFPP)", f"{row['nfpp']:.2g}" if row["nfpp"] is not None else "-"), ("Without uploads of others", alone_)]
    listed = f"{row['listed_first_by']}, {row['listed_since'] or 'date not given'}, as {row['listed_as']}. {row['period_word'][0].upper()+row['period_word'][1:]}"+(f" ({row['period_listed']:.7g} d)." if row["period_listed"] else ".")
    notes = [("To look at", row["look"] or "Nothing that the programs would point at."), ("Place of the light", re.sub(r"\s+", " ", word)[:420] or "Not measured."), ("Light and exam", f"{row['light']}. {row['exam'][0].upper()+row['exam'][1:]}: {row['exam_why']}."),
             ("Unseen companions", (row["companion_limits"] or "no limit")+"."), ("First listed by (in the lists I searched)", listed)]
    s = star_line(record, row)
    return dict(signal=row["signal"], star=s, part="uses cited images" if row.get("image_odds") else "part 1: holds without any upload of others" if row["part"] == 1 else "part 2: not shown to hold without uploads of others", sheet=page, foot=f"Drawn by tools/volume from the record of {row['star']}. Validated is a statement about odds: no mass was measured.",
                fold=dict(x=[r["hours"] for r in fold], y=[r["flux_ppm"] for r in fold], e=[r["err_ppm"] for r in fold]), model=dict(x=[r["hours"] for r in model], y=[r["flux_ppm"] for r in model]), transits_n=f"{row['transits']:.0f}",
                transits=[dict(n=t["n"], depth=t["depth_ppm"], err=t["depth_err_ppm"]) for t in kept], odd=pair("depth_odd"), even=pair("depth_even"), odd_even=row["odd_even"],
                sky=dict(stars=[dict(ra=x["ra"], dec=x["dec"], chance=x["chance"], target=x["target"]) for x in p.get("sources") or []], offset=offset, word=word), odds=sorted(others, key=lambda o: -o["share"]), values=values, notes=notes)


def star_line(record, row):
    who, s = verdict.read(record/"identity.json") or {}, verdict.read(record/"star.json")
    bits = [f"TIC {row['tic']}" if row["tic"] and not str(row["star"]).startswith("TIC") else "", f"Gaia DR4 {who.get('gaia_dr4_source_id')}" if who.get("gaia_dr4_source_id") else "", f"{val(s, 'star_distance'):.0f} pc" if val(s, "star_distance") else "", f"TESS magnitude {who['tess_mag']:.2f}" if who.get("tess_mag") else "", row["telescope"]]
    return "  ·  ".join(b for b in bits if b)


# ---------------------------------------------------------------- what was examined, and the text
STEP = (("star", "the star is known and shows no companion"), ("size", "smaller than 8 Earth radii"), ("agreement", "period settled, and by the second program too"), ("gates", "every rule on light, pixels and star"), ("earlier", "odds, and no word of others against it"))


LIST_OF = {"KOI": "Kepler", "EPIC": "K2"}    # by the name of a signal: from which telescope's list it is


def examined(folders, good):
    """Every signal of the lists once, with where it ended. A signal in several folders counts with its last line, a validated one with that."""
    out = {}
    for folder in folders:
        for x in bulk.last_lines(folder).values():
            out[x["signal"]] = x
    names = {t[2]["signal"] for t in good}
    said = lambda x: "VALIDATED" if x["signal"] in names else "OPEN" if x["end"] == "PASSED" else x["end"]
    return [dict(signal=x["signal"], star=x["star"], end=said(x), stage=x["stage"], why="" if x["signal"] in names else x.get("why")) for x in sorted(out.values(), key=lambda x: natural(x["signal"]))]


def funnel(rows):
    out = [("signals examined", len(rows))]
    for stage, words_ in STEP:
        k = bulk.STAGES.index(stage)
        out.append((words_, sum(r["end"] == "VALIDATED" or bulk.STAGES.index(r["stage"]) > k or r["end"] == "OPEN" and bulk.STAGES.index(r["stage"]) >= k for r in rows)))
    out[-1] = ("validated: all of it", sum(r["end"] == "VALIDATED" for r in rows))
    return out


ORDER = lambda t: (["TESS", "K2", "Kepler"].index(t) if t in ("TESS", "K2", "Kepler") else 9, t)
KEYS = {"TESS": ["Ricker2015"], "K2": ["Howell2014"], "Kepler": ["Borucki2010"]}
MONTH = "January February March April May June July August September October November December".split()


def say_day(d=None):
    d = d or datetime.date.today()
    return f"{d.day} {MONTH[d.month-1]} {d.year}"


def number_word(n):
    return {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}.get(n, str(n))


def plural(n, one, many=None):
    return f"{number_word(n)} {one if n == 1 else many or one+'s'}"


def rule_table(telescopes):
    """The rules that decide, with their limits and sources, from rulebook.py: one line each."""
    import rulebook
    from words import esc
    out = []
    ask = (("at least three transits", "Transits seen", "3, or 2 that are alike"), ("the signal is", "Signal over its formal noise", "7"), ("odd and even", "Odd against even transits (sigma)", None), ("no second eclipse", "Second dip", "none, or below a tenth"), ("no other period", "Chance of a wrong period", "0.01"),
           ("the part of known", "Part of known neighbours (NFPP)", "0.001"), ("the chance of another", "Chance of another cause (FPP)", "0.015"), ("it is smaller", "Radius (Earth radii)", "8"), ("the star shows", "RUWE of Gaia", "1.4"), ("a sharp image", "Star in a sharp image, nearer than", "1.5 arcsec"))
    for start, name, limit in ask:
        by = next(b for h, b in rulebook.RULES if h.startswith(start))
        best = {t: rulebook.choose(by.get(t) or [])[0] for t in telescopes}
        if limit is None:
            limit = ", ".join(f"{b['limit']:.0f} ({t})" for t, b in best.items() if b and b["limit"])
        keys = list(dict.fromkeys(b["paper"] for b in best.values() if b))
        out.append([esc(name), esc(limit), "\\citet{"+"}, \\citet{".join(keys)+"}" if keys else "ours"])
    return out


def text(rows, stars, seen, uploads, exams, title, signature):
    """The paper. Every number comes from the tables. What the programs did not do stands in it as not done."""
    from words import esc
    import short
    n, tel = len(rows), sorted({r["telescope"] for r in rows}, key=ORDER)
    images, refs = image_rights.paper((r["signal"], r.get("image_odds", {})) for r in rows)
    one, two = [r for r in rows if r["part"] == 1], [r for r in rows if r["part"] == 2]
    kinds = {t: [r for r in rows if r["telescope"] == t] for t in tel}
    exam = [r for r in rows if r["exam"].startswith(("certified", "covered"))]
    fixed = [r for r in rows if r["period_word"] != "as listed"]
    fam = [r for r in rows if (r["family"] or 1) > 1]
    look = [r for r in rows if r["look"]]
    law = json.loads((HERE/"period_law.json").read_text())
    pct = lambda x: f"{100*x:.2g}"
    small = lambda x: "below $10^{-5}$" if x is not None and x < 1e-5 else "-" if x is None else f"{x:.2g}" if x >= 1e-3 else f"${float(f'{x:.1e}'.split('e')[0]):.1f}\\times10^{{{int(f'{x:.1e}'.split('e')[1])}}}$"
    radius = sorted(r["radius"] for r in rows)
    by_who = {}
    for r in rows:
        w = re.sub(r" \(.*", "", r["listed_first_by"] or "a list")
        by_who.setdefault("community candidates of ExoFOP" if "community" in (r["listed_first_by"] or "") else w, []).append(r)
    who = "; ".join(f"{esc(k)} ({len(v)})" for k, v in sorted(by_who.items(), key=lambda x: -len(x[1])))
    E2, E3, PL, OD = exams["period"], exams.get("period_exam3"), exams["place"], exams["odds"]
    two_say = f"{number_word(len(two)).capitalize()} more, in part 2, {'was' if len(two) == 1 else 'were'} not shown to hold without them." if two else "None needs them."
    if E2["state"] == "passed":
        exam_say = f"In {E2['name']} {E2['asked']}. {E2['stars_released']} stars got a period, and {E2['stars_wrong']} of them a wrong one."
    else:
        exam_say = f"{E2['name'].capitalize()} asks whether that correction is enough, with {E2['limit']}: {E2['asked']}. Its result was not in when this text was made, so no period here is called certified by it."
    if E3 and E3.get("state") == "passed":
        p3 = E3["parts"]
        t3, k2_3, kp3 = p3["tess"], p3["k2"], p3["kepler"]
        exam_tail = (
            f" In exam 3 (29 December 2026, all six Holm tests passed at 0.025 for C and 0.025 for C2), "
            f"TESS mixed and full-image light had {t3['C']['stars_wrong']} of {t3['C']['stars_released']:,} wrong for C ({t3['C2']['stars_wrong']} of {t3['C2']['stars_released']:,} for C2), "
            f"K2 had {k2_3['C']['stars_wrong']} of {k2_3['C']['stars_released']:,} wrong for C ({k2_3['C2']['stars_wrong']} of {k2_3['C2']['stars_released']:,} for C2), "
            f"and Kepler had {kp3['C']['stars_wrong']} of {kp3['C']['stars_released']:,} wrong for C ({kp3['C2']['stars_wrong']} of {kp3['C2']['stars_released']:,} for C2). "
            f"Between 1 and 50~per cent (held back, not released), stated chances understate true errors on TESS "
            f"({t3['calibration_1_to_50']['C']['actual_wrong']} wrong vs {t3['calibration_1_to_50']['C']['stated_wrong']:.1f} stated for C; "
            f"{t3['calibration_1_to_50']['C2']['actual_wrong']} vs {t3['calibration_1_to_50']['C2']['stated_wrong']:.1f} for C2) "
            f"and strongly on K2 ({k2_3['calibration_1_to_50']['C']['actual_wrong']} vs {k2_3['calibration_1_to_50']['C']['stated_wrong']:.1f}; "
            f"{k2_3['calibration_1_to_50']['C2']['actual_wrong']} vs {k2_3['calibration_1_to_50']['C2']['stated_wrong']:.1f}), "
            f"while on Kepler they slightly overstate for C ({kp3['calibration_1_to_50']['C']['actual_wrong']} vs {kp3['calibration_1_to_50']['C']['stated_wrong']:.1f}) "
            f"and fit closely for C2 ({kp3['calibration_1_to_50']['C2']['actual_wrong']} vs {kp3['calibration_1_to_50']['C2']['stated_wrong']:.1f}). "
            f"{number_word(len(exam)).capitalize()} of the {n}~planets are covered by a passed exam around stars inside its edges."
        )
    else:
        exam_tail = f" The exam was made for {E2['light']}. {number_word(len(exam)).capitalize()} of the {n}~planets rest on that light or are settled by it alone, around stars like those of the exam{', and will be covered if it is passed' if E2['state'] != 'passed' and exam else ''}. For the others, from the full images of TESS, from K2 or from Kepler, no such exam has been held."
    span = lambda some: f"{min(some):.1f} to {max(some):.1f}"
    shown = sorted(rows, key=lambda r: (r["part"], natural(r["signal"])))
    err = lambda r, k, f: f"${r[k]:{f}}^{{+{r[k+'_plus']:{f}}}}_{{-{r[k+'_minus']:{f}}}}$" if r[k] is not None and r[k+"_plus"] is not None else "-"
    lines = "\n".join(" & ".join([esc(r["signal"]), str(r["part"]), f"{r['period']:.5f}", err(r, "radius", ".2f"), f"{r['transits']:.0f}", small(r["period_wrong"]), small(r["fpp"]), small(r["nfpp"]) if r["nfpp"] else "0", esc(re.sub(r" \(.*", "", r["listed_first_by"] or "-"))])+"\\\\" for r in shown[:40])
    left = f" The first 40 of {n} are printed." if n > 40 else ""
    rules_ = "\n".join(" & ".join(x)+"\\\\" for x in rule_table(tel))
    files = "\n".join(f"\\item \\texttt{{{esc(k)}.csv}}: {esc(w)} ({len(TABLES[k])} columns)." for k, w in (("planets", "one line for each planet, with errors, listed period, chances, place of the light, and who listed it first"), ("stars", "one line for each star"), ("odds", "each other cause with its share"),
                      ("light", "each light curve that was used"), ("uploads", "each upload of others: account, instrument, day, and what it was used for"), ("examined", "every signal that was examined and the rule that ended it")))
    fixes = f"The light corrects {plural(len(fixed), 'listed period')}: "+"; ".join(f"{esc(r['signal'])} ({r['period_listed']:.6g} to {r['period']:.6g}~days)" for r in fixed[:8] if r["period_listed"])+("; and more in the table" if len(fixed) > 8 else "")+"." if fixed else "Every listed period was found again."
    seen_by = sorted({u["uploader"] for u in uploads if u["star"] in {r["star"] for r in two} and u["uploader"] and not re.match(r"seen, not|looked at", u["used_for"])})
    A = short.AUTHOR
    doubles = f"{number_word(len(fam)).capitalize()} {'planet passes' if len(fam) == 1 else 'planets pass'} only with the argument that signals of a star with several are seldom false \\citep{{Lissauer2012,Guerrero2021,Christiansen2022}}, and the column \\texttt{{family}} says which. " if fam else ""
    if images:
        without = "without uncited uploads"
        upload_notes = "Part 1 excludes other uploads. Part 2 may rely on other uploads."
        upload_notes += "".join("\n\n"+esc(line) for line in images)
        if refs:
            upload_notes += "\n\n\\subsection*{Image references}\n" + "\n\n".join(map(esc, refs.values()))
    else:
        without = "without anything that other observers uploaded about the star"
        upload_notes = f"""ExoFOP asks that the owner of uploaded data is contacted before they are used. So each planet was asked twice. The second time the programs saw a page of ExoFOP from which every image, spectrum, light curve from the ground, value and note of a user had been taken out. Part~1 are the {len(one)}~planets that are validated then too, or for which nothing of the kind was opened. Every number that is printed for them comes from that second run. The uploads were only looked at to see whether one speaks against a planet. Part~2 {"is the other one" if len(two) == 1 else "are the other "+str(len(two)) if two else "is empty"}. {f"They rest on data of these accounts of ExoFOP: {esc(', '.join(seen_by))}." if seen_by else ""} \\texttt{{uploads.csv}} names every upload, also those that were not used. A candidate that a user listed is credited by name, but its values were not used."""
    body = f"""\\section{{Summary}}
\\textbf{{Context:}} Lists of planet candidates hold thousands of repeating dips that nobody has settled. Most papers settle one star at a time.

\\textbf{{Question:}} Which of these dips are planets, if one program asks the same questions of each?

\\textbf{{Finding:}} Of {seen[0][1]}~signals examined, {n}~pass every rule for a statistically validated planet, around {len(stars)}~stars. Their radii go from {span(radius)}~Earth radii. {f"{number_word(len(one)).capitalize()} of them {'holds' if len(one) == 1 else 'hold'} {without}. {two_say}" if one else "None was shown to hold without what other observers uploaded about the star."} Validated means that every other known cause is very unlikely. {short.CAVEAT}

\\textbf{{Key evidence:}}
\\begin{{itemize}}
\\item Each period was found in the light by a program that was not told the listed one. The chance that it is wrong is below 1~per cent for each planet, by a correction learned from {law['signals']:,} answers whose truth was known, of which {law['wrong']} were wrong.
\\item The chance of another cause is below 1.5~per cent, and the part of known neighbours in it below 0.1~per cent \\citep{{Giacalone2021}}.
\\item All neighbours in the field were asked together which one loses the light. In a test on {PL['planets']}~planets and {PL['false']}~signals known to come from a neighbour, {number_word(PL['planets_wrong']+PL['false_wrong'])} of the answers {'was' if PL['planets_wrong']+PL['false_wrong'] < 2 else 'were'} wrong and {PL['planets']-PL['planets_right']-PL['planets_wrong']+PL['false']-PL['false_right']-PL['false_wrong']} left open.
\\end{{itemize}}

\\section{{Candidates}}
The signals come from public lists: the TESS Objects of Interest \\citep{{Guerrero2021}}, the community candidates of ExoFOP \\citep{{ExoFOP5}}, and the candidates of Kepler and K2 at the NASA Exoplanet Archive \\citep{{Akeson2013}}. A list gives a place to look. Everything that is said here about a planet was measured again. The first to list the {n}~planets were: {who}. The table names them planet by planet. {'This is a sample drawn at random from the lists, and not all of them.' if signature.get('sample') else ''}

\\begin{{figure}}[!ht]\\centering\\includegraphics[width=0.86\\textwidth]{{figures/funnel.pdf}}\\caption{{How many signals are left after each question. A signal ends at the first rule it does not pass, and \\texttt{{examined.csv}} names that rule for each. Ending there does not mean that it is no planet. {signature['open']}}}\\end{{figure}}

\\section{{Method}}
\\begin{{enumerate}}
\\item \\textbf{{Star.}} Distance, motion and signs of a companion come from Gaia DR4 \\citep{{Gaia2026}}. Temperature, radius and mass follow from the colours and tested relations \\citep{{Torres2010,Mann2015,Mann2019}}.
\\item \\textbf{{Period.}} The program proposes every explanation of all dips of a star, with planets, single dips and waves, and weighs them against each other. It is not told what is listed. A second program with older rules works blind on the same light.
\\item \\textbf{{Chance of a wrong period.}} The equation alone is too sure of itself. So planets were planted into the real light of {law['stars']}~stars, and the chance is corrected by how often such answers were wrong. A period passes if it is settled and its corrected chance is below 0.01 \\citep{{Burke2019}}.
\\item \\textbf{{Transits.}} All transits are fitted together, with the density of the star as prior. Odd and even ones are compared, and a second dip is searched at every phase.
\\item \\textbf{{Place.}} The images during the dips are held against what each known star would do to them if it were the source.
\\item \\textbf{{Odds.}} TRICERATOPS \\citep{{Giacalone2021}} weighs a planet against eclipsing pairs and planets of other stars, a million systems for each cause and at least 20~runs. Companions that Gaia would have shown are taken out, by a law measured on pairs that images have seen twice. The likelihood is that of equation~16 of \\citet{{Giacalone2021}}. The published program adds a term that favours bright stars, and that is undone.
\\item \\textbf{{Earlier work.}} About forty lists and archives were searched for each star. What others have confirmed, validated or refuted is left out here.
\\end{{enumerate}}

\\begin{{table}}[H]\\centering\\small\\renewcommand{{\\arraystretch}}{{1.2}}\\caption{{The rules that decide. Each has the limit of a published source.}}
\\sbox0{{\\begin{{tabular}}{{lll}}\\toprule
 & Limit & Source\\\\\\midrule
{rules_}
\\bottomrule\\end{{tabular}}}}\\ifdim\\wd0>\\linewidth\\resizebox{{\\linewidth}}{{!}}{{\\usebox0}}\\else\\usebox0\\fi\\end{{table}}

\\section{{How often is the program wrong?}}
\\textbf{{Periods.}} {exam_say}{exam_tail}

\\textbf{{Place of the light.}} On {PL['planets']}~planets with a measured mass and {PL['false']}~signals that observers traced to a neighbour, the program was right {PL['planets_right']} and {PL['false_right']}~times and {'never wrong' if not PL['planets_wrong']+PL['false_wrong'] else f"wrong {PL['planets_wrong']} and {PL['false_wrong']}~times"} ({PL['note']}). The rest it left open.

\\textbf{{Odds.}} Of {OD['false']}~signals that are known to be pairs of stars, {OD['false_pass']} pass the limits of the odds. Of {OD['planets']}~planets with a measured mass, {OD['planets_pass']} do. So the odds alone let some false signals through, and the other rules have to catch them.

\\section{{Results}}
\\begin{{figure}}[!ht]\\centering\\includegraphics[width=0.92\\textwidth]{{figures/planets.pdf}}\\caption{{The {n}~validated planets. Open marks: planets of part~2.}}\\end{{figure}}
{fixes} {doubles}

\\begin{{table}}[!ht]\\centering\\footnotesize\\renewcommand{{\\arraystretch}}{{1.25}}\\setlength{{\\tabcolsep}}{{3.6pt}}\\caption{{The validated planets.{left} First listed means first in the lists I searched. All columns are in \\texttt{{planets.csv}}.}}
\\sbox0{{\\begin{{tabular}}{{lcccccccl}}\\toprule
 & Part & Period (d) & Radius ($R_\\oplus$) & Transits & Wrong period & FPP & NFPP & First listed by\\\\\\midrule
{lines}
\\bottomrule\\end{{tabular}}}}\\ifdim\\wd0>\\linewidth\\resizebox{{\\linewidth}}{{!}}{{\\usebox0}}\\else\\usebox0\\fi\\end{{table}}

\\section{{What rests on the work of other observers}}
{upload_notes}

\\section{{What is not claimed}}
\\begin{{itemize}}
\\item No mass was measured. A validated planet is not a confirmed one \\citep{{Lafarga2026}}, and some validated planets of the past turned out to be stars \\citep{{Cabrera2017}}.
\\item The rules allow each planet a chance of up to 1.5~per cent to be something else. Summed over the table, the calculated chances give {sum(r['fpp'] or 0 for r in rows):.2f}~planets that are none, and {sum(r['period_wrong'] or 0 for r in rows):.2f}~wrong periods.
\\item This is no census. Which signals pass depends on the brightness of the star and on what was observed, so rates of planets cannot be read from it.
\\item A signal that did not pass is not refuted.
\\item {f"{number_word(len(look)).capitalize()} planets have a note for the reader in the column " if len(look) != 1 else "One planet has a note for the reader in the column "}\\texttt{{look}}, such as few transits or a neighbour that the pixels leave possible. {signature.get('eye') or 'No person has looked at the sheets yet.'}
\\item The work has not been peer reviewed.
\\end{{itemize}}

\\section{{Tables and sheets}}
\\begin{{itemize}}
{files}
\\item \\texttt{{columns.csv}}: what each column means, with its unit.
\\item \\texttt{{sheets.pdf}}: one page for each planet, with the folded light, single transits, place of the light, odds and values. Figure~3 is one of them.
\\end{{itemize}}

\\begin{{figure}}[p]\\centering\\includegraphics[width=0.98\\textwidth]{{figures/example.pdf}}\\caption{{The sheet of one planet.}}\\end{{figure}}

\\textbf{{Use of AI.}} Programs wrote this text from the tables. Claude and Gemini models wrote those programs, ran them and checked each other. Every number is copied from the data files by a program. {signature.get('eye') or 'What the author checked in person has not been written down yet.'}

\\textbf{{Credits.}} This work uses public data of {', '.join(f"{t} \\citep{{{KEYS[t][0]}}}" for t in tel if t in KEYS)} from the Mikulski Archive for Space Telescopes, of the Gaia mission of the European Space Agency, and of the NASA Exoplanet Archive. This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; DOI: 10.26134/ExoFOP5) website, which is operated by the California Institute of Technology, under contract with the National Aeronautics and Space Administration under the Exoplanet Exploration Program.
"""
    head = short.HEAD.replace("PLAINTITLE", title).replace("TITLE", title).replace("AUTHOR", esc(A["name"])).replace("DATE", say_day()).replace("FOOT", esc(signature.get("foot") or ""))
    return head+body+"\n\\bibliographystyle{unsrtnat}\n\\bibliography{references}\n\\end{document}\n"


def build(tex, out, say=print):
    """The paper as PDF. References come from the checked store; a key without an entry stops it."""
    import draft
    store = draft.bibs(Path.home()/"Projects/exoplanet.md")
    keys = sorted({k.strip() for m in re.findall(r"\\cite[pt]?\{([^}]*)\}", tex) for k in m.split(",")})
    lost = [k for k in keys if k not in store]
    need(not lost, f"no checked reference for {', '.join(lost)}")
    work = out/"build"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    shutil.copytree(out/"figures", work/"figures")
    (work/"paper.tex").write_text(tex)
    (work/"references.bib").write_text("\n\n".join(store[k] for k in keys)+"\n")
    done = subprocess.run([str(draft.TECTONIC), "--keep-logs", "paper.tex"], cwd=work, capture_output=True, text=True, timeout=900, env={"PATH": "/usr/bin:/bin", "HOME": str(Path.home()), "SOURCE_DATE_EPOCH": "1798000000"})
    need(done.returncode == 0, f"the paper does not build: {pp.ended_why(done.returncode, done.stderr)}")
    for name in ("paper.pdf", "paper.tex", "references.bib"):
        shutil.copyfile(work/name, out/name)
    say(f"  paper.pdf: {(out/'paper.pdf').stat().st_size/1e3:.0f} kB")


def volume(folders, out, telescope=None, title=None, exams=None, sample=False, foot="", say=print):
    """The whole catalogue. Everything in OUT is made anew."""
    out = Path(out).resolve()
    need(not out.exists() or (out/"columns.csv").is_file() or not any(out.iterdir()), f"{out} holds something else")
    (out/"figures").mkdir(parents=True, exist_ok=True)
    good = passed(folders)
    exams = exams or json.loads((HERE/"exams.json").read_text())
    rows = [(planet_row(*t), t) for t in good]
    unpassed = {f"certified by {e['name']}": e["name"] for e in (exams.get("covers") or {}).get("exams", []) if e.get("state") != "passed"}
    if exams["period"]["state"] != "passed":
        unpassed[bulk.CERTIFIED] = exams["period"]["name"]
    if unpassed:    # the bulk run says which periods an exam covers. Whether it was passed is another question
        for r, _ in rows:
            if r["exam"] in unpassed:
                r["exam"] = f"covered by {unpassed[r['exam']]}, whose result is not in yet"
    rows = [(r, t) for r, t in rows if telescope is None or telescope in r["telescope"].split("+")]
    need(rows, "nothing in these folders is validated")
    rows.sort(key=lambda x: (x[0]["part"], natural(x[0]["signal"])))
    sheets, stars, odds, light, uploads = [], {}, [], [], []
    for k, (r, (folder, record, line, v)) in enumerate(rows, 1):
        n = line["number"]
        r["sheet"] = k
        from_, v, said = basis(record, n)
        sheets.append(sheet(from_, r, v, n, k))
        odds += odds_rows(r["signal"], verdict.read(from_/f"fpp_{n}.json"), "main")
        if from_ == record and said["state"] in verdict_words:
            odds += odds_rows(r["signal"], verdict.read(record.parent/ALONE/record.name/f"fpp_{n}.json"), "without uploads")
        if r["star"] not in stars:
            stars[r["star"]] = star_row(from_, line, sum(x["star"] == r["star"] for x, _ in rows))
            light += light_rows(record, r["star"])
            uploads += [dict(u, star=r["star"], **(dict(used_for=NOT_USED) if from_ != record else {})) for u in uploads_of(record, n, from_ == record)]
    seen = [x for x in examined(folders, [t for _, t in rows]) if telescope is None or telescope == LIST_OF.get(x["signal"].split("-")[0].split()[0], "TESS")]
    steps = funnel(seen)
    P = [r for r, _ in rows]
    for name, some in dict(planets=P, stars=list(stars.values()), odds=odds, light=light, uploads=uploads, examined=seen).items():
        write(out/f"{name}.csv", TABLES[name], some)
    with (out/"columns.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("table", "column", "unit", "meaning"))
        w.writerows((t, *c) for t, cols in TABLES.items() for c in cols)
    (out/"sheets.json").write_text(json.dumps(sheets, default=float))
    (out/"figures.json").write_text(json.dumps(dict(planets=[{k: r[k] for k in ("signal", "telescope", "part", "period", "radius", "radius_plus", "radius_minus")} for r in P], funnel=steps), default=float))
    import draft
    done = subprocess.run([str(draft.plotter()), "-B", str(HERE/"sheets.py"), str(out/"sheets.json"), str(out/"sheets.pdf"), str(out/"figures.json"), str(out/"figures")], capture_output=True, text=True, timeout=3600)
    need(done.returncode == 0, f"the sheets could not be drawn: {pp.ended_why(done.returncode, done.stderr)}")
    pick = next((k for k, s in enumerate(sheets, 1) if s["sky"]["offset"] and len(s["transits"]) > 5 and not P[k-1]["look"]), 1)
    subprocess.run(["pdfseparate", "-f", str(pick), "-l", str(pick), str(out/"sheets.pdf"), str(out/"figures/example.pdf")], check=True)
    title = title or f"{len(P)} planets validated by one program in the public light of {short_list(sorted({r['telescope'] for r in P}, key=ORDER))}"
    build(text(P, stars, steps, uploads, exams, title, dict(sample=sample, foot=foot, open=f"{waiting} signals were still under way when this was made." if (waiting := sum(r["end"] in ("OPEN", "WAITS", "ERROR") for r in seen)) else "")), out, say)
    for name in ("sheets.json", "figures.json"):
        (out/name).unlink()
    (out/"README.md").write_text(f"# {title}\n\n"+"\n".join(l.strip() for l in __doc__.split("OUT/", 1)[1].splitlines() if l.strip())+"\n\nNothing here has been published or peer reviewed.\n")
    say(f"{out}: {len(P)} planets of {len(stars)} stars, {sum(r['part'] == 1 for r in P)} in part 1. Nothing was uploaded")
    return P


NOT_USED = "looked at, to see whether it speaks against the planet. No number here rests on it"
verdict_words = ("VALIDATED", "CANDIDATE", "UNDECIDED", "TO BE EXPLAINED", "FALSE POSITIVE")


def short_list(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1])+" and "+names[-1]


def alone_all(folders, workers=2, say=print, again=False):
    """The twins of every star with a validated planet, some at a time."""
    todo = {}
    for folder, record, line, _ in passed(folders):
        todo.setdefault(record, (line["star"], []))[1].append(line["number"])
    with ThreadPoolExecutor(workers) as pool:
        jobs = [pool.submit(alone, r, star, numbers, say, again=again) for r, (star, numbers) in todo.items()]
        out = [j.result() for j in jobs]
    states = [x["state"] for some in out for x in some.values()]
    say(", ".join(f"{states.count(k)} {k}" for k in sorted(set(states))) or "nothing passed")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folder", type=Path, nargs="+")
    ap.add_argument("--alone", action="store_true", help="work out the verdicts without any upload of others")
    ap.add_argument("--again", action="store_true", help="with --alone: also where there is an answer already")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--telescope", choices=("TESS", "K2", "Kepler"))
    ap.add_argument("--title")
    ap.add_argument("--sample", action="store_true", help="the folders are a random sample of the lists, and the text says so")
    ap.add_argument("--foot", default="", help="a line at the foot of every page, for example: Mock-up, not for circulation")
    a = ap.parse_args()
    try:
        if a.alone:
            alone_all(a.folder, a.workers, again=a.again)
        else:
            need(a.out, "say where the catalogue shall go: --out FOLDER")
            volume(a.folder, a.out, a.telescope, a.title, sample=a.sample, foot=a.foot)
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
