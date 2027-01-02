"""Published meanings of code and flag columns in astronomical tables.

For every table hit shown to readers or judges, attach the publisher's
description of its columns under the row (from VizieR #Column metadata,
VizieR ReadMe files on the shelf, or verbatim quoted lines in
column_notes.json when the paper is the only source). A column without a
published description is left as it is.

Nothing here modifies hit["excerpt"] or hit_hash.
"""
from functools import lru_cache
import json
import logical_rows
from pathlib import Path
import re
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
NOTES_PATH = HERE / "column_notes.json"

_BLANK = {"", "-", "--", "---", "null", "none", "nan", "n/a", "na"}
_FLOAT_RE = re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?$")
_INT_RE = re.compile(r"^[+-]?\d+$")
_VIZ_TABLE_RE = re.compile(r"(J/(?<!\wJ/)[A-Za-z0-9+._-]+/[A-Za-z0-9+._-]+/[A-Za-z0-9+._-]+/[A-Za-z0-9+._-]+)\b")


# ---------------------------------------------------------------- VizieR parsers
def parse_vizier_columns(text, source=""):
    """Parse VizieR `#Column\\t<name>...` header lines into `{col: {desc, note, source}}`."""
    out = {}
    for line in (text or "").splitlines():
        if not line.startswith("#Column\t"):
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        col = parts[1].strip()
        if not col:
            continue
        # VizieR TSV #Column format: #Column\tName\t(fmt)\tDescription [ucd=...]
        # or #Column\tName\t(fmt)\tunit\tDescription [ucd=...]
        tail = [p.strip() for p in parts[3:] if p.strip()]
        if not tail:
            continue
        desc = " ".join(tail)
        desc = re.sub(r"\s*\[ucd=[^\]]*\]\s*$", "", desc).strip()
        if desc:
            out[col] = dict(desc=desc, note="", source=source)
    return out


def parse_vizier_readme(text, source="VizieR ReadMe"):
    """Parse a VizieR ReadMe file into `{filename: {col: {desc, note, source}}}`."""
    lines = (text or "").splitlines()
    # 1. Collect Note (N): blocks
    notes = {}
    cur_note = None
    cur_buf = []
    for line in lines:
        m = re.match(r"^\s*Note\s*\((\d+)\)\s*:\s*(.*)$", line)
        if m:
            if cur_note is not None:
                notes[cur_note] = " ".join(cur_buf).strip()
            cur_note = m.group(1)
            cur_buf = [m.group(2).strip()] if m.group(2).strip() else []
            continue
        if cur_note is not None:
            if not line.strip() or re.match(r"^[-=]{4,}", line) or re.match(r"^(?:Byte-by-byte|History|Acknowledgements|See also|Global notes)", line):
                notes[cur_note] = " ".join(cur_buf).strip()
                cur_note = None
                cur_buf = []
            else:
                cur_buf.append(line.strip())
    if cur_note is not None:
        notes[cur_note] = " ".join(cur_buf).strip()

    # 2. Parse Byte-by-byte Description of file: <name> sections
    tables = {}
    cur_file = None
    cur_col = None
    in_cols = False
    col_re = re.compile(r"^\s*\d+(?:-\s*\d+)?\s+[A-Za-z]\S*\s+\S+\s+(\S+)\s+(.*)$")
    for line in lines:
        mf = re.match(r"^\s*Byte-by-byte Description of file:\s*(\S+)", line)
        if mf:
            cur_file = mf.group(1).strip()
            tables.setdefault(cur_file, {})
            cur_col = None
            in_cols = False
            continue
        if cur_file is None:
            continue
        if re.match(r"^-{5,}", line):
            in_cols = not in_cols if (in_cols and cur_col) else True
            if not in_cols:
                cur_col = None
            continue
        if not in_cols:
            continue
        if re.match(r"^\s*Bytes\s+Format\s+Units\s+Label", line):
            continue
        mc = col_re.match(line)
        if mc:
            col = mc.group(1).strip()
            desc = mc.group(2).strip()
            tables[cur_file][col] = dict(desc=desc, note="", source=source)
            cur_col = col
        elif cur_col and line.startswith(" " * 10) and line.strip():
            tables[cur_file][cur_col]["desc"] = (tables[cur_file][cur_col]["desc"] + " " + line.strip()).strip()
        elif not line.strip():
            in_cols = False
            cur_col = None

    # 3. Resolve Note (N) references inside column descriptions
    for cols in tables.values():
        for info in cols.values():
            refs = re.findall(r"\((\d+)\)", info["desc"])
            attached = [f"Note ({r}): {notes[r]}" for r in dict.fromkeys(refs) if r in notes]
            if attached:
                info["note"] = " ".join(attached)
    return tables


