"""Many hundred stars by themselves: tools/many LIST.csv FOLDER --bulk [--to settle|gates|odds|earlier] [--workers N]

The same steps as tools/pipe, in the order of their price, and each signal ends at the first one that it does not pass. The list is that of tools/pool (or any with a column signal).

  light      names, MAST observations and catalogues. For new stars the curves wait for the checks below
  star       density and radius, and no sign of a companion
  size       even with the darkest limb a star can have, is it below 8 Earth radii? If not, by Gaia's single speeds of the star, is the chance of more than 30 Jupiter masses below 1.5 per cent?
  period     tools/explain, which is told nothing, settles the listed period; the corrected chance that it is wrong is below 1 per cent; and its second program settles it too
  gates      now the pixels: explain, measure, followup, and every rule of the verdict that needs no odds
  odds       tools/fpp --stop, up to two stars at a time as their gates finish, and the rules that ask for them
  earlier    has somebody settled it? The full search asks forty archives for each star and takes minutes, so it comes last; then the verdict

FOLDER/bulk.jsonl has one line for each signal and each time that something came of it; the last line of a signal counts. `end` is one of
  PASSED     it went through the last stage that was asked for
  STOPPED    a stage did not hold: `stage`, `why`
  WAITS      a question remains open. Archive failures and interrupted workers
             are retried up to --rounds times. A retry limit leaves the signal open.
  ERROR      a fault of ours, never a word about the planet. It is tried again at the next start
A second start goes on where the first one ended, and FOLDER/stop, an empty file, ends it after the stars at work."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
import odds_guard
import csv
from datetime import datetime
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
import time

from core import need
import archives
import beats
import fetch
import image_rights
import ledger
import pipe as pp
import prior
import raw
import settle
import speeds
import together
import verdict
import words

STAGES = ledger.BULK_STAGES
UP_TO = {"settle": 5, "ready": 5, "gates": 7, "odds": 8, "earlier": 9}
WRONG = verdict.PERIOD    # the largest chance of a wrong period, as in the verdict
MEASURED = STAGES.index("measured")
LOCK = threading.Lock()
LOT = 200    # stars that are collected together. One question to Gaia holds 400 (together.MOST), and the disk has to hold the light of a lot
ODDS = ("the chance of another cause", "that is sure", "the part of known neighbours", "the odds were worked out")
COUNTED = ("no neighbour can be the source", "the lost light comes from the star", "a sharp image shows no companion")    # what the pixels leave open the odds can still settle, for they count every neighbour. Only light that is lost 5 sigma away from the star ends it here
DOUBLE = ("the star shows no sign of a companion", "the data are fast enough")    # open until there are odds (companion certainty, or which light the odds fold)
LATER = ("the search for earlier work", "nobody has shown", "others' refereed odds")    # what only the search for earlier work can say
WAIT = ("every archive that was asked",)
EARTH = 109.08    # radii of the Earth in one of the Sun: IAU 2015 resolution B3, 6.957e8 and 6.3781e6 m


def light_enough(record, row, star):
    """What Gaia's single speeds say about the mass of something as large as a brown dwarf, on the clock of the lists: (why it cannot pass, or nothing; the numbers of verdict.weighed or None)."""
    why = speeds.bring(record)
    if why:
        return why, None
    rows = speeds.read((Path(record)/speeds.FILE).read_text())
    why = speeds.usable(((verdict.read(Path(record)/"catalogues.json") or {}).get("gaia_dr4") or {}).get("all_source_rvs"), rows)
    err = lambda k: dict((row.get("values") or {}).get(k) or {}, value=row.get(k))
    planet = dict(values=dict(period=err("period"), epoch=err("epoch")), speeds=[] if why else rows, speeds_say_nothing=why)
    if not (row.get("period") and row.get("epoch")):
        return "the lists give no clock for the speeds of Gaia", None
    got, why = verdict.weighed(planet, star, eccentric=False)
    if not got:
        return why, None
    got = {k: float(f"{v:.3g}") if isinstance(v, float) else v for k, v in got.items()}
    ok = got["limit"] < verdict.MOST and got["above_30"] < verdict.FPP
    return "" if ok else f"by Gaia's single speeds (star mass +1 sigma) the 3-sigma limit is {got['limit']:.1f} Jupiter masses and the chance of more than {verdict.MOST:.0f} is {got['above_30']:.2g}", got


def rows_of(table):
    """The list by stars, in its order: [(name of the star, [its rows])]. Rows without a star are taken by their own name."""
    with Path(table).open(newline="") as f:
        rows = list(csv.DictReader(f))
    out, by_tic, by_name = {}, {}, {}
    for r in rows:
        base = re.sub(r"(?:\.\d+|\s+[b-i])$", "", r["signal"])
        norm = re.sub(r"[^a-z0-9]", "", base.lower())
        tic = r.get("tic") or ""
        kt, kn = by_tic.get(tic) if tic else None, by_name.get(norm)
        key = kt or kn or (tic or norm)
        if kt and kn and kt != kn:
            out[kt].extend(out.pop(kn))
            for d in (by_tic, by_name):
                for k, v in list(d.items()):
                    if v == kn:
                        d[k] = kt
        out.setdefault(key, []).append(r)
        if tic:
            by_tic[tic] = key
        by_name[norm] = key
    return [(re.sub(r"(?:\.\d+|\s+[b-i])$", "", some[0]["signal"]), some) for some in out.values()]


def last_lines(folder):
    f = Path(folder)/"bulk.jsonl"
    out = {}
    for line in f.read_text().splitlines() if f.is_file() else ():
        try:
            x = json.loads(line)
        except ValueError:    # torn by a crash
            continue
        prev = out.get(x["signal"], {})
        if ("exam" not in str(folder) and x.get("end") == "ERROR" and x.get("at")
                and all(x.get(k) == prev.get(k) for k in ("stage", "end", "why", "commit"))):
            x["repeat_errors"] = prev.get("repeat_errors", 1) + int(x["at"] != prev.get("at"))
        out[x["signal"]] = ledger.routed(x) if x.get("stage") else x
    return out


def light_sum(data):
    """Short checksum of the light curve files used, or None."""
    names = sorted(f["name"] for f in (data or {}).get("files", []) if f.get("what") == "light curve" and not f.get("error") and f.get("name"))
    return hashlib.sha256("\n".join(names).encode()).hexdigest()[:16] if names else None


def pixels_word(planet):
    """What the pixels say about which star loses the light, or None. A DIFFERS check is never masked by ON TARGET."""
    if not planet:
        return None
    st, why = verdict.check(planet, r"^which star loses the light$")
    st2, why2 = verdict.check(planet, r"the lost light comes from the star")
    if st == "DIFFERS":
        return f"DIFFERS: {why[:80]}" if why else "DIFFERS"
    if st2 == "DIFFERS":
        return f"DIFFERS: {why2[:80]}" if why2 else "DIFFERS"
    if why:
        return why.split(":")[0].strip()
    if st2:
        return f"{st2}: {why2[:80]}" if why2 else st2
    return None


def rule_detail(rules):
    """Structured details for each failed rule: rule, value, limit, better ('above'|'below'|'none'), room, why, another_cause."""
    out = []
    for x in rules:
        r = x.get("rule") or ""
        rl = r.lower()
        src = x.get("source") or {}
        lim = src.get("limit") if isinstance(src, dict) else None
        if lim is None:
            m = re.search(r"(?:below|at least|smaller than) ([\d.]+)", r)
            lim = float(m[1]) if m else None
        val, room = x.get("value"), x.get("room")
        if any(k in rl for k in ("at least", "three transits", "no second eclipse")):
            better = "above" if (val is not None and lim is not None) else "none"
        elif any(k in rl for k in ("smaller than", "below", "odd and even", "length of the transit", "companion", "lost light")):
            better = "below" if (val is not None and lim is not None) else "none"
        else:
            better = "none"
        if better == "below" and val is not None and lim is not None and val < lim:
            better, lim, room = "none", None, None
        elif better == "above" and val is not None and lim is not None and val > lim:
            better, lim, room = "none", None, None
        out.append({k: v for k, v in dict(rule=r, value=val, limit=lim, better=better, room=room, why=(x.get("why") or "")[:200], another_cause=bool(x.get("another_cause"))).items() if v is not None})
    return out


def step_versions(record):
    """Step status, version and any bulk image input, for the star book."""
    out = {}
    for k, s in pp.state(record).items():
        row = {f: s[f] for f in ("state", "at", "commit", "image_rights_sha256", "next") if s.get(f) is not None}
        if row:
            out[k] = row
    return out


def interruption(line):
    """Infrastructure failures only. Scientific holds and code errors keep their own rules."""
    if not line or line.get("end") not in ("WAITS", "ERROR"):
        return None
    if line.get("interruption") in ("archive", "termination", "memory"):
        return line["interruption"]
    why = str(line.get("why"))
    if pp.TIMED_OUT in why or pp.PARK_HOLD in why:
        return None
    if re.search(r"SIGKILL|killed by signal 9\b|out of memory|MemoryError|ended with code 137\b", why, re.I):
        return "memory"
    if re.search(r"SIGTERM|killed by signal 15\b|ended with code 143\b", why):
        return "termination"
    if line.get("next_try_at") or re.search(
            r"HTTP \d+|retry in|URLError|ConnectionError|timed? ?out\b|TimeoutError|"
            r"archive.*(?:down|silent|did not answer)|awaiting archive control",
            why + " " + str(line.get("waits_for", "")), re.I):
        return "archive"
    return None


def archive_delay(record, lines):
    """Prefer exact request deadlines. Older journals have only asks.fmt_age text."""
    pending = [x for x in lines if x and (interruption(x) == "archive" or x.get("end") == "WAITS")]
    if not pending:
        return 0
    deadlines = [x.get("next_try_at") or 0 for x in pending]
    for name in verdict.FILES:
        try:
            doc = verdict.read(record/f"{name}.json") or {}
        except (OSError, ValueError):  # a torn record must not prevent its retry
            continue
        for req in doc.get("requests") or ():
            part = doc.get("parts", {}).get(req.get("part"), {})
            if part.get("state") != "OK" and req.get("part") not in verdict.SPARE:
                deadlines.append(req.get("next_try_at"))
    now = time.time()
    until = max((t for t in deadlines if isinstance(t, (float, int)) and math.isfinite(t)), default=0)
    if until > now:
        return math.ceil(until-now)
    for x in pending:
        try:
            at = datetime.fromisoformat(x["at"].replace("Z", "+00:00")).timestamp()
        except (KeyError, ValueError, TypeError, AttributeError):
            at = now
        message = str(x.get("last_failure") or x.get("why")) + " " + str(x.get("waits_for"))
        for value, unit in re.findall(r"retry in (\d+(?:\.\d+)?)\s*([smhd])", message, re.I):
            # fmt_age rounds to whole seconds/minutes and tenths of hours/days.
            scale = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit.lower()]
            margin = .05 if scale >= 3600 else .5
            until = max(until, at + (float(value)+margin)*scale + 1)
    return max(0, math.ceil(until-now))


