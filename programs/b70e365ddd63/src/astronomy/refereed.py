"""Refereed vetting/validation odds: lookup from local tables, structured record
assessment, plain-language explanations, and automatic batch release gate.

All numbers are read programmatically from the local refereed tables on disk
(`viz_odds/index.sqlite`, or its packed copy `viz_odds.csv.gz` beside this program
where there is no shelf of lists), Kepler DR25 final vetting (`koi25.csv`), and the
star's own `record/` files -- never typed by hand.

Offline re-verification (`again.py`, `findings.py check`) reads only files inside
`record/` (`refereed_odds.json`, `odds_explained_NN.json`).
"""
from __future__ import annotations

from contextlib import closing, nullcontext
import csv
import functools
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "autolab")]
import answer
import seal
import archives
import kepler_noise
import plain
import verdict

# Verified metadata for every table in verdict.REFEREED_ODDS:
#   date_iso, date_human, light, url, doi, min_sector, max_sector, mission
PAPER_META = {
    "J/AJ/161/24/table7": dict(
        paper="Giacalone et al. 2021",
        cite="Giacalone et al. (2021)",
        date="2021-01",
        date_human="January 2021",
        light="TESS sectors 1 to 26",
        mission="TESS",
        min_sector=1,
        max_sector=26,
        doi="10.3847/1538-3881/abc6af",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/161/24/table7",
    ),
    "J/AJ/170/280/table4": dict(
        paper="Kunimoto et al. 2025",
        cite="Kunimoto et al. (2025)",
        date="2025",
        date_human="2025",
        light="TESS",
        mission="TESS",
        min_sector=None,
        max_sector=None,
        doi="10.3847/1538-3881/ae070a",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/170/280/table4",
    ),
    "J/AJ/170/287/table14": dict(
        paper="Valizadegan et al. 2025",
        cite="Valizadegan et al. (2025)",
        date="2025",
        date_human="2025",
        light="TESS two-minute light curves",
        mission="TESS",
        min_sector=None,
        max_sector=None,
        doi="10.3847/1538-3881/ae03a4",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/170/287/table14",
    ),
    "J/AJ/170/287/table16": dict(
        paper="Valizadegan et al. 2025",
        cite="Valizadegan et al. (2025)",
        date="2025",
        date_human="2025",
        light="TESS two-minute light curves",
        mission="TESS",
        min_sector=None,
        max_sector=None,
        doi="10.3847/1538-3881/ae03a4",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/170/287/table16",
    ),
    "J/ApJ/822/86/table6": dict(
        paper="Morton et al. 2016",
        cite="Morton et al. (2016)",
        date="2016-05",
        date_human="May 2016",
        light="Kepler quarters 1 to 17",
        mission="Kepler",
        min_sector=1,
        max_sector=17,
        doi="10.3847/0004-637X/822/2/86",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6",
    ),
    "J/AJ/166/28/table9": dict(
        paper="Valizadegan et al. 2023",
        cite="Valizadegan et al. (2023)",
        date="2023-07",
        date_human="July 2023",
        light="Kepler quarters 1 to 17",
        mission="Kepler",
        min_sector=1,
        max_sector=17,
        doi="10.3847/1538-3881/acd344",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/166/28/table9",
    ),
    "J/AJ/166/28/table11": dict(
        paper="Valizadegan et al. 2023",
        cite="Valizadegan et al. (2023)",
        date="2023-07",
        date_human="July 2023",
        light="Kepler quarters 1 to 17",
        mission="Kepler",
        min_sector=1,
        max_sector=17,
        doi="10.3847/1538-3881/acd344",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/166/28/table11",
    ),
    "J/AJ/166/28/table13": dict(
        paper="Valizadegan et al. 2023",
        cite="Valizadegan et al. (2023)",
        date="2023-07",
        date_human="July 2023",
        light="Kepler quarters 1 to 17",
        mission="Kepler",
        min_sector=1,
        max_sector=17,
        doi="10.3847/1538-3881/acd344",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/166/28/table13",
    ),
    "J/ApJS/226/7/table8": dict(
        paper="Crossfield et al. 2016",
        cite="Crossfield et al. (2016)",
        date="2016-09",
        date_human="September 2016",
        light="K2 first year",
        mission="K2",
        min_sector=None,
        max_sector=None,
        doi="10.3847/0067-0049/226/1/7",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/226/7/table8",
    ),
    "J/ApJS/226/7/table9": dict(
        paper="Crossfield et al. 2016",
        cite="Crossfield et al. (2016)",
        date="2016-09",
        date_human="September 2016",
        light="K2 first year",
        mission="K2",
        min_sector=None,
        max_sector=None,
        doi="10.3847/0067-0049/226/1/7",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/226/7/table9",
    ),
    "J/AJ/155/136/Planets": dict(
        paper="Mayo et al. 2018",
        cite="Mayo et al. (2018)",
        date="2018-03",
        date_human="March 2018",
        light="K2 campaigns 0 to 10",
        mission="K2",
        min_sector=0,
        max_sector=10,
        doi="10.3847/1538-3881/aaadff",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/155/136/Planets",
    ),
    "J/AJ/156/78/table5": dict(
        paper="Livingston et al. 2018a",
        cite="Livingston et al. (2018a)",
        date="2018-08",
        date_human="August 2018",
        light="K2 campaign 10",
        mission="K2",
        min_sector=10,
        max_sector=10,
        doi="10.3847/1538-3881/aaccde",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/156/78/table5",
    ),
    "J/AJ/156/78/vespa": dict(
        paper="Livingston et al. 2018a",
        cite="Livingston et al. (2018a)",
        date="2018-08",
        date_human="August 2018",
        light="K2 campaign 10",
        mission="K2",
        min_sector=10,
        max_sector=10,
        doi="10.3847/1538-3881/aaccde",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/156/78/vespa",
    ),
    "J/AJ/156/277/table23": dict(
        paper="Livingston et al. 2018b",
        cite="Livingston et al. (2018b)",
        date="2018-12",
        date_human="December 2018",
        light="K2 campaigns 5 to 8",
        mission="K2",
        min_sector=5,
        max_sector=8,
        doi="10.3847/1538-3881/aae778",
        url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/156/277/table23",
    ),
}

_NO_PAPER_RE = re.compile(
    r"no refereed paper gives odds|no conflicting refereed odds",
    re.I,
)


def _norm_key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())


# The 14 tables of verdict.REFEREED_ODDS travel with the program. On 31 December 2026 they lay only on the author's computer, and the
# public check called 63 true records wrong everywhere else. `python3 refereed.py pack viz_odds/index.sqlite viz_odds.csv.gz` makes the
# file. It is a .csv.gz because the older judges let only such names stand among the programs.
PACKED = "viz_odds.csv.gz"
TERMS = (
    "Published tables of false-positive odds and vetting scores, copied from VizieR (CDS, Strasbourg), so that everybody can repeat the rule about others' refereed odds. The lines of kind 'row' are VizieR's own. Those of kind 'name' were added to find a star in them.",
    "A line of kind 'part' is one table: its address, the SHA-256 and the bytes of VizieR's answer, its rows, the paper, the DOI of the paper and, where DataCite has one, the DOI of the copy at VizieR.",
    "Terms: these are published factual tables. VizieR registers them at DataCite with the words 'Refer to CDS usage'. CDS asks that each table is cited with its DOI, if there is one, and with CDS/VizieR (https://cds.unistra.fr/legals/, read on 1 January 2027).",
    "If you use a table, cite its paper and CDS/VizieR. The licence of the programs does not cover this file.",
)
_INDEX = ("CREATE TABLE part(id INTEGER PRIMARY KEY, name TEXT UNIQUE, url TEXT, title TEXT, mark TEXT, sha TEXT, bytes INT, rows INT, wrong TEXT);"
          "CREATE TABLE row(id INTEGER PRIMARY KEY, part INT, place TEXT, head TEXT, text TEXT, ra REAL, dec REAL, period REAL); CREATE TABLE name(name TEXT, row INT);")


def vizier_doi(table):
    """The DOI of VizieR's own copy, if DataCite has it under this very catalogue, else empty."""
    import cited
    import urllib.error
    catalogue, (_, journal, volume, page, _) = table.rsplit("/", 1)[0], table.split("/")
    doi = f"10.26093/cds/vizier.{dict(AJ=5, ApJ=1, ApJS=2)[journal]}{int(volume):03}{int(page):04}"
    try:
        names = [x["identifier"] for x in json.loads(cited.get(f"https://api.datacite.org/dois/{doi}"))["data"]["attributes"]["identifiers"]]
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return ""
        raise
    if catalogue not in names:
        raise ValueError(f"{doi} is not {catalogue}")
    return doi


def pack(db, out, doi=vizier_doi):
    """The index of a shelf as one small text file. The same shelf gives the same bytes."""
    db, out = Path(db), Path(out)
    with closing(sqlite3.connect(db.absolute().as_uri()+"?mode=ro", uri=True)) as conn:
        _finished_miss(conn, db, "").require()    # every table with all its rows, or nothing is packed
        parts, rows, names = (conn.execute(f"SELECT * FROM {t} ORDER BY rowid").fetchall() for t in ("part", "row", "name"))
    heads = {r[1]: r[3] for r in rows}
    text = io.StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerows(["about", x] for x in TERMS)
    w.writerow(["meta", json.dumps(answer.required_object(db.with_name("meta.json")))])
    w.writerow(["kind", "id", "name", "url", "title", "mark", "sha256", "bytes", "rows", "wrong", "columns", "paper", "doi", "vizier_doi"])
    for p in parts:
        table = p[1].removesuffix(".tsv")
        w.writerow(["part", *p, heads[p[0]], PAPER_META[table]["paper"], PAPER_META[table]["doi"], doi(table)])
    w.writerows(["row", *r[:3], *r[4:]] for r in rows)
    w.writerows(["name", *n] for n in names)
    with out.open("wb") as raw, gzip.GzipFile("", "wb", 9, raw, mtime=0) as f:
        f.write(text.getvalue().encode())
    with TemporaryDirectory() as d, closing(sqlite3.connect(unpack(out, d))) as conn:
        if [conn.execute(f"SELECT * FROM {t} ORDER BY rowid").fetchall() for t in ("part", "row", "name")] != [parts, rows, names]:
            raise ValueError("the packed file does not give back the tables")


def unpack(path, folder):
    """A shelf with this one list, made from the packed file."""
    db, heads = Path(folder)/"viz_odds/index.sqlite", {}
    db.parent.mkdir(parents=True)
    real = lambda x: float(x) if x else None
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f, closing(sqlite3.connect(db)) as conn:
        conn.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;"+_INDEX)
        for kind, *x in csv.reader(f):
            if kind == "meta":
                db.with_name("meta.json").write_text(x[0]+"\n")
            elif kind == "part":
                heads[x[0]] = x[9]
                conn.execute("INSERT INTO part VALUES (?,?,?,?,?,?,?,?,?)", [*x[:8], x[8] or None])
            elif kind == "row":
                conn.execute("INSERT INTO row VALUES (?,?,?,?,?,?,?,?)", [*x[:3], heads[x[1]], x[3], *map(real, x[4:])])
            elif kind == "name":
                conn.execute("INSERT INTO name VALUES (?,?)", x)
        conn.executescript("CREATE INDEX by_name ON name(name); CREATE INDEX by_row ON name(row); CREATE INDEX by_part ON row(part);")
        conn.commit()
    return db


_UNPACKED = []    # the folder goes when the program ends


@functools.cache
def _unpacked(path):
    _UNPACKED.append(TemporaryDirectory(prefix="autolab-viz_odds-"))
    return unpack(path, _UNPACKED[-1].name)


def packed_odds():
    """The index out of the packed file, unpacked once for each run. None if this copy has no such file."""
    return _unpacked(HERE/PACKED) if (HERE/PACKED).is_file() else None


