"""Read one entry of a digest-pinned deposit. No network or archive extraction to disk."""
import contextlib
import csv
from functools import lru_cache
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import subprocess
import tarfile
from typing import NamedTuple
from urllib.parse import quote
import zipfile
import zlib

import code_files

MAX_BYTES = 50_000_000
MAX_ENTRY = 6000
MAX_PASSAGE = 24000
SOURCE = "zenodo_files"
TABLES = {".csv", ".tsv", ".psv", ".ecsv"}
OBJECTS = {".json", ".jsonl", ".ndjson"}


def safe(path):
    return all(p not in ("", ".", "..") and not re.search(r"[:\\\x00-\x1f\x7f]", p)
               for p in path.split("/"))


class Pin(NamedTuple):
    part: str
    digest: str

    @property
    def url(self):
        record, name = self.part.split("/", 1)
        return f"https://zenodo.org/records/{record}/files/{quote(name, safe='')}?download=1"

    @property
    def parts(self):
        return ("zenodo", self.digest)

    @property
    def index(self):
        return ("index", hashlib.sha256(self.url.encode()).hexdigest()+".json")


def pin(address):
    part = address.get("part")
    digest = address.get("version") or address.get("sha256")
    if (address.get("source") == SOURCE and isinstance(part, str) and safe(part)
            and re.fullmatch(r"[1-9][0-9]*/.+", part) and isinstance(digest, str)
            and re.fullmatch("[a-f0-9]{64}", digest) and address.get("sha256", digest) == digest):
        return Pin(part, digest)


def location(key, place):
    """A place includes the archive member. Never match by basename."""
    match = re.fullmatch(r"(.+?)(@p?\d+|@unread\d*|:\d+|:(?:\..*)?)?", place)
    if not match:
        raise ValueError("bad place")
    name, tag = match.groups()
    if not safe(name):
        raise ValueError("bad path")
    if name in (key.part, key.part.removesuffix(".gz")):
        return name, "", tag or ""
    if not key.part.lower().endswith((".zip", ".tar.gz", ".tgz")) or not name.startswith(key.part+"/"):
        raise ValueError("wrong file")
    return name, name[len(key.part)+1:], tag or ""


def member_bytes(raw, key, member):
    if hashlib.sha256(raw).hexdigest() != key.digest:
        raise ValueError("changed file")
    if key.part.lower().endswith((".gz", ".tgz")):
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            raw = stream.read(MAX_BYTES+1)
        if len(raw) > MAX_BYTES:
            raise ValueError("gzip too large")
    if not member:
        if key.part.lower().endswith((".zip", ".tar.gz", ".tgz")):
            raise ValueError("archive without member")
        return raw
    if key.part.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            found = []
            for item in archive.infolist():
                mode = stat.S_IFMT(item.external_attr >> 16)
                if (item.orig_filename != item.filename or not safe(item.filename.removesuffix("/"))
                        or mode not in (0, stat.S_IFREG, stat.S_IFDIR) or item.flag_bits & 1
                        or item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                        or item.filename == member and item.file_size > min(MAX_BYTES, 200 * item.compress_size)):    # only this one is unpacked
                    raise ValueError("unsafe ZIP")
                if item.filename == member and not item.is_dir() and mode != stat.S_IFDIR:
                    found.append(item)
            if len(found) != 1:
                raise ValueError("missing or duplicate member")
            return archive.read(found[0])
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        found = []
        for item in archive:
            if (not safe(item.name.removesuffix("/")) or not (item.isfile() or item.isdir())
                    or item.sparse or not 0 <= item.size <= MAX_BYTES):
                raise ValueError("unsafe tar")
            if item.name == member and item.isfile():
                found.append(item)
        if len(found) != 1:
            raise ValueError("missing or duplicate member")
        return archive.extractfile(found[0]).read()


def folded(text):
    return " ".join(text.split())


def body(hit):
    text = hit.get("excerpt", "").strip()
    if title := hit.get("title"):
        text = text.removeprefix(title+"\n")
    return text.removeprefix("says its title\n").strip()


def fields(line, delimiter):
    reader = csv.reader(io.StringIO(line, newline=""), delimiter=delimiter, strict=True)
    cells = next(reader)
    if next(reader, None) is not None:
        raise ValueError("multiple rows")
    return cells