# ---------------------------------------------------------------- Shelf SQLite storage
def ensure_column_doc_table(db):
    """Ensure the `column_doc` metadata table exists in a shelf list SQLite database."""
    db.execute(
        "CREATE TABLE IF NOT EXISTS column_doc("
        "part TEXT, col TEXT, desc TEXT, note TEXT, source TEXT, "
        "PRIMARY KEY(part, col))"
    )


def store_column_docs(db, part_name, docs, source=""):
    """Store publisher column descriptions for `part_name` without altering `part` or `row`."""
    if not docs:
        return
    ensure_column_doc_table(db)
    db.execute("DELETE FROM column_doc WHERE part=?", (part_name,))
    rows = []
    for col, info in docs.items():
        if isinstance(info, str):
            desc, note, src = info, "", source
        else:
            desc = str(info.get("desc") or "").strip()
            note = str(info.get("note") or "").strip()
            src = str(info.get("source") or source).strip()
        if desc or note:
            rows.append((part_name, str(col).strip(), desc, note, src))
    if rows:
        db.executemany(
            "INSERT OR REPLACE INTO column_doc(part, col, desc, note, source) VALUES (?,?,?,?,?)",
            rows,
        )


@lru_cache(maxsize=256)
def _load_shelf_column_docs(db_path_str, part_name, mtime_ns=0):
    """Read stored `column_doc` rows (and any companion ReadMe part) for `part_name`."""
    p = Path(db_path_str)
    if not p.is_file():
        return {}
    out = {}
    try:
        db = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    except sqlite3.Error:
        return {}
    try:
        has_cd = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='column_doc'").fetchone()
        if has_cd:
            candidates = [part_name, part_name.removesuffix(".tsv")]
            for cand in dict.fromkeys(c for c in candidates if c):
                for col, desc, note, src in db.execute(
                    "SELECT col, desc, note, source FROM column_doc WHERE part=?", (cand,)
                ):
                    out[col] = dict(desc=desc or "", note=note or "", source=src or f"shelf:{p.parent.name}/{cand}")
        # Check for a companion ReadMe part in the same prefix (e.g. `19661443/ReadMe.txt` or `J/AJ/.../ReadMe`)
        prefix = part_name.rsplit("/", 1)[0] + "/" if "/" in part_name else ""
        has_part = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='part'").fetchone()
        if has_part:
            for r_id, r_name in db.execute(
                "SELECT id, name FROM part WHERE name LIKE ? AND lower(name) LIKE '%readme%'",
                (prefix + "%",),
            ):
                txt = "\n".join(
                    r[0] for r in db.execute("SELECT text FROM row WHERE part=? ORDER BY id", (r_id,)) if r[0]
                )
                if not txt:
                    continue
                parsed = parse_vizier_readme(txt, source=f"shelf:{p.parent.name}/{r_name}")
                base = part_name.rsplit("/", 1)[-1]
                for fname, cols in parsed.items():
                    if fname in (base, base.removesuffix(".tsv"), base.removesuffix(".tsv") + ".dat") or len(parsed) == 1:
                        for col, info in cols.items():
                            out.setdefault(col, info)
    except sqlite3.Error:
        return out
    finally:
        db.close()
    return out


# ---------------------------------------------------------------- Verified paper-only notes
@lru_cache(maxsize=1)
def load_paper_notes():
    """Load verified verbatim paper-only column notes from `column_notes.json`."""
    if not NOTES_PATH.is_file():
        return []
    data = json.loads(NOTES_PATH.read_text(encoding="utf-8"))
    return list(data.get("entries") or ())


