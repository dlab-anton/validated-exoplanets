"""Select verbatim, one-based source intervals. Ambiguity is a supply failure."""
from bisect import bisect_left, bisect_right
import csv
import html
import io
import re
from typing import NamedTuple
from xml.etree import ElementTree as ET

import questions
import zenodo_files as z


class Missing(ValueError):
    def __init__(self, reason, cause=3):
        super().__init__(reason)
        self.cause = cause


def fold(text):
    return " ".join(text.split())


def spans(lines):
    result = []
    for i in sorted(set(lines)):
        if result and result[-1][1]+1 == i:
            result[-1] = result[-1][0], i
        else:
            result.append((i, i))
    return result


GAIA_COLUMNS = {"GAIA", "GAIAID", "SOURCEID", "GAIASOURCEID", "GAIADR2", "GAIADR3", "DR2SOURCEID", "DR3SOURCEID", "GAIADR2ID", "GAIADR3ID",
                "GAIADR2SOURCEID", "GAIADR3SOURCEID"}


class Target:
    """Identifiers must be complete and in a name field, never a numerical coincidence."""
    def __init__(self, star, signal, hit):
        self.signal = signal
        self.body = z.body(hit)
        self.names = {str(v).strip() for v in star.get("names", []) if v}
        self.folded = fold(self.body)
        self.names.add("TIC "+str(star["tic"]))
        self.ids = {}
        self.patterns = []
        self.gaia = {m[1] for name in self.names if (m := re.fullmatch(r"Gaia DR[23] (\d+)", name))}
        for name in sorted(self.names):
            m = re.fullmatch(r"(TIC|KIC|EPIC|KOI|TOI|Kepler|K2)[ -]?(\d+)", name, re.I)
            if re.fullmatch(r"Gaia DR[23] \d+",name):
                self.patterns.append(re.compile(r"(?<!\w)"+re.escape(name)+r"()(?!\w)", re.I))
            if m:
                cat, num = m[1].upper(), str(int(m[2]))
                self.ids.setdefault(cat, set()).add(num)
                prefix = "(?:KOI|K)" if cat == "KOI" else cat
                self.patterns.append(re.compile(r"(?<!\w)"+prefix+r"[ -]?0*"+num+r"(?:\.(\d+))?(?!\w|\.\d)", re.I))

    def mentions(self, text):
        return any(self.allowed(m[1]) for p in self.patterns for m in p.finditer(text))

    def named(self, text):
        """As mentions, and also under any other name of the star, or where only its number stands, as in the cell of a table."""
        return self.mentions(text) or any(re.search(r"(?<![\w.])"+re.escape(v)+r"(?!\w|\.\d)", text, re.I) for v in self.names) or any(re.search(r"(?<![\w.])0*"+n+r"(?!\w|\.\d)", text) for ids in (*self.ids.values(), self.gaia) for n in ids)

    def allowed(self, suffix):
        return not suffix or self.signal == "*" or suffix == self.signal

    def cell(self, name, v):
        v = v.strip()
        if not v:
            return False
        col = re.sub("[^A-Z0-9]", "", name.upper())
        col = re.sub(r"^(?:KEPLER|KEP)", "", col)
        for cat, ids in self.ids.items():
            if col in (cat, cat+"ID", cat+"NAME", cat+"NUMBER", cat+"NUM"):
                m = re.fullmatch(r"0*(\d+)(?:\.(\d+))?", v)
                if m:
                    return m[1] in ids and self.allowed(m[2])
        if col in GAIA_COLUMNS and v in self.gaia:
            return True
        return v in self.names or any((m := p.fullmatch(v)) and self.allowed(m[1]) for p in self.patterns)

    def record(self, header, values):
        matched = False
        for name, value in zip(header, values):
            if re.fullmatch(r"(?i)(?:signal|signal_number|planet_number)",name) and value.isdecimal():
                if self.signal!="*" and int(value)!=int(self.signal):
                    return False
            if self.cell(name, value):
                matched = True
            elif value.strip() and re.sub("[^A-Z]", "", name.upper()) in {
                    c+s for c in self.ids for s in ("", "ID", "NAME")}:
                return False
        return matched

    def anchored(self, line):
        a, b = fold(line), self.folded
        if not a or not b:
            return False
        if a in b or b in a:
            return True
        # A search result holds several lines, and its edge may run through ours. What is left of it must still name our star.
        for first, second in ((a, b), (b, a)):
            n = next((n for n in range(min(len(a), len(b))-1, 0, -1) if first.endswith(second[:n])), 0)
            if n and self.named(second[:n]):
                return True
        return False