def row(head, text, delimiter):
    if len(head)+len(text) > MAX_ENTRY:
        return None
    try:
        cols = [k.strip() for k in fields(head, delimiter)]
        values = fields(text, delimiter)
    except (csv.Error, StopIteration):
        if delimiter != "\t" or "\n" in head+text:
            return None
        cols, values = [k.strip() for k in head.split("\t")], text.split("\t")    # VizieR quotes nothing: a quotation mark is part of the cell
    if (len(cols) != len(values) or len(cols) < 2 or len(set(cols)) != len(cols) or
            not all(cols) or not re.search("[a-zA-Z]", head) or head.lstrip().startswith("#")):
        return None
    return dict(columns=cols, values=values)


def span(text, excerpt, targets):
    """Map an exact, possibly whitespace-folded window back to its source."""
    src = re.sub(r"\s+", " ", text)
    fragment = folded(excerpt)
    start = src.find(fragment)
    if not fragment or start < 0 or src.find(fragment, start+1) != -1:
        return None
    matches = list(targets(fragment))
    a, b = (matches[0][0], matches[-1][1]) if matches else (0, len(fragment))
    if ((a+start and src[a+start-1].isdigit() and fragment[a].isdigit()) or
            (b+start < len(src) and src[b+start].isdigit() and fragment[b-1].isdigit())):
        return None
    return tuple(code_files._offsets(text, (start+a, start+b)))


def header_line(stream):
    """NASA exports have a comment preamble, sometimes padded with empty cells."""
    nasa = False
    for line in iter(stream.readline, ""):
        if line.strip() and not line.lstrip().startswith("#"):
            if line.startswith("This file was produced by the NASA Exoplanet Archive"):
                nasa = True
                continue
            if nasa and (not line.strip(" ,\r\n") or line.startswith(("COLUMN ", "Date ", "File created"))):
                continue
            return line.rstrip("\r\n")


def original_row(text, ext, bounds):
    stream = io.StringIO(text, newline="")
    header = header_line(stream)
    if not header or len(header) > MAX_ENTRY:
        return None
    delim = {".tsv": "\t", ".psv": "|"}.get(ext, ",")
    start, end = bounds
    reader = csv.reader(stream, delimiter=delim, strict=True)
    while stream.tell() <= start:
        pos = stream.tell()
        next(reader)
        if end <= stream.tell():
            raw = text[pos:stream.tell()].rstrip("\r\n")
            if text.find(raw) == pos and text.find(raw, pos+1) < 0:
                if re.fullmatch(r"[a-zA-Z_]\w*", header) and raw.isdigit() and len(raw)+len(header) <= MAX_ENTRY:
                    return dict(columns=[header], values=[raw])
                return row(header, raw, delim)


HEADING = re.compile(r"^(?:#{1,6}[ \t]+\S|\\(?:sub)*section\*?\{|<[hH][1-6]\b|"
                     r"\d+(?:\.\d+)+\.?[ \t]+[A-Z]|\[[^\n]+\]$)", re.M)


def passage(text, bounds, complete=False):
    start, end = bounds
    left = text.rfind("\f", 0, start)
    right = text.find("\f", start)
    if left >= 0 or right >= 0:
        if not complete and (left < 0 or right < 0):
            return None
        left += 1
        right = len(text) if right < 0 else right
    else:
        left, right = (0, len(text)) if complete else (None, None)
        for match in HEADING.finditer(text):
            if match.start() <= start:
                left = match.start()
            else:
                right = match.start()
                break
    if left is not None and right is not None and end <= right:
        result = text[left:right].strip()
        if result and len(result) <= MAX_PASSAGE:
            return dict(text=result)


