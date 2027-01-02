"""What a repository itself says about the columns and codes of its tables.

The mirrors of other people's repositories (`prior/git`) hold their README files next to their tables. A row of such a
table is explained from there: the line of the repository's own Markdown table is cut out by program and named by
repository, commit, file and line. Nothing is typed in here and no model takes part.

Three forms are read: a table of a file's columns (`| Column | Meaning | ...`), and a table of one column's values
(`| `tier` | Definition | ...`, or `| Value | ... | Meaning |` under a paragraph that begins with the column's name),
and a sentence that gives two or more values of the column with their meaning in brackets ("Tier A (several candidates on the star) ... tier B (a single one)").
One value alone in a sentence can have anything behind it in brackets, and so has a value to which something moves: they explain nothing.
What the repository does not explain stays unexplained.
"""
import contextlib
from contextvars import ContextVar
from functools import lru_cache
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import urllib.parse

_URL = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/blob/([0-9a-f]{12,40})/([^\s#?]+)")
_HEAD = re.compile(r"(#{1,6})\s+(.*?)\s*#*$")
_LINK = re.compile(r"\]\(<?([^)<>#\s]+\.md)(?:#[^)\s]*)?>?\)", re.I)
_COLUMN, _VALUE = {"column", "columns", "field"}, {"value", "code", "label"}
_MEANING = re.compile(r"\b(meaning|definition|description)\b", re.I)
_off = ContextVar("off", default=False)


@contextlib.contextmanager
def without():
    """What was shown before repositories spoke for themselves. Votes given on that text stand."""
    token = _off.set(True)
    try:
        yield
    finally:
        _off.reset(token)


def address(hit, row=None):
    """(mirror folder, repository, commit, path) of the table the row comes from, where this computer keeps that very commit."""
    if _off.get():
        return None
    import prior
    inner = (row or {}).get("row") if isinstance((row or {}).get("row"), dict) else row or {}
    found = []
    for a in (hit or {}).get("addresses") or ():
        m = _URL.fullmatch(str(a.get("url") or "")) if isinstance(a, dict) else None
        if m:
            found.append((a.get("part") == inner.get("part"), m))
    for _, m in sorted(found, key=lambda x: not x[0]):
        folder = prior.HOME/"git"/m[1].replace("/", "_")
        if (folder/"HEAD").is_file() and _git(str(folder), "cat-file", "-t", m[2]).strip() == b"commit":
            return str(folder), m[1], m[2], urllib.parse.unquote(m[3])
    return None


@lru_cache(maxsize=4096)
def _git(folder, *words):
    """Only what is on this computer: no fetch, no setting of this user, nothing checked out."""
    try:
        return subprocess.run(["git", "--git-dir="+folder, *words], capture_output=True, timeout=60, check=True,
                              env=dict(PATH=os.environ.get("PATH", ""), HOME=folder, GIT_CONFIG_NOSYSTEM="1",
                                       GIT_CONFIG_GLOBAL="/dev/null", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="")).stdout
    except (OSError, subprocess.SubprocessError):
        return b""


def _cells(line):
    """Cells of a Markdown row. A bar with a backslash before it belongs to the cell."""
    out = [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", line.strip())]
    return out[1:-1] if line.strip().endswith("|") and not line.strip().endswith("\\|") else out[1:]


def _names(cell):
    return re.findall(r"`([^`]+)`", cell) or ([cell.strip("*_ ")] if cell.strip("*_ ") else [])


@lru_cache(maxsize=512)
def tables(text):
    """Every table of a Markdown text that explains columns or the values of one column.
    Comments are invisible on the page and are left out; the number of each line stays that of the file."""
    text = re.sub(r"<!--.*?-->", lambda m: "\n"*m[0].count("\n"), text, flags=re.S)
    lines, heads, section, out, code, i = text.splitlines(), [], [], [], False, 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"\s*(```|~~~)", line):
            code = not code
        elif not code and (m := _HEAD.match(line)):
            heads = [h for h in heads if h[0] < len(m[1])]+[(len(m[1]), m[2])]
            section = []
        elif (not code and line.lstrip().startswith("|") and i+1 < len(lines)
              and re.fullmatch(r"\s*\|(\s*:?-+:?\s*\|)+\s*", lines[i+1].rstrip()+("" if lines[i+1].rstrip().endswith("|") else "|"))):
            head, rows, j = _cells(line), [], i+2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append((j+1, _cells(lines[j])))
                j += 1
            said = " ".join(section[-1].split()) if section else ""
            about = re.match(r"`([^`]+)`", said)
            kind = name = None
            if len(head) > 1 and any(_MEANING.search(h) for h in head[1:]):
                first = head[0].strip("`*_ ").lower()
                if first in _COLUMN:
                    kind = "columns"
                elif first in _VALUE:
                    kind, name = ("values", about[1]) if about else (None, None)
                elif re.fullmatch(r"`[^`]+`", head[0]):
                    kind, name = "values", head[0].strip("`")
            if kind:
                scope = "\n".join([h for _, h in heads]+section)
                out.append(dict(kind=kind, column=name, head=head, rows=rows, scope=scope, said=said))
            i = j
            continue
        elif not code and line.strip():
            if section and i and lines[i-1].strip():
                section[-1] += "\n"+line
            else:
                section.append(line)
        i += 1
    return out


@lru_cache(maxsize=256)
def documents(folder, commit, path):
    """The Markdown files that can speak about the table at `path`, nearest first: the README of its folder and of every
    folder above it, other texts of its folder that name it, and what those READMEs link to."""
    def listing(where):
        names = _git(folder, "ls-tree", "-z", "--name-only", commit, *([where+"/"] if where else [])).decode(errors="replace")
        return [n for n in names.split("\0") if n.lower().endswith(".md")]

    own = PurePosixPath(path)
    found, linked = {}, []
    for up in own.parents:
        where = "" if str(up) == "." else str(up)
        for name in listing(where):
            readme = posixpath.basename(name).lower() == "readme.md"
            if not readme and up != own.parent:
                continue
            text = _git(folder, "cat-file", "blob", f"{commit}:{name}").decode(errors="replace")
            if readme or own.name in text:
                found[name] = text
            if readme:
                linked += [posixpath.normpath(posixpath.join(where, urllib.parse.unquote(m))) for m in _LINK.findall(text)]
    for name in linked:
        if name not in found and not name.startswith(("..", "/", "http")):
            text = _git(folder, "cat-file", "blob", f"{commit}:{name}").decode(errors="replace")
            if text:
                found[name] = text
    return tuple(found.items())


@lru_cache(maxsize=1024)
def sentences(text, column):
    """[(value, meaning, sentence, line)] from the running text, where one sentence explains several values of this column."""
    text = re.sub(r"<!--.*?-->|^\s*(```|~~~).*?^\s*\1|^\s*\|[^\n]*", lambda m: "\n"*m[0].count("\n"), text, flags=re.S | re.M)
    means = re.compile(r"(?i)(?<!\bto )(?<!\bfrom )(?<!\binto )(?<!\bbecome )(?<!\bbecomes )(?<!\bbecame )(?<!\bjoin )(?<!\bjoins )(?<![\w-])"+re.escape(column)+r"\s+(?-i:`?([A-Z][A-Z0-9]{0,3})`?)\s+\(([^()]{3,200})\)")
    out = []
    for m in () if len(means.findall(text)) < 2 else re.finditer(r"(?s)\S.*?(?:[.!?](?=\*{0,2}\s+(?:[*_`]*[A-Z]))|(?=\n\s*\n|\n\s*(?:[-*+]|\d+\.|#+)\s)|\Z)", text):
        found = list(means.finditer(m[0]))
        if len({x[1] for x in found}) > 1:
            out += [(x[1], " ".join(x[2].split()), " ".join(m[0].split()).strip("* "), text.count("\n", 0, m.start()+x.start())+1) for x in found]
    return out


def _spoken(table, cells):
    """The cells of the line, each under the heading it has there."""
    return "; ".join(f"{h.replace('`', '')}: {c}" for h, c in list(zip(table["head"], cells))[1:] if c)


def explain(hit, row, pairs):
    """{column (small letters): (value, meaning, where, whether it explains the value itself)} for one row of a mirrored table."""
    if not pairs:
        return {}
    at = address(hit, row)
    if not at:
        return {}
    folder, repo, commit, path = at
    name, above = PurePosixPath(path).name, {str(p) for p in PurePosixPath(path).parents}
    ours = {c.strip() for c, _ in pairs}
    names_it = re.compile(r"(?<![\w.-])"+re.escape(name)+r"(?![\w-])")
    values, meant = {}, {}
    for doc, text in documents(folder, commit, path):
        for t in tables(text):
            named = bool(names_it.search(t["scope"]))
            if t["kind"] == "values":
                for line, cells in t["rows"]:
                    for v in _names(cells[0]) if cells else ():
                        values.setdefault((t["column"].lower(), v), []).append((named, _spoken(t, cells), t["said"], f"{repo}@{commit[:12]}:{doc}:{line}"))
                continue
            listed = {n for _, cells in t["rows"] if cells for n in _names(cells[0])}
            # A list of columns speaks for the file it names, or for the one below it whose every column it lists.
            if named or (ours <= listed and (str(PurePosixPath(doc).parent) in above)):
                for line, cells in t["rows"]:
                    for c in _names(cells[0]) if cells else ():
                        meant.setdefault(c.lower(), (_spoken(t, cells), f"{repo}@{commit[:12]}:{doc}:{line}"))
    for column, value in {(c.strip().lower(), v.strip()) for c, v in pairs if re.fullmatch(r"\s*[A-Z][A-Z0-9]{0,3}\s*", v or "")}-set(values):    # only what no table of the repository explains
        for doc, text in documents(folder, commit, path):
            for v, meaning, sentence, line in sentences(text, column):
                if v == value:
                    values.setdefault((column, v), []).append((bool(names_it.search(sentence)), meaning, sentence, f"{repo}@{commit[:12]}:{doc}:{line}"))

    def of_value(column, v):
        said = values.get((column, v)) or []
        said = [s for s in said if s[0]] or said
        if len({s[1] for s in said}) != 1:    # unexplained, or two explanations and nothing that says which one holds here
            return None
        named, text, intro, where = said[0]
        if intro:
            text += f" -- introduced there by: \"{intro}\""
        if not named:
            text += f" (that text does not name {name})"
        return text, where

    out = {}
    for column, value in pairs:
        key, value = column.strip().lower(), (value or "").strip()
        if not value:
            continue
        whole = of_value(key, value)
        parts = [p.strip() for p in value.split(";") if p.strip()]
        if not whole and len(parts) > 1:
            each = [of_value(key, p) for p in parts]
            if all(each):
                whole = "; ".join(f"{p}: {e[0]}" for p, e in zip(parts, each)), ", ".join(dict.fromkeys(e[1] for e in each))
        if whole:
            out[key] = value, *whole, True
        elif key in meant:
            out[key] = value, *meant[key], False
    return out
