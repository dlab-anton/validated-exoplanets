"""Offline three-state first-lister lookup over prior.json and the local shelf.

States:
  - LISTED:  At least one independent (non-own) public listing holds this star
             at this period and its earliest date is established.
  - NOBODY:  Every required shelf list and any supplied prior.json were read
             cleanly and no independent public listing holds this star at this
             period.  Carries proof (lists asked, dates, SHA-256 digests).
  - UNKNOWN: Missing/unreadable list, missing star/period, or an independent
             public listing whose earliest date or candidate status cannot be
             settled from the shelf alone (carries the exact question).

Never downloads, never calls a model, never turns an unreadable list into
NOBODY.
"""

from __future__ import annotations

import functools
import csv
import gzip
import hashlib
import html
import io
import json
import os
import re
import sqlite3
import subprocess
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

import listing_dates as dates
import own as person
import prior

LISTED = "LISTED"
NOBODY = "NOBODY"
UNKNOWN = "UNKNOWN"

STORE = Path("/mnt/storage/autolab")
DEFAULT_INDEX = STORE / "first_lister_index.sqlite"
DEFAULT_ZEN = STORE / "zen"
DEFAULT_CTOI = STORE / "ctoi"
DEFAULT_SKYDEX = STORE / "skydex_batch001"
DEFAULT_ARXIV = STORE / "arxiv_oai" / "index.sqlite"

GIT_REPOS = {
    "git_eumemic": ("eumemic/exoplanets", "eumemic.git"),
    "git_aclaybrook": ("AClaybrook/tess-planet-candidates", "aclaybrook.git"),
    "aidenn": ("Aidenn8/tess-planet-search", "aidenn.git"),
}

# Period matching (Card 152 agrees rule: >= 2 decimals, >= 5 chars)
NUMBER = re.compile(r"(?<![\d.])\d{1,4}\.\d{2,}")
PERIOD_COL = re.compile(
    r"^(?:"
    r"(?:bls|orbital|transit|best|fit|tls|tce|pl|koi|k2|planet|cand|candidate|our|their|listed|reported|fitted|m|s)_?"
    r")?(?:p|per|period|orbper)(?:_?(?:days?|d|val|med|median)|\s*[\[\(]d[\]\)])?$",
    re.I,
)
BAD_PERIOD_COL = re.compile(
    r"(?:err|unc|sig|sigma|std|rot|prot|rotation|snr|sde|mes|depth|dur|t14|t0|epoch|bjd|btjd|mag|tmag|teff|rad|mass|note|comment|ref|source|flag|status|desc|text|name|id|url|doi|verdict|reason|log|chi|bic|fpp|nfpp)",
    re.I,
)
IDENTIFIER = re.compile(r"\b(TIC|TOI|EPIC|KIC|KOI|Gaia(?: DR[234])?)[ _-]*(\d+)\b", re.I)
ZENODO_RE = re.compile(r"(?:zenodo(?:\.org/records?/|\.)|^)(\d{6,})(?:/|\b)", re.I)
ARXIV_RE = re.compile(r"(?:arxiv(?:\.org/(?:abs|pdf)/|:)|text/)(\d{4}\.\d{4,5})", re.I)


@functools.lru_cache(maxsize=4)
def _own_patterns(name: str, orcid: str, words: str, accounts: str) -> tuple[re.Pattern, re.Pattern]:
    """(strong, any): the name and ORCID of this person and the words of their pages; `any` also takes the bare account name."""
    parts = name.split()
    strong = [re.escape(w.strip()).replace(r"\ ", r"\s+") for w in (orcid, *words.split(",")) if w.strip()]
    if len(parts) > 1:
        first, last = re.escape(parts[0]), re.escape(parts[-1])
        middle = "".join(rf"(?:{re.escape(m)}\s+)?" for m in parts[1:-1])
        strong += [rf"{first}\s+{middle}{last}", rf"{last},\s*{first}"]
    every = strong + [re.escape(w.strip()) for w in accounts.split(",") if w.strip()]
    make = lambda ws: re.compile(rf"(?<!\w)(?:{'|'.join(ws)})(?!\w)" if ws else r"(?!)", re.I)
    return make(strong), make(every)


def own_text(anything: bool = True) -> re.Pattern:
    """What marks a text as this person's own work. It stands in the settings (own.py), never here: without settings nothing is our own."""
    s = person.settings()
    return _own_patterns(s.get("name") or "", s.get("orcid") or "", s.get("own_words") or "", s.get("own_accounts") or "")[1 if anything else 0]


# Diagnostic JSON keys/files that are NOT candidate listings (e.g., Molina blind_bls.top_period)
DIAGNOSTIC_JSON_FILE_RE = re.compile(r"(?:^|/)(?:[^/]*_check|diagnostics?|blind_bls|vetting_check)\.json$", re.I)
DIAGNOSTIC_JSON_KEY_RE = re.compile(r"\b(?:blind_bls|top_period|bls_top_period|p_rot|prot|rot_period|rotation_period)\b", re.I)

# Non-period context immediately before a number in prose/PDF text
BAD_PROSE_LEFT_RE = re.compile(
    r"(?:±|\+/-|\\pm|uncertainty|[+−]|"
    r"\b(?:tmag|vmag|gmag|kmag|jmag|hmag|mag|snr|s/n|sde|mes|depth|ppm|ppt|"
    r"duration|t14|dur|radius|rp|r_p|r_earth|rearth|teff|mass|logg|dist|distance|"
    r"pc|parsec|ruwe|fpp|nfpp|chi2|bic|bjd|btjd|t0|epoch|sector|sectors|ra|dec|"
    r"pmra|pmdec|next\s+to|beside|adjacent\s+to|alongside|compared\s+to|versus|vs\.?)\s*[:=~]?\s*)$",
    re.I,
)

# Secondary copies/revets: still prevent NOBODY, but do not steal earliest-lister precedence
COPY_FILE_RE = re.compile(
    r"(?:zenodo_ledger\.csv|eumemic_(?:reverse_)?(?:xmatch|crossmatch)|"
    r"revet/eumemic_close_neighbour|published_candidates\.csv|"
    r"master_kdwarf_catalog_v\d+|exofop_ctoi_tier)",
    re.I,
)
COPY_TEXT_RE = re.compile(
    r"(?:taken:\s*published\s+by\s+others|INDEP_CONFIRMATION_PRIOR_ZENODO|"
    r"REFERENCE_ONLY_NOT_UPLOAD|separate\s+recovery\s+of\s+a\s+published|"
    r"PRIOR_CANDIDATE_UPGRADE|pipeline:\s*SPOC\s+TCE|"
    r"(?:copied|reproduced|taken|adopted|imported|reprinted|repeated)\s+from\s+\S+|"
    r"(?:originally|previously|first)\s+(?:listed|reported|published)\s+by\s+\S+|"
    r"candidates\s+of\s+[\w.-]+/[\w.-]+|"
    r"reported\s+before\s+our\s+independent\s+detection\s+by)",
    re.I,
)

# Non-candidate tables / stellar-speed / false-positive-only catalogues
NON_LISTING_LISTS = {"speeds", "viz_speeds"}
VARIABLE_TABLE = re.compile(r"\b(?:periodic variab|variable (?:catalog|star)|stellar variabil)", re.I)


def _excluded_table(part, title):
    # Mixed catalogues have a separate table description. Keep candidate
    # tables even if the publication title also mentions variables.
    if dates.catalog(part):
        return True  # already read from the digested candidate-only subset
    if title.startswith("{"):
        try:
            title = json.loads(title).get("table") or title
        except ValueError:
            pass
    return bool(VARIABLE_TABLE.search(title) and not re.search(r"planet|candidate", title, re.I))


def _iso_day(value) -> str:
    if not value:
        return ""
    s = str(value).strip()[:10]
    try:
        return date.fromisoformat(s).isoformat()
    except ValueError:
        return ""


def _year_str(value) -> str:
    m = re.search(r"\b((?:19|20)\d{2})\b", str(value or ""))
    return m[1] if m else ""


@functools.lru_cache(maxsize=None)
def _vizier_names(shelf: str) -> dict[str, tuple[str, str]]:
    """Catalogue at VizieR -> (first author and year, year of the paper). The year is the bibcode's, as VizieR's own "year" is the year the table arrived there (Kruse et al. 2019 stands under 2020)."""
    db = Path(shelf) / "papers_vizier" / "index.sqlite"
    if not db.is_file():
        return {}
    out = {}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        for (title,) in con.execute("SELECT title FROM part WHERE title LIKE '{%'"):
            try:
                d = json.loads(title)
            except ValueError:
                continue
            if d.get("id") not in out and (got := _vizier_paper(title)):
                out[d["id"]] = got
    finally:
        con.close()
    return out


def _vizier_paper(title: str) -> tuple[str, str] | None:
    """(who, year) from the title VizieR gives: its JSON on the shelf with a bibcode, or "... (Kruse+, 2019)"."""
    title = str(title or "").strip()
    if title.startswith("{"):
        try:
            d = json.loads(title)
        except ValueError:
            return None
        year = re.match(r"(?:19|20)\d\d", str(d.get("bibcode") or ""))
        name = str(d.get("who") or "")
        parts = [x.strip() for x in name.split(",")]
        # VizieR writes "Kruse, E.", "Burt J.A" and "R.O.P., Loyd"
        family = next((x for x in parts if x and "." not in x), "") or re.sub(r"\s*\b(?:[A-Z]\.?-?)+$", "", parts[0])
        return (f"{family} et al. {year[0]}", year[0]) if year and family else None
    m = re.search(r"\(([^()+,]+)(\+?),?\s+((?:19|20)\d\d)\)\s*$", title)
    return (f"{m[1].strip()}{' et al.' if m[2] else ''} {m[3]}", m[3]) if m else None


def vizier_paper(place: str, titles=(), shelf: Path | str | None = None) -> tuple[str, str] | None:
    """First public day when known, otherwise the paper year from its title or bibcode."""
    if paper := dates.catalog(place):
        return paper["who"], paper["day"]
    for t in titles:
        if got := _vizier_paper(t):
            return got
    m = re.search(r"\bJ/[^/\s]+/[^/\s]+/[^/\s:]+", str(place or ""))
    return _vizier_names(str(shelf or default_shelf())).get(m[0]) if m else None


