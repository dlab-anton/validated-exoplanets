"""What may never stand in a public folder, and a look whether it does. One list for the findings, the packages and the clean copy of the program.

  python3 leaks.py FOLDER              every line where something private stands. Exit 1 if there is one
  python3 leaks.py FOLDER --known      the same lines, as entries for leaks_known.json. Only for somebody who has read each of them

keys       what looks like a key or a token of a known service, a line that sets one, and the names under which this project keeps its own
mail       an address of e-mail that is not made for the public (noreply, example.org)
paths      a home folder
machine    the name of this computer or of this account, and any address of a server on the internet
names      the name of the person, except in the places that are meant for it (the caller names them)
A file is read as bytes, and what is packed (gz, zip) is opened first.
Some lines of our own programs look like a leak and are none: the patterns of this file, or a made-up address in a test. No pattern is loosened for them. leaks_known.json names each by its file AND the checksum of that very line, so the
same words in another file, or the same line with one more letter, are found again.
This list can only find what it knows. So the public folders are made from a list of what MAY go out, and this look comes second.
"""
import gzip
import hashlib
import io
import ipaddress
import json
import math
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import zipfile
import zlib

KEYS = ((r"gh[pousr]_[A-Za-z0-9]{20,}", "a token of GitHub"), (r"github_pat_[A-Za-z0-9_]{20,}", "a token of GitHub"), (r"\bsk-[A-Za-z0-9_-]{20,}", "a key of a model service"), (r"\bAKIA[0-9A-Z]{16}\b", "a key of AWS"), (r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----", "a private key"),
        (r"\bAIza[0-9A-Za-z_-]{35}\b", "a key of Google"), (r"\bxox[abpr]-[0-9A-Za-z-]{10,}", "a token of Slack"), (r"Bearer +[A-Za-z0-9._~+/-]{24,}", "a token in a header"), (r"(?i:\b[A-Z][A-Z0-9_]*(?:_TOKEN|_API_KEY|_SECRET|_PASSWORD)['\"]? *[=:] *['\"]?[A-Za-z0-9_\-./+]{16,})", "a line that sets a key"))
MAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|org|net|edu|gov|int|info|io|ai|app|dev|science|space|cloud|tech|email|xyz|[a-z]{2})\b(?!\()", re.I)    # y@np.linalg.solve( is a product of matrices
MADE_FOR_ALL = re.compile(r"(?i)(?:^noreply@|@users\.noreply\.github\.com$|@example\.(?:org|com|net)$|^git@github\.com$)")
HOMES = re.compile(r"(?i)/(?:home|users)/|(?<!\w)[A-Z]:\\+Users\\")
OWN_WORDS = re.compile(r"(?i:HCLOUD_TOKEN|GEMINI_API_KEY|ZENODO_TOKEN|antigravity)")    # from the scripts of 2026
INTERNAL_HOSTS = re.compile(r"(?i:\b(?:autolab-(?:w\d+|bulk|worker\d*|dev\d*|prod\d*|stage\d*)|wbulk)\b)")    # internal worker/server hostnames
SERVERS = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
KNOWN = Path(__file__).with_name("leaks_known.json")
PACKED = 200_000_000    # bytes: more than GitHub takes in one file (100 MB), so nothing public can hide behind it
COMMON = {"root", "user", "ubuntu", "runner", "localhost", "stranger", "sandbox", "gaia", "tess", "kepler", "star", "stars", "planet", "planets", "data", "work", "home", "main", "test", "light", "earth", "python", "zenodo", "orbit", "astro", "code", "fast", "admin", "local", "linux", "server", "desktop", "laptop", "record", "transit", "public", "science", "batch", "files", "check", "paper", "prior", "ready", "setup", "tools", "model", "notes", "plain", "rules", "table", "tests", "twice"}


def of_this_computer():
    """The account and the name of the computer, where they are telling enough to look for."""
    return [w for w in dict.fromkeys((Path.home().name, socket.gethostname().split(".")[0])) if len(w) > 3 and w.lower() not in COMMON]


_KEYS = tuple((re.compile(form), what) for form, what in KEYS)
_DOTS = re.compile(r"\.\d{1,3}\.")
_EXACT = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "sk-", "AKIA", "PRIVATE KEY-----", "AIza", "xox", "Bearer ")
_LOW = ("_token", "_api_key", "_secret", "_password", "@", "/home/", "/users/", "\\users\\", "hcloud_token", "gemini_api_key", "zenodo_token", "antigravity", "autolab-", "wbulk")


