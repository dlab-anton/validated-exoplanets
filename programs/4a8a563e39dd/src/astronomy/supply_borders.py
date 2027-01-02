"""What a file says of our star, cut only at the file's own borders, where no stricter rule of supply_formats could cut it (card 404).
A table without certain names of its columns shows its first lines as they stand and the whole rows of the star, a file too long for one page the
whole lines of the star under the lines they belong to, and a large JSON or XML file the smallest whole records that name the star under the names
of their parents. Nothing is guessed: every text is copied, what was left out is named, and a note says what the file itself does not explain."""
import csv
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

import prior
import supply_formats as fmt
import zenodo_files as z
from supply_formats import Missing

PAGE = z.MAX_PASSAGE-1500    # room for the addresses and the note
DATA = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
SHEETS = z.TABLES | {".dat", ".mrt", ".rdb", ".tbl", ".tab"}
STATEMENT = re.compile(r"(?i)\b(?:insert\s+into|create\s+table|copy\s+\S+\s*\()")


class Star:
    """Our star under all its names, also with the letter of a planet behind it as in "toi-2104b"."""
    def __init__(self, target):
        self.target = target
        numbered = [fr"(?<![A-Za-z0-9])(?:{'KOI|K' if c == 'KOI' else c})[ _-]?0*{n}(?:\.\d+|[ _-]?[b-i])?(?![A-Za-z0-9]|\.\d)" for c, ids in target.ids.items() for n in ids]
        named = [r"(?<![\w.])"+re.escape(v)+r"(?: ?[b-i])?(?!\w|\.\d)" for v in target.names if re.search(r"[A-Za-z]", v)]
        self.words = re.compile("|".join([*numbered, *named]), re.I)
        self.number = re.compile("|".join(fr"(?<![\w.])0*{n}(?:\.\d+)?(?!\w|\.\d)" for ids in (*target.ids.values(), target.gaia) for n in ids if len(n) > 5) or r"(?!)")

    def __call__(self, text):
        """Whether these words name the star. A bare number counts only if it is long enough to be no other number."""
        return any(self.target.signal == "*" or not (m := re.search(r"\.(\d+)$", w[0])) or m[1] == self.target.signal for w in self.words.finditer(text)) or bool(self.number.search(text))


def _touched(text, target, tag):
    """The lines that a hit stands in, or none where its words stand in the file more than once or not at all."""
    try:
        return sorted({i for a, b in fmt.places(text, target.body, tag) for i in range(a, b+1)})
    except Missing:
        return []


def _deep(line):
    return len(line)-len(line.lstrip())


def _belongs(lines, i, ext):
    """The lines that a line belongs to or that belong to it: what stands indented below it, the lines above it that are indented less, the heading,
    the names of the columns of its table, and the beginning of its statement."""
    out, deep = {i}, _deep(lines[i])
    if ext in SHEETS:
        return out
    below = i+1
    while below < len(lines) and lines[below].strip() and _deep(lines[below]) > deep:
        out.add(below)
        below += 1
    if below > i+1 and below < len(lines) and re.match(r"\s*[\])}]", lines[below]):
        out.add(below)
    inner = deep
    for j in range(i-1, -1, -1):
        if not inner:
            break
        if lines[j].strip() and _deep(lines[j]) < inner:
            out.add(j)
            inner = _deep(lines[j])
    if ext in (".md", ".rst", ".txt", "", ".markdown"):
        level = 7
        for j in range(i, -1, -1):
            if (m := re.match(r"(#{1,6})\s+\S", lines[j])) and len(m[1]) < level:
                out.add(j)
                level = len(m[1])
        if "|" in lines[i]:
            first = i
            while first and "|" in lines[first-1]:
                first -= 1
            out.update(range(first, min(first+2, i)))
    if ext == ".sql" or STATEMENT.search(lines[i]):
        start = next((j for j in range(i, -1, -1) if STATEMENT.search(lines[j])), None)
        if start is not None:
            out.update(j for j in range(start, i) if not any(lines[k].lstrip().startswith("(") and re.search(r"\bvalues\b", "\n".join(lines[start:k]), re.I) for k in range(start, j+1)))
    if ext == ".tex":
        start = next((j for j in range(i, -1, -1) if re.search(r"\\begin\{(?:deluxetable|longtable|tabular|table|sidewaystable)\*?\}", lines[j])), None)
        if start is not None and not any(r"\end{tab" in x or r"\end{deluxe" in x or r"\end{long" in x for x in lines[start:i]):
            out.update(range(start, next((j for j in range(start, i) if "&" in lines[j] and any(DATA.fullmatch(c.strip(" $\\")) for c in lines[j].split("&"))), i)))
    return out


