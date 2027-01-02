"""One star from its name to a record that decides. Programs do every step; a model is asked for a few plain sentences at the end.

  tools/pipe STAR RECORD [--only NN ...] [--even-so] [--again STEP ...] [--quick | --lean]
  tools/pipe RECORD                  where the record stands

The steps (RECORD.md says what each one writes)
  fetch      names, catalogues, signals, light curves
  prior      did somebody settle this already? If so the rest is not started, unless --even-so
  star       the star, worked out again
  measure    each planet
  followup   images, spectra, observations from the ground
  fpp        the chance of another cause
  verdict    fixed rules
  words      the text of the short paper, by program. A writer may smooth it afterwards
  short      the paper, the first page of the repository, the post, and the repository, in RECORD/paper
  again      the repository, worked out again from its own files. If anything differs the paper does not count

A step runs again only if what it reads has changed. A step that fails says so, and the steps that do not need it go on, but no paper is written:
a failed program is a fault of ours and nothing that a reader should learn about a planet. Nothing is uploaded.
"""
import argparse
from contextvars import ContextVar
import csv
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
if __name__ == "__main__":
    import seal
    seal.off_line()
from core import need
import archives
import beats
import issues
import ledger
import raw
import verdict

TOOLS = HERE.parents[1]/"tools"
LOCK = threading.Lock()
STEPS = ledger.PIPE_STAGES
NEEDS = {    # what each step reads. NN stands for the number of the planet
    "fetch": ("star.txt", "own_signals.json"), "prior": ("identity.json", "signals.json"), "star": ("catalogues.json", "identity.json", "prior.json"), "settle": ("signals.json", "explanation.json"), "explain": ("signals.json", "star.json", "data.json"), "measure": ("signals.json", "star.json", "data.json", "catalogues.json", "explanation.json"), "blind": ("signals.json", "star.json", "data.json"), "followup": ("identity.json", "planet_NN.json"),
    "fpp": ("star.json", "planet_NN.json", "planet_*.json", "followup_NN.json", "followup.json", "data.json", "catalogues.json", "explanation.json", "gaia_dr3_neighbours.csv", "gaia_dr4_neighbours.csv", "tic_neighbours.csv", "gaia_dr4_epoch_astrometry*.fits", "gaia_dr4_epoch_image*.fits", "companions*.json"), "verdict": ("identity.json", "catalogues.json", "signals.json", "data.json", "star.json", "planet_NN.json", "fpp_NN.json", "followup_NN.json", "followup.json", "prior.json", "followup/gaia_dr4_speeds*.csv"),
    "words": ("verdict.json", "star.json", "planet_NN.json", "fpp_NN.json", "followup_NN.json", "followup.json", "prior.json", "identity.json", "catalogues.json", "signals.json"), "short": ("words.json", "verdict.json", "planet_NN.json", "fpp_NN.json", "followup_NN.json", "prior.json", "star.json"), "again": ("paper/repository/SHA256SUMS.txt",)}
MAKES = {"fetch": "data.json", "prior": "prior.json", "star": "star.json", "settle": "settle.json", "explain": "explanation.json", "measure": "planet_NN.json", "blind": "blind_NN.json", "followup": "followup.json", "fpp": "fpp_NN.json", "verdict": "verdict.json", "words": "words.json", "short": "paper/paper.pdf", "again": "again.json"}
ONLY = {("explain", "star.json"): "star_density"}    # of this file the step reads one number and nothing else. DR4 of Gaia writes star.json anew, and the search for the periods, an hour of work, has not changed for it
EACH = ("measure", "blind", "followup", "fpp")    # once for each planet
PROGRAM = {"followup": "observers", "blind": "seek"}    # an older module is called followup, and the search is asked without a word about the signal
WITH = {"star": ("companion_numbers.py", "rulebook.py", "gaia_facts.py"),
        "verdict": ("companion_numbers.py", "rulebook.py", "gaia_facts.py"),
        "explain": ("decide.py", "decide_plain.py", "waved.py", "joint.py", "fast.py", "decide.c", "kernels.c", "hsu2019.csv", "honest.py", "second.py", "period_law.json", "pairs_kepler.json"),
        "measure": ("where.py", "roll.py", "where.json", "where_kepler.json", "where_prior.json", "measure_kernels.c", "fast.py"), "fpp": ("verdict.py", "fpp_fast.py", "fpp_kernels.c", "unseen.json", "pixels.json", "orbits.py", "orbits.json", "pictures.py", "pictures.json")}    # what decides beside the program itself: a new version of one of these asks again
# 21600 s (6 hours) for explain, blind and measure is our own practical number to end a program that hangs; it decides nothing about a star.
LONG = {"fetch": 3600, "explain": 21600, "measure": 21600, "blind": 21600, "fpp": 5400}
TIMED_OUT = "took longer than 6 hours"


def _sig_name(sig):
    try:
        return signal.Signals(sig).name
    except ValueError:
        return f"signal {sig}"


def is_signal(code):
    """True when a process exit code represents a POSIX signal (negative returncode or shell 128+signal for 1..64)."""
    return code is not None and (code < 0 or 129 <= code <= 192)