@lru_cache(maxsize=1)
def _notes_index():
    """Map `(table_key, col_lower)` -> entry dict."""
    idx = {}
    for e in load_paper_notes():
        cols = [e["column"], *(e.get("aliases") or ())]
        for t in e.get("tables") or ():
            t_norm = t.strip()
            for c in cols:
                idx[(t_norm, c.lower())] = e
                if t_norm.endswith(".tsv"):
                    idx[(t_norm[:-4], c.lower())] = e
    return idx


def _hit_table_keys(hit, row=None):
    """Collect strictly scoped table/paper identifiers for `hit` and optional `row`."""
    keys = []
    if isinstance(row, dict):
        inner = row.get("row") if isinstance(row.get("row"), dict) else row
        for k in ("part", "id"):
            v = str(inner.get(k) or "").strip()
            if v:
                keys.append(v)
                if v.endswith(".tsv"):
                    keys.append(v[:-4])
    for a in (hit or {}).get("addresses") or ():
        if not isinstance(a, dict):
            continue
        for k in ("part", "id"):
            v = str(a.get(k) or "").strip()
            if v:
                keys.append(v)
                if v.endswith(".tsv"):
                    keys.append(v[:-4])
    excerpt = str((hit or {}).get("excerpt") or "")
    keys.extend(_viz_tables(excerpt))
    return list(dict.fromkeys(keys))


@lru_cache(4)
def _viz_tables(text):
    return [name for m in _VIZ_TABLE_RE.finditer(text) for name in (m[1], m[1]+".tsv")]


def _lookup_paper_note(table_keys, col):
    idx = _notes_index()
    cl = col.strip().lower()
    for tk in table_keys:
        if (tk, cl) in idx:
            return idx[(tk, cl)]
    return None


def _lookup_shelf_docs(hit, row=None, shelf_home=None):
    """Check shelf SQLite `column_doc` / `ReadMe` for `hit`."""
    homes = []
    if shelf_home:
        homes = [Path(shelf_home)]
    else:
        pr = sys.modules.get("prior")
        if pr is not None and hasattr(pr, "shelves"):
            homes = list(pr.shelves(None))
        else:
            for p in HERE.parents:
                cand = p / ".local/prior"
                if (cand / "lists").is_dir():
                    homes.append(cand)
    docs = {}
    addrs = list((hit or {}).get("addresses") or ())
    if isinstance(row, dict):
        inner = row.get("row") if isinstance(row.get("row"), dict) else row
        if inner.get("source") and inner.get("part"):
            addrs.insert(0, dict(source=inner["source"], part=inner["part"]))
    for a in addrs:
        if not isinstance(a, dict):
            continue
        src = str(a.get("source") or "").strip()
        part = str(a.get("part") or "").strip()
        if not src or not part or "/" in src or ".." in src:
            continue
        for h in homes:
            db_path = h / "lists" / src / "index.sqlite"
            if db_path.is_file():
                try:
                    mtime_ns = db_path.stat().st_mtime_ns
                except OSError:
                    continue
                found = _load_shelf_column_docs(str(db_path), part, mtime_ns)
                if found:
                    for k, v in found.items():
                        docs.setdefault(k, v)
                    break
    return docs


# ---------------------------------------------------------------- Table row extraction & code detection
def extract_table_row(hit, row=None):
    """Return `[(col, val), ...]` for a table hit, or `None` for non-table prose hits."""
    if isinstance(row, dict):
        inner = row.get("row") if isinstance(row.get("row"), dict) else row
        cols = inner.get("columns")
        vals = inner.get("values")
        if isinstance(cols, list) and isinstance(vals, list) and cols and len(cols) == len(vals):
            return [(str(c).strip(), str(v).strip()) for c, v in zip(cols, vals)]

        passages = inner.get("passages") or []
        if len(passages) == 1 and (pairs := logical_rows.passage_cells(passages[0])):
            return pairs

    if not isinstance(hit, dict):
        return None
    return _row_of(str(hit.get("excerpt") or "").strip())