def _fits(lines, chosen):
    cut = [(a, b) for a, b in fmt.spans(i+1 for i in chosen if not prior.EMAIL_RE.search(lines[i])) if "".join(lines[a-1:b]).strip()]
    return cut if cut and sum(len(lines[i-1])+1 for a, b in cut for i in range(a, b+1))+150*len(cut) <= PAGE else None


def _sentence(lines, a, b):
    """The lines from the beginning of the sentence of line a to the end of the sentence of line b, within their paragraph."""
    while a and lines[a-1].strip() and not re.search(r"[.!?:][\"')\]]*\s*$", lines[a-1]):
        a -= 1
    while b+1 < len(lines) and lines[b].strip() and lines[b+1].strip() and not re.search(r"[.!?][\"')\]]*\s*$", lines[b]):
        b += 1
    return range(a, b+1)


def rows(text, target, tag, name):
    """Whole lines of a file with what they belong to, as one-based spans."""
    ext, lines, star = Path(name).suffix.lower(), text.split("\n"), Star(target)
    at = int(tag[1:])-1 if re.fullmatch(r":\d+", tag) else None
    touched = [at] if at is not None and at < len(lines) and star(lines[at]) else _touched(text, target, tag)
    own = [i for i in touched if star(lines[i])] or [i for i, line in enumerate(lines) if len(line) <= PAGE and star(line) and target.anchored(line)]
    if own and not (own := [i for i in own if not prior.EMAIL_RE.search(lines[i])]):
        raise Missing("the star's lines hold a mail address", 1)
    if not own:
        raise Missing("surroundings do not name the star" if touched else "window lost or repeated", 1)
    table = ext in SHEETS
    wordy = sum(len(re.findall(r"[a-z]{2,}", lines[i])) for i in own) > 6*len(own)
    top = []
    if table or ext in (".txt", "") and not wordy:    # the first lines, with what the file says of itself before its first row
        said = next((i for i, line in enumerate(lines) if line.strip() and not line.lstrip().startswith(("#", "%", "\\", "|"))), 0)
        top = [*range(said), *[i for i in range(said, len(lines)) if lines[i].strip()][:3]]
    said = [i for i in range(min(own)) if re.match(r"\s*[-=]{4,}\s*$", lines[i])]
    if said and re.search(r"(?i)byte-by-byte description", "\n".join(lines[:said[-1]])):    # a table in the form of CDS or AAS explains its columns above its first rule of data
        top = range(said[-1]+1)
    alone = all(len([c for c in re.split(r"[,;|\t]", lines[i]) if c.strip()]) < 3 for i in own) and table    # one value to a line: the star's lines say nothing without those beside them
    choices = [[*top, *touched]] if alone and touched else []
    if ext in (".txt", ".md", ".rst", "", ".tex") and wordy:
        choices.append([*top, *(j for i in own for k in _sentence(lines, i, i) for j in _belongs(lines, k, ext))])
    choices.append([*top, *(j for i in own for j in _belongs(lines, i, ext))])
    if touched and len(own) > 1:
        choices.append([*top, *(j for i in own if i in touched or target.anchored(lines[i]) for j in _belongs(lines, i, ext))])
    for chosen in choices:
        if cut := _fits(lines, chosen):
            return cut
    raise Missing("surroundings larger than one page", 1)