def ended_why(code, said="", made=None):
    """Plain reason why a step failed, including POSIX signal kills (-9 / 137 -> SIGKILL; likely out of memory) and silent exits."""
    last = next((line.strip() for line in reversed((said or "").splitlines()) if line.strip()), "")
    if code is not None and code < 0:
        sig = -code
        name = _sig_name(sig)
        hint = "; likely out of memory" if sig == signal.SIGKILL else ""
        return (f"killed by signal {sig} ({name}{hint})" + (f": {last}" if last else ""))[:240]
    if code is not None and 129 <= code <= 192:
        sig = code-128
        name = _sig_name(sig)
        hint = "; likely out of memory" if sig == signal.SIGKILL else ""
        return (f"ended with code {code} ({name}{hint})" + (f": {last}" if last else ""))[:240]
    if last:
        return last[:240]
    if code == 0 and made is not None:
        return (f"ended with code 0 and unreadable {made.name}" if made.is_file() else f"ended with code 0 without writing {made.name}")[:240]
    if code is not None:
        return f"ended with code {code} and no output"
    return "no word"


_COMMIT = []


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def commit():
    """The short git commit of these programs, cached once per process, or None."""
    if not _COMMIT:
        try:
            got = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True)
            sha = got.stdout.strip() if got.returncode == 0 else ""
        except OSError:
            sha = ""
        if not sha and (HERE.parents[1]/"PUBLIC").is_file():
            sha = (HERE.parents[1]/"PUBLIC").read_text().strip()[:12]
        _COMMIT.append(sha or None)
    return _COMMIT[0]


def digest(record, step, nn=None, quick=False, program=None, used=False):
    """What the step would read now, and the program itself. The same digest means that running it again changes nothing. used: of a file in ONLY the one number that the step reads, and not the file."""
    h = hashlib.sha256()
    for name in NEEDS[step]:
        for p in [record/name.replace("NN", nn)] if nn and "*" not in name else sorted(record.glob(name.replace("NN", "*"))):
            h.update(name.encode()+(repr(verdict.number(verdict.read(p), ONLY[step, name])).encode() if used and (step, name) in ONLY else hashlib.sha256(p.read_bytes()).digest() if p.is_file() else b"-"))
    file = HERE/f"{PROGRAM.get(step, step)}.py"
    h.update(program if program is not None else file.read_bytes() if file.is_file() else b"-")
    for name in WITH.get(step, ()):
        h.update(name.encode()+(hashlib.sha256((HERE/name).read_bytes()).digest() if (HERE/name).is_file() else b"-"))
    if step == "short":    # the package names the version of the CLI that made it, so a new version makes it anew
        h.update(subprocess.run(["git", "-C", str(HERE), "rev-parse", "HEAD"], capture_output=True).stdout)
    h.update({True: b"a first look", "lean": b"only the verdict is asked for", "stop": b"no more trials once a limit is missed"}.get(quick, b"") if step == "fpp" or step == "prior" and quick == "lean" else b"")    # so that the full run is never taken as done
    return h.hexdigest()


def fresh(record, step, nn, old, quick=False):
    """The step was done, and with what the record and the program hold now it would do the same again."""
    if old.get("state") != "DONE":
        return False
    if step == "measure" and nn:
        # Even a matching step digest cannot certify a restored older planet file.
        try:
            planet = verdict.read(record/f"planet_{nn}.json")
        except (OSError, ValueError):
            return False
        if not isinstance(planet, dict) or verdict.old_half_orbit(planet):
            return False
        if old.get("half_orbit"):
            return old["half_orbit"].get("digest") == half_digest(record, nn)
    return old.get("digest") == digest(record, step, nn, quick) or bool(old.get("used")) and old["used"] == digest(record, step, nn, quick, used=True)


def _stored(record):
    p = record/"steps.json"
    return json.loads(p.read_text()) if p.is_file() else {}


def state(record):
    return {k: ledger.routed(v, k) if k.split()[0] in MAKES and v.get("state") else v
            for k, v in _stored(record).items()}


def note(record, key, *, base=None, **what):
    with LOCK, (record/".steps.lock").open("w") as fl:
        fcntl.flock(fl, fcntl.LOCK_EX)
        s = _stored(record)
        if base is None:
            c = commit()
            base = dict(at=now(), **({"commit": c} if c else {}))
        s[key] = {**base, **what}
        # A retry may inherit a failed step's destination from its base.
        s[key].pop("next", None)
        s[key] = ledger.routed(s[key], key)
        part = record/f"steps.json.{os.getpid()}.{threading.get_ident()}.part"    # two steps run side by side, and neither may read a half-written file
        part.write_text(json.dumps(s, indent=1, sort_keys=True)+"\n")
        part.replace(record/"steps.json")
        with (record/"log.txt").open("a") as f:
            label = key+" TESS half orbit" if "half_orbit" in what or "before_half_orbit" in what else key
            seconds = what.get("half_orbit", what).get("seconds", 0)
            f.write(f"{now()} {label} {what['state']} {seconds:.0f} s"+(f" · {what['why']}" if what.get("why") else "")+f" · next={s[key]['next']}\n")
    return s[key]["next"]


