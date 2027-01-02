"""What belongs to the words of a paper that a judge is shown: the caption, the header and the notes of a table of which only the row was cut out, and the
entries of the reference list for what is cited beside our star (card 404). Every line is copied from a text that is held here. For display only, never a vote."""
from bisect import bisect_left, bisect_right
from collections import deque
import contextlib
from functools import lru_cache
import json
from pathlib import Path
import re

import columns
import logical_rows
import passage_files
import prior
import supply_formats
import zenodo_files

TABLE = re.compile(r"(?s)\\begin\{(tabular[x*]?|longtable\*?|deluxetable\*?|supertabular)\}.*?\\end\{\1\}")
FLOAT = re.compile(r"(?s)\\begin\{((?:sideways|deluxe|long)?table\*?)\}.*?\\end\{\1\}")
RULE = re.compile(r"\\(?:hline|toprule|midrule|bottomrule|startdata|enddata)\b")
CITE = re.compile(r"\\[A-Za-z]*cite\w*\*?\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]+)\}")
NAMED = re.compile(r"(?<![\w.'’-])([A-Za-z][\w'’-]{2,})(?: et al\.?| (?:&|and) [A-Z][\w'’-]+)?,?\s{0,2}\(?((?:19|20)\d\d)([a-z]?)(?![\w.-])")
LIST = re.compile(r"(?m)^[^\S\n]*(?:\d+\.?\s*)?(?:references|bibliography|literature cited)[^\S\n]*$|\s{4}references[^\S\n]*$")
PRINTED = re.compile(r"(?m)^[^\S\n]*\f?Table \d+[.:] ")
RECORD = re.compile(r"10\.5281/zenodo\.(\d+)")
LISTED = "papers.json"    # {paper: [sha256 of each of its texts]} in the folder of passages of a batch
MOST, LONGEST, ALL = 12, 1200, 9000    # entries, characters of one entry, characters together: what a judge can read beside the row


@lru_cache(4)
def _read(path):
    return Path(path).read_bytes().decode("utf8", "replace")


@lru_cache(1)
def _originals(folder, changed):
    """{number on arXiv: texts of this paper that passages of any star were cut from, printed or typed}"""
    out = {}
    for path in sorted(Path(folder).glob("*-*.json")):
        for cut in json.loads(path.read_bytes())["cuts"]:
            if (m := re.match(r"https?://arxiv\.org/(?:abs|pdf|e-print)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?(?:#\S+\.(?:txt|tex))?$", cut["url"])):
                out.setdefault(m[1], set()).add(cut["sha256"])
    return {k: sorted(v) for k, v in out.items()}


def work(hit):
    """The paper of this hit: its number on arXiv, else its DOI."""
    for a in hit.get("addresses") or ():
        name = re.sub(r"(?:\.txt)?(?:@\d+)?$", "", str(a.get("part") or a.get("id") or "").removeprefix("text/"))
        arx = re.fullmatch(r"(?:arXiv:)?(\d{4}\.\d{4,5})(?:v\d+)?", name)
        if a.get("source") in ("paper", "papers_arxiv") and (arx or re.match(r"10\.\d+/", name)):
            return arx[1] if arx else name
        if a.get("source") == "paper" and (doi := re.search(r"(?i)\bdoi\b[:.\s/]*(?:org/)?(10\.\d{4,}/[^\s;,)\]]+)", hit.get("excerpt") or "")):    # known by author and year, and the note that cites it gives its DOI
            return doi[1].rstrip(".").lower()


def texts_of(name, home):
    """The files with the text of this paper that are held here. A batch carries its own list of them, since it is built without the shelf of papers."""
    folder = Path(passage_files.shelf()) if passage_files.enabled() else None
    if folder and (folder/LISTED).is_file():
        return [folder/sha for sha in json.loads((folder/LISTED).read_bytes()).get(name, ())]
    arx = re.fullmatch(r"\d{4}\.\d{4,5}", name)
    path = prior._local_paper_text(name if arx else None, home, None if arx else name)
    return [*filter(None, [path]), *((folder/sha for sha in _originals(str(folder), folder.stat().st_mtime_ns).get(name, ())) if folder and arx else ())]


