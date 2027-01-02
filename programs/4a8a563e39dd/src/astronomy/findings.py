"""The findings of one person: a repository with one folder for each star, a table of all planets, and a log that only grows. It belongs to whoever runs the CLI: author, licence and address come from tools/setup.

  tools/findings new FOLDER                       makes an empty one, on this computer
  tools/findings put FOLDER QUEUE [--commit]      every planet that tools/ready calls READY, each star as a commit of its own
  tools/findings correct FOLDER QUEUE STAR WHY    a new version of a star in place of the old one, and why. The old one stays in the history
  tools/findings withdraw FOLDER STAR NN WHY      a planet that is none after all. Its folder stays and says so in its first line
  tools/findings note FOLDER STAR|batch-NNN WHAT [KEY=VALUE ...]    what happened outside: published doi=..., sent to=..., answered by=...
  tools/findings laws FOLDER SOURCE               the scripts and data behind the measured numbers of the programs, and the exams that were judged (public.laws; SOURCE has laws.json)
  tools/findings check FOLDER [--since COMMIT]    is everything true, and is everything in it meant to be there? With --since only the stars that changed are worked out again
  tools/findings batch FOLDER OUT                 freezes everything new since the last batch, and makes the package for Zenodo, the page for Skydex and a page to look through (batch.py)
  tools/findings create FOLDER --public           makes the repository on GitHub. Only if tools/setup --publish-planets yes was said before
  tools/findings publish FOLDER                   pushes what is there. The same condition
  tools/findings found FOLDER                     the first public day: does our own search for earlier work find our own planets?
  tools/findings dated FOLDER HOUR.json.gz        what proves the day: the entry of the last push in the public archive of GitHub's events

A star goes in only if its files say what its own data say, and it is checked again by everybody who looks. The programs stand in programs/VERSION, once for each version, so an old star is still judged by the rules of its day.
log.jsonl has one line for everything that happened. Each line names the checksum of the line before, so nothing can be taken out or changed later without breaking all that follows. On GitHub the check runs for every change,
with the checking program as it was before the change: a change cannot loosen its own judge.
Only files on the list in `allowed` may stand in the repository. A name that nobody thought of stops the check.
"""
import argparse
from contextlib import contextmanager
import csv
import datetime
import fcntl
import gzip
import hashlib
import io
import json
import os
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from tempfile import TemporaryDirectory
import threading

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
if __name__ == "__main__":
    import seal
    seal.off_line()
import answer
import first_evidence
from core import need
import again
import catalogue
import leaks
import own
import plain
import source_sentences
import public
import refereed
import starfolder as sf
import verdict

LOG, JUDGE, ABOUT = "log.jsonl", "JUDGE", "about.json"
WHAT = ("published", "sent", "answered", "remark")    # what a person can write down. The programs write added, replaced, withdrawn, programs and batch
SEARCHED = 350*1024    # bytes: the code search of GitHub leaves out files above 350 KiB (docs.github.com, About GitHub Code Search, read on 28 December 2026), and its interface for programs those of 384 KB and more
WIDE = 3000    # entries of one folder: more is not recommended (docs.github.com, Repository limits, read on 28 December 2026)
LICENCES = {"CC-BY-4.0": ("Creative Commons Attribution 4.0 International", "https://creativecommons.org/licenses/by/4.0/legalcode")}
WORKFLOW = """name: check
on:
  push: {branches: [main]}
  pull_request:
permissions: {contents: read}
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: {fetch-depth: 0, persist-credentials: false}
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - name: The judge is the program as it was before this change
        env: {BEFORE: "${{ github.event.pull_request.base.sha || github.event.before }}"}
        run: |
          git cat-file -e "$BEFORE^{commit}" 2>/dev/null || BEFORE=$(git rev-list --max-parents=0 HEAD | tail -1)
          git worktree add --detach ../before "$BEFORE"
          python3 -IBS "../before/programs/$(cat ../before/JUDGE)/src/astronomy/findings.py" check . --since "$BEFORE"
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lines(folder):
    p = Path(folder)/LOG
    return p.read_text().splitlines() if p.is_file() else []


def log(folder):
    return [json.loads(x) for x in lines(folder)]


def today_utc():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


_HELD = threading.local()


@contextmanager
def locked(folder):
    """One writer at a time per repository (re-entrant per thread, exclusive across threads and processes)."""
    key = sha(str(Path(folder).resolve()).encode())[:16]
    held = getattr(_HELD, "depth", None)
    if held is None:
        held = _HELD.depth = {}
    if held.get(key, 0):
        held[key] += 1
        try:
            yield
        finally:
            held[key] -= 1
        return
    path = Path(tempfile.gettempdir())/f"autolab-findings-{key}.lock"
    with path.open("a+") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        held[key] = 1
        try:
            yield
        finally:
            held[key] = 0
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def write_down(folder, what, star=None, **more):
    with locked(folder):
        before = lines(folder)
        row = dict(at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), what=what, **({"star": star} if star else {}), **more, before=sha(before[-1].encode()) if before else None)
        with (Path(folder)/LOG).open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False)+"\n")
        return row


def addresses(about):
    """Every public address of this repository: the one of today first, then the ones it had before (about.json, earlier_addresses). An old address forwards, and old records keep it."""
    return [u for u in (str(x or "").strip().rstrip("/") for x in (about.get("address"), *(about.get("earlier_addresses") or ()))) if u]


def here(folder):
    folder = Path(folder).resolve()
    need((folder/LOG).is_file() and (folder/JUDGE).is_file() and (folder/ABOUT).is_file(), f"{folder} is no repository of findings. tools/findings new makes one")
    return folder


PART = "PART.txt"    # stands only in the ZIP of a batch, never in the repository itself
PART_SAYS = """This is the repository at commit {commit}, with the folders of the stars of one batch.
The program, the laws, the log and the table of all planets are complete.
The folder of every other star lies in the archive of its own batch and in the repository on GitHub.