def speaks(value):
    """Whether a cell is said in plain words, as "candidate, not confirmed". A label or a mark needs its explanation."""
    return bool(re.search(r"(?<![\w-])[a-z]{2,},? [a-z]{2,}(?![\w-])", value)) and not re.search(r"(?i)\b(?:tier|class|type|grade|level|flag|code|group|category)\b", value)


def delimited(text, target, delimiter, tag="", legend="", path=""):
    lines = text.split("\n")
    first = next((i for i, v in enumerate(lines) if v.strip() and not v.startswith("#")), None)
    if first is None:
        raise Missing("no header")
    reader = csv.reader(io.StringIO("\n".join(lines[first:]), newline=""), strict=True, delimiter=delimiter)
    header = [v.strip().lstrip("\ufeff") for v in next(reader)]
    if (len(header) < 2 or not all(header) or len(set(header)) != len(header)
            or any(not re.search("[A-Za-z]", v) for v in header)):
        raise Missing("uncertain header")
    end = first + reader.line_num
    selected = list(range(1, end+1))
    cited = int(tag[1:]) if re.fullmatch(r":\d+", tag) else None
    found, own = [], []
    per_host = target.mentions(path.replace("_", " "))
    full = lambda cells: [v for v in map(fold, cells) if v not in ("", "None", "null", "nan", "NaN")]    # a row is printed without its empty columns
    printed = [" | ".join(full(row.split("|"))) for row in target.body.split("\n")]
    for values in reader:
        start, end = end+1, first+reader.line_num
        if not values:
            continue
        if len(values) != len(header) or values == header:
            raise Missing("ambiguous row width or repeated header")
        if cited and start != cited:
            continue
        line = "\n".join(lines[start-1:end])
        if target.record(header, values):
            own.append((start, end, values))
        if not per_host and not (target.anchored(line) or
                fold(" ".join(values)) in fold(target.body.replace("|", " ")) or " | ".join(full(values)) in printed):
            continue
        if not target.record(header, values):
            if not per_host or any(re.match("(?i)^(TIC|KIC|EPIC|TOI|KOI)", c) for c in header):
                continue
        found.append((start, end, values))
    if not found and len(own) == 1 and not target.named(target.body) and places(text, target.body, tag):
        found = own    # the search result was cut off before our row, and the file has only one
    if not found or (len(found) > 1 and not per_host and target.signal != "*"):    # a question about the whole star may rest on several of its rows
        raise Missing("row absent or ambiguous")
    docs = "\n".join(lines[:first])+"\n"+legend
    for a, b, values in found:
        for col, value in zip(header, values):
            if (value in ("0","1","Y","N") and re.search("confirmed|candidate|planet|false|pass|binary",col,re.I)
                    and col.casefold() not in docs.casefold()):
                raise Missing("undefined binary column "+col)
            if (value.strip() and not speaks(value) and re.search("flag|class|disp|tier|code|status|note|verdict|label|result", col, re.I)
                    and not re.search(r"(?i)(?<!\w)"+re.escape(col)+r"(?!\w)", docs)):
                raise Missing("legend missing for "+col)
        selected.extend(range(a, b+1))
    if per_host and not any(target.anchored("\n".join(lines[a-1:b])) for a,b,_ in found):
        raise Missing("unmatched file window")
    return spans(selected)