@lru_cache(4)
def _row_of(excerpt):
    """The row that a text gives. A long text is read once and not for every finding about it."""
    if not excerpt:
        return None
    lines = [ln.strip() for ln in excerpt.splitlines() if ln.strip()]

    # 1. Pipe-separated table row (`Table: ...\ncol1 | col2\nval1 | val2`)
    if len(lines) >= 2 and " | " in lines[-1] and " | " in lines[-2]:
        cols = [c.strip() for c in lines[-2].split(" | ")]
        vals = [v.strip() for v in lines[-1].split(" | ")]
        if len(cols) == len(vals) and len(cols) >= 2 and not all(_FLOAT_RE.match(c) or _INT_RE.match(c) for c in cols):
            return list(zip(cols, vals))

    # 2. Semicolon-separated `k=v ; k=v` row (e.g. B/vsx/vsx or VizieR key=value)
    for ln in reversed(lines):
        if " ; " in ln and "=" in ln:
            parts = [p.strip() for p in ln.split(" ; ") if p.strip()]
            kv = []
            for p in parts:
                if "=" in p:
                    k, v = p.split("=", 1)
                    k, v = k.strip(), v.strip()
                    if k and " " not in k:
                        kv.append((k, v))
            if len(kv) >= 2:
                return kv

    # 3. `prior.cells()` format: `J/.../table (caption): col val; col val; ...`
    for ln in reversed(lines):
        m = re.match(r"^(J/[\w./+-]+(?:\s*\([^)]*\))?):\s+(.+)$", ln)
        if m:
            kv = []
            for seg in m.group(2).split("; "):
                seg = seg.strip()
                if " " in seg:
                    k, v = seg.split(" ", 1)
                    kv.append((k.strip(), v.strip()))
            if len(kv) >= 2:
                return kv

    return None


# ---------------------------------------------------------------- Formatting
def _paper_meaning(entry, val):
    """The paper's own words on value `val`, or nothing when it says nothing on one of its codes."""
    def said(quote, line):
        return f'"{quote}" [{entry["paper"]}, {entry["file"]}:{line}]' if quote else ""
    if isinstance(entry.get("only_values"), dict):
        return said(entry["only_values"].get(val), entry["line"])
    codes = entry.get("code_quotes")
    if isinstance(codes, dict) and codes:
        found = [codes[t] for t in re.split(r"[,;/\s]+", val) if t in codes]
        if found:
            return " ; ".join(said(x["quote"], x["line"]) for x in found)
    return said(str(entry.get("quote") or "").strip(), entry.get("line"))


def _shelf_meaning(info):
    body = " — ".join(x for x in (str(info.get("desc") or "").strip(), str(info.get("note") or "").strip()) if x)
    return f'"{body}" [{str(info.get("source") or "source metadata").strip()}]' if body else ""


def describe_hit_columns(hit, row=None, shelf_home=None):
    """`[(col, val, meaning), ...]` for the columns of a table hit whose meaning its publisher states.

    A decimal number is a measurement and says what it is by its column. Codes, flags, counts and words are explained."""
    pairs = extract_table_row(hit, row)
    if not pairs:
        return []
    table_keys = _hit_table_keys(hit, row)
    docs = {k.lower(): v for k, v in _lookup_shelf_docs(hit, row, shelf_home=shelf_home).items()}
    out = {}
    for col, val in pairs:
        key = col.lower()
        if key in out or not col or val.lower() in _BLANK or _FLOAT_RE.match(val):
            continue
        note = _lookup_paper_note(table_keys, col)
        meaning = _shelf_meaning(docs[key]) if key in docs else _paper_meaning(note, val) if note else ""
        if meaning:
            out[key] = (col, val, meaning)
    return list(out.values())


def format_column_meanings(hit, row=None, shelf_home=None):
    """A short block of published column meanings to stand under a table hit, always the same for the same input."""
    items = describe_hit_columns(hit, row=row, shelf_home=shelf_home)
    return "\n".join(["Column meanings:", *(f"- {c}={v}: {m}" for c, v, m in items)]) if items else ""