def held(hit, star, home):
    """The texts of this paper that are held here, as (text, the lines of it that the passage shows): what the passage was cut from, then the text on the shelf."""
    key = hit.get("hash")
    receipt = passage_files.load(star, key, prior.hit_hash) if key and passage_files.enabled() else None
    if receipt:
        for cut in receipt["cuts"]:
            yield _read(str(Path(passage_files.shelf())/cut["sha256"])), {i for a, b in cut["lines"] for i in range(a, b+1)}
    if name := work(hit):
        yield from ((_read(str(p)), set()) for p in texts_of(name, home))


def shown_from(judged, bundle):
    """{paper: its files} for the papers of which the judges of this star saw more than the hit: what has to go along for a saved vote to be checked elsewhere."""
    hits, out = {h["hash"]: h for h in bundle.get("hits") or ()}, {}
    for f in judged.get("findings") or ():
        hit = hits.get(f.get("hash"))
        if not hit or not f.get("source_context") or not (name := work(hit)) or name in out:
            continue
        for home in prior.shelves():
            if any(x in f["source_context"] for x in beside(hit, bundle["star"], home, f.get("source_data"))):
                out[name] = texts_of(name, home)
                break
    return out


def _braced(text, at):
    """The words in the braces that open at this place."""
    deep = 0
    for i in range(at, min(len(text), at+6000)):
        deep += (text[i] == "{" and text[i-1] != "\\")-(text[i] == "}" and text[i-1] != "\\")
        if not deep:
            return text[at:i+1]


def _words(cell):
    """A cell of a header as it is printed, where it is plain words."""
    cell = re.sub(r"\\(?:multicolumn\{\d+\}\{[^}]*\}|colhead|textbf|emph|textit|makecell(?:\[\w\])?)", "", cell)
    return "" if re.search(r"[\\$^_]", cell) else " ".join(re.sub(r"[{}]", " ", cell).split())


def caption(text, start, end, head, rows):
    """The caption of a table: in its own environment, or the one printed above the words of its header and the first cell of its row. Without certainty none."""
    for m in FLOAT.finditer(text, max(0, start-6000)):
        if m.start() > start:
            break
        if m.end() >= end and (c := re.search(r"\\(?:table)?caption\s*(?:\[[^\]]*\]\s*)?(?=\{)", m[0])):
            return c[0]+(_braced(m[0], c.end()) or "")
    cells = {w for w in map(_words, re.split(r"&|\\\\", RULE.sub("", head.split("\n", 1)[-1]))) if re.search(r"[A-Za-z]{3}", w)}
    cells |= {w for r in rows if (w := _words(r.split("&")[0]))}
    found, begins = [], [m.start() for m in PRINTED.finditer(text)]
    for a, b in zip(begins, [*begins[1:], len(text)]):
        part = text[a:b].split("\f")[0]
        if len(cells) > 2 and all(re.search(r"(?<!\w)"+r"\s+".join(map(re.escape, w.split()))+r"(?!\w)", part) for w in cells):
            about = re.split(r"\n\s*\n", part)[0]
            found.append(" ".join(about[:about.rfind(".\n")+1 or len(about)].split()))
    return found[0] if len(found) == 1 else ""


def surroundings(text, shown):
    """Caption, header and notes of each table of which the passage shows rows alone."""
    lines = None
    for m in TABLE.finditer(text) if shown else ():
        first = text.count("\n", 0, m.start())+1
        last = first+m[0].count("\n")
        rows = [i for i in range(first, last+1) if i in shown]
        if not rows or first in shown:
            continue
        lines = lines or text.split("\n")
        rules = [i for i in range(first, last+1) if RULE.search(lines[i-1])]
        top = next((i for i in rules if any("&" in lines[j-1] for j in range(first, i))), None)    # the first rule below the line that names the columns
        if not top or top >= rows[0]:
            continue
        head = "\n".join(lines[first-1:top])
        group = next((lines[i-1] for i in range(rows[0]-1, top, -1) if re.match(r"\s*\\multicolumn", lines[i-1])), "")
        notes = [x for x in lines[rules[-1]:last] if x.strip() and not x.startswith("\\end")] if rules[-1] > rows[-1] else []
        about = caption(text, m.start(), m.end(), head, [lines[i-1] for i in rows])
        if about in head:
            about = ""
        yield "\n".join(filter(None, (f"The table of line {', '.join(map(str, rows))} above, its caption, header and notes as the paper gives them:", about, head, group, *notes)))