def _odds_path(lists_dir=None):
    if lists_dir is None:
        if archives.no_shelf() and (db := packed_odds()):
            return db
        lists_dir = archives.lists_dir()
    p = Path(lists_dir)
    if p.suffix == ".sqlite":
        return p
    return p/"index.sqlite" if p.name == "viz_odds" else p/"viz_odds/index.sqlite"


def find_viz_odds_db(lists_dir: Path | str | None = None) -> Path | None:
    db = _odds_path(lists_dir)
    return db if db.is_file() else None


def find_sibling_viz_db(sibling: str, *, lists_dir: Path | str | None = None,
                        viz_odds_db: Path | str | None = None) -> Path | None:
    db = Path(viz_odds_db) if viz_odds_db is not None else _odds_path(lists_dir)
    other = db.parent.parent / sibling / "index.sqlite"
    if os.environ.get("AUTOLAB_FROZEN") and not other.is_relative_to(archives.lists_dir()):
        return None
    return other if other.is_file() else None


def find_morton_stars_tex(morton_stars_tex: Path | str | None = None) -> Path | None:
    """Optional fallback path to Morton et al. (2016) table_stars_all.tex if viz_kepler is absent."""
    candidates: list[Path] = []
    if morton_stars_tex is not None:
        candidates.append(Path(morton_stars_tex))
    env = os.environ.get("AUTOLAB_MORTON_STARS_TEX")
    if env:
        candidates.append(Path(env))
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def _parse_row_tsv(head: str | None, text: str | None) -> dict[str, str]:
    h_str = str(head or "")
    if h_str.startswith("\t"):
        h_str = h_str[1:]
    cols = [h.strip() for h in h_str.split("\t")]
    vals = [x.strip() for x in str(text or "").split("\t")]
    return dict(zip(cols, vals))


def _lookup_companion_row(conn: sqlite3.Connection, part_name: str, keys: set[str],
                          match_col: str, match_val: str) -> tuple[str, str, str, dict[str, str]] | None:
    """Look up a companion part table in viz_odds whose rows have no period column (e.g. Crossfield table9, Livingston vespa)."""
    if not keys or not match_val:
        return None
    placeholders = ",".join("?" for _ in keys)
    sql = (
        "SELECT r.place, r.head, r.text "
        "FROM name n JOIN row r ON r.id = n.row JOIN part p ON p.id = r.part "
        f"WHERE p.name = ? AND n.name IN ({placeholders})"
    )
    rows = conn.execute(sql, [part_name, *sorted(keys)]).fetchall()
    want = str(match_val).strip()
    for place, head, text in rows:
        data = _parse_row_tsv(head, text)
        if str(data.get(match_col) or "").strip() == want:
            return str(place or ""), str(head or ""), str(text or ""), data
    return None


def _parse_breakdown(table: str, place: str, text: str, data: dict[str, str], *,
                     conn: sqlite3.Connection | None = None, keys: set[str] | None = None) -> dict | None:
    """Read FPP breakdown parts programmatically from the VizieR table row (or companion table) and preserve the raw source line."""
    f = verdict._float
    if table == "J/ApJ/822/86/table6":
        eb = f(data.get("PrEB"))
        eb2 = f(data.get("PrEB2"))
        heb = f(data.get("PrHEB"))
        heb2 = f(data.get("PrHEB2"))
        beb = f(data.get("PrBEB"))
        beb2 = f(data.get("PrBEB2"))
        boxy = f(data.get("Prboxy"))
        long_ = f(data.get("Prlong"))
        if all(v is None for v in (eb, eb2, heb, heb2, beb, beb2, boxy, long_)):
            return None
        eb, eb2 = eb or 0.0, eb2 or 0.0
        heb, heb2 = heb or 0.0, heb2 or 0.0
        beb, beb2 = beb or 0.0, beb2 or 0.0
        boxy, long_ = boxy or 0.0, long_ or 0.0
        eb_heb = eb + eb2 + heb + heb2
        beb_tot = beb + beb2
        eb_all = eb_heb + beb_tot
        return dict(
            kind="probability",
            table=table,
            place=str(place or ""),
            source_line=str(text or ""),
            eb=eb, eb2=eb2, heb=heb, heb2=heb2,
            beb=beb, beb2=beb2, boxy=boxy, long=long_,
            fpp=f(data.get("FPP")),
            e_fpp=f(data.get("e_FPP")),
            eb_heb=eb_heb,
            beb_total=beb_tot,
            eb_all=eb_all,
        )

    if table == "J/ApJS/226/7/table8" and conn is not None and keys:
        epic_sig = (data.get("EPIC") or "").strip()
        hit = _lookup_companion_row(conn, "J/ApJS/226/7/table9.tsv", keys, "EPIC", epic_sig)
        if hit is None:
            return None
        c_place, _c_head, c_text, c_data = hit
        eb = f(c_data.get("Leb")) or 0.0
        eb2 = f(c_data.get("Leb-Px2")) or 0.0
        heb = f(c_data.get("Lheb")) or 0.0
        heb2 = f(c_data.get("Lheb-Px2")) or 0.0
        beb = f(c_data.get("Lbeb")) or 0.0
        beb2 = f(c_data.get("Lbeb-Px2")) or 0.0
        pl = f(c_data.get("Lpl"))
        eb_heb = eb + eb2 + heb + heb2
        beb_tot = beb + beb2
        eb_all = eb_heb + beb_tot
        return dict(
            kind="unnormalised_likelihood",
            table="J/ApJS/226/7/table9",
            place=c_place,
            source_line=c_text,
            eb=eb, eb2=eb2, heb=heb, heb2=heb2,
            beb=beb, beb2=beb2, boxy=0.0, long=0.0,
            pl=pl,
            fpp=f(c_data.get("FPP")),
            eb_heb=eb_heb,
            beb_total=beb_tot,
            eb_all=eb_all,
        )

    if table == "J/AJ/156/78/table5" and conn is not None and keys:
        epic_sig = (data.get("EPIC") or "").strip()
        hit = _lookup_companion_row(conn, "J/AJ/156/78/vespa.tsv", keys, "EPIC", epic_sig)
        if hit is None:
            return None
        c_place, _c_head, c_text, c_data = hit
        eb = f(c_data.get("L-eb")) or 0.0
        eb2 = f(c_data.get("L-eb-Px2")) or 0.0
        heb = f(c_data.get("L-heb")) or 0.0
        heb2 = f(c_data.get("L-heb-Px2")) or 0.0
        beb = f(c_data.get("L-beb")) or 0.0
        beb2 = f(c_data.get("L-beb-Px2")) or 0.0
        pl = f(c_data.get("L-pl"))
        eb_heb = eb + eb2 + heb + heb2
        beb_tot = beb + beb2
        eb_all = eb_heb + beb_tot
        return dict(
            kind="unnormalised_likelihood",
            table="J/AJ/156/78/vespa",
            place=c_place,
            source_line=c_text,
            eb=eb, eb2=eb2, heb=heb, heb2=heb2,
            beb=beb, beb2=beb2, boxy=0.0, long=0.0,
            pl=pl,
            fpp=f(c_data.get("FPP")),
            eb_heb=eb_heb,
            beb_total=beb_tot,
            eb_all=eb_all,
        )
    return None


def _parse_morton_tex_star(tex_path: Path, koi_base: str) -> dict | None:
    """Fallback parser for Morton et al. (2016) table_stars_all.tex when viz_kepler is absent."""
    if not koi_base:
        return None
    want = str(int(koi_base))
    pat_val = re.compile(r"([0-9]+(?:\.[0-9]+)?)\$\s*\^\{?\+?([0-9.]+)\}?\s*_\{?-?([0-9.]+)\}?\s*\$")
    for raw_line in seal.using(tex_path, "lists/morton.tex").read_text(encoding="utf-8", errors="replace").splitlines():
        if "&" not in raw_line or raw_line.lstrip().startswith("%"):
            continue
        cells = [c.strip() for c in raw_line.split("&")]
        if len(cells) < 5:
            continue
        m_k = re.match(r"^(?:KOI|K)?0*(\d+)$", cells[0], re.I)
        if not m_k or str(int(m_k[1])) != want:
            continue
        # Column index 3 is R_* in table_stars_all.tex (KOI & KIC & M_* & R_* & ...)
        for cell in cells[2:6]:
            mv = pat_val.search(cell.replace("$$", "$"))
            if mv:
                # Match the 4th column (R_*) specifically
                pass
        mv_r = pat_val.search(cells[3])
        if mv_r:
            return dict(
                table="J/ApJ/822/86/table5 (table_stars_all.tex)",
                place=f"KOI {want}",
                source_line=raw_line.strip(),
                radius=float(mv_r[1]),
                err_plus=float(mv_r[2]),
                err_minus=float(mv_r[3]),
                unit="solar radii",
            )
    return None


def _lookup_paper_star(table: str, keys: set[str], data: dict[str, str], *,
                       lists_dir: Path | str | None = None,
                       viz_odds_db: Path | str | None = None,
                       morton_stars_tex: Path | str | None = None) -> dict | None:
    """Look up the paper's adopted stellar radius from sibling VizieR star tables (or Morton TeX fallback)."""
    f = verdict._float
    spec = {
        "J/ApJ/822/86/table6": ("viz_kepler", "J/ApJ/822/86/table5.tsv", "R*", "E_R*", "e_R*"),
        "J/ApJS/226/7/table8": ("viz_k2", "J/ApJS/226/7/table7.tsv", "Rstar", "e_Rstar", "e_Rstar"),
        "J/AJ/156/78/table5": ("viz_k2", "J/AJ/156/78/table6.tsv", "Rad", "E_Rad", "e_Rad"),
    }.get(table)
    if spec is None:
        return None
    sibling, part_name, r_col, ep_col, em_col = spec
    sdb = find_sibling_viz_db(sibling, lists_dir=lists_dir, viz_odds_db=viz_odds_db)
    if sdb is not None and keys:
        seal.using(sdb, f"lists/{sibling}/index.sqlite")
        sconn = sqlite3.connect(f"file:{sdb}?mode=ro", uri=True)
        try:
            placeholders = ",".join("?" for _ in keys)
            sql = (
                "SELECT r.place, r.head, r.text "
                "FROM name n JOIN row r ON r.id = n.row JOIN part p ON p.id = r.part "
                f"WHERE p.name = ? AND n.name IN ({placeholders}) LIMIT 1"
            )
            row = sconn.execute(sql, [part_name, *sorted(keys)]).fetchone()
        finally:
            sconn.close()
        if row is not None:
            s_place, s_head, s_text = row
            s_data = _parse_row_tsv(s_head, s_text)
            rv = f(s_data.get(r_col))
            if rv is not None and rv > 0:
                ep = f(s_data.get(ep_col))
                em = f(s_data.get(em_col))
                return dict(
                    table=part_name.removesuffix(".tsv"),
                    place=str(s_place or ""),
                    source_line=str(s_text or ""),
                    radius=rv,
                    err_plus=abs(ep) if ep is not None else None,
                    err_minus=abs(em) if em is not None else None,
                    unit="solar radii",
                )
    if table == "J/ApJ/822/86/table6":
        tex = find_morton_stars_tex(morton_stars_tex)
        if tex is not None:
            koi_s = (data.get("KOI") or "").split(".")[0]
            if koi_s.isdigit():
                return _parse_morton_tex_star(tex, koi_s)
    return None


def find_koi25_csv(koi25_path: Path | str | None = None) -> Path | None:
    path = koi25_path or os.environ.get("AUTOLAB_KOI25")
    return Path(path) if path and Path(path).is_file() else None