def tell(folder, r, star, end, stage, why="", record=None, **more):
    c = more.pop("commit", None) or pp.commit()
    line = dict(signal=r["signal"], star=star, tic=r.get("tic"), end=end, stage=stage, why=str(why)[:400], at=pp.now(), **({"commit": c} if c else {}), **({"found_by": FOUND} if r.get("source") == FOUND else {}), **more)
    attempt = pp.bulk_attempt.get()
    if attempt and attempt.final and (kind := interruption(line)):
        reason = {"termination": "worker stopped by SIGTERM",
                  "memory": "possible memory shortage (SIGKILL or allocation failure)",
                  "archive": "no response from a required archive"}[kind]
        line.update(interruption=kind, last_failure=line["why"],
                    why=f"retry limit reached: {reason}. Restart this list to try again.")
        line.pop("waits_for", None)
    line = ledger.routed(line)
    with LOCK:
        with (Path(folder)/"bulk.jsonl").open("a") as f:
            f.write(json.dumps(line, default=float)+"\n")
        if attempt:
            attempt.written.add(r["signal"])
        if record is not None:
            rec = Path(record)
            rec.mkdir(parents=True, exist_ok=True)
            with (rec/".bulk.lock").open("w") as fl:
                fcntl.flock(fl, fcntl.LOCK_EX)
                p = rec/"bulk.json"
                try:
                    cur = json.loads(p.read_text()) if p.is_file() else {}
                except ValueError:
                    cur = {}
                prev = cur.get(r["signal"])
                hist = list(prev) if isinstance(prev, list) else ([prev] if isinstance(prev, dict) else [])
                hist.append(line)
                cur[r["signal"]] = hist
                part = rec/f"bulk.json.{os.getpid()}.{threading.get_ident()}.part"
                part.write_text(json.dumps(cur, indent=1, sort_keys=True, default=float)+"\n")
                part.replace(p)
    return line


def least_size(depth_ppm, star_radius):
    """The smallest planet that can make such a dip. The middle of a star is brighter than its mean by 1/(1-u1/3-u2/6), and with u1+u2 at most 1 (no light at the limb: it cannot be less) that is 1.5. Other light in the aperture only makes the planet larger."""
    return EARTH*star_radius*math.sqrt(depth_ppm*1e-6/1.5)


def _harmonic(a, b):
    """True when period a is a harmonic of b, and not the same period."""
    return fetch.prior.ratio(a, b) not in (None, fetch.prior.RATIOS[0][1])


def number_of(r, signals):
    """Which signal of the record is the one of the list? By its period, else by its name, else by its number. (number, row) or None"""
    p = float(r["period_days"]) if r.get("period_days") else None
    if p:
        was = lambda s: ((s.get("from_the_light") or {}).get("was") or {}).get("period") or s["period"]    # as the list had it, before the light corrected it
        near = sorted((min(abs(s["period"]/p-1), abs(was(s)/p-1)), str(s["number"]).zfill(2), s) for s in signals if s.get("number") and s.get("period"))
        if near and near[0][0] < .005:
            return near[0][1:]
    sig = r["signal"]
    has_name = lambda s: sig == s.get("name") or sig in (s.get("names") or ())
    listed_here = lambda s: any(abs(((x.get("period") or {}).get("value") or 0)/p-1) < .005 for x in s.get("listings") or []) and not _harmonic(p, s["period"])
    named = next(((str(s["number"]).zfill(2), s) for s in signals if s.get("number") and has_name(s) and (not (p and s.get("period")) or listed_here(s))), None)
    if named:
        return named
    nn = fetch.number_of(sig) or ((m := re.search(r"\.(\d+)$", sig)) and m[1].zfill(2))
    return next(((str(s["number"]).zfill(2), s) for s in signals if nn and s.get("number") and int(s["number"]) == int(nn) and not (p and s.get("period"))), None)


def listed_twice(r, signals):
    """Did tools/fetch put this row together with another signal, because its period is a multiple or a part of that one's and the dips fall on the same days? TIC 38825265.02 has three times the 3.31337 days of the planet b. The signal, or None"""
    p = float(r["period_days"]) if r.get("period_days") else None
    return next((s for s in signals if p and s.get("period") and _harmonic(p, s["period"]) and any(abs(((x.get("period") or {}).get("value") or 0)/p-1) < .005 for x in s.get("listings") or [])), None)


def complete(record, number, got):
    """A list that gives only a period, or a period that is wrong in a late digit or that has only some of the dips: what is missing or wrong comes from the light, as tools/settle found it, and the record says so. True if something was written.
    With the wrong period left there every later step asked for that one, and the rule against another period stopped what the light had settled (TIC 427377458.01)."""
    p = Path(record)/"signals.json"
    d, did = verdict.read(p), False
    info = beats.period_of(record, number, got)
    if not info or info["state"] not in ("SETTLED", "CORRECTED"):
        return False
    for s in d["signals"]:
        if str(s.get("number")).zfill(2) != number:
            continue
        lacks = [(a, b) for a, b in (("period", "period"), ("epoch", "epoch"), ("duration_hours", "hours"), ("depth_ppm", "depth_ppm")) if not s.get(a) and info.get(b) is not None]
        if info["state"] == "CORRECTED" and info.get("period") and s.get("period") != info["period"]:
            s["from_the_light"], lacks = dict(was=(s.get("from_the_light") or {}).get("was") or {k: s.get(k) for k in ("period", "epoch")}, **({"orbits": info["orbits"]} if info.get("orbits") else {})), [("period", "period"), *lacks]
        if any(a in ("period", "epoch") for a, _ in lacks):    # period and day belong together
            lacks = list(dict.fromkeys([("period", "period"), ("epoch", "epoch"), *lacks]))
        for a, b in lacks:
            if info.get(b) is not None:
                s[a], did = info[b], True
        if lacks and did:
            s["from_the_light"] = dict(s.get("from_the_light") or {}, what=[a for a, _ in lacks], by="tools/explain, told nothing")
    if did:
        fetch.write(p, json.dumps(d, indent=1, ensure_ascii=False)+"\n")
    return did


FOUND = "tools/explain, told nothing"    # who found a signal that no list has


def unlisted(record, star):
    """The signals that the light settles by the rules for a listed one and that no list has go into own_signals.json, and from there the same way as the others: they are measured, they have to pass every rule, and then they may vouch for the others of the star as those may for them
    (Lissauer et al. 2012 and Dransfield et al. 2022 count every sound signal, whoever saw it first). On 28 December 2026 the light of 8 of 230 stars had one. How many are new?"""
    pp.join_own(record)
    p, new = record/"own_signals.json", []
    own = verdict.read(p) or dict(what_this_is="Signals that no public list has.", signals=[])
    for x in verdict.to_measure(record):
        no = next(str(n) for n in range(91, 1000) if str(n) not in {str(s["number"]) for s in [*own["signals"], *new]})
        new.append(dict(number=no, name=f"{star}.{no}", names=[f"{star}.{no}"], period=x["period"], epoch=x["epoch"], duration_hours=x["hours"], depth_ppm=x["depth_ppm"], length_from="the search", listed_by="this project", found_by=FOUND))
    if new:
        fetch.write(p, json.dumps(dict(own, signals=own["signals"]+new), indent=1, ensure_ascii=False)+"\n")
        pp.join_own(record)
    return len(new)


def owed(record, star):
    """A record from before 28 December 2026 may have signals that only the light has, and nobody has made them candidates."""
    return (record/"settle.json").is_file() and any(x["end"] == "settled" and x["error"] < WRONG for x in (verdict.read(record/"settle.json") or {}).get("also", ())) and unlisted(record, star) > 0


def own_rows(record, rows):
    """The signals of the star that only the light has, as rows of the list, without those that are in it."""
    if rows and all(r.get("listed_only") == "yes" for r in rows):
        return []    # the odds queue accounts for every sibling separately
    names = {r["signal"] for r in rows}
    return [dict(signal=s["name"], tic=rows[0].get("tic") if rows else None, source=FOUND, period_days=s["period"], depth_ppm=s["depth_ppm"]) for s in (verdict.read(Path(record)/"own_signals.json") or {}).get("signals", []) if s.get("found_by") == FOUND and s["name"] not in names]


def ours_to_mend(why):
    """Did a program break? Then it is no archive that is silent."""
    return bool(re.search(r"\b(?!Failed|URLError|HTTPError|TimeoutError|ConnectionError)[A-Z]\w*(?:Error|Exception|Expired)\b", str(why)))


STOPPED = "odds stopped after the first trials"    # the words of fpp.py, which needs another Python


def causes(odds, most=3):
    """Which other causes hold the largest shares, in words."""
    some = {w: sum(verdict.number(odds, f"share_{k}{twin}") or 0. for twin in ("", "x2P")) for k, w in words.SCENARIOS.items()}    # x2P: the same with two like stars and twice the period
    return {w: float(f"{v:.3g}") for w, v in sorted(some.items(), key=lambda x: -x[1])[:most] if v > 0}


def silent(record):
    """What an archive still owes, or nothing."""
    pending = verdict.open_parts(record) or {}
    if pending.get("data") == fetch.DEFERRED:
        pending.pop("data")
    return "; ".join(f"{k}: {why[:80]}" for k, why in pending.items())


def spent(record):
    return {k: s.get("seconds") for k, s in pp.state(record).items() if s.get("seconds") is not None}


def failed(record, step):
    s = pp.state(record).get(step, {})
    return s.get("why") or pp.ended_why(s.get("code"), "")


def standing(record, nn):
    """The rules that need neither odds nor the search for earlier work, as far as the record goes: (those that do not hold, those that an archive or a test still owes)."""
    d = verdict.inputs(record, nn)
    rules = [x for x in verdict.judge(**d)["rules"] if x.get("decides", True) and not x["rule"].startswith(ODDS+LATER) and not (x["rule"].startswith(COUNTED) and not x["another_cause"]) and not (x["rule"].startswith(DOUBLE) and x["state"] == verdict.OPEN)]
    no = [x for x in rules if x["state"] == verdict.NO]
    return no, [x for x in rules if x["state"] == verdict.OPEN]


def rests_on(data):
    """On which light do the answers rest, and has an exam with planted planets been held on that kind? Exam 2 (28 December 2026) asked for periods in the two-minute light of TESS only. (kind, {maker and cadence: curves})
    two-minute: all of it is that light. mixed: some is. full images: TESS, made from the full images by TESS-SPOC or QLP. K2, Kepler: other telescopes."""
    some = [f for f in data.get("files", []) if f["what"] == "light curve" and not f.get("error")]
    slow = {f["no"] for f in some if f["mission"] == "TESS" and f["maker"] == "SPOC" and f.get("cadence_s") == 120}
    some = [f for f in some if not (f["mission"] == "TESS" and f["maker"] == "SPOC" and f.get("cadence_s") == 20 and f.get("no") in slow)]    # no program asks the light of 20 seconds (measure.load): the same sector is there with two minutes too, in all 181 sectors of our three samples
    count_ = {}
    for f in some:
        k = " ".join(str(x) for x in (f["mission"], f["maker"] if f["maker"] != f["mission"] else None, f"{f['cadence_s']:.0f} s" if f.get("cadence_s") else None) if x)
        count_[k] = count_.get(k, 0)+1
    two = sum(f["mission"] == "TESS" and f["maker"] == "SPOC" and f.get("cadence_s") == 120 for f in some)
    others = sorted({f["mission"] for f in some}-{"TESS"})
    return "+".join(others+(["TESS"] if any(f["mission"] == "TESS" for f in some) else [])) if others else "two-minute" if two and two == len(some) else "mixed" if two else "full images", count_


