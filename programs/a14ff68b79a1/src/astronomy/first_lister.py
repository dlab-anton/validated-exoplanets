"""Offline three-state first-lister lookup over prior.json and the local shelf.

States:
  - LISTED:  At least one independent (non-own) public listing holds this star
             at this period. Uncertain priority retains all possible listers.
  - NOBODY:  Every required shelf list and any supplied prior.json were read
             cleanly and no independent public listing holds this star at this
             period.  Carries proof (lists asked, dates, SHA-256 digests).
  - UNKNOWN: Missing/unreadable list, missing star/period, or only copies
             or detections without independent candidate evidence, or an
             unclassed mention in place of a negative search result.

Never downloads, never calls a model, never turns an unreadable list into
NOBODY.
"""

from __future__ import annotations

import contextlib
import functools
import csv
import gzip
import hashlib
import html
import io
import json
import math
import os
import re
import sqlite3
import subprocess
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import archives
import fixed_tables
import listing_dates as dates
from first_evidence import interval, priority
import small_lists
import own as person
import prior

LISTED = "LISTED"
NOBODY = "NOBODY"
UNKNOWN = "UNKNOWN"

STORE = Path(os.environ.get("AUTOLAB_FROZEN", "/mnt/storage/autolab"))
DEFAULT_INDEX = STORE / "first_lister_index.sqlite"
DEFAULT_ZEN = STORE / "zen"
DEFAULT_CTOI = STORE / "ctoi"
DEFAULT_SKYDEX = STORE / "skydex_batch001"
DEFAULT_ARXIV = STORE / "arxiv_oai" / "index.sqlite"

GIT_REPOS = {
    "git_eumemic": ("eumemic/exoplanets", "eumemic.git"),
    "git_aclaybrook": ("AClaybrook/tess-planet-candidates", "aclaybrook.git"),
    "aidenn": ("Aidenn8/tess-planet-search", "aidenn.git"),
    "git_ogienet": ("ogienet/marion-survey", "ogienet.git"),
    "git_bayesianexoplanets": ("bayesianexoplanets/bayesianexoplanets.github.io", "bayesianexoplanets.git"),
}

# The day on which a list came to the shelf. A search on a shelf of an earlier day was whole without it: the proofs of pages and the shelves of batches keep their worth.
JOINED = {"git_bayesianexoplanets": "2027-01-03", "t16": "2027-01-03", "small_lists": "2027-01-03"}

# A list that is the table of one paper: its key in listing_dates.csv, with the authors and the day on which the catalogue became public, and the day of the edition that I read.
# T16: version 1.0 of the authors' dataset (10.7910/DVN/CWEUGW) came out on 2026-01-21 with two tables and the words that the catalogues are included (the history of the DOI at DataCite).
# The journal's tables are of 2026-04-28, and arXiv (2604.18579v1, 2026-04-20) prints none of their rows.
PAPER_LISTS = {"t16": ("CWEUGW", "2026-04-28")}


def expected(names, days) -> tuple[str, ...]:
    """The lists that a shelf with files of these days has to hold."""
    newest = max((_iso_day(d) for d in days), default="")
    return tuple(n for n in names if JOINED.get(n, "") <= newest)


def _repositories(proof_lists) -> dict[str, tuple[str, str]]:
    """The repositories whose history belongs to a shelf: one that came later than the shelf is none of its, so the index of an older shelf stays its index."""
    here = {x["id"] for x in proof_lists}
    return {k: v for k, v in GIT_REPOS.items() if k not in JOINED or k in here}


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
    # The build has temporary repository settings. The identity used to
    # classify listings must stay the one used to build the index.
    s = (json.loads((Path(os.environ["AUTOLAB_FROZEN"])/"settings.json").read_text())
         if os.environ.get("AUTOLAB_FROZEN") else person.settings())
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
# A table of such a file mixes copied rows with its author's own: a row that says that its author found it nowhere else is the author's own (TIC 34976105, KD-10).
OWN_ROW_RE = re.compile(r"\bNO_MATCH_IN_EXOFOP_OR_OPENED_ZENODO", re.I)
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


def _excluded_table(part, title, fields=None):
    # Mixed catalogues have a separate table description. Keep candidate
    # tables even if the publication title also mentions variables.
    if part.startswith("17707413/"):
        # The checksum-pinned PC subset is read separately. Explicit
        # rejections in a saved search still deserve detection credit.
        return not fields or dates.table_facts("zenodo_files",part,fields)["level"] != "SEEN"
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
    return archives.lists_dir()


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
    joined = [lid for lid in list_ids if lid in JOINED and not (shelf / lid).is_dir()]
    for lid in list_ids:
        if lid in joined:
            continue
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
    problems += [f"{lid}: directory missing ({shelf / lid})" for lid in expected(joined, [x["at"] for x in proof_lists])]
    return proof_lists, problems


def _mirror(label: str, mir: dict[str, Path]) -> Path | None:
    """The local copy of a repository on GitHub. Every fork of Skydex has the history of Skydex."""
    if label.lower().endswith("/skydex"):
        return mir["skydex"]
    return next((mir["zen"]/folder for name, folder in GIT_REPOS.values() if name.lower() == label.lower()), None)


@functools.lru_cache(maxsize=256)
def _versions(repo: Path, head: str, path: str) -> tuple[tuple[str, str, str], ...]:
    """(UTC day, commit, blob) of each version of one file, oldest first. Empty without a whole history of the file."""
    try:
        log = _git_ro(repo, "log", "--reverse", "--no-renames", "--no-ext-diff", "--no-textconv", "--raw", "--abbrev=40",
                      "--diff-filter=AM", "--format=@%H %cI", head, "--", path).decode("utf8", "replace")
        cut = Path(_git_ro(repo, "rev-parse", "--path-format=absolute", "--git-path", "shallow").decode().strip())
        # Where a shallow copy begins, git shows every file as new.
        edge = set(cut.read_text().split()) if cut.is_file() else set()
    except (subprocess.SubprocessError, OSError):
        return ()
    out = []
    for line in log.splitlines():
        if line.startswith("@"):
            commit, at = line[1:].split()
            if commit in edge:
                return ()
            when = datetime.fromisoformat(at).astimezone(timezone.utc).date().isoformat()
        elif line.startswith(":"):
            out.append((when, commit[:12], line.split()[3]))
    return tuple(out)


def _row_addition(hit: dict, pairs, pattern, mir: dict[str, Path]) -> tuple[str, str, bool] | None:
    """The day and commit that first put this star with this period on one line of the file, and whether its table has periods."""
    link = re.match(r"https://github\.com/([^/]+/[^/]+)/blob/[^/]+/([^?#]+)", hit.get("url") or "")
    repo = _mirror(link[1], mir) if link else None
    if repo is None or not (head := _git_head(repo)):
        return None
    path = unquote(link[2])
    for when, commit, blob in _versions(repo, head, path):
        try:
            raw = _git_ro(repo, "cat-file", "blob", blob)
            text = (gzip.decompress(raw) if path.endswith(".gz") else raw).decode("utf8", "replace")
        except (subprocess.SubprocessError, OSError, EOFError):
            return None
        lines = text.splitlines()
        for number, line in enumerate(lines, 1):
            if _names_star(line, pattern, pairs) and any(dates.same_period(x, hit["period"]) for x in NUMBER.findall(line)):
                table = re.search(r"\.[ct]sv(?:\.gz)?$", path, re.I) and re.split(r"[,\t]", lines[0])
                return when, f"git {commit} {path}:{number}", not table or any(PERIOD_COL.fullmatch(c.strip()) for c in table)
    return None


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
    for _, (_, gname) in sorted(_repositories(proof_lists).items()):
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