"""


def part_of(folder):
    """The stars that a ZIP says it holds, or None for a whole repository."""
    p = Path(folder)/PART
    return {x.split("/", 1)[1] for x in p.read_text().splitlines() if x.startswith("stars/")} if p.is_file() else None


def allowed(path):
    """May this file stand in the repository? By its name alone. This is a list of what may, and not of what may not."""
    if path == "checks/half_orbit.csv":
        return True
    if m := re.fullmatch(r"stars/([^/]+)/(.+)", path):
        return sf.allowed(m[2], re.escape(m[1]))
    if m := re.fullmatch(r"programs/[0-9a-f]{12}/(.+)", path):
        return bool(re.fullmatch(r"README\.md|RECORD\.md|LICENSE|NOTICE\.md|CITATION\.cff|MADE_WITH\.json|SHA256SUMS\.txt|autolab|tools/\w+|src/(?:astronomy|autolab)/\w[\w-]*\.(?:py|c|json|csv(?:\.gz)?|txt|bib)", m[1]))
    if m := re.fullmatch(r"laws/(README\.md|SHA256SUMS\.txt|[\w-]+/[\w-]+\.(?:py|md|txt|csv|json|json\.gz))", path):
        return True
    return bool(re.fullmatch(r"\.gitignore|README\.md|CHANGELOG\.md|LICENSE|CITATION\.cff|JUDGE|log\.jsonl|about\.json|planets\.html|planets(?:_\d+)?\.csv|overview\.(?:svg|png)|\.github/workflows/check\.yml|batches/batch-\d{3,}/(?:README\.md|planets(?:_\d+)?\.csv|overview\.pdf|SHA256SUMS\.txt)", path))


def meant_for_names(path):
    """Where the name of the author belongs."""
    return path in ("README.md", "LICENSE", "CITATION.cff", ABOUT) or bool(re.fullmatch(r"stars/[^/]+/(?:README\.md|record/how\.json)|batches/[^/]+/README\.md", path))


def files(folder):
    """Every file of the repository, by its path."""
    return {str(p.relative_to(folder)): p for p in sorted(Path(folder).rglob("*")) if p.is_file() and ".git" not in p.relative_to(folder).parts and "__pycache__" not in p.parts}


# ---------------------------------------------------------------- the repository
def programs(folder, commit=None):
    """The programs of one version of the CLI, once. Gives the name of the version."""
    commit = public.current() if commit in (None, "HEAD") else public.version(commit)
    name = commit[:12]
    to = Path(folder)/"programs"/name
    with locked(folder):
        if not to.exists():
            (Path(folder)/"programs").mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=Path(folder)/"programs", prefix=".") as d:
                p = Path(d)/"p"
                p.mkdir()
                public.copy(p, commit, tests=False)
                catalogue.seal(p)
                shutil.move(str(p), str(to))
        logged = any(r.get("what") == "programs" and r.get("version") == name for r in log(folder))
        if not logged:
            write_down(folder, "programs", version=name, files=sha((to/"SHA256SUMS.txt").read_bytes()))
    return name


def stars(folder):
    return sorted(p for p in (Path(folder)/"stars").glob("*") if p.is_dir() and not p.name.startswith("."))


HELD = ("fpp_held_against_limit", "nfpp_held_against_limit")    # the numbers that decided. fpp and nfpp are the odds of the star as it is catalogued, and where a companion or the light of a neighbour enters they are smaller
COLUMNS = ("planet", "other_names", "star", "tic", "gaia_dr4", "ra_deg", "dec_deg", "tess_mag", "period_days", "period_plus", "period_minus", "transit_bjd_tdb", "transit_plus", "transit_minus", "duration_hours", "depth_ppm", "radius_earth", "radius_plus", "radius_minus", "temperature_k", "transits", "distance_pc",
           "fpp", "fpp_without_other_planets", "nfpp", *HELD, "fpp_public_triceratops", "nfpp_public_triceratops", "exam", "first_listed_by", "first_listing_state", *first_evidence.DETAILS, "status", "batch", "folder")


def rows_of(star, batch=None):
    """One row for each planet of a star, from its folder."""
    d = json.loads((star/f"{star.name}.json").read_text())
    who, out = d["star"], []
    how, held = json.loads((star/"record/how.json").read_text()), sf.held(star/"record")
    for s in d["signals"]:
        v, p = lambda k, part="value": (s["values"].get(k) or {}).get(part), s.get("public_triceratops") or {}
        out.append(dict(planet=s["name"], other_names="; ".join(x for x in s["names"] if x != s["name"]), star="; ".join(d["names"][:8]), tic=who["tic"], gaia_dr4=who["gaia_dr4"], ra_deg=who["ra_deg"], dec_deg=who["dec_deg"], tess_mag=json.loads((star/"record/identity.json").read_text()).get("tess_mag"),
                        period_days=v("period"), period_plus=v("period", "err_plus"), period_minus=v("period", "err_minus"), transit_bjd_tdb=v("epoch"), transit_plus=v("epoch", "err_plus"), transit_minus=v("epoch", "err_minus"), duration_hours=v("duration"), depth_ppm=v("depth"),
                        radius_earth=v("planet_radius"), radius_plus=v("planet_radius", "err_plus"), radius_minus=v("planet_radius", "err_minus"), temperature_k=v("temperature"), transits=v("transits_used"), distance_pc=(who["values"].get("star_distance") or {}).get("value"),
                        fpp=s["odds"]["fpp"], fpp_without_other_planets=s["odds"]["alone"], nfpp=s["odds"]["nfpp"], **{k: (held.get(s["number"]) or {}).get(k.split("_")[0]) for k in HELD}, fpp_public_triceratops=p.get("fpp"), nfpp_public_triceratops=p.get("nfpp"), exam=s["exam"].get("name") or "none for this light", first_listed_by=s["listed_first"].get("who"),
                        first_listing_state=first_evidence.verify(star, s["name"], s["number"], s["listed_first"]),
                        **first_evidence.details(how["signals"][s["number"]].get("first_evidence")),
                        status=s["status"]["what"] if s.get("status") else s["verdict"].lower(), batch=batch, folder=f"stars/{star.name}"))
    return out


def columns_for(rows):
    has_state = any(r.get("first_listing_state") for r in rows)
    has_note = any(r.get("first_listing_note") for r in rows)
    return tuple(k for k in COLUMNS if (has_state or k not in ("first_listing_state", *first_evidence.DETAILS))
                 and (has_note or k != "first_listing_note") and (k not in HELD or any(r.get(k) is not None for r in rows)))


def as_csv(rows, columns=None):
    if columns is None:
        rows = list(rows)
        columns = columns_for(rows)
    def fmt(x):
        if x is None:
            return ""
        if isinstance(x, float):
            return "" if not math.isfinite(x) else f"{x:.12g}"
        return x
    f = io.StringIO()
    w = csv.DictWriter(f, columns, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows({k: fmt(x) for k, x in r.items()} for r in rows)
    return f.getvalue()


def in_batch(folder):
    """{star: the last batch that holds it}"""
    return {s: r["batch"] for r in log(folder) if r["what"] == "batch" for s in r["stars"]}


def only_took(folder):
    """{batch: the stars it brought nothing but a withdrawal}; None for what still waits for its batch."""
    out, since = {}, {}
    for r in log(folder):
        if r["what"] == "batch":
            out[r["batch"]] = {s for s, what in since.items() if what == {"withdrawn"}}
            since = {}
        elif r["what"] in ("added", "replaced", "withdrawn") and not r.get("doubts_only"):
            since.setdefault(r["star"], set()).add(r["what"])
    out[None] = {s for s, what in since.items() if what == {"withdrawn"}}
    return out


def first_told(folder):
    """{planet: the first batch whose table holds it as validated}"""
    out = {}
    for b in sorted((Path(folder)/"batches").glob("batch-*"), key=lambda b: int(b.name.split("-")[-1])):
        for f in sorted(b.glob("planets*.csv")):
            for x in csv.DictReader(io.StringIO(f.read_text(encoding="utf-8"))):
                if x.get("status") == "validated":
                    out.setdefault(x["planet"], b.name)
    return out


def everything(folder):
    folder, at, told, took = Path(folder), in_batch(folder), first_told(folder), only_took(folder)
    out = []
    for s in stars(folder):
        rows, now = rows_of(s, at.get(s.name)), at.get(s.name)
        if now and (s.name in took.get(now, ()) or any(r["status"] == "validated" and told.get(r["planet"], now) == now for r in rows)):    # the star got another planet, or only lost one: the ones told before stay in their own batch
            rows = [dict(r, batch=told.get(r["planet"], now)) if r["status"] == "validated" else r for r in rows]
        out += rows
    return out


def split(rows, columns=None, most=SEARCHED):
    """{name: text}: one table, or several where one would be too large for the search of GitHub."""
    if columns is None:
        rows = list(rows)
        columns = columns_for(rows)
    text = as_csv(rows, columns)
    if len(text.encode()) <= most:
        return {"planets.csv": text}
    parts, now, size, head = [], [], 0, len(as_csv([], columns).encode())
    for r in rows:
        n = len(as_csv([r], columns).encode())-head
        if now and head+size+n > most:
            parts.append(now)
            now, size = [], 0
        now.append(r)
        size += n
    return {f"planets_{i}.csv": as_csv(p, columns) for i, p in enumerate([*parts, now], 1)}


def planets_html_page(rows, title, folder=None, *, frozen=False):
    """Zero-dependency sortable and searchable HTML index of all planets (planet, TIC, KIC, EPIC names)."""
    import html as _h
    n_fmt = lambda x, form: "" if x is None else format(x, form)
    fpp_fmt = lambda x: "" if x is None else "below 0.0001 %" if x < 1e-6 else f"{plain.percent_digits(x)} %"
    trs = []
    for r in rows:
        tic = f"TIC {r['tic']}" if r.get("tic") else ""
        mass = ""
        if folder and r["status"] == "validated" and plain.is_giant(r):
            note = (plain.giant_row(folder/r["folder"], r["planet"]) if frozen else
                    plain.giant_short(*plain.giant_cell(folder, r)))
            mass = f"<details><summary>Gaia mass limit</summary>{_h.escape(note)}</details>"
        deciding = "".join(f"<td>{fpp_fmt(r.get(k))}</td>" for k in HELD)
        trs.append(
            f"<tr data-p='{r['period_days'] if r.get('period_days') is not None else ''}' "
            f"data-r='{r['radius_earth'] if r.get('radius_earth') is not None else ''}' "
            f"data-f='{r['fpp'] if r.get('fpp') is not None else ''}'>"
            f"<td><a href='{_h.escape(r['folder'])}/README.md'>{_h.escape(r['planet'])}</a></td>"
            f"<td>{_h.escape(tic)}</td>"
            f"<td>{n_fmt(r.get('period_days'), '.5f')}</td>"
            f"<td>{n_fmt(r.get('radius_earth'), '.2f')}</td>"
            f"<td>{fpp_fmt(r.get('fpp'))}</td>"
            f"{deciding}"
            f"<td>{_h.escape(str(r.get('status') or ''))}</td>"
            f"<td><a href='{_h.escape(r['folder'])}/RULES.md'>RULES</a>{mass}</td></tr>"
        )
    return (
        "<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{_h.escape(title)}</title>"
        "<style>body{font:15px/1.45 system-ui,sans-serif;max-width:980px;margin:0 auto;padding:24px 16px;color:#1f2328}"
        "input{width:100%;max-width:420px;padding:8px 10px;margin:8px 0 14px;border:1px solid #d0d7de;border-radius:6px;font:inherit}"
        "table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:7px 9px;border-bottom:1px solid #e5e9ee;text-align:left}"
        "th{cursor:pointer;user-select:none;background:#f6f8fa}th:hover{background:#eaeef2}a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}</style>"
        f"<h1>{_h.escape(title)}</h1>"
        f"<p><a href='README.md'>Back to README.md</a> &middot; <a href='planets.csv'>planets.csv</a> &middot; <span id='cnt'>{len(rows)}</span> planets</p>"
        "<input id='q' placeholder='Search by planet, TIC, KIC, EPIC, or status...' autocomplete='off'>"
        "<table id='t'><thead><tr><th data-k='0'>Planet</th><th data-k='1'>TIC</th><th data-k='2' data-n='1'>Period (d)</th><th data-k='3' data-n='1'>Radius (R_E)</th><th data-k='4' data-n='1'>FPP</th>"
        f"<th>FPP held against the limit ({100*verdict.FPP:g} %)</th><th>NFPP held against the limit ({100*verdict.NFPP:g} %)</th>"
        "<th data-k='7'>Status</th><th>Rules</th></tr></thead>"
        "<tbody>" + "\n".join(trs) + "</tbody></table>"
        "<script>(function(){var tb=document.querySelector('#t tbody'),q=document.getElementById('q'),c=document.getElementById('cnt'),dir=1,col=-1;"
        "function flt(){var s=q.value.trim().toLowerCase(),n=0;Array.from(tb.rows).forEach(function(r){var ok=!s||r.textContent.toLowerCase().indexOf(s)>=0;r.style.display=ok?'':'none';if(ok)n++;});c.textContent=n;}"
        "q.addEventListener('input',flt);"
        "document.querySelectorAll('#t th[data-k]').forEach(function(th){th.addEventListener('click',function(){var k=+th.dataset.k,num=!!th.dataset.n;dir=col===k?-dir:1;col=k;"
        "var rs=Array.from(tb.rows);rs.sort(function(a,b){var x=a.cells[k].textContent,y=b.cells[k].textContent;"
        "if(num){x=k===2?+a.dataset.p:k===3?+a.dataset.r:+a.dataset.f;y=k===2?+b.dataset.p:k===3?+b.dataset.r:+b.dataset.f;return(x-y)*dir;}return x.localeCompare(y)*dir;});"
        "rs.forEach(function(r){tb.appendChild(r);});});});})();</script></html>\n"
    )


def planets_table(rows):
    n = lambda x, form: "" if x is None else format(x, form)
    fpp = lambda x: "" if x is None else "below 0.0001 %" if x < 1e-6 else f"{plain.percent_digits(x)} %"
    tic = lambda r: f"TIC {r['tic']}" if r.get("tic") else ""
    has_other = any(tic(r) and not str(r["planet"]).startswith(tic(r)) for r in rows)
    if has_other:
        return ["| Planet | Also | Period (days) | Earth radii | Chance of another cause | Status |", "|---|---|---|---|---|---|",
                *(f"| [{r['planet']}]({r['folder']}/README.md) | {tic(r)} | {n(r['period_days'], '.5f')} | {n(r['radius_earth'], '.2f')} | {fpp(r['fpp'])} | {r['status']} |" for r in rows)]
    return ["| Planet | Period (days) | Earth radii | Chance of another cause | Status |", "|---|---|---|---|---|",
            *(f"| [{r['planet']}]({r['folder']}/README.md) | {n(r['period_days'], '.5f')} | {n(r['radius_earth'], '.2f')} | {fpp(r['fpp'])} | {r['status']} |" for r in rows)]


def scale_line(a, n_good):
    """How many confirmed planets the NASA archive lists, for scale, on the front pages up to batch 16: only where every planet was compared with that list and none is in it."""
    x = a.get("archive") or {}
    if not n_good or x.get("compared") != n_good or x.get("in_it") != 0:
        return None
    day = datetime.date.fromisoformat(x["day"])
    return (f"For scale: on {day.day} {day:%B %Y}, the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) listed {x['listed']:,} known planets. "
            f"The {n_good:,} planets here are not among them; their number equals {100*n_good/x['listed']:.1f} % of that total.")


def scale_row(a, n_good):
    """The same count as a row of "At a glance", on the same terms (the owner, 2 January 2027)."""
    if not scale_line(a, n_good):
        return []
    x = a["archive"]
    day = datetime.date.fromisoformat(x["day"])
    return [f"| For scale | equal to {100*n_good/x['listed']:.1f} % of the {x['listed']:,} planets in the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) "
            f"on {day.day} {day:%B %Y}; {f'none of these {n_good:,} is' if n_good > 1 else 'this planet is not'} in that list |"]


def archive_counts():
    """Keep both independent archive answers so the comparison can be replayed."""
    import urllib.parse
    import archives
    def fetch(q):
        return archives.load("https://exoplanetarchive.ipac.caltech.edu/TAP/sync?format=csv&query="+urllib.parse.quote(q), timeout=120).decode()
    return {name: fetch(q) for name, q in SCALE_QUERIES.items()}


SCALE_QUERIES = {"scale.csv": "select pl_name,tic_id,pl_orbper from pscomppars",
                 "count.csv": "select count(*) as n from pscomppars"}


def scale(folder, ask=None):
    """Is a planet of this catalog already in NASA's complete table? Writes the count into about.json and the front page, which shows it for scale."""
    folder = Path(folder)
    if ask is None:
        data = archive_counts()
    else:
        data = {name: ask(q) for name,q in SCALE_QUERIES.items()}
    said = list(csv.DictReader(io.StringIO(data["scale.csv"])))
    total = int(next(iter(next(csv.DictReader(io.StringIO(data["count.csv"]))).values())))
    need(len(said) == total and total > 6000, f"the archive's answer is not whole: {len(said)} rows of {total}")
    known = {}
    for r in said:
        t = (r["tic_id"] or "").replace("TIC", "").strip()
        if t and r["pl_orbper"]:
            known.setdefault(t, []).append((float(r["pl_orbper"]), r["pl_name"]))
    rows = everything(folder)
    good = [r for r in rows if r["status"] == "validated"]
    need(all(r.get("tic") for r in good), "a planet has no TIC number to compare")
    twice = [(r["planet"], name) for r in good for p, name in known.get(re.sub(r"\D", "", str(r["tic"])), ())
             if any(abs(r["period_days"]*m/p-1) < .01 for m in (1, 2, 3, 1/2, 1/3))]
    a = json.loads((folder/ABOUT).read_text())
    a["archive"] = dict(day=datetime.datetime.now(datetime.timezone.utc).date().isoformat(), listed=total, compared=len(good), in_it=len(twice), what="confirmed planets, table pscomppars")
    sf.dump(folder/ABOUT, a)
    for name, words in pages(folder, rows).items():
        (folder/name).write_text(words)
    return twice, f"{len(twice)} of {len(good)} planets here are among the {total} confirmed planets of the NASA Exoplanet Archive"