def _machine_rx(machine):
    return [(w, re.compile(rf"(?<![a-z0-9]){re.escape(w.lower())}(?![a-z0-9])")) for w in machine]


def _maybe_pattern(text, low):
    return any(k in text for k in _EXACT) or any(k in low for k in _LOW) or _DOTS.search(text) is not None


def in_line(line, names=(), machine=(), _mrx=None):
    """[what is private in it]"""
    found = [what for rx, what in _KEYS if rx.search(line)]
    found += [f"an address of e-mail: {m[0]}" for m in MAIL.finditer(line) if not MADE_FOR_ALL.search(m[0])] if "@" in line else []
    found += [f"a home folder: {line[m.start():m.start()+24]}" for m in HOMES.finditer(line)]
    found += [f"a word of our own: {m[0]}" for m in OWN_WORDS.finditer(line)]
    found += [f"an internal server name: {m[0]}" for m in INTERNAL_HOSTS.finditer(line)]
    if _DOTS.search(line) is not None:
        for m in SERVERS.finditer(line):
            try:
                if ipaddress.ip_address(m[0]).is_global:
                    found.append(f"the address of a server: {m[0]}")
            except ValueError:
                pass
    if names or machine:
        low = line.lower()
        mrx = _machine_rx(machine) if _mrx is None else _mrx
        found += [f"a name of this computer: {w}" for w, rx in mrx if rx.search(low)]
        found += [f"the name {w}" for w in names if w.lower() in low]
    return found


ANY = re.compile("|".join([*(f"(?:{f})" for f, _ in KEYS), r"@", r"/[Hh][Oo][Mm][Ee]/", r"/[Uu][Ss][Ee][Rr][Ss]/", r"\\[Uu][Ss][Ee][Rr][Ss]\\", OWN_WORDS.pattern, INTERNAL_HOSTS.pattern, SERVERS.pattern]))


def mark(line):
    return hashlib.sha256(line.strip().encode()).hexdigest()[:32]


def known(cache={}):
    """{end of the path: {checksum of a line}}: lines that somebody has read and given a non-empty string reason for in leaks_known.json."""
    if not cache:
        book = {}
        if KNOWN.is_file():
            raw = json.loads(KNOWN.read_text()).get("lines")
            if not isinstance(raw, dict):
                raise ValueError("leaks_known.json: 'lines' must be a dict mapping file -> {hash: reason}")
            for k, v in raw.items():
                if not isinstance(v, dict):
                    raise ValueError(f"leaks_known.json: entry for {k!r} must be a dict of {{hash: reason}}")
                hashes = set()
                for h, why in v.items():
                    if not isinstance(why, str) or not why.strip():
                        raise ValueError(f"leaks_known.json: entry {k!r} / {h!r} must have a non-empty string reason")
                    hashes.add(h)
                book[k] = hashes
        cache["book"] = book
    return cache["book"]


