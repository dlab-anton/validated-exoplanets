"""Pinned GitHub search results. All evidence comes from regular shelf files."""
import contextlib
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
from typing import NamedTuple
from urllib.parse import quote, unquote
from xml.parsers import expat

MAX_BYTES = 20_000_000
MAX_ENTRY = 6000


class Pin(NamedTuple):
    commit: str
    owner: str
    repo: str
    path: str

    @property
    def parts(self):
        return (self.commit, self.owner, self.repo, *self.path.split("/"))

    @property
    def url(self):
        return f"https://raw.githubusercontent.com/{self.owner}/{self.repo}/{self.commit}/{quote(self.path)}"

    @property
    def index(self):
        return ("index", hashlib.sha256(self.url.encode()).hexdigest()+".json")


def pin(address, sources=()):
    if not isinstance(address, dict) or not isinstance(address.get("url"), str):
        return None
    if not (address.get("source") == "code" or "source" not in address and "code" in sources):
        return None
    m = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)/blob/([a-fA-F0-9]{40}(?:[a-fA-F0-9]{24})?)/([^?#]+)",
                     address["url"], re.ASCII)
    if not m or re.search(r"%2f", m[4], re.I):
        return None
    try:
        path = unquote(m[4], errors="strict")
        path.encode("utf8")
    except UnicodeError:
        return None
    key = Pin(m[3], m[1], m[2], path)
    if any(p in ("", ".", "..") or re.search(r"[\\\x00-\x1f\x7f]", p) for p in key.parts):
        return None
    return key


@contextlib.contextmanager
def parent(home, parts, create=False):
    """Open each directory relative to its parent. Never follow a link, even during a rename."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if create:
        Path(home).mkdir(parents=True, exist_ok=True)
    fd = os.open(home, flags)
    try:
        for name in ("code_files", *parts[:-1]):
            if create:
                with contextlib.suppress(FileExistsError):
                    os.mkdir(name, mode=0o700, dir_fd=fd)
            child = os.open(name, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def read(home, parts, limit=MAX_BYTES):
    with parent(home, parts) as folder:
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
                raise ValueError("not a single regular file within limit")
            raw = stream.read(limit+1)
            if len(raw) != info.st_size:
                raise ValueError("file size changed")
            return raw


def verified(home, key, address):
    raw = read(home, key.parts)
    digest = hashlib.sha256(raw).hexdigest()
    for name in ("version", "sha256"):
        if address.get(name) and address[name] != digest:
            raise ValueError("wrong version")
    try:
        record = json.loads(read(home, key.index, 16384))
    except FileNotFoundError:
        pass  # A manually populated shelf may have only the pinned file.
    else:
        if (not isinstance(record, dict) or record.get("url") != key.url or
                record.get("sha256") != digest or record.get("size") != len(raw) or "error" in record):
            raise ValueError("changed download")
    text = raw.decode("utf-8-sig")
    if "\0" in text:
        raise ValueError("binary file")
    return text, digest


def _offsets(text, positions):
    """Map offsets in an older bundle's whitespace-folded text back into the original."""
    gaps = re.finditer(r"\s{2,}", text)
    gap = next(gaps, None)
    skipped = 0
    for i in positions:
        while gap and gap.start() < i + skipped:
            skipped += gap.end() - gap.start() - 1
            gap = next(gaps, None)
        yield i + skipped


def locate(text, hit, targets):
    """Verify the complete GitHub fragment(s), including any neighbouring lines.
    Only explicit star identifiers in the verified span can disambiguate neighbours.
    """
    body = (hit.get("excerpt") or "").strip()
    title = hit.get("title")
    titled = title and body.startswith(title+"\n")
    if titled:
        body = body[len(title)+1:].strip()
    if not body or body == title:
        return None
    folded = titled and "\n" not in body and "\t" not in body and "  " not in body
    source = re.sub(r"\s+", " ", text) if folded else text
    pieces = [body] if body in source else body.split(" ... ")
    spans = []
    last = 0
    for piece in pieces:
        part = piece.strip()
        start = source.find(part)
        if not part or start < last or source.find(part, start+1) != -1:
            return None
        last = start + len(part)
        if ((start and source[start-1].isdigit() and part[0].isdigit()) or
                (last < len(source) and source[last].isdigit() and part[-1].isdigit())):
            return None
        spans.append((start, last))
    # A search result can span a row on either side of the requested object.
    matches = [(a+i, a+j) for a,b in spans for i,j in targets(source[a:b])]
    selected = matches or spans
    first, end = selected[0][0], selected[-1][1]
    return tuple(_offsets(text, (first, end))) if folded else (first, end)


def _row(text, start, end, delimiter):
    stream = io.StringIO(text, newline="")
    rows = csv.reader(stream, delimiter=delimiter, strict=True)
    columns = [c.strip() for c in next(rows)]
    header = stream.tell()
    if (header > MAX_ENTRY or len(columns) < 2 or not all(columns) or
            len(set(columns)) != len(columns) or not any(re.search("[a-zA-Z]", c) for c in columns)):
        return None
    while stream.tell() <= start:
        pos, line = stream.tell(), rows.line_num+1
        values = next(rows)
        if pos <= start and end <= stream.tell():
            if len(values) != len(columns) or header + stream.tell()-pos > MAX_ENTRY:
                return None
            # A neighbouring line can make the fragment unique even for duplicate rows.
            row = text[pos:stream.tell()].rstrip("\r\n")
            if text.find(row) != pos or text.find(row, pos+1) >= 0:
                return None
            return line, dict(columns=columns, values=values)


def _object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def _json(text, start, end, notebook):
    """Read strings as JSON strings, so braces in code and output are inert.
    Keep source offsets, including the original whitespace and number spellings.
    """
    doc = json.loads(text, object_pairs_hook=_object)
    if notebook and (not isinstance(doc, dict) or not isinstance(doc.get("cells"), list)):
        return None
    del doc
    stack = []
    token = re.compile(r'["{}\[\]]')
    pos = 0
    last_string = None
    while m := token.search(text, pos):
        pos = m.end()
        c = m[0]
        if c == '"':
            last_string, pos = json.decoder.scanstring(text, pos)
        elif c in "[{":
            cells = c == "[" and len(stack) == 1 and last_string == "cells"
            stack.append((m.start(), cells))
        else:
            left, _ = stack.pop()
            if c != "}" or not (left <= start < pos):
                continue
            if notebook and not (stack and stack[-1][1]):
                continue
            if end > pos:
                return None
            return left, pos


def _xml(text, start, end):
    raw = text.encode()
    a, b = len(text[:start].encode()), len(text[:end].encode())
    parser = expat.ParserCreate("UTF-8", "}")
    stack = []
    found = []

    def reject(*args):
        raise ValueError("DOCTYPE is not source data")

    def begin(tag, attrs):
        stack.append(parser.CurrentByteIndex)

    def finish(tag):
        left = stack.pop()
        right = parser.CurrentByteIndex
        if raw.startswith(b"</", right):
            right = raw.index(b">", right)+1
        if tag.split("}")[-1].lower() in ("system", "planet") and left <= a < right:
            found.append((left, right))

    parser.StartDoctypeDeclHandler = reject
    parser.StartElementHandler = begin
    parser.EndElementHandler = finish
    parser.Parse(raw, True)
    if found and b <= found[0][1]:
        left, right = found[0]
        return len(raw[:left].decode()), len(raw[:right].decode())


def _block(text, start, end):
    """Blank-line paragraphs, with the nearest heading. Keep fenced code intact."""
    heading = ""
    heading_at = None
    left = None
    fence = ""
    pos = 0
    stream = io.StringIO(text)
    while True:
        line = stream.readline()
        s = line.strip()
        is_heading = not fence and re.match(r"^(?:#{1,6}\s|//\s|--\s|(?:async )?def |class |function |\[.+\]$)", s)
        is_fence = s.startswith(("```", "~~~"))
        if not fence and (not s or is_heading or is_fence):
            if left is not None and start < pos:
                if start >= left and end <= pos:
                    return left, heading + text[left:pos].rstrip("\r\n")
                if heading_at is not None and heading_at <= start < heading_at+len(heading) and left < end <= pos:
                    return heading_at, text[heading_at:pos].rstrip("\r\n")
                return None
            left = None
            if is_heading:
                heading, heading_at = line, pos
        if not line:
            return None
        if s and not is_heading and left is None:
            left = pos
        pos += len(line)
        if fence and s.startswith(fence):
            fence = ""
            if left <= start < pos:
                return (left, heading + text[left:pos].rstrip("\r\n")) if end <= pos else None
            left = None
        elif not fence and is_fence:
            fence = s[:3]


def extract(text, path, span):
    start, end = span
    ext = Path(path).suffix.lower()
    if ext in (".csv", ".tsv"):
        return _row(text, start, end, "," if ext == ".csv" else "\t")
    if ext in (".json", ".ipynb"):
        bounds = _json(text, start, end, ext == ".ipynb")
    elif ext in (".jsonl", ".ndjson"):
        left = text.rfind("\n", 0, start)+1
        right = text.find("\n", start)
        right = len(text) if right < 0 else right
        if right < end or not isinstance(json.loads(text[left:right], object_pairs_hook=_object), dict):
            return None
        bounds = left, right
    elif ext == ".xml":
        bounds = _xml(text, start, end)
    else:
        block = _block(text, start, end)
        if block and len(block[1]) <= MAX_ENTRY:
            return text.count("\n", 0, block[0])+1, dict(text=block[1])
        return None
    if bounds and bounds[1]-bounds[0] <= MAX_ENTRY:
        return text.count("\n", 0, bounds[0])+1, dict(text=text[slice(*bounds)])