# CDS byte ranges are one-based and inclusive. AAS puts the same five
# fields above the data. https://journals.aas.org/mrt-standards/
BYTE_HEADER = re.compile(r"^\s*Byte-by-byte Description of files?\s*:\s*(.*)", re.I)


class ByteColumn(NamedTuple):
    start: int
    end: int
    format: str
    unit: str
    label: str
    explanation: str

    def value(self, raw):
        return raw[self.start:self.end].decode().strip()


def byte_columns(meta, start):
    """Read one CDS/AAS section. Return the columns and first line after the rule."""
    cols = []
    for i in range(start+1, len(meta)):
        line = meta[i]
        if cols and re.fullmatch(r"[-=]{4,}\s*", line):
            return cols, i+1
        if BYTE_HEADER.match(line):
            break
        m = re.fullmatch(r"\s*(\d+)(?:\s*-\s*(\d+))?\s+(\S+)\s+(\S+)\s+(\S+)\s*(.*)", line)
        if m:
            col = ByteColumn(int(m[1])-1, int(m[2] or m[1]), *m.groups()[2:])
            if col.start < 0 or col.end <= col.start or cols and cols[-1].end > col.start:
                break
            cols.append(col)
        elif cols and line.strip():
            if not line.startswith(" " * 10) or re.match(r"\s*\d+\s*-", line):
                break
            cols[-1] = cols[-1]._replace(explanation=cols[-1].explanation+" "+line.strip())
    raise Missing("uncertain byte columns")


def fixed(text, target, readme=None, name=""):
    """CDS or AAS byte-by-byte table, including units, comments and notes."""
    meta = (readme or text).split("\n")
    starts = [i for i,v in enumerate(meta) if BYTE_HEADER.match(v)
              and (not readme or name in v.split())]
    if len(starts) != 1:
        raise Missing("no unique byte description")
    cols, stop = byte_columns(meta, starts[0])
    rows = []
    for n,line in enumerate(text.split("\n"),1):
        if not readme and n <= stop:
            continue
        raw = line.encode()
        values = [c.value(raw) for c in cols]
        if target.record([c.label for c in cols], values) and target.anchored(line):
            rows.append(n)
    if not rows or len(rows) > 1 and target.signal != "*":
        raise Missing("no unique fixed-width row")
    if readme:
        return spans(rows)
    if re.search(r"(?i)\bnote\s*\(", "\n".join(meta[:stop])) and not any(
            re.match(r"(?i)note", v) for v in meta[stop:rows[0]-1]):
        raise Missing("note not found")
    while stop < len(meta) and (not meta[stop].strip() or re.match(r"(?i)note|^-{4}", meta[stop])):
        stop += 1
    return spans([*range(1,stop+1), *rows])


def tex(text, target):
    lines = text.split("\n")
    matches = []
    for start,v in enumerate(lines):
        if not re.search(r"\\begin\{(?:deluxetable|tabular)\*?\}", v):
            continue
        end = next((i for i in range(start+1,len(lines)) if re.search(
            r"\\end\{(?:deluxetable|tabular)\*?\}",lines[i])), None)
        if not end:
            continue
        block = lines[start:end]
        if any(r"\startdata" in x for x in block):
            split = next(i for i in range(start,end) if r"\startdata" in lines[i])
            tail = next((i for i in range(split,end) if r"\enddata" in lines[i]), None)
            if not tail or not any(r"\tablehead" in x for x in lines[start:split]):
                continue
        else:
            rules = [i for i in range(start,end) if re.search(r"\\(?:midrule|hline|bottomrule)",lines[i])]
            if len(rules)<2:
                continue
            split,tail = rules[-2:]
        head = " ".join(lines[start:split])
        if "&" not in head:
            continue
        col = re.search(r"\b(TIC|KOI|TOI|KIC|EPIC)\b",head.split("&")[0],re.I)
        for i in range(split+1,tail):
            cells = [s.strip() for s in lines[i].split("&")]
            if len(cells)<2 or not target.cell(col[1] if col else "", cells[0]):
                continue
            if not re.search(r"\\\\|\\cr",lines[i]):
                continue
            matches.append(spans([*range(start+1,split+2),i+1,*range(tail+1,end+2)]))
    if len(matches) != 1 or not (target.mentions(target.body) or any(
            re.search(r"(?<![0-9])0*"+n+r"(?![0-9])",target.body) for ids in target.ids.values() for n in ids)):
        raise Missing("no unique TeX table and row")
    return matches[0]