def take_over(record, step, old, why):
    """A program changed, and what it finds did not. What the version before (`old`, its bytes) made from the same input stays, and the log says why. Only for a change that was held against every answer that was ever kept."""
    done = []
    for key, s in list(state(record).items()):
        name, _, nn = key.partition(" ")
        if name == step and s["state"] == "DONE" and s.get("digest") == digest(record, step, nn or None, program=old):
            note(record, key, **{k: v for k, v in s.items() if k not in ("at", "digest", "used", "why")}, digest=digest(record, step, nn or None), why=f"taken over: {why}")
            done.append(key)
    return done


def put_aside(record):
    """The files of a signal that the lists do not have any more, for example of a planet that was listed twice. Left where they are, they would still be judged and printed."""
    p = record/"signals.json"
    if not p.is_file():
        return []
    got = json.loads(p.read_text())
    known = {str(r["number"]).zfill(2) for r in (got["signals"] if isinstance(got, dict) else got) if r.get("number")}
    gone = sorted({m[1] for q in record.glob("*_[0-9][0-9]*") if (m := re.match(r"(?:planet|fpp|followup|measured)_(\d\d)(?!\d)", q.name))}-known) if known else []
    for n in gone:
        (record/"put_aside").mkdir(exist_ok=True)
        for q in [q for q in record.glob(f"*_{n}*") if re.match(rf"(?:planet|fpp|followup|measured)_{n}(?!\d)", q.name)]:
            to = record/"put_aside"/q.name
            shutil.rmtree(to, ignore_errors=True) if to.is_dir() else to.unlink(missing_ok=True)
            q.rename(to)
        with LOCK, (record/".steps.lock").open("w") as fl:
            fcntl.flock(fl, fcntl.LOCK_EX)
            some = {k: v for k, v in _stored(record).items() if not k.endswith(" "+n)}
            part = record/f"steps.json.{os.getpid()}.{threading.get_ident()}.part"
            part.write_text(json.dumps(some, indent=1, sort_keys=True)+"\n")
            part.replace(record/"steps.json")
    return gone


def join_own(record):
    """Planets that no public list has stand in own_signals.json. They are put behind those of the lists, each time the lists were fetched."""
    own, p = record/"own_signals.json", record/"signals.json"
    if not own.is_file() or not p.is_file():
        return
    got, more = json.loads(p.read_text()), json.loads(own.read_text())["signals"]
    if isinstance(got, dict):
        listed = [s for s in got["signals"] if s.get("listed_by") != "this project"]
        new = dict(got, signals=listed+[s for s in more if str(s["number"]).zfill(2) not in {str(x["number"]).zfill(2) for x in listed}])
        if new != got:
            p.write_text(json.dumps(new, indent=1)+"\n")


def sensible(r):
    """Can a body on this orbit make such a dip? One entry of a list had a transit of 16.6 hours on an orbit of 2.2 days (TOI-420)."""
    return r["duration_hours"]/24 < .3*r["period"] and r["depth_ppm"] < .36e6


def signals(record, only=()):
    """The planets to work on: number, name, period. A dip without a period, and a planet that never showed one, cannot be measured, and the text says so."""
    p = record/"signals.json"
    if not p.is_file():
        return []
    got = json.loads(p.read_text())
    rows = got["signals"] if isinstance(got, dict) else got
    out = [(str(r["number"]).zfill(2), r) for r in rows if r.get("number") and all(r.get(k) for k in ("period", "epoch", "duration_hours", "depth_ppm")) and sensible(r)]
    return [(n, r) for n, r in out if not only or n in only]


def dust(record):
    """All dust on this line of sight in V, if tools/fetch has it."""
    p = record/"catalogues.json"
    found = (json.loads(p.read_text()).get("irsa_dust") or {}) if p.is_file() else {}
    return round(3.1*found["sf11_ebv_mag"], 4) if isinstance(found.get("sf11_ebv_mag"), (int, float)) else None


def in_the_light(record):
    """{number: periods} of the signals of which a list has only every second or 29th dip (tools/settle, `orbits`): that of the light and that of the list. Others may have written about them with either, so the search for earlier work has to know both, whichever of them signals.json has."""
    p = Path(record)/"settle.json"
    got = json.loads(p.read_text()).get("signals") or {} if p.is_file() else {}
    return {n: [p for p in (x["period"], x.get("listed_period")) if p] for n, x in got.items() if x.get("orbits") and x.get("period")}