def pages(folder, rows=None, *, frozen=()):
    """{name: text} of everything that follows from the stars, the log and about.json."""
    folder = Path(folder)
    a, rows, book, judge = json.loads((folder/ABOUT).read_text()), everything(folder) if rows is None else rows, log(folder), (folder/JUDGE).read_text().strip()
    batches = [r for r in book if r["what"] == "batch"]
    doi = {r["star"]: r["doi"] for r in book if r["what"] == "published" and r.get("doi")}
    good, gone = [r for r in rows if r["status"] == "validated"], [r for r in rows if r["status"] != "validated"]
    since = [r for r in rows if not r["batch"]]
    last = [r for r in rows if batches and r["batch"] == batches[-1]["batch"]]
    last = [r for r in last if r["status"] == "validated"] or last    # what was withdrawn stands in its own table, unless the batch holds nothing else
    old_title = "Statistically validated exoplanets from the public light of TESS, Kepler and K2"
    name = plain.CATALOG_NAME
    subtitle = plain.CATALOG_SUBTITLE
    old = "README.md" in frozen
    revised = old and plain.revised_front((folder/"README.md").read_text())
    title = old_title if old else f"{name}: {subtitle[0].lower()}{subtitle[1:]}"
    n_good, n_stars = len(good), len({r["folder"] for r in good})
    ai = plain.validate_ai(a, require_checked=False)
    ai_text = ai["full"] if ai["checked_by_author"] else f"{ai['systems']} {ai['decided']} What the author checked in person has not been recorded in about.json yet."
    ver = f"{int(batches[-1]['batch'].split('-')[-1])}.0.0" if batches else "0.1.0"
    last_day = (book[-1].get("at") or "")[:10] if book else "1970-01-01"
    last_ev = book[-1] if book else {}
    what_changed = plain.last_change(last_ev)
    intro = (
        "Public light curves from the Transiting Exoplanet Survey Satellite (TESS), Kepler, and K2 show repeating dips that can come from planets or from eclipsing stars. "
        f"This catalogue lists {n_good} statistically validated {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'}, compiled by {a['author']}"
        +(f" ([ORCID {a['orcid']}](https://orcid.org/{a['orcid']}))" if a.get("orcid") else "")+". "
        +("" if not n_good else "It is newly validated: a search of public planet lists and papers found no earlier validation or confirmation by others. " if n_good == 1 else "They are newly validated: for each one, a search of public planet lists and papers found no earlier validation or confirmation by others. ")+
        "I did not measure planet masses, and this work has not been reviewed by referees for a journal."
    )
    text = [f"# {old_title}", "", intro, ""] if old else [
        plain.FRONT_TITLE, "", f"*{subtitle}*", "",
        f"This catalog lists {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'}. "
        "Each one began as a repeating dip in a star's public light curve. "
        "Turnstone, the open software in this repository, tested each dip against other causes, such as eclipsing stars, and kept the signals that passed every rule.", "",
        ("" if not n_good else f"The {'planet is' if n_good == 1 else 'planets are'} newly validated: a search of public planet lists and papers found no earlier validation or confirmation by others. ")+
        "Planet masses were not measured, and this work has not been refereed by a journal.", "",
        "Each planet has its own page with the light curve, the test results and credit to whoever listed the signal first. "
        "[How to check](#how-to-check) explains how to repeat the tests.", ""
    ]
    # Overview figure slot (card 101): embed overview.svg or overview.png when present in the repository root.
    ov_fig = next((fn for fn in ("overview.svg", "overview.png") if (folder/fn).is_file()), None)
    if ov_fig:
        text += [f"![{'Catalogue' if old else 'Catalog'} overview: all validated planets]({ov_fig})", ""]
    if old and scale_line(a, n_good):
        text += [scale_line(a, n_good), ""]
    if since:
        if len(since) > 20:
            preview = sorted(since, key=lambda r: (r["fpp"] if r.get("fpp") is not None else 1.0, r["planet"]))[:10]
            text += ["## New (sample of lowest FPP)", "", f"Browse and sort all {len(since)} new planets in [planets.html](planets.html) or `planets.csv`.", "", *planets_table(preview), "", "<details><summary>All new planets (all planet and star names)</summary>", "", *planets_table(since), "", "</details>", ""]
        else:
            text += ["## New", "", *planets_table(since), ""]
    glance = []
    if last and (len(last) > 20 or not old):    # a page of today has the table for a small batch too
        p_lo = min(r["period_days"] for r in good if r.get("period_days") is not None) if good else None
        p_hi = max(r["period_days"] for r in good if r.get("period_days") is not None) if good else None
        r_lo = min(r["radius_earth"] for r in good if r.get("radius_earth") is not None) if good else None
        r_hi = max(r["radius_earth"] for r in good if r.get("radius_earth") is not None) if good else None
        glance = [
            "## At a glance", "",
            "| Item | Value |", "|---|---|",
            f"| Validated planets | {n_good} around {n_stars} stars |", *([] if old else scale_row(a, n_good)),
            f"| Periods | {p_lo:.5f} to {p_hi:.5f} days |" if p_lo is not None else "| Periods | not given |",
            f"| Radii | {r_lo:.2f} to {r_hi:.2f} Earth radii |" if r_lo is not None else "| Radii | not given |",
            f"| Interactive table | [planets.html](planets.html) (searchable by planet and star name) |",
            f"| Machine table | {'`planets.csv`' if old else ', '.join(f'[{n}]({n})' for n in split(rows))} |", "",
        ]
    if last:
        bnum = int(last[0]["batch"].split("-")[-1])
        if len(last) > 20:
            preview = sorted(last, key=lambda r: (r["fpp"] if r.get("fpp") is not None else 1.0, r["planet"]))[:10]
            text += [
                *glance,
                f"## Batch {bnum} (10 lowest false-positive probability)", "", *planets_table(preview), "",
                f"<details><summary>All {len(last)} planets in Batch {bnum} (all planet and star names)</summary>", "",
                *planets_table(last), "", "</details>", "",
            ]
        else:
            text += [*glance, f"## Batch {bnum}", "", *planets_table(last), ""]
    shown = [r for r in since + last if r["status"] == "validated"]
    if old and not revised:    # The first published batch 16 page had a table.
        notes = plain.giant_rows(folder, shown)
        if notes:
            text += ["| Gaia mass limits |", "|---|", *(f"| {note} |" for note in notes), ""]
    elif any(map(plain.is_giant, shown)):
        text += [plain.GIANT_FRONT_DR4 if revised else plain.GIANT_FRONT, ""]
    if batches:
        text += ["## All batches", "", "| Batch | Day | Planets | DOI |", "|---|---|---|---|", *(f"| [{r['batch']}](batches/{r['batch']}/README.md) | {r['at'][:10]} | {r['planets']} | {'['+doi[r['batch']]+'](https://doi.org/'+doi[r['batch']]+')' if r['batch'] in doi else 'not yet'} |" for r in reversed(batches)), ""]
    if gone:
        text += ["## Withdrawn", "", "Planets whose validation I withdrew stay listed and say WITHDRAWN in their first line. Each page gives the reason. Some may still be planets.", "", *planets_table(gone), ""]
    if book:
        text += ["## Changes", "", f"{plain.changes_sentence(book)} [CHANGELOG.md](CHANGELOG.md) lists every addition and correction by batch"+(f", and each batch is a [release]({a['address']}/releases)" if a.get("address") and batches else "")+".", ""]
    tables = split(rows)
    n_pass_pub_all, gaia_need_all = plain.gaia_limits_needed_planets(folder, good) if good else (0, [])
    orb_all = plain.orbits_only_planets(folder, good) if good else []
    unpub_all = [p for p in (plain.unpublished_method_planets(folder, good) if good else []) if p not in orb_all]
    unpub_front_bits = []
    if gaia_need_all:
        unpub_front_bits.append(plain.gaia_needed_sentence_batch(n_pass_pub_all, len(gaia_need_all), len(good)))
    if orb_all:
        unpub_front_bits.append(plain.orbits_sentence_batch(orb_all, len(good)))
    if 1 <= len(unpub_all) <= 3:
        unpub_front_bits.append(f"The validation of {', '.join(unpub_all[:-1]) + ' and ' + unpub_all[-1] if len(unpub_all) > 1 else unpub_all[0]} relies on an unpublished extension of TRICERATOPS.")
    elif len(unpub_all) > 3:
        unpub_front_bits.append(f"{len(unpub_all)} validated planets rely on an unpublished extension of TRICERATOPS (named on their star pages).")
    unpub_front = (" " + " ".join(unpub_front_bits)) if unpub_front_bits else ""
    read_ev = "Validations use public light curves, pixel images, and TRICERATOPS (a statistical validation program) with Gaia limits. Each star's page shows how individual checks affect the odds." + unpub_front
    table_links = ", ".join(f"[{t}]({t})" for t in tables)
    tess = "TESS" if old else "Transiting Exoplanet Survey Satellite (TESS)"    # written out where the page names it first
    half_orbit = ([f"[checks/half_orbit.csv](checks/half_orbit.csv) gives the half-orbit check (form MB) for earlier {'TESS signals' if old else 'signals of the '+tess}. Depth and error are in parts per million.", ""]
                  if (folder/"checks/half_orbit.csv").is_file() else [])
    text += ["## How to read it", "",
             "Each star has a folder under `stars/` with a short summary (`README.md`), a transit plot, and the full rules table (`RULES.md`).",
             plain.selection_sentence(n_good, a.get("total_passed_rules")),
             read_ev,
             "I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP). Signals still under review are omitted, and omission does not mean a signal is false.",
             f"For programs, {table_links} lists all planets, and `stars/STAR/STAR.json` holds each star's full record.", "",
             *(half_orbit if old else []),
             *([] if old else ["## The software", "",
                "Turnstone starts from the name of a star. It fetches the public data, measures the transits, looks at the neighbouring stars, "
                "works out the chance of another cause with TRICERATOPS and Gaia limits, and decides by fixed rules. "
                f"The program is open: [programs/{judge}](programs/{judge}/README.md) is the version that checks this catalog. "
                "In file names and commands it still has its working name, `autolab`.", ""]),
             "## How to check", "",
             f"Run [again.py](programs/{judge}/src/astronomy/again.py) (`python3 programs/{judge}/src/astronomy/again.py stars/STAR`) to recheck every number, rule, picture, and page of one star locally.",
             f"Run [findings.py](programs/{judge}/src/astronomy/findings.py) (`python3 programs/{judge}/src/astronomy/findings.py check .`) to check all stars and verify the log. Both need Python 3.12 or later only.",
             f"Run [twice](programs/{judge}/tools/twice) (`python3 programs/{judge}/src/astronomy/twice.py --odds stars/STAR`) to download the public archive files again and repeat the published false-positive probability and verdict in one command ([README.md](programs/{judge}/README.md) lists dependencies).", "",
             *([] if old else half_orbit),
             *(["## How the programs were tested", "", "Measured calibrations and blind tests with planted planets are in [laws/](laws/README.md), each with its frozen plan, hash, seed, and result.", ""] if (folder/"laws").is_dir() else []),
             "## How to cite", "",
             f"{a['author']}"+(f" ([ORCID {a['orcid']}](https://orcid.org/{a['orcid']}))" if a.get("orcid") and not old else "")+f", “{title}”"+(f", {a['address']}" if a.get("address") else "")+(". Each batch has its own Zenodo DOI in the table above." if batches else "."),
             f"The transit signals were found by the {'TESS' if half_orbit else tess}, Kepler and K2 projects and by the discoverers named in each star folder; please cite them as well.",
             "Gaia data come from the European Space Agency (ESA) Gaia Data Processing and Analysis Consortium (DPAC).",
             f"Licences: results (`stars/`, `batches/`, `planets.*`, `README.md`, plots, tables, paper, records) are under {a['licence']}; programs in `programs/` (and scripts in `laws/`) are under the MIT License ([LICENSE](programs/{judge}/LICENSE) and [NOTICE.md](programs/{judge}/NOTICE.md)).", "",
             "## Use of AI", "",
             ai_text, "",
             f"The equations and published sources behind the rules are in [basis.json](programs/{judge}/src/astronomy/basis.json).", "",
             plain.ASKULLY_CREDIT, "",
             plain.living_line(ver, last_day, what_changed, where="[log.jsonl](log.jsonl)"), ""]
    given, family = (a["author"].rsplit(" ", 1)+[""])[:2]
    cite = "cff-version: 1.2.0\nmessage: If you use this, please cite it.\ntype: dataset\n"+f"title: {json.dumps(title)}\nauthors:\n  - family-names: {json.dumps(family)}\n    given-names: {json.dumps(given)}\n"+(f"    orcid: https://orcid.org/{a['orcid']}\n" if a.get("orcid") else "")+(f"repository: {json.dumps(a['address'])}\n" if a.get("address") else "")+f"license: {a['licence']}\nkeywords: [exoplanets, TESS, Kepler, K2, transits, statistical validation]\n"
    long_, url = LICENCES.get(a["licence"], (a["licence"], ""))
    licence = (
        f"Results in this repository (stars/, batches/, planets.*, README.md, plots, tables, paper, and records) are under {long_} ({a['licence']}, {url}).\n"
        f"Programs in programs/ (and scripts in laws/) are under the MIT License (see programs/{judge}/LICENSE and programs/{judge}/NOTICE.md).\n"
    )
    out_pages = {"README.md": "\n".join(text), "CHANGELOG.md": plain.changelog(book, a.get("address")), "CITATION.cff": cite, "LICENSE": licence, **tables}
    if rows:
        out_pages["planets.html"] = planets_html_page(rows, old_title if "planets.html" in frozen else name, folder, frozen="planets.html" in frozen)
    return out_pages


