"""Has somebody listed this star or this signal already? Looked up inside the files, not only in titles.

The search of an archive reads titles and summaries. A candidate list keeps its stars in an attached table, so
a search for the star finds nothing. This keeps the text and the tables of every recent record about transiting
planets and looks for the star in them, and for the period beside it.

  collect            fetch what is new on Zenodo. Takes hours the first time and minutes later
  check BUNDLE ...   SAME SIGNAL   the star with the same period, or half or twice of it
                     SAME STAR     the star, with another period or none
                     Each says whether the paper mentions that work. Not mentioned and the same signal fails

A listing is no validation, and a missing mention is no proof of anything but that. Read the row before you act.
No model takes part.
"""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import datetime
import gzip
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
import urllib.parse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
import answer
from core import need
import cited
import facts

KEPT = HERE.parents[1]/".local/listed"
API = "https://zenodo.org/api/records"
ASKED = ("TESS AND transiting", "TESS AND planet AND candidate", "TESS AND exoplanet", "TESS AND TIC", "TESS AND TOI", '"planet candidates"', '"transiting planet"', "Kepler AND KOI", "K2 AND EPIC", '"Gaia DR4" AND exoplanet', '"Gaia DR4" AND TESS')
PAGE = 10    # it cuts longer answers off
SINCE, FILE, RECORD, FILES = "2025-06-01", 6_000_000, 14_000_000, 6
READ = (".csv", ".tsv", ".txt", ".md", ".tex", ".json", ".dat", ".mrt")
ABOUT = re.compile(r"(?i)planet|transit|TESS|\bTOI\b|\bTIC\b|Kepler|\bK2\b|companion|light ?curve")
NAMES = re.compile(r"(?<![A-Za-z])(TIC|KIC|EPIC|TOI|KOI)(?:\\,|[-~\s_{}$])*0*([0-9]{2,})")
PAUSE = 1.1    # the archive allows 60 requests a minute


def ask(url, fetch):
    """The archive cuts long answers off now and then, and says no when it is asked too fast."""
    for wait in (0, 10, 60):
        time.sleep(wait)
        try:
            return fetch(url)
        except (OSError, ValueError, ArithmeticError) as exc:
            last = exc
    raise OSError(str(last))


def loud(*words):
    print(*words, flush=True)


def found(fetch, since, say=loud):
    """Every record the questions find, newest first."""
    out = {}
    for q in ASKED:
        for page in range(1, 300):
            url = API+"?"+urllib.parse.urlencode(dict(q=f"({q}) AND created:[{since} TO *]", size=PAGE, page=page, sort="newest"))
            hits = json.loads(ask(url, fetch))["hits"]
            time.sleep(PAUSE)
            for h in hits["hits"]:
                out[h["id"]] = h
            out_of = hits["total"]
            if len(hits["hits"]) < PAGE or page*PAGE >= hits["total"]:
                break
        if say:
            say(len(out), "records after", q, "with", out_of)
    return out


def text_of(name, raw, read):
    if name.lower().endswith(".pdf"):
        return read(raw).decode(errors="replace")
    if name.lower().endswith(".gz"):
        raw = gzip.decompress(raw)[:FILE*3]
    return raw.decode(errors="replace")


TABLE = re.compile(r"(?i)candidat|catalog|table|list|target|planet|toi|summary|results|ephemer|validat")


def wanted(record):
    """What to read of a record. Lists first, a paper once, and nothing that is only the working files of one star."""
    files = [f for f in record.get("files") or [] if f["size"] <= FILE]
    kind = lambda f: f["key"].lower().removesuffix(".gz")
    one = NAMES.search(record["metadata"]["title"]) and not re.search(r"(?i)\b(?:candidates|catalog|catalogue|survey|search of|hosts)\b", record["metadata"]["title"])
    papers = sorted((f for f in files if kind(f).endswith(".pdf")), key=lambda f: -f["size"])[:1]
    tables = sorted((f for f in files if kind(f).endswith(READ) and not re.search(r"(?i)sha256|checksum|license|requirements", f["key"])), key=lambda f: (not TABLE.search(f["key"]), not kind(f).endswith((".csv", ".tsv", ".mrt", ".dat")), -f["size"]))
    out, room = [], RECORD
    # A record about one star names it in its title, and its paper says the period.
    for f in papers+([] if one else tables[:FILES]):
        if f["size"] <= room:
            out.append(f)
            room -= f["size"]
    return out