def _identity_keys(who: dict, folder_name: str = "") -> set[str]:
    """Lookup keys matching viz_odds `name.name` (exact catalog strings + standard variants)."""
    raw: set[str] = set()

    def _walk(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                _walk(v)
        elif isinstance(obj, list):
            for v in obj:
                _walk(v)
        elif isinstance(obj, (str, int)) and not isinstance(obj, bool):
            s = str(obj).strip()
            if s:
                raw.add(s)

    _walk(who)
    if who.get("tic"):
        raw.add(f"TIC {who['tic']}")
    for k in ("kic", "epic"):
        for x in who.get(k) or ():
            raw.add(f"{k.upper()} {x}")
    if folder_name:
        for p in folder_name.split("_"):
            if p:
                raw.add(p)
                raw.add(p.replace("-", " "))

    out: set[str] = set(raw)
    for s in list(raw):
        # Add hyphen/space variants for TOI/TIC/KIC/EPIC/KOI/K0xxxx
        m_cat = re.match(r"^(TOI|TIC|KIC|EPIC|KOI)[- ]+(\d+(?:\.\d+)?)$", s, re.I)
        if m_cat:
            pfx, num = m_cat[1].upper(), m_cat[2]
            out.add(f"{pfx} {num}")
            out.add(f"{pfx}-{num}")
            if pfx == "KOI":
                base = num.split(".")[0]
                out.add(f"K{int(base):05d}")
                out.add(f"KOI-{int(base)}")
                out.add(f"KOI {int(base)}")
        m_k = re.match(r"^K0*(\d+)(?:\.\d+)?$", s, re.I)
        if m_k:
            num_i = int(m_k[1])
            out.add(f"K{num_i:05d}")
            out.add(f"KOI-{num_i}")
            out.add(f"KOI {num_i}")
    return out


def _parse_uid_sectors(uid: str) -> tuple[int | None, int | None]:
    """Parse Valizadegan 2025 UID like '12345-1-S14-S55' or '12345-1-S27' -> (lo, hi)."""
    s = str(uid or "")
    m = re.search(r"S(\d+)[-_]S?(\d+)", s)
    if m:
        return int(m[1]), int(m[2])
    m1 = re.search(r"S(\d+)\b", s)
    if m1:
        v = int(m1[1])
        return v, v
    return None, None


def _fmt_num(x: float) -> str:
    """Compact, readable number formatting matching record precision."""
    if x == 0:
        return "0"
    ax = abs(x)
    if ax < 1e-4:
        return f"{x:.2g}"
    if ax < 0.01:
        return f"{x:.3g}"
    if ax < 1:
        return f"{x:.3g}"
    return f"{x:.3g}"


def _fmt_fpp_plain(x: float | None) -> str:
    if x is None:
        return "unknown"
    if x < 1e-6:
        return "below 0.0001 percent"
    return f"{100 * x:.2g} percent"


def _fmt_prob_plain(x: float | None) -> str:
    if x is None:
        return "unknown"
    if x < 1e-6:
        return "below 0.0001 percent"
    pct = 100 * x
    if pct >= 10:
        return f"{pct:.1f} percent" if abs(pct - round(pct)) >= 0.05 else f"{pct:.0f} percent"
    if pct >= 1:
        return f"{pct:.3g} percent"
    return f"{pct:.2g} percent"


def _load_koi25_row(who: dict, nn: str, koi25_path: Path | str | None = None) -> answer.Answer:
    """Look up Kepler DR25 final disposition and score from koi25.csv for this signal."""
    p = find_koi25_csv(koi25_path)
    if p is None:
        return answer.UNKNOWN(f"missing {koi25_path or 'koi25.csv'}")
    return answer.read(p, lambda path: _koi_match(path, who, nn))


def _koi_match(p, who, nn):
    kois: set[str] = set()
    for name in [who.get("name"), *((n["name"] if isinstance(n, dict) else n) for n in who.get("names") or ())]:
        m = re.match(r"^(?:KOI|K)[- ]?0*(\d+)$", str(name or "").strip(), re.I)
        if m:
            kois.add(f"K{int(m[1]):05d}.{str(nn).zfill(2)}")
    with p.open(newline="", encoding="utf-8") as fh:
        rows = csv.DictReader(fh, strict=True)
        if not {"kepoi_name", "koi_disposition", "koi_score"}.issubset(rows.fieldnames or []):
            return answer.UNKNOWN(f"{p}: invalid KOI table")
        count = 0
        for row in rows:
            count += 1
            kn = (row.get("kepoi_name") or "").strip()
            if kn in kois:
                sc = verdict._float(row.get("koi_score"))
                return answer.FOUND(dict(
                    kepoi_name=kn,
                    disposition=(row.get("koi_disposition") or "").strip(),
                    pdisposition=(row.get("koi_pdisposition") or "").strip(),
                    score=sc,
                    mes=verdict._float(row.get("koi_model_snr")),
                    ntran=verdict._float(row.get("koi_num_transits")),
                    period=verdict._float(row.get("koi_period")),
                    source="Kepler DR25 KOI table (koi25.csv)",
                ))
    return answer.NOTHING([answer.source(p)]) if count else answer.UNKNOWN(f"{p}: empty KOI table")


def _finished_miss(conn, db, nn):
    # prior.py hashes source parts in name order. Check coverage before
    # certifying a miss, including rows which fell out of the name index.
    parts = conn.execute("SELECT name,sha,rows,wrong FROM part ORDER BY name").fetchall()
    counts = dict(conn.execute("SELECT p.name,count(DISTINCT r.id) FROM part p JOIN row r "
                               "ON r.part=p.id JOIN name n ON n.row=r.id GROUP BY p.name"))
    if (len(parts) != len(verdict.REFEREED_ODDS)
            or {name.removesuffix(".tsv") for name, *_ in parts} != set(verdict.REFEREED_ODDS)
            or any(wrong or not rows or counts.get(name) != rows or not re.fullmatch("[0-9a-f]{64}", sha)
                   for name, sha, rows, wrong in parts)):
        raise ValueError("incomplete table or name index")
    digest = hashlib.sha256("".join(part[1] for part in parts).encode()).hexdigest()
    meta = db.with_name("meta.json")
    expected = dict(id="viz_odds", made=1, parts=len(parts), rows=sum(counts.values()), unread=[], sha256=digest)
    info = answer.read(meta, name="lists/viz_odds/meta.json")
    if info.state != "FOUND" or not isinstance(info.value, dict) or any(info.value.get(k) != v for k, v in expected.items()):
        return answer.missing("viz_odds/meta.json", f"{meta}: incomplete or changed sources")
    proof = dict(answer.source(db), id="viz_odds/index.sqlite", at=info.value.get("at"),
                 tables=sorted(verdict.REFEREED_ODDS), signal=str(nn).zfill(2))
    return answer.NOTHING([proof])


def lookup_tables(star_dir, nn, lists_dir=None, conn=None, morton_stars_tex=None):
    """Search at the existing period tolerance and certify complete misses only."""
    star_dir = Path(star_dir)
    rec = star_dir/"record" if (star_dir/"record").is_dir() else star_dir
    try:
        who = answer.required_object(rec/"identity.json")
        planet = answer.required_object(rec/f"planet_{nn}.json")
    except ValueError as exc:
        return answer.UNKNOWN(str(exc))
    db_path = None
    try:
        # A signal too weak for a fit of its shape has no fitted period. It was measured at the period that explain found, and the tables are searched with that one
        per = verdict.number(planet, "period") or (planet.get("explained") or {}).get("period")
        if not isinstance(per, (int, float)) or not math.isfinite(per) or per <= 0:
            return answer.missing(f"planet_{nn}.json", f"{rec}: missing period")
        keys = _identity_keys(who, folder_name=rec.parent.name)
        if not keys:
            return answer.missing("identity.json", f"{rec}: missing star identifiers")
        db_path = _odds_path(lists_dir) if conn is None else Path(conn.execute("PRAGMA database_list").fetchone()[2])
        if not db_path.is_file() or not db_path.stat().st_size:
            return answer.missing("viz_odds/index.sqlite", db_path)
        seal.using(db_path, "lists/viz_odds/index.sqlite")
        return _table_rows(nn, keys, per, lists_dir, conn, db_path, morton_stars_tex, _own_numbers(rec, nn))
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, AttributeError) as exc:
        return answer.missing("viz_odds/index.sqlite", f"{db_path}, {star_dir}.{nn}: {exc}")


def _own_numbers(rec, nn):
    """The TOI and community numbers of this one signal (210.01, 141608198.01), for tables that give no period."""
    try:
        signals = json.loads((Path(rec)/"signals.json").read_text(encoding="utf-8"))["signals"]
    except (OSError, ValueError, KeyError, TypeError):
        return set()
    names = [n for s in signals if str(s.get("number")).zfill(2) == str(nn).zfill(2) for n in [s.get("name"), *(s.get("names") or ())]]
    return {m[1] for n in names if (m := re.fullmatch(r"(?:TOI|TIC)[- ]?0*(\d+\.\d\d)", str(n or "").strip()))}


def _table_rows(nn, keys, per, lists_dir, conn, db_path, morton_stars_tex, own=frozenset()):
    with nullcontext(conn) if conn is not None else closing(sqlite3.connect(
            db_path.absolute().as_uri()+"?mode=ro", uri=True)) as conn:
        placeholders = ",".join("?" for _ in keys)
        sql = (
            "SELECT p.name, p.url, r.place, r.head, r.text, r.period "
            "FROM name n JOIN row r ON r.id = n.row JOIN part p ON p.id = r.part "
            f"WHERE n.name IN ({placeholders})"
        )
        rows = conn.execute(sql, sorted(keys)).fetchall()

        seen: dict[str, dict] = {}
        for part_name, part_url, place, head, text, row_per in rows:
            table = str(part_name or "").removesuffix(".tsv")
            if table not in verdict.REFEREED_ODDS:
                continue
            data = _parse_row_tsv(head, text)
            if row_per:
                if abs(float(row_per) / per - 1.0) >= 2e-3:
                    continue
            elif not own & {str(data.get(c) or "").strip() for c in ("TOI", "CTOI")}:
                continue
            paper, method, specs = verdict.REFEREED_ODDS[table]
            meta = PAPER_META.get(table, {})

            values: dict[str, list] = {}
            limits: dict[str, float] = {}
            above_fpp = False
            above_nfpp = False
            parts: list[str] = []
            for col, kind, limit in specs:
                raw = data.get(col)
                lt = str(data.get("l_" + col) or "").strip() == "<"
                v = verdict._float(raw)
                if v is None:
                    continue
                values[col] = [v, lt]
                limits[col] = limit
                parts.append(f"{col} {'<' if lt else ''}{v:g}")
                if kind == "fpp" and not lt and v >= limit:
                    above_fpp = True
                elif kind == "nfpp" and not lt and v >= limit:
                    above_nfpp = True
                elif kind == "score" and v < limit:
                    above_fpp = True
            if not parts:
                continue

            # Refine paper light & sector range from row fields when available
            light = meta.get("light") or ""
            s_lo, s_hi = meta.get("min_sector"), meta.get("max_sector")
            if table.startswith("J/AJ/170/287/") and data.get("UID"):
                u_lo, u_hi = _parse_uid_sectors(data["UID"])
                if u_lo is not None and u_hi is not None:
                    s_lo, s_hi = u_lo, u_hi
                    light = f"TESS sector {u_lo}" if u_lo == u_hi else f"TESS sectors {u_lo} to {u_hi}"
            elif table.startswith("J/ApJS/226/7/") and data.get("C"):
                c_no = verdict._float(data["C"])
                if c_no is not None:
                    s_lo = s_hi = int(round(c_no))
                    light = f"K2 campaign {s_lo}"

            paper_snr = None
            for sk in ("SNR", "MES", "S/N"):
                sv = verdict._float(data.get(sk))
                if sv is not None and sv > 0:
                    paper_snr = sv
                    break

            entry = dict(
                signal=str(nn).zfill(2),
                table=table,
                paper=paper,
                cite=meta.get("cite") or paper,
                method=method,
                date=meta.get("date") or "",
                date_human=meta.get("date_human") or "",
                light=light,
                mission=meta.get("mission") or "",
                min_sector=s_lo,
                max_sector=s_hi,
                url=meta.get("url") or str(part_url or ""),
                doi=meta.get("doi") or "",
                place=str(place or ""),
                source_line=str(text or ""),
                period_d=float(row_per) if row_per else None,
                paper_snr=paper_snr,
                values=values,
                limits=limits,
                above=above_fpp or above_nfpp,
                above_fpp=above_fpp,
                above_nfpp=above_nfpp,
                text=f"{paper} ({table}) {', '.join(parts)}",
            )
            # Keep key fields from the table row for transparency (non-private catalog numbers only)
            row_info = {}
            for rk in ("UID", "TOI", "KOI", "EPIC", "TIC", "C", "Disp", "SNR", "MES", "Rp",
                       "PrEB", "PrEB2", "PrHEB", "PrHEB2", "PrBEB", "PrBEB2", "Prboxy", "Prlong", "e_FPP", "APP0", "FP-Rel"):
                rv = (data.get(rk) or "").strip()
                if rv:
                    row_info[rk] = rv
            if row_info:
                entry["row"] = row_info

            bd = _parse_breakdown(table, str(place or ""), str(text or ""), data, conn=conn, keys=keys)
            if bd is not None:
                entry["breakdown"] = bd
            pstar = _lookup_paper_star(
                table, keys, data,
                lists_dir=lists_dir, viz_odds_db=db_path, morton_stars_tex=morton_stars_tex,
            )
            if pstar is not None:
                entry["paper_star"] = pstar

            prev = seen.get(table)
            if prev is None or (entry["above"] and not prev["above"]):
                seen[table] = entry
        if not seen:
            return _finished_miss(conn, db_path, nn)
        return answer.FOUND(sorted(seen.values(), key=lambda e: (not e["above"], e["table"])))


