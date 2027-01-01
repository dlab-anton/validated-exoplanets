"""The raw files of a star are half a gigabyte, and all else in its record is fifteen megabytes. When a star is done they can go: data.json has the address, the size and the SHA-256 of each, so the very same files come back
when a step needs them.

  tools/raw RECORD --away     takes the raw files out
  tools/raw RECORD --back     brings them back, and checks each against its SHA-256
  tools/raw RECORD --rows WHOLE    the rows of some files are lost from data.json: fetches these files again, compares each with the SHA-256
                                   in WHOLE, another record of the same star that still has all rows, and puts the rows back"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import archives

BIG = 200_000    # bytes. Smaller files stay
MISSING = "raw files are missing"    # the words with which every step refuses to judge on a part of the light


def listed(record):
    p = Path(record)/"data.json"
    return [f for f in (json.loads(p.read_text()).get("files") if p.is_file() else None) or [] if f.get("sha256") and f.get("url") and f.get("name")]


def lacks(record):
    """The files that data.json names and that are not there, or not whole."""
    at = lambda f: Path(record)/"data"/f["name"]
    return [f for f in listed(record) if not at(f).is_file() or f.get("bytes") and at(f).stat().st_size != f["bytes"]]


def gap(record):
    """data.json says how many files were read. If it names fewer, their rows are lost: without the pixel files no other star can be
    excluded, and nobody would notice (31 December 2026, five stars of the Kepler project)."""
    p = Path(record)/"data.json"
    data = json.loads(p.read_text()) if p.is_file() else {}
    kept = sum(not f.get("error") for f in data.get("files") or [])
    said = [re.match(r"(\d+) of \d+ files\b", c.get("why") or "") for c in data.get("checks") or [] if c.get("what") == "files"]
    said = max((int(m[1]) for m in said if m), default=0)
    return f"{MISSING}: data.json names {kept} of the {said} files that were read" if kept < said else ""


def rows_back(record, whole, ask=None, sleep=time.sleep):
    """Puts the lost rows back into data.json. Each file is fetched again, and its checksum has to be the one in the whole record of the same light. Returns the names."""
    record, whole = Path(record), Path(whole)
    need(record.name != "record", f"{record} belongs to a published planet, and its files stay as they are")
    need(gap(record), f"no row is lost in {record}")
    need(not gap(whole), f"{whole}: {gap(whole)}")
    need(all((p/"star.txt").is_file() for p in (record, whole)) and (record/"star.txt").read_text().strip() == (whole/"star.txt").read_text().strip(), "two different stars")
    before = (record/"data.json").read_bytes()
    data, other = json.loads(before), json.loads((whole/"data.json").read_text())
    have, there = ({f["name"]: f for f in d["files"] if f.get("name")} for d in (data, other))
    unlike = [n for n, f in have.items() if f.get("sha256") != (there.get(n) or {}).get("sha256")]
    need(not unlike, f"{whole} rests on other light: {', '.join(unlike[:3])}")
    lost = [n for n in there if n not in have]
    data["files"] = [have.get(n, f) for n, f in there.items()]
    with tempfile.TemporaryDirectory(dir=record) as tmp:
        new = Path(tmp)
        (new/"data.json").write_text(json.dumps(data, indent=1, ensure_ascii=False)+"\n")
        need(not gap(new), gap(new))
        need({f["name"] for f in listed(new)} >= set(lost), "a lost file has no address or no checksum")
        wrong = back(new, ask or load, sleep, only=lost)
        need(not wrong, "; ".join(wrong[:3]))
        need((record/"data.json").read_bytes() == before, "data.json was written by another program meanwhile")
        (record/"data").mkdir(exist_ok=True)
        for n in lost:
            (new/"data"/n).replace(record/"data"/n)
        (new/"data.json").replace(record/"data.json")
    return lost


def away(record):
    """Takes out what can come back. Returns the bytes that this frees."""
    freed = 0
    for f in listed(record):
        p = Path(record)/"data"/f["name"]
        if p.is_file() and f.get("bytes") == p.stat().st_size and p.stat().st_size > BIG:
            freed += p.stat().st_size
            p.unlink()
    return freed


def load(url):
    return archives.load(url, 300)


def back(record, ask=load, sleep=time.sleep, only=None):
    """Brings the files back. Each has to be the one that was measured. only: the names that a step needs, when it does not need all."""
    def one(f):
        urls = archives.file_urls(f.get("uri"), f["url"])
        for turn in range(4):
            try:
                body = ask(urls[turn % len(urls)])
                if hashlib.sha256(body).hexdigest() != f["sha256"]:
                    if turn == 0 and len(urls) == 2 and urls[0].startswith(archives.PUBLIC):
                        continue
                    return f"{f['name']} is another file than the one that was measured"
                p = Path(record)/"data"/f["name"]
                p.parent.mkdir(exist_ok=True)
                part = p.with_name(f"{p.name}.{os.getpid()}.{threading.get_ident()}.part")
                part.write_bytes(body)
                part.replace(p)
                return None
            except (OSError, ValueError) as exc:
                why = f"{f['name']}: {type(exc).__name__}: {str(exc)[:100]}"
                sleep(5*2**turn)
        return why
    with ThreadPoolExecutor(6) as pool:
        wrong = [w for w in pool.map(one, [f for f in lacks(record) if only is None or f["name"] in only]) if w]
    if only is not None:
        return wrong
    # Also ensure Gaia DR4 epoch astrometry file is present (or fetched with checksum check) when needed by orbits.py
    rec = Path(record)
    has_dr4 = list(rec.glob("**/gaia_dr4_epoch_astrometry*.fits*"))
    if not has_dr4:
        how = json.loads((rec/"how.json").read_text()) if (rec/"how.json").is_file() else {}
        want_sha = how.get("gaia_dr4_epoch_sha256")
        used_orbits = bool(want_sha) or any("passages of Gaia DR4" in p.read_text(errors="ignore") for p in rec.glob("fpp_*.json"))
        if used_orbits:
            who = json.loads((rec/"identity.json").read_text()) if (rec/"identity.json").is_file() else {}
            dr4_id = who.get("gaia_dr4_source_id")
            if dr4_id:
                try:
                    import orbits
                    dst = rec/"gaia_dr4_epoch_astrometry.fits"
                    orbits.fetch(str(dr4_id), dst)
                    if want_sha and hashlib.sha256(dst.read_bytes()).hexdigest() != want_sha:
                        dst.unlink(missing_ok=True)
                        wrong.append("gaia_dr4_epoch_astrometry.fits checksum does not match how.json")
                except (OSError, ValueError) as exc:
                    wrong.append(f"gaia_dr4_epoch_astrometry.fits: {type(exc).__name__}: {str(exc)[:100]}")
    return wrong


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("--away", action="store_true")
    ap.add_argument("--back", action="store_true")
    ap.add_argument("--rows", type=Path, metavar="WHOLE")
    a = ap.parse_args()
    try:
        need(a.away+a.back+bool(a.rows) == 1, "one of --away, --back and --rows")
        if a.rows:
            print("\n".join(rows_back(a.record, a.rows)), "the rows are back, each file has the checksum of the whole record", sep="\n")
            return 0
        if a.away:
            print(f"{away(a.record)/1e6:.0f} MB taken out")
            return 0
        wrong = back(a.record)
        print("\n".join(wrong) or "all files are there")
        return int(bool(wrong))
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