def named_cells(text, target, tag, name):
    """The rows of our star in a table too wide for one page, each value behind the name of its column and without the empty ones."""
    lines, star = text.split("\n"), Star(target)
    delimiter = {".tsv": "\t", ".tab": "\t", ".rdb": "\t", ".psv": "|"}.get(Path(name).suffix.lower(), ",")
    first = next((i for i, line in enumerate(lines) if line.strip() and not line.startswith("#")), 0)
    header, *_ = csv.reader([lines[first]], delimiter=delimiter)
    at = int(tag[1:])-1 if re.fullmatch(r":\d+", tag) else None
    out = []
    for i in [at] if at is not None and at < len(lines) and star(lines[at]) else [i for i in _touched(text, target, tag) if star(lines[i])]:
        cells = next(csv.reader([lines[i]], delimiter=delimiter))
        if len(cells) != len(header) or not any(re.search("[A-Za-z]", h) for h in header) or any(DATA.fullmatch(h) for h in header):
            raise Missing("ambiguous row width or repeated header")
        out.append(f"line {i+1}: "+" ; ".join(f"{h} = {v}" for h, v in zip(header, cells) if v.strip()))
    shown = prior.strip_emails("\n".join(out))
    if not out or len(shown) > PAGE:
        raise Missing("surroundings larger than one page", 1)
    return shown


def in_a_table(page, target):
    """Whether a printed page has a row of our star under its bare number, as "4402.01" in a table that speaks of TOIs."""
    return any(_own_row(line, page, target) for line in page.split("\n"))


def _own_row(line, page, target):
    m = re.match(r"\s*0*(\d+)(\.\d\d?| [b-i])?(?![\w.])", line)
    return bool(m) and any(m[1] in ids and (len(m[1]) > 6 or bool(m[2]) and re.search(fr"\b{cat}s?\b", page)) for cat, ids in target.ids.items())


def of_pages(text, pages, target, rows_of_others=True):
    """The printed pages of a paper as spans: whole, or without the rows that its tables give to other stars, so that captions, names of columns, notes
    and the rows of our star remain. Where they are too many for one page of ours, those that share most words with the hit."""
    star, keep, n = Star(target), {}, 0
    sheets = text.split("\f")
    hit = set(re.findall(r"[\w.]{4,}", target.body))
    lines = text.split("\n")
    for i, line in enumerate(lines):
        n += line.count("\f")
        if n in pages:
            keep.setdefault(n, []).append(i)
    if not rows_of_others:
        for n, mine in keep.items():
            own = {i for i in mine if star(lines[i]) or _own_row(lines[i].lstrip("\f"), sheets[n], target)}
            beside = {j for i in own for j in (i-1, i, i+1)}    # a row may be printed on two lines, its errors above or below it
            keep[n] = [i for i in mine if i in beside or sum(bool(DATA.match(w)) for w in lines[i].split()) < 3]
    order = sorted(keep, key=lambda n: (-len(hit & set(re.findall(r"[\w.]{4,}", sheets[n]))), n))
    for most in range(len(order), 0, -1):
        if cut := _fits(lines, [i for n in order[:most] for i in keep[n]]):
            return cut
    return None


def _left(node):
    return f"[left out: {'a list' if isinstance(node, list) else 'an object'} of {len(node)} entries]"