def collect(fetch=cited.get, read=cited.text_of, since=SINCE, say=loud, workers=4):
    KEPT.mkdir(parents=True, exist_ok=True)
    index = json.loads((KEPT/"index.json").read_text()) if (KEPT/"index.json").is_file() else {}
    todo = [h for h in found(fetch, since, say).values() if str(h["id"]) not in index and ABOUT.search(h["metadata"]["title"]+" "+(h["metadata"].get("description") or "")[:3000])]
    say(len(todo), "new records to read")
    lock, last = threading.Lock(), [0.0]

    def slowly(url):
        with lock:    # all workers together stay below the limit of the archive
            time.sleep(max(0, last[0]+PAUSE-time.monotonic()))
            last[0] = time.monotonic()
        return ask(url, fetch)

    def one(h):
        m, parts, got = h["metadata"], [], set()
        for f in wanted(h):
            try:
                parts.append(f"--- {f['key']} ---\n"+text_of(f["key"], slowly(f["links"]["self"]), read))
                got.add(f["key"])
            except (OSError, EOFError, subprocess.SubprocessError):
                continue
        with gzip.open(KEPT/f"{h['id']}.txt.gz", "wt") as out:
            out.write(m["title"]+"\n"+re.sub(r"<[^>]+>", " ", m.get("description") or "")+"\n"+"\n".join(parts))
        left = [f["key"] for f in h.get("files") or [] if f["key"] not in got and f["key"].lower().removesuffix(".gz").endswith((*READ, ".pdf", ".zip", ".tar", ".tgz", ".fits", ".parquet", ".xlsx"))]
        return str(h["id"]), dict(title=m["title"], who=[c["name"] for c in m.get("creators", [])][:6], day=h["created"][:10], kind=m["resource_type"]["type"], doi=m.get("doi") or h.get("doi"), files=len(parts), unread=left[:20])
    with ThreadPoolExecutor(workers) as pool:
        for n, (key, about) in enumerate(pool.map(one, todo), 1):
            index[key] = about
            if n % 10 == 0 or n == len(todo):
                (KEPT/"index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False))
                say(n, "of", len(todo)) if n % 50 == 0 else None
    (KEPT/"index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False))
    (KEPT/"day.txt").write_text(datetime.date.today().isoformat())
    return index


# ---- the star and its signals ----



def star(tex):
    """The names of the target: from the title, else the first one named, else the one named most."""
    title = " ".join(re.findall(r"pdftitle=\{([^{}]*)\}|\\title\{((?:[^{}]|\{[^{}]*\})*)\}", tex)[0]) if re.search(r"pdftitle=\{|\\title\{", tex) else ""
    body, said, out = tex.split("\\begin{document}")[-1], collections.Counter(), {}
    for kind, n in NAMES.findall(tex):
        said[kind, n] += 1
    for kind in ("TIC", "KIC", "EPIC", "TOI", "KOI"):
        named = [n for k, n in NAMES.findall(title) if k == kind]
        first = [n for k, n in NAMES.findall(body) if k == kind]
        most = [n for (k, n), c in said.most_common() if k == kind and c > 2]
        # A neighbour or a benchmark is also named. The target is named first and more than once.
        pick = named[0] if named else first[0] if first and said[kind, first[0]] > 2 else most[0] if most and kind != "TIC" else None
        if pick:
            out[kind] = pick
    return out


def periods(tex):
    """Orbital periods as the abstract and the text state them."""
    # Only with its days behind it. A probability is written with a P as well.
    after = r"(?:\^\{[^{}]*\}_\{[^{}]*\}|\s*\\pm\s*[0-9.]+)?\s*\$?(?:\\[,;! ]|~|\s)*(?:\\mathrm\{)?\s*(?:d|days?)(?![A-Za-z])"
    out = {float(x) for x in re.findall(r"P(?:_\{?\\?(?:mathrm\{)?[a-zA-Z0-9,]*\}?\}?)?\s*(?:=|\\approx)\s*([0-9]+\.[0-9]{3,})(?![0-9])"+after, tex)}
    return sorted(p for p in out if .2 < p < 2000)


def where(names, text):
    """Each place that names the star, with its row or the words around it."""
    ways = []
    for kind, n in names.items():
        if len(n) >= 7:
            ways.append(rf"(?<![0-9.]){n}(?![0-9])")
        else:
            ways.append(rf"(?<![A-Za-z]){kind}(?:[-~\s_]|\\,)*0*{n}(?![0-9])"+(rf"|(?<![A-Za-z0-9])K0*{n}(?:\.[0-9]{{2}})?(?![0-9])" if kind == "KOI" else ""))
    for m in re.finditer("|".join(ways), text) if ways else ():
        a, b = text.rfind("\n", 0, m.start())+1, text.find("\n", m.end())
        row = text[a:b if b > 0 else len(text)]
        # A table that lost its lines in a PDF has one cell per line, so the period stands a few lines on.
        yield row if len(row) > 60 else text[max(0, m.start()-60):m.end()+260]


def same(row, orbit):
    """Half and twice the period are the same dips, counted differently."""
    for x in re.findall(r"(?<![0-9.])[0-9]+\.[0-9]{3,}(?![0-9])", row):
        for p in orbit:
            for times in (1, 2, .5):
                room = max(6e-4*p*times, .6*10**-len(x.split(".")[1]))
                if abs(float(x)-p*times) < room and room < .01*p*times:
                    return x, p, times
    return None


OFFICIAL = re.compile(r"(?<![0-9.])[0-9]{2,5}\.0[1-9](?![0-9])|(?<![A-Za-z0-9])K0[0-9]{4}\.0[0-9]")


def copied(text):
    """A record with this many official candidate numbers goes through the official list. It announces none of them."""
    return len(set(OFFICIAL.findall(text))) > 700


def check(tex, known, texts, own=(), bib=""):
    names, orbit, rows = star(tex), periods(tex), []
    need(names, "this paper does not name its star by a catalogue number")
    for key, about in known.items():
        try:
            text = texts(key)
        except (OSError, ValueError, KeyError) as exc:
            answer.UNKNOWN(f"cached text {key}: {exc}").require()
        if not isinstance(text, str) or not text.strip():
            answer.UNKNOWN(f"missing cached text {key}").require()
        rows_, hit = list(where(names, text)), None
        if not rows_:
            continue
        hit = next(((r, s) for r in rows_ for s in [same(r, orbit)] if s), None)
        family = [facts.cited.plain(w.split(",")[0]) for w in about["who"]]
        if own and set(family) & {facts.cited.plain(o) for o in own}:
            continue
        flat = facts.cited.plain(tex)
        number = re.search(r"([0-9]{6,})$", about.get("doi") or "")
        # Cited by its key, which names the author and the year, or by an entry of the list with this DOI.
        cites = {k.strip() for m in facts.cited.CITE.finditer(tex) for k in m[2].split(",")}
        entries = {k: e for k, e in facts.cited.entries(bib).items() if k in cites} if bib else {}
        said = bool(number and (number[1] in tex or any(number[1] in str(e.get("doi")) for e in entries.values()))) or any(len(f) > 3 and re.search(rf"\b{re.escape(f.split()[-1])}\b", flat) for f in family[:2])
        said = said or any(facts.cited.plain(str(e.get("author")).split(" and ")[0].split(",")[0].strip("{} ")) == family[0] and str(e.get("year")) == about["day"][:4] for e in entries.values() if family)
        row = " ".join((hit[0] if hit else rows_[0]).split())
        if hit and not said and copied(text):
            rows.append(dict(record=key, state="LIST", mentioned=True, period=hit[1][0], times=hit[1][2], row=row[:300], **about))
            continue
        rows.append(dict(record=key, state="SAME SIGNAL" if hit else "SAME STAR", mentioned=said, period=hit and hit[1][0], times=hit and hit[1][2], row=row[:300], **about))
    return sorted(rows, key=lambda r: (r["state"], r["mentioned"], r["day"])), names, orbit


def authors(tex):
    return [n.split()[-1] for x in re.findall(r"pdfauthor=\{([^{}]+)\}|\\author(?:\[[^\]]*\])?\{([^{}\\]+)", tex) for n in re.split(r",|;| and ", x[0] or x[1]) if n.split()]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("command", choices=("collect", "check"))
    ap.add_argument("bundle", nargs="*")
    ap.add_argument("--json", action="store_true")
    args, bad = ap.parse_intermixed_args(), 0
    if args.command == "collect":
        print(len(collect()), "records kept in", KEPT)
        return 0
    try:
        need((KEPT/"index.json").is_file(), "nothing collected yet. Run tools/listed collect")
        index = json.loads((KEPT/"index.json").read_text())
        age = (datetime.date.today()-datetime.date.fromisoformat((KEPT/"day.txt").read_text())).days if (KEPT/"day.txt").is_file() else 999
        read, kept = {}, {}

        def texts(key):
            if key not in kept:
                with gzip.open(KEPT/f"{key}.txt.gz", "rt") as f:
                    kept[key] = f.read()
            return kept[key]
        for b in args.bundle:
            tex, = Path(b).glob("*.tex")
            tex, bib = tex.read_text(errors="replace"), (Path(b)/"references.bib").read_text(errors="replace") if (Path(b)/"references.bib").is_file() else ""
            rows, names, orbit = check(tex, index, texts, authors(tex), bib)
            fresh = [r for r in rows if r["state"] == "SAME SIGNAL" and not r["mentioned"]]
            bad = max(bad, int(bool(fresh)))
            if args.json:
                print(json.dumps(dict(bundle=b, star=names, periods=orbit, found=rows)))
                continue
            print(Path(b).name, "·", ", ".join(f"{k} {v}" for k, v in names.items()), "·", len(rows), "records name the star ·", len(fresh), "with this signal are not mentioned ·", sum(r["state"] == "LIST" for r in rows), "copies of the official list")
            for r in rows:
                if r["state"] == "LIST":
                    continue
                print(f"  {r['state']}{'' if r['mentioned'] else ' NOT MENTIONED'} · {r['day']} {'; '.join(r['who'][:2])} · {r['doi']} · {r['title'][:90]}\n      {r['row'][:200]}")
        print(f"{len(index)} records, collected {age} days ago"+(". Collect again before a release" if age > 2 else ""))
        return max(bad, 2 if age > 30 else 0)
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