def _sector_number(name: str) -> int | None:
    m = re.search(r"\b(?:TESS\s+S|Kepler\s+Q|K2\s+C)(\d+)\b", str(name or ""), re.I)
    return int(m[1]) if m else None


def _measured_snr(vj_sig: dict, fpp_doc: dict) -> tuple[float | None, float | None]:
    """Return (measured_snr, formal_snr) from verdict.json and fpp_NN.json."""
    formal = verdict.number(fpp_doc, "signal_to_noise")
    meas = None
    for r in (vj_sig or {}).get("rules") or ():
        if r.get("rule") == "the signal is at least 7 times the noise":
            m = re.match(r"([0-9]+(?:\.[0-9]+)?)\s+times", str(r.get("why") or ""))
            if m:
                meas = float(m[1])
            if formal is None and isinstance(r.get("value"), (int, float)):
                formal = float(r["value"])
    return meas, formal


def _ingress_share(radius_ratio: float | None, impact_parameter: float | None) -> float | None:
    """Share of the full transit duration taken by one ingress, from radius ratio k and impact parameter b.

    For a circular chord across the star, T_14 ~ 2*sqrt((1+k)^2 - b^2) and T_23 ~ 2*sqrt((1-k)^2 - b^2),
    so ingress / T_14 = (sqrt((1+k)^2 - b^2) - sqrt((1-k)^2 - b^2)) / (2 * sqrt((1+k)^2 - b^2)).
    For grazing chords (1 - k <= b < 1 + k), there is no flat bottom and ingress is 0.5 of the transit.
    """
    if radius_ratio is None or impact_parameter is None:
        return None
    k, b = float(radius_ratio), float(impact_parameter)
    if k <= 0 or b < 0 or b >= 1.0 + k:
        return None
    t14 = math.sqrt((1.0 + k) ** 2 - b * b)
    if t14 <= 0:
        return None
    if b >= 1.0 - k:
        return 0.5
    t23 = math.sqrt((1.0 - k) ** 2 - b * b)
    return (t14 - t23) / (2.0 * t14)


def _star_radius_differs(mine: dict | None, theirs: dict | None) -> tuple[bool, float | None, float | None]:
    """Return (differs_beyond_errors, abs_diff, facing_error_sum) comparing our star radius against the paper's."""
    if not mine or not theirs:
        return False, None, None
    rm = mine.get("value")
    rt = theirs.get("radius")
    if rm is None or rt is None:
        return False, None, None
    em_m = mine.get("err_minus")
    ep_m = mine.get("err_plus")
    em_t = theirs.get("err_minus")
    ep_t = theirs.get("err_plus")
    if em_m is None or ep_m is None or em_t is None or ep_t is None:
        return False, abs(rm - rt), None
    diff = abs(rm - rt)
    err_sum = (em_m + ep_t) if rm > rt else (ep_m + em_t)
    return diff > err_sum, diff, err_sum


def _rule_entry(vj_sig: dict, rule_name: str) -> dict | None:
    for r in (vj_sig or {}).get("rules") or ():
        if r.get("rule") == rule_name:
            return r
    return None


def _parse_first_float(pattern: str, text: str | None) -> float | None:
    m = re.search(pattern, str(text or ""), re.I)
    return float(m[1]) if m else None


def _record_additions(star_dir: Path, nn: str, entry: dict, koi25_path: Path | str | None = None) -> dict:
    """Compute all our additions relative to `entry` strictly from the star's record."""
    rec = star_dir / "record" if (star_dir / "record").is_dir() else star_dir
    who = verdict.read(rec / "identity.json") or {}
    star_doc = verdict.read(rec / "star.json") or {}
    planet = verdict.read(rec / f"planet_{nn}.json") or {}
    fpp_doc = verdict.read(rec / f"fpp_{nn}.json") or {}
    follow = verdict.read(rec / "followup.json") or {}
    sigs_doc = verdict.read(rec / "signals.json") or {}
    vj_all = (verdict.read(rec / "verdict.json") or {}).get("signals") or {}
    vj_sig = vj_all.get(nn) or {}

    # Sectors / quarters / campaigns and kept transits
    sectors_seen: list[int] = []
    for s in planet.get("sectors") or ():
        sn = _sector_number((s or {}).get("name"))
        if sn is not None and sn not in sectors_seen:
            sectors_seen.append(sn)
    sectors_seen.sort()

    kept_transits = [t for t in (planet.get("transits") or ()) if t.get("state", "kept") == "kept"]
    n_transits_now = len(kept_transits)
    if n_transits_now == 0:
        tu = verdict.number(planet, "transits_used")
        if tu is not None:
            n_transits_now = int(round(tu))

    s_lo, s_hi = entry.get("min_sector"), entry.get("max_sector")
    sectors_in = []
    sectors_newer = []
    sectors_earlier = []
    n_transits_then = None
    if s_lo is not None and s_hi is not None and sectors_seen:
        sectors_in = [s for s in sectors_seen if s_lo <= s <= s_hi]
        sectors_newer = [s for s in sectors_seen if s > s_hi]
        sectors_earlier = [s for s in sectors_seen if s < s_lo]
        if kept_transits:
            n_transits_then = sum(
                1 for t in kept_transits
                if (sn := _sector_number(t.get("sector"))) is not None and s_lo <= sn <= s_hi
            )

    meas_snr, formal_snr = _measured_snr(vj_sig, fpp_doc)
    t3 = plain.three_odds(star_dir, nn, sv=vj_sig if vj_sig else None)

    # Transit geometry & ingress share from planet_NN.json
    k_val = verdict.number(planet, "radius_ratio")
    b_val = verdict.number(planet, "impact_parameter")
    ing_share = _ingress_share(k_val, b_val)

    # Star radius from star.json
    sr_raw = (star_doc.get("values") or {}).get("star_radius") or {}
    star_radius = None
    if isinstance(sr_raw, dict) and isinstance(sr_raw.get("value"), (int, float)):
        star_radius = dict(
            value=float(sr_raw["value"]),
            err_minus=float(sr_raw["err_minus"]) if isinstance(sr_raw.get("err_minus"), (int, float)) else None,
            err_plus=float(sr_raw["err_plus"]) if isinstance(sr_raw.get("err_plus"), (int, float)) else None,
            unit=sr_raw.get("unit") or "solar radii",
            source=sr_raw.get("source") or "",
        )

    # Key vetting rules from verdict.json
    r_len = _rule_entry(vj_sig, "the length of the transit fits this star")
    transit_length_rule = dict(
        ok=(r_len.get("state") == verdict.YES),
        state=r_len.get("state"),
        why=r_len.get("why"),
    ) if r_len else None

    r_oe = _rule_entry(vj_sig, "odd and even transits are equally deep")
    odd_even_rule = dict(
        ok=(r_oe.get("state") == verdict.YES),
        state=r_oe.get("state"),
        sigma=_parse_first_float(r"([0-9]+(?:\.[0-9]+)?)\s+sigma", r_oe.get("why")),
        why=r_oe.get("why"),
    ) if r_oe else None

    r_sec = _rule_entry(vj_sig, "no second eclipse")
    second_eclipse_rule = dict(
        ok=(r_sec.get("state") == verdict.YES),
        state=r_sec.get("state"),
        p_pct=_parse_first_float(r"([0-9]+(?:\.[0-9]+)?)\s+per\s*cent", r_sec.get("why")),
        why=r_sec.get("why"),
    ) if r_sec else None

    r_pix = _rule_entry(vj_sig, "the lost light comes from the star")
    r_nb = _rule_entry(vj_sig, "no neighbour can be the source")
    pixels_rule = dict(
        ok=(r_pix.get("state") == verdict.YES),
        state=r_pix.get("state"),
        on_target=bool(str(r_pix.get("why") or "").startswith("ON TARGET")),
        neighbours_ok=(r_nb.get("state") == verdict.YES) if r_nb else None,
        why=r_pix.get("why"),
    ) if r_pix else None

    # Pixel localization & excluded neighbours
    n_excl = verdict.number(planet, "neighbours_excluded")
    n_open = verdict.number(planet, "neighbours_not_excluded")
    src_target = verdict.number(planet, "source_target")
    pix_sw = next((sw for sw in (vj_sig.get("switched_off") or ()) if sw.get("off") == "the place of the lost light"), None)
    pix_fpp_off = pix_sw.get("fpp") if isinstance(pix_sw, dict) else None
    pix_nfpp_off = pix_sw.get("nfpp") if isinstance(pix_sw, dict) else None
    pix_changes = pix_sw.get("changes") if isinstance(pix_sw, dict) else None

    # Sharp images
    n_images = len([i for i in (follow.get("images") or ()) if i.get("contrast_curve")])

    # Gaia companion limits / epoch astrometry
    has_gaia_limits = t3.get("gaia") is not None and t3.get("public") is not None and t3["gaia"] < t3["public"]
    gaia_drops_below = (
        t3.get("public") is not None and t3["public"] >= verdict.FPP
        and t3.get("full") is not None and t3["full"] < verdict.FPP
    )

    # Multi-planet factor
    factor = t3.get("factor") if plain.has_multi_factor(t3) else None

    # Kepler DR25 final vetting + Burke et al. 2019 instrumental noise
    k_dr25 = None
    k_noise = None
    if entry.get("mission") == "Kepler":
        koi = _load_koi25_row(who, nn, koi25_path=koi25_path).require()
        k_dr25 = koi.value if koi.state == "FOUND" else None
        dr25_rec = kepler_noise.dr25_row(sigs_doc, nn, period=verdict.number(planet, "period"))
        fam = verdict.family(rec, nn)
        mult = (1 + len(fam["signals"])) if (fam and fam.get("factor") and fam.get("signals")) else 1
        kn = kepler_noise.assess(dr25_rec, period=verdict.number(planet, "period"), ntran=n_transits_now, multiplicity=mult)
        k_noise = dict(
            ok=kn.get("ok"),
            prob=kn.get("prob"),
            prob_p95=kn.get("prob_p95"),
            domain=kn.get("domain"),
            period_d=verdict.number(planet, "period"),
            dr25_mes=(dr25_rec or {}).get("mes") if isinstance(dr25_rec, dict) else None,
            dr25_ntran=(dr25_rec or {}).get("ntran") if isinstance(dr25_rec, dict) else None,
            limit=kepler_noise.LIMIT,
            why=kn.get("why"),
        )
        # Fallback if koi25.csv not present: read score/disp from signals.json dr25_rec
        if k_dr25 is None and isinstance(dr25_rec, dict):
            k_dr25 = dict(
                kepoi_name=dr25_rec.get("kepoi") or dr25_rec.get("kepoi_name") or "",
                disposition=dr25_rec.get("pdisposition") or dr25_rec.get("koi_disposition") or "",
                pdisposition=dr25_rec.get("pdisposition") or "",
                score=verdict._float(dr25_rec.get("score")),
                source="record/signals.json (Kepler DR25)",
            )

    return dict(
        sectors_all=sectors_seen,
        sectors_in_paper=sectors_in,
        sectors_newer=sectors_newer,
        sectors_earlier=sectors_earlier,
        n_sectors_newer=len(sectors_newer),
        n_sectors_added=len(sectors_newer) + len(sectors_earlier),
        transits_then=n_transits_then,
        transits_now=n_transits_now,
        snr_measured=meas_snr,
        snr_formal=formal_snr,
        radius_ratio=k_val,
        impact_parameter=b_val,
        ingress_share=ing_share,
        star_radius=star_radius,
        transit_length_rule=transit_length_rule,
        odd_even_rule=odd_even_rule,
        second_eclipse_rule=second_eclipse_rule,
        pixels_rule=pixels_rule,
        public_fpp=t3.get("public"),
        gaia_fpp=t3.get("gaia"),
        full_fpp=t3.get("full"),
        with_factor_fpp=t3.get("with_factor"),
        factor=factor,
        orbits_only=bool(t3.get("orbits_only")),
        has_gaia_limits=has_gaia_limits,
        gaia_drops_below=gaia_drops_below,
        neighbours_excluded=int(round(n_excl)) if n_excl is not None else 0,
        neighbours_open=int(round(n_open)) if n_open is not None else 0,
        neighbours_all_excluded=bool(n_excl) and n_open == 0 and verdict.number(planet, "neighbours_not_testable") == 0,
        source_target=src_target,
        without_pixels_fpp=pix_fpp_off,
        without_pixels_nfpp=pix_nfpp_off,
        without_pixels_changes=pix_changes,
        sharp_images=n_images,
        kepler_dr25=k_dr25,
        kepler_noise=k_noise,
    )