def in_text(text, names=(), machine=None, path=""):
    """[(line, what is private in it)]"""
    machine = of_this_computer() if machine is None else machine
    needles = tuple(w.lower() for w in (*names, *machine))
    low = text.lower()
    has_any = _maybe_pattern(text, low)
    has_word = bool(needles) and any(w in low for w in needles)
    multi = [w for w in names if " " in w]
    flat = " ".join(low.split()) if multi and not has_word else ""
    if not has_any and not has_word and not (flat and any(w.lower() in flat for w in multi)):    # nearly always
        return []
    read = next((v for k, v in known().items() if path == k or path.endswith("/"+k)), ())
    mrx = _machine_rx(machine) if has_word else ()
    names_l = [(w, w.lower()) for w in names] if has_word else ()
    out = []
    for line in text.splitlines():
        ll = line.lower()
        if has_any and _maybe_pattern(line, ll):
            hits = in_line(line, names if has_word else (), machine if has_word else (), mrx)
        elif has_word:
            hits = [f"a name of this computer: {w}" for w, rx in mrx if rx.search(ll)]+[f"the name {w}" for w, wl in names_l if wl in ll]
        else:
            continue
        if hits and mark(line) not in read:
            out.extend((line, x) for x in hits)
    if multi:
        flat = flat or " ".join(low.split())
        for w in multi:
            if w.lower() in flat and not any(x == f"the name {w}" for _, x in out):
                out.append((w, f"the name {w}"))
    return out


def gz_headers(data):
    """Any FEXTRA, FNAME or FCOMMENT text stored in any member of a gzip stream (RFC 1952)."""
    parts, raw = [], data
    while len(raw) >= 10 and raw[:2] == b"\x1f\x8b":
        flg, pos = raw[3], 10
        if flg & 4 and pos+2 <= len(raw):
            xlen = int.from_bytes(raw[pos:pos+2], "little")
            pos += 2
            parts.append(raw[pos:pos+xlen])
            pos += xlen
        for bit in (8, 16):    # FNAME, FCOMMENT
            if flg & bit and pos < len(raw):
                end = raw.find(b"\x00", pos)
                if end < 0:
                    pos = len(raw)
                    break
                parts.append(raw[pos:end])
                pos = end+1
        try:
            d = zlib.decompressobj(16+zlib.MAX_WBITS)
            d.decompress(raw, PACKED)
            raw = d.unused_data
        except zlib.error:
            break
    return b"\n".join(p for p in parts if p)


def _pdf_text(data):
    if not shutil.which("pdftotext"):
        return b""
    try:
        got = subprocess.run(["pdftotext", "-", "-"], input=data, capture_output=True, timeout=15)
        return got.stdout if got.returncode == 0 else b""
    except (OSError, subprocess.TimeoutExpired):
        return b""


def _fits_text(data):
    """What is text in a FITS file: every header and every column of characters (FITS standard 4.0, sections 3.1 and 7.3). Columns of numbers are left out, because their bytes can look like an address. None if the file cannot be followed to its end; then all of it is read as text."""
    parts, pos = [], 0
    try:
        while pos < len(data):
            card, start = {}, pos
            while True:
                block = data[pos:pos+2880]
                if len(block) < 2880:
                    return None
                pos += 2880
                lines = [block[i:i+80] for i in range(0, 2880, 80)]
                for c in lines:
                    if c[8:10] == b"= ":
                        card.setdefault(c[:8].decode("ascii").strip(), c[10:].decode("ascii").split("/")[0].strip().strip("'").strip())
                if any(c.rstrip() == b"END" for c in lines):
                    break
            if not start and card.get("SIMPLE") != "T":
                return None
            parts += [data[i:i+80] for i in range(start, pos, 80)]
            axes = [int(card[f"NAXIS{i+1}"]) for i in range(int(card["NAXIS"]))]
            size = abs(int(card["BITPIX"]))//8*int(card.get("GCOUNT", 1))*(int(card.get("PCOUNT", 0))+math.prod(axes)) if axes else 0
            body = data[pos:pos+size]
            if len(body) < size:
                return None
            if card.get("XTENSION") == "BINTABLE":
                at, wide = 0, {"L": 1, "B": 1, "A": 1, "I": 2, "J": 4, "K": 8, "E": 4, "D": 8, "C": 8, "M": 16, "P": 8, "Q": 16}
                for i in range(int(card["TFIELDS"])):
                    n, kind, heap = re.match(r"(\d*)([LXBIJKAEDCMPQ])(A?)", card[f"TFORM{i+1}"]).groups()
                    n = int(n or 1)
                    w = (n+7)//8 if kind == "X" else n*wide[kind]
                    if kind == "A":
                        parts += [body[r*axes[0]+at:r*axes[0]+at+w] for r in range(axes[1])]
                    if kind in "PQ" and heap:    # words of changing length lie behind the rows
                        parts.append(body[axes[0]*axes[1]:])
                    at += w
                if at != axes[0]:
                    return None
            elif card.get("XTENSION") == "TABLE":
                parts.append(body)
            pos += (size+2879)//2880*2880
    except (KeyError, ValueError, AttributeError, UnicodeDecodeError):
        return None
    return b"\n".join(parts)


