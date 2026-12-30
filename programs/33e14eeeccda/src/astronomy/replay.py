"""Does the package do what it promises when a stranger unpacks it? No model takes part.

The ZIP is unpacked in a new folder, and from then on only that copy counts. Everything the bundle itself runs, runs in
a box without network, without this home and without the original folder.

  package     clean names, nothing left over from building, every checksum right, nothing missing, the same as the folder
  paper       the .tex builds to the words of the PDF, with nothing undefined and no line running out of the page
  script      the bundle's own reproduce script ends well
  store       every false-positive run follows from its raw trials, by the project's own verifier
  timing      every transit time in UTC follows from its barycentric time, the star's place and the Earth's
  leaks       no key, no path of this computer, no word about how the paper was reviewed

OK, FOUND, or NOT CHECKED with the reason. NOT CHECKED proves nothing.
"""
import argparse
import collections
import csv
import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import site
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import delta
import pipe as pp

PROJECT = Path.home()/"Projects/exoplanet.md"
JUNK = re.compile(r"(?i)(?:^|/)(?:__pycache__|\.git|\.DS_Store|__MACOSX|\.env|\.ipynb_checkpoints)(?:/|$)|\.(?:pyc|pyo|swp|bak|orig|tmp|aux|blg|synctex\.gz)$|~$")
SECRET = {"a key": re.compile(rb"(?:\bghp_[A-Za-z0-9]{30,}|\bgithub_pat_\w{30,}|\bsk-[A-Za-z0-9_-]{24,}|\bAKIA[0-9A-Z]{16}\b|\bhf_[A-Za-z]{30,}|\bAIza[\w-]{35}|-----BEGIN [A-Z ]*PRIVATE KEY)"),
          "a token": re.compile(rb"(?i)(?:bearer\s+[A-Za-z0-9._-]{24,}|(?:access_token|api_key|apikey|secret|password)[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9_-]{16,})"),
          "a path of this computer": re.compile(rb"/home/[a-z][\w.-]*|/root/\w+")}
# Words that only mean something to the people who made the paper.
INSIDE = re.compile(r"\b(?:Gate [ABC][0-9]?|ADV-[0-9]{3}|P[012] (?:finding|defect|blocker)s?|hostile (?:referee|review|audit|judge)\w*|auditor_id|sub-?agents?|antigravity|LLM judges?|round-[0-9]+ (?:fix|review)|(?:our|the) registry gate|TODO|FIXME|XXX)\b", re.I)
LEAP = 69.184    # TT minus UTC in seconds since 2017
AU = 499.004784  # light seconds
GIANTS = ((1/1047.3486, 5.20288700, .04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, 3034.74612775), (1/3497.898, 9.53667594, .05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, 1222.49362201),
          (1/22902.98, 19.18916464, .04725744, .77263783, 313.23810451, 170.95427630, 74.01692503, 428.48202785), (1/19412.24, 30.06992276, .00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574, 218.45945325))


# ---- the clock ----

def earth(jd):
    """The Earth's centre seen from the barycentre of the solar system, equatorial J2000, in au. Good to a few ten-thousandths."""
    t, rad = (jd-2451545)/36525, math.radians
    g = rad(357.52911+35999.05029*t-.0001537*t*t)
    e = .016708634-.000042037*t
    c = (1.914602-.004817*t)*math.sin(g)+(.019993-.000101*t)*math.sin(2*g)+.000289*math.sin(3*g)
    lon = rad(280.46646+36000.76983*t+.0003032*t*t+c-1.396971*t-.0003086*t*t)
    r = 1.000001018*(1-e*e)/(1+e*math.cos(g+rad(c)))
    x, y, z = -r*math.cos(lon), -r*math.sin(lon), 0.
    total = 1+sum(p[0] for p in GIANTS)
    for m, a, ec, i, L, peri, node, rate in GIANTS:
        M = rad((L+rate*t-peri) % 360)
        E = M
        for _ in range(8):
            E -= (E-ec*math.sin(E)-M)/(1-ec*math.cos(E))
        u, v = a*(math.cos(E)-ec), a*math.sqrt(1-ec*ec)*math.sin(E)
        w, o, inc = rad(peri-node), rad(node), rad(i)
        X = u*(math.cos(w)*math.cos(o)-math.sin(w)*math.sin(o)*math.cos(inc))-v*(math.sin(w)*math.cos(o)+math.cos(w)*math.sin(o)*math.cos(inc))
        Y = u*(math.cos(w)*math.sin(o)+math.sin(w)*math.cos(o)*math.cos(inc))-v*(math.sin(w)*math.sin(o)-math.cos(w)*math.cos(o)*math.cos(inc))
        Z = u*math.sin(w)*math.sin(inc)+v*math.cos(w)*math.sin(inc)
        x, y, z = x-m*X/total, y-m*Y/total, z-m*Z/total
    tilt = rad(23.4392911)
    return x, y*math.cos(tilt)-z*math.sin(tilt), y*math.sin(tilt)+z*math.cos(tilt)