@lru_cache(maxsize=1)
def published_legends():
    """Only match file identities, never a similar filename or a paper title."""
    import csv
    index = {}
    with (HERE / "legends.csv").open(encoding="utf-8", newline="") as stream:
        for note in csv.DictReader(stream):
            index.setdefault(note["file"], []).append(note)
    return index


def legend_file(row):
    """Use verified source data, including all entries of a multi-row result."""
    if not isinstance(row, dict):
        return None
    inner = row.get("row") or row
    if not isinstance(inner, dict):
        return None
    file = inner.get("part")
    if inner.get("source") == "code":
        file = inner.get("url")  # raw URL includes owner, repository and exact commit
    elif str(inner.get("source")).startswith("git_"):
        file = inner.get("url")
    elif inner.get("source") in ("zenodo_files", "raven"):
        file = re.sub(r":\d+$", "", inner.get("place", ""))
    elif inner.get("source") not in ("papers_vizier", "published_table") and not str(inner.get("source")).startswith("viz_"):
        return None
    return file


def extra_legends(row):
    file = legend_file(row)
    inner = (row.get("row") or row) if isinstance(row, dict) else {}
    notes = published_legends().get(file) if file else None
    if not notes:
        return []
    lines = {}
    for entry in inner.get("entries") or [inner]:
        cols = entry.get("columns") or inner.get("columns") or []
        vals = entry.get("values") or []
        if len(cols) != len(vals) or len(set(cols)) != len(cols):
            continue
        cells = dict(zip(cols, vals))
        for note in notes:
            col = note["column"]
            val = str(cells[col]).strip() if cells.get(col) is not None else ""
            if not val or note["value"] not in ("*", val):
                continue
            label = f"{col}={val}"
            lines[f'{label} — {note["meaning"]} “{note["quote"]}” [{note["address"]}, {note["digest"]}]'] = None
    return list(lines)


def table_notes(hit):
    """What the publisher says of a whole file (column "*" in legends.csv). One deposit can hold validated planets in one table
    and plain candidates in the next, and its title speaks of the first only. Bound to the file, and to nothing in a row."""
    files = dict.fromkeys(a.get("part") or "" for a in (hit or {}).get("addresses") or () if a.get("source") in ("zenodo_files", "raven"))
    return [f'{file} — {n["meaning"]} “{n["quote"]}” [{n["address"]}, {n["digest"]}]'
            for file in files for n in published_legends().get(file, ()) if n["column"] == "*"]


def inline_definitions(lines):
    """Only publisher #Column records in this very table. An ambiguous key has no gloss."""
    out = {}
    for row, line in enumerate(lines, 1):
        parts = line.split("\t")
        if parts[0] != "#Column" or len(parts) not in (4, 5):
            continue
        name = parts[1].strip()
        doc = parse_vizier_columns("\t".join([*parts[:3], parts[-1]]))
        desc = doc.get(name, {}).get("desc", "")
        if name in out or not desc:
            out[name] = None
            continue
        unit = parts[3].strip() if len(parts) == 5 else ""
        # Do not infer a direction from a column name or supply a limit of ours.
        direction = re.search(r"\b(higher|lower) values count against a planet\b", desc, re.I)
        limit = re.search(r"\(limit ([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\)$", desc)
        out[name] = dict(row=row, quote=line, meaning=desc, unit=unit,
                         direction=direction[1].lower() if direction else None,
                         limit=limit[1] if limit else None)
    return out


def cited_definition(file, name, value):
    """Only a unique publisher gloss for this file, column and code."""
    notes = [n for n in published_legends().get(file, ())
             if n["column"] == name and n["value"] in ("*", value.strip())]
    if len(notes) == 1:
        n = notes[0]
        # Parse a comparison only when this exact column and threshold
        # occur together in the publisher's own definition.
        limit = re.search(r"\bthreshold is "+re.escape(name)+r"\s*([<>])\s*(\d+(?:\.\d+)?)(?:\.|$)", n["quote"])
        return dict(quote=n["quote"], meaning=n["meaning"], address=n["address"],
                    digest=n["digest"], code=n["value"], unit="", limit=limit[2] if limit else None,
                    direction=("higher" if limit[1] == "<" else "lower") if limit else None)
