"""One dictionary of astronomical tables (`table_words.json`) + small reader and programmatic auto-filler.

Keyed by canonical table ID (VizieR id, arXiv id + table number, Zenodo record + file, repo + file),
with exact source sentences and locations. Decodes rows for the judge (including empty cells when the
source defines what empty means) and marks unknown codes explicitly as "meaning not given by the source".

Nothing here modifies hit["excerpt"] or hit_hash.
"""
from functools import lru_cache
import csv
import logical_rows
import io
import json
from pathlib import Path
import re
import repo_words
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
WORDS_PATH = HERE / "table_words.json"

UNKNOWN_CODE_MSG = "meaning not given by the source"

_VIZ_RE = re.compile(r"\b((?:J/[A-Za-z0-9+._-]+/[A-Za-z0-9+._-]+/[A-Za-z0-9+._-]+(?:/[A-Za-z0-9+._-]+)?)|(?:(?:B|I|II|III|IV|V|VI|VII|VIII|IX)/[A-Za-z0-9+._-]+/[A-Za-z0-9+._-]+))\b")
_ARXIV_RE = re.compile(r"\b(?:arXiv[:\s]*)?(\d{4}\.\d{4,5})(?:v\d+)?\b", re.I)
_DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"'<>|;,)\]]+)")
_ZENODO_RE = re.compile(r"(?:zenodo\.org/records/|zenodo[.:/])(\d{5,})", re.I)
_GH_RE = re.compile(r"github\.com/([^/\s]+/[^/\s]+)/(?:blob|raw|tree)/[^/\s]+/([^\s\"'<>]+)")
_TABLE_NUM_RE = re.compile(r"\bTable\s+(\d+[A-Za-z]?)\b", re.I)
_BLANK_CELLS = {"", "-", "--", "---", "null", "none", "nan", "n/a", "na", "\\nodata", "\\ldots", "..."}
_FLOAT_RE = re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?$")
_INT_RE = re.compile(r"^[+-]?\d+$")
_SKIP_AUTO_COLS = {
    "koi", "kic", "tic", "epic", "toi", "recno", "oid", "id", "tid", "name", "simbad", "simbadname",
    "raj2000", "dej2000", "_ra", "_de", "_r", "ra", "dec", "ra_deg", "dec_deg", "gaia", "gaia_dr4_id",
    "apogee", "lamost", "wds", "dm", "q1-12", "ocat", "mrs",
}


# ---------------------------------------------------------------- Dictionary loader & index
@lru_cache(maxsize=4)
def load_table_words(path=None):
    """Load `table_words.json` as `{table_id: entry_dict}`."""
    p = Path(path) if path else WORDS_PATH
    if not p.is_file():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    return dict(data.get("tables") or {})


@lru_cache(maxsize=4)
def _table_index(path=None):
    """Map normalized lookup keys (exact and aliases) -> `(canonical_id, entry_dict)`."""
    tables = load_table_words(path)
    exact = {}
    patterns = []
    for tid, entry in tables.items():
        all_keys = [tid, *(entry.get("aliases") or ())]
        for k in all_keys:
            kn = str(k).strip()
            if not kn:
                continue
            if "*" in kn:
                rx = re.compile("^" + re.escape(kn.lower()).replace(r"\*", ".*") + "$")
                patterns.append((rx, tid, entry))
            else:
                exact[kn.lower()] = (tid, entry)
                if kn.lower().endswith(".tsv"):
                    exact[kn[:-4].lower()] = (tid, entry)
    return exact, patterns


def clear_cache():
    load_table_words.cache_clear()
    _table_index.cache_clear()