def agrees(x: str, p: float, err: float | None = None) -> bool:
    """Card 152 period match: >= 2 decimal places, >= 5 chars, rounding + 3e-4*p + 3*err."""
    if not p or p <= 0:
        return False
    s = str(x).strip()
    if not NUMBER.fullmatch(s) or len(s) < 5:
        return False
    digits = len(s.split(".")[1])
    tol = max(0.6 * (10.0 ** -digits), 3e-4 * p if digits > 3 else 0.0)
    if err and err > 0:
        tol = max(tol, 3.0 * float(err))
    return abs(float(s) - p) <= tol


def agrees_float(val: float, p: float, err: float | None = None, *, raw_str: str | None = None) -> bool:
    """Period comparison for a numeric column value (or float)."""
    if raw_str is not None and NUMBER.fullmatch(raw_str.strip()):
        return agrees(raw_str.strip(), p, err)
    if not p or p <= 0 or val is None or val <= 0:
        return False
    tol = max(5e-4 * p, 3.0 * float(err) if (err and err > 0) else 0.0)
    return abs(float(val) - p) <= tol


def period_relation(x: str | float, p: float, err: float | None = None) -> str:
    """Return 'same', 'half' (x ~ p/2), 'double' (x ~ 2*p), or ''."""
    if not p or p <= 0:
        return ""
    if dates.same_period(x, p):
        return "same"
    if isinstance(x, str):
        s = x.strip()
        if agrees(s, p / 2.0, (err / 2.0) if err else None):
            return "half"
        if agrees(s, p * 2.0, (err * 2.0) if err else None):
            return "double"
        return ""
    v = float(x)
    if agrees_float(v, p / 2.0, (err / 2.0) if err else None):
        return "half"
    if agrees_float(v, p * 2.0, (err * 2.0) if err else None):
        return "double"
    return ""


def normalize_star_ids(star_ids) -> tuple[list[str], set[tuple[str, str]], re.Pattern | None]:
    """Turn star names/dict into shelf lookup keys, (prefix, digits) pairs, and a match regex."""
    raw_names: list[str] = []
    if isinstance(star_ids, dict):
        for k in ("name", "star", "planet"):
            if star_ids.get(k):
                raw_names.append(str(star_ids[k]))
        for k in ("names", "aliases"):
            for v in star_ids.get(k) or ():
                if v:
                    raw_names.append(str(v))
        for k, pfx in (("tic", "TIC"), ("toi", "TOI"), ("epic", "EPIC"), ("kic", "KIC"), ("koi", "KOI"), ("gaia", "Gaia DR3")):
            v = star_ids.get(k)
            if v:
                s = str(v).strip()
                raw_names.append(s if re.match(r"^[A-Za-z]", s) else f"{pfx} {s}")
    elif isinstance(star_ids, str):
        raw_names.append(star_ids)
    else:
        for v in star_ids or ():
            if v:
                raw_names.append(str(v))

    pairs: set[tuple[str, str]] = set()
    shelf_keys: list[str] = []
    seen_keys: set[str] = set()

    def _add_key(k: str) -> None:
        if k and k not in seen_keys:
            seen_keys.add(k)
            shelf_keys.append(k)

    for item in raw_names:
        s = str(item).strip()
        if not s:
            continue
        # Strip planet suffix (.01, .91, b, c) when extracting star identifiers
        s_star = re.sub(r"\.\d{2}\b", "", s)
        for m in IDENTIFIER.finditer(s_star):
            pfx = m[1].lower()
            if pfx.startswith("gaia"):
                pfx = "gaia"
            num = m[2].lstrip("0") or "0"
            pairs.add((pfx, num))
            if pfx == "tic":
                _add_key(f"TIC {num}")
                _add_key(f"# {num}")
            elif pfx == "toi":
                _add_key(f"TOI {num}")
            elif pfx == "epic":
                _add_key(f"EPIC {num}")
                _add_key(f"# {num}")
            elif pfx == "kic":
                _add_key(f"KIC {num}")
                _add_key(f"# {num}")
            elif pfx == "koi":
                _add_key(f"KOI {num}")
            elif pfx == "gaia":
                _add_key(f"Gaia DR3 {num}")
                _add_key(f"Gaia {num}")
                _add_key(f"# {num}")
        # Also include prior.names_in() normalization if available (returns (key, ...) or strings)
        for k in prior.names_in(s_star):
            if isinstance(k, str):
                _add_key(k)
            elif isinstance(k, tuple) and k and isinstance(k[0], str):
                _add_key(k[0])

    if not pairs:
        return shelf_keys, pairs, None

    bits: list[str] = []
    for pfx, num in sorted(pairs):
        if pfx == "gaia":
            bits.append(rf"(?<![a-z0-9])gaia(?:\s*dr[234])?[ _-]*0*{re.escape(num)}(?!\d)")
        else:
            bits.append(rf"(?<![a-z0-9]){re.escape(pfx)}[ _-]*0*{re.escape(num)}(?!\d)")
        if len(num) >= 6:
            bits.append(rf"(?<![\w.])0*{re.escape(num)}(?!\d)")
    return shelf_keys, pairs, re.compile("|".join(bits), re.I)


def _names_star(line: str, pattern: re.Pattern | None, pairs: set[tuple[str, str]]) -> bool:
    if pattern is None or not line:
        return False
    for m in pattern.finditer(line):
        tag = re.search(r"(TIC|TOI|EPIC|KIC|KOI|Gaia(?: DR[234])?)[ _-]*$", line[:m.start()], re.I)
        if not tag:
            return True
        tp = tag[1].lower()
        if tp.startswith("gaia"):
            tp = "gaia"
        digits = re.sub(r"\D", "", m[0]).lstrip("0") or "0"
        if (tp, digits) in pairs:
            return True
    return False