GAP = "\n[...]\n"    # stands where two pieces of a page do not meet
ELEMENT = re.compile(r"(?is)<(tr|p|li|h[1-6]|dt|dd|pre)\b[^>]*>(?:(?!<(?:\1|table)\b).)*?</\1>")


def _seen(markup):
    return " ".join(html.unescape(re.sub(r"(?s)<[^>]*>", " ", markup)).split())


def page(text, target):
    """What a web page shows at the place of a hit: each row, paragraph or item there from its first word to its last, with the heading above it and
    the names of the columns. Only whole ones, and one of them has to name our star."""
    spots, out, named = [], [], False
    for piece in re.split(r"…|\.{3}", target.body):
        if len(piece.strip()) >= 40:
            if text.count(piece.strip()) != 1:
                raise Missing("window lost or repeated", 1)
            a = text.index(piece.strip())
            spots.append((a, a+len(piece.strip())))
    heading, last = "", 0
    for m in ELEMENT.finditer(text):
        words = _seen(m[0])
        if GAP in text[last:m.end()]:    # between two pieces of the page nobody knows what heading or table began
            heading = ""
        last = m.end()
        if GAP in m[0]:
            continue
        if m[1].lower()[0] == "h":
            heading = words
        if not words or not any(m.start() < b and a < m.end() for a, b in spots):
            continue
        if m[1].lower() == "tr":
            words = " | ".join(_seen(c) for c in re.findall(r"(?is)<t[hd]\b.*?</t[hd]>", m[0]))
            opens = text.rfind("<table", 0, m.start())
            if opens < 0 or GAP in text[opens:m.start()]:
                continue
            head = re.search(r"(?is)<tr\b[^>]*>\s*<th\b.*?</tr>", text[opens:m.start()])
            head = " | ".join(_seen(c) for c in re.findall(r"(?is)<th\b.*?</th>", head[0])) if head else ""
            if head and head not in out:
                out.append(head)
        if heading and heading not in out:
            out.insert(max(0, len(out)-(m[1].lower() == "tr" and bool(out))), heading)
        named = named or target.named(words)
        if words not in out:
            out.append(words)
    shown = "\n".join(out)
    if not named:
        raise Missing("no complete target paragraph", 1)
    if len(shown) > z.MAX_PASSAGE-500:
        raise Missing("surroundings larger than one page", 1)
    return shown


def xml(text, target):
    if "<!" in text or len(text)>z.MAX_PASSAGE:
        raise Missing("unsafe or large XML")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        raise Missing("invalid XML") from e
    if root.tag=="system":
        ok = (any(target.cell("", n.text or "") for n in root.findall("name"))
              and any(p.find("period") is not None and p.find("list") is not None for p in root.iter("planet")))
    else:
        # Single NASA archive result, with field labels preserved.
        rows = root.findall(".//row")
        ok = len(rows)==1 and any(t.tag in ("hostname","tic_id") and target.cell(t.tag,t.text or "") for t in rows[0])
    if not ok or not target.mentions(target.body) or not target.mentions(text):
        raise Missing("unmatched XML system")
    return [(1,len(text.split("\n")))]