def projected_object(text, ext, tag, projection):
    """Reverse prior.objects without treating its scalar fields as a complete object.
    The decoder visits objects in closing-brace order. Keep the original spelling.
    """
    count = 0
    selected = None

    def inspect(pairs):
        nonlocal count, selected
        obj = code_files._object(pairs)
        count += 1
        own = {k: v for k, v in pairs if isinstance(v, (str, int, float, bool))}
        if json.dumps(own, ensure_ascii=False) == projection:
            if selected:
                raise ValueError("ambiguous projection")
            selected = count, obj
        return obj

    if ext == ".json":
        doc = json.loads(text, object_pairs_hook=inspect)
    else:
        doc = [json.loads(line, object_pairs_hook=inspect) for line in io.StringIO(text) if line.strip()]
    if not selected:
        return None
    obj = doc
    for key in tag[1:].split(".")[1:]:
        obj = obj[int(key)] if isinstance(obj, list) and key.isdigit() else obj[key]
    if obj is not selected[1]:
        return None
    token = re.compile(r'["{}]')
    stack, pos, count = [], 0, 0
    while m := token.search(text, pos):
        pos = m.end()
        if m[0] == '"':
            _, pos = json.decoder.scanstring(text, pos)
        elif m[0] == "{":
            stack.append(m.start())
        else:
            start = stack.pop()
            count += 1
            if count == selected[0]:
                return dict(text=text[start:pos]) if pos-start <= MAX_ENTRY else None


@lru_cache(maxsize=4)    # one paper is asked for many hits
def pdf_text(raw):
    """Same converter as the indexer. Only bytes go to stdin, never a filename or command."""
    return subprocess.run(["pdftotext", "-", "-"], input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30, check=True).stdout


def original(raw, name, excerpt, targets, tag="", head=None):
    ext = Path(name).suffix.lower()
    if raw.startswith(b"%PDF-"):
        raw = pdf_text(raw)
    if len(raw) > MAX_BYTES or b"\0" in raw:
        return None
    text = raw.decode("utf-8-sig")
    if head == "json" and tag.startswith(":"):
        return projected_object(text, ext, tag, excerpt)
    bounds = span(text, excerpt, targets)
    if not bounds:
        return None
    if ext in TABLES:
        return original_row(text, ext, bounds)
    if ext in OBJECTS:
        result = code_files.extract(text, name, bounds)
        return result and result[1]
    if tag.startswith("@p") and text.count("\f", 0, bounds[0])+1 != int(tag[2:]):
        return None
    return passage(text, bounds, complete=True)


@contextlib.contextmanager
def index(home, source=SOURCE):
    lists = Path(os.environ["AUTOLAB_PRIOR_SHELF"]) if os.environ.get("AUTOLAB_FROZEN") else Path(home)/"lists"
    path = lists/source/"index.sqlite"
    if not path.is_file():
        yield None
        return
    if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
        raise ValueError("linked index")
    with contextlib.closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        yield db


def projection_data(head, text):
    if head == "json":
        result = json.loads(text, object_pairs_hook=code_files._object)
        return result if isinstance(result, dict) else None
    if head and head[0] in ",;\t|":
        columns = [v.strip() for v in fields(head[1:], head[0])]
        return dict(zip(columns, fields(text, head[0])))


def old_address(db, star, digest, hit_hash, project):
    """An old question may have only its normalized excerpt hash. Reproduce the old
    bundle spelling from rows indexed under this star. A name alone proves nothing.
    """
    keys = (star or {}).get("keys") or ()
    if not keys or not re.fullmatch("[0-9a-f]{16}", digest):
        return None
    sql = """SELECT p.name,p.sha,p.title,r.place,r.head,r.text FROM row r JOIN part p ON p.id=r.part
             WHERE r.id IN (SELECT row FROM name WHERE name IN ("""+",".join("?"*len(keys))+"))"
    found = None
    for part, sha, title, place, head, text in db.execute(sql, tuple(keys)):
        raw = folded(text)
        prefix = title+"\n" if title and title not in text else ""
        candidates = [prefix+raw]
        if len(raw) > 900:
            candidates.append(prefix+raw[:900])
        if head:
            with contextlib.suppress(csv.Error, ValueError, StopIteration, RecursionError):
                if data := projection_data(head, text):
                    candidates.append(project(dict(data=data, part=part, title=title)))
        for excerpt in candidates:
            if hit_hash(excerpt) == digest:
                if found:
                    raise ValueError("ambiguous old hash")
                found = dict(hash=digest, title=title, excerpt=excerpt, sources=[SOURCE],
                             addresses=[dict(source=SOURCE, part=part, version=sha, id=place)])
                break
    return found


