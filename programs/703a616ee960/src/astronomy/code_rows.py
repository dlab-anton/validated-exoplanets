"""Recover *all* entries for a star when a pinned search fragment cannot locate one.

Only verified text enters here. A malformed or oversized match invalidates the
whole set. Never use the repository name, path or a column label as a match.
"""
import csv
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import tokenize

import code_files


def size(data):
    return len(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


class Matches:
    def __init__(self, keys, names_in, email):
        self.keys = keys
        self.names_in = names_in
        self.email = email
        self.entries = []
        self.found = set()
        # Cheap negative test for large catalogues. Only names_in establishes identity.
        self.needles = {max(re.findall(r"\d+", k), key=len, default="") for k in keys}

    def names(self, text):
        if any(n in text for n in self.needles):
            return {n for n, _, _, _ in self.names_in(text)} & self.keys
        return set()

    def add(self, line, names, **data):
        entry = dict(line=line, **data)
        serialized = json.dumps(entry, ensure_ascii=False)
        if "@" in serialized and self.email.search(serialized):
            raise ValueError("private address")
        self.found.update(names)
        self.entries.append(entry)
        if len(self.entries) > code_files.MAX_ENTRY // 10:
            raise ValueError("too many entries")

    def check_identity(self, text):
        # A mention in a comment or neighbour field must not make a row
        # belonging to another object eligible.
        catalogues = {n.split()[0] for n in self.keys} - {"#"}
        if any(n.split()[0] in catalogues and n not in self.keys
               for n, _, _, _ in self.names_in(text)):
            raise ValueError("mixed targets")

    def block(self, line, text, *, single=False, **data):
        if names := self.names(text):
            if len(text) > code_files.MAX_ENTRY:
                raise ValueError("oversize block")
            if single:
                self.check_identity(text)
            self.add(line, names, text=text, **data)

    def row(self, line, header, columns, values, **data):
        # Keep field boundaries: a suffix in one cell and a number in the
        # next cannot form a catalogue identifier.
        text = "\x00".join(values)
        names = self.names(text)
        if not names:
            return
        if len(columns) != len(values):
            raise ValueError("ragged row")
        if not columns[0]:
            if not values[0].isdigit():
                raise ValueError("unlabelled column")
            data["unlabelled_first"] = values[0]
            columns, values = columns[1:], values[1:]
            names = self.names("\x00".join(values))
            if not names:
                raise ValueError("only an index matched")
        self.check_identity(text)
        self.add(line, names, header_line=header, columns=columns, values=values, **data)

    def result(self, snippet):
        if not self.found.intersection(snippet):
            return None
        result = dict(count=len(self.entries), entries=self.entries)
        if size(result) > code_files.MAX_ENTRY and len(self.entries) > 1:
            # Repeated headings alone can exhaust the budget for long time series.
            columns = self.entries[0].get("columns")
            if columns and all(e.get("columns") == columns for e in self.entries):
                shared = dict(result, columns=columns,
                              entries=[{k: v for k, v in e.items() if k != "columns"} for e in self.entries])
                if size(shared) <= code_files.MAX_ENTRY:
                    return self.entries[0]["line"], shared
        if size(result) > code_files.MAX_ENTRY:
            for entry in self.entries:
                if "columns" in entry and "units" not in entry:
                    filled = [f"{k}={v}" for k, v in zip(entry["columns"], entry["values"]) if v != ""]
                    small = dict(filled=filled, empty=len(entry["values"])-len(filled))
                    if size(small) < size(dict(columns=entry["columns"], values=entry["values"])):
                        del entry["columns"], entry["values"]
                        entry.update(small)
            if size(result) > code_files.MAX_ENTRY:
                return None
        return self.entries[0]["line"], result


# Positive header evidence, including common archive labels. A line of
# arbitrary strings, or the first object of a headerless list, is not a header.
LABEL = re.compile(r"(?i)(?:^|[ _.-])(?:star|object|host|hostname|target|name|id|identifier|"
                   r"designation|planet|group|source|nom|slug|record|kepid|tic|ticid|kic|koi|toi|epic|kepler|"
                   r"gaia|period|orbper|pl|alias|ra|dec)(?:$|[ _.(\[-])")


def labelled(columns):
    return any(LABEL.search(c) for c in columns)


def check_header(columns, out, *, explicit=False):
    labels = columns[1:] if columns and not columns[0] else columns
    if (not labels or not all(labels) or len(set(labels)) != len(labels)
            or not (explicit or labelled(labels)) or any(out.names_in(c) for c in labels)):
        raise ValueError("no unambiguous labels")


def fields(line, delim):
    if delim == "|":
        line = line.strip().removeprefix("|").removesuffix("|")
    return [s.strip() for s in next(csv.reader([line], delimiter=delim, strict=True,
                                              skipinitialspace=delim == " "))]


def table(text, ext, out):
    """A real CSV reader keeps newlines inside quoted fields and counts them."""
    stream = io.StringIO(text, newline="")
    comments = []
    for number, raw in enumerate(stream, 1):
        if raw.strip() and not raw.lstrip().startswith("#"):
            break
        if raw.strip("# \t\r\n"):
            comments.append((number, raw.lstrip().lstrip("#").strip()))
    else:
        return
    ecsv = ext == ".ecsv" or text.lstrip().startswith("# %ECSV")
    delim = {".tsv": "\t", ".psv": "|", ".rdb": "\t"}.get(ext)
    if ecsv:
        delim = "," if "," in raw else " "
    if not delim:
        delim = max((",", "\t", ";", "|"), key=raw.count)
    start = stream.tell()-len(raw)
    stream.seek(start)
    reader = csv.reader(stream, delimiter=delim, strict=True, skipinitialspace=delim == " ")
    first = [c.strip() for c in next(reader)]
    framed = delim == "|" and raw.strip().startswith("|") and raw.strip().endswith("|")
    if framed:
        first = first[1:-1]
    if labelled(first) and not any(out.names_in(c) for c in first):
        header, columns = number, first
        number += reader.line_num-1
    else:
        possible = [(i, fields(c, delim)) for i, c in comments if delim in c]
        possible = [(i, cols) for i, cols in possible if len(cols) == len(first) and labelled(cols)]
        if len(possible) != 1:
            raise ValueError("missing or ambiguous commented header")
        header, columns = possible[0]
        stream.seek(start)
        number -= 1
    check_header(columns, out)
    rows = csv.reader(stream, delimiter=delim, strict=True, skipinitialspace=delim == " ")
    if ext == ".rdb":
        rule = next(rows)
        if len(rule) != len(columns) or not all(re.fullmatch(r"-+", c.strip()) for c in rule):
            raise ValueError("bad RDB ruler")
    line = number + rows.line_num + 1
    for values in rows:
        if values:
            if framed:
                if values[0].strip() or values[-1].strip():
                    raise ValueError("inconsistent pipe borders")
                values = values[1:-1]
            if values and not values[0].startswith("#"):
                if len(values) != len(columns):
                    raise ValueError("inconsistent table width")
                out.row(line, header, columns, values)
        line = number + rows.line_num + 1


def objects(text, out, first=1):
    """Validate first. Assign each scalar/key to its innermost enclosing
    object. Preserve duplicate records, numeric spellings and source order.
    """
    json.loads(text, object_pairs_hook=code_files._object)
    token = re.compile(r'["{}]|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?')
    stack, selected = [], []
    pos = 0
    while m := token.search(text, pos):
        pos = m.end()
        if m[0] == "{":
            stack.append((m.start(), set()))
        elif m[0] == "}":
            start, names = stack.pop()
            if names:
                if pos-start > code_files.MAX_ENTRY:
                    raise ValueError("oversize object")
                selected.append((start, pos, names))
        else:
            value = m[0]
            if value == '"':
                value, pos = json.decoder.scanstring(text, pos)
            if names := out.names(value):
                if not stack:
                    raise ValueError("no enclosing object")
                stack[-1][1].update(names)
                if "@" in value and out.email.search(value):
                    raise ValueError("private address")
    for start, end, names in sorted(selected):
        raw = text[start:end]
        # Include escaped addresses in the privacy check as well.
        decoded = json.dumps(json.loads(raw), ensure_ascii=False)
        if "@" in decoded and out.email.search(decoded):
            raise ValueError("private address")
        out.check_identity(decoded)
        out.add(first+text.count("\n", 0, start), names, text=raw)


def yaml_list(text, out):
    """Keep the literal YAML (keys, values and continuations). Accept only
    a single block sequence, optionally under a single mapping key.
    """
    lines = text.splitlines()
    starts, label, indent = [], None, None
    for i, line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith("#") or line.strip() in ("---", "..."):
            continue
        depth = len(line)-len(line.lstrip(" "))
        if not starts and not label and re.fullmatch(r"[\w.-]+:\s*", line):
            label = line
        elif re.match(r"^ *-(?:\s|$)", line) and (indent is None or depth == indent):
            starts.append(i)
            indent = depth
        elif indent is None or depth <= indent:
            raise ValueError("not a simple list")
    for i, j in zip(starts, starts[1:]+[len(lines)]):
        out.block(i+1, "\n".join(lines[i:j]), single=True, **({"list": label} if label else {}))


class HTMLRows(HTMLParser):
    """Read simple HTML tables, retaining a second header row of units."""
    def __init__(self, out):
        super().__init__()
        self.out = out
        self.table = self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            if self.table is not None:
                raise ValueError("nested table")
            self.table = []
        if tag == "tr":
            if self.table is None or self.row is not None:
                raise ValueError("unexpected row")
            self.row = []
            self.line = self.getpos()[0]
        if tag in ("th", "td"):
            if (self.row is None or self.cell is not None
                    or any(k in ("rowspan", "colspan") and v != "1" for k, v in attrs)):
                raise ValueError("ambiguous cell")
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
        elif self.out.names(data):
            raise ValueError("target outside table")

    def handle_endtag(self, tag):
        if tag in ("th", "td"):
            if self.cell is None:
                raise ValueError("missing cell")
            self.row.append((tag, "".join(self.cell).strip()))
            self.cell = None
        if tag == "tr":
            if self.row is None or self.cell is not None:
                raise ValueError("incomplete row")
            values = [v for _, v in self.row]
            if values and all(k == "th" for k, _ in self.row):
                self.table.append((self.line, values))
            elif self.out.names("\x00".join(values)):
                if len(self.table) not in (1, 2):
                    raise ValueError("missing header")
                header, cols = self.table[0]
                check_header(cols, self.out)
                if "..." in cols or "..." in values:
                    raise ValueError("truncated display")
                extra = {}
                if len(self.table) == 2:
                    units = self.table[1][1]
                    if len(units) != len(cols) or labelled(units):
                        raise ValueError("ambiguous units")
                    extra["units"] = units
                self.out.row(self.line, header, cols, values, **extra)
            self.row = None
        if tag == "table":
            if self.row is not None:
                raise ValueError("incomplete table")
            self.table = None


def html_table(text, out):
    parser = HTMLRows(out)
    parser.feed(text)
    parser.close()
    if parser.table is not None:
        raise ValueError("unclosed table")


def fixed_width(text, out):
    """Use published byte ranges, rejecting any unaccounted data bytes."""
    lines = text.splitlines()
    start = next(i for i, s in enumerate(lines) if s.split()[:4] == ["Bytes", "Format", "Units", "Label"])
    spec = []
    for i in range(start+2, len(lines)):
        if re.fullmatch("-+", lines[i]):
            break
        m = re.match(r" *([0-9]+)(?:- *([0-9]+))? +\S+ +\S+ +(\S+)", lines[i])
        if not m:
            raise ValueError("invalid column definition")
        left, right = int(m[1])-1, int(m[2] or m[1])
        if left < (spec[-1][1] if spec else 0) or right <= left:
            raise ValueError("invalid ranges")
        spec.append((left, right, m[3]))
    cols = [name for _, _, name in spec]
    check_header(cols, out, explicit=True)
    for n, line in enumerate(lines[i+1:], i+2):
        if not out.names(line):
            continue
        raw = line.encode()
        values = [raw[l:r].decode().strip() for l, r, _ in spec]
        if "".join(line.split()) != "".join("".join(values).split()):
            raise ValueError("unaccounted bytes")
        out.row(n, start+3, cols, values)


def text_table(lines, i, out):
    """Recognise a delimited or whitespace table at a paragraph boundary."""
    head = lines[i].lstrip("# ").strip()
    if i+1 >= len(lines) or not head:
        return i
    delim = next((d for d in ("|", "\t", ",") if d in head and d in lines[i+1]), " ")
    markdown = delim == "|" and re.fullmatch(r"[ |:\t-]+", lines[i+1])
    if not markdown and (not LABEL.search(head.replace('"', "").replace(delim, " ")) or out.names_in(head)):
        return i
    if delim == " " and not re.fullmatch(r'[\w."\[\]()/+-]+(?:\s+[\w."\[\]()/+-]+)*', head):
        return i
    cols = fields(head, delim)
    if not markdown and (not labelled(cols) or any(len(k) > 80 for k in cols)
                         or any(re.search(r"[<>\[\]`]", k) for k in cols)):
        return i
    j = i + 1
    if markdown:
        if len(fields(lines[j], "|")) != len(cols):
            raise ValueError("wrong ruler")
        j += 1
    elif delim == " " and not (re.search(r"\s{2,}", head) or
            re.fullmatch(r"(?i)(?:star|target|name|object|planet|pl|tic|koi|kic|id|host)(?:_\w+)?", cols[0])):
        return i
    while j < len(lines) and lines[j].strip():
        row = lines[j]
        if (delim != " " and delim not in row) or row.startswith(("#", "```", "~~~")):
            break
        if delim == " " and re.match(r"\d{4}-\d\d-\d\d ", row):
            break
        if out.names(row):
            check_header(cols, out, explicit=bool(markdown))
            extra = {}
            if len(cols) == 1:
                values = fields(row, ",")
            else:
                values = fields(row, delim)
            if delim == " " and len(values) != len(cols):
                # Data-frame displays may put an unnamed index before the ID.
                if re.match(r"^\s+object_id\s+", lines[i]) and values[0].isdigit():
                    extra["unlabelled_first"] = values.pop(0)
                # A space may belong to an ID, even in a non-leading column.
                width = len(values)-len(cols)+1
                if width > 1:
                    candidates = []
                    for pos in range(len(cols)):
                        name = " ".join(values[pos:pos+width])
                        if any(k in out.keys and a == 0 and b == len(name)
                               for k, _, a, b in out.names_in(name)):
                            candidates.append((pos, name))
                        elif (width == 2 and re.fullmatch(r"(?i)(TIC|KIC|EPIC|TOI|KOI)", values[pos])
                              and out.names(name) and "_" in name):
                            candidates.append((pos, name))
                    if len(candidates) != 1:
                        raise ValueError("ambiguous whitespace fields")
                    pos, name = candidates[0]
                    values[pos:pos+width] = [name]
            if not out.names("\x00".join(values)):
                raise ValueError("identifier crosses columns")
            out.row(j+1, i+1, cols, values, **extra)
        j += 1
    return j


def blocks(text, out, *, output=False):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        if fence := re.match(r"^\s*(`{3,}|~{3,})", lines[i]):
            j = i+1
            while j < len(lines) and not re.fullmatch(r"\s*"+fence[1]+fence[1][0]+r"*\s*", lines[j]):
                j += 1
            if j == len(lines):
                raise ValueError("unclosed code fence")
            out.block(i+1, "\n".join(lines[i:j+1]))
            i = j+1
            continue
        end = text_table(lines, i, out)
        if end > i:
            i = end
            continue
        j = i+1
        while j < len(lines) and lines[j].strip():
            if re.match(r"^\s*(?:#{1,6}\s|```|~~~|[-*+]\s|\|)", lines[j]):
                break
            if re.match(r"^\s+object_id\s+", lines[j]) or (
                    j+1 < len(lines) and "|" in lines[j] and re.fullmatch(r"[ |:\t-]+", lines[j+1])):
                break
            j += 1
        paragraph = "\n".join(lines[i:j])
        if out.names(paragraph):
            if (lines[i].lstrip().startswith("|") or re.match(r"^\s*[-*+] .*\|.*\|", lines[i])
                    or j-i > 1 and all("|" in l for l in lines[i:j])):
                raise ValueError("unlabelled pipe row")
            # A notebook stream can start with the previous display's
            # dimensions before a sequence of independent status lines.
            if output and re.fullmatch(r"\[\d+ rows x \d+ columns\]", lines[i]):
                i += 1
                continue
            if output and j-i > 1 and all(out.names_in(l) for l in lines[i:j]):
                for n in range(i, j):
                    out.block(n+1, lines[n])
            elif output and re.search(r"\\\s*$", lines[i]):
                raise ValueError("wrapped output table")
            else:
                out.block(i+1, paragraph)
        i = j


def python_blocks(text, out):
    """Group top-level Python statements, keeping docstrings, bracketed
    expressions and indented bodies intact. Never import or execute the file.
    """
    starts = []
    depth, new = 0, True
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.INDENT:
                depth += 1
            elif tok.type == tokenize.DEDENT:
                depth -= 1
            elif tok.type == tokenize.NEWLINE:
                new = True
            elif tok.type not in (tokenize.NL, tokenize.ENDMARKER):
                if new and not depth and tok.start[1] == 0 and tok.string not in ("elif", "else", "except", "finally"):
                    starts.append(tok.start[0]-1)
                if tok.type != tokenize.COMMENT:
                    new = False
    except (tokenize.TokenError, SyntaxError) as e:
        raise ValueError("unreadable Python block") from e
    lines = text.splitlines()
    for i, j in zip(starts, starts[1:]+[len(lines)]):
        out.block(i+1, "\n".join(lines[i:j]).rstrip("\n"), single=True)


def notebook(text, out):
    """Walk cell strings in JSON order. Map decoded lines back to the
    physical source string, including notebooks saved on one long line.
    """
    doc = json.loads(text, object_pairs_hook=code_files._object)
    if not isinstance(doc, dict) or not isinstance(doc.get("cells"), list):
        raise ValueError("no cells")

    def strings():
        pos, line = 0, 1
        while (start := text.find('"', pos)) >= 0:
            line += text.count("\n", pos, start)
            _, pos = json.decoder.scanstring(text, start+1)
            yield line

    positions = strings()

    def visit(node, cell=None, key=None, code=False):
        if isinstance(node, dict):
            for k, value in node.items():
                next(positions)
                if node is doc and k == "cells":
                    for n, item in enumerate(value, 1):
                        visit(item, n)
                else:
                    visit(value, cell, k, node.get("cell_type") == "code")
        elif cell and key in ("source", "text", "text/plain", "text/html") and isinstance(node, (str, list)):
            parts = [node] if isinstance(node, str) else node
            if not all(isinstance(p, str) for p in parts):
                raise ValueError("non-text cell")
            mapping = []
            new_line = True
            for part in parts:
                line = next(positions)
                for piece in part.splitlines(keepends=True):
                    if new_line:
                        mapping.append(line)
                    new_line = piece.endswith(("\r", "\n"))
            body = "".join(parts)
            if not out.names(body):
                return
            before = len(out.entries)
            if key == "text/html":
                html_table(body, out)
            elif key == "source" and code:
                python_blocks(body, out)
            else:
                blocks(body, out, output=key != "source")
            if len(out.entries) == before:
                raise ValueError("incomplete notebook match")
            for entry in out.entries[before:]:
                entry.update(cell=cell, field=key, cell_line=entry["line"])
                for k in ("line", "header_line"):
                    if k in entry:
                        if entry[k] > len(mapping):
                            raise ValueError("unknown line ending")
                        entry[k] = mapping[entry[k]-1]
        elif isinstance(node, list):
            for value in node:
                visit(value, cell)
        elif isinstance(node, str):
            next(positions)
            if cell and out.names(node):
                raise ValueError("unhandled cell data")

    visit(doc)


def collect(text, path, hit, keys, names_in, email):
    out = Matches(keys, names_in, email)
    body = (hit.get("excerpt") or "").strip()
    if title := hit.get("title"):
        if body == title:
            return None
        body = body.removeprefix(title+"\n")
    snippet = out.names(body)
    if not snippet:
        return None
    if sum(k.startswith("TIC ") for k in snippet) > 1:
        return None  # conflicting primary identities in a single hit
    ext = Path(path).suffix.lower()
    if ext in (".csv", ".tsv", ".psv", ".rdb", ".ecsv"):
        table(text, ext, out)
    elif ext in (".jsonl", ".ndjson"):
        for i, line in enumerate(io.StringIO(text), 1):
            if line.strip():
                objects(line, out, i)
    elif ext == ".json":
        objects(text, out)
    elif ext == ".ipynb":
        notebook(text, out)
    elif ext in (".yaml", ".yml"):
        yaml_list(text, out)
    elif ext in (".html", ".shtml", ".htm"):
        html_table(text, out)
    elif ext == ".py":
        python_blocks(text, out)
    elif ext in (".txt", ".dat") and "Byte-by-byte Description" in text:
        fixed_width(text, out)
    elif ext not in (".xml", ".svg"):
        blocks(text, out)
    return out.result(snippet)