def json_part(text, target, path=""):
    """The smallest whole records of a JSON file that name the star, each under its parents with what these say in single values. Of a list only the
    first entry, which may hold the names of the columns, and the entries of the star. What stands at the path of the hit is always there, whole."""
    star = Star(target)
    try:
        tree = json.loads(text)
    except ValueError:
        try:
            tree = [json.loads(x) for x in text.split("\n") if x.strip()]
        except ValueError as e:
            raise Missing("no valid JSON") from e
    def says(key, v):
        return isinstance(v, str) and star(v) or isinstance(v, (str, int)) and not isinstance(v, bool) and target.cell(str(key), str(v)) or star(str(key))
    def single(v):
        return not isinstance(v, (dict, list)) or not v or isinstance(v, list) and all(isinstance(x, (str, int, float, type(None))) for x in v)
    memo = {}
    def holds(node, key=""):
        if not isinstance(node, (dict, list)):
            return says(key, node)
        if id(node) not in memo:
            items = node.items() if isinstance(node, dict) else ((key, v) for v in node)
            memo[id(node)] = any(holds(v, k) or isinstance(node, dict) and star(str(k)) for k, v in items)
        return memo[id(node)]
    def below(path, key):
        """What is left of the path of the hit under this key, or None beside it."""
        return path[len(key)+1:] if path and (path+".").startswith("."+key+".") else None
    def view(node, key, level, path):
        if path == "" and holding:
            return node
        items = list(node.items()) if isinstance(node, dict) else [(key, v) for v in node]
        names = [str(k) for k, _ in items] if isinstance(node, dict) else list(map(str, range(len(node))))
        on = [below(path, name) for name in names]
        mine = [on[i] is not None or level < 3 and (isinstance(v, (dict, list)) and holds(v, k) or isinstance(node, dict) and star(str(k))) for i, (k, v) in enumerate(items)]
        here = any(says(k, v) for k, v in items if not isinstance(v, (dict, list)))    # the record itself, and not only one below it
        if isinstance(node, list):
            if here and level < 3 and not any(x is not None for x in on) and (level < 1 or not any(isinstance(v, str) and star(v) for v in node[1:])):
                return node
            kept = [(i, v) for i, v in enumerate(node) if not i or mine[i] or level < 3 and says(key, v)]
            out = [view(v, key, level, on[i]) if isinstance(v, (dict, list)) and mine[i] else v if single(v) or level < 1 else _left(v) for i, v in kept]
            return [*out, f"[left out: {len(node)-len(kept)} other entries of this list]"] if len(kept) < len(node) else out
        out, left = {}, 0
        # Lists of one length beside each other are the columns of a table: what stands at the place of the star in each of them is its row.
        sizes = {len(v) for v, own in zip(node.values(), mine) if own and isinstance(v, list) and len(v) > 1}
        columns = {k: v for k, v in items if isinstance(v, list) and len(v) in sizes and sum(isinstance(w, list) and len(w) == len(v) for w in node.values()) > 2}
        if columns and not any(x is not None and k not in columns for x, (k, _) in zip(on, items)):
            at = sorted({(len(v), i) for k, v in columns.items() for i, x in enumerate(v) if not isinstance(x, (dict, list)) and says(k, x)})
            if at:
                out = {k: v for k, v in items if not isinstance(v, (dict, list)) or single(v) and len(v) not in sizes and level < 2}
                return out | {f"[entry {i} of each list of {size} entries]": {k: v[i] for k, v in columns.items() if len(v) == size} for size, i in at}
        for i, ((k, v), own) in enumerate(zip(items, mine)):
            if own and isinstance(v, (dict, list)) and (on[i] is not None or holds(v, k)):
                out[k] = view(v, k, level, on[i])
            elif own or not isinstance(v, (dict, list)) or here and level < 1 or single(v) and level < 2:
                out[k] = v
            else:
                left += 1
        return out | {"[left out]": f"{left} other entries of this record with lists or records of their own"} if left else out
    holding = bool(path)
    if not isinstance(tree, (dict, list)) or not holds(tree) and not star(path):
        raise Missing("surroundings do not name the star", 1)
    for level in range(4 if path else 3):
        shown = json.dumps(view(tree, "", level, path or None), ensure_ascii=False, indent=1)
        if len(shown) > 4*PAGE:    # white space and brackets are less than that
            continue
        shown = prior.strip_emails(shown)
        shown = re.sub(r"\[\n\s*([^\[\]{}]*?)\n\s*\]", lambda m: "["+re.sub(r"\n\s*", " ", m[1])+"]", shown)    # a row of values on one line
        if len(shown) <= PAGE and not prior.EMAIL_RE.search(shown):
            return shown
    raise Missing("surroundings larger than one page", 1)