def joined(db, pid, name, rid, text, offset):
    """Legacy windows have a fixed margin around the first match. Require
    their offsets and the literal overlap to agree, never bridge a gap.
    """
    out, start = text, 0
    for before in (True, False):
        previous = offset
        op, order = ("<", "DESC") if before else (">", "ASC")
        sql = f"""SELECT place,text FROM row WHERE part=? AND rowid{op}?
                  ORDER BY rowid {order} LIMIT 64"""
        for place, other in db.execute(sql, (pid, rid)):
            if (not place.startswith(name+"@") or not place[len(name)+1:].isdigit()
                    or not other or len(other) >= 4000 or len(out) >= 2*MAX_PASSAGE):
                break
            current = int(place[len(name)+1:])
            if (current >= previous if before else current <= previous):
                break
            previous = current
            a, b = (other, out) if before else (out, other)
            at = offset-start-current if before else current-offset+start
            if not 0 < at < len(a) or not b.startswith(a[at:]):
                break
            out = a[:at]+b
            if before:
                start += at
    return out, start


def indexed_header(db, pid, name):
    """A saved preamble must start at the beginning and have no skipped lines."""
    lines = []
    for place, text in db.execute("""SELECT place,text FROM row WHERE part=? AND substr(place,1,?)=?
                                    ORDER BY rowid LIMIT 256""", (pid, len(name)+1, name+":")):
        if place != f"{name}:{len(lines)+1}" or not text or "\n" in text:
            break
        if not lines and not text.lstrip().startswith("#"):
            break
        lines.append(text)
        if len(lines) > 1 and not text.lstrip().startswith("#"):
            return header_line(io.StringIO("\n".join(lines)))


def identifier_row(db, pid, name, tag, text, targets):
    """Single-column lists are indexed as prose. Require the header at the
    beginning, two intact line boundaries and a unique row in this member.
    """
    first = db.execute("SELECT text FROM row WHERE part=? AND place=? LIMIT 2", (pid, name+"@0")).fetchall()
    if len(first) != 1 or not re.fullmatch(r"[A-Za-z_]\w*\n(?:\d+\n)+\d*", first[0][0]):
        return None
    column = first[0][0].splitlines()[0]
    hits = [(a, text[a:b]) for a, b in targets(text) if a and text[a-1] == "\n" and text[b:b+1] == "\n"]
    if len(hits) != 1:
        return None
    start, value = hits[0]
    if not value.isdigit() or len(value)+len(column) > MAX_ENTRY:
        return None
    sql = "SELECT place,text FROM row WHERE part=? AND substr(place,1,?)=? AND instr(text,?)"
    offsets = set()
    for place, other in db.execute(sql, (pid, len(name)+1, name+"@", "\n"+value+"\n")):
        offset = int(place[len(name)+1:])
        delta = offset-int(tag[1:])
        # Two overlapping windows can cover the very same physical line.
        pos = other.find("\n"+value+"\n")+1
        if pos+delta != start or other.find("\n"+value+"\n", pos) >= 0 or offset in offsets:
            return None
        a, b = (text, other) if delta >= 0 else (other, text)
        if not b.startswith(a[abs(delta):]):
            return None
        offsets.add(offset)
    return dict(columns=[column], values=[value])


def unique_fragment(db, pid, rid, prefix, fragment):
    """A clipped row or page is insufficient when another has the same words."""
    token = max(fragment.split(), key=len)
    sql = """SELECT text FROM row WHERE part=? AND rowid<>?
             AND substr(place,1,?)=? AND instr(text,?)"""
    for other, in db.execute(sql, (pid, rid, len(prefix), prefix, token)):
        if fragment in folded(other):
            raise ValueError("ambiguous fragment")