def _git_ro(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(
        ["git", "--no-optional-locks", "--no-replace-objects", "-C", str(repo), *args],
        env={
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ALLOW_PROTOCOL": "",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
        stderr=subprocess.DEVNULL,
    )


def _git_head(repo: Path) -> str:
    if not repo.is_dir():
        return ""
    try:
        return _git_ro(repo, "rev-parse", "HEAD").decode().strip()
    except (subprocess.SubprocessError, OSError):
        return ""


def default_lists() -> tuple[str, ...]:
    return tuple(x["id"] if isinstance(x, dict) else str(x) for x in prior.LISTS)


def default_shelf() -> Path:
    env = os.environ.get("AUTOLAB_PRIOR_SHELF")
    if env:
        return Path(env)
    # A program copy may have a folder of its own with a few lists fetched on the way. That is not the shelf: the shelf has the archive's table of planets.
    cand = Path(prior.HOME) / "lists"
    for folder in (cand, *(p / part for p in Path(__file__).resolve().parents for part in (".local/prior/lists", "prior/lists"))):
        if (folder / "nea_comp").is_dir():
            return folder
    return cand


def _resolve_index_path(index_path: Path | str | None) -> Path:
    if index_path is not None:
        return Path(index_path)
    env = os.environ.get("AUTOLAB_FIRST_LISTER_INDEX")
    if env:
        return Path(env)
    return DEFAULT_INDEX


def _inspect_shelf(shelf: Path, list_ids: tuple[str, ...]) -> tuple[list[dict], list[str]]:
    """Verify every required list exists, has meta.json with made==1, and a readable SQLite index."""
    proof_lists: list[dict] = []
    problems: list[str] = []
    for lid in list_ids:
        d = shelf / lid
        mp = d / "meta.json"
        dbp = d / "index.sqlite"
        if not d.is_dir():
            problems.append(f"{lid}: directory missing ({d})")
            continue
        if not mp.is_file():
            problems.append(f"{lid}: meta.json missing")
            continue
        try:
            meta = json.loads(mp.read_text())
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{lid}: meta.json unreadable ({exc})")
            continue
        if not isinstance(meta, dict) or not _iso_day(meta.get("at")) or not re.fullmatch("[a-f0-9]{64}", str(meta.get("sha256"))):
            problems.append(f"{mp}: invalid date or digest")
            continue
        if meta.get("failed") or meta.get("made") != 1:
            problems.append(f"{lid}: incomplete/failed list ({meta.get('failed') or 'made!=1'})")
            continue
        if not dbp.is_file() or dbp.stat().st_size == 0:
            problems.append(f"{lid}: index.sqlite missing or empty")
            continue
        try:
            con = sqlite3.connect(f"file:{dbp}?mode=ro&immutable=1", uri=True)
            try:
                # Verify schema tables exist and are readable
                tbls = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if not {"part", "row", "name"}.issubset(tbls):
                    problems.append(f"{lid}: index.sqlite missing required tables ({sorted(tbls)})")
                    continue
            finally:
                con.close()
        except sqlite3.Error as exc:
            problems.append(f"{lid}: index.sqlite corrupt/unreadable ({exc})")
            continue
        st = dbp.stat()
        proof_lists.append({
            "id": lid,
            "at": str(meta.get("at") or ""),
            "sha256": str(meta.get("sha256") or ""),
            "rows": int(meta.get("rows") or 0),
            "bytes": int(st.st_size),
            "mtime_ns": int(st.st_mtime_ns),
        })
    return proof_lists, problems


def _mirrors_of(mirrors: dict | None) -> dict[str, Path]:
    if mirrors is not None and len(mirrors) == 0:
        return {k: Path("/nonexistent") for k in ("zen", "ctoi", "skydex", "arxiv")}
    base = {
        "zen": DEFAULT_ZEN,
        "ctoi": DEFAULT_CTOI,
        "skydex": DEFAULT_SKYDEX,
        "arxiv": DEFAULT_ARXIV,
    }
    if mirrors:
        for k, v in mirrors.items():
            base[k] = Path(v) if v is not None else Path("/nonexistent")
    return base


def _compute_fingerprint(proof_lists: list[dict], mir: dict[str, Path]) -> str:
    h = hashlib.sha256()
    h.update(b"first_lister_index_v3\n")
    h.update(own_text().pattern.encode()+b"\n")
    for item in proof_lists:
        h.update(f"{item['id']}|{item['at']}|{item['sha256']}|{item['bytes']}|{item['mtime_ns']}\n".encode())
    zen = mir["zen"]
    for _, (_, gname) in sorted(GIT_REPOS.items()):
        h.update(f"git:{gname}:{_git_head(zen / gname)}\n".encode())
    h.update(f"skydex:{_git_head(mir['skydex'])}\n".encode())
    for folder in (zen, mir["ctoi"]):
        if folder.is_dir():
            files = sorted(p for p in folder.glob("*.json") if re.fullmatch(r"(v_|z)?\d+", p.stem))
            h.update(f"zjson:{folder}:{len(files)}:{sum(p.stat().st_mtime_ns for p in files)}\n".encode())
    return h.hexdigest()


def _detect_zenodo_earlier_version(recid: str, concept_id: str, text: str, title: str, part_names: list[str], known_concepts: set[str]) -> tuple[bool, str]:
    """Return (has_earlier_version_missing_v1, note) for a Zenodo record."""
    # Check explicit version markers in text or archive names
    all_parts = " ".join(part_names)
    m_vtxt = re.search(
        r"(?i)(?:version\s+1(?:\.0)?\s+remains\s+available|"
        r"all\s+version\s+1\s+files\s+are\s+unchanged|"
        r"since\s+version\s+1(?:\.0)?|"
        r"version\s+2\s+(?:corrects|updates|adds|revises|replaces)|"
        r"\bversion\s+[2-9](?:\.\d+)?\b)",
        text + " " + title,
    )
    m_zipv = re.search(r"(?i)[-_]v(1\.[1-9]\d*|[2-9]\.\d+(?:\.\d+)?)\.(?:zip|tar|gz)", all_parts)
    # Check concept_id gap: v1 typically has concept_id == recid - 1; later versions have a larger gap
    gap_later = False
    if concept_id and concept_id.isdigit() and recid.isdigit():
        if int(recid) - int(concept_id) > 1:
            gap_later = True
    if not (m_vtxt or m_zipv or gap_later):
        return False, ""
    if concept_id and concept_id in known_concepts:
        # We have multiple versions under this concept_id; check if v1 (concept_id+1) is known
        if str(int(concept_id) + 1) == recid:
            return False, ""
    note_bits = []
    if m_vtxt:
        note_bits.append(m_vtxt[0].strip())
    if m_zipv:
        note_bits.append(f"release {m_zipv[0].lstrip('-_')}")
    if gap_later:
        note_bits.append(f"concept {concept_id} -> record {recid}")
    return True, "; ".join(note_bits)


def build_index(shelf: Path, index_path: Path, proof_lists: list[dict], mir: dict[str, Path], fingerprint: str) -> None:
    """Build the local SQLite metadata & git-history index once, atomically."""
    index_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = index_path.with_suffix(f".tmp.{os.getpid()}")
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(str(tmp))
    try:
        con.execute("PRAGMA journal_mode=OFF")
        con.execute("PRAGMA synchronous=OFF")
        con.executescript(
            """
            CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
            CREATE TABLE zenodo_meta (
                recid TEXT PRIMARY KEY,
                title TEXT,
                author TEXT,
                published TEXT,
                concept_id TEXT,
                has_earlier_version INT,
                version_note TEXT,
                is_own INT,
                source_note TEXT,
                related_repo TEXT
            );
            CREATE TABLE git_first (
                repo TEXT,
                tic TEXT,
                period_r3 REAL,
                period_str TEXT,
                first_date TEXT,
                commit_sha TEXT,
                place TEXT
            );
            CREATE INDEX idx_git_first ON git_first(repo, tic);
            CREATE TABLE skydex_first (
                path TEXT PRIMARY KEY,
                first_date TEXT,
                commit_sha TEXT
            );
            """
        )

        # 1. Zenodo metadata from shelf zenodo_files + raven + /mnt/storage/autolab/zen/*.json + ctoi/z*.json
        z_records: dict[str, dict] = {}
        concepts_file = shelf / "zenodo_files" / "concepts.json"
        concept_map: dict[str, str] = {}
        if concepts_file.is_file():
            try:
                concept_map.update(json.loads(concepts_file.read_text()).get("records") or {})
            except (OSError, json.JSONDecodeError):
                pass

        for zlist in ("zenodo_files", "raven"):
            zdb = shelf / zlist / "index.sqlite"
            if not zdb.is_file() or zdb.stat().st_size == 0:
                continue
            zcon = sqlite3.connect(f"file:{zdb}?mode=ro&immutable=1", uri=True)
            try:
                parts_by_rec: dict[str, list[str]] = defaultdict(list)
                title_by_rec: dict[str, str] = {}
                rec_md_parts: list[tuple[int, str, str]] = []
                for pid, pname, ptitle in zcon.execute("SELECT id, name, title FROM part"):
                    m = re.match(r"^(\d{6,})/", pname or "")
                    if not m:
                        continue
                    rid = m[1]
                    parts_by_rec[rid].append(pname)
                    if ptitle and rid not in title_by_rec:
                        title_by_rec[rid] = ptitle
                    if pname.endswith("/record.md"):
                        rec_md_parts.append((pid, rid, pname))

                for pid, rid, pname in rec_md_parts:
                    rows = zcon.execute("SELECT text FROM row WHERE part=? ORDER BY id", (pid,)).fetchall()
                    full_text = "\n".join(r[0] or "" for r in rows)
                    pub = ""
                    cid = concept_map.get(rid, "")
                    footer = re.search(
                        r"(?m)^published\s+(\d{4}-\d\d-\d\d)\s+doi\s+10\.5281/zenodo\.(\d+)"
                        r"(?:,\s*all\s+versions\s+10\.5281/zenodo\.(\d+))?\s*$",
                        full_text,
                    )
                    if footer and footer[2] == rid:
                        pub = _iso_day(footer[1])
                        if footer[3]:
                            cid = footer[3]
                    elif not pub:
                        # Also check inline footer without ^ anchor if chunked
                        f2 = re.search(
                            r"published\s+(\d{4}-\d\d-\d\d)\s+doi\s+10\.5281/zenodo\.(\d+)"
                            r"(?:,\s*all\s+versions\s+10\.5281/zenodo\.(\d+))?",
                            full_text,
                        )
                        if f2 and f2[2] == rid:
                            pub = _iso_day(f2[1])
                            if f2[3]:
                                cid = f2[3]
                    title = title_by_rec.get(rid) or (full_text.splitlines()[0][:180] if full_text else "")
                    author = ""
                    # Look for author in title or first lines
                    z_records[rid] = {
                        "recid": rid,
                        "title": title,
                        "author": author,
                        "published": pub,
                        "concept_id": cid,
                        "text": full_text,
                        "parts": parts_by_rec.get(rid, []),
                        "source_note": f"{zlist}:{pname}",
                    }
                # Ensure every recid in parts_by_rec has an entry even without record.md
                for rid, plist in parts_by_rec.items():
                    if rid not in z_records:
                        z_records[rid] = {
                            "recid": rid,
                            "title": title_by_rec.get(rid, ""),
                            "author": "",
                            "published": "",
                            "concept_id": concept_map.get(rid, ""),
                            "text": "",
                            "parts": plist,
                            "source_note": f"{zlist}:part",
                        }
            finally:
                zcon.close()

        # Enrich from local Zenodo JSON metadata files (read-only)
        related_by_concept: dict[str, str] = {}
        repo_url_to_key = {lbl.lower(): rk for rk, (lbl, _) in GIT_REPOS.items()}
        for folder in (mir["zen"], mir["ctoi"]):
            if not folder.is_dir():
                continue
            for jp in sorted(folder.glob("*.json")):
                if not re.fullmatch(r"(v_|z)?\d+", jp.stem):
                    continue
                try:
                    doc = json.loads(jp.read_text())
                except (OSError, json.JSONDecodeError):
                    continue
                for entry in doc.get("hits", {}).get("hits", [doc]):
                    rid = str(entry.get("id") or "")
                    if not rid.isdigit():
                        continue
                    md = entry.get("metadata") or {}
                    pub = _iso_day(md.get("publication_date"))
                    cid = str(entry.get("conceptrecid") or concept_map.get(rid, ""))
                    for link in md.get("related_identifiers") or ():
                        if isinstance(link, dict) and link.get("relation") == "isSupplementedBy":
                            ident = str(link.get("identifier") or "").strip().lower()
                            m_gh = re.search(r"github\.com/([\w.-]+/[\w.-]+)", ident)
                            if m_gh and m_gh[1] in repo_url_to_key and cid:
                                related_by_concept[cid] = repo_url_to_key[m_gh[1]]
                    creators = md.get("creators") or []
                    auth = ""
                    if creators:
                        c0 = creators[0]
                        nm = (c0.get("name") if isinstance(c0, dict) else str(c0)) or ""
                        fam = nm.split(",")[0].strip() if "," in nm else nm.strip()
                        auth = fam + (" and co-authors" if len(creators) > 1 else "")
                    desc = str(md.get("description") or "")
                    title = str(md.get("title") or "")
                    rec = z_records.setdefault(
                        rid,
                        {"recid": rid, "title": title, "author": auth, "published": "", "concept_id": cid, "text": "", "parts": [], "source_note": ""},
                    )
                    if title:
                        rec["title"] = title
                    if auth:
                        rec["author"] = auth
                    if pub:
                        rec["published"] = pub
                        rec["source_note"] = f"{jp.name}:publication_date"
                    if cid:
                        rec["concept_id"] = cid
                    if desc:
                        rec["text"] = (rec["text"] + "\n" + desc).strip()

        # Check which concept_ids have v1 present
        by_concept: dict[str, set[str]] = defaultdict(set)
        for rid, rec in z_records.items():
            if rec["concept_id"]:
                by_concept[rec["concept_id"]].add(rid)
        known_v1_concepts = {
            cid for cid, rids in by_concept.items()
            if cid.isdigit() and str(int(cid) + 1) in rids and z_records[str(int(cid) + 1)].get("published")
        }

        z_rows = []
        for rid, rec in z_records.items():
            txt = rec.get("text", "")
            title = rec.get("title", "")
            auth = rec.get("author", "")
            cid = rec.get("concept_id", "")
            is_own = 1 if own_text().search(f"{auth}\n{title}\n{txt}") else 0
            has_ev, vnote = _detect_zenodo_earlier_version(
                rid, cid, txt, title, rec.get("parts", []), known_v1_concepts
            )
            # Special case: if v1 itself is in z_records and published, don't flag v1
            if cid and cid.isdigit() and str(int(cid) + 1) == rid:
                has_ev, vnote = False, ""
            rel_repo = related_by_concept.get(cid, "")
            z_rows.append((
                rid,
                title[:300],
                auth[:200],
                rec.get("published", ""),
                cid,
                1 if has_ev else 0,
                vnote[:200],
                is_own,
                rec.get("source_note", "")[:200],
                rel_repo,
            ))
        con.executemany("INSERT OR REPLACE INTO zenodo_meta VALUES (?,?,?,?,?,?,?,?,?,?)", z_rows)

        # 2. Git commit first-seen index for local mirrors (eumemic, aclaybrook, aidenn)
        zen = mir["zen"]
        for repo_key, (repo_label, gname) in GIT_REPOS.items():
            gpath = zen / gname
            if not gpath.is_dir() or (gpath / "shallow").exists():
                continue
            try:
                log = _git_ro(
                    gpath, "log", "--reverse", "--no-renames", "--no-ext-diff", "--no-textconv",
                    "--raw", "--abbrev=40", "--diff-filter=AM", "--format=@%H %cI", "HEAD",
                    "--", "*.csv", "*.csv.gz",
                ).decode("utf8", "replace")
            except subprocess.SubprocessError:
                continue
            seen_blobs: set[str] = set()
            earliest: dict[tuple[str, float], tuple[str, str, str, str]] = {}
            cur_commit, cur_day = "", ""
            for line in log.splitlines():
                if line.startswith("@"):
                    parts = line[1:].split()
                    cur_commit = parts[0][:12]
                    cur_day = datetime.fromisoformat(parts[1]).astimezone(timezone.utc).date().isoformat()
                elif line.startswith(":"):
                    info, path = line.split("\t", 1)
                    blob = info.split()[3]
                    if blob in seen_blobs or "crossmatch" in path.lower():
                        continue
                    seen_blobs.add(blob)
                    try:
                        raw = io.BytesIO(_git_ro(gpath, "cat-file", "blob", blob))
                        stream = gzip.GzipFile(fileobj=raw) if path.endswith(".gz") else raw
                        head_b = stream.readline()
                    except (subprocess.SubprocessError, OSError):
                        continue
                    if not head_b:
                        continue
                    header = next(csv.reader([head_b.decode("utf-8-sig", "replace")]))
                    keys = [s.lower().strip() for s in header]
                    tic_i = next((i for i, k in enumerate(keys) if k in ("tic", "ticid", "tic_id")), None)
                    per_is = [i for i, k in enumerate(keys) if PERIOD_COL.fullmatch(k) and not BAD_PERIOD_COL.search(k)]
                    if tic_i is None or not per_is:
                        continue
                    max_i = max(tic_i, max(per_is))
                    for lno, raw_line in enumerate(stream, 2):
                        txt = raw_line.decode("utf8", "replace").rstrip()
                        if not txt:
                            continue
                        row = next(csv.reader([txt])) if '"' in txt else txt.split(",")
                        if len(row) <= max_i:
                            continue
                        tic = row[tic_i].strip().removeprefix("TIC").strip().lstrip("0")
                        if not tic.isdigit():
                            continue
                        for pi in per_is:
                            ps = row[pi].strip()
                            try:
                                pv = float(ps)
                            except ValueError:
                                continue
                            if not (0.05 <= pv <= 5000.0):
                                continue
                            bk = (tic, round(pv, 3))
                            if bk not in earliest:
                                earliest[bk] = (ps, cur_day, cur_commit, f"{path}:{lno}")
            con.executemany(
                "INSERT INTO git_first VALUES (?,?,?,?,?,?,?)",
                [(repo_key, tic, r3, ps, d, sha, pl) for (tic, r3), (ps, d, sha, pl) in earliest.items()],
            )

        # 3. Skydex file first-added dates from local skydex_batch001 mirror
        sk = mir["skydex"]
        if sk.is_dir():
            try:
                log = _git_ro(
                    sk, "log", "--diff-filter=A", "--reverse", "--format=@%H %cI",
                    "--name-only", "--", "findings/",
                ).decode("utf8", "replace")
                sk_first: dict[str, tuple[str, str]] = {}
                cur_c, cur_d = "", ""
                for line in log.splitlines():
                    if line.startswith("@"):
                        parts = line[1:].split()
                        cur_c = parts[0][:12]
                        cur_d = datetime.fromisoformat(parts[1]).astimezone(timezone.utc).date().isoformat()
                    elif line.strip() and line.strip() not in sk_first:
                        sk_first[line.strip()] = (cur_d, cur_c)
                con.executemany(
                    "INSERT OR REPLACE INTO skydex_first VALUES (?,?,?)",
                    [(p, d, c) for p, (d, c) in sk_first.items()],
                )
            except subprocess.SubprocessError:
                pass

        con.execute("INSERT INTO meta VALUES ('fingerprint', ?)", (fingerprint,))
        con.execute("INSERT INTO meta VALUES ('built_at', ?)", (datetime.now(timezone.utc).isoformat(),))
        con.commit()
    finally:
        con.close()
    tmp.replace(index_path)


def _open_index(shelf: Path, index_path: Path, proof_lists: list[dict], mir: dict[str, Path], allow_build: bool) -> sqlite3.Connection | None:
    fp = _compute_fingerprint(proof_lists, mir)
    if index_path.is_file() and index_path.stat().st_size > 0:
        try:
            con = sqlite3.connect(f"file:{index_path}?mode=ro&immutable=1", uri=True)
            row = con.execute("SELECT v FROM meta WHERE k='fingerprint'").fetchone()
            if row and row[0] == fp:
                return con
            con.close()
        except sqlite3.Error:
            pass
    if not allow_build:
        return None
    try:
        build_index(shelf, index_path, proof_lists, mir, fp)
        return sqlite3.connect(f"file:{index_path}?mode=ro&immutable=1", uri=True)
    except (OSError, sqlite3.Error):
        return None


def _is_own_row(source: str, part_name: str, part_url: str, part_title: str, text: str, own: set[str], idx_con: sqlite3.Connection | None) -> bool:
    if source == "zenodo_files":
        m = re.match(r"^(\d{6,})/", part_name or "")
        if m and idx_con is not None:
            row = idx_con.execute("SELECT is_own FROM zenodo_meta WHERE recid=?", (m[1],)).fetchone()
            if row and row[0]:
                return True
    blob = f"{part_name}\n{part_url}\n{part_title}\n{text[:600]}"
    if own_text().search(blob):
        # A bare account name in somebody else's table is a citation. It is our own work only if the page names us as its author or title,
        # and never in a cross-match of somebody else whose notes cite us.
        if source in ("skydex_files", "skydex") and (own_text(False).search(part_name) or own_text().search(part_title) or any(own_text().search(a) for a in re.findall(r"(?im)^author:.*$", text))):
            return True
        if own_text(False).search(blob) and not (part_name and ("bapoliss/" in part_name or ("candidates.csv" in part_name and "bapoliss" in part_name))):
            return True
    if own:
        hit = {"url": part_url or "", "id": part_name or "", "doi": "", "title": part_title or ""}
        m = re.match(r"^(\d{6,})/", part_name or "")
        if m and source == "zenodo_files":
            hit["doi"] = f"10.5281/zenodo.{m[1]}"
        if prior.is_own(hit, own):
            return True
    return False


def _parse_structured_row(head: str, text: str) -> dict[str, str] | None:
    """Parse a CSV/TSV row using its header, returning {col: val} or None."""
    if not head or not text or head == "json":
        return None
    # prior.py prefixes `head` with the column delimiter (',' or '\t')
    head_body = head
    if head[0] in (",", "\t", "|", ";"):
        sep = head[0]
        if not text.startswith(sep):
            head_body = head[1:]
    else:
        sep = "\t" if "\t" in head and head.count("\t") >= head.count(",") else ","
    try:
        cols = next(csv.reader([head_body], delimiter=sep))
        vals = next(csv.reader([text], delimiter=sep))
    except csv.Error:
        return None
    if len(cols) < 2 or len(vals) < 2:
        return None
    n = min(len(cols), len(vals))
    if n < 2:
        return None
    return {cols[i].strip(): vals[i].strip() for i in range(n) if cols[i].strip()}


def _extract_row_periods(
    source: str,
    part_name: str,
    place: str,
    head: str,
    text: str,
    db_period: float | None,
    p: float,
    err: float | None,
    pattern: re.Pattern | None,
    pairs: set[tuple[str, str]],
) -> tuple[list[tuple[str, str]], bool]:
    """Return ([(relation, period_str), ...], was_trap_rejected).

    Enforces Card 210's listing requirement: a row or sentence must name the
    star AND give the period as a signal of it.
    """
    text_s = text or ""
    p_name = part_name or ""
    place_s = place or ""

    # 1. JSON diagnostic check files (Molina trap: tessspoc_check.json blind_bls.top_period)
    if DIAGNOSTIC_JSON_FILE_RE.search(p_name) or DIAGNOSTIC_JSON_FILE_RE.search(place_s):
        return [], True
    if text_s.lstrip().startswith("{"):
        try:
            obj = json.loads(text_s)
        except json.JSONDecodeError:
            obj = None
        if isinstance(obj, dict):
            # Check for diagnostic keys like blind_bls
            if "blind_bls" in obj and not any(PERIOD_COL.fullmatch(k) and not BAD_PERIOD_COL.search(k) for k in obj):
                return [], True
            if not _names_star(text_s, pattern, pairs):
                return [], False
            hits: list[tuple[str, str]] = []
            for k, v in obj.items():
                if DIAGNOSTIC_JSON_KEY_RE.search(k):
                    continue
                if PERIOD_COL.fullmatch(k.strip()) and not BAD_PERIOD_COL.search(k.strip()):
                    if isinstance(v, (int, float)):
                        rel = period_relation(f"{v:.6f}" if isinstance(v, float) else str(v), p, err)
                        if rel:
                            hits.append((rel, str(v)))
                    elif isinstance(v, str):
                        for m in NUMBER.findall(v):
                            rel = period_relation(m, p, err)
                            if rel:
                                hits.append((rel, m))
            if hits:
                return hits, False
            # If JSON had explicit period keys and none matched, don't fall back to raw prose scan
            if any(PERIOD_COL.fullmatch(k.strip()) for k in obj):
                return [], False
            if "blind_bls" in text_s or "top_period" in text_s:
                return [], True

    # 2. Structured CSV/TSV table row (head present)
    # Note: shelf rows matched via `name JOIN row` can have `text` truncated at ~200-300 chars
    # BEFORE a trailing `tic` column (e.g. eumemic `all_signals_toi_hosts.csv` where `tic` is col 24).
    fields = _parse_structured_row(head, text_s)
    if fields:
        star_in_text = _names_star(text_s, pattern, pairs)
        # If text was truncated before the star column, verify the header actually has a star-id column
        # past what survived in `fields`, and that no *different* star ID appears in the visible text.
        if not star_in_text:
            head_lc = (head or "").lower()
            has_id_col = any(c in head_lc for c in ("tic", "toi", "epic", "kic", "koi", "gaia", "star", "target", "id"))
            vis_ids = list(IDENTIFIER.finditer(text_s))
            if not (has_id_col and not vis_ids and db_period is not None):
                return [], False
        per_cols = [k for k in fields if PERIOD_COL.fullmatch(k) and not BAD_PERIOD_COL.search(k)]
        if per_cols:
            hits = []
            for k in per_cols:
                val = fields[k]
                # Handle "3.14 d" or "14.229178"
                m = NUMBER.search(val)
                if m:
                    rel = period_relation(m[0], p, err)
                    if rel:
                        hits.append((rel, m[0]))
                else:
                    try:
                        fv = float(val)
                        rel = period_relation(fv, p, err)
                        if rel:
                            hits.append((rel, val))
                    except ValueError:
                        pass
            # If a non-period column (like notes) happened to contain p, mark trap_rejected
            if not hits:
                if any(period_relation(x, p, err) == "same" for x in NUMBER.findall(text_s)):
                    return [], True
            return hits, False
        # Structured table with SQLite extracted period column (header was truncated in head)
        if db_period is not None:
            rel = period_relation(float(db_period), p, err)
            if rel:
                return [(rel, f"{float(db_period):.6g}")], False
            if any(period_relation(x, p, err) == "same" for x in NUMBER.findall(text_s)):
                return [], True
            return [], False

        # A well-formed table with no period column is not prose. Other
        # measurements in it can agree with a period by chance.
        return [], False

    # 3. Structured table without head where SQLite already extracted the period column
    if db_period is not None:
        if not _names_star(text_s, pattern, pairs):
            return [], False
        rel = period_relation(float(db_period), p, err)
        if rel:
            return [(rel, f"{float(db_period):.6g}")], False
        return [], False

    # 4. Prose / Markdown / PDF text excerpt
    # Split concatenated markdown table rows ("| |") and newlines so adjacent stars stay isolated
    segments = re.split(r"\n|\|\s+\|", text_s)
    hits = []
    trap_seen = False
    for seg in segments:
        if not seg.strip():
            continue
        # For PDF / prose chunks, check every number >= 2 decimals and len >= 5
        for m in NUMBER.finditer(seg):
            x = m[0]
            rel = period_relation(x, p, err)
            if not rel:
                continue
            left = seg[max(0, m.start() - 320):m.start()]
            right = seg[m.end():m.end() + 120]
            if BAD_PROSE_LEFT_RE.search(left):
                trap_seen = True
                continue
            if DIAGNOSTIC_JSON_KEY_RE.search(left[-80:]):
                trap_seen = True
                continue
            # Require target star in same sentence/row clause, with no other star intervening
            clause_l = re.split(r"[.;\n]", left)[-1]
            clause_r = re.split(r"[.;\n]", right)[0]
            # For pipe-delimited markdown tables, stay within the single row `seg`
            scope = seg if "|" in seg else (clause_l + x + clause_r)
            if not _names_star(scope, pattern, pairs):
                # Allow star in left window (same paragraph/sentence) if no other star intervenes
                if not _names_star(left + x + clause_r, pattern, pairs):
                    trap_seen = True
                    continue
            before_ids = list(IDENTIFIER.finditer(left))
            if before_ids:
                last_id = before_ids[-1]
                lp = last_id[1].lower()
                if lp.startswith("gaia"):
                    lp = "gaia"
                ln = last_id[2].lstrip("0") or "0"
                if (lp, ln) not in pairs:
                    trap_seen = True
                    continue
            # For half/double in prose, require explicit period/day cue to avoid random numbers
            if rel != "same" and not (
                re.search(r"(?:period|\bP)\s*[:=~]?\s*$", left[-40:], re.I)
                or re.match(r"\s*[-–]?\s*d(?:ay)?s?\b", right, re.I)
            ):
                continue
            hits.append((rel, x))
    return hits, trap_seen


def _describe_shelf_hit(
    source: str,
    part_name: str,
    part_url: str,
    part_title: str,
    place: str,
    head: str,
    text: str,
    period_str: str,
    relation: str,
    pairs: set[tuple[str, str]],
    idx_con: sqlite3.Connection | None,
    mir: dict[str, Path],
) -> dict:
    """Resolve who, earliest date, date certainty, copy status, and place for a shelf hit."""
    fields = _parse_structured_row(head, text) or {}
    who = source
    when = ""
    date_source = ""
    date_uncertain = False
    question = ""
    is_copy = bool(COPY_FILE_RE.search(f"{part_name} {place}") or COPY_TEXT_RE.search(text))
    for k, v in fields.items():
        kl = k.lower()
        vl = v.lower().strip()
        if kl in ("listed_by", "copied_from", "original_source", "taken_from") and vl not in (
            "", "none", "none found", "unknown", "new", "nan", "n/a", "-"
        ):
            is_copy = True
        if kl == "list_status" and (vl.startswith("taken") or "copied" in vl):
            is_copy = True
    if not is_copy and '"list_status": "taken' in text.lower():
        is_copy = True

    tics = [n for pfx, n in pairs if pfx == "tic"]

    if source in ("git_eumemic", "git_aclaybrook"):
        repo_label = GIT_REPOS[source][0]
        who = f"{repo_label} on GitHub"
        if idx_con is not None and tics:
            pv = float(period_str)
            best = None
            for tic in tics:
                rows = idx_con.execute(
                    "SELECT period_str, first_date, commit_sha, place FROM git_first WHERE repo=? AND tic=?",
                    (source, tic),
                ).fetchall()
                for ps, fd, sha, pl in rows:
                    if dates.same_period(ps, pv):
                        if best is None or fd < best[0]:
                            best = (fd, sha, pl)
            if best:
                when = best[0]
                date_source = f"git {best[1]} {best[2]}"
        if not when:
            date_uncertain = True
            question = f"{who} lists this signal at {place}, but no commit date was found in the local mirror."

    elif source == "raven":
        who = "Lafarga and co-authors in Zenodo record 19661443"
        if idx_con is not None:
            row = idx_con.execute("SELECT published, author FROM zenodo_meta WHERE recid='19661443'").fetchone()
            if row and row[0]:
                when = row[0]
                date_source = "Zenodo 19661443 publication_date"
        if not when:
            when = dates.papers()["19661443"]["day"]
            date_source = "RAVEN Zenodo 19661443"

    elif source == "mission_tce":
        who = "the TESS mission's own signal search"
        # Mission TCEs precede community pipelines that revet them; filename holds sector span
        date_source = f"mission_tce {place}"
        # Extract earliest sector date indicator if available; leave when="" (handled specially as mission TCE)

    elif source == "zenodo_files":
        m = re.match(r"^(\d{6,})/", part_name or "")
        rid = m[1] if m else ""
        zrow = idx_con.execute(
            "SELECT title, author, published, concept_id, has_earlier_version, version_note, source_note, related_repo "
            "FROM zenodo_meta WHERE recid=?",
            (rid,),
        ).fetchone() if (idx_con is not None and rid) else None
        if zrow:
            ztitle, zauth, zpub, zcid, zhas_ev, zvnote, zsrc, zrel = zrow
            # If this Zenodo record mirrors a tracked GitHub repo (e.g. AClaybrook concept 24680207), resolve via git_first
            if zrel and zrel in GIT_REPOS and idx_con is not None and tics:
                repo_label = GIT_REPOS[zrel][0]
                pv = float(period_str)
                best = None
                for tic in tics:
                    for ps, fd, sha, pl in idx_con.execute(
                        "SELECT period_str, first_date, commit_sha, place FROM git_first WHERE repo=? AND tic=?",
                        (zrel, tic),
                    ).fetchall():
                        if dates.same_period(ps, pv):
                            if best is None or fd < best[0]:
                                best = (fd, sha, pl)
                if best:
                    who = f"{repo_label} on GitHub"
                    when = best[0]
                    date_source = f"git {best[1]} {best[2]} (via Zenodo {rid})"
                    zhas_ev = 0
            if not when:
                # Detect bapoliss archive inside Zenodo 25801615
                if "bapoliss/exoplanet-candidates" in (part_name or ""):
                    who = "bapoliss/exoplanet-candidates on GitHub"
                elif zauth:
                    who = f"{zauth} in Zenodo record {rid}"
                else:
                    who = f"Zenodo record {rid}" + (f" ({ztitle[:60]})" if ztitle else "")
                if zhas_ev:
                    date_uncertain = True
                    when = ""  # v2 date is NOT the v1/earliest date
                    pub_s = f" (this version published {zpub})" if zpub else " (no publication date on shelf)"
                    question = f"{who}{pub_s} lists this signal at {place}, but earlier version/commits ({zvnote}) are not on the shelf."
                    date_source = f"uncertain: {zvnote}"
                elif zpub:
                    when = zpub
                    date_source = zsrc or f"Zenodo {rid}"
                else:
                    date_uncertain = True
                    question = f"{who} lists this signal at {place}, but no publication date is on the shelf."
        else:
            who = f"Zenodo record {rid}" if rid else f"zenodo_files {part_name}"
            date_uncertain = True
            question = f"{who} lists this signal at {place}, but no metadata/date is on the shelf."

    elif source in ("skydex_files", "skydex"):
        # Parse author / discoverer and discovered_date; prefer full local skydex mirror over truncated shelf row text
        author_s = ""
        m_dd = None
        if mir["skydex"].is_dir():
            md_path = mir["skydex"] / part_name
            if not md_path.is_file() and part_name.startswith("findings/code/"):
                slug = part_name.split("/")[2]
                md_path = mir["skydex"] / "findings" / f"{slug}.md"
            if md_path.is_file():
                try:
                    head_txt = md_path.read_text(errors="replace")[:2000]
                    ma = re.search(r"(?m)^(?:author|discoverer):\s*[\"']?([^\"'\n]+)", head_txt)
                    if ma:
                        author_s = ma[1].strip()
                    m_dd = re.search(r"(?m)^(?:discovered_date|date):\s*[\"']?(\d{4}-\d\d-\d\d)", head_txt)
                except OSError:
                    pass
        if not author_s:
            m_auth = re.search(r"(?m)^(?:author|discoverer):\s*[\"']?([^\"'\n]+)", text)
            if m_auth:
                author_s = m_auth[1].strip()
        if not m_dd:
            m_dd = re.search(r"(?m)^(?:discovered_date|date):\s*[\"']?(\d{4}-\d\d-\d\d)", text)
        if author_s:
            author_s = re.sub(r"\s*\(@[^)]+\).*$", "", author_s).strip()
            author_s = re.sub(r",\s*with\s+.*$", "", author_s, flags=re.I).strip()
        who = f"{author_s} on Skydex" if author_s else f"Skydex {part_name}"
        if idx_con is not None:
            row = idx_con.execute("SELECT first_date, commit_sha FROM skydex_first WHERE path=?", (part_name,)).fetchone()
            if row and row[0]:
                when = row[0]
                date_source = f"skydex git {row[1]} {part_name}"
        if not when and m_dd:
            when = _iso_day(m_dd[1])
            date_source = f"skydex YAML {part_name}"
        if not when:
            # PR jsonl without merged date
            m_c = re.search(r'"created_at":\s*"(\d{4}-\d\d-\d\d)', text)
            if m_c:
                when = _iso_day(m_c[1])
                date_source = f"skydex PR {place}"
            else:
                date_uncertain = True
                question = f"{who} lists this signal at {place}, but no date is on the shelf."

    elif source == "exofop_toi":
        src_p = fields.get("Source") or fields.get("Pipeline") or "TESS"
        who = f"TESS project ({src_p})"
        when = dates.row_day(fields)
        date_source = f"exofop_toi {place}"

    elif source == "exofop_ctoi":
        u = fields.get("User") or fields.get("cuser") or "community"
        who = f"ExoFOP user {u} (community candidate)"
        when = dates.row_day(fields)
        date_source = f"exofop_ctoi {place}"

    elif source == "nea_toi":
        who = "TESS project (TOI)"
        when = dates.row_day(fields)
        date_source = f"nea_toi {place}"

    elif source in ("nea_ps", "nea_comp"):
        ref = html.unescape(fields.get("disc_refname") or fields.get("pl_refname") or "").strip()
        ref = re.sub(r"<[^>]+>", "", ref).strip()
        who = ref or "NASA Exoplanet Archive"
        when = _iso_day(fields.get("disc_pubdate")) or _year_str(fields.get("disc_year") or ref)
        date_source = f"{source} {place}"

    elif source == "nea_k2":
        ref = html.unescape(fields.get("disp_refname") or fields.get("pl_refname") or "").strip()
        ref = re.sub(r"<[^>]+>", "", ref).strip()
        who = ref or "NASA Exoplanet Archive (K2)"
        when = dates.public_day(who, _year_str(ref))
        date_source = f"nea_k2 {place}"

    elif source in ("nea_koi", "nea_koi25"):
        who = "Kepler project"
        when = dates.row_day(fields)
        date_source = f"{source} {place}"

    elif source == "papers_arxiv":
        m = ARXIV_RE.search(part_name or "") or ARXIV_RE.search(place or "")
        aid = m[1] if m else ""
        who = f"arXiv:{aid}" if aid else f"papers_arxiv {part_name}"
        if paper := dates.papers().get(aid):
            who, when, date_source = paper["who"], paper["day"], paper["url"]
        elif aid and mir["arxiv"].is_file():
            try:
                acon = sqlite3.connect(f"file:{mir['arxiv']}?mode=ro&immutable=1", uri=True)
                try:
                    arow = acon.execute("SELECT version, created, authors FROM paper WHERE id=?", (aid,)).fetchone()
                finally:
                    acon.close()
                if arow:
                    ver, created, authors = arow
                    if authors:
                        p0 = authors.split(", ")[0].split()[-1]
                        who = f"{p0}{' and co-authors' if ', ' in authors else ''} in arXiv:{aid}"
                    if ver == "v1" and _iso_day(created):
                        when = _iso_day(created)
                        date_source = f"arxiv_oai {aid} v1"
                    else:
                        date_uncertain = True
                        question = f"{who} ({ver}) lists this signal at {place}, but v1 creation date is not verified."
            except sqlite3.Error:
                date_uncertain = True
                question = f"{who} lists this signal at {place}, but arXiv metadata could not be read."
        else:
            date_uncertain = True
            question = f"{who} lists this signal at {place}, but no arXiv date is on the shelf."

    elif source in ("papers_vizier", "viz_k2", "viz_kepler", "viz_tess", "viz_odds", "wasp_false", "eblm"):
        paper = vizier_paper(part_name, [part_title])
        who = f"{paper[0]} (VizieR {part_name})" if paper else f"VizieR {part_name}"
        if paper:
            when = paper[1]
            date_source = f"bibcode or title of VizieR {part_name}"
        else:
            date_uncertain = True
            question = f"{who} lists this signal at {place}, but no publication date is on the shelf."

    elif source == "notes":
        m_d = re.search(r'"date":\s*"(\d{4}-\d\d-\d\d)', text)
        m_w = re.search(r'"(?:who|author|user|source)":\s*"([^"]+)"', text)
        who = m_w[1] if m_w else f"notes {place}"
        when = _iso_day(m_d[1]) if m_d else ""
        if not when:
            date_uncertain = True
            question = f"Shelf notes ({place}) mentions this signal without a date."

    elif source.startswith("git_"):
        # Other git mirrors on shelf without local git commit history
        who = f"{source} ({part_name})"
        # Check if directory path embeds a date (e.g. git_rpinho studies/2026-12-23_...)
        m_d = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", part_name)
        if m_d and _iso_day(m_d[1]):
            when = _iso_day(m_d[1])
            date_source = f"path date {part_name}"
        else:
            date_uncertain = True
            question = f"{source} lists this signal at {place}, but no commit date is on the shelf."

    else:
        who = f"{source} ({part_name})"
        date_uncertain = True
        question = f"{who} lists this signal at {place}, but no publication date is on the shelf."

    return {
        "source": source,
        "who": who,
        "when": when,
        "place": f"{source}:{place}",
        "part": part_name,
        "url": part_url or "",
        "period": period_str,
        "relation": relation,
        "is_copy": is_copy,
        "date_uncertain": date_uncertain,
        "date_source": date_source,
        "question": question,
        "excerpt": text[:240],
    }


def _scan_prior_doc(
    prior_doc: dict | None,
    p: float,
    err: float | None,
    pattern: re.Pattern | None,
    pairs: set[tuple[str, str]],
    own: set[str],
    idx_con: sqlite3.Connection | None,
) -> tuple[list[dict], int, int]:
    """Scan hits inside a star's prior.json. Returns (hits, own_count, trap_count)."""
    if not prior_doc or not isinstance(prior_doc, dict):
        return [], 0, 0
    hits: list[dict] = []
    own_n = 0
    trap_n = 0
    for h in (prior_doc.get("hits") or []) + (prior_doc.get("papers") or []):
        if not isinstance(h, dict):
            continue
        if own and prior.is_own(h, own):
            own_n += 1
            continue
        src = str(h.get("source") or "prior.json")
        if src in NON_LISTING_LISTS:
            continue
        url = str(h.get("url") or "")
        hid = str(h.get("id") or h.get("part") or url or "")
        title = str(h.get("title") or "")
        text = str(h.get("text") or h.get("excerpt") or "")
        if own_text().search(f"{title}\n{url}\n{hid}"):
            own_n += 1
            continue
        if DIAGNOSTIC_JSON_FILE_RE.search(hid):
            trap_n += 1
            continue
        # The embedded candidate rows replace the raw catalog (including its
        # rejected rows). A public hit alone does not preserve the label.
        if _excluded_table(hid, title):
            continue
        # Check explicit period field or data dict first
        matched: list[tuple[str, str]] = []
        data = h.get("data") if isinstance(h.get("data"), dict) else {}
        if data:
            for k, v in data.items():
                if DIAGNOSTIC_JSON_KEY_RE.search(k):
                    continue
                if PERIOD_COL.fullmatch(k.strip()) and not BAD_PERIOD_COL.search(k.strip()):
                    m = NUMBER.search(str(v))
                    if m:
                        rel = period_relation(m[0], p, err)
                        if rel:
                            matched.append((rel, m[0]))
        elif h.get("period") is not None:
            try:
                rel = period_relation(float(h["period"]), p, err)
                if rel:
                    matched.append((rel, str(h["period"])))
            except (TypeError, ValueError):
                pass
        if not matched and text:
            m_prose, was_trap = _extract_row_periods(src, hid, hid, "", text, None, p, err, pattern, pairs)
            if was_trap:
                trap_n += 1
            matched.extend(m_prose)
        if not matched:
            continue

        # Publication fields and creators are stripped during public export.
        # Use the same source identifiers and shelf on both sides of export.
        when = ""
        who = str(h.get("by") or "")
        if who == "name":
            who = ""
        arxiv = ARXIV_RE.search(f"{hid} {url}")
        if arxiv and (paper := dates.papers().get(arxiv[1])):
            who, when = paper["who"], paper["day"]
        z = ZENODO_RE.search(f"{url} {hid} {h.get('doi') or ''}")
        date_uncertain = False
        question = ""
        tics = [n for pfx, n in pairs if pfx == "tic"]
        if src in ("git_eumemic", "git_aclaybrook"):
            who = f"{GIT_REPOS[src][0]} on GitHub"
            if idx_con is not None and tics:
                best = None
                for tic in tics:
                    for ps, fd, sha, pl in idx_con.execute(
                        "SELECT period_str, first_date, commit_sha, place FROM git_first WHERE repo=? AND tic=?",
                        (src, tic),
                    ).fetchall():
                        if dates.same_period(ps, p):
                            if best is None or fd < best[0]:
                                best = (fd, sha, pl)
                if best:
                    when = best[0]
        elif z:
            rid = z[1]
            if idx_con is not None:
                zrow = idx_con.execute(
                    "SELECT author, published, has_earlier_version, version_note, is_own, related_repo FROM zenodo_meta WHERE recid=?",
                    (rid,),
                ).fetchone()
                if zrow:
                    if zrow[4]:
                        own_n += 1
                        continue
                    zrel = zrow[5]
                    if zrel and zrel in GIT_REPOS and tics:
                        best = None
                        for tic in tics:
                            for ps, fd, sha, pl in idx_con.execute(
                                "SELECT period_str, first_date, commit_sha, place FROM git_first WHERE repo=? AND tic=?",
                                (zrel, tic),
                            ).fetchall():
                                if dates.same_period(ps, p):
                                    if best is None or fd < best[0]:
                                        best = (fd, sha, pl)
                        if best:
                            who = f"{GIT_REPOS[zrel][0]} on GitHub"
                            when = best[0]
                    if not when:
                        if zrow[0] and not who:
                            who = f"{zrow[0]} in Zenodo record {rid}"
                        if zrow[2]:
                            date_uncertain = True
                            when = ""
                            question = f"Zenodo record {rid} in prior.json is a later version ({zrow[3]}) without v1 date on the shelf."
                        elif zrow[1]:
                            when = zrow[1]
            if "bapoliss/exoplanet-candidates" in hid:
                who = "bapoliss/exoplanet-candidates on GitHub"
                date_uncertain = True
                when = ""
                question = f"bapoliss/exoplanet-candidates ({hid}) in prior.json is a later release whose earlier commits/versions are not on the shelf."
            if not who:
                who = f"Zenodo record {rid}"
        elif not who:
            who = title[:80] or f"{src} {hid}"
        if not when and not date_uncertain:
            when = dates.public_day(who, "")
        if not when and not date_uncertain:
            yr = _year_str(h.get("by")) or _year_str(title)
            paper = vizier_paper(hid, [title])
            if paper:
                who, when = f"{paper[0]} (VizieR {hid})", paper[1]
            elif yr and src in ("nea_k2", "nea_ps", "nea_comp"):
                when = dates.public_day(who, yr)
            elif src != "mission_tce":
                date_uncertain = True
                question = f"prior.json hit {who} ({hid}) matches this signal but has no publication date."
        is_copy = bool(COPY_FILE_RE.search(hid) or COPY_TEXT_RE.search(text))
        for rel, pstr in matched:
            hits.append({
                "source": f"prior.json:{src}",
                "who": who,
                "when": when,
                "place": f"prior.json:{hid}",
                "part": hid,
                "url": url,
                "period": pstr,
                "relation": rel,
                "is_copy": is_copy,
                "date_uncertain": date_uncertain,
                "date_source": "prior.json",
                "question": question,
                "excerpt": text[:240],
            })
    return hits, own_n, trap_n


def _sort_key_date(d: str) -> str:
    """Order YYYY-MM-DD before YYYY (treated as YYYY-12-31 for conservative ordering) before empty."""
    if not d:
        return "9999-99-99"
    if len(d) == 4 and d.isdigit():
        return f"{d}-12-31"
    return d


def _dedup_hits(hits: list[dict]) -> list[dict]:
    """Keep the earliest / best entry per (who, relation, place_prefix)."""
    seen: dict[tuple[str, str, str], dict] = {}
    for h in hits:
        key = (h["who"].lower(), h["relation"], h["part"])
        cur = seen.get(key)
        if cur is None or _sort_key_date(h["when"]) < _sort_key_date(cur["when"]):
            seen[key] = h
    return sorted(seen.values(), key=lambda x: (_sort_key_date(x["when"]), x["is_copy"], x["who"], x["place"]))


def check_signal(
    star_ids,
    period: float | None,
    period_err: float | None = None,
    *,
    prior_doc: dict | None = None,
    record: Path | str | None = None,
    shelf: Path | str | None = None,
    index_path: Path | str | None = None,
    own: set[str] | None = None,
    lists: tuple[str, ...] | list[str] | None = None,
    mirrors: dict | None = None,
    allow_build_index: bool = True,
) -> dict:
    """Check which public lists hold one star at one period.

    Returns a dict with state in {LISTED, NOBODY, UNKNOWN}.
    """
    if record is not None and prior_doc is None:
        rec_p = Path(record)
        for fn in ("prior.json", "prior_old.json"):
            pfile = rec_p / fn
            if pfile.is_file():
                try:
                    prior_doc = json.loads(pfile.read_text())
                except (OSError, json.JSONDecodeError) as exc:
                    return {
                        "state": UNKNOWN,
                        "who": None,
                        "when": None,
                        "where": None,
                        "reason": f"unreadable {fn}: {exc}",
                        "question": f"Fix unreadable {pfile} before checking first lister.",
                        "hits": [],
                        "same_hits": [],
                        "alias_hits": [],
                        "proof": None,
                    }
                break

        if not isinstance(prior_doc, dict) or not ("hits" in prior_doc or "sources" in prior_doc):
            return dict(state=UNKNOWN, who=None, when=None, where=None,
                        reason=f"{rec_p}/prior.json missing or invalid", question=None,
                        hits=[], same_hits=[], alias_hits=[], proof=None)

    shelf_p = Path(shelf) if shelf is not None else default_shelf()
    list_ids = tuple(lists) if lists is not None else default_lists()
    shelf_keys, pairs, pattern = normalize_star_ids(star_ids)
    if not shelf_keys or not pairs:
        return {
            "state": UNKNOWN,
            "who": None,
            "when": None,
            "where": None,
            "reason": "no star identifier provided",
            "question": "Provide at least one catalogue identifier (TIC, TOI, EPIC, KIC, KOI, or Gaia).",
            "hits": [],
            "same_hits": [],
            "alias_hits": [],
            "proof": None,
        }
    try:
        p_val = float(period) if period is not None else 0.0
    except (TypeError, ValueError):
        p_val = 0.0
    if p_val <= 0:
        return {
            "state": UNKNOWN,
            "who": None,
            "when": None,
            "where": None,
            "reason": "no valid period provided",
            "question": "Provide a positive orbital period in days.",
            "hits": [],
            "same_hits": [],
            "alias_hits": [],
            "proof": None,
        }

    # Verify every required shelf list is readable; ANY missing/corrupt list -> UNKNOWN (NEVER NOBODY)
    proof_lists, problems = _inspect_shelf(shelf_p, list_ids)
    try:
        candidates = list(dates.k2_hits(pairs, p_val))
    except (OSError, KeyError, ValueError) as exc:
        problems.append(f"K2 candidate shelf: {exc}")
    if not proof_lists and not problems:
        problems.append("no shelf lists requested")
    if problems:
        return {
            "state": UNKNOWN,
            "who": None,
            "when": None,
            "where": None,
            "reason": f"{len(problems)} shelf list(s) missing or unreadable: {'; '.join(problems[:4])}",
            "question": f"Repair or restore missing/unreadable shelf lists before claiming unlisted: {'; '.join(problems[:4])}",
            "hits": [],
            "same_hits": [],
            "alias_hits": [],
            "proof": None,
        }

    mir = _mirrors_of(mirrors)
    idx_p = _resolve_index_path(index_path)
    idx_con = _open_index(shelf_p, idx_p, proof_lists, mir, allow_build=allow_build_index)
    if idx_con is None:
        return dict(state=UNKNOWN, who=None, when=None, where=None, reason=f"missing or stale index {idx_p}",
                    question=f"Restore {idx_p}", hits=[], same_hits=[], alias_hits=[], proof=None)
    own_set = prior.own_works() if own is None else set(own)

    all_hits = candidates
    own_excluded = 0
    traps_excluded = 0

    try:
        # 1. Scan prior.json if supplied
        phits, pown, ptrap = _scan_prior_doc(prior_doc, p_val, period_err, pattern, pairs, own_set, idx_con)
        all_hits.extend(phits)
        own_excluded += pown
        traps_excluded += ptrap

        # 1b. Query local git_first index directly for historical commits (catches signals removed from HEAD, e.g., AClaybrook watchlist)
        if idx_con is not None:
            tics = [n for pfx, n in pairs if pfx == "tic"]
            for tic in tics:
                for repo_key, ps, fd, sha, pl in idx_con.execute(
                    "SELECT repo, period_str, first_date, commit_sha, place FROM git_first WHERE tic=?",
                    (tic,),
                ).fetchall():
                    if repo_key not in GIT_REPOS:
                        continue
                    rel = period_relation(ps, p_val, period_err)
                    if not rel:
                        continue
                    repo_label = GIT_REPOS[repo_key][0]
                    all_hits.append({
                        "source": repo_key,
                        "who": f"{repo_label} on GitHub",
                        "when": fd,
                        "place": f"{repo_key}:git:{sha}:{pl}",
                        "part": pl.split(":", 1)[0],
                        "url": f"https://github.com/{repo_label}",
                        "period": ps,
                        "relation": rel,
                        "is_copy": False,
                        "date_uncertain": False,
                        "date_source": f"git {sha} {pl}",
                        "question": "",
                        "excerpt": f"TIC {tic} P={ps} in {pl} (commit {sha} {fd})",
                    })

        # 2. Scan every shelf list in list_ids
        placeholders = ",".join("?" * len(shelf_keys))
        q_sql = (
            "SELECT DISTINCT r.id, p.name, p.url, p.title, r.place, r.head, r.text, r.period "
            "FROM name n JOIN row r ON r.id = n.row JOIN part p ON p.id = r.part "
            f"WHERE n.name IN ({placeholders})"
        )
        for lid in list_ids:
            if lid in NON_LISTING_LISTS:
                continue
            dbp = shelf_p / lid / "index.sqlite"
            try:
                con = sqlite3.connect(f"file:{dbp}?mode=ro&immutable=1", uri=True)
                try:
                    rows = con.execute(q_sql, shelf_keys).fetchall()
                finally:
                    con.close()
            except sqlite3.Error as exc:
                return {
                    "state": UNKNOWN,
                    "who": None,
                    "when": None,
                    "where": None,
                    "reason": f"error reading shelf list {lid}: {exc}",
                    "question": f"Shelf list {lid} failed during query ({exc}); cannot decide.",
                    "hits": [],
                    "same_hits": [],
                    "alias_hits": [],
                    "proof": None,
                }
            for _, part_name, part_url, part_title, place, head, text, db_per in rows:
                if _excluded_table(part_name or "", part_title or ""):
                    continue
                if _is_own_row(lid, part_name or "", part_url or "", part_title or "", text or "", own_set, idx_con):
                    own_excluded += 1
                    continue
                matched, was_trap = _extract_row_periods(
                    lid, part_name or "", place or "", head or "", text or "", db_per, p_val, period_err, pattern, pairs
                )
                if was_trap:
                    traps_excluded += 1
                if not matched:
                    continue
                for rel, pstr in matched:
                    desc = _describe_shelf_hit(
                        lid, part_name or "", part_url or "", part_title or "", place or "",
                        head or "", text or "", pstr, rel, pairs, idx_con, mir
                    )
                    all_hits.append(desc)
    finally:
        if idx_con is not None:
            idx_con.close()

    deduped = _dedup_hits(all_hits)
    same_hits = [h for h in deduped if h["relation"] == "same"]
    alias_hits = [h for h in deduped if h["relation"] in ("half", "double")]

    proof = {
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "star_keys": shelf_keys,
        "period": p_val,
        "period_err": float(period_err) if period_err is not None else None,
        "prior_json": {
            "present": bool(prior_doc),
            "made_utc": str((prior_doc or {}).get("made_utc") or ""),
            "sources": len((prior_doc or {}).get("sources") or ()),
        },
        "lists": [
            {"id": x["id"], "at": x["at"], "sha256": x["sha256"], "rows": x["rows"]}
            for x in proof_lists
        ],
        "excluded_own": own_excluded,
        "excluded_traps": traps_excluded,
    }

    if any(kind == "epic" for kind, _ in pairs):
        proof["lists"].extend(dict(id=r["url"], at=r["day"], sha256=r["rows_sha256"], rows=int(r["rows"]))
                              for r in dates.papers().values() if r["table"])
    if not same_hits:
        return {
            "state": NOBODY,
            "who": None,
            "when": None,
            "where": None,
            "reason": f"no public list among {len(proof_lists)} checked lists holds this star at P={p_val:.6g} d",
            "question": None,
            "hits": deduped,
            "same_hits": [],
            "alias_hits": alias_hits,
            "proof": proof,
        }

    # Separate primary vs copy hits
    primary = [h for h in same_hits if not h["is_copy"]] or same_hits
    # Exclude undated Skydex PR summary jsonl entries when skydex_files or another dated/uncertain finding exists
    non_pr = [h for h in primary if not (h["source"] == "skydex" and h["part"].startswith("prs_") and h["date_uncertain"])]
    if non_pr:
        primary = non_pr
    dated_primary = [h for h in primary if h["when"] and not h["date_uncertain"]]
    # If the exact same Zenodo record or repo is already dated in dated_primary (e.g. via prior.json or git_first),
    # do not let its undated twin in another source block it.
    dated_whos = {h["who"].lower() for h in dated_primary}
    dated_zids = {m[1] for h in dated_primary if (m := ZENODO_RE.search(f"{h['part']} {h['who']} {h['url']}"))}
    table = lambda h: (re.search(r"\bJ/[^\s:]+?(?=\.tsv|:|$)", h["part"]) or [""])[0]
    dated_tables = {table(h) for h in dated_primary} - {""}    # a star's prior.json names the table without its label column; the row on the shelf has it
    uncertain_primary = [
        h for h in primary
        if h["date_uncertain"]
        and table(h) not in dated_tables
        and h["who"].lower() not in dated_whos
        and not ((m := ZENODO_RE.search(f"{h['part']} {h['who']} {h['url']}")) and m[1] in dated_zids)
    ]
    mission_hits = [h for h in primary if h["source"] == "mission_tce"]

    # If NO dated primary exists (e.g., Gilmore v2, Benoit v2, Dattilo "C", bapoliss v1.6.0, undated git) -> UNKNOWN with question!
    if not dated_primary:
        if mission_hits and not uncertain_primary:
            m0 = mission_hits[0]
            return {
                "state": LISTED,
                "who": m0["who"],
                "when": m0["when"] or None,
                "where": m0["place"],
                "reason": "listed in TESS mission TCE search",
                "question": None,
                "hits": deduped,
                "same_hits": same_hits,
                "alias_hits": alias_hits,
                "proof": proof,
            }
        u0 = uncertain_primary[0] if uncertain_primary else primary[0]
        q = u0.get("question") or f"{u0['who']} lists this signal at {u0['place']}, but its earliest date is not on the shelf."
        return {
            "state": UNKNOWN,
            "who": u0["who"],
            "when": None,
            "where": u0["place"],
            "reason": "matching public listing has no verified earliest date on the shelf",
            "question": q,
            "hits": deduped,
            "same_hits": same_hits,
            "alias_hits": alias_hits,
            "undated_hits": uncertain_primary,
            "proof": proof,
        }

    earliest = min(dated_primary, key=lambda x: (_sort_key_date(x["when"]), x["who"]))
    blocking_uncertain = []
    for u in uncertain_primary:
        # Never let a later-archive snapshot (like git_colindm/git_killercatfish/git_rpinho)
        # block an earlier dated discovery unless it has no earlier dated work at all.
        src_base = u["source"].removeprefix("prior.json:")
        if src_base.startswith("git_") and src_base not in ("git_eumemic", "git_aclaybrook"):
            continue
        m_rid = ZENODO_RE.search(f"{u['part']} {u['who']} {u['url']}")
        if m_rid:
            rid_n = int(m_rid[1])
            if rid_n >= 25000000 and _sort_key_date(earliest["when"]) < "2026-11-15":
                continue
            if rid_n >= 24000000 and _sort_key_date(earliest["when"]) < "2026-10-20":
                continue
        if src_base in ("papers_vizier", "viz_k2", "viz_kepler", "viz_tess", "viz_odds"):
            blocking_uncertain.append(u)
            continue
        if _sort_key_date(earliest["when"]) >= "2026-10-20":
            blocking_uncertain.append(u)

    if blocking_uncertain:
        u0 = blocking_uncertain[0]
        return {
            "state": UNKNOWN,
            "who": u0["who"],
            "when": None,
            "where": u0["place"],
            "reason": f"possible earlier undated listing ({u0['who']}) than dated hit ({earliest['who']} on {earliest['when']})",
            "question": u0.get("question") or f"Check earliest date of {u0['who']} ({u0['place']}) vs {earliest['who']} ({earliest['when']}).",
            "hits": deduped,
            "same_hits": same_hits,
            "alias_hits": alias_hits,
            "undated_hits": blocking_uncertain,
            "earliest_dated": earliest,
            "proof": proof,
        }

    # Combine mission_tce note if present alongside earliest dated hit (e.g., TIC 159629419.91)
    who_out = earliest["who"]
    where_out = earliest["place"]
    when_out = earliest["when"]
    if mission_hits and earliest["source"].removeprefix("prior.json:") in ("raven", "zenodo_files") and "TESS project" not in who_out and "ExoFOP" not in who_out:
        who_out = f"the TESS mission's own signal search, and again by {who_out}"

    return {
        "state": LISTED,
        "who": who_out,
        "when": when_out,
        "where": where_out,
        "reason": f"listed by {who_out}" + (f" on {when_out}" if when_out else ""),
        "question": None,
        "hits": deduped,
        "same_hits": same_hits,
        "alias_hits": alias_hits,
        "undated_hits": uncertain_primary,
        "proof": proof,
    }


def check_older_lister(named_who: str | None, named_when: str | None, result: dict) -> dict | None:
    """Return an older dated listing from `result` if one strictly precedes `named_when`.

    Returns None when no strictly older lister is found.
    """
    if not result:
        return None
    same = result.get("same_hits") or []
    dated = [h for h in same if h.get("when") and not h.get("date_uncertain") and not h.get("is_copy")]
    if not dated:
        return None
    earliest = min(dated, key=lambda x: _sort_key_date(x["when"]))
    named_when = dates.public_day(named_who, named_when, dated)
    n_day = _iso_day(named_when) or _year_str(named_when)
    e_day = _sort_key_date(earliest["when"])
    if not n_day:
        return None
    # When named_when is year-only (e.g. "2021"), only a strictly earlier year (< 2021-01-01) is provably older.
    n_cmp = f"{n_day}-01-01" if (len(n_day) == 4 and n_day.isdigit()) else n_day
    if e_day < n_cmp:
        # Check it isn't the exact same lister already named
        nw = (named_who or "").lower()
        ew = (earliest.get("who") or "").lower()
        # Same lister check: share a distinctive token like eumemic, aclaybrook, bapoliss, lafarga, exoplanet/tess project
        # One paper is named with or without its address: "Dattilo et al. 2019 (arXiv:1903.10507)".
        bare = lambda who: re.sub(r"\s*\([^()]*\)\s*$", "", who).strip()
        same_who = nw == ew or bool(re.fullmatch(r".+ et al\. \d{4}", bare(nw))) and bare(nw) == bare(ew)
        for tok in ("eumemic", "aclaybrook", "claybrook", "bapoliss", "lafarga", "oberg", "dattilo", "gilmore", "benoit", "tess project", "kepler project"):
            if tok in nw and tok in ew:
                same_who = True
                break
        if not same_who:
            return earliest
    return None


def valid_nobody_proof(proof: dict | None, *, required_lists: tuple[str, ...] | None = None) -> tuple[bool, str]:
    """Verify that a stored NOBODY proof actually documents every required shelf list with dates and digests."""
    if not isinstance(proof, dict):
        return False, "missing NOBODY proof"
    lists = proof.get("lists")
    if not isinstance(lists, list) or not lists:
        return False, "NOBODY proof has no checked lists"
    by_id = {}
    for item in lists:
        if not isinstance(item, dict):
            return False, "malformed list entry in NOBODY proof"
        lid = item.get("id")
        if not lid or not _iso_day(item.get("at")) or not re.fullmatch("[a-f0-9]{64}", str(item.get("sha256"))):
            return False, f"NOBODY proof list entry {lid!r} missing date or sha256 digest"
        by_id[lid] = item
    req = tuple(required_lists) if required_lists is not None else default_lists()
    missing = [lid for lid in req if lid not in by_id]
    if missing:
        return False, f"NOBODY proof missing {len(missing)} required list(s): {', '.join(missing[:5])}"
    if not proof.get("checked_at"):
        return False, "NOBODY proof missing checked_at timestamp"
    return True, "ok"


def star_ids_from_record(record: Path | str, number: str) -> tuple[dict, float | None, float | None]:
    """Extract star identifiers and period (+/- err) for signal `number` from a star record folder."""
    rec = Path(record)
    nn = str(number).zfill(2)
    ids: dict = {"names": []}
    for fn in ("identity.json",):
        p = rec / fn
        if p.is_file():
            try:
                doc = json.loads(p.read_text())
                for k in ("name", "tic", "toi", "epic", "kic", "koi", "gaia"):
                    if doc.get(k):
                        ids[k] = doc[k]
                for v in doc.get("names") or ():
                    ids["names"].append(v)
            except (OSError, json.JSONDecodeError):
                pass
    period = None
    period_err = None
    pfile = rec / f"planet_{nn}.json"
    if pfile.is_file():
        try:
            pdoc = json.loads(pfile.read_text())
            pv = (pdoc.get("values") or {}).get("period") or {}
            if pv.get("value") is not None:
                period = float(pv["value"])
            ep = pv.get("err_plus")
            em = pv.get("err_minus")
            if ep is not None or em is not None:
                period_err = max(abs(float(ep or 0)), abs(float(em or 0))) or None
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            pass
    sfile = rec / "signals.json"
    if sfile.is_file():
        try:
            sdoc = json.loads(sfile.read_text())
            s = next((x for x in sdoc.get("signals") or [] if str(x.get("number")).zfill(2) == nn), {})
            if s.get("name"):
                ids["names"].append(s["name"])
            for v in s.get("names") or ():
                ids["names"].append(v)
            if period is None:
                pv = (s.get("values") or {}).get("period")
                if isinstance(pv, dict) and pv.get("value") is not None:
                    period = float(pv["value"])
                elif s.get("period") is not None:
                    period = float(s["period"])
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            pass
    return ids, period, period_err