def tables(folder, rows=None):
    """The pages and tables of the whole repository, written anew."""
    with locked(folder):
        folder, want = Path(folder), pages(folder, rows)
        for p in folder.glob("planets*.csv"):
            if p.name not in want:
                p.unlink()
        for name, text in want.items():
            (folder/name).write_text(text)


def new(folder):
    folder = Path(folder).resolve()
    need(not folder.exists() or not any(p for p in folder.iterdir() if p.name != ".git"), f"{folder} is not empty")
    s, a = own.settings(), own.author()
    need(s.get("name"), "whose findings? tools/setup --name NAME --orcid NUMBER")
    (folder/"stars").mkdir(parents=True)
    (folder/".github/workflows").mkdir(parents=True)
    (folder/".github/workflows/check.yml").write_text(WORKFLOW)
    (folder/".gitignore").write_text("__pycache__/\n*.pyc\n")
    (folder/LOG).write_text("")
    sf.dump(folder/ABOUT, dict(what_this_is="Whose findings these are, how AI was used, and what the author checked in person.", author=a["name"], orcid=s.get("orcid"), affiliation=a["affiliation"], address=s.get("findings"), licence=s.get("licence") or "CC-BY-4.0", made_with="Turnstone", askully_footer=(s.get("askully_footer", "yes") != "no"), ai=plain.default_ai_block(s)))
    (folder/JUDGE).write_text(programs(folder)+"\n")
    tables(folder)
    if not (folder/".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main", str(folder)], check=True)
    return folder


def wrong_in(star):
    return [f"{n}: {(w or [s])[0]}" for n, s, _, w in again.again(star) if s != again.GOOD]


def measured_by_another(folder, record, numbers, made_by):
    """The planets whose measurement was made by none of the versions that the page names. A copy of the program that measured lies beside each measurement. 38 stars of batches 3 and 4 named a version that had only worked out the odds, and nobody could have repeated their values exactly."""
    named = {sha(p.read_bytes()) for v in made_by for p in [Path(folder)/"programs"/v/"src/astronomy/measure.py"] if p.is_file()}
    return [n for n in numbers for p in [Path(record)/f"measured_{n}/remeasure.py"] if p.is_file() and sha(p.read_bytes()) not in named]


class PageError(ValueError):
    """A page rejected before it replaces any repository files. errors: each thing that is wrong with it, all of them."""
    def __init__(self, message, errors=()):
        self.errors = list(errors) or [message]
        super().__init__(message)


def add(folder, record, numbers, signals, numbers_by, whole=None, why=None, tested=(), odds=None):
    """One star with these planets, from its record. signals: what the queue knows of each (exam, period_by). numbers_by: the versions that measured and that worked out the odds. why: of a new version in place of an old one."""
    folder, record = here(folder), Path(record)
    with locked(folder):
        for n in numbers:
            verdict.inputs(record, n)
        made_by = [programs(folder, v) for v in numbers_by]    # whoever wants to do it again needs the programs that did it, and not only those that packed it
        other = measured_by_another(folder, record, sorted(numbers), made_by)
        need(not other, f"{record.name}: {', '.join(other)} measured by a program that is none of the versions named ({', '.join(made_by)}). Measure again with one of them")
        judge, a = programs(folder), json.loads((folder/ABOUT).read_text())
        ai = plain.validate_ai(a, require_checked=True)
        title = sf.title_of(json.loads((record/"identity.json").read_text()))
        to, old, status, had, next_ver = folder/"stars"/title, None, None, set(), 1
        if to.exists():
            old, status = sha((to/"SHA256SUMS.txt").read_bytes()), sf.read(to/"record/status.json") or None
            old_how = sf.read(to/"record/how.json")
            had = {s["number"] for s in json.loads((to/f"{title}.json").read_text())["signals"]}
            signals = {**old_how["signals"], **signals}
            numbers = sorted({*numbers, *had})    # what was public once stays there
            if not why and set(numbers) > had:
                why = f"added signal {', '.join(sorted(set(numbers)-had))}"
            next_ver = int(old_how.get("version") or 1) + (1 if why else 0)
        logged_last = next((r for r in reversed(log(folder)) if r.get("what") in ("added", "replaced", "withdrawn") and r.get("star") == title), None)
        with TemporaryDirectory(dir=folder/"stars", prefix=".") as d:
            made = Path(d)/title
            if why:
                status = dict(status or {}, changes=[*((status or {}).get("changes") or []), dict(at=today_utc(), why=why)])
            try:
                sf.make(record, numbers, made, dict(made_by=made_by, folder=judge), signals, a["author"], a["licence"], tested, a.get("address"), status, whole, odds, ai=ai, updated=today_utc(), version=next_ver, what_changed=why)
                rows_of(made)
                page_bad = plain.check_page((made/"README.md").read_text(), "star", about=a, withdrawn=bool((status or {}).get("signals"))) + plain.check_silent_sources((made/"README.md").read_text(), sf.read(made/"record/prior.json") or sf.read(made/"record/prior_old.json"), f"{title}/README.md", how=sf.read(made/"record/how.json"))
                if page_bad:
                    raise PageError(f"{title} README gate failed: {'; '.join(page_bad)}", page_bad)
            except PageError:
                raise
            except ValueError as exc:
                raise PageError(str(exc)) from exc
            same = old and {k: v.read_bytes() for k, v in files(to).items()} == {k: v.read_bytes() for k, v in files(made).items()}
            if same:
                if (logged_last or {}).get("files") == old:
                    return title, "the same"
                # interrupted run left folder on disk without its log entry: verify and finish logging
                wrong = wrong_in(to)
                need(not wrong, f"{title}: {'; '.join(wrong)[:300]}")
                d_ = json.loads((to/f"{title}.json").read_text())
                write_down(folder, "replaced" if logged_last else "added", title, version=judge, files=old, **({"instead_of": logged_last["files"], "why": why or "recovered interrupted add"} if logged_last else {}), planets={s["name"]: s["verdict"] for s in d_["signals"]})
                (folder/JUDGE).write_text(judge+"\n")
                return title, "replaced" if logged_last else "added"
            need(not old or why, f"{title} is there already. tools/findings correct puts a new version in its place, and says why")
            backup = Path(d)/"_backup"
            if old:
                shutil.move(str(to), str(backup))
            shutil.move(str(made), str(to))
            wrong = wrong_in(to)
            if wrong:
                shutil.rmtree(to, ignore_errors=True)
                if old and backup.exists():
                    shutil.move(str(backup), str(to))
                raise PageError(f"{title}: {'; '.join(wrong)[:300]}")
        d = json.loads((to/f"{title}.json").read_text())
        write_down(folder, "replaced" if old else "added", title, version=judge, files=sha((to/"SHA256SUMS.txt").read_bytes()), **({"instead_of": old, "why": why} if old else {}), planets={s["name"]: s["verdict"] for s in d["signals"]})
        (folder/JUDGE).write_text(judge+"\n")
        return title, "replaced" if old else "added"