def _head_ref(entry: dict) -> str:
    """Clean first-mention citation without duplicating the year or nesting parentheses."""
    paper = entry.get("paper") or ""
    cite = entry.get("cite") or paper
    date_h = entry.get("date_human") or entry.get("date") or ""
    light = entry.get("light") or ""
    # Extract author prefix before the trailing year token (e.g. 'Giacalone et al.')
    m = re.match(r"^(.*?)\s+(\d{4}[a-z]?)$", paper.strip())
    if m:
        authors, yr_tag = m[1], m[2]
        # Keep letter suffix (e.g. 2018a/2018b) when present; otherwise use date_human (e.g. January 2021)
        when = yr_tag if re.search(r"[a-z]$", yr_tag) else (date_h or yr_tag)
        bits = ", ".join(x for x in (when, light) if x)
        return f"{authors} ({bits})" if bits else cite
    when_bits = ", ".join(x for x in (date_h, light) if x)
    return f"{cite} ({when_bits})" if when_bits else cite


def _format_val_clause(entry: dict) -> str:
    """Plain-words summary of paper value(s) and limit(s) for README/RULES."""
    vals = entry.get("values") or {}
    lims = entry.get("limits") or {}
    bits = []
    has_fpp_above = bool(entry.get("above_fpp"))
    for col, pair in vals.items():
        v, lt = pair[0], pair[1]
        lim = lims.get(col)
        v_s = f"{'<' if lt else ''}{_fmt_num(v)}"
        if col in ("EScore", "Score2"):
            bits.append(f"an ExoMiner score of {v_s} (below the {lim:g} limit)")
        elif col == "NFPP":
            if entry.get("above_nfpp"):
                if has_fpp_above:
                    bits.append(f"a nearby one of {v_s} (limit {lim:g})")
                else:
                    bits.append(f"a nearby false-positive probability of {v_s} (limit {lim:g})")
        else:
            if has_fpp_above or not entry.get("above_nfpp"):
                bits.append(f"a false-positive probability of {v_s} (limit {lim:g})")
    return " and ".join(bits)


def _noise_sentence(kn: dict | None) -> tuple[str, str]:
    """Return (plain_sentence, compact_rules_phrase) for Kepler instrumental noise."""
    if not kn:
        return "My Kepler instrumental-noise test was not run.", "not computed"
    if kn.get("prob") is None:
        dom = kn.get("domain")
        if dom == "outside_high_mes":
            mes = kn.get("dr25_mes")
            if mes is not None:
                return (
                    f"This signal lies above the Kepler instrumental-noise region (signal strength {mes:.1f}, limit 15).",
                    f"outside the noise region (Kepler signal strength {mes:.1f}, at least 15)",
                )
            return "This signal lies above the Kepler instrumental-noise region.", "outside the noise region (high signal strength)"
        if dom == "outside_many_transits":
            nt = kn.get("dr25_ntran")
            if nt is not None:
                return (
                    f"This signal lies outside the Kepler instrumental-noise region ({int(round(nt))} transits, at least 100).",
                    f"outside the noise region ({int(round(nt))} transits, at least 100)",
                )
        if dom == "outside_short_period" or (kn.get("period_d") is not None and kn["period_d"] <= kepler_noise.MIN_PERIOD):
            per = kn.get("period_d")
            if per is not None:
                return (
                    f"This signal lies outside the Kepler instrumental-noise region (period {per:.2f} days, at most 12 days).",
                    f"outside the noise region (period {per:.2f} days, at most 12 days)",
                )
        if kn.get("ok") is True:
            return "This signal lies outside the Kepler instrumental-noise region.", "outside the noise region"
        return "My Kepler instrumental-noise test could not be decided.", "not decided"
    p = kn["prob"]
    if kn.get("ok") is False:
        phrase = f"{_fmt_prob_plain(p)} (above the 1 percent limit)"
    else:
        phrase = f"{_fmt_prob_plain(p)} (limit 1 percent)"
    return f"My Kepler instrumental-noise test gives {phrase}.", phrase


def _fmt_radius(val: float, err_plus: float | None, err_minus: float | None) -> str:
    """Format a stellar radius cleanly for prose without clutter."""
    v = f"{val:.2f}" if val < 10 else f"{val:.1f}"
    if err_plus is not None and err_minus is not None:
        if abs(err_plus - err_minus) <= 0.005:
            return f"{v} ± {err_plus:.2f}" if val >= 0.5 else f"{val:.3f} ± {err_plus:.3f}"
        if val < 0.5:
            return f"{val:.3f} (+{err_plus:.3f}/-{err_minus:.3f})"
        return f"{v} (+{err_plus:.2f}/-{err_minus:.2f})"
    return v