def xml_part(text, target):
    """The smallest whole elements of an XML file that name the star and say more than the name, under the names of their parents."""
    if re.search(r"<!(?:DOCTYPE|ENTITY)", text):
        raise Missing("unsafe or large XML")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        raise Missing("invalid XML") from e
    star, parent = Star(target), {c: p for p in root.iter() for c in p}
    found = []
    for leaf in root.iter():
        if not (star(leaf.text or "") or any(star(v) or target.cell(k, v) for k, v in leaf.attrib.items()) or target.cell(leaf.tag, leaf.text or "")):
            continue
        top = leaf
        while top in parent and len([x for x in top.iter() if (x.text or "").strip() or x.attrib]) < 3:
            top = parent[top]
        while top in parent and top.tag in ("planet", "star", "binary"):    # a planet of a system stands with its star
            top = parent[top]
        if top not in found:
            found.append(top)
    if not found:
        raise Missing("surroundings do not name the star", 1)
    out = []
    for e in found:
        path, p = [], e
        while p in parent:
            p = parent[p]
            path.insert(0, p.tag)
        out.append("".join(f"<{t}> " for t in path)+ET.tostring(e, encoding="unicode").strip())
    shown = prior.strip_emails("\n".join(out))
    if len(shown) > PAGE or prior.EMAIL_RE.search(shown):
        raise Missing("surroundings larger than one page", 1)
    return shown


def _note(name, reason, kind):
    why = {"uncertain header": "No line of this file is certain to hold the names of its columns", "no header": "No line of this file is certain to hold the names of its columns",
           "no description of the columns": "Nothing beside this file describes its columns",
           "ambiguous row width or repeated header": "The rows of this file are not all as long as its first line"}.get(reason, "")
    if m := re.match(r"(?:legend missing for|undefined binary column) (.+)", reason):
        why = f"Nothing beside this file explains its column {m[1]}"
    what = dict(json="Shown are the whole records that name the star, under the names of their parents", xml="Shown are the whole elements that name the star, under the names of their parents",
                wide="Shown are the whole rows that name the star, each value behind the name of its column, without the empty ones",
                table="Shown are its first lines as they stand and the whole rows that name the star", lines="Shown are the whole lines that name the star and the lines they belong to")[kind]
    return f"{Path(name).name}: "+". ".join(filter(None, (why, what)))+"."


def part(name, url, raw, target, tag="", docs=(), reason=""):
    """Material for the shelf, as supply_formats gives it, with a note of the program in front."""
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
        raw = text.encode()
    if "\x00" in text:
        raise Missing("binary original", 1)
    ext, note = Path(name).suffix.lower(), lambda kind: ("note of the program", _note(name, reason, kind).encode(), [(1, 1)])
    whole = lambda kind, shown: [note(kind), (url+"#"+kind, shown.encode(), [(1, shown.count("\n")+1)]), *docs]
    if ext in z.OBJECTS or ext in (".json", ".jsonl", ".ipynb", ".geojson"):
        try:
            return whole("json", json_part(text, target, tag[1:] if tag.startswith(":.") else ""))
        except Missing:
            pass
    if ext == ".xml":
        return whole("xml", xml_part(text, target))
    if ext in (".html", ".htm", ".pdf") or name.lower().endswith(".pdf.txt"):
        raise Missing("surroundings larger than one page", 1)
    try:
        cuts = rows(text, target, tag, name)
    except Missing:
        if ext not in SHEETS:
            raise
        return whole("wide", named_cells(text, target, tag, name))
    return [note("table" if ext in SHEETS else "lines"), (url, raw, cuts), *docs]