def known_planets_from_archive(rows, tic, our_periods=(), day=None):
    """Build a known_planets.json record for `tic` from NASA pscomppars rows (`pl_name, tic_id, pl_orbper, disc_refname`).
    Raises ValueError if any period in `our_periods` is within 1 % of a known planet or a simple multiple (1/3, 1/2, 2, 3)."""
    t_want = re.sub(r"\D", "", str(tic or ""))
    if not t_want:
        answer.UNKNOWN("identity.json: missing TIC").require()
    if not rows or not any(r.get("tic_id") and r.get("pl_name") for r in rows):
        answer.UNKNOWN("nea_pscomppars.csv: empty or invalid archive").require()
    found = []
    for r in rows:
        t = re.sub(r"\D", "", str(r.get("tic_id") or ""))
        if t != t_want:
            continue
        pname = str(r.get("pl_name") or "").strip()
        if not pname:
            continue
        per = float(r["pl_orbper"]) if r.get("pl_orbper") not in (None, "") else None
        raw_ref = str(r.get("disc_refname") or "")
        ref_txt = re.sub(r"<[^>]+>", "", raw_ref).strip()
        m_href = re.search(r"href=([^\s>]+)", raw_ref)
        url = m_href[1].strip("\"'") if m_href else ""
        if per is not None:
            for op in our_periods:
                if op is None:
                    continue
                for mult in (1, 2, 3, 1/2, 1/3):
                    if abs(float(op)*mult/per - 1.0) < 0.01:
                        raise ValueError(f"period {op} days of TIC {t_want} matches known planet {pname} ({per} days, multiple {mult:g})")
        entry = dict(pl_name=pname, pl_orbper=per, disc_refname=ref_txt)
        if url:
            entry["url"] = url
        found.append(entry)
    found.sort(key=lambda x: (x["pl_name"], x["pl_orbper"] if x["pl_orbper"] is not None else 0.0))
    return dict(
        what_this_is="Other known planets of this star in the NASA Exoplanet Archive (table pscomppars).",
        source="NASA Exoplanet Archive, table pscomppars",
        day=day or today_utc()[:10],
        planets=found,
    )


def amend_doubts(folder, star, new_doubts, why, listed=None, shown=None, known_planets=None, waves_explained=None, listed_companions=None, refereed_odds=None, odds_explained=None, redraw=False, misread=None, speeds=None):
    """Append doubt entries, first-listing credit, known-planet note, listed-companion note, refereed-odds record, settled waves/odds explanation, or a generator-only page redraw to an already-public star folder, redraw its page, verify with plain+again, and log `replaced` with `doubts_only=True`."""
    folder = here(folder)
    with locked(folder):
        to = folder/"stars"/star
        need(to.is_dir(), f"no star {star} here")
        need(new_doubts or listed or shown or known_planets or waves_explained or listed_companions or refereed_odds or odds_explained or redraw or misread or speeds, "no doubts to add")
        a = json.loads((folder/ABOUT).read_text())
        plain.validate_ai(a, require_checked=True)
        old = sha((to/"SHA256SUMS.txt").read_bytes())
        ddoc = sf.read(to/"record/doubts.json") or dict(what_this_is="Doubts raised by other works and our measurements.", doubts=[])
        existing = list(ddoc.get("doubts") or [])
        wrong_reading = [d for d in existing if any(d.get("signal") == m["signal"] and (d.get("who") or {}).get("work") == m["work"] and d.get("meaning") == m["meaning"] for m in misread or ())]    # misread = [{signal, work, meaning, the paper's own words}]: a doubt that the paper does not raise; it stays in the record under its true name
        if wrong_reading:
            existing = [d for d in existing if d not in wrong_reading]
            ddoc["misread"] = [*(ddoc.get("misread") or []), *misread]
        seen = {(d.get("signal"), ((d.get("who") or {}).get("work") or "").lower(), ((d.get("who") or {}).get("url") or "").lower()) for d in existing}
        added = [d for d in (new_doubts or []) if (d.get("signal"), ((d.get("who") or {}).get("work") or "").lower(), ((d.get("who") or {}).get("url") or "").lower()) not in seen]
        how = json.loads((to/"record/how.json").read_text())
        listed = {n: x for n, x in (listed or {}).items() if x.get("proof") or {k: (how["signals"][n].get("listed_first") or {}).get(k) for k in ("who", "when")} != {k: x.get(k) for k in ("who", "when")}}
        turned = [d for d in existing if (shown or {}).get(d.get("signal")) and isinstance(d.get("our_measurement"), dict) and d["our_measurement"].get("shown_not_met") != shown[d["signal"]]]    # shown = {number: the test that does not decide and is not met}
        kp_changed = known_planets is not None and sf.read(to/"record/known_planets.json") != known_planets
        lc_changed = listed_companions is not None and sf.read(to/"record/listed_companions.json") != listed_companions
        we_changed = {str(n).zfill(2): doc for n, doc in (waves_explained or {}).items() if sf.read(to/f"record/waves_explained_{str(n).zfill(2)}.json") != doc}
        ro_changed = refereed_odds is not None and sf.read(to/"record/refereed_odds.json") != refereed_odds
        oe_changed = {str(n).zfill(2): doc for n, doc in (odds_explained or {}).items() if sf.read(to/f"record/odds_explained_{str(n).zfill(2)}.json") != doc}
        kept = to/"record"/sf.verdict.speeds.FILE    # speeds = the file of Gaia's single speeds, for a record made before anybody looked at them
        sp_changed = speeds is not None and not (kept.is_file() and sha(kept.read_bytes()) == sha(Path(speeds).read_bytes()))
        rules_changed = False
        if redraw:
            cur_v = (sf.read(to/"record/verdict.json").get("signals") or {})
            rules_changed = any(
                sf.verdict.judge(**sf.verdict.inputs(to/"record", n))["rules"] != (cur_v.get(n) or {}).get("rules")
                for n in sorted(how["signals"])
            )
        needs_redraw = bool(redraw and (rules_changed or plain.check_star_dips(to) or sf.page(to) != (to/"README.md").read_text() or sf.rules_page(to) != (to/"RULES.md").read_text()))
        if not added and not listed and not turned and not kp_changed and not lc_changed and not we_changed and not ro_changed and not oe_changed and not needs_redraw and not wrong_reading and not sp_changed:
            return star, "the same"
        for d in turned:
            d["our_measurement"]["shown_not_met"] = shown[d["signal"]]
        proofs = sf.read(to/"record/first_lister.json").get("signals", {})
        for n, x in listed.items():
            row = x.get("row") or {}
            need(not (first_evidence.limited(x) or isinstance(row,dict) and first_evidence.limited(row)), f"{n}: an upper limit cannot name a first lister")
            credit = how["signals"][n]["listed_first"]
            credit.update(who=x["who"], when=x.get("when"))
            if x.get("proof"):
                answer.NOTHING(x["proof"]["lists"])
                proofs[n] = dict(state="NOBODY", proof=x["proof"])
                credit.update(state="NOBODY", proof_file="first_lister.json")
            elif x["who"]:
                proofs.pop(n, None)
                credit.pop("proof_file", None)
                credit.update(state="LISTED")
                if x.get("row"):
                    credit.update(row=x["row"], where=x["where"])
        ddoc["doubts"] = existing + added
        status = sf.read(to/"record/status.json") or {}
        status = dict(status, changes=[*(status.get("changes") or []), dict(at=today_utc(), why=why)])
        how["updated"] = today_utc()
        how["version"] = int(how.get("version") or 1) + 1
        how["what_changed"] = why
        with TemporaryDirectory(dir=folder/"stars", prefix=".") as d:
            staged = Path(d)/star
            shutil.copytree(to, staged)
            if added or turned or wrong_reading or (to/"record/doubts.json").is_file():
                sf.dump(staged/"record/doubts.json", ddoc)
            if listed:
                if proofs:
                    sf.dump(staged/"record/first_lister.json", dict(signals=proofs))
                else:
                    (staged/"record/first_lister.json").unlink(missing_ok=True)
            if kp_changed:
                sf.dump(staged/"record/known_planets.json", known_planets)
            if lc_changed:
                sf.dump(staged/"record/listed_companions.json", listed_companions)
            for n_we, doc_we in we_changed.items():
                sf.dump(staged/f"record/waves_explained_{n_we}.json", doc_we)
            if ro_changed:
                sf.dump(staged/"record/refereed_odds.json", refereed_odds)
            if sp_changed:
                to_speeds = staged/"record"/sf.verdict.speeds.FILE
                to_speeds.parent.mkdir(exist_ok=True)
                shutil.copyfile(speeds, to_speeds)
            if oe_changed and (edition := source_sentences.seal(to/"record")):
                how["findings_edition"] = edition["version"]
                if edition["why_sha256"] and "earlier_why" not in how:
                    how["earlier_why"] = source_sentences.section_text((to/"README.md").read_text(), edition["why_heading"])
                added_odds = {n for n in oe_changed if not sf.verdict.explained_odds(to/"record", n)}
                how["supplementary_odds"] = sorted(added_odds.union(how.get("supplementary_odds", [])))
            for n_oe, doc_oe in oe_changed.items():
                sf.dump(staged/f"record/odds_explained_{n_oe}.json", doc_oe)
            old_v = sf.read(staged/"record/verdict.json")["signals"]
            new_v = sf.verdict.record(staged/"record", sorted(old_v))
            for n_v, prev_v in old_v.items():
                need(new_v[n_v]["verdict"] == prev_v["verdict"], f"{star} {n_v}: verdict changed from {prev_v['verdict']} to {new_v[n_v]['verdict']} during amendment")
            judge = how["programs"]["folder"] = programs(folder)
            sf.dump(staged/"record/status.json", status)
            sf.dump(staged/"record/how.json", how)
            sf.draw(staged)
            star_bad = (
                source_sentences.check(staged/"record", (staged/"README.md").read_text())
                + plain.check_page((staged/"README.md").read_text(), "star", about=plain.page_about(a, [sf.read(staged/"record/how.json")]), withdrawn=bool(status.get("signals")))
                + plain.check_silent_sources((staged/"README.md").read_text(), sf.read(staged/"record/prior.json") or sf.read(staged/"record/prior_old.json"), f"{star}/README.md", how=sf.read(staged/"record/how.json"))
                + plain.check_star_dips(staged)
            )
            need(not star_bad, f"{star} README gate failed after doubt amendment: {'; '.join(star_bad[:4])}")
            backup = Path(d)/"_backup"
            shutil.move(str(to), str(backup))
            shutil.move(str(staged), str(to))
            wrong = wrong_in(to)
            if wrong:
                shutil.rmtree(to, ignore_errors=True)
                shutil.move(str(backup), str(to))
                need(False, f"{star}: {'; '.join(wrong)[:300]}")
        doc = json.loads((to/f"{star}.json").read_text())
        write_down(folder, "replaced", star, version=judge, files=sha((to/"SHA256SUMS.txt").read_bytes()), instead_of=old, why=why, doubts_only=True, planets={s["name"]: s["verdict"] for s in doc["signals"]})
        (folder/JUDGE).write_text(judge+"\n")
        return star, "amended"