def clock(jd):
    return datetime.datetime(2000, 1, 1, 12)+datetime.timedelta(days=jd-2451545, seconds=-LEAP)


def arrival(bjd, ra, dec):
    """When light that reaches the barycentre at BJD_TDB reaches the Earth's centre, in UTC."""
    ra, dec = math.radians(ra), math.radians(dec)
    jd = bjd
    for _ in range(3):
        x, y, z = earth(jd)
        jd = bjd-AU*(x*math.cos(dec)*math.cos(ra)+y*math.cos(dec)*math.sin(ra)+z*math.sin(dec))/86400
    return clock(jd)


def places(folder):
    """Every place on the sky the bundle's files name, the most frequent first. Neighbours share it to a tenth of a degree."""
    seen = collections.Counter()
    def walk(x):
        if isinstance(x, dict):
            low = {k.lower(): v for k, v in x.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
            for k, v in low.items():
                if re.match(r"(?:gaia_)?ra(?:$|_|j2000)", k) and "err" not in k and "pm" not in k:
                    d = low.get(k.replace("raj2000", "dej2000") if "raj2000" in k else re.sub(r"ra(?=$|_)", "dec", k, count=1))
                    if d is not None and 0 <= v < 360 and -90 <= d <= 90:
                        seen[round(v, 1), round(d, 1)] += 1
                        exact.setdefault((round(v, 1), round(d, 1)), (v, d))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x[:2000]:
                walk(v)
    exact = {}
    for p in sorted(Path(folder).glob("*.json")):
        if p.stat().st_size < 5e6:
            try:
                walk(json.loads(p.read_text()))
            except (ValueError, OSError):
                pass
    return [exact[k] for k, _ in seen.most_common(12)]


def timing(folder):
    tables, skipped = [], []
    for p in sorted(Path(folder).glob("*.csv")):
        if "ephem" not in p.name.lower():
            continue
        with p.open(newline="", errors="replace") as f:
            rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
        names = list(rows[0]) if rows else []
        bjd = [n for n in names if n and re.search(r"(?i)bjd", n) and not re.search(r"(?i)err|sig|minus|utc", n)]
        utc = [n for n in names if n and re.search(r"(?i)utc", n) and re.match(r"20[0-9]{2}-", str(rows[0][n] or ""))]
        # A time that calls itself barycentric has no way to the Earth in it.
        utc = [n for n in utc if not re.search(r"(?i)bary|bjd", n)]
        if bjd and utc:
            tables.append((p.name, rows, bjd[0], utc[0]))
        elif bjd and any(re.search(r"(?i)utc", n or "") for n in names):
            skipped.append(f"{p.name}: its UTC column is barycentric or cannot be read")
    if not tables:
        return "NOT CHECKED", skipped or ["no table of transit times in both clocks"]
    where, out, found = places(folder), [], False
    if not where:
        return "NOT CHECKED", ["no file names the star's place"]
    for name, rows, bjd, utc in tables:
        def worst(at):
            most, which = 0, None
            for r in rows:
                t = re.match(r"(20[0-9]{2}-[0-9]{2}-[0-9]{2})[T ]([0-9]{2}:[0-9]{2})(?::([0-9]{2}(?:\.[0-9]+)?))?", r[utc] or "")
                if not t or not r[bjd]:
                    continue
                said = datetime.datetime.fromisoformat(f"{t[1]} {t[2]}:00")+datetime.timedelta(seconds=float(t[3] or 0))
                b = float(r[bjd])
                b += 2457000 if b < 100000 else 0
                # The table's own rounding is no mistake.
                step = .5 if t[3] else 30
                decimals = len(r[bjd].partition(".")[2])
                off = max(0, abs((said-(arrival(b, *at) if at else clock(b))).total_seconds())-step-43200*10**-decimals)
                if off > most or which is None:
                    most, which = max(most, off), r
            return most, which
        best = min((worst(at)+(at,) for at in where), key=lambda x: x[0])
        if best[1] is None:
            out.append(f"{name}: its times cannot be read")
            continue
        if best[0] > 1:
            found = True
            out.append(f"{name}: {best[1][utc]} is {best[0]:.0f} seconds off from {bjd} {best[1][bjd]}"+(
                ". Its UTC is the one at the barycentre: the light's way to the Earth is missing" if worst(None)[0] <= 1 else ""))
        else:
            out.append(f"{name}: {len(rows)} times agree within a second")
    return ("FOUND" if found else "OK" if any("agree" in x for x in out) else "NOT CHECKED"), out


# ---- the package ----

def unpack(package, into):
    """Unpack by hand, so that no entry can leave the folder. Returns what is wrong with the entries."""
    bad, seen = [], set()
    with zipfile.ZipFile(package) as z:
        need(sum(i.file_size for i in z.infolist()) < 4e9, "the ZIP unpacks to more than 4 GB")
        for i in z.infolist():
            name = i.filename
            mode = i.external_attr >> 16
            if name.startswith(("/", "\\")) or ".." in Path(name).parts or "\\" in name or stat.S_ISLNK(mode):
                bad.append(f"{name} leads out of the package")
                continue
            if i.is_dir():
                continue
            if name in seen:
                bad.append(f"{name} is in the ZIP twice")
            seen.add(name)
            if JUNK.search(name):
                bad.append(f"{name} is left over from building")
            path = into/name
            path.parent.mkdir(parents=True, exist_ok=True)
            with z.open(i) as a, path.open("wb") as b:
                shutil.copyfileobj(a, b)
    return bad


def package(bundle, copy, bad):
    sums, listed = copy/"SHA256SUMS.txt", {}
    if not sums.is_file():
        return "FOUND", bad+["the package has no SHA256SUMS.txt"]
    for line in sums.read_text(errors="replace").splitlines():
        m = re.match(r"([0-9a-f]{64})\s+\*?(?:\./)?(.+?)\s*$", line)
        if m:
            listed[m[2]] = m[1]
    files = delta.tree(copy)
    for name, want in listed.items():
        if name not in files:
            # A list cannot be inside the ZIP and hold its checksum. It may name the ZIP and be right about it outside.
            if name.endswith(".zip"):
                if (bundle/name).is_file() and delta.sha(bundle/name) != want:
                    bad.append(f"{name} does not match its checksum")
            else:
                bad.append(f"{name} has a checksum but is not in the package")
        elif delta.sha(files[name]) != want:
            bad.append(f"{name} does not match its checksum")
    bad += [f"{n} has no checksum" for n in sorted(set(files)-set(listed)) if n != "SHA256SUMS.txt"]
    # The upload may have its own list beside the ZIP, of the few files a visitor sees.
    if (bundle/sums.name).is_file() and (bundle/sums.name).read_bytes() != sums.read_bytes():
        files.pop(sums.name)
        for line in (bundle/sums.name).read_text(errors="replace").splitlines():
            m = re.match(r"([0-9a-f]{64})\s+\*?(?:\./)?(.+?)\s*$", line)
            if m and (not (bundle/m[2]).is_file() or delta.sha(bundle/m[2]) != m[1]):
                bad.append(f"beside the ZIP, {m[2]} does not match its checksum")
    for name, path in files.items():
        if not (bundle/name).is_file() or delta.sha(bundle/name) != delta.sha(path):
            bad.append(f"{name} is not the one in the folder")
    prints = {delta.sha(p) for p in [*copy.glob("*.pdf"), *bundle.glob("*.pdf")]}
    for p in copy.glob("signal_catalog_export.*"):
        for m in set(re.findall(r"pdf_sha256\"?\s*:\s*\"([0-9a-f]{64})", p.read_text(errors="replace"))):
            if m not in prints:
                bad.append(f"{p.name} names another PDF than the one here")
    return ("FOUND" if bad else "OK"), bad or [f"{len(files)} files, {len(listed)} checksums"]


def paper(bundle, copy):
    texs = [p for p in copy.glob("*.tex") if "\\begin{document}" in p.read_text(errors="replace")]
    pdfs = [p for p in copy.glob("*.pdf") if "evision" not in p.name] or [p for p in bundle.glob("*.pdf") if "evision" not in p.name]
    if len(texs) != 1 or len(pdfs) != 1:
        return "NOT CHECKED", [f"needs one .tex and one PDF, found {len(texs)} and {len(pdfs)}"], None
    printed = delta.words_of(pdfs[0])
    try:
        said, wide, undefined = delta.built(copy, texs[0].name)
    except ValueError as exc:
        return "FOUND", [str(exc)[:300]], pdfs[0]
    bad = list(undefined)
    if said != printed:
        n = next((i for i, (a, b) in enumerate(zip(said, printed)) if a != b), min(len(said), len(printed)))
        bad.append(f"the .tex does not build to the words of the PDF. First difference: here \"{said[max(0, n-20):n+40]}\", in the PDF \"{printed[max(0, n-20):n+40]}\"")
    if wide:
        bad.append(f"{wide} lines or boxes run out of their place")
    return ("FOUND" if bad else "OK"), bad or [f"{len(said)} letters and digits are the same"], pdfs[0]


def box(command, folder, *more, timeout=900):
    """Run in a box: no network, no home, only this folder can be written."""
    packages = site.getusersitepackages()
    binds = [x for d in ("/usr", "/lib", "/lib64", "/bin") for x in ("--ro-bind-try", d, d)]
    if Path(packages).is_dir():
        binds += ["--ro-bind", packages, "/packages", "--setenv", "PYTHONPATH", "/packages"]
    for a, b in more:
        binds += ["--ro-bind", str(a), b]
    return subprocess.run(["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp", "--setenv", "LC_ALL", "C.UTF-8", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
                           *binds, "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--bind", str(folder), "/bundle", "--chdir", "/bundle", *command], capture_output=True, text=True, errors="replace", timeout=timeout)


def last(done):
    lines = [x.strip() for x in (done.stderr if done.returncode else done.stdout).splitlines() if x.strip()] or [x.strip() for x in done.stdout.splitlines() if x.strip()]
    return lines[-1][:240] if lines else "it printed nothing"


def script(copy, run=box):
    some = sorted(copy.glob("reproduce_*.py"))
    if not some:
        return "NOT CHECKED", ["the package has no reproduce script"]
    out, state = [], "OK"
    for p in some:
        done = run(["/usr/bin/python3", "-B", p.name], copy)
        missing = re.search(r"No module named '([\w.]+)'", done.stderr)
        if done.returncode and missing:
            state = "NOT CHECKED" if state == "OK" else state
            out.append(f"{p.name} needs {missing[1]}, which is not installed here")
        elif done.returncode:
            state = "FOUND"
            out.append(f"{p.name} ends with {done.returncode}: {pp.ended_why(done.returncode, done.stderr.strip() or done.stdout)}")
        else:
            out.append(f"{p.name}: {last(done)}")
    return state, out


def store(copy, run=box, project=PROJECT):
    manifest, trials = copy/"triceratops_provenance_manifest.json", copy/"triceratops_store"
    if not manifest.is_file():
        return "NOT CHECKED", ["the package has no manifest of false-positive runs"]
    if not trials.is_dir():
        return "NOT CHECKED", ["the package has no store of raw trials"]
    if not (Path(project)/"scripts/v24/triceratops_verify_v24.py").is_file():
        return "NOT CHECKED", ["the project's verifier is not here"]
    done = run(["/usr/bin/python3", "-B", "/scripts/v24/triceratops_verify_v24.py", "--manifest", manifest.name, "--store-dir", trials.name, "--bundle-dir", ".", "--require-store", "--jacobian-gate", "enforce"], copy, (Path(project)/"scripts", "/scripts"))
    try:
        said = json.loads(done.stdout)
    except ValueError:
        return "NOT CHECKED", ["the verifier broke: "+last(done)]
    if any(f.get("code") == "RELEASE_GATE_EXTENSION_ERROR" for f in said["findings"]):
        return "NOT CHECKED", ["the verifier could not load its own parts"]
    if said.get("passed") and not said["findings"]:
        return "OK", [f"{said.get('n_verified_aggregates')} runs follow from their trials"]
    return "FOUND", [f"{f.get('code')}: {f.get('message')}"[:300] for f in said["findings"]] or ["the verifier did not pass it"]


def leaks(copy, pdf):
    """Keys and paths anywhere, words from the workshop only where a reader reads. A key itself is never printed."""
    bad = []
    for name, path in delta.tree(copy).items():
        data = path.read_bytes()
        for what, pattern in SECRET.items():
            m = pattern.search(data)
            if m:
                bad.append(f"{name} holds {what}"+(f": {m[0].decode(errors='replace')}" if "path" in what else ""))
    pages = {n: (copy/n).read_text(errors="replace") for n in ("README.md", "zenodo_metadata.json") if (copy/n).is_file()}
    if pdf:
        pages["the PDF"] = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, timeout=120).stdout.decode(errors="replace")
        pages["the PDF's properties"] = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, timeout=60).stdout.decode(errors="replace")
        for what, pattern in SECRET.items():
            if any(pattern.search(t.encode()) for n, t in pages.items() if "PDF" in n):
                bad.append(f"the PDF holds {what}")
    for name, text in pages.items():
        for m in list({m[0].lower(): m for m in INSIDE.finditer(text)}.values())[:6]:
            bad.append(f"{name} says \"{' '.join(text[max(0, m.start()-50):m.end()+30].split())}\"")
    return ("FOUND" if bad else "OK"), bad or ["nothing"]