def typed_row(text, excerpt, keys):
    """The row that a clipped piece of a printed table shows, as the authors typed it, with caption, header and notes: a row about our star with the same numbers."""
    have = set(re.findall(r"\d+(?:\.\d+)?", excerpt))
    ours = {k.split(" ", 1)[1] for k in keys if re.fullmatch(r"(?:TIC|KIC|EPIC|TOI|KOI) [\d.]+", k)}
    for m in TABLE.finditer(text):
        first = text.count("\n", 0, m.start())+1
        for i, line in enumerate(m[0].split("\n")):
            cells = re.findall(r"\d+(?:\.\d+)?", line)
            if line.count("&") > 1 and {c for c in cells[:3]} & ours | ({cells[0].split(".")[0]} & ours if cells else set()):
                said = [c for c in cells if len(c) > 2]
                if len(said) > 2 and sum(c in have for c in said) >= .8*len(said):
                    yield from (x.replace(" above, its caption,", f" of the typed text, which is the row shown above: {line.strip()}\nIts caption,", 1) for x in surroundings(text, {first+i}))


def around(text, excerpt, place):
    """The words from which a piece of a paper was cut: of a printed text the whole page, of a typed one the whole paragraph. A page too long for
    a judge is shown as the lines from one empty line to the next. Nothing where a part of the piece is not found, or stands in several places."""
    body = re.sub(r"^\[Page \d+\]\s*", "", "\n".join(excerpt.split("\n")[1:]))
    lines, parts, spots = text.split("\n"), [], []
    if min(map(len, re.split(r"\.{3}|…", body))) >= 40:    # a few letters stand everywhere
        with contextlib.suppress(ValueError):
            spots = supply_formats.places(text, body, (re.search(r"@\d+$", place) or [""])[0])
    if not spots and "\f" in text:    # the piece comes from another reading of the same pages
        begins = [0, *(i for i, x in enumerate(lines) for _ in range(x.count("\f")))]
        spots = [(begins[n], begins[n]) for n in supply_formats.pages_of(text, body) if n < len(begins)]
    for a, b in sorted(spots):
        parts.append(_page(lines, a, b) if "\f" in text else _paragraph(lines, a, b))
    if "\f" in text and sum(len(_plain(lines, *x)) for x in set(parts)) > ALL-500:
        parts = [_paragraph(lines, a, b) for a, b in sorted(spots)]
    for a, b in dict.fromkeys(parts):
        words = _plain(lines, a, b)
        if supply_formats.values_only(words):    # its rows cannot be read from this reading, see supply_pages.paper
            continue
        if "".join(words.split()) not in "".join(body.split()):    # the piece was whole
            yield f"The whole {'page' if _page(lines, a, b) == (a, b) and chr(12) in text else 'paragraph'} of the paper that the piece above was cut from:\n"+words


def _plain(lines, a, b):
    return "\n".join(re.sub(r"[^\S\n]{3,}", "   ", x).strip("\f") for x in lines[a:b+1] if x.strip())


def _page(lines, a, b):
    while a and "\f" not in lines[a]:
        a -= 1
    while b+1 < len(lines) and "\f" not in lines[b+1]:
        b += 1
    return a, b


def _paragraph(lines, a, b):
    """The lines from one empty line to the next, and on over a figure or a formula until a sentence ends."""
    while a and lines[a-1].strip():
        a -= 1
    while b+1 < len(lines) and (lines[b+1].strip() or b-a < 60 and not re.search(r"[.!?:)}\]]\s*$", next((x for x in reversed(lines[a:b+1]) if x.strip()), "."))):
        b += 1
    return a, b