def _candidate_table_keys(hit, row=None):
    """Extract ordered candidate table keys from `hit` and optional opened `row`."""
    keys = []
    texts = []

    def add(k):
        if k and str(k).strip():
            s = str(k).strip()
            if s not in keys:
                keys.append(s)

    inner = row.get("row") if isinstance(row, dict) and isinstance(row.get("row"), dict) else (row if isinstance(row, dict) else {})
    # 1. Most specific first: repo:path, zenodo:id/path, vizier table
    addrs = list((hit or {}).get("addresses") or ())
    if inner.get("source") or inner.get("part") or inner.get("id"):
        addrs.insert(0, inner)
    for a in addrs:
        if not isinstance(a, dict):
            continue
        src = str(a.get("source") or "").strip()
        part = str(a.get("part") or "").strip()
        aid = str(a.get("id") or "").strip()
        url = str(a.get("url") or "").strip()
        if url:
            m = _GH_RE.search(url)
            if m:
                add(f"{m.group(1)}:{m.group(2)}")
            mz = _ZENODO_RE.search(url)
            if mz:
                zid = mz.group(1)
                if part:
                    p = part[len(zid) + 1:] if part.startswith(f"{zid}/") else part
                    add(f"zenodo:{zid}/{p}")
                add(f"zenodo:{zid}")
        if src == "git_aclaybrook" and part:
            add(f"AClaybrook/tess-planet-candidates:{part}")
        elif src == "git_eumemic" and part:
            add(f"eumemic/exoplanets:{part}")
        elif src == "skydex_files" and part:
            add(f"macrogrants/skydex:{part}")
        if part:
            add(part)
            add(part.removesuffix(".tsv"))
            if re.match(r"^\d{6,}/", part):
                add(f"zenodo:{part}")
                add(f"zenodo:{part.split('/', 1)[0]}")
        if aid:
            add(aid)
            if ":" in aid and not aid.lower().startswith(("arxiv:", "doi:", "zenodo:")):
                add(aid.split(":", 1)[0])
        for s in (part, aid, url):
            if s:
                texts.append(s)

    title = str((hit or {}).get("title") or "")
    excerpt = str((hit or {}).get("excerpt") or "")
    if title:
        # Handle `owner/repo: path` titles from code search
        m_code = re.match(r"^([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+):\s*(\S+)$", title.strip())
        if m_code:
            add(f"{m_code.group(1)}:{m_code.group(2)}")
        texts.append(title)
    if excerpt:
        texts.append(excerpt[:4000])
    if isinstance(inner.get("passages"), list):
        for p in inner["passages"]:
            if isinstance(p, dict):
                texts.append(str(p.get("paper_id") or ""))
                texts.append(str(p.get("header") or "")[:500])
                texts.append(str(p.get("passage") or "")[:500])

    joined = "\n".join(texts)
    # VizieR tables
    for m in _VIZ_RE.finditer(joined):
        add(m.group(1))
        add(m.group(1).removesuffix(".tsv"))
    # arXiv ID + optional table number
    arx_ids = list(dict.fromkeys(_ARXIV_RE.findall(joined)))
    tbl_nums = list(dict.fromkeys(_TABLE_NUM_RE.findall(joined)))
    for ax in arx_ids:
        for tn in tbl_nums:
            add(f"arXiv:{ax}#table{tn}")
        add(f"arXiv:{ax}")
    # DOIs
    for m in _DOI_RE.finditer(joined):
        d = m.group(1).rstrip(".,;:")
        add(d)
        add(f"doi:{d}")
        mz = _ZENODO_RE.search(d)
        if mz:
            add(f"zenodo:{mz.group(1)}")
    # Zenodo IDs
    for zid in dict.fromkeys(_ZENODO_RE.findall(joined)):
        add(f"zenodo:{zid}")
    return keys


def lookup_table(hit, row=None, path=None):
    """Return `(canonical_table_id, entry_dict)` for `hit`/`row`, or `(None, None)`."""
    exact, patterns = _table_index(path)
    if not exact and not patterns:
        return None, None
    cands = _candidate_table_keys(hit, row)
    for k in cands:
        kl = k.lower()
        if kl in exact:
            return exact[kl]
    for k in cands:
        kl = k.lower()
        for rx, tid, entry in patterns:
            if rx.match(kl):
                return tid, entry
    return None, None


# ---------------------------------------------------------------- Row extraction
def _parse_latex_pairs(header_text, row_text):
    """Extract `(col, val)` pairs from a LaTeX header + `&`-separated row (preserving empty cells)."""
    if not row_text or "&" not in row_text:
        return []
    vals = logical_rows.tex_cells(row_text.strip())
    if not header_text:
        return []
    # Extract \colhead{...} if present, otherwise split header line on '&'
    colheads = re.findall(r"\\colhead\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", header_text)
    if colheads:
        cols = [re.sub(r"\\[a-zA-Z]+\s*|\{|\}|\$", "", c).strip() for c in colheads]
    else:
        hdr_lines = [ln for ln in header_text.splitlines() if "&" in ln]
        if not hdr_lines:
            return []
        cols = [re.sub(r"\\\\.*$", "", c).strip() for c in hdr_lines[-1].split("&")]
    if len(cols) == len(vals):
        return list(zip(cols, vals))
    return []