def prose(text, target, window=False):
    body = fold(target.body)
    if not body or fold(text).count(body)!=1:
        raise Missing("window lost or repeated",1)
    lines = text.split("\n")
    groups = []
    for block in re.finditer(r"(?:^|\n\s*\n)(\S[^\n]*(?:\n(?!\s*\n)[^\n]+)*)",text):
        para = block[1]
        if window:
            # The old window can end mid-paragraph. Require the target itself
            # in the intersection, and both paragraph boundaries in the original.
            full,part = fold(text),fold(para)
            lo = max(full.index(body),full.index(part))
            hi = min(full.index(body)+len(body),full.index(part)+len(part))
            if full.count(part)!=1 or hi<=lo or not target.mentions(full[lo:hi]):
                continue
        elif not target.mentions(para) or not (fold(para) in body or body in fold(para)):
            continue
        a = text.count("\n",0,block.start(1))+1
        b = a+para.count("\n")
        if window and (a==1 or b==len(lines)):
            continue
        if "|" in para or "\t" in para or re.search(r"(?m)^\s*\d+[,;]",para):
            raise Missing("possible table without certain header")
        groups.extend(range(a,b+1))
    if not groups:
        raise Missing("no complete target paragraph",1)
    if not window and target.mentions(lines[0]) and len(text)<=z.MAX_PASSAGE-500 and not re.search(
            r"(?m)^\s*(?:\||\d+[,;])", text):
        return [(1,len(lines))]
    return spans(groups)


def objects(text, target, lines_only):
    """Only complete, line-addressable JSON records. Never join fragments."""
    import json
    import code_files
    try:
        printed = json.loads(target.body)    # a record is printed without its lists and inner records, so it stands nowhere word for word
    except ValueError:
        printed = None
    printed = printed if isinstance(printed,dict) and len(printed) > 1 else {}
    def holds(obj):
        return bool(printed) and all(k in obj and type(obj[k]) is type(v) and obj[k] == v for k,v in printed.items())
    matches = []
    for i,line in enumerate(text.split("\n"),1):
        if not line.strip() or not (near := target.anchored(line)) and not (printed and line.lstrip().startswith("{")):
            continue
        raw = line.strip().removesuffix(",")
        try:
            obj = json.loads(raw,object_pairs_hook=code_files._object)
        except ValueError:
            continue
        if not isinstance(obj,dict) or not near and not holds(obj):
            continue
        pairs = [(k,str(v)) for k,v in obj.items() if isinstance(v,(str,int)) and
                 re.fullmatch(r"(?i)(?:(?:kic|tic|epic|koi|toi)(?:_?id|_?name)?|host(?:name)?|star|name|target)",k)]
        if pairs and target.record(*zip(*pairs)):
            matches.append(i)
    if not matches and not lines_only and len(text)<=z.MAX_BYTES:
        # A line containing the host field may belong to a multi-line object.
        # Require an isolated object with a direct name/ID field. Braces in
        # strings, adjacent objects and duplicate keys must never change a cut.
        pattern = re.compile(r'(?im)^[ \t]*"(tic|tic_id|hostname|host|star|name|target|epic|kic|toi|koi)"'
                             r'\s*:\s*("[^"\\]*"|[0-9]+)\s*,?\s*$')
        candidates = [m for m in pattern.finditer(text) if target.cell(m[1],str(json.loads(m[2])))
                      and target.anchored(m[0].strip())]
        if len(candidates)==1:
            m = candidates[0]
            span = code_files._json(text,m.start(),m.end(),False)
            if span:
                a,b = span
                left,right = text.rfind("\n",0,a)+1,text.find("\n",b)
                if right == -1:
                    right = len(text)
                if not text[left:a].strip() and text[b:right].strip() in ("",","):
                    return [(text.count("\n",0,a)+1,text.count("\n",0,b)+1)]
    if len(matches)!=1:
        raise Missing("no unique complete JSON record")
    if not lines_only:
        json.loads(text,object_pairs_hook=code_files._object)
    return spans(matches)