CERTIFIED, NOT_YET = "certified by exam 2", "period not certified yet"
FAINTEST, LARGEST, LOOSEST = 12.78, 4.65, 3.05    # the edges of the 1,478 stars of exam 2: magnitude for TESS, radius in suns, log g. What the exam shows, it shows for stars inside. It took none that the TESS Input Catalog calls GIANT. Only 38 lay between log g 3.05 and 3.5
TWO = "two_minute"    # beside the records: the same star with its two-minute light alone
ALONE_DIRS = {"two-minute": TWO, "TESS": "tess_alone", "K2": "k2_alone", "Kepler": "kepler_alone"}
EXAMS_PATH = Path(__file__).resolve().parent/"exams.json"


def passed_exams(exams=None):
    """Passed period exams from exams.json (or a passed dict/list), in order."""
    if exams is None:
        exams = json.loads(EXAMS_PATH.read_text())
    rows = exams["covers"]["exams"] if isinstance(exams, dict) and "covers" in exams else exams
    return [e for e in rows if e.get("state") == "passed"]


EXAM_EDGES = {e["name"]: (e.get("mag_below", e.get("tess_mag_below")), e["star_radius_most"], e["logg_least"]) for e in passed_exams()}


def gaia_mag(cat):
    """Gaia G magnitude (closest band to Kp for Kepler and K2 stars), or None."""
    cat = cat or {}
    for x in (
        ((cat.get("gaia_dr4") or {}).get("all_source_astrometry") or {}).get("phot_g_mean_mag"),
        ((cat.get("gaia_dr3") or {}).get("star") or {}).get("phot_g_mean_mag"),
        ((cat.get("tic") or {}).get("star") or {}).get("GAIAmag"),
    ):
        if x not in (None, ""):
            try:
                return float(x)
            except (TypeError, ValueError):
                pass
    return None


def kp_or_gaia_mag(identity=None, cat=None):
    """Kepler magnitude Kp if recorded, else Gaia G magnitude; never falls back to TESS magnitude."""
    ident, cat = identity or {}, cat or {}
    for x in (
        ident.get("kepmag"),
        ident.get("kp"),
        ((cat.get("kic") or {}).get("star") or {}).get("kepmag"),
        ((cat.get("epic") or {}).get("star") or {}).get("kepmag"),
        ((cat.get("epic") or {}).get("star") or {}).get("kp"),
    ):
        if x not in (None, ""):
            try:
                return float(x)
            except (TypeError, ValueError):
                pass
    return gaia_mag(cat)


def _usable_data_lcs(data):
    """Light-curve files in data.json, dropping only files that measure.py ignores when a usable file exists for the same sector/campaign."""
    some = [f for f in (data or {}).get("files", []) if f.get("what") == "light curve" and not f.get("error")]
    has_120 = {f.get("no") for f in some if f.get("mission") == "TESS" and f.get("maker") == "SPOC" and f.get("cadence_s") == 120}
    has_k2_hlsp = {f.get("no") for f in some if f.get("mission") == "K2" and f.get("maker") in ("EVEREST", "K2SFF")}
    out = []
    for f in some:
        if f.get("mission") == "TESS" and f.get("maker") == "SPOC" and f.get("cadence_s") == 20 and f.get("no") in has_120:
            continue
        if f.get("mission") == "K2" and f.get("maker") == "K2" and f.get("no") in has_k2_hlsp:
            continue
        out.append(f)
    return out


def _files_of(data, kind):
    """Light-curve rows of data.json belonging to one examined kind (or mission)."""
    lcs = [f for f in (data or {}).get("files", []) if f.get("what") == "light curve" and not f.get("error")]
    if kind == "two-minute":
        return [f for f in lcs if f.get("mission") == "TESS" and f.get("maker") == "SPOC" and f.get("cadence_s") == 120]
    if kind in ("mixed", "full images", "TESS"):
        return [f for f in lcs if f.get("mission") == "TESS"]
    if kind in ("K2", "Kepler"):
        return [f for f in lcs if f.get("mission") == kind]
    return []


def settled_curves(record, data=None, expl=None):
    """Positive list of (telescope, maker, cadence_s) tuples for the light curves that settled the period.
    When explanation.json names telescope and light_curves, binds each curve's maker strictly to the file
    in data.json for the same telescope, sector/campaign/quarter number, and cadence (or exact file name).
    Where that cannot be told unambiguously, records maker=None so the signal is NOT covered.
    Never picks the first maker that fits and never falls back to rests_on()."""
    record = Path(record) if record is not None else None
    data = data if data is not None else (verdict.read(record/"data.json") or {} if record is not None else {})
    expl = expl if expl is not None else (verdict.read(record/"explanation.json") or {} if record is not None else {})
    lcs = _usable_data_lcs(data)
    tel, elcs = expl.get("telescope"), expl.get("light_curves") or []
    if tel and elcs:
        tel_lcs = [f for f in lcs if f.get("mission") == tel]
        out = []
        for lc in elcs:
            cad = round(float(lc["cadence_s"])) if lc.get("cadence_s") is not None else None
            maker = lc.get("maker")
            if maker is None and cad is not None:
                fname = lc.get("file") or lc.get("name")
                by_name = [f for f in tel_lcs if fname and f.get("name") == fname and (f.get("cadence_s") is None or abs(round(float(f["cadence_s"])) - cad) <= 1)]
                if len({f.get("maker") for f in by_name if f.get("maker")}) == 1:
                    maker = by_name[0].get("maker")
                else:
                    m_no = re.search(r"[SCQ](\d+)\b", str(lc.get("name") or ""))
                    no = int(m_no[1]) if m_no else None
                    if no is not None:
                        cands = [f for f in tel_lcs if f.get("no") == no]
                        matched = [f for f in cands if f.get("cadence_s") is None or abs(round(float(f["cadence_s"])) - cad) <= 1]
                        if tel == "TESS" and cad == 120:
                            matched = [f for f in matched if f.get("cadence_s") is not None and abs(round(float(f["cadence_s"])) - 120) <= 1]
                        mset = {f.get("maker") for f in matched if f.get("maker")}
                        if len(mset) == 1:
                            maker = next(iter(mset))
                        elif tel == "TESS" and cad in (200, 600, 1800) and mset == {"TESS-SPOC", "QLP"}:
                            maker = "TESS-SPOC"
                        elif tel == "K2" and cad in (1765, 1766) and mset == {"EVEREST", "K2SFF"}:
                            maker = "EVEREST"
            out.append((tel, maker, cad))
        return out
    return [(f.get("mission"), f.get("maker"), round(float(f["cadence_s"])) if f.get("cadence_s") is not None else None) for f in lcs]


def light_unlike_exam(exam, curves):
    """Positive check of (telescope, maker, cadence_s) curves against exam['telescope'] and exam['curves']. No fallback."""
    ename = exam["name"]
    tel = exam.get("telescope")
    allowed = exam.get("curves")
    if not tel or not isinstance(allowed, dict) or not allowed:
        return f"{ename} has no positive light table"
    if not curves:
        return f"no light curves recorded, so {ename} does not cover it"
    for c_tel, c_maker, c_cad in curves:
        if c_tel != tel:
            return f"light includes {c_tel or 'unknown telescope'}, and {ename} was held on {tel}"
        if c_maker not in allowed:
            return f"maker {c_maker or 'unknown'} on {c_tel} is not in {ename} ({', '.join(sorted(allowed))})"
        if c_cad is None:
            return f"cadence for {c_tel} {c_maker} is not recorded, so {ename} does not cover it"
        if int(round(c_cad)) not in allowed[c_maker]:
            return f"cadence {int(round(c_cad))} s for {c_tel} {c_maker} is not in {ename} ({allowed[c_maker]})"
    req = exam.get("require_any_maker")
    if req and not any(c_maker in req for _, c_maker, _ in curves):
        return f"{ename} requires at least one curve from {', '.join(req)}"
    return ""


def star_unlike_exam(exam, *, star=None, identity=None, cat=None, size=None, period=None, check_size=False):
    """Single star-edge and planet-size check used by both bulk.py and ready.py. Missing log g, or missing Kp and Gaia G (for Kp-band exams), is not covered."""
    ename = exam["name"]
    band = exam.get("mag_band", "TESS")
    mag_limit = exam.get("mag_below", exam.get("tess_mag_below"))
    if band == "Kp":
        bright = kp_or_gaia_mag(identity, cat)
        if bright is None:
            return f"no Kp and no Gaia G magnitude for the star, so {ename} does not cover it"
    else:
        bright = (identity or {}).get("tess_mag")
        if bright is None:
            return f"no TESS magnitude for the star, so {ename} does not cover it"
    radius, logg = verdict.number(star, "star_radius"), verdict.number(star, "star_logg")
    if radius is None:
        return f"no star radius, so {ename} does not cover it"
    if logg is None:
        return f"no log g for the star, so {ename} does not cover it"
    if bright >= mag_limit:
        band_w = "TESS" if band == "TESS" else "Kp/Gaia G"
        return f"magnitude {bright:.2f} ({band_w}), and {ename} had stars brighter than {mag_limit}"
    giants_by = exam.get("giants_by", "tic")
    tic = ((cat or {}).get("tic") or {}).get("star") or {}
    if not exam.get("giants", False):
        if giants_by == "tic" and tic.get("lumclass") == "GIANT":
            return f"the star is a TIC giant, and {ename} had none"
        if radius > exam["star_radius_most"]:
            return f"the star is too large ({radius:.2f} solar radii), and {ename} had stars at most {exam['star_radius_most']}"
        if logg < exam["logg_least"]:
            return f"star log g {logg:.2f}, and {ename} had stars with log g at least {exam['logg_least']}"
    if exam.get("planet_radius_least") is not None:
        if size is None or not math.isfinite(size) or size < exam["planet_radius_least"]:
            return f"{ename} requires a measured radius of at least {exam['planet_radius_least']:g} Earth radii"
        check_size = True
    if exam.get("period_least") is not None:
        if period is None or not math.isfinite(period) or period < exam["period_least"]:
            return f"{ename} requires a measured period of at least {exam['period_least']:g} days"
    if check_size:
        if size is None:
            return f"no planet radius, so {ename} does not cover it"
        if size >= exam["planet_radius_below"]:
            return f"{size:.1f} Earth radii, and {ename} had planets below {exam['planet_radius_below']:g}"
    return ""