def second_dip_reason(planet, hits, tries, old):
    """Why a planet goes when a longer search finds a second dip. The owner read "0.231 percent, my limit is 0.27" as a pass: say which side is bad.
    hits of tries: searches of noise alone that gave a dip as strong. old: the same chance from the earlier search."""
    rare = sf.verdict.RARE
    need(0 <= hits < rare*tries, f"{planet}: noise makes such a dip in {hits} of {tries} searches, which is no reason to withdraw")
    often = f"only 1 of {tries/hits:.0f} searches ({hits} of {tries})" if hits else f"none of {tries} searches"
    previous = ""
    if rare <= old <= 1:
        # A common outcome rounded to "1 in 1" would suggest certainty.
        rate = f"1 in {1/old:.0f}" if round(1/old) > 1 else f"{100*old:g} percent"
        previous = f"The earlier, coarser search gave {rate}, which passed. "
    return (f"A more precise search found a second dip outside the transits. Noise alone makes one this strong in {often}, so the dip is probably real. "
            f"A planet passes only if noise makes such a dip in at least 1 of {1/rare:.0f} searches ({100*rare:.2g} percent, 3 sigma). "
            f"A real second dip can mean two stars instead of a planet, so I no longer call {planet} validated. "
            + previous
            + f"I cannot tell whether the star is a pair. The signal stays a candidate.")


# The old event log is append-only. Split the catalogue total from the reason
# before rendering either the per-star notice or the history.
_SUMMARY = re.compile(r" (\w+ planets go back to candidate status today: \d+ validated planets become \d+\.)$")
_OLD_DIP = re.compile(
    r"A more precise search now finds a dip outside the transits\. Noise alone gives one that strong "
    r"in only [\d.]+ percent of searches \((\d+) of ([\d.]+) (thousand|million)\)\. "
    r"My limit is [\d.]+ percent\. The earlier search, still shown in RULES\.md, gave ([\d.]+) percent\. "
    r"Nothing shows that (.+?) is a pair of stars\. It stays a candidate\.")


def withdrawal_text(why):
    from decimal import Decimal
    reason = _SUMMARY.sub("", why)
    m = _OLD_DIP.fullmatch(reason)
    if not m:
        return reason
    hits, size, scale, old, planet = m.groups()
    trials = Decimal(size) * {"thousand": 1000, "million": 1000000}[scale]
    need(trials == int(trials), "non-integral search count")
    return second_dip_reason(planet, int(hits), int(trials), float(old)/100)


def withdraw(folder, star, nn, why, what="withdrawn"):
    """A planet that is none after all, or of which we are no longer sure. Nothing is deleted: the folder says it in its first lines, the table in its column status, and the log for ever."""
    folder = here(folder)
    with locked(folder):
        to = folder/"stars"/star
        need(to.is_dir(), f"no star {star} here")
        need(why and len(why.split()) > 2, "say why, in a sentence")
        a = json.loads((folder/ABOUT).read_text())
        plain.validate_ai(a, require_checked=True)
        how = json.loads((to/"record/how.json").read_text())
        need(nn in how["signals"], f"{star} has no planet {nn} here")
        old = sha((to/"SHA256SUMS.txt").read_bytes())
        s = sf.read(to/"record/status.json")
        s.setdefault("signals", {})[nn] = dict(what=what, at=today_utc(), why=why)
        how = json.loads(json.dumps(how))
        how["updated"] = today_utc()
        how["version"] = int(how.get("version") or 1) + 1
        who = sf.read(to/"record/identity.json")
        how["what_changed"] = f"withdrew {who['name']}.{nn}"
        withdrawn_ns = {k for k, v in s["signals"].items() if isinstance(v, dict) and v.get("what") == "withdrawn"}
        left = [n for n in sorted(how["signals"]) if n not in withdrawn_ns]
        if left:
            kept = [(n, sf.read(to/f"record/planet_{n}.json")) for n in left]
            how["title"] = f"WITHDRAWN ({', '.join(f'{who['name']}.{n}' for n in sorted(withdrawn_ns))}): "+sf.heading(who, kept, ("a statistically validated planet", "statistically validated planets"))
            if len(left) == 1:
                how["title"] = f"WITHDRAWN ({', '.join(f'{who['name']}.{n}' for n in sorted(withdrawn_ns))}): {who['name']}: 1 statistically validated planet, .{left[0]} ({sf.verdict.number(kept[0][1], 'period'):.4f} days)"+(f" (TIC {who['tic']})" if who.get("tic") and f"TIC {who['tic']}" != who["name"] else "")
        else:
            all_p = [(n, sf.read(to/f"record/planet_{n}.json")) for n in sorted(how["signals"])]
            how["title"] = "WITHDRAWN: "+sf.heading(who, all_p, ("validation withdrawn", "validations withdrawn"))
        # Stage in a temp copy and run the full plain-page gate BEFORE mutating the star folder or log
        with TemporaryDirectory(dir=folder/"stars", prefix=".") as d:
            staged = Path(d)/star
            shutil.copytree(to, staged)
            sf.verdict.record(staged/"record", sorted(how["signals"]))
            judge = how["programs"]["folder"] = programs(folder)
            sf.dump(staged/"record/status.json", s)
            sf.dump(staged/"record/how.json", how)
            sf.draw(staged)
            star_bad = plain.check_page((staged/"README.md").read_text(), "star", about=plain.page_about(a, [sf.read(staged/"record/how.json")]), withdrawn=True) + plain.check_silent_sources((staged/"README.md").read_text(), sf.read(staged/"record/prior.json") or sf.read(staged/"record/prior_old.json"), f"{star}/README.md", how=sf.read(staged/"record/how.json"))
            need(not star_bad, f"{star} README gate failed after withdrawal: {'; '.join(star_bad[:4])}")
            old_log = (folder/LOG).read_bytes()
            old_judge = (folder/JUDGE).read_bytes()
            backup = Path(d)/"_backup"
            shutil.move(str(to), str(backup))
            shutil.move(str(staged), str(to))
            try:
                write_down(folder, "withdrawn", star, signals=[nn], why=why, files=sha((to/"SHA256SUMS.txt").read_bytes()), instead_of=old, version=judge)
                (folder/JUDGE).write_text(judge+"\n")
                tables(folder)
                front_bad = plain.check_page((folder/"README.md").read_text(), "front", about=a)
                need(not front_bad, f"front page gate failed after withdrawal: {'; '.join(front_bad[:4])}")
                ch_bad = plain.check_page((folder/"CHANGELOG.md").read_text(), "changelog", about=a)
                need(not ch_bad, f"CHANGELOG.md gate failed after withdrawal: {'; '.join(ch_bad[:4])}")
                num_bad = plain.check_numbers(folder)
                need(not num_bad, f"number gate failed after withdrawal: {'; '.join(num_bad[:4])}")
            except Exception:
                shutil.rmtree(to, ignore_errors=True)
                shutil.move(str(backup), str(to))
                (folder/LOG).write_bytes(old_log)
                (folder/JUDGE).write_bytes(old_judge)
                tables(folder)
                raise


def note(folder, star, what, more):
    folder = here(folder)
    need(what in WHAT, f"{what} is none of {', '.join(WHAT)}")
    need((folder/"stars"/star).is_dir() or (folder/"batches"/star).is_dir(), f"no star and no batch {star} here")
    pairs = dict(x.split("=", 1) for x in more if "=" in x)
    need(len(pairs) == len(more) and not set(pairs) & {"at", "what", "star", "before"}, "write KEY=VALUE, for example doi=10.5281/zenodo.1")
    with locked(folder):
        old_log = (folder/LOG).read_bytes()
        write_down(folder, what, star, **pairs)
        try:
            tables(folder)
            a = json.loads((folder/ABOUT).read_text())
            if (a.get("ai") or {}).get("checked_by_author"):
                front_bad = plain.check_page((folder/"README.md").read_text(), "front", about=a)
                need(not front_bad, f"front page gate failed after note: {'; '.join(front_bad[:4])}")
                ch_bad = plain.check_page((folder/"CHANGELOG.md").read_text(), "changelog", about=a)
                need(not ch_bad, f"CHANGELOG.md gate failed after note: {'; '.join(ch_bad[:4])}")
                num_bad = plain.check_numbers(folder)
                need(not num_bad, f"number gate failed after note: {'; '.join(num_bad[:4])}")
        except Exception:
            (folder/LOG).write_bytes(old_log)
            tables(folder)
            raise


def commit(folder, message, call=subprocess.run, paths=None):
    """What is there now, as one commit in the name of the person. The day in it is that of this computer and proves nothing (see dated)."""
    a = json.loads((Path(folder)/ABOUT).read_text())
    git = lambda *x: call(["git", "-C", str(folder), "-c", f"user.name={a['author']}", "-c", f"user.email={own.mail()}", "-c", "core.hooksPath=/dev/null", *x], check=True, capture_output=True, text=True)
    git("add", "-A", *(() if paths is None else ("--", *paths)))
    if git("diff", "--cached", "--name-only").stdout.strip():
        git("commit", "-q", "-m", message)
    return git("rev-parse", "HEAD").stdout.strip()