def replay(bundle, run=box, project=PROJECT):
    bundle, out = Path(bundle).resolve(), {}
    zips = [p for p in bundle.glob("*.zip") if "evision" not in p.name]
    need(len(zips) == 1, f"needs exactly one ZIP, found {len(zips)}")
    with TemporaryDirectory() as tmp:
        copy = Path(tmp)/"copy"
        copy.mkdir()
        bad = unpack(zips[0], copy)
        inside = [p for p in copy.iterdir()]
        # Some packages hold one folder with everything in it.
        if len(inside) == 1 and inside[0].is_dir():
            copy = inside[0]
        out["package"] = package(bundle, copy, bad)
        state, said, pdf = paper(bundle, copy)
        out["paper"] = state, said
        out["timing"] = timing(copy)
        out["leaks"] = leaks(copy, pdf)
        # Last, because these may write into the copy.
        out["store"] = store(copy, run, project)
        out["script"] = script(copy, run)
    return dict(bundle=str(bundle), zip=hashlib.sha256(zips[0].read_bytes()).hexdigest(), checks=out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle", nargs="+")
    ap.add_argument("--json", action="store_true")
    args, worst = ap.parse_args(), 0
    for b in args.bundle:
        try:
            r = replay(b)
        except (ValueError, OSError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
            print(Path(b).name, "· HOLD", exc)
            worst = 2
            continue
        states = [s for s, _ in r["checks"].values()]
        worst = max(worst, 1 if "FOUND" in states else 0)
        if args.json:
            print(json.dumps(r, ensure_ascii=False))
            continue
        print(Path(b).name, "·", " · ".join(f"{k} {s}" for k, (s, _) in r["checks"].items()))
        for k, (s, said) in r["checks"].items():
            if s != "OK":
                for x in said[:12]:
                    print(f"  {k}: {x}")
                if len(said) > 12:
                    print(f"  {k}: and {len(said)-12} more")
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