def indexed(db, pid, name, tag, rid, head, text, excerpt, targets, project):
    ext = Path(name).suffix.lower()
    if not text or "\x00" in text:
        raise ValueError("missing text")
    data = None
    projection = projection_data(head, text) if len(text) != 4000 else None
    if head and head[0] in ",;\t|" and len(text) != 4000:
        data = row(head[1:], text, head[0])
    # Older rows were clipped to 4,000 characters. A syntactically plausible
    # last cell at exactly that length is no proof of a complete entry.
    raw, fragment = folded(text), folded(excerpt)
    labelled = projection and folded(project(dict(data=projection))) == folded(
        excerpt.split("\n", 1)[-1] if excerpt.startswith("Table: ") else excerpt)
    if not labelled and not (fragment and fragment in raw):
        raise ValueError("excerpt does not stand")
    if not labelled and fragment != raw and not span(text, excerpt, targets):
        raise ValueError("ambiguous or cut identifier")
    if db.execute("""SELECT 1 FROM row WHERE part=? AND rowid<>? AND text=?
                     AND substr(place,1,?)=? AND substr(place,?,1) IN (':','@') LIMIT 1""",
                  (pid, rid, text, len(name), name, len(name)+1)).fetchone():
        raise ValueError("duplicate entry")
    if not labelled and fragment != raw and (tag.startswith(":") or tag.startswith("@p")):
        unique_fragment(db, pid, rid, name+("@p" if tag.startswith("@p") else ":"), fragment)
    if len(text) == 4000:
        return None
    if data:
        return data
    if ext in TABLES and tag.startswith(":"):
        header = indexed_header(db, pid, name)
        if header:
            return row(header, text, {".tsv": "\t", ".psv": "|"}.get(ext, ","))
        return None
    if ext in OBJECTS:
        # prior.objects stores a scalar projection, omitting children and nulls.
        # A file kept verbatim (e.g. named for the target) has no object path.
        if (not tag or (projection and any(isinstance(v, (dict, list)) for v in projection.values()))) and (
                len(text) <= MAX_ENTRY and isinstance(json.loads(text, object_pairs_hook=code_files._object), dict)):
            return dict(text=text)
        return None
    if tag.startswith("@p"):
        return dict(text=text.strip()) if len(text) <= MAX_PASSAGE else None
    if not tag.startswith("@"):
        return None
    if ext in TABLES:
        # A window beginning at byte zero can itself contain the preamble,
        # column names and a fully terminated CSV row.
        if tag == "@0" and "\n" in text:
            complete = text[:text.rfind("\n")+1]
            bounds = span(complete, excerpt, targets)
            if bounds and (record := original_row(complete, ext, bounds)):
                unique_fragment(db, pid, rid, name+"@", folded(complete[slice(*bounds)]))
                return record
        return identifier_row(db, pid, name, tag, text, targets)
    window, start = joined(db, pid, name, rid, text, int(tag[1:]))
    positions = list(targets(text))
    if positions:
        return passage(window, (start+positions[0][0], start+positions[-1][1]))
    bounds = span(window, excerpt, targets)
    return bounds and passage(window, bounds)


def lookup(hit, homes, targets, project):
    addresses = hit.get("addresses", [])
    if len(addresses) != 1 or not (key := pin(addresses[0])) or not (excerpt := body(hit)):
        return None
    place = addresses[0].get("id", "")
    name, member, tag = location(key, place)
    entry = anchor = None
    for home in homes:
        with index(home) as db:
            if db is None:
                continue
            parts = db.execute("SELECT id,sha FROM part WHERE name=? LIMIT 2", (key.part,)).fetchall()
            if not parts:
                continue
            if len(parts) != 1 or parts[0][1] != key.digest:
                return None
            pid = parts[0][0]
            rows = db.execute("SELECT rowid,head,text FROM row WHERE part=? AND place=? LIMIT 2",
                              (pid, place)).fetchall()
            if len(rows) != 1 or (anchor and anchor != rows[0][1:]):
                return None
            anchor = rows[0][1:]
            got = indexed(db, pid, name, tag, *rows[0], excerpt, targets, project)
            if entry is not None and entry != got:
                return None
            entry = got
    for home in homes:
        try:
            raw = code_files.read(home, key.parts, MAX_BYTES)
        except FileNotFoundError:
            continue
        data = member_bytes(raw, key, member)
        return_entry = original(data, name, anchor[1] if anchor else excerpt, targets, tag, anchor and anchor[0])
        if not return_entry or (entry and entry != return_entry):
            return None
        entry = return_entry
    if entry:
        return dict(source=SOURCE, part=key.part, place=place, version=key.digest, sha256=key.digest, **entry)


ERRORS = (OSError, sqlite3.Error, csv.Error, ValueError, TypeError, KeyError, IndexError, StopIteration, RecursionError,
          EOFError, zipfile.BadZipFile, tarfile.TarError, zlib.error, RuntimeError, subprocess.SubprocessError)