def places(text, body, tag=""):
    """Where the words of a hit stand in the file, as first and last line counted from 0. A hit may be a few cuttings joined by dots.
    Words that stand in several places count only where the hit's own address points."""
    words = [(m.start(), m[0]) for m in re.finditer(r"\S+", text)]
    whole, starts = " ".join(w for _, w in words), [0]
    for _, w in words:
        starts.append(starts[-1]+len(w)+1)
    at = int(tag[1:]) if re.fullmatch(r"[@:]\d+", tag) else None
    ends_of_lines = [m.start() for m in re.finditer("\n", text)]

    def found(piece):
        spots, i = [], whole.find(piece)
        while i >= 0:
            ends = []
            for j in (i, i+len(piece)-1):
                n = bisect_right(starts, j)-1
                ends.append(words[n][0]+j-starts[n])
            spots.append((ends[0], ends[1], bisect_left(ends_of_lines, ends[0]), bisect_left(ends_of_lines, ends[1])))
            if len(spots) > 1 and at is None:    # in two places already, and nothing says in which
                return None
            i = whole.find(piece, i+1)
        if len(spots) > 1 and at is not None:
            spots = [s for s in spots if (s[0] <= at <= s[1] if tag[0] == "@" else s[2] <= at-1 <= s[3])]
        return spots[0][2:] if len(spots) == 1 else None

    body = fold(body)
    pieces = [body] if body in whole else [p for p in re.split(r"\s*(?:\.{3}|…)\s*", body) if p]
    spots = [found(p) for p in pieces]
    if not spots or None in spots:
        raise Missing("window lost or repeated", 1)
    return spots


def pages_of(text, body):
    """The numbers of the printed pages that the words of a hit stand on, where another reading of the same file put the lines in another order:
    a page that has nine of ten of its words and numbers, the cut ends left aside, and is the only one."""
    pages, found = [set(re.findall(r"[\w.]{4,}", p)) for p in text.split("\f")], set()
    for piece in re.split(r"\f|…|\.{3}", body):
        words = re.findall(r"[\w.]{4,}", piece)[1:-1]
        if len(words) < 8:
            continue
        on = [n for n, p in enumerate(pages) if sum(w in p for w in words) >= .9*len(words)]
        if len(on) != 1:
            return []
        found.add(on[0])
    return sorted(found)


def values_only(body):
    """Whether the lines of a piece are mostly single values: a table whose columns were read one below the other."""
    lines = [x.split() for x in body.split("\n") if x.strip()]
    return 2*sum(len(x) == 1 for x in lines) > len(lines) > 4


def _block(lines, a, b):
    """The lines from one empty line to the next."""
    while a and lines[a-1].strip():
        a -= 1
    while b+1 < len(lines) and lines[b+1].strip():
        b += 1
    return a, b


def _text_parts(lines, a, b, target):
    """The sections around a place in a text, the largest first, then its paragraphs under their headings. Of a Markdown
    table the heading and the touched rows."""
    heads, fenced = [], False
    for i, line in enumerate(lines):
        if re.match(r"\s*(?:```|~~~)", line):
            fenced = not fenced
        elif not fenced and (m := re.match(r"(#{1,6})\s+\S", line)):
            heads.append((i, len(m[1])))
    above, level = [], 7
    for i, depth in reversed([h for h in heads if h[0] <= a]):
        if depth < level:
            above.insert(0, i)
            level = depth
    depths = dict(heads)
    parts = []
    for n, i in enumerate(above):
        end = next((j for j, depth in heads if j > i and depth <= depths[i]), len(lines))
        if b < end:
            parts.append([*(range(j, j+1) for j in above[:n]), range(i, end)])
    top, bottom = _block(lines, a, b)
    rows = [i for i in range(a, b+1) if re.search(r"\||\t|^\s*\d+[,;]", lines[i])]
    ranges = [range(j, j+1) for j in above]+[range(top, bottom+1)]
    if rows:
        first = rows[0]
        while first > top and "|" in lines[first-1]:
            first -= 1
        last = max(rows)
        ruled = first+1 <= last and "|" in lines[first] and re.fullmatch(r"[\s|:-]*-[\s|:-]*", lines[first+1])
        if not ruled or any("|" not in lines[i] for i in range(first, last+1)):
            return parts    # a table whose heading is not certain is never shown in part
        ranges = [range(j, j+1) for j in above]+[range(top, first+2), range(max(rows[0], first), max(b, last)+1)]
    return [*parts, ranges]