def unpacked(name, data):
    """Generator of (name, bytes): the file, and what is packed in it."""
    low = name.lower()
    if low.endswith(".gz"):
        head = gz_headers(data)
        if head:
            yield (name, head)
        with gzip.open(io.BytesIO(data)) as f:
            yield from unpacked(name[:-3], f.read(PACKED)) if low.endswith((".fits.gz", ".fit.gz")) else [(name, f.read(PACKED))]
    elif low.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            meta = b"\n".join(x for x in (b" ".join(n.encode() for n in z.namelist()), z.comment, *(i.comment for i in z.infolist() if i.comment)) if x)
            yield (name, meta)
            for i in z.infolist():
                if not i.is_dir():
                    with z.open(i) as fh:
                        chunk = fh.read(PACKED)
                    yield from unpacked(f"{name}/{i.filename}", chunk)
    elif low.endswith((".fits", ".fit")):
        text = _fits_text(data)
        yield (name, data if text is None else text)
    elif low.endswith(".pdf"):
        yield (name, re.sub(rb"stream\r?\n.*?endstream", b"", data, flags=re.S))    # the packed streams are noise that can look like an address; their text comes unpacked below
        text = _pdf_text(data)
        if text:
            yield (name, text)
    else:
        yield (name, data)


def _zip_junk(path, data):
    if not path.lower().endswith(".zip"):
        return []
    out = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n in z.namelist():
            parts = Path(n).parts
            if "__pycache__" in parts or n.endswith(".pyc") or Path(n).name == ".DS_Store":
                out.append((f"{path}/{n}", n, "bytecode or cache file in archive"))
    return out


def look(folder, names=(), meant_for=lambda path: False, only=None):
    """[(file, what)] of a whole folder. names: those of the person; meant_for(path) says where they may stand. only: a set of paths, if not all."""
    return [(path, x) for path, _, x in lines_of(folder, names, meant_for, only)]


def lines_of(folder, names=(), meant_for=lambda path: False, only=None):
    folder, out, machine = Path(folder), [], of_this_computer()
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or ".git" in p.relative_to(folder).parts or "__pycache__" in p.parts:
            continue
        path = str(p.relative_to(folder))
        if only is not None and path not in only:
            continue
        who = names if not meant_for(path) else ()
        out += [(path, line, x) for line, x in in_text(path, who, machine)]
        raw = p.read_bytes()
        if p.name == "image_rights.csv" or p.parent.name in ("image_curves", "contrast_curves"):
            out.append((path, "", "private image table or curve"))
        if p.name == "README.md":
            import image_rights
            record = p.parent/"record"
            out += [(path, "", why) for why in image_rights.page_errors(
                raw.decode(errors="replace"), record if record.is_dir() else None)]
        out += _zip_junk(path, raw)
        for name, data in unpacked(path, raw):
            out += [(name, line, x) for line, x in in_text(data.decode("utf-8", "replace"), who, machine, name)]
    return out


if __name__ == "__main__":
    bad = lines_of(sys.argv[1])
    if sys.argv[2:] == ["--known"]:
        book = {}
        for where, line, _ in bad:
            book.setdefault(where, {})[mark(line)] = "REASON"
        print(json.dumps({k: dict(sorted(v.items())) for k, v in sorted(book.items())}, indent=1))
        raise SystemExit(0)
    for where, line, what in bad[:60]:
        print(f"  {where}: {what} · {line.strip()[:110]}")
    print(f"{len(bad)} private things" if bad else "nothing private found")
    raise SystemExit(int(bool(bad)))