def _explain_by_parts(pname: str, head_ref: str, val_clause: str, entry: dict, add: dict) -> tuple[str, str, list[str]] | None:
    """General part-based explanation for any doubting paper whose table breaks FPP into parts.

    Handles both posterior-probability tables (Morton et al. 2016 table6) and unnormalised-likelihood
    tables (Crossfield et al. 2016 table9, Livingston et al. 2018a vespa).
    Never invents a reason: if our record does not answer the dominant (or a large secondary) part,
    states what is missing/failing and returns status='unexplained'.
    """
    bd = entry.get("breakdown")
    if not isinstance(bd, dict):
        return None
    kind = bd.get("kind")
    if kind not in ("probability", "unnormalised_likelihood"):
        return None

    parts = {
        "boxy": float(bd.get("boxy") or 0.0),
        "long": float(bd.get("long") or 0.0),
        "eb_heb": float(bd.get("eb_heb") or 0.0),
        "beb": float(bd.get("beb_total") or 0.0),
    }
    total = sum(parts.values())
    if total <= 0:
        return None

    dom = max(parts, key=parts.get)
    dom_val = parts[dom]
    dom_share = dom_val / total
    if dom_share < 0.5:
        return None

    tr_now = add.get("transits_now")
    pub_fpp = add.get("public_fpp")
    gaia_fpp = add.get("gaia_fpp")
    full_fpp = add.get("full_fpp")
    factor = add.get("factor")
    wf_fpp = add.get("with_factor_fpp")
    my_fpp = wf_fpp if (factor and wf_fpp is not None) else full_fpp
    my_fpp_s = _fmt_prob_plain(my_fpp) if my_fpp is not None else "below 1.5 percent"

    s1 = f"{head_ref} gave {pname} {val_clause} from the same {tr_now} transits."

    # Helper checks for each part type
    def _beb_answer() -> tuple[bool, str, str]:
        """Check whether our pixels + excluded neighbours (+ odd/even for x2) answer BEB."""
        pix = add.get("pixels_rule") or {}
        src = add.get("source_target")
        n_excl = add.get("neighbours_excluded") or 0
        n_open = add.get("neighbours_open") or 0
        oe = add.get("odd_even_rule") or {}
        has_x2 = float(bd.get("beb2") or 0.0) > 0.0
        pix_ok = bool(pix.get("ok")) and (bool(pix.get("on_target")) or (src is not None and src >= 0.99)) and n_open == 0
        oe_ok = (not has_x2) or bool(oe.get("ok"))
        if not (pix_ok and oe_ok):
            why_gap = "my pixel test does not place the dip on the target without doubt" if not pix_ok else "my odd and even depth test does not hold"
            return False, why_gap, why_gap
        src_s = f"{src:.4g}" if src is not None else "on target"
        nb_w = "neighbour" if n_excl == 1 else "neighbours"
        if has_x2 and oe.get("sigma") is not None:
            sent = f"My pixel test places the dip on target (share {src_s}, {n_excl} {nb_w} excluded), and odd and even depths agree ({oe['sigma']:.1f} sigma)."
            rule = f"on-target pixels (share {src_s}, {n_excl} {nb_w} excluded) and odd-even depths ({oe['sigma']:.1f} sigma)"
        else:
            sent = f"My pixel test places the dip on target (share {src_s}, {n_excl} {nb_w} excluded)."
            rule = f"on-target pixels (share {src_s}, {n_excl} {nb_w} excluded)"
        return True, sent, rule

    # ---- Part 1: boxy (artificial steep-sides test)
    if dom == "boxy":
        eb_all = float(bd.get("eb_all") or 0.0)
        eb_all_s = "0" if eb_all == 0 else _fmt_num(eb_all)
        k_val = add.get("radius_ratio")
        b_val = add.get("impact_parameter")
        ing = add.get("ingress_share")
        snr = add.get("snr_measured") or add.get("snr_formal")
        kn = add.get("kepler_noise")
        noise_ok = True if entry.get("mission") != "Kepler" else bool(kn and kn.get("ok") is True)
        geom_ok = k_val is not None and b_val is not None and ing is not None and ing < 0.15
        snr_ok = snr is not None and snr >= 7.0

        s2 = (
            f"Most of their number ({_fmt_num(dom_val)}) is their boxy part, an artificial test for dips "
            "with steeper sides than their simulated planets have, not an eclipsing binary."
        )
        s3 = f"All their eclipsing-binary parts sum to {eb_all_s}."
        if not (geom_ok and snr_ok and noise_ok):
            gap = (
                "my transit geometry does not show a short ingress" if not geom_ok
                else ("my signal-to-noise ratio is below 7" if not snr_ok else "my Kepler instrumental-noise rule does not pass")
            )
            s4 = f"However, {gap}, so this record does not answer their number (my probability is {my_fpp_s})."
            reason = f"same {tr_now} transits; boxy part {_fmt_num(dom_val)} (EB sum {eb_all_s}), but {gap}"
            return "unexplained", reason, [s1, s2, s3, s4]

        ing_pct = f"{100 * ing:.2g} percent"
        s4 = (
            f"My radius ratio ({k_val:.3g}) and impact parameter ({b_val:.2g}) make ingress {ing_pct} "
            "of the transit, as a small planet near the middle of the star does."
        )
        if entry.get("mission") == "Kepler":
            _, n_rule = _noise_sentence(kn)
            if kn and kn.get("domain") == "outside_high_mes" and kn.get("dr25_mes") is not None:
                n_bit = f"above the Kepler instrumental-noise region (signal strength {kn['dr25_mes']:.1f}, limit 15)"
            elif kn and kn.get("domain") == "outside_short_period" and kn.get("period_d") is not None:
                n_bit = f"outside the Kepler instrumental-noise region (period {kn['period_d']:.2f} days)"
            elif kn and kn.get("prob") is not None:
                n_bit = f"Kepler instrumental-noise chance {_fmt_prob_plain(kn['prob'])}"
            else:
                n_bit = "outside the Kepler instrumental-noise region"
            s5 = f"The signal is {snr:.1f} times the noise, {n_bit}; my probability ({my_fpp_s}) still differs from theirs."
            reason = (
                f"same {tr_now} transits; boxy part {_fmt_num(dom_val)} (artificial steep-sides test, EB parts sum to {eb_all_s}); "
                f"radius ratio {k_val:.3g} and impact parameter {b_val:.2g} put ingress at {ing_pct}; "
                f"signal {snr:.1f} times noise, noise test {n_rule}; my FPP {my_fpp_s} still differs"
            )
        else:
            s5 = f"The signal is {snr:.1f} times the noise; my probability ({my_fpp_s}) still differs from theirs."
            reason = (
                f"same {tr_now} transits; boxy part {_fmt_num(dom_val)} (artificial steep-sides test, EB parts sum to {eb_all_s}); "
                f"radius ratio {k_val:.3g} and impact parameter {b_val:.2g} put ingress at {ing_pct}; "
                f"signal {snr:.1f} times noise; my FPP {my_fpp_s} still differs"
            )
        return "explained", reason, [s1, s2, s3, s4, s5]

    # ---- Part 2: long (artificial long-duration test)
    if dom == "long":
        sr_mine = add.get("star_radius")
        sr_theirs = entry.get("paper_star")
        len_rule = add.get("transit_length_rule") or {}
        differs, _, _ = _star_radius_differs(sr_mine, sr_theirs)
        larger_star = bool(sr_mine and sr_theirs and differs and sr_mine["value"] > sr_theirs["radius"])
        len_ok = bool(len_rule.get("ok"))

        s2 = (
            f"Their main part ({_fmt_num(dom_val)}, long) is an artificial test for "
            "transits longer than their simulated planets have around that star."
        )
        if not (larger_star and len_ok):
            gap = (
                "my Gaia star radius is not larger than theirs beyond the errors" if not larger_star
                else 'my rule "the length of the transit fits this star" does not hold'
            )
            s3 = f"However, {gap}, so this record does not answer their number (my probability is {my_fpp_s})."
            reason = f"same {tr_now} transits; long part {_fmt_num(dom_val)}, but {gap}"
            return "unexplained", reason, [s1, s2, s3]

        rt_s = _fmt_radius(sr_theirs["radius"], sr_theirs.get("err_plus"), sr_theirs.get("err_minus"))
        rm_s = _fmt_radius(sr_mine["value"], sr_mine.get("err_plus"), sr_mine.get("err_minus"))
        s3 = (
            f"They used {rt_s} solar radii; Gaia gives me {rm_s}, "
            'and my rule "the length of the transit fits this star" holds.'
        )

        # Check any secondary probability part that is also >= verdict.FPP (e.g. BEB=0.069 on KOI-4647.01)
        sec_beb = parts["beb"] if (kind == "probability" and parts["beb"] >= verdict.FPP) else 0.0
        if sec_beb > 0:
            beb_ok, _, beb_rule = _beb_answer()
            if not beb_ok:
                s4 = f"Their background eclipsing-binary part ({_fmt_num(sec_beb)}) is not answered here, while my probability is {my_fpp_s}."
                reason = f"same {tr_now} transits; long part answered by Gaia star radius ({rm_s} vs {rt_s}), but secondary BEB {_fmt_num(sec_beb)} unanswered"
                return "unexplained", reason, [s1, s2, s3, s4]
            src = add.get("source_target")
            src_s = f"{src:.4g}" if src is not None else "on target"
            n_excl = add.get("neighbours_excluded") or 0
            nb_w = "neighbour" if n_excl == 1 else "neighbours"
            oe = add.get("odd_even_rule") or {}
            oe_bit = f" and odd-even dips ({oe['sigma']:.1f} sigma)" if (float(bd.get("beb2") or 0.0) > 0 and oe.get("sigma") is not None) else ""
            s4 = (
                f"On-target pixels ({src_s}, {n_excl} {nb_w} excluded){oe_bit} answer their background "
                f"eclipsing-binary part ({_fmt_num(sec_beb)}); my {my_fpp_s} still differs."
            )
            reason = (
                f"same {tr_now} transits; long part {_fmt_num(dom_val)} answered by Gaia star radius {rm_s} vs their {rt_s} solar radii "
                f"and transit-length rule holds; secondary BEB {_fmt_num(sec_beb)} answered by {beb_rule}; my FPP {my_fpp_s} still differs"
            )
            return "explained", reason, [s1, s2, s3, s4]

        s4 = f"My false-positive probability is {my_fpp_s}, which still differs from theirs."
        reason = (
            f"same {tr_now} transits; long part {_fmt_num(dom_val)} answered by Gaia star radius {rm_s} vs their {rt_s} solar radii "
            f"and transit-length rule holds; my FPP {my_fpp_s} still differs"
        )
        return "explained", reason, [s1, s2, s3, s4]

    # ---- Part 3: EB / HEB (and x2)
    if dom == "eb_heb":
        sr_mine = add.get("star_radius")
        sr_theirs = entry.get("paper_star")
        r_differs, _, _ = _star_radius_differs(sr_mine, sr_theirs)
        oe = add.get("odd_even_rule") or {}
        sec = add.get("second_eclipse_rule") or {}
        oe_ok = bool(oe.get("ok"))
        sec_ok = bool(sec.get("ok"))
        odds_ok = (
            (pub_fpp is not None and pub_fpp < verdict.FPP and (gaia_fpp is None or gaia_fpp < verdict.FPP))
            or bool(add.get("gaia_drops_below"))
        )

        if kind == "probability":
            fpp_bd = bd.get("fpp")
            if fpp_bd is not None and dom_val > fpp_bd:
                s2 = f"All of their number (parts summing to {_fmt_num(dom_val)}) is an eclipsing binary on or bound to the target star."
            else:
                s2 = f"Most of their number ({_fmt_num(dom_val)}) is an eclipsing binary on or bound to the target star."
            part_r = f"EB/HEB part {_fmt_num(dom_val)}"
        else:
            pct = 100.0 * dom_share
            s2 = f"In their unnormalised likelihood table, {pct:.2g} percent of false-positive likelihood is an eclipsing binary on this star."
            part_r = f"unnormalised EB/HEB likelihood {pct:.2g}%"

        if not (oe_ok and sec_ok and odds_ok):
            gap = (
                "my odd-even or second-eclipse check does not hold" if not (oe_ok and sec_ok)
                else "my public TRICERATOPS odds do not fall below 0.015"
            )
            s3 = f"However, {gap}, so this record does not answer their number (my probability is {my_fpp_s})."
            reason = f"same {tr_now} transits; {part_r}, but {gap}"
            return "unexplained", reason, [s1, s2, s3]

        sents = [s1, s2]
        r_bits = [f"same {tr_now} transits", part_r]
        if r_differs and sr_mine and sr_theirs:
            rt_s = _fmt_radius(sr_theirs["radius"], sr_theirs.get("err_plus"), sr_theirs.get("err_minus"))
            rm_s = _fmt_radius(sr_mine["value"], sr_mine.get("err_plus"), sr_mine.get("err_minus"))
            sents.append(f"They used a star radius of {rt_s} solar radii, whereas Gaia gives me {rm_s} solar radii (more than the two errors apart).")
            r_bits.append(f"Gaia star radius {rm_s} vs their {rt_s} solar radii")

        oe_s = f"{oe['sigma']:.1f} sigma" if oe.get("sigma") is not None else "hold"
        if sec.get("p_pct") is not None:
            sents.append(f"Odd and even depths agree ({oe_s}), and noise gives as strong a second dip in {sec['p_pct']:.1f} percent of searches.")
            r_bits.append(f"odd/even {oe_s}, no second eclipse (noise {sec['p_pct']:.1f}%)")
        else:
            sents.append(f"Odd and even depths agree ({oe_s}), and no second eclipse appears.")
            r_bits.append(f"odd/even {oe_s}, no second eclipse")

        if pub_fpp is not None and gaia_fpp is not None:
            sents.append(
                f"Public TRICERATOPS alone gives {_fmt_prob_plain(pub_fpp)}, and with Gaia companion limits {_fmt_prob_plain(gaia_fpp)}, still different from their number."
            )
            r_bits.append(f"public TRICERATOPS {_fmt_num(pub_fpp)}, with Gaia {_fmt_num(gaia_fpp)}; my FPP {my_fpp_s} still differs")
        elif pub_fpp is not None:
            sents.append(f"Public TRICERATOPS alone gives {_fmt_prob_plain(pub_fpp)}, still different from their number.")
            r_bits.append(f"public TRICERATOPS {_fmt_num(pub_fpp)}; my FPP {my_fpp_s} still differs")
        else:
            sents.append(f"My false-positive probability is {my_fpp_s}, which still differs from theirs.")
            r_bits.append(f"my FPP {my_fpp_s} still differs")
        return "explained", "; ".join(r_bits), sents

    # ---- Part 4: BEB (and x2)
    if dom == "beb":
        beb2 = float(bd.get("beb2") or 0.0)
        has_x2 = beb2 > 0.0
        if kind == "probability":
            x2_bit = f", including {_fmt_num(beb2)} at double period" if has_x2 else ""
            s2 = f"Most of their number ({_fmt_num(dom_val)}{x2_bit}) is a background eclipsing binary."
            part_r = f"BEB part {_fmt_num(dom_val)}{x2_bit}"
        else:
            pct = 100.0 * dom_share
            pct_s = f"{pct:.1f}" if pct >= 99.0 and pct < 99.95 else f"{pct:.0f}"
            if has_x2:
                x2_pct = 100.0 * beb2 / total
                s2 = (
                    f"In their unnormalised likelihood table, {pct_s} percent of false-positive likelihood "
                    f"is a background eclipsing binary ({x2_pct:.0f} percent at double period)."
                )
                part_r = f"unnormalised BEB likelihood {pct_s}% ({x2_pct:.0f}% at double period)"
            else:
                s2 = f"In their unnormalised likelihood table, {pct_s} percent of false-positive likelihood is a background eclipsing binary."
                part_r = f"unnormalised BEB likelihood {pct_s}%"

        beb_ok, s3, beb_rule = _beb_answer()
        if not beb_ok:
            s_gap = f"However, {s3}, so this record does not answer their number (my probability is {my_fpp_s})."
            return "unexplained", f"same {tr_now} transits; {part_r}, but {beb_rule}", [s1, s2, s_gap]

        sents = [s1, s2, s3]
        r_bits = [f"same {tr_now} transits", part_r, beb_rule]

        if add.get("without_pixels_changes") is True and add.get("without_pixels_fpp") is not None and add["without_pixels_fpp"] >= verdict.FPP:
            sents.append(
                f"Without pixel images my probability rises to {_fmt_prob_plain(add['without_pixels_fpp'])} "
                f"(full value {my_fpp_s}), though my number still differs from theirs."
            )
            r_bits.append(f"without pixels FPP rises to {_fmt_num(add['without_pixels_fpp'])}; my FPP {my_fpp_s} still differs")
        elif add.get("gaia_drops_below") and pub_fpp is not None and full_fpp is not None:
            if add.get("orbits_only"):
                sents.append(
                    f"Public TRICERATOPS alone gives {_fmt_num(pub_fpp)}; Gaia companion limits and Gaia epoch "
                    f"positions bring my probability to {_fmt_num(full_fpp)}, still different from theirs."
                )
                r_bits.append(f"public TRICERATOPS {_fmt_num(pub_fpp)}, Gaia limits and epoch positions bring FPP to {_fmt_num(full_fpp)}")
            else:
                sents.append(
                    f"Public TRICERATOPS alone gives {_fmt_num(pub_fpp)}; Gaia companion limits bring "
                    f"my probability to {_fmt_num(full_fpp)}, still different from theirs."
                )
                r_bits.append(f"public TRICERATOPS {_fmt_num(pub_fpp)}, Gaia limits bring FPP to {_fmt_num(full_fpp)}")
        else:
            sents.append(f"My false-positive probability is {my_fpp_s}, which still differs from theirs.")
            r_bits.append(f"my FPP {my_fpp_s} still differs")
        return "explained", "; ".join(r_bits), sents

    return None


