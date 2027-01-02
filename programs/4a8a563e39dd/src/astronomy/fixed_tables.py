"""CDS byte layouts for Zenodo passages. No online lookup during a listing."""
from contextlib import closing
from functools import lru_cache
import gzip
import hashlib
import io
import json
import os
from pathlib import PurePosixPath
import re
import sqlite3
import tarfile
import zipfile

import supply_formats as fmt
import zenodo_files as z


def sections(text):
    """Keep only complete sections, including the file names in a ReadMe."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if m := fmt.BYTE_HEADER.match(line):
            try:
                cols, stop = fmt.byte_columns(lines, i)
            except ValueError:
                continue
            yield m[1].replace(",", " ").split(), cols, stop


def _documents(raw):
    """Bound unpacking as on the shelf. Never extract a member to disk."""
    import prior
    room = prior.LARGE
    if raw.startswith(b"PK\x03\x04"):
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            for item in archive.infolist():
                if (item.is_dir() or item.flag_bits & 1 or not z.safe(item.filename)
                        or item.file_size > min(prior.SMALL, room)):
                    continue
                if PurePosixPath(item.filename).name.rsplit(".", 1)[-1].lower() not in prior.TEXT | {"readme"}:
                    continue
                room -= item.file_size
                yield item.filename, archive.read(item)
    elif raw.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            with io.BufferedReader(stream) as reader:
                if reader.peek(512)[257:262] == b"ustar":
                    with tarfile.open(fileobj=reader, mode="r|") as archive:
                        for item in archive:
                            room -= item.size
                            if room < 0:
                                break
                            if item.isfile() and item.size <= prior.SMALL and z.safe(item.name):
                                yield item.name, archive.extractfile(item).read()
                else:
                    yield "", reader.read(prior.SMALL)
    else:
        yield "", raw


# A renewal downloads in threads before the post-refresh Zenodo history step.
# Bridge those steps by content digest, never by URL or a mutable edition name.
_pending = {}


def descriptions(raw):
    docs = []
    try:
        for member, data in _documents(raw):
            if b"byte-by-byte description" not in data.lower():
                continue
            for names, cols, _ in sections(data.decode("utf-8-sig", "replace")):
                docs.append((member, names, cols))
    except z.ERRORS:
        return  # incomplete archive: keep the ordinary passage reader
    return json.dumps(docs) if docs else None


def remember(raw):
    if docs := descriptions(raw):
        _pending[hashlib.sha256(raw).hexdigest()] = docs


def _original(sha):
    """Recover an old passage only from a checksum-verified local original."""
    if os.getenv("AUTOLAB_ORIGINALS") and re.fullmatch("[a-f0-9]{64}", sha or ""):
        import supply_pages
        try:
            raw = supply_pages.local(sha, sha)
            if raw:
                return descriptions(raw)
        except (OSError, ValueError):
            return None


def parts_of(src):
    if any(r[1] == "sha" for r in src.execute("PRAGMA table_info(part)")):
        yield from src.execute("SELECT name,sha FROM part")


def persist(db, parts):
    """days.sqlite is frozen with the shelf. Only keep verified shelf parts."""
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS byte_layout(sha TEXT PRIMARY KEY, docs TEXT)")
        saved = {r[0] for r in db.execute("SELECT sha FROM byte_layout")}
        for _, sha in parts:
            if sha not in saved and (docs := _pending.get(sha) or _original(sha)):
                db.execute("INSERT OR IGNORE INTO byte_layout VALUES (?,?)", (sha, docs))


def readmes(db, records):
    # prior.deposits skips extensionless files. The version index supplies
    # the precise record, checksum and size for those ReadMes.
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='files'").fetchone():
        for rid, name, mark, size in db.execute(
                "SELECT record,file,checksum,size FROM files WHERE lower(file)='readme' AND size<?",
                (z.MAX_PASSAGE,)):
            if rid in records and re.fullmatch("md5:[a-f0-9]{32}", mark or ""):
                yield rid+"/"+name, mark, size


def _indexed(src, part):
    # A short description can survive in the first stored passage. Never
    # stitch windows together or search the entire row table for a header.
    name = PurePosixPath(part).name.lower()
    if not (name.startswith("readme") or name.endswith((".mrt", ".dat", ".tbl", ".txt"))):
        return
    row = src.execute("""SELECT text FROM row WHERE part=(SELECT id FROM part WHERE name=?)
                         ORDER BY id LIMIT 1""", (part,)).fetchone()
    if row and row[0] and "byte-by-byte" in row[0].lower():
        return descriptions(row[0].encode())


def layouts(db, parts, src=None):
    saved = {}
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='byte_layout'").fetchone():
        saved = dict(db.execute("SELECT sha,docs FROM byte_layout"))
    parts = list(parts)
    records = {name.partition("/")[0] for name, _ in parts}
    for name, mark, size in readmes(db, records):
        if mark not in saved and os.getenv("AUTOLAB_ORIGINALS"):
            import supply_pages
            for part, sha in parts:
                if part.partition("/")[0] == name.partition("/")[0] and re.fullmatch("[a-f0-9]{64}", sha or ""):
                    try:
                        raw = supply_pages.local(sha+".ReadMe")
                    except (OSError, ValueError):
                        continue
                    if raw and len(raw) == size and "md5:"+hashlib.md5(raw).hexdigest() == mark:
                        saved[mark] = descriptions(raw)
                        break
        parts.append((name, mark))
    result = {}
    for part, sha in parts:
        docs = saved.get(sha) or _original(sha)
        if not docs and src is not None:
            docs = _indexed(src, part)
        if not docs:
            continue
        for member, names, fields in json.loads(docs):
            path = PurePosixPath(part, member) if member else PurePosixPath(part.removesuffix(".gz"))
            targets = [path]
            if path.name.lower().startswith("readme"):
                targets = [path.parent/name for name in names if z.safe(name)]
            for target in targets:
                cols = [fmt.ByteColumn(*field) for field in fields]
                key = str(target)
                if result.setdefault(key, cols) != cols:
                    result[key] = None  # conflicting descriptions
    return result


def for_shelf(folder):
    days = folder/"days.sqlite"
    if not (folder/"index.sqlite").is_file():
        return {}
    return _load(folder, days.stat().st_mtime_ns if days.is_file() else None, (folder/"index.sqlite").stat().st_mtime_ns,
                 os.getenv("AUTOLAB_ORIGINALS"))


@lru_cache(maxsize=4)
def _load(folder, days_stamp, index_stamp, originals):
    days = folder/"days.sqlite"
    uri = f"file:{days}?mode=ro&immutable=1" if days_stamp else ":memory:"
    with closing(sqlite3.connect(uri, uri=True)) as db, \
         closing(sqlite3.connect(f"file:{folder}/index.sqlite?mode=ro&immutable=1",uri=True)) as src:
        rows = src.execute("SELECT 1 FROM sqlite_master WHERE name='row'").fetchone()
        return layouts(db, parts_of(src), src if rows else None)


def _cut(raw, cols):
    end, values = 0, []
    for col in cols:
        if raw[end:col.start].strip():
            return None
        width = re.match(r"[A-Za-z](\d+)", col.format)
        if width and int(width[1]) != col.end-col.start:
            return None
        value = col.value(raw)
        if col.format[0].upper() in "IFED" and value:
            try:
                float(value.replace("D","E"))
            except ValueError:
                return None
        values.append(value)
        end = col.end
    if raw[end:].strip() or len(raw) < (cols[-1].start if cols[-1].format.startswith("A") else end):
        return None
    return values


def cut(line, cols):
    """Old passages can lose outer padding. Accept only an unambiguous cut."""
    raw = line.encode()
    if not raw or b"\t" in raw or b"\xef\xbf\xbd" in raw:
        return None
    try:
        values = _cut(raw, cols)
        if values is not None or raw.startswith(b" "):
            return values
        # passages() strips both ends. Do not use the shortfall alone:
        # a final character field may also have lost trailing blanks.
        missing = cols[-1].end - len(raw)
        if not cols[-1].format.startswith("A"):
            if 0 < missing < cols[0].end and missing <= len(raw):
                return _cut(b" "*missing+raw, cols)
            return None
        for pad in range(1, min(missing+1, cols[0].end, len(raw)+1)):
            candidate = _cut(b" "*pad+raw, cols)
            if candidate is not None:
                if values is not None and candidate != values:
                    return None
                values = candidate
        return values
    except ValueError:
        pass
    return None