def laws(folder, source):
    """The folder laws/, made anew: how each measured number of the programs was learned, with its data, and the exams with their plan, hash, seed and result."""
    folder = here(folder)
    with TemporaryDirectory() as d:
        lacks = public.laws(source, Path(d))
        need(not lacks, f"not there: {'; '.join(lacks[:5])}")
        catalogue.seal(Path(d)/"laws")
        bad = leaks.look(Path(d)/"laws")+[(n, "it may not stand here") for n in files(Path(d)) if not allowed(n)]
        need(not bad, f"{bad[:3]}")
        shutil.rmtree(folder/"laws", ignore_errors=True)
        shutil.copytree(Path(d)/"laws", folder/"laws")
    write_down(folder, "laws", files=sha((folder/"laws/SHA256SUMS.txt").read_bytes()))
    tables(folder)


# ---------------------------------------------------------------- the check
def sealed(folder):
    """Does a folder hold exactly the files that its checksums name?"""
    names = {}
    for line in (folder/"SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split("  ", 1)
        names[name] = digest
    there = {str(p.relative_to(folder)): p for p in folder.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt" and "__pycache__" not in p.parts}
    return [f"{n} is missing" for n in sorted(set(names)-set(there))]+[f"{n} is not in the checksums" for n in sorted(set(there)-set(names))]+[f"{n} was changed" for n in sorted(set(there) & set(names)) if sha(there[n].read_bytes()) != names[n]]


def by_its_own(folder, star, judge):
    """What is wrong with a star, by the rules of its day: a star of this version is worked out here, an older one by the programs that lie in the repository and whose checksums the log has."""
    version = (star/"VERSION").read_text().strip()
    if version == judge and not source_sentences.seal(star/"record"):
        return wrong_in(star)
    odds = refereed.find_viz_odds_db() or refereed.packed_odds()    # the programs of 31 December 2026 look for others' odds on a shelf and have no copy of their own. Without it they call a true record wrong
    if odds is None:
        return [f"{again.NOT_HERE}: list {refereed.PACKED} missing"]
    env = dict(os.environ, AUTOLAB_VIZ_ODDS=str(odds), AUTOLAB_PRIOR_LISTS=str(odds.parent.parent))
    with TemporaryDirectory() as d:
        subprocess.run([sys.executable, "-IBS", str(folder/"programs"/version/"src/astronomy/again.py"), "--out", f"{d}/a.json", str(star)], capture_output=True, text=True, timeout=600, env=env)
        got = sf.read(f"{d}/a.json")
    return [f"{n}: {(x['wrong'] or [x['state']])[0]}" for n, x in got.items() if x["state"] != again.GOOD] if got else ["its own programs could not work it out"]


def check(folder, since=None, say=print):
    """[(place, what is wrong)]"""
    folder, wrong = here(folder), []
    now = lines(folder)
    git = lambda *a: subprocess.run(["git", "-C", str(folder), *a], capture_output=True, text=True)
    changed, there = None, files(folder)
    if since:
        old = git("show", f"{since}:{LOG}")
        need(git("cat-file", "-e", f"{since}^{{commit}}").returncode == 0, f"no commit {since}")
        before = old.stdout.splitlines() if old.returncode == 0 else []
        if now[:len(before)] != before:
            wrong.append((LOG, "lines that were there are gone or changed"))
        names = git("diff", "--name-only", since).stdout.splitlines()+git("ls-files", "--others", "--exclude-standard").stdout.splitlines()
        changed = {m[1] for n in names if (m := re.match(r"(stars/[^/]+|programs/[^/]+|batches/[^/]+)/", n))}
    wrong += [(n, "it is not on the list of what may stand here") for n in there if not allowed(n) and n != PART]
    wrong += [(n, f"{p.stat().st_size/1e6:.0f} MB is more than GitHub takes") for n, p in there.items() if p.stat().st_size >= 100_000_000]    # docs.github.com, About large files on GitHub: 100 MB
    for sub in ("stars", "programs", "batches"):
        if (folder/sub).is_dir() and len(list((folder/sub).iterdir())) > WIDE:
            wrong.append((sub, f"more than {WIDE} entries in one folder"))
    a = json.loads((folder/ABOUT).read_text())
    import zenodo as zn
    if not a.get("author") or a.get("licence") not in LICENCES or not zn.orcid(a.get("orcid")):
        wrong.append((ABOUT, "author, licence or ORCID is missing or invalid"))
    try:
        plain.validate_ai(a, require_checked=bool(stars(folder) or (folder/"batches").is_dir() and any((folder/"batches").iterdir())))
    except ValueError as exc:
        wrong.append((ABOUT, str(exc)))
    wf = folder/".github/workflows/check.yml"
    if not wf.is_file() or (since is None and wf.read_text() != WORKFLOW) or 'findings.py" check . --since' not in wf.read_text():
        wrong.append((".github/workflows/check.yml", "the checking workflow was changed"))
    if (folder/".git").exists():
        tracked = git("ls-files").stdout.splitlines()
        wrong += [(t, "bytecode or cache file is tracked in git") for t in tracked if "__pycache__" in Path(t).parts or t.endswith(".pyc")]
        msgs = git("log", "--format=%B", *(f"{since}..HEAD" if since else "HEAD",)).stdout
        for _, bad_msg in leaks.in_text(msgs, machine=()):
            wrong.append((".git", f"private text in commit message: {bad_msg}"))
    who = [w for w in (a.get("author"), a.get("orcid")) if w]
    part = lambda n: re.match(r"(?:stars|programs|batches)/[^/]+", n)
    some = {n for n in there if changed is None or not part(n) or part(n)[0] in changed}
    private = leaks.look(folder, who, meant_for_names, some)
    wrong += private
    if since is None and os.environ.get("AUTOLAB_FROZEN"):
        say(f"Full leak scan: {len(some)} files, {len(private)} problems")
    last, chain, seen, batches, withdrawn_sigs = {}, None, {}, {}, {}
    expected_half = []
    for k, text in enumerate(now):
        try:
            row = json.loads(text)
        except ValueError:
            row = {}
        if row.get("before", "") != chain:
            wrong.append((LOG, f"line {k+1} does not follow from the line before"))
        chain = sha(text.encode())
        if row.get("what") in ("added", "replaced", "withdrawn"):
            last[row.get("star")] = row
            if row.get("what") == "withdrawn":
                withdrawn_sigs.setdefault(row.get("star"), set()).update(row.get("signals") or ())
        elif row.get("what") == "repairs" and row.get("half_orbit"):
            expected_half.append(row["half_orbit"])
        elif row.get("what") == "programs":
            if row.get("version") in seen:
                wrong.append((LOG, f"line {k+1} redefines programs/{row.get('version')}"))
            seen[row.get("version")] = row
        elif row.get("what") == "batch":
            if row.get("batch") in batches:
                wrong.append((LOG, f"line {k+1} redefines {row.get('batch')}"))
            batches[row.get("batch")] = row
    for p in sorted((folder/"programs").glob("*")):
        place = f"programs/{p.name}"
        if (seen.get(p.name) or {}).get("files") != sha((p/"SHA256SUMS.txt").read_bytes()):
            wrong.append((place, "these are not the programs of the log"))
        if changed is None or place in changed:
            wrong += [(place, x) for x in sealed(p)]
    told = [r for r in map(lambda x: json.loads(x) if x.startswith("{") else {}, now) if r.get("what") == "laws"]
    if (folder/"laws").is_dir() or told:
        if not (folder/"laws/SHA256SUMS.txt").is_file() or not told or told[-1]["files"] != sha((folder/"laws/SHA256SUMS.txt").read_bytes()) or sealed(folder/"laws"):
            wrong.append(("laws", "it is not the version of the log"))
    names, judge = {s.name for s in stars(folder)}, (folder/JUDGE).read_text().strip()
    half = folder/"checks/half_orbit.csv"
    if expected_half != ([sha(half.read_bytes())] if half.is_file() else []):
        wrong.append(("checks/half_orbit.csv", "the table does not match the log"))
    if judge not in seen or not (folder/"programs"/judge).is_dir():
        wrong.append((JUDGE, f"no known programs version {judge}"))
    some_stars = part_of(folder)
    if some_stars is not None and (folder/".git").exists():
        wrong.append((PART, "a repository with a history has to be whole"))
        some_stars = None
    wrong += [(f"stars/{n}", "it stands in the log and is not here") for n in sorted((set(last) if some_stars is None else some_stars)-names)]
    wrong += [(f"stars/{n}", f"{PART} does not name it") for n in sorted(names-some_stars)] if some_stars is not None else []
    done = sealed_count = 0
    for s in stars(folder):
        place, row = f"stars/{s.name}", last.get(s.name) or {}
        if row.get("files") != sha((s/"SHA256SUMS.txt").read_bytes()):
            wrong.append((place, "it is not the version of the log"))
        if s.name in withdrawn_sigs:
            st = (sf.read(s/"record/status.json").get("signals") or {})
            missing_w = sorted(n for n in withdrawn_sigs[s.name] if not (isinstance(st.get(n), dict) and st[n].get("what") == "withdrawn"))
            if missing_w:
                wrong.append((place, f"withdrawn signal(s) {', '.join(missing_w)} no longer marked withdrawn"))
        version = (s/"VERSION").read_text().strip() if (s/"VERSION").is_file() else None
        if not version or not (folder/"programs"/version).is_dir():
            wrong.append((place, "the programs that made it are not here"))
            continue
        if changed is None or place in changed:
            done += 1
            wrong += [(place, x) for x in sealed(s)]
            wrong += [(f"{place}/README.md", x) for x in plain.check_star_dips(s)]
            # Even a mixed-version repository must replay the saved findings.
            page = (s/"README.md").read_text() if (s/"README.md").exists() else ""
            wrong += [(f"{place}/README.md", x) for x in source_sentences.check(s/"record", page)]
            old = source_sentences.seal(s/"record")
            if old:
                sealed_count += 1

            wrong += [(place, x) for x in by_its_own(folder, s, judge)]
            if version == judge and (a.get("ai") or {}).get("checked_by_author"):
                st_w = bool((sf.read(s/"record/status.json").get("signals") or {}))
                for err in plain.check_page((s/"README.md").read_text(), "star", about=plain.page_about(a, [sf.read(s/"record/how.json")]), withdrawn=st_w) + plain.check_silent_sources((s/"README.md").read_text(), sf.read(s/"record/prior.json") or sf.read(s/"record/prior_old.json"), f"{place}/README.md", how=sf.read(s/"record/how.json")):
                    wrong.append((f"{place}/README.md", err))
    on_disk_batches = {b.name for b in (folder/"batches").glob("*")} if (folder/"batches").is_dir() else set()
    wrong += [(f"batches/{b}", "it stands in the log and is not here") for b in sorted(set(batches)-on_disk_batches)]
    for b in sorted((folder/"batches").glob("*")) if (folder/"batches").is_dir() else []:
        if (batches.get(b.name) or {}).get("files") != sha((b/"SHA256SUMS.txt").read_bytes()) or sealed(b):
            wrong.append((f"batches/{b.name}", "it is not the batch of the log"))
        if (b/"README.md").is_file() and (a.get("ai") or {}).get("checked_by_author"):
            b_md = (b/"README.md").read_text()
            b_w = b_md.lstrip().startswith("# WITHDRAWN")
            for err in plain.check_page(b_md, "batch_readme", about=plain.page_about(a, [sf.read(folder/"stars"/x/"record/how.json") for x in batches.get(b.name, {}).get("stars") or () if (folder/"stars"/x).is_dir()], b_md), withdrawn=b_w, published=True):
                wrong.append((f"batches/{b.name}/README.md", err))
    try:
        want = {}
        if some_stars is None:
            frozen = [n for n in ("README.md", "planets.html") if (folder/n).is_file() and plain.frozen_index(n, (folder/n).read_text())]
            want = pages(folder, frozen=frozen)
        wrong += [(n, "it does not follow from the stars") for n, text in want.items() if not (folder/n).is_file() or (folder/n).read_text() != text]
        wrong += [(p.name, "it does not follow from the stars") for p in folder.glob("planets*.csv") if p.name not in want and some_stars is None]
        if stars(folder) and (a.get("ai") or {}).get("checked_by_author"):
            for err in plain.check_page((folder/"README.md").read_text(), "front", about=a):
                wrong.append(("README.md", err))
            if (folder/"CHANGELOG.md").is_file():
                for err in plain.check_page((folder/"CHANGELOG.md").read_text(), "changelog", about=a):
                    wrong.append(("CHANGELOG.md", err))
            if changed is None and some_stars is None and all((s/"VERSION").is_file() and (s/"VERSION").read_text().strip() == judge for s in stars(folder)):
                for err in plain.check_numbers(folder):
                    wrong.append(("numbers", err))
    except (ValueError, OSError, KeyError) as exc:
        wrong.append(("README.md", f"the pages could not be made: {type(exc).__name__} {exc}"))
    if sealed_count:
        say(f"{sealed_count} pages with findings sealed, not recomputed")
    unseen = sum(again.NOT_HERE in x for _, x in wrong)    # no pass, and no fault of the record either
    say(f"{len(names)} stars, {done} of them worked out again, {len(now)} lines of the log: {'everything is true' if not wrong else f'{len(wrong)-unseen} things are wrong'}"+(f", {unseen} {again.NOT_HERE.replace('cannot', 'could not')}" if unseen else ""))
    return wrong


# ---------------------------------------------------------------- out, only with a yes
TOPICS = "exoplanets tess kepler k2 transits toi statistical-validation astronomy".split()
ABOUT_LINE = "Turnstone Exoplanet Catalog: newly validated planets from public TESS, Kepler and K2 light curves, with the data and open software to check each one"


def create(folder, yes=False, call=subprocess.run):
    """The repository on GitHub, public. It can be deleted there, but whoever has copied it keeps the copy."""
    folder = here(folder)
    need(yes, "say --public: from then on everybody can read and copy it")
    need(own.may("publish_planets"), "tools/setup --publish-planets yes was not said, so nothing leaves this computer")
    hub = own.settings().get("github")
    need(hub, "tools/setup --github NAME says where")
    need(not call(["git", "-C", str(folder), "status", "--porcelain"], capture_output=True, text=True).stdout.strip(), "something is not committed")
    need(not check(folder, say=lambda *_: None), "the check finds something wrong. tools/findings check says what")
    name = f"{hub}/{folder.name}"
    for c in (["gh", "repo", "create", name, "--public", "--source", str(folder), "--push", "--description", ABOUT_LINE], ["gh", "repo", "edit", name, *(x for t in TOPICS for x in ("--add-topic", t))]):
        need(call(c, capture_output=True, text=True).returncode == 0, f"{' '.join(c[:3])} did not work")
    return f"https://github.com/{name}"


def publish(folder, call=subprocess.run):
    """Push what is committed. Then the hash of the last commit stands in the public record of GitHub's events (dated)."""
    folder = here(folder)
    need(own.may("publish_planets"), "tools/setup --publish-planets yes was not said, so nothing leaves this computer")
    need(not call(["git", "-C", str(folder), "status", "--porcelain"], capture_output=True, text=True).stdout.strip(), "something is not committed")
    addr = (json.loads((folder/ABOUT).read_text()).get("address") or "").rstrip("/").lower()
    rem = call(["git", "-C", str(folder), "remote", "get-url", "origin"], capture_output=True, text=True)
    if addr and rem.returncode == 0 and rem.stdout.strip():
        got_rem = rem.stdout.strip().removesuffix(".git").rstrip("/").lower()
        need(got_rem == addr or got_rem.endswith(":"+addr.removeprefix("https://github.com/")), f"git origin ({rem.stdout.strip()}) does not match about.json address ({addr})")
    need(not check(folder, say=lambda *_: None), "the check finds something wrong. tools/findings check says what")
    t3_bad = plain.check_three_odds(folder, [r for r in everything(folder) if r["status"] == "validated"])
    need(not t3_bad, f"cannot publish: {'; '.join(t3_bad[:3])}")
    got = call(["git", "-C", str(folder), "push", "-q", "origin", "main"], capture_output=True, text=True)
    need(got.returncode == 0, "the push did not work: "+(got.stderr or "")[-200:])
    return call(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------- the day, and whether others find it
def dated(folder, hours, address=None):
    """When was a commit public, by somebody else's record? GH Archive keeps every public event of GitHub since 2011, one file for each hour (https://data.gharchive.org/2026-12-28-15.json.gz). The entry of a push has the hash of the last commit and the time of GitHub, not that of the author's computer, and the hash
    covers every file and every commit before it. hours: such files. {hash: time} of the pushes to this repository, and which of our commits each covers."""
    folder = here(folder)
    names = {re.sub(r"^https://github\.com/|/$", "", u).lower() for u in ([address] if address else addresses(json.loads((folder/ABOUT).read_text())))}
    need(names, "the address of the repository is not known: tools/setup --findings")
    git = lambda *a: subprocess.run(["git", "-C", str(folder), *a], capture_output=True, text=True)
    out = []
    for f in hours:
        with gzip.open(f, "rt", encoding="utf-8") as g:
            needles = [f'"{name}"' for name in names]
            for line in g:
                if not any(needle in line.lower() for needle in needles):
                    continue
                e = json.loads(line)
                if e.get("type") == "PushEvent" and e.get("public") and (e.get("repo") or {}).get("name", "").lower() in names and e["payload"].get("ref") == "refs/heads/main":
                    head = e["payload"]["head"]
                    known = git("cat-file", "-e", f"{head}^{{commit}}").returncode == 0
                    out.append(dict(commit=head, public_since=e["created_at"], event=e["id"], ours=known, commits=int(git("rev-list", "--count", head).stdout or 0) if known else None))
    return sorted(out, key=lambda x: x["public_since"])


def found(folder, search=None, say=print):
    """The first public day: the search for earlier work that every star goes through (prior.py) is asked for the planets of this repository. It has to find each, and has to know that it is ours. [(planet, found by, wrong)]"""
    import prior
    folder, out = here(folder), []
    homes = [u.lower() for u in addresses(json.loads((folder/ABOUT).read_text()))]
    need(homes, "the address of the repository is not known: tools/setup --findings")
    for r in everything(folder):
        got = (search or prior.live_code)(r)
        mine = [h for h in got if (str(h.get("url") or "").lower()+"/").startswith(tuple(u+"/" for u in homes))]
        bad = "not found" if not mine else "found, and taken for the work of somebody else" if not all(h.get("own_work") for h in mine) else ""
        out.append((r["planet"], sorted({str(h.get("id")).split("/")[-1] for h in mine})[:3], bad))
        say(f"{r['planet']:20} {bad or 'found: '+', '.join(out[-1][1])}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("what", choices=("new", "put", "correct", "withdraw", "note", "laws", "check", "batch", "skydex-doi", "create", "publish", "found", "dated", "scale"))
    ap.add_argument("folder", type=Path)
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--since")
    ap.add_argument("--commit", action="store_true", help="with put: each star as a commit of its own")
    ap.add_argument("--public", action="store_true", help="with create: yes, everybody may read it")
    ap.add_argument("--test", default="", metavar="WORDS", help="with batch: words in large type above the page to look through, where this is only a test")
    ap.add_argument("--no-askully-footer", action="store_true", help="with batch: omit the Askully (v3) logo and footer from the PDF")
    a = ap.parse_args(argv)
    code = 0
    try:
        if a.what in ("new", "put", "correct", "withdraw"):
            public.current()
        if a.what == "new":
            print(f"{new(a.folder)} is ready. Nothing was uploaded")
        elif a.what == "put":
            import ready
            need(len(a.rest) == 1, "which queue?")
            for star, said in ready.put(a.rest[0], a.folder, a.commit):
                print(f"{star}: {said}")
        elif a.what == "correct":
            import ready
            need(len(a.rest) == 3, "write QUEUE STAR WHY")
            print(ready.correct(a.rest[0], a.folder, a.rest[1], a.rest[2]))
        elif a.what == "withdraw":
            need(len(a.rest) == 3, "write STAR NN WHY")
            withdraw(a.folder, *a.rest)
            print(f"{a.rest[0]} {a.rest[1]} is withdrawn. Its folder stays and says so")
        elif a.what == "note":
            need(len(a.rest) >= 2, "write STAR WHAT KEY=VALUE")
            note(a.folder, a.rest[0], a.rest[1], a.rest[2:])
        elif a.what == "laws":
            need(len(a.rest) == 1, "where is laws.json?")
            laws(a.folder, a.rest[0])
        elif a.what == "batch":
            import batch
            need(len(a.rest) == 1, "where shall the package go?")
            print(batch.freeze(a.folder, a.rest[0], test=a.test, askully_footer=False if a.no_askully_footer else None))
        elif a.what == "skydex-doi":
            import batch
            need(len(a.rest) == 2, "write PACKAGE DOI")
            print(batch.with_doi(a.rest[0], a.rest[1]))
        elif a.what == "create":
            print(create(a.folder, a.public))
        elif a.what == "publish":
            print(f"public up to {publish(a.folder)}")
        elif a.what == "scale":
            twice, line = scale(a.folder)
            print(line, *(f"ALREADY LISTED: {x} is {y}" for x, y in twice), sep="\n")
            code = int(bool(twice))
        elif a.what == "found":
            code = int(any(bad for _, _, bad in found(a.folder)))
        elif a.what == "dated":
            for x in dated(a.folder, a.rest):
                print(f"{x['public_since']}  {x['commit']}  "+(f"covers {x['commits']} commits of ours" if x["ours"] else "NOT A COMMIT OF THIS FOLDER"))
        else:
            wrong = check(a.folder, a.since)
            for place, x in wrong[:60]:
                print(f"  {place}: {x[:200]}")
            if len(wrong) > 60:
                print(f"and {len(wrong)-60} more")
            code = int(bool(wrong))
        return code
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