def _classify_and_explain(pname: str, entry: dict, add: dict) -> tuple[str, str, list[str]]:
    """Return (status, rules_reason, page_sentences) strictly from verified facts in `entry` and `add`.

    status in {'explained', 'open_test', 'unexplained'}.
    Never invents a reason when the record does not prove one.
    First-person singular ('I', 'my'), short sentences (<= 30 words), plain English.
    """
    head_ref = _head_ref(entry)
    val_clause = _format_val_clause(entry)

    n_newer = len(add.get("sectors_newer") or ())
    n_earlier = len(add.get("sectors_earlier") or ())
    n_extra = n_newer + n_earlier
    tr_then = add.get("transits_then")
    tr_now = add.get("transits_now")
    snr_then = entry.get("paper_snr")
    snr_meas = add.get("snr_measured")
    snr_form = add.get("snr_formal")
    n_excl = add.get("neighbours_excluded") or 0
    factor = add.get("factor")
    pub_fpp = add.get("public_fpp")
    full_fpp = add.get("full_fpp")
    wf_fpp = add.get("with_factor_fpp")
    my_fpp = wf_fpp if (factor and wf_fpp is not None) else full_fpp

    # 1. Kepler ExoMiner (Valizadegan et al. 2023): NO newer light; uniform Exam-5 sentence
    if entry["table"].startswith("J/AJ/166/28/"):
        dr25 = add.get("kepler_dr25") or {}
        disp = (dr25.get("disposition") or dr25.get("pdisposition") or "candidate").lower()
        kscore = dr25.get("score")
        kscore_s = f" (score {kscore:.3f})" if kscore is not None else ""
        n_sent, n_txt = _noise_sentence(add.get("kepler_noise"))

        s1 = f"{head_ref} gave {pname} {val_clause}, using the same Kepler light."
        s2 = f"A classifier score is not a false-positive probability, and Kepler final vetting lists it as a {disp}{kscore_s}."
        s3 = n_sent
        s4 = "My test on false positives with such scores is still open."
        reason = (
            f"same Kepler light ({tr_now} transits); classifier score is not an FPP; "
            f"Kepler final vetting {disp}{kscore_s}; noise test {n_txt}; "
            "my test on false positives with such scores is still open"
        )
        return "open_test", reason, [s1, s2, s3, s4]

    # 2. TESS ExoMiner++ (Valizadegan et al. 2025): classifier score + newer sectors/transits/SNR when true
    if entry["table"].startswith("J/AJ/170/287/"):
        s1 = f"{head_ref} gave {pname} {val_clause}."
        s2 = "A classifier score is not a false-positive probability."
        has_newer = n_newer > 0
        more_tr = tr_then is not None and tr_now is not None and tr_now > tr_then
        snr_now = snr_meas if (snr_meas is not None and (snr_then is None or snr_meas > snr_then)) else snr_form
        stronger = snr_then is not None and snr_now is not None and snr_now > snr_then
        if has_newer and more_tr:
            if n_earlier > 0:
                sec_part = f"{n_extra} added TESS sectors"
                det = [f"{n_newer} newer", f"{tr_then} to {tr_now} transits"]
            else:
                sec_w = "sector" if n_newer == 1 else "sectors"
                sec_part = f"{n_newer} newer TESS {sec_w}"
                det = [f"{tr_then} to {tr_now} transits"]
            if stronger:
                det.append(f"signal-to-noise ratio {snr_then:.1f} to {snr_now:.1f}")
            extras = []
            if n_excl > 0:
                extras.append(f"pixel images excluding {n_excl} {'neighbour' if n_excl == 1 else 'neighbours'}")
            else:
                extras.append("pixel images")
            extras.append("Gaia companion limits")
            if factor:
                extras.append(f"the multi-planet factor of {factor:g}")
            s3 = f"I also use {sec_part} ({', '.join(det)}), {', '.join(extras[:-1])}, and {extras[-1]}."
            reason = (
                f"classifier score is not an FPP; I also use {sec_part} ({', '.join(det)}), "
                + ", ".join(extras)
            )
            return "explained", reason, [s1, s2, s3]
        s3 = "I have no newer light, and my test on false positives with such scores is still open."
        return "open_test", "classifier score is not an FPP; no newer light; open test", [s1, s2, s3]

    # 3. TESS Giacalone et al. 2021 (or Kunimoto 2025): TRICERATOPS with newer sectors + more transits + stronger signal + Gaia/pixels
    if entry["table"].startswith("J/AJ/161/24/"):
        has_newer = n_newer > 0
        more_tr = tr_then is not None and tr_now is not None and tr_now > tr_then
        snr_now = snr_meas if (snr_meas is not None and (snr_then is None or snr_meas > snr_then)) else snr_form
        stronger = snr_then is not None and snr_now is not None and snr_now > snr_then
        if has_newer and more_tr:
            s1 = f"{head_ref} gave {pname} {val_clause}."
            sec_w = "sector" if n_newer == 1 else "sectors"
            det = [f"{tr_then} to {tr_now} transits"]
            if stronger:
                det.append(f"signal-to-noise ratio {snr_then:.1f} to {snr_now:.1f}")
            adds = []
            if n_excl > 0:
                adds.append(f"pixel images excluding {n_excl} {'neighbour' if n_excl == 1 else 'neighbours'}")
            else:
                adds.append("pixel images")
            adds.append("Gaia companion limits")
            if factor and (full_fpp is not None and full_fpp >= verdict.FPP):
                adds.append(f"the multi-planet factor of {factor:g}")
            s2 = f"I use {n_newer} newer TESS {sec_w} ({', '.join(det)}), {', '.join(adds[:-1])}, and {adds[-1]}."
            reason = (
                f"I use {n_newer} newer TESS {sec_w} ({', '.join(det)}), "
                + ", ".join(adds)
            )
            return "explained", reason, [s1, s2]

    # 4. General part-based explanation for EVERY paper whose table splits FPP into parts
    #    (Morton et al. 2016 table6, Crossfield et al. 2016 table9, Livingston et al. 2018a vespa, etc.)
    by_parts = _explain_by_parts(pname, head_ref, val_clause, entry, add)
    if by_parts is not None:
        return by_parts

    # 5. K2 / Kepler VESPA without breakdown parts, with proven Gaia drop below 0.015
    if add.get("gaia_drops_below") and pub_fpp is not None and full_fpp is not None:
        s1 = f"{head_ref} gave {pname} {val_clause} from the same {tr_now} transits."
        if add.get("orbits_only"):
            s2 = (
                f"My public model alone also exceeds 0.015 ({_fmt_num(pub_fpp)}); "
                f"Gaia companion limits and Gaia epoch positions bring it to {_fmt_num(full_fpp)}."
            )
            reason = (
                f"same {tr_now} transits; public TRICERATOPS alone is {_fmt_num(pub_fpp)} (above 0.015), "
                f"and Gaia companion limits with Gaia epoch positions bring it to {_fmt_num(full_fpp)}"
            )
        else:
            s2 = (
                f"My public model alone also exceeds 0.015 ({_fmt_num(pub_fpp)}); "
                f"Gaia companion limits bring it to {_fmt_num(full_fpp)}."
            )
            reason = (
                f"same {tr_now} transits; public TRICERATOPS alone is {_fmt_num(pub_fpp)} (above 0.015), "
                f"and Gaia companion limits bring it to {_fmt_num(full_fpp)}"
            )
        return "explained", reason, [s1, s2]

    # 6. Odds by TRICERATOPS whose nearby part (NFPP) is what my pixel test rules out. FPP is 1-(TP+PTP+DTP) and NFPP the sum of all
    #    scenarios of nearby stars (Giacalone et al. 2021, equations 4 and 5), so FPP holds NFPP. With the pixels the reliability is
    #    (1-FPP)/(1-NFPP) where the target alone is left (Kunimoto et al. 2025, section 7.2, equation 17 with APP0 = 1 and APPi = 0);
    #    1 minus that is (FPP-NFPP)/(1-NFPP). Explained only when it is below the limit and every neighbour is excluded.
    by_kind = {kind: entry["values"][col] for col, kind, _ in verdict.REFEREED_ODDS[entry["table"]][2] if col in entry["values"]}
    (their_fpp, _), (near, near_limit) = by_kind.get("fpp", (None, False)), by_kind.get("nfpp", (None, False))
    if (entry["method"] == "triceratops" and entry.get("above_nfpp") and their_fpp is not None and not near_limit and near < 1
            and add.get("neighbours_all_excluded") and all((add.get("pixels_rule") or {}).get(x) for x in ("ok", "on_target", "neighbours_ok"))):
        rest = max(their_fpp-near, 0)/(1-near)
        if rest < verdict.FPP:
            s1 = f"{head_ref} gave {pname} {val_clause}."
            s2 = f"Nearby stars make up {_fmt_prob_plain(near)} in it, and without them {_fmt_prob_plain(rest)} is left."
            s3 = f"My pixel test rules out all {n_excl} catalogued neighbours within 65 arcseconds." if n_excl > 1 else "My pixel test rules out the one catalogued neighbour within 65 arcseconds."
            reason = (f"nearby stars carry {_fmt_num(near)} of their {_fmt_num(their_fpp)}, and {_fmt_num(rest)} is left without them; "
                      f"the pixel test excludes all {n_excl} neighbours")
            page = [s1, s2, s3]
            own = verdict._float((entry.get("row") or {}).get("FP-Rel"))    # their equation 17 with their own pixel test
            if own is not None and 1-own < verdict.FPP:
                page.append(f"With their own pixel test the same table gives a reliability of {_fmt_prob_plain(own)}.")
                reason += f"; with their own pixel test the same table gives a reliability of {_fmt_num(own)}"
            return "explained", reason, page

    # 7. Otherwise: NO proven causal explanation in the record -- NEVER invent one!
    s1 = f"{head_ref} gave {pname} {val_clause} from the same {tr_now} transits."
    my_s = _fmt_prob_plain(my_fpp) if my_fpp is not None else "below 1.5 percent"
    s2 = f"I have no newer light and no sharp images, and this record does not show why my false-positive probability is {my_s}."
    reason = (
        f"same {tr_now} transits, no newer light, and no sharp images; "
        "this record does not explain the difference from my odds (pending review)"
    )
    return "unexplained", reason, [s1, s2]