def _tex_entry(text, key):
    if key not in text:    # the searches below are slow in a long text
        return ""
    entry = r"@\w+\{\s*"+re.escape(key)+r"\s*,"
    m = re.search(entry, text) and re.search(r"(?m)^[^\S\n]*"+entry, text)    # the first is fast, and the second is in vain without it
    if m:
        return text[m.start():m.start()+len(m[0])]+(_braced(text, text.index("{", m.start())) or "")[len(m[0].split("{", 1)[1])+1:]
    m = re.search(r"(?s)\\bibitem\s*(?:\[(?:[^\[\]{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\]\s*)?\{"+re.escape(key)+r"\}.*?(?=\\bibitem|\\end\{thebib|\n\s*\n|\Z)", text)
    return m[0].strip() if m else ""


@lru_cache(maxsize=4)
def _list_of(text):
    """The printed reference list of a text, looked for once: a deposit of 32 million characters was searched anew for each work it might cite (TOI-7930, 2 January 2027)."""
    begins = deque(LIST.finditer(logical_rows.small(text)), maxlen=1)
    return text[begins[0].start():] if begins else ""


def _printed(text, name, year):
    """The entries of a printed reference list under this first author and year. A page may have two columns: an entry is read down its own."""
    if year not in _list_of(text):
        return []
    lines, out = _list_of(text).split("\n"), []
    new = re.compile(r"(?:\[?\d+[\].]\s*)?[A-Z][\w'’-]+(?: [A-Z][\w'’-]+)?,\s+(?:[A-Z]\.|[A-Z][a-z]+ [A-Z]\.)|\[?\d+[\].]\s")
    near = {i for n, x in enumerate(lines) if year in x for i in range(n-8, n+1)}    # an entry is read over nine lines at most, and its year stands in one of them
    for n, line in enumerate(lines):
        for m in () if n not in near else re.finditer(r"(?:^|(?<=\s{3}))[^\S\n]{0,3}((?:\[?\d+[\].]\s*)?"+re.escape(name)+r"(?:,|\.| et al))", line, re.I):
            at, words = m.start(1), []
            for i, x in enumerate(lines[n:n+9]):
                part = re.split(r"\s{3,}", x[at:].lstrip() if i else x[at:])[0]
                if i and (not part.strip() or new.match(x[at:]) or x[max(0, at-2):at].strip() or
                          re.search(r"(?i)(?:doi|arxiv|ascl|https?):\S+\.$", " ".join(words)) and re.match(r"\s{0,3}[A-Z]", x[at:])):
                    break
                words.append(part.strip())
            entry = " ".join(words)
            if re.search(r"(?<!\d)"+year+r"(?!\d)", entry) and entry not in out:
                out.append(entry)
    return out


def _deposit(number, home):
    """What a deposit on Zenodo says of itself, where this shelf has it from its first word on."""
    with zenodo_files.index(home) as db:
        got = db and db.execute("SELECT r.text FROM part p JOIN row r ON p.id=r.part WHERE p.name=? AND r.place=p.name", (number+"/record.md",)).fetchone()
    return " ".join(got[0].split())[:LONGEST] if got else ""


def _beside(text, keys):
    """The pieces of a shown text that name our star: a row of a table alone, else the whole paragraph, and the one below a heading that names it."""
    pieces = re.split(r"\n[^\S\n]*\n", text)
    for piece in pieces:
        if not prior._has_star(piece, keys):
            continue
        rows = piece.split("\n")
        if sum("&" in r or "|" in r for r in rows) > 1:
            yield from (r for r in rows if prior._has_star(r, keys))
        else:
            names = prior.names_in(piece)
            others = [o for o in names if o[0] not in keys and not o[0].startswith("# ")]
            ends = sorted([0, *(m.end() for m in re.finditer(r"[a-z)\]]\.\s", piece)), *(o[3] for o in others)])
            starts = sorted([*(o[2] for o in others), len(piece)])
            # From the sentence that names our star to the name of the next star, each stretch once however often it names ours.
            for i, j in dict.fromkeys((ends[bisect_right(ends, n[2])-1], starts[bisect_left(starts, min(n[3], len(piece)))]) for n in names if n[0] in keys):
                yield piece[i:j]


def _texts(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, (dict, list)):
        for y in (x.values() if isinstance(x, dict) else x):
            yield from _texts(y)