def _parse_xml_pairs(text):
    """Extract key leaf tags from an Open Exoplanet Catalogue `<system>` XML fragment."""
    if "<planet" not in text and "<system" not in text:
        return []
    start = re.search(r"<(?:system|planet)\b", text)
    if not start or "<!DOCTYPE" in text:
        return []
    try:
        root = ET.fromstring(text[start.start():])
    except ET.ParseError:
        return []
    pairs = []
    for tag in ("list", "istransiting", "discoverymethod", "description", "status"):
        for node in root.iter(tag):
            val = " ".join((node.text or "").split())
            if val:
                pairs.append((tag, val))
    return pairs


def extract_rows(hit, row=None):
    """Extract list of `[(col, val), ...]` rows from `row` (`source_data`) and/or `hit`.
    Preserves empty cells so tables defining empty values (e.g. Robo-AO `Companion? = (empty)`) decode accurately."""
    rows_out = []
    inner = row.get("row") if isinstance(row, dict) and isinstance(row.get("row"), dict) else (row if isinstance(row, dict) else None)
    if isinstance(inner, dict):
        cols = inner.get("columns")
        vals = inner.get("values")
        if isinstance(cols, list) and isinstance(vals, list) and cols and len(cols) == len(vals):
            rows_out.append([(str(c).strip(), "" if v is None else str(v).strip()) for c, v in zip(cols, vals)])
        if isinstance(inner.get("entries"), list):
            top_cols = inner.get("columns") or []
            for e in inner["entries"]:
                if not isinstance(e, dict):
                    continue
                ecols = e.get("columns") or top_cols
                evals = e.get("values") or e.get("filled")
                if isinstance(ecols, list) and isinstance(evals, list) and ecols and len(ecols) == len(evals):
                    rows_out.append([(str(c).strip(), "" if v is None else str(v).strip()) for c, v in zip(ecols, evals)])
                elif isinstance(e.get("text"), str) and e["text"].lstrip().startswith("{"):
                    try:
                        obj = json.loads(e["text"])
                        if isinstance(obj, dict):
                            rows_out.append([(str(k), "" if v is None else str(v)) for k, v in obj.items() if not isinstance(v, (dict, list))])
                    except ValueError:
                        pass
        if isinstance(inner.get("passages"), list):
            for p in inner["passages"]:
                if isinstance(p, dict):
                    hdr = p.get("header") or ""
                    if isinstance(hdr, list):
                        hdr = "\n".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in hdr)
                    if not isinstance(hdr, str):
                        continue
                    pairs = (logical_rows.passage_cells(p) or
                             _parse_latex_pairs(hdr, str(p.get("passage") or "")))
                    if pairs:
                        rows_out.append(pairs)
        txt = inner.get("text")
        if isinstance(txt, str) and txt.strip():
            if not rows_out and txt.lstrip().startswith("{"):
                try:
                    obj = json.loads(txt)
                    if isinstance(obj, dict):
                        rows_out.append([(str(k), "" if v is None else str(v)) for k, v in obj.items() if not isinstance(v, (dict, list))])
                except ValueError:
                    pass
            if not rows_out and ("<system" in txt or "<planet" in txt):
                xp = _parse_xml_pairs(txt)
                if xp:
                    rows_out.append(xp)

    if rows_out:
        return rows_out

    if not isinstance(hit, dict):
        return []
    return _rows_of(str(hit.get("excerpt") or "").strip())