def _alone_dirs_for(exam):
    """Candidate alone directories beside a record that could satisfy exam."""
    tel = exam.get("telescope")
    if tel == "TESS":
        return [ALONE_DIRS["TESS"]] if exam.get("require_any_maker") else [ALONE_DIRS["two-minute"]]
    if tel in ALONE_DIRS:
        return [ALONE_DIRS[tel]]
    return []


def alone_exam_status(slug, number, record=None, alone_jsonl=None, extra_parents=(), wrong=WRONG):
    """K2+TESS / Kepler+TESS alone-light exam status from 108_alone/alone.jsonl and k2_alone|kepler_alone/<slug>.
    Returns (state, word): ('OK', 'exam 3 (K2|Kepler)'), ('WAITS', 'OPEN in ...'|reason), or ('', '') if no alone answer exists."""
    num = str(number).zfill(2) if str(number).isdigit() else str(number)
    r = Path(record) if record is not None else None
    parents = ([r.parent] if r is not None else []) + [Path(p) for p in (extra_parents or ()) if p]
    # 1. Check k2_alone / kepler_alone settle.json folders directly
    for kind in ("K2", "Kepler"):
        dname = ALONE_DIRS[kind]
        exams = [e for e in passed_exams() if e.get("telescope") == kind]
        for parent in dict.fromkeys(parents):
            sp = parent/dname/slug/"settle.json"
            if not sp.is_file():
                continue
            alone = verdict.read(sp) or {}
            y = (alone.get("signals") or {}).get(num) or {}
            st = str(y.get("state") or "")
            if st == "OPEN":
                return "WAITS", f"OPEN in {kind} alone"
            if r is not None and any(_valid_alone_for(r, e, number=num, wrong=wrong, parent=parent) for e in exams):
                return "OK", f"exam 3 ({kind})"
            if st and st not in ("SETTLED", "CORRECTED"):
                return "WAITS", f"{st} in {kind} alone"
            if y and (not y.get("agreed") or (y.get("error") is not None and y["error"] >= wrong)):
                return "WAITS", f"{kind} alone not covered ({st or 'uncertain'})"
            if y:
                return "WAITS", f"{kind} alone lacks matching light or period evidence"
    # 2. Check 108_alone/alone.jsonl if provided
    if alone_jsonl and Path(alone_jsonl).is_file():
        entry = None
        for line in Path(alone_jsonl).read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if obj.get("star") == slug:
                entry = obj
        if entry:
            kind = entry.get("kind") or "K2/Kepler"
            said = str(entry.get("said") or "")
            sigs = entry.get("signals") or {}
            cov = entry.get("covered") or {}
            s_info = sigs.get(num)
            if isinstance(s_info, list) and s_info and str(s_info[0]) == "OPEN":
                return "WAITS", f"OPEN in {kind} alone"
            if cov.get(num) is True:
                return "WAITS", f"{kind} alone needs the settled light curves"
            if said and said != "settled":
                return "WAITS", f"{kind} alone: {said}"
            if isinstance(s_info, list) and s_info:
                return "WAITS", f"{kind} alone: {s_info[0]}"
            return "WAITS", f"{kind} alone not covered"
    return "", ""


def _valid_alone_for(record, exam, number=None, wrong=WRONG, parent=None):
    """True when an alone directory beside record has settle.json, its settled_curves match exam's positive table,
    and (when number is given) its settle.json actually settles the same period for that signal with error < wrong and agreed=True."""
    if record is None:
        return False
    r = Path(record)
    for d in _alone_dirs_for(exam):
        sub = (parent or r.parent)/d/r.name
        sp = sub/"settle.json"
        if not sp.is_file() or light_unlike_exam(exam, settled_curves(sub)):
            continue
        if number is None:
            return True
        alone = verdict.read(sp) or {}
        y = (alone.get("signals") or {}).get(number)
        if not isinstance(y, dict) or y.get("state") not in ("SETTLED", "CORRECTED"):
            continue
        if not y.get("agreed") or y.get("error") is None or y["error"] >= wrong or not y.get("period"):
            continue
        span = alone.get("span_days")
        if not span:
            continue
        main_s = ((verdict.read(r/"settle.json") or {}).get("signals") or {}).get(number) or {}
        pl = verdict.read(r/f"planet_{number}.json")
        x_period = main_s.get("period") or verdict.number(pl, "period")
        x_hours = main_s.get("hours") or verdict.number(pl, "duration") or 2.0
        if not x_period:
            continue
        if settle.honest_same(x_period, y["period"], x_hours, span):
            return True
    return False


def exam_cover(exam, record=None, *, curves=None, star=None, identity=None, cat=None, size=None, period=None, line=None, number=None, check_size=True, wrong=WRONG):
    """THE single exam-coverage rule for bulk.py, ready.py, and words.py.
    Returns '' if exam covers the signal, else a plain-English reason why it does not."""
    if exam.get("state") != "passed":
        return f"{exam['name']} was not passed yet"
    r = Path(record) if record is not None else None
    if r is not None:
        if identity is None:
            identity = verdict.read(r/"identity.json") or {}
        if cat is None:
            cat = verdict.read(r/"catalogues.json") or {}
        if star is None:
            star = verdict.read(r/"star.json")
        if curves is None:
            curves = settled_curves(r)
    light_why = light_unlike_exam(exam, curves)
    if light_why:
        cert_word = f"certified by {exam['name']}"
        alone_ok = (line is None and number is not None and _valid_alone_for(r, exam, number=number, wrong=wrong)) or (
            bool(line) and line.get("exam") == cert_word and _valid_alone_for(r, exam, number=number, wrong=wrong)
        )
        if alone_ok:
            light_why = ""
        else:
            return light_why
    if exam.get("period_least") is not None and period is None and r is not None and number is not None:
        period = verdict.number(verdict.read(r/f"planet_{number}.json"), "period")
    return star_unlike_exam(exam, star=star, identity=identity, cat=cat, size=size, period=period, check_size=check_size)


def told(exam):
    """What a public page gets of an exam. Only the one for giants has a test with false planets."""
    return {k: exam[k] for k in ("name", "date", "stars", "stars_released", "stars_wrong", "most_wrong", *(k for k in ("false_positives",) if k in exam))}


def covering_exam(record, *, exams=None, line=None, number=None, size=None, period=None, check_size=False, curves=None, star=None, identity=None, cat=None, wrong=WRONG):
    """First passed exam covering record under exam_cover(), or (None, joined reasons)."""
    ex_list = passed_exams(exams)
    reasons = []
    for e in ex_list:
        lacks = exam_cover(e, record, curves=curves, star=star, identity=identity, cat=cat, size=size, period=period, line=line, number=number, check_size=check_size, wrong=wrong)
        if not lacks:
            return e, ""
        reasons.append(lacks)
    return None, "; ".join(reasons) or "no exam was held"


def light_alone(record, star, kind="two-minute"):
    """settle.json of the same star, asked with one examined kind of light alone (two-minute, TESS, K2, Kepler). The files are links, so nothing is fetched. None if that light is not there or cannot be asked."""
    need(kind in ALONE_DIRS, f"unknown alone light kind: {kind}")
    record = Path(record)
    data = verdict.read(record/"data.json") or {}
    some = _files_of(data, kind)
    if not some:
        return None
    sub = record.parent/ALONE_DIRS[kind]/record.name
    (sub/"data").mkdir(parents=True, exist_ok=True)
    for p in (sub/"data").iterdir():
        if p.name not in {f["name"] for f in some}:
            p.unlink()
    for f in some:
        p = sub/"data"/f["name"]
        if not (p.exists() or p.is_symlink()):
            p.symlink_to((record/"data"/f["name"]).resolve())
    for name in ("star.json", "signals.json", "identity.json"):
        shutil.copyfile(record/name, sub/name)
    text = json.dumps(dict(data, files=some), indent=1)
    if not (sub/"data.json").is_file() or (sub/"data.json").read_text() != text:
        (sub/"data.json").write_text(text)
    good = all(pp.run(step, sub, star, say=lambda *_: None) for step in ("explain", "settle"))
    return verdict.read(sub/"settle.json") if good else None


def two_minute_alone(record, star):
    """settle.json of the same star, asked with its two-minute light alone."""
    return light_alone(record, star, "two-minute")


def unlike_the_exam(record, exam=None):
    """Why this exam (default: exam 2) had no star like this one, or an empty text. Delegates to star_unlike_exam()."""
    record = Path(record)
    ex = exam if exam is not None else passed_exams()[0]
    return star_unlike_exam(
        ex,
        star=verdict.read(record/"star.json"),
        identity=verdict.read(record/"identity.json") or {},
        cat=verdict.read(record/"catalogues.json") or {},
        check_size=False,
    )


def unlike_exams(record, exams=None):
    """{exam_name: why_not_like_or_empty} for every passed exam."""
    return {e["name"]: unlike_the_exam(record, e) for e in passed_exams(exams)}


def _cert_word(exam):
    return f"certified by {exam['name']}"


def _direct_why(exam):
    if exam["name"] == "exam 2":
        return "all of its light is the two-minute light of TESS"
    return f"its light is covered by {exam['name']}"


def _exam_matches_kind(exam, kind):
    if isinstance(kind, (list, tuple)):
        return not light_unlike_exam(exam, kind)
    return kind in (exam.get("light") or ())


def certified(kind, x, alone, number, unlike="", wrong=WRONG, exams=None, alone_kind=None, alone_curves=None):
    """May it be said that an exam with planted planets covers this period? (word, why).
    kind: list of (telescope, maker, cadence_s) tuples from settled_curves() (preferred), or canonical kind label in unit tests.
    alone: settle.json of an examined kind alone, if there is other light too.
    unlike: str or dict {exam_name: why_str} from unlike_exams(record)."""
    # Before measurement there is no evidence that a radius floor is met.
    ex_list = [e for e in passed_exams(exams) if "planet_radius_least" not in e]
    why_star = lambda e: unlike.get(e["name"], "") if isinstance(unlike, dict) else unlike(e) if callable(unlike) else str(unlike or "")
    edge_why, light_whys = None, []
    for e in ex_list:
        if isinstance(kind, (list, tuple)):
            lw = light_unlike_exam(e, kind)
            matched = not lw
            if lw:
                light_whys.append(lw)
        else:
            matched = _exam_matches_kind(e, kind)
        if matched:
            u = why_star(e)
            if not u:
                return _cert_word(e), _direct_why(e)
            edge_why = edge_why or u
    ak = alone_kind or ("two-minute" if kind == "mixed" else None)
    if alone is not None and ak:
        if alone_curves is not None:
            cand_exam = next((e for e in ex_list if not light_unlike_exam(e, alone_curves)), None)
        else:
            match_kinds = ("mixed", "full images") if ak == "TESS" else (ak,)
            cand_exam = next((e for e in ex_list if any(k in (e.get("light") or ()) for k in match_kinds)), None)
        if cand_exam:
            u = why_star(cand_exam)
            if u:
                return NOT_YET, u
            y = ((alone or {}).get("signals") or {}).get(number)
            if not y or y.get("state") not in ("SETTLED", "CORRECTED"):
                return NOT_YET, f"the {ak} light alone does not settle it: "+((y or {}).get("state") or "it could not be asked")
            if not settle.honest_same(x["period"], y["period"], x["hours"], alone["span_days"]):
                return NOT_YET, f"the {ak} light alone settles another period, {y['period']:.6f} days"
            if y["error"] >= wrong or not y["agreed"]:
                return NOT_YET, f"the {ak} light alone has the same period, but "+(f"with a chance of {y['error']:.2g} that it is wrong" if y["error"] >= wrong else "its second program does not settle it")
            return _cert_word(cand_exam), f"the {ak} light alone settles the same period, wrong with a chance of {y['error']:.2g}"
    if edge_why:
        return NOT_YET, edge_why
    if light_whys:
        return NOT_YET, "; ".join(dict.fromkeys(light_whys))
    return NOT_YET, f"its light ({kind}) is not covered by any passed exam"