ENTRY = re.compile(r'\s*(?:"[^"\\]*"\s*:\s*)?(?:"[^"\\]*"|[-+.\w]+)\s*,?\s*')


def _code_parts(lines, a, b, target):
    """The blocks around a place in a file ordered by indentation, the largest first, each under the lines it belongs to."""
    def deep(i):
        return len(lines[i])-len(lines[i].lstrip())

    inner = min((deep(i) for i in range(a, b+1) if lines[i].strip()), default=0)
    above = []
    for i in range(a-1, -1, -1):
        if inner and lines[i].strip() and deep(i) < inner:
            above.insert(0, i)
            inner = deep(i)
    parts = []
    for n, i in enumerate(above):
        end = next((j for j in range(i+1, len(lines)) if lines[j].strip() and deep(j) <= deep(i)), len(lines))
        if end < len(lines) and re.match(r"\s*[\]})]", lines[end]):
            end += 1
        if b < end:
            parts.append([*(range(j, j+1) for j in above[:n]), range(i, end)])
            if n == len(above)-1 and all(ENTRY.fullmatch(lines[j]) for j in range(i+1, end-1)):
                # A plain list, one entry to a line. Every entry is complete in itself, so those about our star are all there is to show.
                parts.append([*(range(j, j+1) for j in above), *(range(j, j+1) for j in range(i+1, end) if a <= j <= b or target.named(lines[j]))])
    return parts or [[range(_block(lines, a, b)[0], _block(lines, a, b)[1]+1)]]


def _page_parts(lines, a, b, target):
    """The printed pages a place stands on."""
    while a and "\f" not in lines[a]:
        a -= 1
    while b+1 < len(lines) and "\f" not in lines[b+1]:
        b += 1
    return [[range(a, b+1)]]


PARTS = dict(text=_text_parts, code=_code_parts, pages=_page_parts, lines=lambda lines, a, b, target: [[range(a, b+1)]])


def around(text, target, tag, kind):
    """The complete surroundings of a hit in a file we hold, where no record could be cut out of it: the whole file, else the largest
    complete part that fits on a page. What fits on no page, or does not name our star, stays missing."""
    lines = text.split("\n")
    parts = [PARTS[kind](lines, a, b, target) for a, b in places(text, target.body, tag)]
    choices = [[range(len(lines))]]
    if all(parts):
        choices += [[r for p in parts for r in p[min(n, len(p)-1)]] for n in range(max(map(len, parts)))]
    for ranges in choices:
        cut = [(a, b) for a, b in spans(i+1 for r in ranges for i in r) if "".join(lines[a-1:b]).strip()]
        shown = "\n".join("\n".join(lines[a-1:b]) for a, b in cut)
        if len(shown) <= z.MAX_PASSAGE-500 and not questions.EMAIL_RE.search(shown):
            if not target.named(shown):
                raise Missing("surroundings do not name the star", 1)
            return cut
    raise Missing("surroundings larger than one page", 1)


def own_line(text, target, tag):
    """Of a list whose lines the deposit's own README explains, the one line of our star."""
    found = {i for a, b in places(text, target.body, tag) for i in range(a, b+1) if target.named(text.split("\n")[i])}
    if len(found) != 1:
        raise Missing("row absent or ambiguous")
    return spans(i+1 for i in found)