@lru_cache(4)
def _rows_of(excerpt):
    """The rows that a text gives. A long text is read once and not for every finding about it."""
    if not excerpt:
        return []

    # JSON line in excerpt (e.g. AClaybrook candidates.json)
    for ln in excerpt.splitlines():
        s = ln.strip()
        if s.startswith("{") and s.endswith("}"):
            try:
                obj = json.loads(s)
                if isinstance(obj, dict):
                    return [[(str(k), "" if v is None else str(v)) for k, v in obj.items() if not isinstance(v, (dict, list))]]
            except ValueError:
                pass

    # XML in excerpt
    if "<system" in excerpt or "<planet" in excerpt:
        xp = _parse_xml_pairs(excerpt)
        if xp:
            return [xp]

    # Pipe-separated table (`col1 | col2\nval1 | val2`, preserving empty trailing cells)
    raw_lines = [ln for ln in excerpt.splitlines() if ln.strip()]
    lines = [ln.strip() for ln in raw_lines]
    if len(raw_lines) >= 2 and "|" in raw_lines[-1] and "|" in raw_lines[-2]:
        def _split_pipe(s):
            s = s.strip()
            if s.startswith("|") and s.endswith("|") and len(s) >= 2:
                s = s[1:-1]
            return [c.strip() for c in s.split("|")]
        cols = _split_pipe(raw_lines[-2])
        vals = _split_pipe(raw_lines[-1])
        if len(cols) == len(vals) and len(cols) >= 2:
            return [list(zip(cols, vals))]

    # Semicolon key=value (`_r=0.03 ; Name=x ; Type=ROT ; max=13.0` or `OID=123; Type=ROT`)
    for ln in reversed(lines):
        if ";" in ln and "=" in ln:
            kv = []
            for p in re.split(r"\s*;\s*", ln):
                if "=" in p:
                    k, v = p.split("=", 1)
                    if k.strip() and " " not in k.strip():
                        kv.append((k.strip(), v.strip()))
            if len(kv) >= 2:
                return [kv]

    # LaTeX row in excerpt
    if "&" in excerpt and ("\\colhead" in excerpt or "\\\\" in excerpt):
        data_lines = [ln for ln in lines if "&" in ln and "\\colhead" not in ln]
        if data_lines:
            pairs = _parse_latex_pairs(excerpt, data_lines[-1])
            if pairs:
                return [pairs]

    # `prior.cells()` format: `J/.../table (caption): col val; col val`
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
                return [kv]

    # CSV header + data row (`col1,col2\nval1,val2`)
    if len(lines) >= 2 and "," in lines[-2] and "," in lines[-1]:
        try:
            cols = [c.strip() for c in next(csv.reader(io.StringIO(lines[-2])))]
            vals = [v.strip() for v in next(csv.reader(io.StringIO(lines[-1])))]
        except csv.Error:
            cols, vals = [], []
        if (len(cols) == len(vals) and len(cols) >= 2
                and all(c and len(c) <= 40 and re.fullmatch(r"[A-Za-z0-9_.\-/?\[\]() ]+", c) for c in cols)
                and any(re.search(r"[A-Za-z]", c) for c in cols)):
            return [list(zip(cols, vals))]

    return []


# ---------------------------------------------------------------- Decoder
def _match_col_spec(cols_dict, col_name):
    """Case-insensitive + alias column lookup in `entry['columns']`."""
    if col_name in cols_dict:
        return cols_dict[col_name]
    cl = col_name.strip().lower()
    for k, spec in cols_dict.items():
        if k.lower() == cl:
            return spec
        for al in (spec.get("aliases") or ()):
            if str(al).lower() == cl:
                return spec
    return None


def _decode_value(spec, raw_val, default_where):
    """Decode a single cell value using `spec`. Never guess unknown codes."""
    val = (raw_val or "").strip()
    is_blank = val.lower() in _BLANK_CELLS
    codes = spec.get("codes")
    where = spec.get("where") or default_where

    if isinstance(codes, dict) and codes:
        if is_blank:
            if "" in codes:
                c = codes[""]
                return "(empty)", c.get("meaning") or c.get("quote") or "", c.get("where") or where
            return None, None, None  # blank cell with no special blank meaning
        # Exact or case-insensitive code match
        for ck, cv in codes.items():
            if ck == val or (ck and ck.lower() == val.lower()):
                return val, cv.get("meaning") or cv.get("quote") or "", cv.get("where") or where
        # Composite multi-flag value (e.g. VSX `ROT|E` or `ECC|DPAC_AGREES` or `a,b`)
        parts = [p.strip() for p in re.split(r"[|,;/+]+", val) if p.strip()]
        if len(parts) > 1:
            decoded_parts = []
            for p in parts:
                hit = next((cv for ck, cv in codes.items() if ck and ck.lower() == p.lower()), None)
                if hit:
                    decoded_parts.append(f"{p}={hit.get('meaning') or hit.get('quote')}")
                else:
                    decoded_parts.append(f"{p}={UNKNOWN_CODE_MSG}")
            return val, "; ".join(decoded_parts), where
        # Unknown code: NEVER guess
        return val, UNKNOWN_CODE_MSG, where

    # Column has a general meaning (no discrete code table)
    if is_blank:
        if spec.get("empty_means"):
            return "(empty)", str(spec["empty_means"]), where
        return None, None, None
    # Skip auto-extracted IDs and continuous numeric measurements (keep codes, flags, words, and explicit non-auto specs)
    if spec.get("auto") and (_FLOAT_RE.match(val) or _INT_RE.match(val)):
        return None, None, None
    meaning = spec.get("meaning") or spec.get("quote") or ""
    if not meaning:
        return None, None, None
    return val, meaning, where