def _repository_link(link):
    """A supplement or the source of a software release. A reference proves neither."""
    if not isinstance(link, dict):
        return ""
    url = str(link.get("identifier") or "").strip()
    if link.get("relation") == "isSupplementedBy":
        tail = r"/?"
    elif link.get("relation") == "isSupplementTo" and link.get("resource_type") == "software":
        tail = r"/(?:tree|releases/tag)/[^\s]+"
    else:
        return ""
    match = re.fullmatch(r"https?://github\.com/([\w.-]+/[\w.-]+)" + tail, url, re.I)
    return match[1].lower().removesuffix(".git") if match else ""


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
        related_by_concept = defaultdict(set)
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
                        if cid and (repo := _repository_link(link)):
                            related_by_concept[cid].add(repo)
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
            repos = related_by_concept.get(cid, ())
            rel_repo = repo_url_to_key.get(next(iter(repos)), "") if len(repos) == 1 else ""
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
        for repo_key, (repo_label, gname) in _repositories(proof_lists).items():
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
    # Only credits may create the private index. A control case with an
    # explicit temporary index still exercises the normal builder.
    if os.environ.get("AUTOLAB_FROZEN") and index_path == _resolve_index_path(None):
        raise ValueError("frozen listing index does not match the shelf")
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


_DAY_UNITS = {"d": 1, "day": 1, "days": 1, "h": 24, "hr": 24, "hours": 24,
              "min": 1440, "minutes": 1440, "s": 86400, "sec": 86400, "seconds": 86400}


def _period_unit(col):
    """Units per day for a period measurement, excluding flags and errors."""
    label, explanation = col.label, col.explanation
    if re.search(r"(?i)^(?:[euflr]_|dper)|err|unc|sig|rot|epoch|dur|flag|snr|log", label):
        return
    if re.search(r"(?i)\b(?:error|uncertaint\w*|sigma|rotation\w*|rotational|duration|epoch|"
                 r"precision|derivative|difference|ratio|flag|significance|amplitude|probability|baseline)\b", explanation):
        return
    if not (PERIOD_COL.fullmatch(label)
            or re.fullmatch(r"(?i)(?:p|per|period|p_?orb|orb_?per)[_-]?(?:\d+|[bcdefg])?", label)
            or re.search(r"(?i)\bperiod\b", explanation)):
        return
    unit = col.unit
    if unit == "---":
        # Some MRTs put the unit only in "Orbital period (days)".
        m = re.search(r"(?i)\bperiod\s*(?:in\s+|[\[(])\s*(days?|d|hours|hr|h|min|s)\b", explanation)
        unit = m[1] if m else ""
    return _DAY_UNITS.get(unit.lower())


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
    layouts=None,
) -> tuple[list[tuple[str, str]], bool]:
    """Return ([(relation, period_str), ...], was_trap_rejected).

    Enforces Card 210's listing requirement: a row or sentence must name the
    star AND give the period as a signal of it.
    """
    text_s = text or ""
    p_name = part_name or ""
    place_s = place or ""

    # A JSON array is not one prose sentence. Match each object separately
    # so one row cannot donate its identifier to another row's period.
    if text_s.lstrip().startswith("["):
        try:
            records = json.loads(text_s)
        except ValueError:
            records = None
        if isinstance(records, list) and all(isinstance(row, dict) for row in records):
            hits = []
            for row in records:
                matches, _ = _extract_row_periods(source, part_name, place, "json", json.dumps(row),
                                                   None, p, err, pattern, pairs)
                hits.extend(matches)
            return hits, False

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

    # 4. An indexed passage may hold several fixed-width records. Cut each
    # physical line before splitting prose or searching for arbitrary numbers.
    filename = re.sub(r"@\d+$", "", (place_s or p_name).removeprefix("zenodo_files:"))
    cols = (layouts or {}).get(filename)
    if "byte-by-byte" in (head or "").lower() or "byte-by-byte" in text_s.lower():
        inline = (head or "")+"\n"+text_s
        sections = list(fixed_tables.sections(inline))
        if len(sections) == 1:
            _, cols, stop = sections[0]
            text_s = "\n".join(inline.splitlines()[stop:])
    hits = []
    trap_seen = False
    prose = [] if cols else [text_s]
    lines = text_s.split("\n") if cols else ()
    for line in lines:
        values = fixed_tables.cut(line, cols)
        if values is None:
            prose.append(line)
        elif _names_star(line, pattern, pairs):
            for col, value in zip(cols, values):
                unit = _period_unit(col)
                if not unit or not value:
                    continue
                try:
                    days = float(value.replace("D","E")) / unit
                except ValueError:
                    continue
                x = value if unit == 1 and "D" not in value else str(days)
                if days > 0 and (rel := period_relation(x, p, err)):
                    hits.append((rel, x))

    # Split concatenated markdown table rows so adjacent stars stay isolated.
    for seg in re.split(r"\n|\|\s+\|", "\n".join(prose)):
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


def _discoverer(text: str) -> str:
    named = re.search(r"(?m)^(?:author|discoverer):\s*[\"']?([^\"'\n]+)", text)
    name = re.sub(r"\s*\(@[^)]+\).*$", "", named[1].strip()).strip() if named else ""
    return re.sub(r",\s*with\s+.*$", "", name, flags=re.I).strip()


def _own_repository(slug: str, mir: dict[str, Path]) -> str:
    """The repository that a Skydex entry gives as its own: the one that makes it again, or one whose first page names its discoverer."""
    entry = mir["skydex"]/"findings"/f"{slug}.md"
    if not entry.is_file():
        return ""
    head = entry.read_text(errors="replace").partition("\n---")[0]
    block = re.search(r"(?m)^reproduce:.*\n(?:[ \t].*\n?)*", head)
    for line in block[0].splitlines() if block else ():
        for name in re.findall(r"github\.com/([\w.-]+/[\w.-]+)", line):
            name = name.rstrip(".").removesuffix(".git").lower()
            if name.endswith("/skydex"):
                continue
            if line.strip().startswith("repo:"):
                return name
            repo, who = _mirror(name, mir), _discoverer(head)
            try:
                if repo and who and who in _git_ro(repo, "show", "HEAD:README.md").decode("utf8", "replace"):
                    return name
            except (subprocess.SubprocessError, OSError):
                continue
    return ""


def _join_skydex(hits: list[dict], mir: dict[str, Path]) -> None:
    """One lister can stand in Skydex, in its forks and in a repository of its own. Keep the name that can be the oldest."""
    entries, repos = defaultdict(list), defaultdict(list)
    for h in hits:
        link = re.search(r"github\.com/([^/]+/[^/#?]+)", h.get("url") or "", re.I)
        name = link[1].lower() if link else ""
        file = re.search(r"findings/(?:code/([^/]+)/|([^/]+)\.md)", f"{h['part']} {h.get('url') or ''}")
        if file and (name.endswith("/skydex") or h["source"].removeprefix("prior.json:") in ("skydex", "skydex_files")):
            entries[file[1] or file[2]].append(h)
        elif name:
            repos[name].append(h)
    first = lambda rows: min(interval(h)[0] for h in rows)
    for slug, entry in entries.items():
        who = next((h["who"] for h in entry if h["source"] in ("skydex", "skydex_files")), f"Skydex findings/code/{slug}/")
        home = _own_repository(slug, mir)
        for h in entry:
            h.update(who=who, **dict(repository=home) if home else {})
        if own := repos.get(home):
            for h in entry if first(own) <= first(entry) else own:
                h["is_copy"] = True