def command(step, record, nn, row, star, quick=False):
    t = lambda name: str(TOOLS/name)
    if step == "fetch":
        flags = {"catalogues": ["--catalogues"], "light": ["--light"], "curves": ["--light", "--again", "data"]}
        return [t("fetch"), star, str(record), *flags.get(quick, [])]
    if step == "prior":
        asked = [r for _, r in signals(record) if r.get("period")]
        off = lambda r: max([abs(v) for v in (((r.get("values") or {}).get("period") or {}).get(k) for k in ("err_plus", "err_minus")) if v] or [0])
        periods = [f"{r['period']}:{off(r)}" if off(r) else str(r["period"]) for r in asked]+[str(p) for n, some in in_the_light(record).items() for p in some if all(p != r["period"] for r in asked)]    # how far the clock of another star may be off, and how deep the dip is that it would have to make
        return [t("prior"), star, "--out", str(record/"prior"), *(x for p in periods for x in ("--period", p)), *(["--depth", str(min(r["depth_ppm"] for r in asked))] if asked else []), *(["--quick"] if quick == "lean" else [])]    # VizieR is not asked for every catalogue at the place of the star then: twelve questions of a quarter of a minute each
    if step == "measure":
        return [t("measure"), str(record), str(record/f"measured_{nn}"), "--signal", nn]
    if step == "explain":
        return [t("explain"), str(record)]
    if step == "blind":
        return [t("search"), str(record), "--blind", nn]
    if step == "star":
        total = dust(record)
        return [t("star"), str(record), str(record/"star"), *(["--dust", str(total)] if total else [])]
    if step == "followup":
        return [t("followup"), str(record)]    # with every measured planet at once. Told only of one, it held the others against the values of the lists, and wrote that over their files
    if step == "fpp":
        return [t("fpp"), str(record), nn, *(["--stop" if quick == "stop" else "--lean" if quick == "lean" else "--quick"] if quick else [])]
    if step == "short":
        return [t("short"), str(record), str(record/"words.json"), str(record/"paper")]
    if step == "again":
        return [t("again"), str(record/"paper/repository"), "--out", str(record/"again.json")]
    return [t(step), str(record)]


def after(step, record, nn):
    """Bring what a program wrote to the place where the record has it."""
    moves = {"prior": [("prior/prior.json", "prior.json")], "measure": [(f"measured_{nn}/remeasured.json", f"planet_{nn}.json"), (f"measured_{nn}/remeasured_chain.csv", f"planet_{nn}_chain.csv"), (f"measured_{nn}/remeasured_fold.csv", f"planet_{nn}_fold.csv"), (f"measured_{nn}/remeasured_model.csv", f"planet_{nn}_model.csv")], "star": [("star/star.json", "star.json")]}
    for a, b in moves.get(step, []):
        if (record/a).is_file():
            (record/b).write_bytes((record/a).read_bytes())


UNSEEN = "no transit was observed well enough to be measured"    # the words of measure.py
FALLBACK = 75    # measure.py: C kernels missing or differed on spot check; restart once with AUTOLAB_PLAIN=1


CRASH = "Traceback (most recent call last)"


def readable(path):
    """The file can be read as JSON."""
    try:
        return json.loads(path.read_text()) is not None
    except (OSError, ValueError):
        return False


class BulkAttempt(NamedTuple):
    alone: bool
    final: bool
    written: set


# Keep the retry policy local to this worker, including fallback child calls.
bulk_attempt = ContextVar("bulk_attempt", default=None)


def run(step, record, star, nn=None, row=None, again=(), quick=False, call=subprocess.run, say=print):
    """One step. If it fails because this computer is not in the net, it waits for the net and does the step once more."""
    good = once(step, record, star, nn, row, again, quick, call, say)
    # Bulk has its own finite retry schedule. Never wait indefinitely here.
    if bulk_attempt.get() is None and call is subprocess.run and step in ("fetch", "prior", "followup", "fpp") and (not good or step in ("fetch", "prior")) and not archives.online():
        archives.wait_for_the_net(say)
        good = once(step, record, star, nn, row, again, quick, call, say)
    return good


def half_digest(record, nn):
    """A supplement cannot certify a different planet, input set or program."""
    h = hashlib.sha256(digest(record, "measure", nn).encode())
    for path in (HERE/"half_orbit.py", HERE/"beats.py", record/f"planet_{nn}.json"):
        h.update(hashlib.sha256(path.read_bytes()).digest())
    # Another planet's fitted timing can change the mask. Backfilling that
    # planet's eclipse values alone must not invalidate this one.
    if (record/"signals.json").is_file():
        rows = beats.rows(record)
        clocks = [(r["number"], beats.beat(record, r)) for r in rows if r["number"] != nn
                  and r.get("period") and r.get("epoch") is not None and r.get("duration_hours")]
        h.update(json.dumps([clocks, beats.said(record)], sort_keys=True).encode())
    return h.hexdigest()


def needs_half_orbit(record, nn, old):
    base = old.get("before_half_orbit", old)
    if base.get("state") != "DONE":
        return False
    try:
        planet = verdict.read(record/f"planet_{nn}.json")
    except (OSError, ValueError):
        return False
    if not isinstance(planet, dict) or not verdict.old_half_orbit(planet):
        return False
    # A restored old planet file can also have genuinely stale inputs.
    # When we know the fit was made by today's program, honour its digest.
    source = record/f"measured_{nn}"/"remeasure.py"
    if source.is_file() and source.read_bytes() == (HERE/"measure.py").read_bytes():
        return base.get("digest") == digest(record, "measure", nn)
    return True