def decode_hit(hit, row=None, path=None, skip_cols=(), *, supplement=False):
    """Return `(table_id, table_note_line, [(col, val_disp, meaning, where), ...])` for `hit`/`row`.
    A mirrored repository's own words take the place of an unknown code and add what this dictionary leaves out."""
    tid, tnote, out = _typed(hit, row, path, skip_cols, supplement=supplement)
    skip = {str(c).strip().lower() for c in skip_cols or ()}
    for pairs in extract_rows(hit, row) if repo_words.address(hit, row) else ():
        for key, (value, meaning, where, coded) in repo_words.explain(hit, row, pairs).items():
            if key in skip:
                continue
            known = [n for n, x in enumerate(out) if x[0].strip().lower() == key and x[1] == value]
            if known:
                if coded and UNKNOWN_CODE_MSG in out[known[0]][2]:
                    out[known[0]] = out[known[0]][0], value, meaning, where
            elif coded or not (_FLOAT_RE.match(value) or _INT_RE.match(value) or key in _SKIP_AUTO_COLS):    # as for every automatic entry
                out.append((next(c for c, _ in pairs if c.strip().lower() == key), value, meaning, where))
    return tid, tnote, out


def _typed(hit, row, path, skip_cols, *, supplement):
    tid, entry = lookup_table(hit, row=row, path=path)
    if not entry:
        return None, "", []
    default_where = entry.get("where") or tid
    tnote = ""
    if isinstance(entry.get("table_note"), dict):
        tn = entry["table_note"]
        msg = tn.get("meaning") or tn.get("quote") or ""
        w = tn.get("where") or default_where
        if msg:
            tnote = f"Table note ({w}): {msg}"
    cols_dict = entry.get("columns") or {}
    if not cols_dict:
        return tid, tnote, []
    rows = extract_rows(hit, row)
    if not rows:
        return tid, tnote, []
    skip_l = {str(c).strip().lower() for c in (skip_cols or ())}
    out = []
    seen = set()
    for pairs in rows:
        for col, raw_val in pairs:
            cl = col.strip().lower()
            if cl in skip_l:
                continue
            spec = _match_col_spec(cols_dict, col)
            if not spec:
                continue
            if spec.get("auto") and cl in _SKIP_AUTO_COLS and not spec.get("codes"):
                continue
            val_disp, meaning, where = _decode_value(spec, raw_val, default_where)
            # Companion to the PC and EB entries. Preserve the edition of the
            # shared dictionary pinned by unrelated readers.
            if (supplement and tid == "J/AJ/155/21/table2" and cl == "type" and val_disp == "Other"
                    and meaning == UNKNOWN_CODE_MSG and path is None):
                meaning = ("Flag indicating whether the target is a planet candidate (PC), eclipsing binary (EB), or is not included in our candidate list (Other).")
                where = "arXiv:1711.06377 Table 2 note c"
            if not meaning:
                continue
            # A saved passage can belong to another object on the same page.
            # Name the printed identifier whenever decoding such a row.
            if isinstance(row, dict) and (row.get("row") or row).get("passages"):
                obj = next((v for c,v in pairs if c in ("KOI", "KIC", "TIC", "TOI", "Object")), "")
                if obj:
                    where = f"{where}, row {obj}"
            key = (cl, val_disp, where)
            if key in seen:
                continue
            seen.add(key)
            out.append((col, val_disp, meaning, where))
    return tid, tnote, out