# https://api.crossref.org/works/{doi} -> message.author, message.published.date-parts
NOTE_DATES = {"10.3847/2515-5172/aecf6c": ("Tarr et al. 2026", "2026-12-17")}

# Public PR files, not a match on a star, period or similar name.
# https://api.github.com/repos/dexes-org/skydex/pulls/{number}/files -> filename.
# The matching PR created_at and merged_at fall on the same UTC day.
SKYDEX_PULLS = {3920: "findings/epic-228872473-second-planet-candidate.md",
                 1123: "findings/gliese-12-02.md"}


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
    if head == "json":
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                fields = {k: str(v) for k,v in obj.items() if v is not None}
        except ValueError:
            pass
    who = source
    when = ""
    date_source = ""
    date_uncertain = False
    question = ""
    is_copy = not OWN_ROW_RE.search(text) and bool(COPY_FILE_RE.search(f"{part_name} {place}") or COPY_TEXT_RE.search(text))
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

    if source in GIT_REPOS:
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

    elif source in PAPER_LISTS:
        paper = dates.papers()[PAPER_LISTS[source][0]]
        who, when, date_source = paper["who"], paper["day"], f"first public day of {paper['url']}"

    elif source == "mission_tce":
        who = "the TESS mission's own signal search"
        # Mission TCEs precede community pipelines that revet them; filename holds sector span
        date_source = f"mission_tce {place}"
        # Extract earliest sector date indicator if available; leave when="" (handled specially as mission TCE)

    elif source == "zenodo_files":
        m = re.match(r"^(\d{6,})/", part_name or "")
        rid = m[1] if m else ""
        zrow = idx_con.execute(
            "SELECT title, author FROM zenodo_meta WHERE recid=?", (rid,),
        ).fetchone() if idx_con is not None and rid else None
        # A matching repository row gets its own witness from git_first.
        # It cannot change this deposit's first public day.
        who = f"Zenodo record {rid}" if rid else f"zenodo_files {part_name}"
        if zrow:
            title, author = zrow
            who = f"{author} in {who}" if author else who + (f" ({title[:60]})" if title else "")

    elif source in ("skydex_files", "skydex"):
        # A discoverer name can be read here. A file date cannot date a row.
        author_s = ""
        if source == "skydex" and part_name.startswith("prs_"):
            try:
                pr = json.loads(text)
            except ValueError:
                pr = {}
            if isinstance(pr, dict) and isinstance(pr.get("number"), int) and (file := SKYDEX_PULLS.get(pr["number"])):
                url = pr.get("url", "")
                if re.fullmatch(r"https://github\.com/(?:macrogrants|dexes-org)/skydex/pull/" + str(pr["number"]), str(url)):
                    part_name, part_url = file, url
                    when, date_source = _iso_day(pr.get("date")), url
        if mir["skydex"].is_dir():
            md_path = mir["skydex"] / part_name
            if not md_path.is_file() and part_name.startswith("findings/code/"):
                slug = part_name.split("/")[2]
                md_path = mir["skydex"] / "findings" / f"{slug}.md"
            if md_path.is_file():
                try:
                    author_s = _discoverer(md_path.read_text(errors="replace")[:2000])
                except OSError:
                    pass
        author_s = author_s or _discoverer(text)
        who = f"{author_s} on Skydex" if author_s else f"Skydex {part_name}"
        # Only the PR itself can use its submission date.
        date_uncertain = not when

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
        part_url = next((r["url"] for r in dates.papers().values() if r["who"] == who), part_url)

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
            when = dates.vizier_day(part_name, paper[1])
            date_source = f"bibcode or title of VizieR {part_name}"
        else:
            date_uncertain = True
            question = f"{who} lists this signal at {place}, but no publication date is on the shelf."

    elif source == "notes":
        m_d = re.search(r'"date":\s*"(\d{4}-\d\d-\d\d)', text)
        m_w = re.search(r'"(?:who|author|user|source)":\s*"([^"]+)"', text)
        who = m_w[1] if m_w else f"notes {place}"
        # The shelf stores Crossref's DOI, even when its author and date are absent.
        if doi := re.search(r'"doi":\s*"(10\.\d+/[^"]+)"', text):
            part_url = "https://doi.org/" + doi[1]
        when = _iso_day(m_d[1]) if m_d else ""
        if doi and doi[1] in NOTE_DATES:
            who, when = NOTE_DATES[doi[1]]
            date_source = "https://api.crossref.org/works/" + doi[1]
        if not when:
            date_uncertain = True
            question = f"Shelf notes ({place}) mentions this signal without a date."

    elif source.startswith("git_"):
        # Other git mirrors on shelf without local git commit history
        who = f"{source} ({part_name})"
        date_uncertain = True
        question = f"{who} lists this signal at {place}, but no row commit is on the shelf."

    else:
        who = f"{source} ({part_name})"
        date_uncertain = True
        question = f"{who} lists this signal at {place}, but no publication date is on the shelf."

    # A zip or tar holds many tables: the name of the table stands in the place of the row, not in the name of the part.
    facts = dates.table_facts(source, place if source=="zenodo_files" and place.startswith(part_name) else part_name, fields)
    if source == "papers_arxiv" and not facts.get("designation") and (number := dates.numbered(text, period_str)):
        facts["designation"] = number
    return {
        "source": source,
        **facts,
        "_phase": fields,
        **({"_dates": fields} if source in ("exofop_ctoi","exofop_toi") else {}),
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


MENTION_QUESTION = "candidate, raw peak only, or rejected?"


def mention_questions(signal, result):
    """Private reading prompts. Do not put excerpts in a public receipt."""
    fields = ("source", "url", "date", "place", "words")
    return [dict(signal=signal, **{k: h[k] for k in fields},
                 question=MENTION_QUESTION)
            for h in result.get("mentions", ())]


def _classification(row):
    for key in ("verdict", "classification", "level", "what", "status", "kind", "cdisp", "tdisp", "says", "role"):
        label = str(row.get(key) or "").upper().replace("_", " ").replace("-", " ")
        if label == "NO OBSTACLE: NOT THIS SIGNAL":
            return "OTHER"
        if label in ("PC", "CLAIMED", "CANDIDATE", "VALIDATED", "CONFIRMED", "PLANET CANDIDATE"):
            return "CANDIDATE"
        if label in ("FP", "FA", "SEEN", "DETECTED ONLY", "RAW PEAK ONLY", "RAW PEAK", "DETECTION",
                     "REFUTED", "REJECTED", "FALSE POSITIVE", "FALSE ALARM", "LATER", "AGAINST"):
            return "SEEN"
    return ""


def _readings(number, answers, judge, bundle):
    """Join decisions by signal and hit hash, then by the exact source row.
    Reading a document, raising a doubt or clearing an obstacle is not a class.
    """
    if not number or not (answers or judge):
        return {}
    if isinstance(answers, dict):
        answers = [answers]
    findings = prior.signal_findings(answers, number)
    levels = {}
    for key, level in (("claimed", "CANDIDATE"), ("refuted", "SEEN"), ("unknown", "")):
        for item in findings[key]:
            for digest in prior._item_hashes(item):
                if value := level or _classification(item):
                    levels[digest] = value
    if judge and judge.get("complete") is not False:
        for item in judge.get("findings", ()):
            if prior.signal_num(item.get("signal")) != number:
                continue
            decision = judge.get("judgments", {}).get(item.get("key"), {})
            if item.get("hash") and (value := _classification(decision) or _classification(item)):
                levels[item["hash"]] = value
    evidence = list((bundle or {}).get("hits", ()))
    for answer in answers or ():
        evidence.extend(answer.get("cited", ()))
    result = {}
    for hit in evidence:
        if level := levels.get(hit.get("hash")):
            for address in hit.get("addresses", ()):
                if address.get("source") and address.get("id"):
                    result[address["source"], address["id"]] = level
    return result


def _record_words(data):
    """Scalar fields share a record. Nested objects and array rows do not."""
    if isinstance(data, dict):
        yield " ".join(f"{k} {v}" if IDENTIFIER.fullmatch(f"{k} {v}") else f"{k}={v}"
                       for k, v in data.items() if isinstance(v, (str, float, int))
                       and not DIAGNOSTIC_JSON_KEY_RE.search(k))
        for k, v in data.items():
            if not DIAGNOSTIC_JSON_KEY_RE.search(k) and isinstance(v, (dict, list)):
                yield from _record_words(v)
    elif isinstance(data, list):
        for v in data:
            if isinstance(v, (dict, list)):
                yield from _record_words(v)


def _mention_scopes(hit, fields, p, err):
    """Only a single record may borrow its star name from a title or path."""
    meta = " ".join(dict.fromkeys(str(hit[k]) for k in ("id", "part", "filename", "title") if hit.get(k)))
    text = hit.get("text") or hit.get("excerpt") or ""
    how = str(hit.get("how") or "")
    # Search summaries may mistake a wavelength or a neighbouring row for a
    # period. Prefer the pinned file to the automatic summary if available.
    if not text and any(period_relation(n, p, err) for n in NUMBER.findall(how)):
        if key := prior.code_files.pin(hit):
            try:
                text, _ = prior.code_files.verified(prior.HOME, key, hit)
            except (OSError, ValueError):
                pass
    yield meta, True
    cells = dict(fields)
    if isinstance(hit.get("fields"), dict):
        cells.update(hit["fields"])
    if hit.get("period") is not None:
        cells["period"] = hit["period"]
    if how and not text:
        cells["how"] = how
    for row in _record_words(cells):
        for line in row.splitlines():
            yield f"{meta} {line}", False
    for raw in (text, hit.get("says"), hit.get("excerpt") if hit.get("text") else None):
        if not raw:
            continue
        raw = html.unescape(str(raw)).strip()
        if raw.startswith(("{", "[")):
            try:
                obj = json.loads(raw)
            except ValueError:
                pass
            else:
                for row in _record_words(obj):
                    yield row, False
                continue
        lines = re.split(r"\r?\n|\|\s+\||</tr\s*>", raw, flags=re.I)
        for line in lines:
            if len(lines) == 1 and not IDENTIFIER.search(line):
                line = f"{meta} {line}"
            yield line, False


def _before(mention, public_day):
    # A repository creation date is a lower bound, never the date of its file.
    lower = mention["date"] or dates.creation(mention, None)[0]
    return not public_day or not lower or lower < public_day


def _mention(hit, fields, pattern, pairs, p, err):
    source = hit.get("source") or "prior.json"
    place = hit.get("id") or hit.get("part") or hit.get("url") or hit.get("title") or source
    when = (_iso_day(hit.get("date")) or _iso_day(hit.get("when")) or _iso_day(hit.get("published"))
            or dates.row_day(hit) or dates.row_day(fields) or _iso_day(fields.get("date")))

    def evidence(scope, relation, period):
        return dict(source=source, place=place, url=hit.get("url") or "", date=when,
                    words=" ".join(scope.split()), relation=relation, period=period)

    for scope, heading in _mention_scopes(hit, fields, p, err):
        if not _names_star(scope, pattern, pairs):
            continue
        for m in NUMBER.finditer(scope):
            relation = period_relation(m[0], p, err)
            if not relation:
                continue
            left, right = scope[:m.start()], scope[m.end():]
            if BAD_PROSE_LEFT_RE.search(left) or re.search(r"\b(?:TIC|TOI|KIC|KOI|EPIC)[ _-]*$", left, re.I):
                continue
            # In a table an arbitrary measurement is not a period. Accept
            # a named period field or a day unit in a free-text cell.
            key = re.search(r"([\w]+)\s*[:=~]?\s*$", left)
            bare_pair = not right.strip(" .,;|") and not pattern.sub("", left).strip(" ,:;|")
            if not (heading or bare_pair or (key and PERIOD_COL.fullmatch(key[1]))
                    or re.match(r"\s*[-–]?\s*d(?:ay)?s?\b", right, re.I)):
                continue
            ids = list(IDENTIFIER.finditer(left))
            if ids and not _names_star(ids[-1][0], pattern, pairs):
                continue
            return evidence(scope, relation, m[0])
        # A typed period may have fewer decimal places than a prose token.
        if not heading:
            for key, raw in re.findall(r"\b(\w+)=(\d+(?:\.\d+)?)\b", scope):
                if PERIOD_COL.fullmatch(key) and not NUMBER.fullmatch(raw):
                    if relation := period_relation(float(raw), p, err):
                        return evidence(scope, relation, raw)


def _scan_prior_doc(
    prior_doc: dict | None,
    p: float,
    err: float | None,
    pattern: re.Pattern | None,
    pairs: set[tuple[str, str]],
    own: set[str],
    idx_con: sqlite3.Connection | None,
    names=(), layouts=None, *, mentions=None, public_day="", readings=None,
) -> tuple[list[dict], int, int]:
    """Scan hits inside a star's prior.json. Returns (hits, own_count, trap_count)."""
    if not prior_doc or not isinstance(prior_doc, dict):
        return [], 0, 0
    hits: list[dict] = []
    own_n = 0
    trap_n = 0
    star = prior_doc.get("star")  # prior_old.json may store a display name here
    aliases = prior.duplicate_names(star) if isinstance(star, dict) else {}
    for h in (prior_doc.get("hits") or []) + (prior_doc.get("papers") or []):
        if not isinstance(h, dict) or (h.get("related_target") and h["related_target"] not in aliases):
            continue
        if h.get("own_work") or (own and prior.is_own(h, own)):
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
        if _excluded_table(hid, title, h.get("data") if isinstance(h.get("data"),dict) else None):
            continue
        # Check explicit period field or data dict first
        matched: list[tuple[str, str]] = []
        data = h.get("data") if isinstance(h.get("data"), dict) else {}
        fields = data
        if not fields and src == "exofop" and hid.startswith("planet_parameters"):
            fields = dict(item.split("=",1) for item in text.split(" ; ") if "=" in item)
        if not fields and src == "auto_fpp":
            try:
                fields = json.loads(text)
            except ValueError:
                fields = {}
            if not isinstance(fields, dict):
                fields = {}
        if not fields and src in ("papers_vizier","viz_kepler","viz_tess"):
            # Public projection can lose the original data dictionary. Use
            # the paired catalogue and signal keys, never a host ID alone.
            keys = [n for n in h.get("names_seen") or [] if re.fullmatch(r"(?:KOI|TOI) \d+",n)]
            planets = h.get("planets") or []
            if len(keys)==len(planets)==1:
                fields = {"name": keys[0]+"."+str(planets[0]).zfill(2)}
            if hid.startswith("J/AJ/170/216/fig3"):
                # First five columns are RA, Dec, recno, Name, Disp.
                cols = text.split()
                if len(cols)>=5 and cols[2].isdigit():
                    fields = {"name":cols[3], "disp":cols[4]}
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
            m_prose, was_trap = _extract_row_periods(src, hid, hid, "", text, None, p, err, pattern, pairs,
                                                       layouts=layouts if src == "zenodo_files" else None)
            if was_trap:
                trap_n += 1
            matched.extend(m_prose)
        part = str(h.get("part") or hid)
        facts = dates.table_facts(src, hid if src=="zenodo_files" and hid.startswith(part) else part, fields)
        judged = (readings or {}).get((src, hid))
        level = judged or _classification(h) or _classification(fields)
        if level == "OTHER":
            continue
        if level and facts.get("assumed"):
            facts.update(level=level, assumed=False)
        # Preserve dispositions from the source itself. A generic MENTION
        # is not a candidate just because the default table rule assumes one.
        unclassed = facts.get("assumed") and (
            not matched or h.get("what") == "MENTION" or src == "code" and not h.get("what"))
        if mentions is not None and (unclassed or judged == "CANDIDATE" and not matched):
            mention = _mention(h, fields, pattern, pairs, p, err)
            if mention and judged == "CANDIDATE":
                matched = [(mention["relation"], mention["period"])]
            elif mention:
                if _before(mention, public_day):
                    mentions.append(mention)
                continue
        if not matched:
            continue

        # Publication fields and creators are stripped during public export.
        # Use the same source identifiers and shelf on both sides of export.
        when = ""
        who = str(h.get("by") or "")
        if who in ("name", "a name", "place", "number", "answer"):    # how the row was matched, and nobody's name
            who = ""
        arxiv = ARXIV_RE.search(f"{hid} {url}")
        if arxiv and (paper := dates.papers().get(arxiv[1])):
            who, when = paper["who"], paper["day"]
        if src in PAPER_LISTS:
            paper = dates.papers()[PAPER_LISTS[src][0]]
            who, when = paper["who"], paper["day"]
        z = ZENODO_RE.search(f"{url} {hid} {h.get('doi') or ''}")
        date_uncertain = False
        question = ""
        tics = [n for pfx, n in pairs if pfx == "tic"]
        date_source = "prior.json"
        if src in GIT_REPOS:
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
                    date_source = f"git {best[1]} {best[2]}"
        elif z:
            rid = z[1]
            if idx_con is not None:
                zrow = idx_con.execute(
                    "SELECT author, is_own FROM zenodo_meta WHERE recid=?", (rid,),
                ).fetchone()
                if zrow:
                    if zrow[1]:
                        own_n += 1
                        continue
                    if zrow[0] and not who:
                        who = f"{zrow[0]} in Zenodo record {rid}"
            if not who:
                who = f"Zenodo record {rid}"
        elif src=="exofop" and hid.startswith("planet_parameters") and len(h.get("references") or [])==1:
            reference = h["references"][0]
            # The note itself is read again: an older search kept "Eylen (2025)" of "Bryant & Van Eylen (2025)"
            again = [x for x in prior.citations_in(" ".join(str(h.get(k) or "") for k in ("passage","excerpt")) + " " + str(text or "")) if x["id"].endswith("("+str(reference.get("year"))+")")]
            if len(again)==1 and again[0]["id"].endswith(str(reference.get("id"))):
                reference = again[0]
            year = str(reference.get("year") or "")
            if reference.get("id") and re.fullmatch(r"\d{4}",year):
                who = reference["id"].replace("("+year+")",year)
                when, date_source = dates.public_day(who,year), "ExoFOP publication reference"
            else:
                who = who or "ExoFOP"
        elif not who:
            who = title[:80] or (f"ExoFOP observing {hid}" if src=="exofop_notes" else f"{src} {hid}")
        if not when and not date_uncertain:
            when = dates.public_day(who, "")
        if not when and not date_uncertain:
            yr = _year_str(h.get("by")) or _year_str(title)
            paper = vizier_paper(hid, [title])
            if paper:
                who, when = f"{paper[0]} (VizieR {hid})", dates.vizier_day(hid, paper[1])
            elif yr and src in ("nea_k2", "nea_ps", "nea_comp"):
                when = dates.public_day(who, yr)
            elif src != "mission_tce":
                date_uncertain = True
                question = f"prior.json hit {who} ({hid}) matches this signal but has no publication date."
        # A bare NASA aggregation row without a discovery reference is not
        # an independently attributed publication. Keep it in the evidence.
        archive_copy = src in ("nea_k2", "nea_ps", "nea_comp") and not when and h.get("by") in (None,"","name")
        is_copy = bool(archive_copy or not OWN_ROW_RE.search(text) and (COPY_FILE_RE.search(hid) or COPY_TEXT_RE.search(text)))
        for rel, pstr in matched:
            hits.append({
                "source": f"prior.json:{src}",
                **facts,
                "_phase": fields,
                **({"_toi": set(re.findall(r"\bTOI[- ]?0*(\d+)(?:\.01)?(?![.\d])", text, re.I))} if src=="exofop_notes" else {}),
                "who": who,
                "when": when,
                "place": f"prior.json:{hid}",
                "part": str(h.get("part") or hid),
                "url": url,
                "period": pstr,
                "relation": rel,
                "is_copy": is_copy,
                "date_uncertain": date_uncertain,
                "date_source": date_source,
                **({"_dates": data, "ctoi": bool(data.get("ctoi") or h.get("section")=="ctois")}
                   if src in ("exofop_ctoi","exofop_toi") or data.get("ctoi") or h.get("section")=="ctois" else {}),
                "question": question,
                "excerpt": text[:240],
                **({"_changed": h.get("date")} if src=="exofop_notes" else {}),
                "_own_name": _own_row(names, text, facts),
            })
    return hits, own_n, trap_n


def _own_row(names, text, facts) -> bool:
    """Does this row carry the name of the signal itself? A short TOI or KOI number must stand in its own column."""
    for family, number in re.findall(r"^([A-Z]+)[ -]0*(\d+\.\d+)$", "\n".join(str(n).upper() for n in names), re.M):
        if facts.get("designation") == f"{family}-{number}" or (
                len(number.split(".")[0]) > 6 and re.search(rf"(?<![\d.])0*{re.escape(number)}(?!\d)", text)):
            return True
    return False


def _target_rows(record, names, period):
    """Use the target's public TOI and CTOI rows, including their creation fields."""
    normalize = lambda name: re.sub(r"[^a-z0-9.]", "", str(name).lower())
    known = {normalize(name) for name in names if name}
    for path in sorted(Path(record).glob("exofop_*.json")):
        page = json.loads(path.read_text())
        periods = {p.get("name"): p["per"] for p in page.get("planet_parameters") or [] if p.get("per")}
        for key in ("toi", "ctoi"):
            for row in page.get(key+"s") or []:
                name = str(row.get(key) or "").split(" (now")[0]
                if not name:
                    continue
                value = periods.get(name) or row.get("per")
                if value:
                    if not dates.same_period(value, period):
                        continue
                elif normalize(name) not in known:
                    continue
                user = row.get("cuser")
                who = "TESS project" if key == "toi" else (f"ExoFOP user {user}" if user else "ExoFOP")
                yield dict(source="exofop_"+key, who=who, when="", place=f"ExoFOP {name}",
                           **dates.table_facts("exofop_"+key, name, dict(row, **{key:name})),
                           part=name, url="", relation="same", is_copy=False, period=str(value or period),
                           date_uncertain=True, date_source="", _dates=row)


def _unread_edition(hits):
    """The first edition of a paper's table that I have not read itself: its day counts, except where somebody else listed the signal before the edition that I read. Which of the two was first is then open."""
    for h in hits:
        day, read = h["when"], PAPER_LISTS.get(h["source"].removeprefix("prior.json:"), ("", ""))[1]
        others = [g["when"] for g in hits if g["who"] != h["who"] and dates.iso(g["when"]) and g.get("level") not in (None, "SEEN") and g.get("relation", "same") == "same"]
        if read and day <= min(others, default="") <= read:    # where one of them is older than both editions nothing is open
            h.update(when=read, created=day, lower=day, upper=read, precision="upper limit", date_uncertain=True, question=f"{h['who']} listed this signal between {day} and {read}, and the edition of {day} is not read.")


def _link_deposits(hits, index):
    """Resolve the edition that supplied the day, including rows from prior.json."""
    links = {rid: GIT_REPOS[key][0] for rid, key in index.execute(
        "SELECT recid, related_repo FROM zenodo_meta WHERE related_repo != ''") if key in GIT_REPOS}
    for h in hits:
        record = re.search(r"\bZenodo record (\d+)\b", h["who"])
        if record and record[1] in links:
            h["listing_repo"] = links[record[1]]
    return links


def _date_hits(hits, shelf, lists, pairs, period, epoch, record, pattern, mir):
    """Apply the same evidence rules to raw shelf matches and archived prior hits."""
    days = shelf / "zenodo_files" / "days.sqlite"
    snapshots = {x["id"]: dates.iso(x["at"]) for x in lists}
    created = dict(dates.ctoi_days())
    if record:
        for p in Path(record).glob("exofop_*.json"):
            for r in json.loads(p.read_text()).get("ctois") or []:
                key = re.search(r"\d+\.\d+",str(r.get("ctoi")))
                if key and (when := dates.row_day(r)):
                    created[key[0]] = when
    db = sqlite3.connect(f"file:{days}?mode=ro",uri=True) if days.is_file() else None
    try:
        for h in hits:
            src = h["source"].removeprefix("prior.json:")
            phase = h.pop("_phase",{})
            if src=="exofop" and "dur" in phase:
                phase = dict(phase,duration_hours=phase["dur"])
            h["epoch_check"] = dates.phase(phase, epoch, period*min(1, h.get("multiple", 1)))
            if h["epoch_check"]=="different":
                h["relation"] = "different epoch"
            seen = snapshots.get(src,"")
            part = h["part"]
            when, ref = h.get("when",""), h.get("date_source","")
            precision = "upper limit" if h.get("date_uncertain") else "exact"
            if src == "small_lists":
                if phase.get("role") == "against":
                    h["level"] = None    # retained in prior as a challenge, never a listing
                    continue
                if not phase.get("who") or not {"day", "precision", "basis", "file_url", "file_row", "disposition"} <= phase.keys():
                    raise ValueError("missing small_lists provenance")
                when, precision, ref = phase["day"], phase["precision"], phase["basis"]
                h.update(who=phase["who"], url=phase["file_url"], level="CANDIDATE", is_copy=False,
                         place=part+":"+phase["file_row"], disposition=phase["disposition"])
                h.pop("assumed", None)
                if part == "diamante.tsv":
                    # The v2 refmask uses the TOI and cTOI snapshots of this
                    # date (Montalto 2210.14559, cross-matches). Bound the
                    # edition, never backdate a candidate to the snapshot.
                    h.update(created="2022-08-21", creation_source="DIAmante v2 refmask, arXiv:2210.14559")
                elif part == "eschen.tsv":
                    h.update(created="2024-06-10", creation_source="arXiv:2406.06688v1 submission")
                h["_small"] = phase
            elif src in ("zenodo_files","raven","zenodo") or ("zenodo.org/records/" in h.get("url","") and not ref.startswith("git ")):
                if db:
                    when, precision, ref = dates.zenodo_day(db,part,pairs,h["period"],h.get("checksum"))
                    # Every version is the same listing, and it is named as the version whose day it has. Otherwise the versions of one record dispute the first place.
                    if when and (first := re.search(r"zenodo\.org/records/(\d+)/files/", ref)):
                        h["who"] = re.sub(r"\bZenodo record \d+", f"Zenodo record {first[1]}", h["who"])
                else:
                    when, precision, ref = "", "upper limit", "Zenodo version history missing"
            elif src in ("exofop_ctoi","exofop_toi") or h.get("ctoi"):
                fields = h.pop("_dates",{})
                if src == "exofop_ctoi" and small_lists.montalto(fields):
                    h["_montalto"] = True
                key = re.search(r"\d+\.\d+",str(fields.get("CTOI") or fields.get("ctoi")))
                if key and key[0] in created and (src=="exofop_ctoi" or h.get("ctoi")):
                    fields = dict(fields,ctoi_created=created[key[0]])
                when,precision,ref = dates.exofop_day(fields,src!="exofop_toi",seen)
            elif src == "skydex" and when and ref == h.get("url") and "/pull/" in ref:
                precision = "exact"
            elif (src.startswith("git_") or src in ("code","aidenn","skydex","skydex_files")
                  or "github.com/" in h.get("url","")):
                if not ref.startswith("git "):
                    added = _row_addition(h, pairs, pattern, mir) if src in ("code","skydex_files",*GIT_REPOS) else None
                    when, precision, ref = (added[0], "exact", added[1]) if added else (seen, "upper limit", "no row addition commit")
                    if added and not added[2]:
                        h["level"] = "SEEN"    # a table without a period lists no candidates: a spacing of two dips, for example
            elif src=="exofop_notes" or src=="exofop" and part.startswith("note "):
                changed = dates.iso(h.pop("_changed", None))    # the day of the last change: the note is no younger
                when, precision, ref = (changed, "upper limit", "lastmod") if changed else (seen, "upper limit", "note snapshot")
            if src=="mission_tce" and not when:
                precision = "unknown"
            if precision=="exact" and not dates.iso(when):
                precision = "year" if re.fullmatch(r"\d{4}",str(when)) else "upper limit"
            if precision=="upper limit":
                when = dates.iso(when) or seen
                h["question"] = f"{h['who']} at {h['place']} has only an upper limit ({ref})."
            elif ref:
                h["question"] = ""
            h.update(when=when,precision=precision,date_source=ref,date_uncertain=precision=="upper limit")
            lower, basis = dates.creation(h, db)
            if lower:
                h.update(created=lower, creation_source=basis)
                if ref.startswith("git ") and dates.iso(when) and when < lower:
                    # A fork inherits commits made before it existed. Their
                    # timestamps cannot establish a public day on this fork.
                    h.update(when=seen, precision="upper limit", date_uncertain=True,
                             date_source="inherited commit before repository creation")
            if src=="papers_arxiv" and (aid := ARXIV_RE.search(part)):
                # Modern arXiv identifiers encode the first submission month.
                month = aid[1][:4]
                h.update(created=dates.iso(f"20{month[:2]}-{month[2:]}-01"), creation_source=aid[1])
        if "zenodo_files" in snapshots and any(k=="tic" for k,_ in pairs):
            # ExoMiner's PC catalogues exceed the ordinary shelf size cap.
            # An incomplete auxiliary index must never manufacture a negative.
            with contextlib.closing(sqlite3.connect(
                    f"file:{days.parent}/index.sqlite?mode=ro&immutable=1",uri=True)) as source:
                expected = source.execute("SELECT 1 FROM part WHERE name='17707413/record.md'").fetchone()
            if expected and (not db or db.execute("""
                    SELECT count(*) FROM files JOIN downloads USING(checksum)
                    WHERE record='17707413' AND parsed=1
                    AND file IN ('vetting_catalog_2-min.csv','vetting_catalog_FFI.csv')""").fetchone()[0]!=2):
                raise ValueError("missing or incomplete ExoMiner++ candidate files")
            if db:
                hits.extend(dates.pc_hits(db,pairs,period,epoch))
    finally:
        if db:
            db.close()


def _sort_key_date(d: str) -> str:
    """Order YYYY-MM-DD before YYYY (treated as YYYY-12-31 for conservative ordering) before empty."""
    if not d:
        return "9999-99-99"
    if len(d) == 4 and d.isdigit():
        return f"{d}-12-31"
    return d


def _name_multiples(hits: list[dict]) -> None:
    """A list that has this very signal by name, at half or twice the period, is a listing of it."""
    for h in hits:
        if h.pop("_own_name", False) and h["relation"] in ("half", "double"):
            h.update(multiple=dict(half=.5, double=2)[h["relation"]], relation="same")


def _number_rows(hits: list[dict]) -> None:
    """Some tables name a signal by the number of its star alone, and the public copy of a record has lost the names
    of its rows. Such a row gets the one number of this signal that has its star, stands in its text or in its table."""
    known = {h["designation"] for h in hits if h.get("designation")}
    table = lambda h: re.sub(r"(?:\.tsv)?(?:\.gz)?(?::.*)?$", "", h["part"])
    rows = defaultdict(set)
    nameless = []
    for h in hits:
        star = h.pop("star_number", "")
        if not h.get("designation"):
            found = {n for n in known if n.split(".")[0] == star
                     or re.search(rf"\b{n[0]}(?:OI)?[ _-]?0*{re.escape(n.split('-')[1])}(?!\d)", h["excerpt"])}
            if len(found) != 1:
                nameless.append(h)
                continue
            h["designation"] = found.pop()
        rows[table(h)].add(h["designation"])
    for h in nameless:
        if len(rows[table(h)]) == 1:
            h["designation"] = next(iter(rows[table(h)]))


def _dedup_hits(hits: list[dict]) -> list[dict]:
    """Keep the earliest / best entry per (who, relation, place_prefix)."""
    seen = {}
    for h in hits:
        key = (h["who"].lower(), h["relation"], h["part"], h["date_uncertain"], h["is_copy"],
               h["place"], h.get("level"), h.get("designation"))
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
    public_day: str = "",
    answers=None, judge=None, bundle=None,
) -> dict:
    """Check which public lists hold one star at one period.

    Returns a dict with state in {LISTED, NOBODY, UNKNOWN}. Supply the signal's
    original public_day and decoded answers, judge and bundle if kept outside
    the record. An absent day leaves potentially earlier mentions open.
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
        candidates = [*dates.k2_hits(pairs, p_val), *dates.post_hits(pairs, p_val)]
    except (OSError, KeyError, ValueError) as exc:
        problems.append(f"K2 candidates or posts of volunteers: {exc}")
    if not proof_lists and not problems:
        problems.append("no shelf lists requested")
    list_ids = tuple(x["id"] for x in proof_lists)
    if problems:
        return {
            "state": UNKNOWN,
            "who": None,
            "when": None,
            "where": None,
            "reason": f"{len(problems)} shelf list(s) missing or unreadable: {'; '.join(problems)}",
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
    names = star_ids.get("signal_names", ()) if isinstance(star_ids, dict) else ()

    number = prior.signal_num(star_ids.get("signal_number")) if isinstance(star_ids, dict) else ""
    public_day = _iso_day(public_day or (prior_doc or {}).get("first_published"))
    mentions = []
    all_hits = candidates
    own_excluded = 0
    traps_excluded = 0

    try:
        layouts = fixed_tables.for_shelf(shelf_p / "zenodo_files") if "zenodo_files" in list_ids else {}
        if record and number and not public_day:
            from first_evidence import publication
            public_day, _ = publication(record, number)
        bundle = bundle or (prior_doc or {}).get("bundle") or {}
        if record and number:
            slug = prior.star_slug(bundle.get("slug") or (prior_doc or {}).get("star") or Path(record).name)
            if answers is None:
                answers = prior.load_answers(record, slug)
            if judge is None:
                judge = prior.load_judge(record, slug)
        readings = _readings(number, answers, judge, bundle)
        # 1. Scan prior.json if supplied
        phits, pown, ptrap = _scan_prior_doc(
            prior_doc, p_val, period_err, pattern, pairs, own_set, idx_con, names, layouts,
            mentions=mentions, public_day=public_day, readings=readings)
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
            "SELECT DISTINCT r.id, p.name, p.url, p.title, r.place, r.head, r.text, r.period, p.mark "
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
                    has_mark = any(c[1]=="mark" for c in con.execute("PRAGMA table_info(part)"))
                    rows = con.execute(q_sql if has_mark else q_sql.replace("p.mark","NULL"), shelf_keys).fetchall()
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
            for _, part_name, part_url, part_title, place, head, text, db_per, mark in rows:
                fields = _parse_structured_row(head,text) if (part_name or "").startswith("17707413/") else None
                if _excluded_table(part_name or "", part_title or "", fields):
                    continue
                if _is_own_row(lid, part_name or "", part_url or "", part_title or "", text or "", own_set, idx_con):
                    own_excluded += 1
                    continue
                matched, was_trap = _extract_row_periods(
                    lid, part_name or "", place or "", head or "", text or "", db_per, p_val, period_err, pattern, pairs,
                    layouts=layouts if lid == "zenodo_files" else None,
                )
                if was_trap:
                    traps_excluded += 1
                level = readings.get((lid, place))
                if level == "OTHER":
                    continue
                # A rejected table measurement remains rejected. A title can
                # supply the missing identifier of a single unstructured row.
                named_title = not head and _names_star(part_title or "", pattern, pairs)
                if (not was_trap or named_title) and (not matched or (not head and db_per is None)):
                    cells = _parse_structured_row(head or "", text or "") or {}
                    facts = dates.table_facts(lid, part_name or "", cells)
                    level = level or _classification(cells)
                    if facts.get("assumed") and level != "SEEN":
                        row = dict(source=lid, id=place, part=part_name, url=part_url,
                                   title=part_title, text=text if not cells else "", period=db_per)
                        if mention := _mention(row, cells, pattern, pairs, p_val, period_err):
                            if level == "CANDIDATE":
                                matched = [(mention["relation"], mention["period"])]
                            else:
                                if _before(mention, public_day):
                                    mentions.append(mention)
                                continue
                for rel, pstr in matched:
                    desc = _describe_shelf_hit(
                        lid, part_name or "", part_url or "", part_title or "", place or "",
                        head or "", text or "", pstr, rel, pairs, idx_con, mir
                    )
                    if level and desc.get("assumed"):
                        desc.update(level=level, assumed=False)
                    desc["_own_name"] = _own_row(names, text or "", desc)
                    if lid in ("zenodo_files", "raven") and str(mark).startswith("md5:"):
                        desc["checksum"] = mark
                    all_hits.append(desc)
        epoch = star_ids.get("epoch_bjd") if isinstance(star_ids,dict) else None
        if record and isinstance(star_ids, dict):
            all_hits.extend(_target_rows(record, names, p_val))
        _name_multiples(all_hits)
        _date_hits(all_hits,shelf_p,proof_lists,pairs,p_val,epoch,record,pattern,mir)
        links = _link_deposits(all_hits, idx_con)
    except (ValueError,sqlite3.Error,OSError) as exc:
        return dict(state=UNKNOWN,who=None,when=None,where=None,reason=str(exc),
                    question="Restore the first-day evidence.",hits=[],same_hits=[],alias_hits=[],proof=None)
    finally:
        if idx_con is not None:
            idx_con.close()

    for h in all_hits:
        if "level" not in h:
            h.update(dates.table_facts(h["source"], h["part"], {}))
        h["kind"] = "detection" if h["level"] == "SEEN" else "candidate"
    for h in all_hits:
        if data := h.pop("_small", None):
            h["is_copy"] = any(
                small_lists.duplicate(h["part"], data, g["source"].removeprefix("prior.json:"),
                                      f'{g["part"]} {g.get("url")}', g.get("_montalto"))
                for g in all_hits if g["relation"] == h["relation"] and g.get("level") == "CANDIDATE" and not g["is_copy"]
            )
    for h in all_hits:
        h.pop("_montalto", None)
    # An observing note that calls the star by its TOI number was written after that TOI was listed: for the signal of the number itself, .01, it is no earlier
    # listing, whatever day it has. (ExoFOP gives only the day of its last change.) Further signals of the star may have been told in such a note first.
    numbers = {m[1] for h in all_hits if h["relation"] == "same" and (m := re.fullmatch(r"ExoFOP TOI (\d+)\.01", h["place"]))}
    for h in all_hits:
        if h.pop("_toi", set()) & numbers:
            h["is_copy"] = True
    _number_rows([h for h in all_hits if h["relation"] == "same"])
    _join_skydex([h for h in all_hits if h["relation"] == "same" and h["kind"] == "candidate" and not h["is_copy"]], mir)
    deduped = _dedup_hits([h for h in all_hits if h["level"]])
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
    proof["lists"].append(dict(id="talk_posts", at=max((r["read"] for r in dates.posts()), default=""),
                               sha256=hashlib.sha256(dates.POSTS.read_bytes()).hexdigest(), rows=len(dates.posts())))
    # The same row can arrive through both the projection and the index.
    unique = {}
    for m in mentions:
        # A paper's projected identifier and the shelf's byte offset differ.
        location = (m["url"], m["words"]) if m["url"] else m["place"]
        key = m["source"], location, m["relation"]
        if key not in unique or not unique[key]["date"]:
            unique[key] = m
    mentions = list(unique.values())
    if mentions and not any(h["kind"] == "candidate" and not h["is_copy"] for h in same_hits):
        first = mentions[0]
        reason = f"Unclassed mention in {first['source']} at {first['place']} ({first['date'] or 'undated'})"
        return dict(state=UNKNOWN, who=None, when=None, where=first["place"], reason=reason,
                    question=MENTION_QUESTION,
                    mentions=mentions, hits=deduped, same_hits=same_hits, alias_hits=alias_hits, proof=None)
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

    primary = [h for h in same_hits if not h["is_copy"]]
    import first_evidence
    first_evidence.bounds(primary)
    first_evidence.together(primary)
    primary = first_evidence.one_listing(primary)
    _unread_edition(primary)
    earliest, reason = priority(primary)
    proof["days"] = [dict(kind=h["kind"],level=h["level"],lower=h["lower"],upper=h["upper"],
                          source=h["source"],address=h.get("url") or h["place"],row=h["place"],
                          day=h["when"],precision=h["precision"],basis=h["date_source"]) for h in primary]
    common = dict(mentions=mentions,hits=deduped,same_hits=same_hits,alias_hits=alias_hits,proof=proof, listing_links=links,
                  undated_hits=[h for h in primary if h["date_uncertain"]])
    if not earliest and reason:
        joint = first_evidence.joint_rows(first_evidence.rows(common))
        who = ", ".join(first_evidence.label(h) for h in joint)
        return dict(common, state=LISTED, who=who, when=None, where=None,
                    joint=joint, reason=reason, question=None)
    if not earliest:
        reason = reason or "No candidate listing verified. Only detections or copies at " + ", ".join(
            dict.fromkeys(h["place"] for h in same_hits))
        return dict(common,state=UNKNOWN,who=None,when=None,where=None,reason=reason,question=reason)
    return dict(common,state=LISTED,who=earliest["who"],when=earliest["when"],where=earliest["place"],
                row=earliest,reason=f"listed by {earliest['who']} on {earliest['when']}",question=None)


# Listings of other people whose first day is known: a file of a Zenodo record, and a row that kept its day through ten versions of another one.
CONTROLS = (({"tic": "350861890"}, 16.56985, "2025-12-10"), ({"tic": "142145170"}, 66.48, "2026-12-27"))


def controls(**where) -> list[str]:
    """Ask the shelf of today for these listings. One that is missing or later shows that a list, its history or the index is not whole, whatever the lists say of themselves."""
    wrong = []
    for ids, period, day in CONTROLS:
        found = check_signal(ids, period, **where)
        if found["state"] != LISTED or not found["when"] or found["when"] > day:
            wrong.append(f"TIC {ids['tic']} was listed on {day}, and the lists say {found['when'] or 'no day'} ({found['reason'][:100]})")
    return wrong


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
    earliest, _ = priority(dated)
    if not earliest:
        return None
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
        # One paper is named with or without its address: "Dattilo et al. 2019 (arXiv:1903.10507)".
        bare = lambda who: re.sub(r"\s*\([^()]*\)\s*$", "", who).strip()
        same_who = nw == ew or bool(re.fullmatch(r".+ et al\. \d{4}", bare(nw))) and bare(nw) == bare(ew)
        import first_evidence
        if first_evidence.identity(earliest) in first_evidence.credited_names(named_who, result):
            same_who = True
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
    req = expected(required_lists if required_lists is not None else default_lists(), [x["at"] for x in lists if x["id"] not in JOINED])
    missing = [lid for lid in req if lid not in by_id]
    if missing:
        return False, f"NOBODY proof missing {len(missing)} required list(s): {', '.join(missing[:5])}"
    if not proof.get("checked_at"):
        return False, "NOBODY proof missing checked_at timestamp"
    return True, "ok"


def namesake(ids: dict, period: float, shelf: Path | str | None = None) -> dict | None:
    """An entry of ExoFOP with the number of this very signal that is another one: a dip without a period, at a time at which this planet does not pass.
    It is no listing of the planet, but whoever looks up the name finds it. Only a distance that is longer than the dip itself says so."""
    numbers = {m[1] for n in ids.get("signal_names") or () if (m := re.fullmatch(r"(?:TIC|CTOI)[ -]?0*(\d+\.\d+)", str(n or "").strip(), re.I))}
    db = (Path(shelf) if shelf else default_shelf())/"exofop_ctoi/index.sqlite"
    if not numbers or not period or not ids.get("epoch_bjd") or not db.is_file():
        return None
    with contextlib.closing(sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)) as con:
        rows = con.execute(f"SELECT DISTINCT r.head,r.text FROM row r JOIN name n ON n.row=r.id WHERE n.name IN ({','.join('?'*len(numbers))})",
                           [f"TIC {n.split('.')[0]}" for n in sorted(numbers)]).fetchall()
    for head, text in rows:
        row = _parse_structured_row(head or "", text or "") or {}
        if row.get("CTOI") not in numbers or row.get("Period (days)") or not row.get("User"):
            continue
        t, hours = row.get("Transit Epoch (BJD)"), row.get("Duration (hrs)")
        if dates.phase(dict(epoch_bjd=t, duration_hours=hours), ids["epoch_bjd"], period) == "different":
            day, precision, _ = dates.exofop_day(dict(row, ctoi_created=dates.ctoi_days().get(row["CTOI"])), True)
            return dict(name=row["CTOI"], user=row["User"], day=day, precision=precision, epoch=float(t), hours=float(hours),
                        days_off=round(abs(math.remainder(float(t)-ids["epoch_bjd"], period)), 2))
    return None


def star_ids_from_record(record: Path | str, number: str) -> tuple[dict, float | None, float | None]:
    """Extract star identifiers and period (+/- err) for signal `number` from a star record folder."""
    rec = Path(record)
    nn = str(number).zfill(2)
    ids: dict = {"names": [], "signal_number": nn}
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
            epoch = ((pdoc.get("values") or {}).get("epoch") or {}).get("value")
            if epoch is not None:
                ids["epoch_bjd"] = float(epoch)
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
            ids["signal_names"] = [s.get("name"), *(s.get("names") or [])]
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