def gap_aliases(record, numbers, wrong=WRONG, call=subprocess.run):
    """After a period is released on a star with a gap over 100 days, weigh rival orbit counts across the gap. Kept in gap_alias.json per signal and reused while settle.json, gap_alias.py and border match."""
    record, want = Path(record), sorted(set(numbers))
    h = hashlib.sha256()
    for p in (record/"settle.json", Path(__file__).resolve().parent/"gap_alias.py"):
        h.update(p.read_bytes() if p.is_file() else b"-")
    h.update(f"{wrong}".encode())
    sig, cache = h.hexdigest(), record/"gap_alias.json"
    old = verdict.read(cache)
    if isinstance(old, dict) and old.get("digest") == sig and isinstance(old.get("signals"), dict):
        stored = dict(old["signals"])
        checked = set(old.get("checked") if isinstance(old.get("checked"), list) else stored.keys())
    else:
        stored, checked = {}, set()
    missing = [n for n in want if n not in checked]
    if not missing:
        return {n: stored[n] for n in want if n in stored}
    begin = time.monotonic()
    got = call([str(Path(__file__).resolve().parents[2]/"tools/gap_alias"), "--border", str(wrong), str(record), *missing], capture_output=True, text=True, timeout=600)
    need(got.returncode == 0, f"gap_alias failed: {pp.ended_why(got.returncode, (got.stderr or got.stdout).strip())}")
    res = json.loads(got.stdout) if got.stdout.strip() else {}
    stored.update(res)
    checked.update(missing)
    cache.write_text(json.dumps(dict(digest=sig, border=wrong, checked=sorted(checked), seconds=round(time.monotonic()-begin, 2), signals=stored), indent=1)+"\n")
    return {n: stored[n] for n in want if n in stored}


def _separate_hunt_periods(record, rows):
    """Another hunt may already have seeded this slot. Preserve its period and number."""
    p = record/"own_signals.json"
    if not p.is_file() or not any(r.get("source") == "this project" for r in rows):
        return
    doc = json.loads(p.read_text())
    own = doc["signals"]
    listed = (verdict.read(record/"signals.json") or {}).get("signals", [])
    used = {str(s.get("number")) for s in own + listed}
    changed = False
    for r in rows:
        if r.get("source") != "this project" or not any(
                s.get("name") == r["signal"] and s.get("listed_by") == "this project"
                and s.get("period") for s in own):
            continue
        if not all(r.get(k) for k in ("period_days", "epoch_bjd", "hours", "depth_ppm")):
            continue
        if number_of(r, own + [s for s in listed if str(s.get("number")) not in
                               {str(x["number"]) for x in own}]) or listed_twice(r, listed):
            continue
        values = [float(r[k]) for k in ("period_days", "epoch_bjd", "hours", "depth_ppm")]
        if not all(math.isfinite(x) and x > 0 for x in values):
            continue
        no = next(str(i) for i in range(91, 1000) if str(i) not in used)
        used.add(no)
        name = r["signal"].rsplit(".", 1)[0] + "." + no
        own.append(dict(number=no, name=name, names=[name], period=values[0], epoch=values[1],
                        duration_hours=values[2], depth_ppm=values[3], length_from="this project",
                        listed_by="this project"))
        changed = True
    if changed:
        fetch.write(p, json.dumps(doc, indent=1, ensure_ascii=False)+"\n")