def format_decoded_row(hit, row=None, path=None, skip_cols=(), *, supplement=False):
    """Format decoded columns and table note for display to the judge.
    Example line: `Companion? = (empty): no companion found (arXiv:1604.08604, table 5)`."""
    tid, tnote, items = decode_hit(hit, row=row, path=path, skip_cols=skip_cols, supplement=supplement)
    if not tnote and not items:
        return ""
    lines = []
    if tnote:
        lines.append(tnote)
    if items:
        lines.append("Decoded columns:")
        for col, val_disp, meaning, where in items:
            lines.append(f"- {col} = {val_disp}: {meaning} ({where})")
    return "\n".join(lines)


def has_table_entry(hit, row=None, path=None):
    """True if `table_words.json` has an entry for this table."""
    tid, _ = lookup_table(hit, row=row, path=path)
    return tid is not None


# ---------------------------------------------------------------- Programmatic auto-filler helpers
def extract_from_vizier_tsv(tsv_text, table_id, source_where=""):
    """Extract column specs from VizieR `#Column\\t...` TSV metadata."""
    cols = {}
    where = source_where or f"VizieR {table_id} #Column"
    for line in (tsv_text or "").splitlines():
        if not line.startswith("#Column\t"):
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        col = parts[1].strip()
        tail = [p.strip() for p in parts[3:] if p.strip()]
        if not col or not tail:
            continue
        desc = re.sub(r"\s*\[ucd=[^\]]*\]\s*$", "", " ".join(tail)).strip()
        if desc:
            cols[col] = dict(meaning=desc, quote=desc, where=where, auto=True)
    return cols


def extract_from_vizier_readme(readme_text, filename_hint="", source_where=""):
    """Extract column specs + Note (N) definitions from a VizieR ReadMe file."""
    import columns as _cols
    parsed = _cols.parse_vizier_readme(readme_text, source=source_where or "VizieR ReadMe")
    chosen = {}
    if filename_hint:
        base = filename_hint.rsplit("/", 1)[-1].removesuffix(".tsv")
        for fn, cdict in parsed.items():
            if fn in (base, base + ".dat", base + ".txt") or fn.startswith(base + "."):
                chosen = cdict
                break
    if not chosen and len(parsed) == 1:
        chosen = next(iter(parsed.values()))
    out = {}
    for col, info in chosen.items():
        desc = (info.get("desc") or "").strip()
        note = (info.get("note") or "").strip()
        full = f"{desc} — {note}" if (desc and note) else (desc or note)
        if full:
            out[col] = dict(meaning=full, quote=full, where=info.get("source") or source_where or "VizieR ReadMe", auto=True)
    return out


def extract_from_markdown_table(md_text, source_where=""):
    """Extract `| Column | Meaning | ... |` tables from a repository README.md."""
    cols = {}
    lines = (md_text or "").splitlines()
    for i, ln in enumerate(lines):
        if not ln.strip().startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in ln.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0].lower() in ("column", "field", "name") and any(w in cells[1].lower() for w in ("meaning", "description", "definition")):
            # Read following rows after separator
            for j in range(i + 2, len(lines)):
                rln = lines[j].strip()
                if not rln.startswith("|"):
                    break
                rc = [c.strip() for c in rln.strip("|").split("|")]
                if len(rc) < 2:
                    continue
                cname = rc[0].strip("` ")
                meaning = rc[1].strip()
                empty_means = rc[3].strip() if len(rc) >= 4 else ""
                if cname and meaning and not re.match(r"^[-:]+$", cname):
                    spec = dict(meaning=meaning, quote=rln, where=f"{source_where}:{j+1}" if source_where else f"L{j+1}", auto=True)
                    if empty_means and empty_means.lower() not in ("never empty", "-", "—", ""):
                        spec["empty_means"] = empty_means
                    cols[cname] = spec
    return cols


def extract_from_latex_table(tex_text, table_num="", source_where=""):
    """Extract column headers and `\\tablecomments` / `\\tablenotetext` notes from LaTeX source."""
    out = dict(columns={}, notes=[])
    for m in re.finditer(r"\\tablecomments\{(.*?)\}", tex_text or "", re.S):
        txt = " ".join(m.group(1).split()).strip()
        if txt:
            out["notes"].append(dict(quote=txt, where=source_where))
    for m in re.finditer(r"\\tablenotetext\{([^}]*)\}\{(.*?)\}", tex_text or "", re.S):
        txt = f"({m.group(1)}) " + " ".join(m.group(2).split()).strip()
        out["notes"].append(dict(quote=txt, where=source_where))
    return out