def build_signal_records(star_dir: Path | str, nn: str, *, lists_dir: Path | str | None = None,
                         koi25_path: Path | str | None = None, conn: sqlite3.Connection | None = None,
                         morton_stars_tex: Path | str | None = None,
                         by: str = "author", absent=None) -> tuple[list[dict], list[dict]]:
    """Build structured refereed_odds entries and odds_explained entries for one signal.

    Returns (refereed_entries, explanation_entries), all computed from disk tables + record.
    """
    star_dir = Path(star_dir)
    rec = star_dir / "record" if (star_dir / "record").is_dir() else star_dir
    who = verdict.read(rec / "identity.json") or {}
    pname = f"{who.get('name', star_dir.name)}.{str(nn).zfill(2)}"

    result = lookup_tables(star_dir, nn, lists_dir=lists_dir, conn=conn, morton_stars_tex=morton_stars_tex).require()
    if result.state == "NOTHING" and absent is not None:
        absent[str(nn).zfill(2)] = result.json()
    entries = result.value if result.state == "FOUND" else []
    ref_out: list[dict] = []
    exp_out: list[dict] = []
    for e in entries:
        add = _record_additions(star_dir, nn, e, koi25_path=koi25_path)
        full_e = dict(e, additions=add)
        ref_out.append(full_e)
        if e.get("above"):
            status, reason, page_sents = _classify_and_explain(pname, e, add)
            exp_out.append(dict(
                signal=str(nn).zfill(2),
                planet=pname,
                table=e["table"],
                paper=e["paper"],
                cite=e["cite"],
                date=e["date"],
                date_human=e["date_human"],
                light=e["light"],
                url=e["url"],
                values=e["values"],
                limits=e["limits"],
                status=status,
                by=by,
                reason=reason,
                page_sentences=page_sents,
            ))
    return ref_out, exp_out


def build_star_records(star_dir: Path | str, *, lists_dir: Path | str | None = None,
                       koi25_path: Path | str | None = None, conn: sqlite3.Connection | None = None,
                       morton_stars_tex: Path | str | None = None,
                       by: str = "author") -> tuple[dict | None, dict[str, dict]]:
    """Build record/refereed_odds.json and {nn: odds_explained_NN.json} for all signals of a star.

    Returns (refereed_doc, {nn: explained_doc}), including proof of absent entries.
    """
    star_dir = Path(star_dir)
    rec = star_dir / "record" if (star_dir / "record").is_dir() else star_dir
    vj = verdict.read(rec / "verdict.json") or {}
    sigs = sorted((vj.get("signals") or {}).keys())
    all_ref: list[dict] = []
    by_sig_exp: dict[str, dict] = {}
    absent = {}
    for nn in sigs:
        r_list, e_list = build_signal_records(
            star_dir, nn, lists_dir=lists_dir, koi25_path=koi25_path, conn=conn,
            morton_stars_tex=morton_stars_tex, by=by, absent=absent,
        )
        all_ref.extend(r_list)
        if e_list:
            by_sig_exp[nn] = dict(
                what_this_is="Refereed vetting or validation odds for this signal and the reason from this record why my result differs (or whether the difference remains open).",
                signal=nn,
                explanations=e_list,
            )
    if not sigs:
        raise ValueError(f"{rec}/verdict.json: missing signals")
    ref_doc = dict(
        what_this_is="Published false-positive probabilities or classifier scores from refereed vetting tables for signals of this star, with breakdown parts, source lines, and additions measured from this record.",
        entries=all_ref, absent=absent,
    )
    return ref_doc, by_sig_exp


def star_bullets(record: Path | str, numbers: list[str] | tuple[str, ...]) -> list[str]:
    """Render concise Markdown bullets for '## What others doubted, and what I found' on a star README."""
    rec = Path(record)
    bullets: list[str] = []
    for nn in sorted(numbers):
        for exp in verdict.explained_odds(rec, nn):
            sents = exp.get("page_sentences")
            if isinstance(sents, list) and sents:
                bullets.append("- " + " ".join(str(s).strip() for s in sents if str(s).strip()))
    return bullets


# ---------------------------------------------------------------- batch gate (Requirement 4)

# Petigura et al. 2022 (CKS X), table 1, column SB2. The paper's own note (arXiv:2201.10020): "1---No detection of SB2 with
# dmV <~ 5 mag and dRV >~ 12 km/s; 2---Teff < 3500 K, star unfit for ReaMatch; 3---vsini > 10 km/s, star unfit for ReaMatch;
# 4---Ambiguous detection; 5---Obvious detection."
SB2_TABLE, SB2_WORK = "J/AJ/163/179/table1", "Petigura et al. (2022)"
SB2_SEEN, SB2_NOT_SEEN = ("4", "5"), "1"
_SECOND_STAR_RE = re.compile(r"double[- ]lined|pair of stars|second star|binary|SB2", re.I)


def second_star_search(star_dir: Path | str, *, lists_dir: Path | str | None = None, viz_odds_db: Path | str | None = None) -> dict | None:
    """What the CKS search for a second set of lines says of this star: its code and the source line, or None."""
    named = re.match(r"KOI-0*(\d+)", Path(star_dir).name)
    db = find_sibling_viz_db("papers_vizier", lists_dir=lists_dir, viz_odds_db=viz_odds_db)
    if db is None or not named:
        return None
    koi = named[1]
    keys = [koi, f"KOI-{koi}", f"KOI {koi}", f"K{int(koi):05d}"]
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT DISTINCT r.place, r.head, r.text FROM name n JOIN row r ON r.id = n.row JOIN part p ON p.id = r.part "
            f"WHERE p.name = ? AND n.name IN ({','.join('?' * len(keys))})", [SB2_TABLE + ".tsv", *keys]).fetchall()
    finally:
        conn.close()
    for place, head, text in rows:
        data = _parse_row_tsv(head, text)
        if data.get("KOI") == koi:
            return dict(code=data.get("SB2") or "", table=SB2_TABLE, place=str(place or ""), source_line=str(text or ""))
    return None


def second_star_misread(star_dir: Path | str, found: dict | None) -> tuple[list[dict], str]:
    """(doubts that say this paper saw a second star although its code says it saw none, what is wrong or "")."""
    if not found:
        return [], ""
    doubts = (verdict.read(Path(star_dir) / "record/doubts.json") or {}).get("doubts") or []
    says = [d for d in doubts if (d.get("who") or {}).get("work") == SB2_WORK and _SECOND_STAR_RE.search(str(d.get("meaning") or ""))]
    if found["code"] == SB2_NOT_SEEN and says:
        return says, f"a doubt says that {SB2_WORK} saw a second star, but the code in the table is {SB2_NOT_SEEN}: no detection"
    if found["code"] in SB2_SEEN and not says:
        return [], f"{SB2_WORK} give code {found['code']} (a second star seen, or perhaps seen), and no doubt says so"
    return [], ""


def _paper_surname(paper: str) -> str:
    return re.split(r"[\s,]+", str(paper or "").strip())[0]


def check_batch_refereed_odds(repo: Path | str, stars: list[str] | tuple[str, ...] | None = None,
                              lists_dir: Path | str | None = None) -> list[str]:
    """Stop a batch if any star page or record says no refereed paper gives odds while
    local refereed tables on disk (or record/refereed_odds.json) have an above-limit entry.

    Returns a list of error strings (empty = pass).
    """
    repo = Path(repo)
    stars_root = repo / "stars"
    if not stars_root.is_dir():
        return []

    db = find_viz_odds_db(lists_dir)
    if db is None or not db.stat().st_size:
        return [answer.missing("viz_odds/index.sqlite", _odds_path(lists_dir)).value]
    conn = sqlite3.connect(db.absolute().as_uri()+"?mode=ro", uri=True)
    errs: list[str] = []
    try:
        target_dirs = (
            [stars_root / s for s in stars if (stars_root / s).is_dir()]
            if stars is not None
            else sorted(p for p in stars_root.iterdir() if p.is_dir() and not p.name.startswith("."))
        )
        for sdir in target_dirs:
            rec = sdir / "record"
            _, wrong = second_star_misread(sdir, second_star_search(sdir, lists_dir=lists_dir, viz_odds_db=db) if "KOI" in sdir.name else None)
            if wrong:
                errs.append(f"{sdir.name}: {wrong}")
            vj = verdict.read(rec / "verdict.json") or {}
            sigs = vj.get("signals") or {}
            if (sdir / "README.md").is_file():
                page_txt = (sdir / "README.md").read_text(encoding="utf-8", errors="replace")
                for nn, sv in sorted(sigs.items()):
                    if any(r.get("state") == verdict.NO for r in sv.get("rules") or ()) and re.search(rf"What I measure for [^:]*\.{nn}:.*All rules hold", page_txt):
                        errs.append(f"{sdir.name}.{nn}: a rule does not hold, but README.md says that all rules hold")
            rules_md = (sdir / "RULES.md").read_text(encoding="utf-8", errors="replace") if (sdir / "RULES.md").is_file() else ""
            readme_md = (sdir / "README.md").read_text(encoding="utf-8", errors="replace") if (sdir / "README.md").is_file() else ""
            for nn, sv in sorted(sigs.items()):
                # Gather above-limit refereed entries from disk tables (when present) + record/refereed_odds.json
                found: dict[str, dict] = {}
                result = lookup_tables(sdir, nn, conn=conn)
                if result.state == "UNKNOWN":
                    errs.append(f"{sdir.name}.{nn}: {result.value}")
                    continue
                if result.state == "FOUND":
                    for e in result.value:
                        if e.get("above"):
                            found[e["table"]] = e
                rec_ro = verdict.read(rec / "refereed_odds.json") or {}
                for e in rec_ro.get("entries") or ():
                    if str(e.get("signal") or "").zfill(2) == str(nn).zfill(2) and e.get("above"):
                        found.setdefault(e["table"], e)
                if not found:
                    continue

                rule_row = next(
                    (r for r in (sv.get("rules") or ()) if r.get("rule") == "others' refereed odds agree, or the difference is explained"),
                    None,
                )
                why = str((rule_row or {}).get("why") or "")
                papers = sorted({e["paper"] for e in found.values()})
                label = f"{sdir.name}.{nn}"

                if _NO_PAPER_RE.search(why):
                    errs.append(f"{label}: verdict.json says no refereed paper gives odds, but tables on disk have {', '.join(papers)}")
                    continue
                if rules_md and _NO_PAPER_RE.search(rules_md):
                    # Verify whether THIS signal's rule line says no refereed paper gives odds
                    sig_rule_pat = re.compile(r"others' refereed odds agree.*?(?:no refereed paper gives odds|no conflicting refereed odds)", re.I)
                    if sig_rule_pat.search(rules_md) and any(_paper_surname(p) not in why for p in papers):
                        errs.append(f"{label}: RULES.md says no refereed paper gives odds, but tables on disk have {', '.join(papers)}")
                        continue

                missing_rules = [p for p in papers if _paper_surname(p) not in why]
                if missing_rules:
                    errs.append(f"{label}: verdict.json omits refereed odds from {', '.join(missing_rules)}")
                if rules_md:
                    miss_rm = [p for p in papers if _paper_surname(p) not in rules_md]
                    if miss_rm:
                        errs.append(f"{label}: RULES.md omits refereed odds from {', '.join(miss_rm)}")
                if readme_md:
                    miss_p = [p for p in papers if _paper_surname(p) not in readme_md]
                    if miss_p:
                        errs.append(f"{label}: README.md omits refereed odds from {', '.join(miss_p)}")
    finally:
        if conn is not None:
            conn.close()
    return errs


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "pack":
        raise SystemExit("write pack INDEX.sqlite OUT.csv.gz")
    pack(*sys.argv[2:])