def one(star, rows, folder, place, to="earlier", wrong=WRONG, first=True):
    """One star, as far as its best signal goes. first: a sign of a companion ends it at once, and not only with the other rules."""
    record = place(folder, star).resolve()
    record.mkdir(parents=True, exist_ok=True)
    with (record/".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        # A new record cannot fetch an unlisted signal. Seed it under the
        # star lock, before fetch and join_own. Never roll back a resumed run.
        own = record/"own_signals.json"
        if not own.exists():
            for row in rows:
                if row.get("record"):
                    source = Path(row["record"])/own.name
                    if source.is_file():
                        fetch.write(own, source.read_bytes())
                        break
        _separate_hunt_periods(record, rows)
        return _one(star, rows, folder, record, to, wrong, first)


def run_odds(record, star, nn, row):
    """The library is a bulk-only input, in addition to pipe's ordinary digest."""
    key = f"fpp {nn}"
    sha = image_rights.odds_input(record)
    old = pp.state(record).get(key, {})
    again = ("fpp",) if old.get("image_rights_sha256") != sha else ()

    def discover(cmd, **kwargs):
        return subprocess.run([*cmd, "--discover-images"], **kwargs)

    good = pp.run("fpp", record, star, nn, row, again, "stop", say=lambda *_: None,
                  **({"call": discover} if sha else {}))
    if good and sha:
        step = pp.state(record)[key]
        if step.get("image_rights_sha256") != sha:
            pp.note(record, key, **{k: v for k, v in step.items() if k not in ("at", "commit", "image_rights_sha256")},
                    image_rights_sha256=sha)
    return good


def _one(star, rows, folder, record, to="earlier", wrong=WRONG, first=True):
    (record/"star.txt").exists() or (record/"star.txt").write_text(star+"\n")
    go = lambda step, nn=None, row=None, quick=False, again=(): pp.run(step, record, star, nn, row, again, quick, say=lambda *_: None)
    left = list(rows)
    out = []

    def end(r, how, stage, why="", **more):
        left.remove(r)
        if deferred:
            more["light_deferred"] = True
        if "steps" not in more:
            sv = step_versions(record)
            if sv:
                more["steps"] = sv
        if how == "WAITS" and "waits_for" not in more:
            more["waits_for"] = silent(record) or str(why)[:160]
        out.append(tell(folder, r, star, how, stage, why, record=record, seconds=spent(record), **more))

    def all_(how, stage, why):
        for r in list(left):
            end(r, how, stage, why)
        return out
    # A kept file, a settled period or --all-stages keeps the old path.
    data = verdict.read(record/"data.json") or {}
    settled = (record/"settle.json").is_file()
    early = first and not settled and not data.get("files") and not any((record/"data").glob("*"))
    deferred = False

    def bring(mode):
        nonlocal data, deferred
        ok = go("fetch", quick=mode)
        pp.join_own(record)    # each fetch gathers the lists anew and leaves out what no list has. Without this, the search of the period knew nothing of a signal from a paper's own table
        data = verdict.read(record/"data.json") or {}
        deferred = bool(data.get("light_deferred"))
        if not ok:
            why = failed(record, "fetch")
            identity = verdict.read(record/"identity.json") or {}
            conflict = next((c for c in identity.get("checks", ()) if c.get("identity_conflict")), None)
            if conflict:
                return all_("STOPPED", "light", "identity: " + conflict["why"])
            none = not early and (fetch.NO_LIGHT in json.dumps(data) or "no light curve" in why)
            return all_("STOPPED" if none else "ERROR" if ours_to_mend(why) else "WAITS", "light", why)

    if not settled or data.get("parts", {}).get("data", {}).get("state") == "NOT DONE":
        mode = False if settled else "catalogues" if early else "light"
        if stopped := bring(mode):
            return stopped
    pp.join_own(record)

    def has_light():
        return any(f["what"] == "light curve" and not f.get("error") for f in data.get("files", []))

    if early and not (deferred or data.get("no_usable_observations") or has_light()):
        return all_("WAITS", "light", "MAST did not give a complete list of observations")
    if not deferred and not has_light():
        return all_("STOPPED", "light", fetch.NO_LIGHT)
    import uploads    # here, for it needs volume, and that needs this file
    uploads.strip(record, record.parent.with_name(record.parent.name+"_uploads")/record.name)
    if theirs := uploads.left(record):
        return all_("ERROR", "star", f"what users uploaded to ExoFOP is still in the record: {theirs[0]}"[:300])
    if not go("star"):
        return all_("WAITS" if silent(record) else "ERROR", "star", failed(record, "star")+(f" · {silent(record)}" if silent(record) else ""))
    s = verdict.read(record/"star.json")
    if not (verdict.number(s, "star_density") and verdict.number(s, "star_radius")):
        return all_("WAITS" if silent(record) else "STOPPED", "star", "the catalogues give no density or no radius"+(f" · {silent(record)}" if silent(record) else ""))
    sign, why, _ = verdict.companion(s)
    if sign == "DIFFERS" and (first or verdict.two_lights(s, None)):    # two sets of lines or an eclipse of the star itself end it. Every other sign is asked in the odds, with a companion taken for certain (verdict.surely_double), unless `first`
        m = re.search(r"RUWE ([\d.]+) is above ([\d.]+)", why or "")
        extra = dict(stop_rule="the star shows no sign of a companion", **({"stop_value": float(m[1]), "stop_limit": float(m[2]), "stop_room": round(float(m[2])/float(m[1]), 4)} if m else {}))
        for r in list(left):
            end(r, "STOPPED", "star", f"the star shows a sign of a companion: {why}", light_sum=light_sum(data), **extra)
        return out
    lc_sum = light_sum(data)
    signals = (verdict.read(record/"signals.json") or {}).get("signals", [])
    number = {}
    for r in list(left):
        hit = number_of(r, signals)
        twin = None if hit else listed_twice(r, signals)
        if twin:
            end(r, "STOPPED", "period", f"it has the dips of {twin.get('name')}, listed twice"+(f" with {float(r['period_days']):g} and {twin['period']:g} days" if r.get("period_days") else ""), light_sum=lc_sum, stop_rule="period: listed twice")
            continue
        if not hit:
            end(r, "ERROR", "light", "the record of the star does not have the signal of the list", light_sum=lc_sum)
            continue
        number[r["signal"]] = hit[0]
        depth = hit[1].get("depth_ppm") or (float(r["depth_ppm"]) if r.get("depth_ppm") else None)
        radius = verdict.number(s, "star_radius")
        if depth and least_size(depth, radius)*math.sqrt(1.5) >= verdict.RADIUS:    # as large as that with an evenly bright star
            why, heavy = light_enough(record, hit[1], s)
            least = least_size(depth, radius)
            if why.startswith("NOT DONE") or why == verdict.NO_MASS_ERR:
                end(r, "WAITS", "size", why, light_sum=lc_sum)
            elif why.startswith(verdict.LOST):    # by the clock of the list. The light knows it better, and then the verdict asks again
                continue
            elif why and least >= verdict.RADIUS:
                end(r, "STOPPED", "size", f"a dip of {depth:.0f} ppm at a star of {radius:.2f} solar radii needs at least {least:.1f} Earth radii, and {why}", light_sum=lc_sum, radius_least=round(least, 2), body=heavy, stop_rule=f"it is smaller than {verdict.RADIUS:.0f} Earth radii", stop_value=round(least, 4), stop_limit=verdict.RADIUS, stop_room=round(verdict.RADIUS/least, 4))
    if not left:
        return out
    # The catalogue and signal inputs above must stay fixed while bringing curves.
    if deferred:
        if stopped := bring("curves"):
            return stopped
        if not has_light():
            incomplete = next((c["why"] for c in data.get("checks", []) if c["what"] == "list of the files" and c["state"] != "OK"), None)
            if incomplete:
                return all_("WAITS", "light", incomplete)
            return all_("STOPPED", "light", fetch.NO_LIGHT)
        lc_sum = light_sum(data)
    # ---- the period
    if not (go("explain") and go("settle")):
        why = failed(record, "explain" if pp.state(record).get("explain", {}).get("state") != "DONE" else "settle")
        return all_("WAITS" if raw.MISSING in why or why in (pp.TIMED_OUT, pp.PARK_HOLD) else "STOPPED" if re.search(r"no light curve with more than|no light curve of a known kind", why) else "ERROR", "light" if "no light curve" in why else "period", why)
    if unlisted(record, star) and not (go("explain") and go("settle")):    # what the light has besides goes the same way
        why = failed(record, "explain" if pp.state(record).get("explain", {}).get("state") != "DONE" else "settle")
        return all_("WAITS" if raw.MISSING in why or why in (pp.TIMED_OUT, pp.PARK_HOLD) else "ERROR", "period", why)
    got = verdict.read(record/"settle.json")
    for r in own_rows(record, rows):
        x = last_lines(folder).get(r["signal"], {})
        if x.get("end") == "STOPPED" or x.get("end") == "PASSED" and STAGES.index(x["stage"]) >= UP_TO[to]:    # it is through already, and an earlier stage may not take its place
            continue
        number[r["signal"]] = r["signal"].rsplit(".", 1)[1]
        left.append(r)
        if least_size(r["depth_ppm"], verdict.number(s, "star_radius")) >= verdict.RADIUS:
            least = least_size(r["depth_ppm"], verdict.number(s, "star_radius"))
            end(r, "STOPPED", "size", f"a dip of {r['depth_ppm']:.0f} ppm at a star of {verdict.number(s, 'star_radius'):.2f} solar radii needs at least {least:.1f} Earth radii", light_sum=lc_sum, radius_least=round(least, 2), stop_rule=f"it is smaller than {verdict.RADIUS:.0f} Earth radii", stop_value=round(least, 4), stop_limit=verdict.RADIUS, stop_room=round(verdict.RADIUS/least, 4))
    if not left:
        return out
    facts, (kind, curves) = {}, rests_on(data)
    for r in list(left):
        x = got["signals"].get(number[r["signal"]]) or dict(state="NOT FOUND")
        facts[r["signal"]] = f = dict(number=number[r["signal"]], settle={k: x.get(k) for k in ("state", "period", "epoch", "hours", "depth_ppm", "sigma", "error_b", "error", "agreed", "chances", "periods", "listed_period", "orbits", "beside_the_list", "end", "same_as") if x.get(k) is not None}, light_curves=got["light_curves"], light_sum=lc_sum, span_days=got["span_days"], rests_on=kind, light=curves, runs=got["runs"])
        if x["state"] not in ("SETTLED", "CORRECTED"):
            end(r, "STOPPED", "period", x["state"], stop_rule=f"period: {x['state']}", **f)
        elif x["error"] >= wrong:
            end(r, "STOPPED", "chance", f"the chance of a wrong period is {x['error']:.2g}", stop_rule=f"no other period: settled, and the chance is below {wrong}", stop_value=x["error"], stop_limit=wrong, stop_room=round(wrong/x["error"], 4) if x["error"] else None, **f)
        elif not x["agreed"]:
            end(r, "STOPPED", "agreement", "the older rules do not settle this period", stop_rule="second program settles the same period", **f)
    if left and got["span_days"] > 100:
        try:
            held = gap_aliases(record, [number[r["signal"]] for r in left], wrong)
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            why = str(exc)[:300]
            return all_("WAITS" if raw.MISSING in why else "ERROR", "period", why)
        for r in list(left):
            g = held.get(number[r["signal"]])
            if g and g.get("state") == "OPEN":
                f = facts[r["signal"]]
                f["settle"] = dict(f["settle"], state="OPEN", periods=g["periods"], chances=g["chances"], days_differ=g["days_differ"], gap_alias_error=g["p_other"])
                end(r, "STOPPED", "period", "OPEN", stop_rule="period: OPEN", **f)
            elif g and g.get("state") == "NOT TESTED":
                f = facts[r["signal"]]
                f["settle"] = dict(f["settle"], state="NOT TESTED")
                end(r, "STOPPED", "period", f"NOT TESTED: {g.get('why') or 'gap alias check could not run'}", stop_rule="period: NOT TESTED", **f)
    s_curves = settled_curves(record, data)
    ex_list = passed_exams()
    unlikes = unlike_exams(record, ex_list)
    direct_exam, _ = covering_exam(record, exams=ex_list, curves=s_curves, check_size=False)
    alone_cache = {}
    if left and direct_exam is None:
        cand_kinds = []
        if _files_of(data, "two-minute") and not unlikes.get("exam 2"):
            cand_kinds.append("two-minute")
        if _files_of(data, "TESS") and not unlikes.get("exam 3 (TESS)"):
            cand_kinds.append("TESS")
        for m in ("K2", "Kepler"):
            if _files_of(data, m) and not unlikes.get(f"exam 3 ({m})"):
                cand_kinds.append(m)
        for ck in cand_kinds:
            got_a = light_alone(record, star, ck)
            if got_a is not None:
                sub_dir = record.parent/ALONE_DIRS[ck]/record.name
                alone_cache[ck] = (got_a, settled_curves(sub_dir))
    for r in left:
        nn = number[r["signal"]]
        word, why_c = certified(s_curves, got["signals"][nn], None, nn, unlikes, wrong, exams=ex_list)
        if word == NOT_YET and alone_cache:
            for ck, (got_a, a_curves) in alone_cache.items():
                w2, y2 = certified(s_curves, got["signals"][nn], got_a, nn, unlikes, wrong, exams=ex_list, alone_kind=ck, alone_curves=a_curves)
                if w2 != NOT_YET:
                    word, why_c = w2, y2
                    break
                word, why_c = w2, y2
        facts[r["signal"]]["exam"], facts[r["signal"]]["exam_why"] = word, why_c
    if to == "settle" or not left:
        for r in list(left):
            end(r, "PASSED", "agreement", **facts[r["signal"]])
        return out
    # ---- pixels, and everything that can be measured
    if not go("fetch"):
        why = failed(record, "fetch")
        return all_("ERROR" if ours_to_mend(why) else "WAITS", "measured", why)
    why = raw.gap(record)    # the fetch above has asked for them once more
    if why:
        return all_("WAITS", "measured", why)
    pp.join_own(record)
    for r in left:
        complete(record, number[r["signal"]], got)
    go("star")
    go("explain")
    go("settle")
    if to == "ready":    # everything that needs the fast period search is done: another computer may measure
        for r in list(left):
            end(r, "PASSED", "agreement", **facts[r["signal"]])
        return out
    tried = {number[r["signal"]] for r in left}
    for r in list(left):
        nn = number[r["signal"]]
        row = next((x for n, x in pp.signals(record) if n == nn), None)
        if row is None:
            end(r, "STOPPED", "measured", "the lists give no epoch, length or depth, or one that cannot be", **facts[r["signal"]])
        elif not go("measure", nn, row):
            state = pp.state(record).get(f"measure {nn}", {})
            end(r, "WAITS" if raw.MISSING in str(state.get("why") or "") or state.get("why") == pp.TIMED_OUT else "STOPPED" if state.get("state") == "UNSEEN" else "ERROR", "measured", state.get("why"), **facts[r["signal"]])
        else:
            planet = verdict.read(record/f"planet_{nn}.json")
            size = verdict.number(planet, "planet_radius")
            if size is not None and size >= verdict.RADIUS and any("planet_radius_least" in e for e in ex_list):
                exam, why = covering_exam(record, exams=ex_list, number=nn, size=size, check_size=True)
                facts[r["signal"]].update(exam=_cert_word(exam) if exam else NOT_YET,
                                          exam_why=_direct_why(exam) if exam else why)
            pw = pixels_word(planet)
            facts[r["signal"]].update({k: v for k, v in dict(radius=verdict.number(planet, "planet_radius"), transits=verdict.number(planet, "transits_used"), epoch=verdict.number(planet, "epoch"), hours=verdict.number(planet, "duration"), depth_ppm=verdict.number(planet, "depth_mean"), pixels_word=pw).items() if v is not None})
            no, _ = standing(record, nn)
            if no:    # nothing that comes later can mend it
                end(r, "STOPPED", "gates", "; ".join(f"{x['rule']}: {x['why'][:120]}" for x in no), rules=[x["rule"] for x in no], failed_rules=rule_detail(no), another_cause=any(x["another_cause"] for x in no), **facts[r["signal"]])
    if not left:
        return out
    kind, why = pp.measure_confirmed(record, go, skip=tried)
    if kind:
        return all_(kind, "measured", why)
    nn0 = number[left[0]["signal"]]
    good = go("followup", nn0)
    for r in list(left):
        no, open_ = standing(record, number[r["signal"]])
        if no:
            end(r, "STOPPED", "gates", "; ".join(f"{x['rule']}: {x['why'][:120]}" for x in no), rules=[x["rule"] for x in no], failed_rules=rule_detail(no), another_cause=any(x["another_cause"] for x in no), **facts[r["signal"]])
        elif not good:
            why = failed(record, f"followup {nn0}")
            end(r, "ERROR" if ours_to_mend(why) else "WAITS", "gates", why, **facts[r["signal"]])
        elif any(x["rule"].startswith(WAIT) for x in open_):
            end(r, "WAITS", "gates", silent(record), **facts[r["signal"]])
        elif open_:
            end(r, "STOPPED", "gates", "not tested: "+"; ".join(f"{x['rule']}: {x['why'][:120]}" for x in open_), rules=["not tested: "+x["rule"] for x in open_], failed_rules=rule_detail(open_), **facts[r["signal"]])
        elif to == "gates":
            end(r, "PASSED", "gates", **facts[r["signal"]])
    if not left:
        return out
    # ---- the odds
    if verdict.scatters(record) and (why := speeds.bring(record)):    # without them nobody can tell a companion from one wrong speed
        for r in list(left):
            end(r, "WAITS", "odds", why)
        return out
    speeds.path(record)
    for r in list(left):
        nn = number[r["signal"]]
        cause = pp.other_cause(record, nn)
        if cause:
            end(r, "STOPPED", "gates", cause, **facts[r["signal"]])
        elif not run_odds(record, star, nn, next(x for n, x in pp.signals(record) if n == nn)):
            why = failed(record, f"fpp {nn}")
            end(r, "WAITS" if raw.MISSING in why or "Gaia DR3 did not answer" in why else "ERROR", "odds", why, **facts[r["signal"]])
        else:
            odds = verdict.read(record/f"fpp_{nn}.json")
            planet = verdict.read(record/f"planet_{nn}.json")
            facts[r["signal"]].update(fpp=verdict.number(odds, "fpp"), fpp_plain=verdict.number(odds, "fpp_plain"), fpp_upper_95=verdict.number(odds, "fpp_upper_95"), nfpp=verdict.number(odds, "nfpp_plain"), nfpp_corrected=verdict.number(odds, "nfpp"), causes=causes(odds), radius=verdict.number(planet, "planet_radius"))
            if any(c["what"] == STOPPED for c in odds["checks"]):
                fpp_v, nfpp_v = facts[r["signal"]]["fpp"], facts[r["signal"]]["nfpp"]
                lim_rule = f"the chance of another cause is below {verdict.FPP}" if fpp_v is not None and fpp_v >= verdict.FPP else f"the part of known neighbours is below {verdict.NFPP}"
                lim_val, lim_cap = (fpp_v, verdict.FPP) if fpp_v is not None and fpp_v >= verdict.FPP else (nfpp_v, verdict.NFPP)
                end(r, "STOPPED", "odds", f"another cause has {fpp_v:.2g}, known neighbours {nfpp_v:.2g}: {', '.join(f'{k} {v:.2g}' for k, v in facts[r['signal']]['causes'].items())}", stop_rule=lim_rule, stop_value=lim_val, stop_limit=lim_cap, stop_room=round(lim_cap/lim_val, 4) if lim_val else None, **facts[r["signal"]])
    for r in list(left):    # with the odds of the others of the star, that may vouch for it
        nn = number[r["signal"]]
        judged = verdict.judge(**verdict.inputs(record, nn))
        if (judged.get("odds") or {}).get("used") is not None:
            facts[r["signal"]]["fpp_used"] = judged["odds"]["used"]
        if judged.get("waits_for"):
            facts[r["signal"]]["waits_for_candidates"] = judged["waits_for"]
        if (judged.get("odds") or {}).get("partners"):
            facts[r["signal"]]["family_confirmed"] = dict(partners=judged["odds"]["partners"], factor=judged["odds"]["factor"], fpp_alone=judged["odds"]["alone"], fpp_with_factor=judged["odds"]["used"], rule_version=judged["odds"].get("rule_version"))
        no = [x for x in judged["rules"] if x.get("decides", True) and x["state"] == verdict.NO and not x["rule"].startswith(LATER)]
        open_ = [x for x in judged["rules"] if x.get("decides", True) and x["state"] == verdict.OPEN and not x["rule"].startswith(LATER)]
        if no:
            end(r, "STOPPED", "odds", "; ".join(f"{x['rule']}: {x['why'][:120]}" for x in no), rules=[x["rule"] for x in no], failed_rules=rule_detail(no), **facts[r["signal"]])
        elif open_:
            _, bad_odds, _ = verdict.odds_record(record, nn)
            if bad_odds:
                end(r, "ERROR", "odds", "; ".join(bad_odds)[:300], rules=["not tested: "+x["rule"] for x in open_], failed_rules=rule_detail(open_), **facts[r["signal"]])
            elif any(x["rule"].startswith(WAIT) for x in open_):
                end(r, "WAITS", "odds", silent(record), **facts[r["signal"]])
            else:
                end(r, "STOPPED", "odds", "not tested: "+"; ".join(f"{x['rule']}: {x['why'][:120]}" for x in open_), rules=["not tested: "+x["rule"] for x in open_], failed_rules=rule_detail(open_), **facts[r["signal"]])
        elif to == "odds":
            end(r, "PASSED", "odds", **facts[r["signal"]])
    if not left:
        return out
    # ---- has somebody settled it? (single whitelist gate: never PASSED without a reader answer)
    if not go("prior", quick="lean"):
        why = failed(record, "prior")
        return all_("ERROR" if ours_to_mend(why) else "WAITS", "earlier", why)
    known = pp.settled_ones(record, [(n, x) for n, x in pp.signals(record) if n in {number[r["signal"]] for r in left}])
    for r in list(left):
        if number[r["signal"]] in known:
            said = " · ".join(str(x) for x in known[number[r["signal"]]])[:400]
            end(r, "STOPPED", "earlier", said, earlier_work=said, **facts[r["signal"]])
    if left and not go("verdict"):
        return all_("ERROR", "earlier", failed(record, "verdict"))
    kinds = (verdict.read(record/"verdict.json") or {}).get("signals", {})
    for r in list(left):
        nn = number[r["signal"]]
        v = kinds.get(nn) or dict(verdict="UNDECIDED", rules=[])
        more = dict(
            facts[r["signal"]], verdict=v["verdict"],
            **({"fpp_used": (v.get("odds") or {}).get("used")} if (v.get("odds") or {}).get("used") is not None else {}),
            **({"waits_for_candidates": v["waits_for"]} if v.get("waits_for") else {}),
            **({"family_confirmed": dict(partners=v["odds"]["partners"], factor=v["odds"]["factor"], fpp_alone=v["odds"]["alone"], fpp_with_factor=v["odds"]["used"], rule_version=v["odds"].get("rule_version"))} if (v.get("odds") or {}).get("partners") else {}),
        )
        no = [x for x in v["rules"] if x["state"] != verdict.YES and x.get("decides", True)]
        why = "; ".join(f"{x['rule']}: {x['why'][:120]}" for x in no)
        g_state, g_why, _ = prior.earlier_gate(record, nn, judged=v)
        if g_state == "STOPPED":
            end(r, "STOPPED", "earlier", g_why, earlier_work=g_why, rules=[x["rule"] for x in no], failed_rules=rule_detail(no), **more)
        elif g_state == "WAITS":
            end(r, "WAITS", "earlier", g_why, rules=[x["rule"] for x in no], failed_rules=rule_detail(no), **more)
        elif g_state == "OK" and v["verdict"] == "VALIDATED":
            end(r, "PASSED", "earlier", "", rules=[], failed_rules=[], **more)
        elif v["verdict"] in ("UNDECIDED", "TO BE EXPLAINED"):
            end(r, "WAITS", "earlier", why, rules=[x["rule"] for x in no], failed_rules=rule_detail(no), **more)
        else:
            end(r, "STOPPED", "earlier", why or g_why, rules=[x["rule"] for x in no], failed_rules=rule_detail(no), **more)
    return out


def period_changed(x, record):
    """A held period is due again only with new inputs. once checks under lock."""
    if not x or x.get("end") != "WAITS" or x.get("stage") != "period" or x.get("why") != pp.PARK_HOLD:
        return False
    previous = pp.state(record).get("explain", {}).get("park_input")
    return bool(previous and previous != pp.digest(record, "explain", used=True))


def open_(x, deep, again=(), record=None):
    """True when a signal's last bulk.jsonl line still needs work up to stage index `deep`."""
    if interruption(x):
        return True
    if x and x.get("repeat_errors", 0) >= 2 and x["stage"] not in again and x.get("commit") and x["commit"] == pp.commit():
        return False    # the same error twice with this very program. Another program may do better, so it is tried again
    if (record is not None and deep >= MEASURED and x and x.get("number")
            and x.get("stage") in STAGES[MEASURED:] and x.get("end") in ("PASSED", "STOPPED")):
        # A closed row otherwise never reaches pipe's measurement check.
        planet = verdict.read(record/f"planet_{str(x['number']).zfill(2)}.json")
        if verdict.old_half_orbit(planet):
            return True
    old = x and x["stage"] == "period" and x["why"] == "ANOTHER PERIOD" and (x.get("settle") or {}).get("agreed") and "end" not in x["settle"]    # from before the light was asked whether it excludes the listed period (28 December 2026)
    since = min((STAGES.index(s) for s in again if s in STAGES), default=None)
    rejudge = bool(x and (x["stage"] in again or since is not None and x["stage"] in STAGES and STAGES.index(x["stage"]) >= since and x["end"] in ("STOPPED", "PASSED")))
    return x is None or old and deep > 5 or x["end"] in ("WAITS", "ERROR") and not any(t in str(x.get("why")) for t in (pp.TIMED_OUT, pp.PARK_HOLD)) or rejudge or x["end"] == "PASSED" and STAGES.index(x["stage"]) < deep


def images_changed(record, line, table):
    """Reopen completed decisions that actually reached the odds."""
    if table is None or not line or line["stage"] not in ("odds", "earlier") or line["end"] not in ("STOPPED", "PASSED"):
        return False
    step = line.get("steps", {}).get(f"fpp {line.get('number')}", {})
    return step.get("image_rights_sha256") != image_rights.odds_input(record, table)


def bulk(table, folder, place, to="earlier", workers=4, most=None, tidy=False, say=print, run=one, again=(), first=True, rounds=(), sleep=time.sleep, unanswered=None):
    """Run this list. again reopens stages. unanswered, if supplied, collects unresolved signal names."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    changed = archives.daily() if run is one else []
    need(not changed, f"an archive gives another answer than it should: {changed}. Look at tools/archives --check")
    stars, done = rows_of(table)[:most], last_lines(folder)
    lane = odds_guard.lane(folder) if run is one and to in ("gates", "odds", "earlier") else None
    deep = UP_TO[to]
    whole = lambda s, some: [*some, *own_rows(place(folder, s), some)]    # with what only the light has
    for s, _ in stars if run is one and to in ("ready", "gates") else ():    # not on the way to the odds: a new signal in signals.json asks explain and measure again, and the computer that works out odds may lack the processor for that
        rec = place(folder, s)
        if not lane:
            owed(rec, s)
        elif rec.is_dir():
            with (rec/".lock").open("a") as f:
                fcntl.flock(f, fcntl.LOCK_EX)
                owed(rec, s)
    rights = image_rights.by_tic() if deep >= UP_TO["odds"] and image_rights.configured() else None
    todo = [(s, [r for r in whole(s, some) if open_(line := done.get(r["signal"]), deep, again, place(folder, s))
                 or images_changed(place(folder, s), line, rights) or run is one and period_changed(line, place(folder, s))]) for s, some in stars]
    todo = [(s, some) for s, some in todo if some]
    # Respect explicit rejudgement and the existing checks for changed inputs.
    reopen = {r["signal"] for _, some in todo for r in some
              if again or done.get(r["signal"], {}).get("stage") in ("odds", "earlier")}
    say(f"{len(stars)} stars in the list, {len(todo)} to do, up to the stage {to}")

    streaming = deep > UP_TO["gates"] and run is one
    capacity = odds_guard.capacity_root(folder, lane) if streaming else None

    def work(star, some, target, numbers=None):
        rec = place(folder, star).resolve()
        # At handoff the runner may already have taken or finished the star.
        # An explicit rejudgement has already reopened and recorded its gates.
        again_here = reopen if numbers is None else ()
        with odds_guard.claim(lane, rec, some, reopen=again_here) as picked, ExitStack() as budget:
            if picked is None:
                say(f"{star} WAITS for another writer")
                return []
            if len(picked) != len(some):
                say(f"{star}: gate or odds already recorded in another run")
            if not picked or (folder/"stop").exists():
                return []
            if numbers is not None:
                waiting = False
                while not odds_guard.reserve(budget, capacity, folder):
                    if not waiting:
                        say(f"{star} waits for an odds slot and slice memory")
                        waiting = True
                    if (folder/"stop").exists():
                        return []
                    time.sleep(1)
                if (folder/"stop").exists():
                    return []
                # --ahead writes before one() takes .lock. Keep the lane across both.
                with ExitStack() as records:
                    if lane:
                        try:
                            odds_guard.exclusive(records, rec/".lock")
                        except BlockingIOError:
                            say(f"{star} WAITS for the record lock")
                            return []
                    pairs = [(rec, numbers[r["signal"]]) for r in picked]
                    pairs = [(path, nn) for path, nn in pairs if not (path/f"fpp_{nn}.json").is_file()]
                    if pairs and star not in alone:
                        together_odds(folder, pairs, 1, say)
            token = pp.bulk_attempt.set(pp.BulkAttempt(star in alone, final, set()))
            try:
                got = run_one(star, picked, target)
            finally:
                pp.bulk_attempt.reset(token)
            for line in got:
                odds_guard.remember(lane, rec, line)
            return got

    def run_one(star, some, to):
        if (folder/"stop").exists():
            return []
        try:
            got = run(star, some, folder, place, to, **({"first": first} if run is one else {}))
        except ledger.NoPlace:
            raise
        except Exception as exc:    # one broken star may not end the run
            rec = place(folder, star).resolve()
            # The previous gate can have the same timestamp as this failure.
            # Only this call's own durable rows survive a partial exception.
            written = pp.bulk_attempt.get().written
            got = [tell(folder, r, star, "ERROR", "?", f"{type(exc).__name__}: {str(exc)[:300]}", record=rec)
                   for r in some if r["signal"] not in written]
            if streaming and to == "gates":
                # A sibling can fail after tell() durably passed another gate.
                now = last_lines(folder)
                got.extend(x for r in whole(star, some) if r["signal"] in written and (x := now.get(r["signal"]))
                           and x["stage"] == "gates" and x["end"] == "PASSED")
        if tidy and got and all(x["end"] == "STOPPED" and STAGES.index(x["stage"]) < MEASURED for x in got):    # what was measured keeps its light and its pixels: the rules, and the question which star loses the light, can then be asked again without the archive
            raw.away(place(folder, star))
        return got

    def report(lines):
        for x in lines:
            say(f"{x['signal']:18} {x['end']:8} {x['stage']:10} {x['why'][:150]} · next={ledger.routed(x)['next']}")

    def through(lot):
        """Drain this lot, including the stars started during archive collection."""
        target = "gates" if streaming else to
        pending = []

        def finish(star, siblings, numbers):
            report(work(star, siblings, to, numbers))

        def all_of(group):
            with ThreadPoolExecutor(workers) as pool:
                jobs = {pool.submit(work, s, rows, target): (s, rows) for s, rows in group}
                for job in as_completed(jobs):
                    lines = job.result()
                    report(lines)
                    if not streaming or (folder/"stop").exists():
                        continue
                    star, rows = jobs[job]
                    numbers = {x["signal"]: x["number"] for x in lines
                               if x["stage"] == "gates" and x["end"] == "PASSED"}
                    if numbers:
                        siblings = [r for r in whole(star, rows) if r["signal"] in numbers]
                        pending.append(odds.submit(finish, star, siblings, numbers))

        # At most one lot of pending stars. The two producers run in sequence,
        # so the side thread must join before the second producer or the drain.
        with ThreadPoolExecutor(min(2, workers)) as odds, ThreadPoolExecutor(1) as side:
            first_ = collect(lot, side, all_of)
            all_of([x for x in lot if x not in first_])
            for job in as_completed(pending):
                job.result()

    def collect(lot, side, all_of):
        new = [s for s, _ in lot if not (place(folder, s)/"settle.json").is_file()]
        first_ = []
        if run is one and len(new) > 1 and not (folder/"stop").exists():
            lot_rows = together.places([dict(ID=some[0]["tic"]) if some[0].get("tic") else dict(KIC=some[0]["kic"]) for s, some in lot if some and (some[0].get("tic") or some[0].get("kic")) and not (place(folder, s)/"identity.json").is_file()], fetch, say)
            # Identity collection writes the record before one() takes its lock.
            with ExitStack() as records:
                free = []
                for s in new:
                    if lane:
                        rec = place(folder, s).resolve()
                        rec.mkdir(parents=True, exist_ok=True)
                        try:
                            odds_guard.exclusive(records, rec/".lock")
                        except BlockingIOError:
                            continue
                    free.append(s)
                if free:
                    together.who_are_they(free, folder, fetch, place, say, lot_rows=lot_rows)
            ready = together.answered(folder, fetch)
            first_ = [x for x in lot if ready(place(folder, x[0]))]
            ready_jobs = side.submit(all_of, first_)
            for wait in (0, *rounds[:1]):    # one question for many stars is worth waiting for: star by star the same takes hours, and an archive in trouble then gets a hundred times as many
                if wait:
                    say(f"the archives did not answer all questions for many stars, once more in {wait//60} minutes")
                    if not pause(wait):
                        break
                if first:
                    results = [together.observations(folder, fetch, say=say)]
                    skip = together.without_light(folder, fetch)
                    results.extend(f(folder, fetch, say=say, skip=skip) for f in (together.together, together.around))
                else:
                    results = [f(folder, fetch, say=say) for f in (together.together, together.around, together.observations)]
                if all(a == b for a, b in results):
                    break
            ready_jobs.result()
        return first_

    def pause(seconds):
        if seconds:
            say(f"next try in {seconds} seconds")
            # Remain responsive to FOLDER/stop even during a long archive outage.
            if sleep is time.sleep:
                while seconds > 1 and not (folder/"stop").exists():
                    sleep(1)
                    seconds -= 1
            if not (folder/"stop").exists():
                sleep(seconds)
        return not (folder/"stop").exists()

    alone = set()
    for turn, wait in enumerate((0, *rounds)):
        if (folder/"stop").exists():
            break
        final = turn == len(rounds)
        now = last_lines(folder) if turn else done
        normal, delayed = [], []
        delay = 0
        for star, rows in todo:
            if turn:
                rows = [r for r in whole(star, rows)
                        if (x := now.get(r["signal"])) and (interruption(x) or
                            x["end"] == "WAITS" and not any(t in str(x.get("why")) for t in (pp.TIMED_OUT, pp.PARK_HOLD)))]
            if not rows:
                continue
            lines = [now.get(r["signal"]) for r in rows]
            if any(interruption(x) == "memory" for x in lines):
                alone.add(star)
            rest = archive_delay(place(folder, star), lines)
            delay = max(delay, rest)
            (delayed if rest > wait else normal).append((star, rows))
        if not normal and not delayed:
            break
        start = time.monotonic()
        for group, seconds in ((normal, wait), (delayed, delay)):
            if not group:
                continue
            if not pause(max(0, seconds-int(time.monotonic()-start))):
                break
            batch = [(s, rows) for s, rows in group if s not in alone]
            for i in range(0, len(batch), LOT):
                through(batch[i:i+LOT])
            # through joins the gate, collection and streaming odds pools.
            for star, rows in group:
                if star in alone and not (folder/"stop").exists():
                    say(f"{star}: retry alone with one worker after a possible memory failure")
                    through([(star, rows)])

    result = count(folder, table)
    if unanswered is not None:
        # Include a stopped run's unwritten rows and incomplete streaming handoffs.
        # Ignore other lists sharing this folder, including their discoveries.
        def answered(x):
            return x and (x["end"] == "STOPPED" or x["end"] == "PASSED"
                          and x["stage"] in STAGES and STAGES.index(x["stage"]) >= deep)

        for star, rows in stars:
            for r in whole(star, rows):
                if answered(result[1].get(r["signal"])):
                    continue
                other = lane and odds_guard.covered(lane, r, place(folder, star), queue=False)
                if (other is True and deep <= UP_TO["gates"]) or (isinstance(other, dict) and answered(other)):
                    continue
                unanswered.add(r["signal"])
    return result


def together_odds(folder, some, workers, say, call=subprocess.run):
    """tools/fpp --ahead for these signals. What does not come of it, tools/fpp works out by itself."""
    with ThreadPoolExecutor(4) as pool:
        lost = [why for why in pool.map(speeds.path, dict.fromkeys(record for record, _ in some)) if why]
    if lost:
        say(f"the path of the star in Gaia DR4 is missing for {len(lost)} stars, their odds go on without it: {lost[0][:160]}")
    # --ahead has no discovery option. Leave these trials to the verified
    # per-signal call, instead of calculating them twice with different inputs.
    if image_rights.configured():
        rights = image_rights.by_tic()
        some = [(rec, nn) for rec, nn in some if not image_rights.odds_input(rec, rights)]
        if not some:
            return
    # Independent stars must never overwrite one another's --ahead manifest.
    with tempfile.NamedTemporaryFile("w", dir=folder, prefix="ahead-") as f, (Path(folder)/"ahead.log").open("a") as log:
        f.writelines(f"{record} {nn}\n" for record, nn in some)
        f.flush()
        code = call([str(Path(__file__).resolve().parents[2]/"tools/fpp"), "--ahead", f.name, str(workers)], stdout=log, stderr=log).returncode
    say(f"the odds of {len(some)} signals in one pool: {'done' if not code else f'{pp.ended_why(code)}, see ahead.log'}")


def count(folder, table=None):
    """What became of all signals: [(stage, end, how many)] and the reasons."""
    some = last_lines(folder)
    if table:
        names = {r["signal"] for _, rows in rows_of(table) for r in rows}
        some = {k: v for k, v in some.items() if k in names or v.get("found_by") == FOUND}
    out = {}
    for x in some.values():
        out[x["stage"], x["end"]] = out.get((x["stage"], x["end"]), 0)+1
    return sorted(out.items(), key=lambda k: (STAGES.index(k[0][0]) if k[0][0] in STAGES else 99, k[0][1])), some