def complete_half_orbit(record, nn, old, call, say):
    """Keep the original fit's time, program and digest. Only the new test was run."""
    key = f"measure {nn}"
    base = old.get("before_half_orbit", old)
    begin = time.monotonic()
    try:
        got = call([str(TOOLS/"half-orbit"), str(record), nn], capture_output=True, text=True, timeout=LONG["measure"])
        said = (got.stdout+got.stderr).strip()
        planet = verdict.read(record/f"planet_{nn}.json")
        good = got.returncode == 0 and verdict.tess_half_orbit(planet) and not verdict.old_half_orbit(planet)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        good, said = False, str(exc)
    seconds = round(time.monotonic()-begin, 3)
    say(f"  {key} TESS half orbit {seconds:.3f} s · {said}")
    if good:
        part = dict(at=now(), seconds=seconds, digest=half_digest(record, nn))
        note(record, key, base=base, state="DONE", half_orbit=part)
    else:
        missing = raw.MISSING in said
        why = said[said.index(raw.MISSING):][:300] if missing else said[-300:] or "TESS half orbit was not saved"
        note(record, key, base=base, state="NOT DONE" if missing else "FAILED",
             before_half_orbit=base, why=why, seconds=seconds)
    return good


PARK_HOLD = "HOLD period: parked twice at 1800 s"


def park_count(record, old):
    """Called under the record lock. Adopt park.py history on first use only."""
    if "parks" in old:
        return old["parks"]
    since = old.get("at", "") if old.get("state") == "DONE" else ""
    seen = set()
    for root in record.resolve().parents:
        book = root/"parked.csv"
        if book.is_file():
            with book.open(newline="") as f:
                for at, folder, seconds in csv.reader(f):
                    if folder == str(record.resolve()) and at > since and int(seconds) > 1800:
                        seen.add(at)
    return len(seen)