def cited(texts, hit, star, home, row=None):
    """The entry of the reference list for each work that is cited beside our star, and what its deposit says of itself."""
    keys, out, pieces = set((star or {}).get("keys") or ()), [], []
    for text, shown in texts:
        lines = text.split("\n") if shown else ()
        for i in sorted(shown):
            a = i
            while a > 1 and lines[a-2].strip() and i-a < 40:
                a -= 1
            if prior._has_star(lines[i-1] if "&" in lines[i-1] else "\n".join(lines[a-1:i]), keys):
                pieces.append(lines[i-1])
    words = [hit.get("excerpt") or "", *_texts(row)]
    for x in words:
        pieces.extend(_beside(x, keys))
    there, works = "".join("\n".join(words).split()), {}
    for piece in pieces:
        for m in CITE.finditer(piece):
            works.update({(k.strip(), ""): 1 for k in m[1].split(",")})
        for m in NAMED.finditer(piece):
            works[m[1], m[2]+m[3]] = 1
    for name, year in list(works):
        if year and any(not y and k.casefold().startswith(name.casefold()) and year[:4] in k for k, y in works):
            continue    # the same work, cited in the typed text by its key
        typed = [x for t, _ in texts if not year and (x := _tex_entry(t, name))][:1]
        if not typed and not year and (m := re.fullmatch(r"([A-Za-z'-]{3,}?)_?((?:19|20)\d\d)([a-z]?)", name)):
            name, year = m[1], m[2]+m[3]    # the typed list is not held, and the printed one is
        found = typed or next(filter(None, (_printed(t, name, year) for t, _ in texts if year)), [])
        for entry in found[:3]:
            if re.sub(r"\s+", "", entry)[:80] in there or any(entry in x for x in out):
                continue
            number = RECORD.search(re.sub(r"(?<=[./])\s+(?=[a-z\d])", "", entry))
            own = _deposit(number[1], home) if number else ""
            out.append(f"Reference list, {name}{' '+year if year else ''}: {entry[:LONGEST]}"+(f"\nThat deposit, as it describes itself on Zenodo: {own}" if own else ""))
    return out[:MOST]


def named_row(hit, home, row=None):
    """A row of a table at VizieR that was shown as bare values: the same row with the names of its columns, and what the table says of them."""
    if row or "papers_vizier" not in (hit.get("sources") or ()) or not (got := prior.source_row(hit, home, among=True)):
        return
    legend = prior.source_legend(hit, got, home)
    pairs = list(zip(got["columns"], got["values"]))
    yield (f"The row above under the names of its columns ({got['place']}): "+"; ".join(f"{c} = {v}" for c, v in pairs if v)
           +("; empty: "+", ".join(c for c, v in pairs if not v) if not all(v for _, v in pairs) else ""))
    yield from filter(None, (legend if isinstance(legend, str) else json.dumps(legend, ensure_ascii=False) if legend else "", columns.format_column_meanings(hit, got, shelf_home=home)))


def clipped(hit, star, texts):
    """Around a piece that the search cut from a paper, where no passage was kept: the typed row of a table, else the whole page or paragraph."""
    excerpt = hit.get("excerpt") or ""
    if hit.get("kind") not in ("prose", "pages") or any(shown for _, shown in texts):
        return []
    place = str(((hit.get("addresses") or [{}])[0]).get("id") or "")
    for text, _ in texts:
        if found := list(typed_row(text, excerpt, set((star or {}).get("keys") or ()))):
            return found
    for text, _ in texts:
        if found := list(around(text, excerpt, place)):
            return found
    return []


def beside(hit, star, home, row=None):
    """All of it for one hit, each piece once. A piece that holds a mail address is left out."""
    texts = list(held(hit, star or {}, home))
    kept = []
    for x in dict.fromkeys([*named_row(hit, home, row), *(x for text, shown in texts for x in surroundings(text, shown)), *clipped(hit, star, texts), *cited(texts, hit, star, home, row)]):
        if not prior.EMAIL_RE.search(x) and sum(map(len, kept))+len(x) <= ALL:
            kept.append(x)
    return kept