def once(step, record, star, nn=None, row=None, again=(), quick=False, call=subprocess.run, say=print):
    """One step. True if its result is there and belongs to what the record holds now."""
    if (attempt := bulk_attempt.get()) and attempt.alone:
        child = call

        def call(cmd, **kwargs):
            kwargs["env"] = dict(kwargs.get("env", os.environ), AUTOLAB_WORKERS="1",
                                 OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
            return child(cmd, **kwargs)

    key = f"{step} {nn}" if nn else step
    old = state(record).get(key, {})
    made = record/MAKES[step].replace("NN", nn or "")
    partly = step == "prior" and old.get("code") == 2 or step == "fetch" and bool(verdict.open_parts(record) or verdict.spare_parts(record) or quick != "light" and raw.gap(record) or quick != "light" and "(--light)" in ((record/"data.json").read_text() if (record/"data.json").is_file() else ""))    # a source that matters did not answer. It may do so today
    if step == "fetch" and quick == "catalogues":
        partly = True    # a cached fetch without files is no evidence of a complete negative reply
    if (fresh(record, step, nn, old, quick) or quick and fresh(record, step, nn, old)) and made.is_file() and step not in again and not partly:    # the full run is good enough for a first look too
        return True
    if step == "measure" and nn and step not in again and needs_half_orbit(record, nn, old):
        return complete_half_orbit(record, nn, old, call, say)
    parks = {}
    if step == "explain" and "exam" not in str(record):
        marker = record/".explain-timeout"
        count = park_count(record, old)
        if count >= 2:
            version = digest(record, step, nn, quick, used=True)
            if old.get("park_input", version) == version:
                note(record, key, state="NOT DONE", why=PARK_HOLD, parks=count, park_input=version)
                say(PARK_HOLD)
                return False
            count = 0
        parks["parks"] = count
        marker.unlink(missing_ok=True)
    begin = time.monotonic()
    if step in ("explain", "measure", "blind", "fpp") and raw.lacks(record):    # they were taken out when the star was done
        say(f"  {key:12} the raw files are brought back")
        wrong = raw.back(record)
        if wrong:    # an archive is silent. The step waits, for on a part of the light it would give another answer
            note(record, key, state="NOT DONE", why=f"{raw.MISSING}: {len(wrong)} did not come back, {wrong[0]}"[:300], seconds=round(time.monotonic()-begin, 1), **parks)
            return False
    limit = LONG.get(step, 3600)
    cmd = command(step, record, nn, row, star, quick)
    call_kw = dict(capture_output=True, text=True, timeout=limit)
    if step == "fpp" and quick == "stop":  # the bulk pool budgets one worker per star
        call_kw["env"] = {**os.environ, "AUTOLAB_WORKERS": "1"}
    if step == "measure" and os.environ.get("AUTOLAB_PLAIN", "") in ("", "0"):
        call_kw["env"] = {**os.environ, "AUTOLAB_FAST_EXIT": "1"}
    try:
        got = call(cmd, **call_kw)
        code, said = got.returncode, (got.stdout+got.stderr).strip()
    except subprocess.TimeoutExpired:
        code, said = None, TIMED_OUT if step in ("explain", "blind", "measure") else f"TimeoutExpired: {limit} s"
    except OSError as exc:
        code, said = None, f"{type(exc).__name__}: {str(exc)[:200]}"
    fb_why = ""
    if step == "measure" and code == FALLBACK:
        fb_why = next((line.strip() for line in reversed(said.splitlines()) if line.strip()), "fast measuring C kernels unavailable or differed")
        say(f"  {key:12} plain retry · {fb_why}")
        try:
            got = call(cmd, capture_output=True, text=True, timeout=limit, env={**os.environ, "AUTOLAB_PLAIN": "1", "AUTOLAB_PLAIN_WHY": fb_why})
            code, said = got.returncode, (said+"\n"+(got.stdout+got.stderr).strip()).strip()
        except subprocess.TimeoutExpired:
            code, said = None, TIMED_OUT
        except OSError as exc:
            code, said = None, f"{type(exc).__name__}: {str(exc)[:200]}"
    after(step, record, nn)
    (record/"logs").mkdir(exist_ok=True)
    (record/"logs"/f"{key.replace(' ', '_')}.txt").write_text(said+"\n")
    # 1 from tools/fetch means that a part is NOT DONE and the same call tries only that again.
    if step == "fetch" and code == 1:
        got = call(command(step, record, nn, row, star, quick), capture_output=True, text=True, timeout=LONG["fetch"])
        code, said = got.returncode, said+"\n"+(got.stdout+got.stderr).strip()
    good = made.is_file() and code is not None and 0 <= code < (1 if step in ("again", "short") else 2) or step == "prior" and code in (0, 2, 3) and made.is_file()
    if step == "fetch" and good:    # a file with nothing in it is no data
        lacks = [f"{n}: {next((c['why'] for c in x.get('checks', []) if c.get('part') == n and c['state'] == 'NOT DONE'), 'no reason given')}" for n, x in ((n, json.loads((record/f"{n}.json").read_text()) if (record/f"{n}.json").is_file() else {}) for n in ("identity", "data")) if x.get("parts", {}).get(n, {}).get("state", "OK") != "OK"]
        if quick == "catalogues" and (verdict.read(made) or {}).get("light_deferred"):
            lacks = [why for why in lacks if not why.startswith("data:")]
        good, said = not lacks, lacks[0] if lacks else said
    if good and (code == 1 and CRASH in said or made.suffix == ".json" and not readable(made)):    # a program that fell over also ends with 1, and the file from the time before would be taken for its answer; and on a full disk an empty file stays (28 December 2026)
        good = False
    why = f"plain fallback: {fb_why}"[:240] if good and fb_why else "" if good else "it does not say what its own data say (logs/again.txt)" if step == "again" and code == 1 else f"the paper has to be mended first: {next((x.strip() for x in said.splitlines()[1:] if not x.strip().startswith('look: ')), '')[:180]}" if step == "short" and code == 1 else ended_why(code, said, made)
    unseen = step == "measure" and not good and UNSEEN in why    # that is an answer about the signal and no failure of the program
    if unseen:
        (record/f"planet_{nn}.json").unlink(missing_ok=True)
    if parks:
        if good:
            parks["parks"] = 0
        elif code in (-15, 143) and marker.is_file() and marker.read_text().strip() == "1800":
            parks["parks"] += 1
            if parks["parks"] >= 2:
                parks["park_input"] = digest(record, step, nn, quick, used=True)
                why = PARK_HOLD
    timed_out = not good and why in (TIMED_OUT, PARK_HOLD)
    if step == "measure" and (row or {}).get("listed_by") == "this project":
        parks["blind_required"] = True
    place = note(record, key, state="DONE" if good else "UNSEEN" if unseen else "NOT DONE" if timed_out else "FAILED", digest=digest(record, step, nn, quick) if good else None, seconds=round(time.monotonic()-begin, 1), code=code, why=why, **parks, **({"used": digest(record, step, nn, quick, used=True)} if good and any(k == step for k, _ in ONLY) else {}))
    say(f"  {key:12} {'done' if good else 'FAILED'} {time.monotonic()-begin:5.0f} s"+(f" · {why}" if why else "")+f" · next={place}")
    return good


def measure_confirmed(record, go, skip=()):
    """Measure confirmed transiting partners without planet_NN.json (never re-queuing UNSEEN or FAILED). Returns ('WAITS'|'ERROR'|'', why)."""
    waiting, _, failed = verdict.confirmed_status(record, exclude=skip)
    if failed:
        k = failed[0]
        return "ERROR", f"measure {k}: {(state(record).get(f'measure {k}') or {}).get('why') or 'failed'}"
    rows = dict(signals(record)) if waiting else {}
    for k in waiting:
        if (row := rows.get(k)) is None or go("measure", k, row):
            continue
        st = state(record).get(f"measure {k}") or {}
        why = str(st.get("why") or "")
        if raw.MISSING in why or why == TIMED_OUT:
            return "WAITS", why
        if st.get("state") != "UNSEEN":
            return "ERROR", f"measure {k}: {why or 'failed'}"
    return "", ""


def pipe(star, record, *a, **k):
    """One star, by one program at a time. Who comes second waits, and then finds the work done. The system lets go of the lock when a program ends, however it ends."""
    record = Path(record).resolve()
    record.mkdir(parents=True, exist_ok=True)
    with (record/".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return whole(star, record, *a, **k)


def looks(record):
    """How much of this star somebody still has to look at, before anything about it is released."""
    n = len(issues.open_ones(record))
    return f" · {n} to look at" if n else ""


def whole(star, record, only=(), even_so=False, again=(), quick=False, call=subprocess.run, say=print, collect=False, judge=False, known=None):
    name = record/"star.txt"
    need(not name.is_file() or name.read_text().strip().casefold() == star.casefold(), f"this record belongs to {name.read_text().strip() if name.is_file() else ''}")
    name.write_text(star+"\n")
    go = lambda step, nn=None, row=None: run(step, record, star, nn, row, again, quick, call, say)
    changed = (known or (archives.daily if call is subprocess.run else list))()
    if changed:    # better no answer than one from other units or another catalogue than the programs think
        return "STOPPED", f"{changed[0][0]} gives another answer than it should to a question whose answer we know: {changed[0][1][:200]}. Look at tools/archives --check"
    if not go("fetch"):
        return "STOPPED", "without the data of the star nothing else can be done"
    join_own(record)
    for name in put_aside(record):
        say(f"  signal {name} is no signal of its own any more, and its files went to put_aside/")
    todo = signals(record, only)
    if not todo:
        return "STOPPED", "no signal is listed for this star"
    go("prior")    # star.py reads the velocities and the RUWE that prior.py saves, so the two cannot run side by side
    go("star")
    known = settled_ones(record, todo)
    if known and len(known) < len(todo) and not even_so:    # others have settled one planet of this star, and the next one is still open
        say(f"  settled by others, not measured again: {', '.join(sorted(known))}")
        todo = [(n, r) for n, r in todo if n not in known]
    settled = known.keys() >= {n for n, _ in todo} and json.loads((record/"prior.json").read_text()).get("code") == 3 if (record/"prior.json").is_file() else False
    if settled and not even_so:
        return "SETTLED", "somebody has already validated, confirmed or rejected this signal (prior.md). --even-so goes on"
    if collect:
        silent = [*(verdict.open_parts(record) or {}), *sorted(verdict.unheard(verdict.read(record/"prior.json"))-verdict.SPECTRA)]
        return ("WAITING", f"no answer yet about {', '.join(silent)}") if silent else ("COLLECTED", f"{len(todo)} to measure")
    go("explain")    # which clocks explain the light of the whole star, before any planet of it is measured
    for nn, row in todo:    # each fit uses many cores by itself
        go("measure", nn, row)
    kind, why = measure_confirmed(record, go, skip={nn for nn, _ in todo})
    if kind == "WAITS":
        return "WAITING", why
    if kind == "ERROR":
        return "NO PAPER", why
    for _ in range(2):    # the measured planets do not pass when the list says: what was left out for them is left out at the right times now
        late = [(nn, row) for nn, row in todo if len(todo) > 1 and state(record).get(f"measure {nn}", {}).get("state") == "DONE" and beats.moved(record, nn)]
        for nn, row in late:
            say(f"  another planet of the star passes at other times than listed, so {nn} is measured once more")
            run("measure", record, star, nn, row, ("measure",), quick, call, say)
        if not late:
            break
    todo = [(nn, row) for nn, row in todo if state(record).get(f"measure {nn}", {}).get("state") != "UNSEEN"]
    for nn, row in todo:    # a signal that nobody else has seen needs a second witness: the search, which is not told of it
        if row.get("listed_by") == "this project" and (record/f"planet_{nn}.json").is_file():
            go("blind", nn, row)
    for nn, row in todo:
        go("followup", nn, row)
    for nn, row in todo:
        if not (record/f"planet_{nn}.json").is_file() or state(record).get(f"measure {nn}", {}).get("state") == "NOT DONE":
            continue
        cause = other_cause(record, nn)
        if cause:    # the light itself shows that it is no planet of this star, so nobody needs the odds
            for old in (f"fpp_{nn}.json", f"fpp_{nn}_trials.csv"):
                (record/old).unlink(missing_ok=True)
            place = note(record, f"fpp {nn}", state="NOT NEEDED", why=cause)
            say(f"  {f'fpp {nn}':12} not needed · {cause} · next={place}")
        else:
            go("fpp", nn, row)
    waiting = [k for k, x in state(record).items() if x["state"] == "NOT DONE" and k.split()[0] not in ("blind", "words", "short", "again") and (" " not in k or k.split()[1] in {n for n, _ in signals(record)})]
    if waiting:
        if any(state(record)[k].get("why") == PARK_HOLD for k in waiting):
            return "WAITING", PARK_HOLD
        slow = sorted(k for k in waiting if state(record)[k].get("why") == TIMED_OUT)
        raw_ = sorted(k for k in waiting if k not in slow)
        parts = ([f"these steps wait for raw files: {', '.join(raw_)}"] if raw_ else [])+([f"these steps {TIMED_OUT}: {', '.join(slow)}"] if slow else [])
        return "WAITING", "; ".join(parts)
    if not go("verdict"):
        return "STOPPED", "no planet could be measured"
    kinds = {n: v["verdict"] for n, v in json.loads((record/"verdict.json").read_text())["signals"].items()}
    broken = [k for k, x in state(record).items() if x["state"] in ("FAILED", "NOT DONE") and k.split()[0] not in ("blind", "words", "short", "again") and (" " not in k or k.split()[1] in {n for n, _ in signals(record)})]
    if broken:
        return "NO PAPER", f"these steps failed: {', '.join(sorted(broken))}. The verdict so far: {', '.join(f'{n} {k}' for n, k in kinds.items())}"
    if judge:    # the paper is made where somebody reads it
        return "JUDGED", ", ".join(f"{n} {k}" for n, k in kinds.items())+looks(record)
    late = next((s for s in ("words", "short", "again") if not go(s)), None)
    if late:
        return "NO PAPER", f"{late} did not finish: {state(record)[late]['why']}"
    return "DECIDED", ", ".join(f"{n} {k}" for n, k in kinds.items())+looks(record)


def settled_ones(record, some):
    """The signals that others have validated, confirmed or rejected, and in which words."""
    import words
    light = in_the_light(record)
    known = words.others(record, {n for n, _ in some}, {n: r.get("period") for n, r in some})
    for i in range(2 if light else 0):    # with the period of the light and with that of the list
        both = {n: light[n][i] for n, _ in some if len(light.get(n, ())) > i}
        known = {**words.others(record, set(both), both), **known}
    r = json.loads((record/"prior.json").read_text()) if (record/"prior.json").is_file() else {}
    if known or r.get("code") != 3:
        return known
    # Somebody settled a signal of this star. If each such word is about another signal that the lists of the star have too, by its number or its period as words.others() has it, the ones that are asked for here are open.
    # EPIC 211897691: K2-339 b goes round in 19.5 days, and the candidate of 5.75 days was taken for settled. If one of the words fits none of the listed signals, none is taken for open.
    rows = json.loads((record/"signals.json").read_text()).get("signals", []) if (record/"signals.json").is_file() else []
    every = {str(x["number"]).zfill(2): x.get("period") for x in rows if x.get("number")}
    mine, said = {n for n, _ in some}, [h for h in r.get("hits", []) if h.get("signal") == "this" and h.get("what") in {w for w, _ in words.CALLED} and not h.get("own_work")]
    whose = [{n for n in h.get("planets") or [] if n in every} or {n for n, q in every.items() for p in (q, *light.get(n, ())) if p and isinstance(h.get("period"), (int, float)) and abs(h["period"]/p-1) < .002} for h in said]
    if said and all(w and not w & mine for w in whose):
        return {}
    return {n: ("SETTLED", "settled", []) for n, _ in some}    # it does not say which one, so none is taken for open


def other_cause(record, nn):
    """What already shows another cause, or that the signal is too weak, before any odds are worked out. Or nothing."""
    read = lambda n: verdict.read(record/n)
    r = verdict.judge(read(f"planet_{nn}.json"), None, read("star.json"), read(f"followup_{nn}.json") or verdict.of_this(read("followup.json"), nn))
    weak = next((c["why"] for c in (read(f"planet_{nn}.json") or {}).get("checks", []) if c["what"] == "joint fit" and c["state"] == "NOT DONE"), "")
    star = read("star.json") or {}
    lacks = [w for k, w in (("star_mass", "mass"), ("star_radius", "size"), ("star_temperature", "temperature"), ("star_parallax", "distance")) if verdict.number(star, k) is None]
    unknown = f"without the {' and the '.join(lacks)} of the star no odds can be worked out"+(f": {why}" if (why := verdict.check(star, r"sign of a companion")[1]) else "") if lacks and star.get("values") else ""
    return ("; ".join(f"{x['rule']}: {x['why']}" for x in r["rules"] if x["another_cause"]) or weak or unknown)[:240]


def status(record):
    record, s = Path(record), state(Path(record))
    need((record/"star.txt").is_file(), "no record here")
    lines = [f"{(record/'star.txt').read_text().strip()} · {record}"]
    planets = [n for n, _ in signals(record)]
    for step in STEPS:
        for nn in planets if step in EACH else [None]:
            key = f"{step} {nn}" if nn else step
            old = s.get(key)
            word = "not started" if not old else "FAILED: "+old.get("why", "") if old["state"] == "FAILED" else "NOT DONE: "+old.get("why", "") if old["state"] == "NOT DONE" else "not needed: "+old.get("why", "") if old["state"] == "NOT NEEDED" else UNSEEN if old["state"] == "UNSEEN" else "done" if fresh(record, step, nn, old) else "out of date"
            lines.append(f"  {key:12} {word}"+(f" · {old['seconds']:.0f} s" if old and "seconds" in old else ""))
    if (record/"verdict.json").is_file():
        for n, v in json.loads((record/"verdict.json").read_text())["signals"].items():
            lines.append(f"  → {n}: {v['verdict']}")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("star", help="the name of a star or signal, or a record to look at")
    ap.add_argument("record", nargs="?", type=Path)
    ap.add_argument("--only", nargs="+", default=[], metavar="NN")
    ap.add_argument("--again", nargs="+", default=[], choices=STEPS)
    ap.add_argument("--even-so", action="store_true", help="go on although somebody has settled the signal")
    ap.add_argument("--quick", action="store_true", help="a first look at the chance of another cause")
    ap.add_argument("--lean", action="store_true", help="the odds without runs that only a paper needs")
    a = ap.parse_args()
    try:
        if a.record is None:
            print("\n".join(status(a.star)))
            return 0
        end, why = pipe(a.star, a.record, a.only, a.even_so, a.again, "lean" if a.lean else a.quick)
        print(f"{end} · {why}")
        return 0 if end == "DECIDED" else 1
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
