"""The books: one book of every star we ever looked at, from candidate to validated. Nothing is done twice, and nothing is left out without a word.

  tools/ledger take [OPTIONS]            reads records, pool, bulk lines and registry (read-only) incrementally by mtime/size
  tools/ledger check [OPTIONS]           every gap by name, and exit code 1 if there is one (sums must close)
  tools/ledger star NAME                 one short page: who it is, each signal, its way through the stages, what stopped it, where the record lies
  tools/ledger list STATE [OPTIONS]      every signal in STATE [--rule X] [--factor F] [--stage S] [--waits Y] [--csv FILE]
  tools/ledger summary                   the funnel, one line per state and per stage
  tools/ledger again [OPTIONS]           signals to ask again (--rule X [--factor F] | --older-than C --step S | --waits Y), in tools/bulk CSV form
  tools/ledger search RECORD FILE        files a search result under its key, so that a later search never writes over it
  tools/ledger decide TIC PERIOD WORD [WHY]    what became of a find: planet, candidate, known, false alarm, weak
  tools/ledger times                     how long each step takes, and what models cost beside it
  tools/ledger spent WHAT STARS TOKENS [MINUTES] [NOTE]    writes down the work of a model, as an agent that takes a second look

The database is .local/ledger.db. `history` and `transition` can only grow: the database itself refuses to change or delete a line of them.
Folders whose name begins with `exam` (such as exam3) are never read into the book."""
import argparse
import collections
import csv
import datetime
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import beats
import own
import verdict

_COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$")


def _commit(v):
    """Git commit SHA (7-40 hex chars) or None — never a schema format number like '1'."""
    s = str(v or "").strip()
    return s if _COMMIT_RE.fullmatch(s) else None


def _pick_last_bulk(blines):
    """Latest authoritative bulk line: same law as experiments/bulk/full/progress.py — an earlier stage that PASSED never takes back a later non-ERROR stage."""
    rank = lambda x: BULK_STAGES.index(x["stage"]) if x.get("stage") in BULK_STAGES else -1
    best = None
    for x in blines:
        if best is None:
            best = x
            continue
        new = str(x.get("at") or "") >= str(best.get("at") or "")
        if new:
            if not (x.get("end") == "PASSED" and rank(best) > rank(x) and best.get("end") != "ERROR"):
                best = x
        elif best.get("end") == "PASSED" and rank(x) > rank(best) and x.get("end") != "ERROR":
            best = x
    return best

LOCAL = HERE.parents[1]/".local"
DB = LOCAL/"ledger.db"
WORDS = ("planet", "candidate", "known", "false alarm", "weak")
STATES = (
    "LISTED",
    "IN WORK",
    "WAITS",
    "CONTRADICTED",
    "STOPPED",
    "SETTLED ELSEWHERE",
    "PASSED STEP 1",
    "VALIDATED",
    "IN BATCH",
    "PUBLISHED CANDIDATE",
    "PUBLISHED PLANET",
    "WITHDRAWN",
)
STAGES = ("listed", "identity", "light", "star", "size", "period", "chance", "agreement", "measured", "gates", "odds", "earlier", "batch", "published")
BULK_STAGES = ("light", "star", "size", "period", "chance", "agreement", "measured", "gates", "odds", "earlier")
PIPE_STAGES = ("fetch", "prior", "star", "explain", "measure", "blind", "followup", "fpp", "verdict", "words", "short", "again")


class NoPlace(ValueError):
    """An accounting fault must not become a retryable science error."""


def next_place(row, key=None):
    """Route a bulk line or a keyed pipe step. Never infer publication from a pass."""
    stage, end = (key.split()[0], row.get("state")) if key else (row.get("stage"), row.get("end"))
    why = str(row.get("why") or "").strip()
    if not key and (not stage or end not in ("PUBLIC", "ERROR", "WAITS", "STOPPED", "PASSED")):
        raise NoPlace(f"{row.get('signal')}: unknown bulk result {end} {stage}")
    if end == "PUBLIC":
        return "public"
    if end in ("ERROR", "FAILED", "WAITS", "NOT DONE"):
        return "waits: " + (str(row.get("waits_for") or "").strip() or why or f"retry {stage}")
    if end in ("STOPPED", "UNSEEN", "NOT NEEDED"):
        rule = row.get("stop_rule") or ", ".join(row.get("rules") or ()) or why
        if not rule and end == "STOPPED" and stage in BULK_STAGES:
            rule = _classify_bulk_stop(row)[2]
            if rule == stage:
                return f"waits: missing stop rule for {stage}"
        if rule and str(rule).strip():
            return "stopped: " + str(rule).strip()
    if key and end == "DONE":
        if stage == "settle":
            return "measure"
        if stage == "measure" and not row.get("blind_required"):
            return "followup"
        if stage == "again":
            return "waits: publication review"
        if stage in PIPE_STAGES:
            return PIPE_STAGES[PIPE_STAGES.index(stage)+1]
        return f"waits: review unrecognised step {stage}"
    if not key and end == "PASSED" and stage in BULK_STAGES:
        return (BULK_STAGES+("batch",))[BULK_STAGES.index(stage)+1]
    raise NoPlace(f"{key or row.get('signal')}: no next place for {end} {stage}")


def routed(row, key=None):
    place = next_place(row, key)
    if "next" in row and row["next"] != place:
        raise NoPlace(f"{key or row.get('signal')}: inconsistent next, expected {place}")
    return dict(row, next=place)


FOUND_BY_EXPLAIN = "tools/explain, told nothing"
SAME_POOL = .005
SHAPE = 9    # one more whenever a table that is made from the records gets other columns
CLOSED_MARK_STATES = frozenset({"PUBLISHED PLANET", "PUBLISHED CANDIDATE", "VALIDATED", "IN BATCH", "SETTLED ELSEWHERE", "CONTRADICTED", "WITHDRAWN"})
DERIVED_TABLES = (
    "goal", "record", "step", "signal", "search", "peak", "run",
    "seen_source", "src_pool", "src_bulk", "src_registry", "src_record",
    "star", "alias", "candidate", "candidate_step", "candidate_stop", "pool_alias", "registry_link", "book_meta",
)
RULE_ALIASES = {
    "size": ("smaller than 8 earth radii", "size"),
    "radius": ("smaller than 8 earth radii",),
    "chance": ("chance is below 0.01", "chance"),
    "companion": ("sign of a companion",),
    "ruwe": ("sign of a companion",),
    "pixels": ("lost light comes from the star", "no neighbour can be the source"),
    "offset": ("lost light comes from the star",),
    "snr": ("times the noise",),
    "transits": ("three transits",),
    "odd": ("odd and even",),
    "eclipse": ("no second eclipse",),
    "fpp": ("chance of another cause",),
    "nfpp": ("known neighbours",),
    "density": ("length of the transit fits",),
}
WATCH_FILES = frozenset({
    "star.txt", "identity.json", "catalogues.json", "star.json", "signals.json",
    "own_signals.json", "data.json", "settle.json", "explanation.json",
    "followup.json", "prior.json", "verdict.json", "steps.json", "bulk.json", "log.txt",
})
AGAIN_CSV_KEYS = (
    "signal", "tic", "kic", "source", "period_days", "epoch_bjd", "hours",
    "depth_ppm", "radius_earth", "star_radius", "tess_mag",
    "stage", "state", "stop_rule", "stop_value", "stop_limit", "stop_room", "waits_for", "why",
    "family_mark", "family_status", "family_confirmed", "family_partners",
    "family_factor", "family_fpp_alone", "family_fpp_with", "family_partner_ready", "family_rule_version",
)

SCHEMA = """
create table if not exists goal(list text, tic text, star text, planet text default '', period real, status text, primary key(list, star, planet));
create table if not exists record(path text primary key, list text, star text, tic text, lights text, files integer, searchable text);
create table if not exists step(path text, step text, state text, digest text, at text, why text, due integer, primary key(path, step));
create table if not exists signal(path text, nn text, tic text, name text, period real, radius real, verdict text, fpp real, fpp_used real, listed_by text, nasa text, nasa_radius real, primary key(path, nn));
create table if not exists search(key text primary key, tic text, telescope text, lights text, known text, plan text, program text, version text, at text, from_days real, to_days real, light text, sectors integer, which_sectors text, lacking text, days real, span real, tried integer, taken_out integer, reach text, planted integer, came_back integer, holds integer, file text);
create table if not exists peak(key text, tic text, period real, epoch real, hours real, depth_ppm real, strength real, transits integer, holds integer, fails text);
create index if not exists peak_by_star on peak(tic);
create table if not exists find(tic text, period real, key text, sigma real, transits integer, ours text, nasa text, word text, why text, at text, primary key(tic, period));
create table if not exists run(path text, step text, nn text, at text, seconds real);
create index if not exists run_by_path on run(path);
create table if not exists effort(id integer primary key autoincrement, at text not null, what text not null, stars integer, tokens integer, minutes real, model text, note text);
create table if not exists old(source text, search text, version text, method text, tic text, light text, from_days real, to_days real, sectors text, which_sectors text, outcome text, best_period real, best_strength real, at text, looked integer);
create index if not exists old_by_star on old(tic);
create table if not exists old_peak(search text, tic text, period real, strength real, outcome text, reasons text);
create index if not exists old_peak_by_star on old_peak(tic);
create table if not exists loaded(file text primary key, sum text);
create table if not exists history(id integer primary key autoincrement, at text not null, what text not null, details text);
create trigger if not exists history_stays before update on history begin select raise(abort, 'the history only grows'); end;
create trigger if not exists history_is_kept before delete on history begin select raise(abort, 'the history only grows'); end;

create table if not exists transition(
    id integer primary key autoincrement,
    at text not null,
    signal_id text not null,
    old_state text,
    new_state text not null,
    stage text,
    why text,
    version text,
    source text
);
create index if not exists transition_by_signal on transition(signal_id);
create trigger if not exists transition_stays before update on transition begin select raise(abort, 'the history only grows'); end;
create trigger if not exists transition_is_kept before delete on transition begin select raise(abort, 'the history only grows'); end;

create table if not exists seen_source(
    path text not null,
    kind text not null,
    mtime_ns integer not null,
    size integer not null,
    fingerprint text,
    primary key(path, kind)
);
create table if not exists src_pool(
    signal_id text primary key,
    kind text not null,
    source_file text not null,
    row_json text not null
);
create table if not exists src_bulk(
    id integer primary key autoincrement,
    source_file text not null,
    seq integer not null,
    signal_id text not null,
    at text,
    end text,
    stage text,
    line_json text not null
);
create index if not exists src_bulk_by_file on src_bulk(source_file);
create index if not exists src_bulk_by_sig on src_bulk(signal_id);
create table if not exists src_registry(
    planet_id integer primary key,
    tic text,
    label text,
    period_d real,
    row_json text not null
);
create table if not exists src_record(
    path text primary key,
    folder_kind text not null,
    star_name text,
    tic text,
    data_json text not null
);

create table if not exists star(
    star_key text primary key,
    name text,
    tic text,
    kic text,
    epic text,
    gaia_dr3 text,
    gaia_dr4 text,
    names text,
    ra real,
    dec real,
    pmra real,
    pmdec real,
    tess_mag real,
    g_mag real,
    ks_mag real,
    teff real,
    radius real,
    mass real,
    density real,
    logg real,
    distance_pc real,
    extinction_v real,
    companion_state text,
    companion_why text,
    record_path text,
    record_paths text,
    source_lists text,
    updated_at text
);
create index if not exists star_by_tic on star(tic);
create index if not exists star_by_dr3 on star(gaia_dr3);
create index if not exists star_by_dr4 on star(gaia_dr4);

create table if not exists alias(
    norm text not null,
    raw text not null,
    kind text,
    star_key text not null,
    primary key(norm, star_key)
);
create index if not exists alias_by_star on alias(star_key);

create table if not exists candidate(
    signal_id text primary key,
    star_key text not null,
    tic text,
    kic text,
    nn text,
    names text,
    source text,
    pool_kind text,
    listed_period real,
    our_period real,
    epoch_bjd real,
    duration_hours real,
    depth_ppm real,
    radius_earth real,
    transits integer,
    light_kind text,
    light_curves integer,
    light_files text,
    light_sum text,
    stage text,
    state text not null,
    state_source text,
    waits_for text,
    stop_rule text,
    stop_value real,
    stop_limit real,
    stop_room real,
    stop_why text,
    failed_rules text,
    settled_kind text,
    settled_by text,
    fpp real,
    fpp_plain real,
    fpp_used real,
    fpp_upper_95 real,
    fpp_m1 real,
    fpp_m20 real,
    nfpp real,
    nfpp_plain real,
    verdict text,
    pixels_word text,
    earlier_work text,
    steps_json text,
    last_commit text,
    last_at text,
    bulk_end text,
    batch text,
    doi text,
    page text,
    record_path text,
    registry_note text,
    family_mark text,
    family_confirmed text,
    family_confirmed_factor real,
    family_factor real,
    family_fpp_with real,
    family_rule_version text,
    family_json text
);
create index if not exists candidate_by_star on candidate(star_key);
create index if not exists candidate_by_state on candidate(state);
create index if not exists candidate_by_stage on candidate(stage);
create index if not exists candidate_by_tic on candidate(tic);

create table if not exists candidate_step(
    signal_id text not null,
    step text not null,
    state text,
    commit_sha text,
    at text,
    seconds real,
    digest text,
    why text,
    primary key(signal_id, step)
);
create index if not exists cstep_by_step on candidate_step(step, commit_sha);

create table if not exists candidate_stop(
    signal_id text not null,
    idx integer not null,
    stage text,
    rule text not null,
    measured real,
    lim real,
    better text not null,
    room real,
    why text,
    primary key(signal_id, idx)
);
create index if not exists cstop_by_rule on candidate_stop(rule);

create table if not exists pool_alias(
    pool_signal_id text primary key,
    signal_id text not null,
    pool_kind text not null
);
create index if not exists palias_by_sig on pool_alias(signal_id);

create table if not exists registry_link(
    planet_id integer primary key,
    signal_id text not null
);
create index if not exists rlink_by_sig on registry_link(signal_id);

create table if not exists book_meta(key text primary key, value text);
"""


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def book(path=None, *, readonly=False):
    """Only take can migrate an existing book. Initialize new writer fixtures too."""
    path = Path(path or DB)
    if readonly:
        db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True, timeout=60)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=60)
    db.row_factory = sqlite3.Row
    version = db.execute("pragma user_version").fetchone()[0]
    if not readonly and not version and not db.execute("select 1 from sqlite_master").fetchone():
        db.executescript(f"begin;{SCHEMA}pragma user_version={SHAPE};commit;")
    elif version > SHAPE or (version < SHAPE and readonly):
        db.close()
        raise ValueError(f"book shape {version}, program {SHAPE}. Use a compatible ledger take")
    return db


def drop_derived(db):
    """DDL is transactional. executescript would commit the old book too early."""
    for table in DERIVED_TABLES:
        db.execute(f"drop table if exists {table}")
    sql = ""
    for line in SCHEMA.splitlines(keepends=True):
        sql += line
        if sqlite3.complete_statement(sql):
            db.execute(sql)
            sql = ""
    if sql.strip():
        raise ValueError("incomplete ledger schema")
    db.execute(f"pragma user_version={SHAPE}")


def told(db, what, **details):
    db.execute("insert into history(at, what, details) values(?,?,?)", (now(), what, json.dumps(details, sort_keys=True)))


def same(p, q, by=.003):
    """The same period, or a simple part or multiple of it."""
    return bool(p and q) and any(abs(p/q*k-1) < by for k in (1, 2, .5, 3, 1/3))


def same_period(p, q, by=SAME_POOL):
    """The same period (not a multiple), within relative tolerance `by`."""
    return bool(p and q) and abs(float(p)/float(q)-1) < by


def _num(x):
    if x is None or isinstance(x, bool):
        return None
    try:
        v = float(x)
        return v if v == v and abs(v) != float("inf") else None
    except (TypeError, ValueError):
        return None


def _int(x):
    v = _num(x)
    return int(round(v)) if v is not None else None


def _digits(x):
    s = re.sub(r"\D+", "", str(x or ""))
    return s.lstrip("0") or ("0" if s else "")


def is_exam(path, base=None):
    """True if this folder or any component below `base` begins with `exam` (e.g. exam3). Such folders never enter the book."""
    p = Path(path)
    if base is not None:
        try:
            parts = p.relative_to(Path(base)).parts
        except ValueError:
            parts = (p.name,)
        if Path(base).name.lower().startswith("exam"):
            return True
    else:
        parts = (p.name,)
    return any(part.lower().startswith("exam") for part in parts)


# ---------------------------------------------------------------- name normalization

def norm_name(name):
    """Canonical lookup key for any astronomical name, with or without blanks, hyphens or leading zeros."""
    s = str(name or "").strip()
    if not s:
        return ""
    low = s.lower()
    m = re.match(r"^2mass\s*j?\s*([0-9]+[+-][0-9]+)$", low)
    if m:
        return "2massj"+m[1]
    m = re.match(r"^(?:gaia\s*)?dr\s*([34])\s*(\d+)$", low)
    if m:
        return f"gaiadr{m[1]}{m[2]}"
    m = re.match(r"^(tic|toi|koi|kic|epic|kepler|k2|hd|hip|bd|cd|cpd|gj|gliese|lhs|lp|wd|wasp|hat|hats|kelt|trappist|ngts|corot|tres|xo|qatar|ogle|moa)[\s_-]*0*([0-9]+(?:\.[0-9]+)?)$", low)
    if m:
        cat, num = m[1], m[2]
        if cat == "gliese":
            cat = "gj"
        return f"{cat}{num}"
    m = re.match(r"^k0*([0-9]+(?:\.[0-9]+)?)$", low)
    if m:
        return f"koi{m[1]}"
    return re.sub(r"[\s_-]+", "", low)


def star_part(signal_name):
    """The star portion of a signal name (strips .01 or trailing planet letter)."""
    s = str(signal_name or "").strip()
    s = re.sub(r"\.\d+$", "", s)
    s = re.sub(r"\s+\([^)]*\)$", "", s)
    s = re.sub(r"\s+[b-z]$", "", s)
    return s.strip()


def name_kind(raw):
    low = str(raw or "").strip().lower()
    for prefix, kind in (
        ("tic", "tic"), ("toi", "toi"), ("koi", "koi"), ("kic", "kic"), ("epic", "epic"),
        ("kepler", "kepler"), ("k2", "k2"), ("gaia dr4", "gaia_dr4"), ("dr4", "gaia_dr4"),
        ("gaia dr3", "gaia_dr3"), ("dr3", "gaia_dr3"), ("2mass", "2mass"), ("hd", "hd"),
    ):
        if low.startswith(prefix):
            return kind
    return "other"


def lookup_keys(query):
    """Candidate normalized keys to try in `alias` for a user's NAME query."""
    s = str(query or "").strip()
    if not s:
        return []
    out = []
    add = lambda k: out.append(k) if k and k not in out else None
    add(norm_name(s))
    sp = star_part(s)
    if sp != s:
        add(norm_name(sp))
    low = s.lower()
    m = re.match(r"^(?:gaia\s*)?dr\s*([34])\s*(\d+)$", low)
    if m:
        other = "4" if m[1] == "3" else "3"
        add(f"gaiadr{m[1]}{m[2]}")
        add(f"gaiadr{other}{m[2]}")
        add(m[2])
    if re.fullmatch(r"\d+", s):
        d = s.lstrip("0") or "0"
        if len(s) >= 15:
            add("gaiadr4"+s)
            add("gaiadr3"+s)
        else:
            for p in ("tic", "epic", "kic", "toi", "koi"):
                add(p+d)
    if low.startswith("gliese "):
        add(norm_name("GJ "+s[7:]))
    elif low.startswith("gj "):
        add(norm_name("Gliese "+s[3:]))
    return out


# ---------------------------------------------------------------- a search and its key

def key_of(tic, telescope, files, known, plan, program):
    """Two searches with the same key would ask the same question of the same light with the same program. One of them is enough."""
    lights = hashlib.sha256("\n".join(sorted(files)).encode()).hexdigest()[:16]
    said = ",".join(sorted(f"{float(p):.4f}" for p in known))
    return hashlib.sha256("|".join((str(tic), telescope, lights, said, plan, program)).encode()).hexdigest()[:20], lights, said


def key_of_result(tic, r):
    return key_of(tic, r["telescope"], [x["file"] for x in r["light_curves"]], [x["period_days"] for x in r["known"]], r["plan_sum"], r["program"])


def file_search(record, source):
    """Puts a result where no later one writes over it. (key, whether it is new)"""
    record, r = Path(record), json.loads(Path(source).read_text())
    who = verdict.read(record/"identity.json") or {}
    need(who.get("tic"), f"{record} does not say which star it is")
    need(not any(str(who["tic"]) not in x["file"] and x["file"].startswith("tess2") for x in r["light_curves"]), f"{source} is of another star than {record}")
    key = key_of_result(who["tic"], r)[0]
    to = record/"searches"/f"{key}.json"
    if to.is_file():
        return key, False
    to.parent.mkdir(exist_ok=True)
    part = to.with_suffix(".part")
    part.write_text(json.dumps(r, indent=1)+"\n")
    part.replace(to)
    return key, True


def searched(record, telescope, files, known, plan, program):
    """The result of the very same search, if there is one."""
    record = Path(record)
    tic = (verdict.read(record/"identity.json") or {}).get("tic")
    p = record/"searches"/f"{key_of(tic, telescope, files, known, plan, program)[0]}.json"
    return p if p.is_file() else None


# ---------------------------------------------------------------- folder discovery (never exam*)

def folders(local=LOCAL):
    """Every folder with records that belong to a list: ours, NEVER folders whose name begins with exam."""
    local = Path(local)
    if not local.is_dir():
        return []
    return [p for p in sorted(local.glob("*")) if p.is_dir() and p.name == "ours" and not is_exam(p, local) and next(p.glob("*/star.txt"), None)]


def default_sources(local=LOCAL):
    """Default pool, bulk, record, and registry paths under `local` (excluding exam*)."""
    local = Path(local)
    pool_dir = local/"experiments/bulk/pool"
    pool_dir = pool_dir if (pool_dir/"signals.csv").is_file() else None
    bulk_dirs = []
    kept = local/"experiments/bulk/kept"
    if kept.is_dir():
        for w in sorted(kept.iterdir()):
            if not w.is_dir() or is_exam(w, kept):
                continue
            for sub in sorted(w.iterdir()):
                if sub.is_dir() and not is_exam(sub, kept):
                    bulk_dirs.append(sub)
    record_dirs = []
    surv = local/"experiments/board/survivors/records"
    if surv.is_dir() and not is_exam(surv):
        record_dirs.append(surv)
    reg = own.settings().get("registry")
    reg_path = Path(reg) if reg and Path(reg).is_file() else (Path.home()/"Projects/exoplanet.md/data/exoplanet_registry.db")
    reg_path = reg_path if reg_path.is_file() else None
    return pool_dir, bulk_dirs, record_dirs, reg_path


def discover_bulk_and_records(bulk_dirs, record_dirs):
    """Returns (bulk_jsonl_files, [(folder_kind, record_dir)]) while strictly excluding any folder whose name begins with exam."""
    jsonls, recs, seen_rec = [], [], set()
    SKIP = frozenset({"two_minute", "tess_alone", "k2_alone", "kepler_alone", "answers", "logs", "data", "followup", "star", "prior", "put_aside", "paper", "searches"})

    def scan_dir(root, kind, depth=0):
        root = Path(root)
        if not root.exists() or not root.is_dir() or is_exam(root) or depth > 4:
            return
        if (root/"star.txt").is_file():
            rp = str(root)
            if rp not in seen_rec:
                seen_rec.add(rp)
                recs.append((kind, root))
            return
        bj = root/"bulk.jsonl"
        if bj.is_file():
            jsonls.append(bj)
        with os.scandir(root) as it:
            for e in sorted(it, key=lambda x: x.name):
                if not e.is_dir() or e.name.lower().startswith("exam") or e.name in SKIP:
                    continue
                p = Path(e.path)
                if (p/"star.txt").is_file():
                    rp = str(p)
                    if rp not in seen_rec:
                        seen_rec.add(rp)
                        recs.append((kind, p))
                elif depth < 3:
                    scan_dir(p, kind, depth+1)

    for d in bulk_dirs or ():
        scan_dir(d, "bulk")
    for d in record_dirs or ():
        scan_dir(d, "records")
    return sorted(dict.fromkeys(jsonls)), recs


def nasa(local=LOCAL):
    """{TIC: [(name, period, radius)]} of the planets that the NASA Exoplanet Archive calls confirmed."""
    import pick
    out = {}
    for r in pick.rows(local/"prior/lists", "nea_ps"):
        tic = pick.digits(r.get("tic_id"))
        if tic and r.get("default_flag") == "1" and pick.number(r.get("pl_orbper")):
            out.setdefault(tic, []).append((r["pl_name"], pick.number(r["pl_orbper"]), pick.number(r.get("pl_rade"))))
    return out


# ---------------------------------------------------------------- record parsing & fingerprinting

def record_fingerprint(rec_dir):
    """Fast (mtime_ns, size) fingerprint of watched metadata files in one record directory without opening any file."""
    items = []
    with os.scandir(rec_dir) as it:
        for f in it:
            name = f.name
            if name in WATCH_FILES or (name.endswith(".json") and (name.startswith("planet_") or name.startswith("fpp_") or name.startswith("followup_"))):
                try:
                    st = f.stat()
                    items.append((name, st.st_mtime_ns, st.st_size))
                except OSError:
                    continue
    searches = Path(rec_dir)/"searches"
    if searches.is_dir():
        with os.scandir(searches) as it:
            for f in it:
                if f.name.endswith(".json"):
                    try:
                        st = f.stat()
                        items.append(("searches/"+f.name, st.st_mtime_ns, st.st_size))
                    except OSError:
                        continue
    items.sort()
    h = hashlib.sha256(json.dumps(items).encode()).hexdigest()[:24]
    max_mtime = max((x[1] for x in items), default=0)
    total_size = sum(x[2] for x in items)
    return max_mtime, total_size, h


def _read_json(path):
    p = Path(path)
    if not p.is_file():
        return None
    return json.loads(p.read_text())


def _pixels_word(planet):
    if not planet:
        return None
    _, why = verdict.check(planet, r"^which star loses the light$")
    if why:
        return why.split(":")[0].strip()
    st2, why2 = verdict.check(planet, r"the lost light comes from the star")
    if st2:
        return f"{st2}: {why2[:80]}" if why2 else st2
    return None


def _rule_limit(rule_dict):
    src = rule_dict.get("source")
    if isinstance(src, dict) and _num(src.get("limit")) is not None:
        return float(src["limit"])
    r = rule_dict.get("rule") or ""
    m = re.search(r"(?:below|at least|smaller than) ([\d.]+)", r)
    if m:
        return float(m[1])
    if "odd and even transits are equally deep" in r:
        return 3.
    if "times of odd and even" in r or "length of the transit fits" in r:
        return 3.
    if "no second eclipse" in r:
        return verdict.RARE
    return None


def _rule_better(rule_name):
    rl = (rule_name or "").lower()
    if any(k in rl for k in ("at least", "three transits", "no second eclipse")):
        return "above"
    if any(k in rl for k in ("smaller than", "below", "odd and even", "length of the transit", "companion", "lost light")):
        return "below"
    return "none"


def _normalize_stop_bound(val, lim, better):
    """Returns (val, lim, better, room) ensuring a rule without a numerical failure says better='none'."""
    val, lim = _num(val), _num(lim)
    if val is None or lim is None or lim <= 0 or better not in ("above", "below"):
        return None, None, "none", None
    if better == "below":
        if val < lim:
            return None, None, "none", None
        return val, lim, "below", round(lim/val, 4) if val > 0 else None
    # better == "above"
    if val > lim:
        return None, None, "none", None
    return val, lim, "above", round(val/lim, 4)


def _strip_rule_prefix(rule_name, why):
    w = str(why or "").strip()
    r = str(rule_name or "").strip()
    if r and w.lower().startswith(r.lower()+":"):
        return w[len(r)+1:].strip()
    return w


def _split_rule_whys(rules, why):
    """Split a combined 'rule1: why1; rule2: why2' string accurately even when a rule's why contains semicolons."""
    w = str(why or "")
    if not rules:
        return {}
    spans = []
    wl = w.lower()
    pos = 0
    for r in rules:
        needle = r.lower() + ":"
        idx = wl.find(needle, pos)
        if idx < 0:
            idx = wl.find(needle)
        if idx >= 0:
            spans.append((idx, r))
            pos = idx + len(needle)
    spans.sort()
    out = {}
    for i, (start, r) in enumerate(spans):
        end = spans[i+1][0] if i+1 < len(spans) else len(w)
        seg = w[start:end].rstrip(" ;")
        out[r] = _strip_rule_prefix(r, seg)
    for r in rules:
        if r not in out:
            out[r] = _strip_rule_prefix(r, w) if len(rules) == 1 else ""
    return out


def _parse_failed_rule_from_why(rule_name, why, planet=None, fpp=None):
    """Best-effort (value, limit, better, room) for one failed rule; strips rule title so limit digits in title are never matched."""
    val = lim = None
    better = "none"
    rl = (rule_name or "").lower()
    w = _strip_rule_prefix(rule_name, why)
    if "smaller than" in rl:
        lim, better = verdict.RADIUS, "below"
        val = verdict.number(planet, "planet_radius") if planet else None
        if val is None:
            m = re.search(r"([\d.]+)\s+Earth radii", w)
            val = float(m[1]) if m else None
    elif "chance of another cause" in rl:
        lim, better = verdict.FPP, "below"
        val = verdict.number(fpp, "fpp") if fpp else None
        if val is None:
            m = re.search(r"another cause has ([\d.eE+-]+)", w) or re.match(r"([\d.eE+-]+)\b", w)
            val = float(m[1]) if m else None
    elif "known neighbours" in rl:
        lim, better = verdict.NFPP, "below"
        val = verdict.number(fpp, "nfpp_plain") if fpp else None
        if val is None and fpp:
            val = verdict.number(fpp, "nfpp")
        if val is None:
            m = re.match(r"([\d.eE+-]+)\b", w)
            val = float(m[1]) if m else None
    elif "no other period" in rl or "chance of a wrong period" in w.lower():
        lim, better = verdict.PERIOD, "below"
        m = re.search(r"(?:wrong period is|chance.*?is)\s+([\d.eE+-]+)", w) or re.match(r"([\d.eE+-]+)\s+that the period", w)
        val = float(m[1]) if m else None
    elif "odd and even" in rl:
        better = "below"
        val = verdict.number(planet, "odd_even_sigma") if planet else None
        if val is None:
            m = re.search(r"([\d.]+)\s+sigma apart", w)
            val = float(m[1]) if m else None
        lim = 10. if "limit is 10" in w else 5. if "K2" in w else 3.
    elif "no second eclipse" in rl:
        lim, better = verdict.RARE, "above"
        val = verdict.number(planet, "eclipse_chance") if planet else None
        if val is None:
            m = re.search(r"([\d.]+)\s+per cent of searches", w)
            val = float(m[1])/100. if m else None
    elif "times the noise" in rl:
        lim, better = verdict.SNR, "above"
        if planet:
            snr, plain, _ = verdict.strength(planet)
            val = plain if plain is not None else snr
        if val is None:
            m = re.search(r"([\d.]+)\s+times", w)
            val = float(m[1]) if m else None
    elif "three transits" in rl:
        lim, better = 3., "above"
        val = verdict.number(planet, "transits_used") if planet else None
        if val is None:
            m = re.search(r"(\d+)\s+transits", w)
            val = float(m[1]) if m else None
    elif "lost light comes from the star" in rl:
        if "offset" in w.lower():
            lim, better = 5., "below"
            val = verdict.number(planet, "offset_sigma") if planet else None
            if val is None:
                m = re.search(r"([\d.]+)\s+sigma", w)
                val = float(m[1]) if m else None
    elif "companion" in rl:
        m = re.search(r"RUWE\s+([\d.]+)\s+is above\s+([\d.]+)", w)
        if m:
            val, lim, better = float(m[1]), float(m[2]), "below"
    elif "length of the transit fits" in rl:
        lim, better = verdict.DENSITY, "below"
        m = re.search(r"([\d.]+)\s+times off", w)
        val = float(m[1]) if m else None
    return _normalize_stop_bound(val, lim, better)


def parse_record_dir(rec_dir, folder_kind):
    """Reads all relevant metadata JSON/text files of one star record into a compact dictionary."""
    r = Path(rec_dir)
    star_name = (r/"star.txt").read_text().strip() if (r/"star.txt").is_file() else r.name
    who = _read_json(r/"identity.json") or {}
    cats = _read_json(r/"catalogues.json") or {}
    star_j = verdict.with_alone(r, _read_json(r/"star.json") or {})
    sigs_j = _read_json(r/"signals.json") or {}
    own_sigs_j = _read_json(r/"own_signals.json") or {}
    data_j = _read_json(r/"data.json") or {}
    settle_j = _read_json(r/"settle.json") or {}
    prior_j = _read_json(r/"prior.json") or {}
    verdict_j = _read_json(r/"verdict.json") or {}
    steps_j = _read_json(r/"steps.json") or {}
    bulk_j = _read_json(r/"bulk.json") or {}

    tic = _digits(who.get("tic"))
    kic_list = who.get("kic") or []
    epic_list = who.get("epic") or []
    kic = _digits(kic_list[0]) if isinstance(kic_list, list) and kic_list else _digits(kic_list)
    epic = _digits(epic_list[0]) if isinstance(epic_list, list) and epic_list else _digits(epic_list)
    dr3 = _digits(who.get("gaia_dr3_source_id"))
    dr4 = _digits(who.get("gaia_dr4_source_id"))

    names = []
    add_n = lambda x: names.append(str(x).strip()) if x and str(x).strip() and str(x).strip() not in names else None
    add_n(star_name)
    add_n(who.get("name"))
    if tic:
        add_n(f"TIC {tic}")
    if kic:
        add_n(f"KIC {kic}")
    if epic:
        add_n(f"EPIC {epic}")
    if dr3:
        add_n(f"Gaia DR3 {dr3}")
    if dr4:
        add_n(f"Gaia DR4 {dr4}")
    for entry in who.get("names") or []:
        add_n(entry.get("name") if isinstance(entry, dict) else entry)

    # brightness from identity + catalogues (Gaia G, 2MASS Ks)
    tess_mag = _num(who.get("tess_mag"))
    g_mag = None
    for rel in ("gaia_dr4", "gaia_dr3"):
        g = cats.get(rel) or {}
        ast = g.get("all_source_astrometry") or g.get("star") or g
        if isinstance(ast, dict) and _num(ast.get("phot_g_mean_mag")) is not None:
            g_mag = _num(ast.get("phot_g_mean_mag"))
            break
    ks_mag = None
    tm = cats.get("twomass") or cats.get("infrared") or {}
    if isinstance(tm, dict):
        ks_mag = _num(tm.get("k_m") or tm.get("ks_mag") or tm.get("Kmag") or (tm.get("star") or {}).get("k_m"))
    if ks_mag is None:
        tic_star = (cats.get("tic") or {}).get("star") or {}
        ks_mag = _num(tic_star.get("Kmag"))
        if tess_mag is None:
            tess_mag = _num(tic_star.get("Tmag"))

    comp_state, comp_why, _ = verdict.companion(star_j)

    # light curve files
    lc_files = sorted(f["name"] for f in data_j.get("files", []) if f.get("what") == "light curve" and not f.get("error") and f.get("name"))
    lc_sum = hashlib.sha256("\n".join(lc_files).encode()).hexdigest()[:16] if lc_files else None
    lc_kind = None
    if lc_files:
        good_lc = [f for f in data_j.get("files", []) if f.get("what") == "light curve" and not f.get("error")]
        two = sum(f.get("mission") == "TESS" and f.get("maker") == "SPOC" and f.get("cadence_s") == 120 for f in good_lc)
        others = sorted({f.get("mission") for f in good_lc if f.get("mission")}-{"TESS"})
        lc_kind = "+".join(others+(["TESS"] if any(f.get("mission") == "TESS" for f in good_lc) else [])) if others else "two-minute" if two and two == len(good_lc) else "mixed" if two else "full images"

    # Parse commits from log.txt (e.g. fetch <sha>, fpp TRICERATOPS <ver>) and steps.json
    step_commits = {}
    log_path = r/"log.txt"
    if log_path.is_file():
        for line in log_path.read_text(errors="replace").splitlines():
            m = re.match(r"^(\S+Z)\s+fetch\s+([0-9a-f]{7,40})\b", line)
            if m:
                step_commits["fetch"] = (m[2], m[1])
    steps_out = {}
    for k, s in steps_j.items():
        c = _commit(s.get("commit"))
        if not c and k in step_commits:
            c = _commit(step_commits[k][0])
        steps_out[k] = dict(state=s.get("state"), at=s.get("at"), commit=c, seconds=_num(s.get("seconds")), digest=s.get("digest"), why=s.get("why"))
    if "fetch" not in steps_out and "fetch" in step_commits:
        steps_out["fetch"] = dict(state="PARTIAL", at=step_commits["fetch"][1], commit=_commit(step_commits["fetch"][0]), seconds=None, digest=None, why="identity only")

    # prior summary
    prior_summary = None
    if prior_j:
        pcode = prior_j.get("code")
        settled_hits = [h for h in prior_j.get("hits") or [] if h.get("signal") == "this" and h.get("what") in ("CONFIRMED", "VALIDATED", "FALSE POSITIVE") and not h.get("own_work")]
        if settled_hits:
            prior_summary = "; ".join(dict.fromkeys(f"{h.get('what')} ({h.get('source_name') or h.get('source')})" for h in settled_hits[:4]))
        else:
            prior_summary = {0: "complete: nothing decisive", 2: "incomplete", 3: "settled by others"}.get(pcode, f"code {pcode}")

    # signals in record (signals.json + own_signals.json + any unlisted planet_NN.json)
    rec_signals = {}
    all_raw_sigs, seen_nn = [], set()
    for s in (*(sigs_j.get("signals") or []), *(own_sigs_j.get("signals") or [])):
        if not s.get("number"):
            continue
        nn = str(s["number"]).zfill(2)
        if nn not in seen_nn:
            seen_nn.add(nn)
            all_raw_sigs.append((nn, s))
    for p in sorted(r.glob("planet_*.json")):
        m = re.fullmatch(r"planet_(\d+)\.json", p.name)
        if m and m[1] not in seen_nn:
            pk = _read_json(p)
            if pk and verdict.number(pk, "period"):
                seen_nn.add(m[1])
                all_raw_sigs.append((m[1], dict(number=m[1], name=f"{star_name}.{m[1]}", period=verdict.number(pk, "period"), epoch=verdict.number(pk, "epoch"), duration_hours=verdict.number(pk, "duration"), listed_by="this project")))
    for nn, s in all_raw_sigs:
        p_j = _read_json(r/f"planet_{nn}.json")
        f_j = _read_json(r/f"fpp_{nn}.json")
        v_s = (verdict_j.get("signals") or {}).get(nn) or {}
        set_s = (settle_j.get("signals") or {}).get(nn) or {}
        if f_j and _commit(f_j.get("commit")) and f"fpp {nn}" in steps_out and not steps_out[f"fpp {nn}"].get("commit"):
            steps_out[f"fpp {nn}"]["commit"] = _commit(f_j["commit"])

        was_p = _num(((s.get("from_the_light") or {}).get("was") or {}).get("period"))
        listed_p = _num(set_s.get("listed_period")) or was_p or _num(s.get("period"))
        pinfo = beats.period_of(r, nn, settle_j) if (settle_j or (r/"explanation.json").is_file()) else None
        our_p = verdict.number(p_j, "period") or (_num(pinfo.get("period")) if pinfo and pinfo.get("state") in ("SETTLED", "CORRECTED") else None)
        epoch = verdict.number(p_j, "epoch") or _num(set_s.get("epoch")) or _num(s.get("epoch"))
        hours = verdict.number(p_j, "duration") or _num(set_s.get("hours")) or _num(s.get("duration_hours"))
        depth = verdict.number(p_j, "depth_mean") or verdict.number(p_j, "depth") or _num(set_s.get("depth_ppm")) or _num(s.get("depth_ppm"))
        radius = verdict.number(p_j, "planet_radius")
        transits = _int(verdict.number(p_j, "transits_used") or verdict.number(p_j, "transits_watched"))

        odds_v = v_s.get("odds") or {}
        fpp_val = verdict.number(f_j, "fpp") if f_j else _num(odds_v.get("alone"))
        fpp_plain = verdict.number(f_j, "fpp_plain") if f_j else None
        fpp_used = _num(odds_v.get("used")) or fpp_val
        fpp_upper = verdict.number(f_j, "fpp_upper_95") if f_j else _num(odds_v.get("upper"))
        nfpp_val = verdict.number(f_j, "nfpp") if f_j else None
        nfpp_plain = verdict.number(f_j, "nfpp_plain") if f_j else None
        if nfpp_plain is None and nfpp_val is not None:
            nfpp_plain = nfpp_val

        # Store only what verdict.judge() itself says for family / candidate marks — zero factor math in ledger.py
        wf_cand, fam_conf = None, None
        j_s = _judge_on_disk(r, nn) if (p_j and f_j) else None
        if j_s is not None:
            wf_cand = j_s.get("waits_for")
            j_odds = j_s.get("odds") or {}
            if j_odds.get("partners"):
                fam_conf = dict(partners=j_odds["partners"], factor=j_odds["factor"], fpp_alone=j_odds["alone"], fpp_with_factor=j_odds["used"], rule_version=j_odds.get("rule_version") or verdict.FAMILY_RULE_VERSION)
            if _num(odds_v.get("used")) is None and j_odds.get("used") is not None:
                fpp_used = j_odds["used"]
        else:
            wf_cand = v_s.get("waits_for")
            if odds_v.get("partners"):
                fam_conf = dict(partners=odds_v["partners"], factor=odds_v.get("factor"), fpp_alone=odds_v.get("alone"), fpp_with_factor=odds_v.get("used"), rule_version=odds_v.get("rule_version") or verdict.FAMILY_RULE_VERSION)

        v_rules = []
        for x in v_s.get("rules") or []:
            if x.get("decides", True) and x.get("state") != verdict.YES:
                lim = _rule_limit(x)
                val = _num(x.get("value"))
                better = _rule_better(x.get("rule"))
                if val is not None and lim is not None:
                    val, lim, better, room = _normalize_stop_bound(val, lim, better)
                else:
                    val, lim, better, room = _parse_failed_rule_from_why(x.get("rule"), x.get("why"), p_j, f_j)
                v_rules.append(dict(rule=x.get("rule"), state=x.get("state"), value=val, limit=lim, better=better, room=room, why=(x.get("why") or "")[:200], another_cause=bool(x.get("another_cause"))))

        sig_names = []
        for nm in (s.get("name"), *(s.get("names") or ())):
            if nm and str(nm).strip() and str(nm).strip() not in sig_names:
                sig_names.append(str(nm).strip())
        listings_periods = [_num((x.get("period") or {}).get("value")) for x in s.get("listings") or [] if _num((x.get("period") or {}).get("value"))]

        rec_signals[nn] = dict(
            nn=nn, name=s.get("name"), names=sig_names, listed_by=s.get("listed_by"), found_by=s.get("found_by"),
            listed_period=listed_p, our_period=our_p, period=_num(s.get("period")),
            listings_periods=listings_periods,
            epoch=epoch, hours=hours, depth_ppm=depth, radius=radius, transits=transits,
            settle_state=set_s.get("state"), settle_error=_num(set_s.get("error")), settle_agreed=set_s.get("agreed"),
            fpp=fpp_val, fpp_plain=fpp_plain, fpp_used=fpp_used, fpp_upper_95=fpp_upper,
            nfpp=nfpp_val, nfpp_plain=nfpp_plain,
            verdict=v_s.get("verdict"), failed_rules=v_rules,
            pixels_word=_pixels_word(p_j),
            has_planet=p_j is not None, has_fpp=f_j is not None,
            waits_for_candidates=wf_cand, family_confirmed=fam_conf,
            planet_vals={k: verdict.number(p_j, k) for k in ("planet_radius", "odd_even_sigma", "eclipse_chance", "signal_to_noise", "offset_sigma", "transits_used") if p_j and verdict.number(p_j, k) is not None},
        )

    open_parts = verdict.open_parts(r) or {}
    latest_at = max((s.get("at") or "" for s in steps_out.values()), default="")
    completeness = (
        int(bool(verdict_j)),
        int(any(s["has_fpp"] for s in rec_signals.values())),
        int(bool(prior_j)),
        int((r/"followup.json").is_file() or bool(list(r.glob("followup_*.json")))),
        int(any(s["has_planet"] for s in rec_signals.values())),
        int(bool(settle_j)),
        int(bool(star_j)),
        int(bool(lc_files)),
        int(bool(steps_j)),
        int((r/"data").is_dir()),
        latest_at,
    )

    return dict(
        path=str(r), folder_kind=folder_kind, star_name=star_name,
        tic=tic, kic=kic, epic=epic, gaia_dr3=dr3, gaia_dr4=dr4, names=names,
        ra=_num(who.get("ra_deg")), dec=_num(who.get("dec_deg")),
        pmra=_num(who.get("pmra_mas_yr")), pmdec=_num(who.get("pmdec_mas_yr")),
        tess_mag=tess_mag, g_mag=g_mag, ks_mag=ks_mag,
        teff=verdict.number(star_j, "star_temperature"),
        radius=verdict.number(star_j, "star_radius"),
        mass=verdict.number(star_j, "star_mass"),
        density=verdict.number(star_j, "star_density"),
        logg=verdict.number(star_j, "star_logg"),
        distance_pc=verdict.number(star_j, "star_distance"),
        extinction_v=verdict.number(star_j, "star_extinction_v"),
        companion_state=comp_state, companion_why=comp_why,
        light_kind=lc_kind, light_curves=len(lc_files), light_files=lc_files, light_sum=lc_sum,
        steps=steps_out, has_steps_file=bool(steps_j), open_parts=open_parts,
        prior_summary=prior_summary, signals=rec_signals, bulk=bulk_j,
        completeness=list(completeness),
    )


# ---------------------------------------------------------------- incremental ingestion of sources

def _file_changed(db, path_str, kind, mtime_ns, size, fingerprint=None):
    row = db.execute("select mtime_ns, size, fingerprint from seen_source where path=? and kind=?", (path_str, kind)).fetchone()
    if row is None:
        return True
    if fingerprint is not None:
        return row["fingerprint"] != fingerprint
    return row["mtime_ns"] != mtime_ns or row["size"] != size


def _mark_seen(db, path_str, kind, mtime_ns, size, fingerprint=None):
    db.execute("insert or replace into seen_source values(?,?,?,?,?)", (path_str, kind, mtime_ns, size, fingerprint))


def _sync_pool(db, pool_dir, force=False):
    """Incrementally sync signals.csv and out.csv into src_pool. Returns True if anything changed."""
    changed = False
    active = set()
    if pool_dir and Path(pool_dir).is_dir() and not is_exam(pool_dir):
        for kind, fname in (("pool", "signals.csv"), ("out", "out.csv")):
            fp = Path(pool_dir)/fname
            if not fp.is_file():
                continue
            pstr = str(fp)
            active.add(pstr)
            st = fp.stat()
            if force or _file_changed(db, pstr, f"pool_{kind}", st.st_mtime_ns, st.st_size):
                changed = True
                db.execute("delete from src_pool where source_file=?", (pstr,))
                with fp.open(newline="") as f:
                    rows = list(csv.DictReader(f))
                db.executemany(
                    "insert or replace into src_pool values(?,?,?,?)",
                    [(r["signal"], kind, pstr, json.dumps(r)) for r in rows if r.get("signal")],
                )
                _mark_seen(db, pstr, f"pool_{kind}", st.st_mtime_ns, st.st_size)
    # remove stale pool files no longer requested
    old_files = [r["path"] for r in db.execute("select path from seen_source where kind in ('pool_pool','pool_out')").fetchall() if r["path"] not in active]
    for pstr in old_files:
        changed = True
        db.execute("delete from src_pool where source_file=?", (pstr,))
        db.execute("delete from seen_source where path=?", (pstr,))
    return changed


def _sync_bulk_lines(db, jsonl_files, force=False):
    """Incrementally sync bulk.jsonl files into src_bulk. Returns True if anything changed."""
    changed = False
    active = set()
    for fp in jsonl_files:
        pstr = str(fp)
        active.add(pstr)
        st = fp.stat()
        if force or _file_changed(db, pstr, "bulk_jsonl", st.st_mtime_ns, st.st_size):
            changed = True
            db.execute("delete from src_bulk where source_file=?", (pstr,))
            batch = []
            for seq, line in enumerate(fp.read_text(errors="replace").splitlines()):
                if not line.strip():
                    continue
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if x.get("signal"):
                    batch.append((pstr, seq, x["signal"], x.get("at"), x.get("end"), x.get("stage"), json.dumps(x)))
            if batch:
                db.executemany("insert into src_bulk(source_file, seq, signal_id, at, end, stage, line_json) values(?,?,?,?,?,?,?)", batch)
            _mark_seen(db, pstr, "bulk_jsonl", st.st_mtime_ns, st.st_size)
    old_files = [r["path"] for r in db.execute("select path from seen_source where kind='bulk_jsonl'").fetchall() if r["path"] not in active]
    for pstr in old_files:
        changed = True
        db.execute("delete from src_bulk where source_file=?", (pstr,))
        db.execute("delete from seen_source where path=?", (pstr,))
    return changed


def _sync_registry(db, registry_path, force=False):
    """Incrementally sync own registry of the old pipeline (STRICTLY mode=ro). Returns True if anything changed."""
    changed = False
    active = set()
    if registry_path and Path(registry_path).is_file():
        fp = Path(registry_path).resolve()
        pstr = str(fp)
        active.add(pstr)
        st = fp.stat()
        if force or _file_changed(db, pstr, "registry", st.st_mtime_ns, st.st_size):
            changed = True
            db.execute("delete from src_registry")
            rdb = sqlite3.connect(f"file:{fp}?mode=ro", uri=True)
            rdb.row_factory = sqlite3.Row
            try:
                rdb.execute("pragma query_only=ON")
                z_by_wave = {}
                for z in rdb.execute("select wave_id, release_doi, concept_doi, version, status, pub_date, url from zenodo_releases order by id"):
                    z_by_wave[z["wave_id"]] = dict(z)
                sk_by_pid, sk_by_wave_tic, sk_by_wave = {}, {}, {}
                try:
                    for s in rdb.execute("select o.planet_id, o.wave_id, o.tic, o.zenodo_doi, s.slug, s.status, s.live_url from skydex_submission_objects o join skydex_submissions s on s.id=o.submission_id order by s.id"):
                        info = dict(s)
                        if s["planet_id"] is not None:
                            sk_by_pid[s["planet_id"]] = info
                        if s["wave_id"] and s["tic"]:
                            sk_by_wave_tic[(s["wave_id"], _digits(s["tic"]))] = info
                        if s["wave_id"]:
                            sk_by_wave[s["wave_id"]] = info
                except sqlite3.Error:
                    pass
                rows = rdb.execute("""
                    select p.id, p.wave_id, p.tic, p.toi_label, p.prospective_ctoi, p.novelty_class,
                           p.period_d, p.t0_bjd, p.rp_rearth, p.snr_gp, p.fpp_m1, p.fpp_m20,
                           p.n_sectors, p.notes, p.dist_pc, p.teff_k, p.stellar_mass_msun,
                           w.status as wave_status, w.created_date, w.wave_dir
                    from planets p join waves w using(wave_id)
                """).fetchall()
                out = []
                for r in rows:
                    d = dict(r)
                    tic = _digits(d["tic"])
                    z = z_by_wave.get(d["wave_id"]) or {}
                    sk = sk_by_pid.get(d["id"]) or sk_by_wave_tic.get((d["wave_id"], tic)) or sk_by_wave.get(d["wave_id"]) or {}
                    d["zenodo_doi"] = z.get("release_doi") or sk.get("zenodo_doi")
                    d["zenodo_status"] = z.get("status")
                    d["pub_date"] = z.get("pub_date")
                    d["skydex_url"] = sk.get("live_url")
                    d["skydex_status"] = sk.get("status")
                    d["registry_source"] = "exoplanet_registry.db"
                    out.append((d["id"], tic, d.get("toi_label") or d.get("prospective_ctoi") or "", _num(d.get("period_d")), json.dumps(d)))
                if out:
                    db.executemany("insert or replace into src_registry values(?,?,?,?,?)", out)
            finally:
                rdb.close()
            _mark_seen(db, pstr, "registry", st.st_mtime_ns, st.st_size)
    old_files = [r["path"] for r in db.execute("select path from seen_source where kind='registry'").fetchall() if r["path"] not in active]
    for pstr in old_files:
        changed = True
        db.execute("delete from src_registry")
        db.execute("delete from seen_source where path=?", (pstr,))
    return changed


def _sync_records(db, record_list, force=False):
    """Incrementally sync record directories into src_record using (mtime_ns, size) fingerprints. Returns (changed_count, total_count)."""
    changed = 0
    active = set()
    existing = {r["path"]: r["fingerprint"] for r in db.execute("select path, fingerprint from seen_source where kind='record'").fetchall()}
    for folder_kind, rec_dir in record_list:
        pstr = str(rec_dir)
        active.add(pstr)
        max_mtime, total_size, fp = record_fingerprint(rec_dir)
        if force or existing.get(pstr) != fp:
            changed += 1
            parsed = parse_record_dir(rec_dir, folder_kind)
            db.execute(
                "insert or replace into src_record values(?,?,?,?,?)",
                (pstr, folder_kind, parsed["star_name"], parsed["tic"], json.dumps(parsed)),
            )
            _mark_seen(db, pstr, "record", max_mtime, total_size, fp)
    stale = [p for p in existing if p not in active]
    if stale:
        changed += len(stale)
        for p in stale:
            db.execute("delete from src_record where path=?", (p,))
            db.execute("delete from seen_source where path=? and kind='record'", (p,))
    return changed, len(active)


# ---------------------------------------------------------------- classification helpers

def _classify_waits(stage, why, open_parts=None):
    w = str(why or "").strip()
    wl = w.lower()
    if open_parts:
        parts = ", ".join(sorted(open_parts))
    else:
        parts = ""
    if w.startswith("identity:"):
        return "identity (ExoFOP/TIC)" if "exofop" in wl else "identity (Gaia/TIC)"
    if "vizier" in wl:
        return "VizieR (spectra)" if "spectra" in wl else "VizieR"
    if "gaia dr3" in wl or "gaiadr3" in wl:
        return "Gaia DR3"
    if "gaia dr4" in wl or "gaiadr4" in wl:
        return "Gaia DR4"
    if "mast" in wl or w.startswith("data:") or "did not come back" in wl:
        return "MAST (data)"
    if "simbad" in wl:
        return "SIMBAD"
    if parts:
        return f"archive ({parts})"
    return w[:120] or f"stage {stage}"


def _classify_bulk_stop(line, rec_sig=None):
    """Returns (state, stage, stop_rule, stop_value, stop_limit, stop_room, stop_why, failed_rules, settled_kind, settled_by, waits_for)."""
    end, stage, why = line.get("end"), line.get("stage") or "", line.get("why") or ""
    settle = line.get("settle") or {}
    if end == "PASSED":
        if stage == "earlier" or line.get("verdict") == "VALIDATED":
            return ("VALIDATED", "earlier", None, None, None, None, None, None, None, None, None)
        return ("PASSED STEP 1", stage, None, None, None, None, None, None, None, None, None)
    if end == "WAITS":
        return ("WAITS", stage, None, None, None, None, why, None, None, None, line.get("waits_for") or _classify_waits(stage, why))
    if end == "ERROR":
        return ("WAITS", stage, None, None, None, None, why, None, None, None, f"error ({stage}): {why[:120]}")
    # end == STOPPED
    if stage == "earlier" and not line.get("verdict") and not line.get("rules"):
        kind = "false" if re.search(r"\b(?:FALSE|REFUTED|EB|NEB)\b", why, re.I) else "planet"
        return ("SETTLED ELSEWHERE", "earlier", None, None, None, None, why, None, kind, why[:300], None)

    failed_rules = []
    if line.get("failed_rules"):
        for fr in line["failed_rules"]:
            rname = fr.get("rule") or ""
            b_hint = fr.get("better") or _rule_better(rname)
            v, l, b, rm = _normalize_stop_bound(fr.get("value"), fr.get("limit"), b_hint)
            failed_rules.append(dict(stage=stage, rule=rname, value=v, limit=l, better=b, room=rm, why=(fr.get("why") or "")[:200]))
    elif line.get("rules"):
        p_stub = dict(values={k: dict(value=v) for k, v in (rec_sig or {}).get("planet_vals", {}).items()}) if rec_sig else None
        f_stub = dict(values={k: dict(value=v) for k, v in (("fpp", line.get("fpp")), ("nfpp_plain", line.get("nfpp"))) if v is not None})
        per_rule_why = _split_rule_whys(line["rules"], why)
        for rname in line["rules"]:
            sub_why = per_rule_why.get(rname, "")
            v, l, b, rm = _parse_failed_rule_from_why(rname, sub_why, p_stub, f_stub)
            failed_rules.append(dict(stage=stage, rule=rname, value=v, limit=l, better=b, room=rm, why=sub_why[:200]))

    stop_rule = line.get("stop_rule")
    stop_val = _num(line.get("stop_value"))
    stop_lim = _num(line.get("stop_limit"))
    stop_room = _num(line.get("stop_room"))
    stop_better = line.get("stop_better")

    if not failed_rules:
        if stop_rule:
            b_hint = stop_better or _rule_better(stop_rule)
            v, l, b, rm = _normalize_stop_bound(stop_val, stop_lim, b_hint)
            failed_rules = [dict(stage=stage, rule=stop_rule, value=v, limit=l, better=b, room=rm, why=why[:200])]
        elif stage == "size":
            rname = f"it is smaller than {verdict.RADIUS:.0f} Earth radii"
            v = _num(line.get("radius_least"))
            if v is None:
                m = re.search(r"needs at least ([\d.]+) Earth radii", why)
                v = float(m[1]) if m else None
            v, l, b, rm = _normalize_stop_bound(v, verdict.RADIUS, "below")
            failed_rules = [dict(stage=stage, rule=rname, value=v, limit=l, better=b, room=rm, why=why[:200])]
        elif stage == "chance":
            rname = f"no other period: settled, and the chance is below {verdict.PERIOD}"
            v = _num(settle.get("error"))
            if v is None:
                m = re.search(r"wrong period is ([\d.eE+-]+)", why)
                v = float(m[1]) if m else None
            v, l, b, rm = _normalize_stop_bound(v, verdict.PERIOD, "below")
            failed_rules = [dict(stage=stage, rule=rname, value=v, limit=l, better=b, room=rm, why=why[:200])]
        elif stage == "period":
            rname = "period: listed twice" if "listed twice" in why else f"period: {why[:60] or 'not settled'}"
            v, l, b, rm = (None, None, "none", None)
            if _num(settle.get("error")) is not None:
                v, l, b, rm = _normalize_stop_bound(settle.get("error"), verdict.PERIOD, "below")
            failed_rules = [dict(stage=stage, rule=rname, value=v, limit=l, better=b, room=rm, why=why[:200])]
        elif stage == "agreement":
            failed_rules = [dict(stage=stage, rule="second program settles the same period", value=None, limit=None, better="none", room=None, why=why[:200])]
        elif stage == "star":
            if "companion" in why.lower():
                m = re.search(r"RUWE\s+([\d.]+)\s+is above\s+([\d.]+)", why)
                v, l, b, rm = _normalize_stop_bound(float(m[1]), float(m[2]), "below") if m else (None, None, "none", None)
                failed_rules = [dict(stage=stage, rule="the star shows no sign of a companion", value=v, limit=l, better=b, room=rm, why=why[:200])]
            elif "no density or no radius" in why.lower():
                failed_rules = [dict(stage=stage, rule="star density and radius known", value=None, limit=None, better="none", room=None, why=why[:200])]
            else:
                failed_rules = [dict(stage=stage, rule=f"star: {why[:80]}", value=None, limit=None, better="none", room=None, why=why[:200])]
        elif stage == "light":
            failed_rules = [dict(stage=stage, rule="light curve available", value=None, limit=None, better="none", room=None, why=why[:200])]
        elif stage == "measured":
            failed_rules = [dict(stage=stage, rule="transits can be measured", value=None, limit=None, better="none", room=None, why=why[:200])]
        elif stage == "odds":
            if _num(line.get("fpp")) is not None and _num(line.get("fpp")) >= verdict.FPP:
                v, l, b, rm = _normalize_stop_bound(line.get("fpp"), verdict.FPP, "below")
                failed_rules = [dict(stage=stage, rule=f"the chance of another cause is below {verdict.FPP}", value=v, limit=l, better=b, room=rm, why=why[:200])]
            elif _num(line.get("nfpp")) is not None and _num(line.get("nfpp")) >= verdict.NFPP:
                v, l, b, rm = _normalize_stop_bound(line.get("nfpp"), verdict.NFPP, "below")
                failed_rules = [dict(stage=stage, rule=f"the part of known neighbours is below {verdict.NFPP}", value=v, limit=l, better=b, room=rm, why=why[:200])]
            else:
                failed_rules = [dict(stage=stage, rule=f"odds: {why[:80]}", value=None, limit=None, better="none", room=None, why=why[:200])]
        else:
            failed_rules = [dict(stage=stage, rule=f"{stage}: {why[:80]}" if why else stage, value=None, limit=None, better="none", room=None, why=why[:200])]

    first = failed_rules[0]
    stop_rule = first["rule"]
    stop_val, stop_lim, stop_room = first["value"], first["limit"], first["room"]
    return ("STOPPED", stage, stop_rule, stop_val, stop_lim, stop_room, why, failed_rules, None, None, None)


def _registry_state(reg):
    """Maps a row of exoplanet_registry.db from its stated odds and status (never a list of names).
    Returns (state, stage, stop_info) where stop_info is None or (rule, val, lim, better, why)."""
    ws = (reg.get("wave_status") or "").upper()
    zs = (reg.get("zenodo_status") or "").upper()
    nc = (reg.get("novelty_class") or "").upper()
    if ws == "WITHDRAWN":
        return "WITHDRAWN", "published", None
    if nc == "PARKED":
        return None, None, None
    m1, m20 = _num(reg.get("fpp_m1")), _num(reg.get("fpp_m20"))
    stated_fpp = m20 if m20 is not None else m1
    label_is_pc = "(pc)" in (reg.get("toi_label") or "").lower()
    odds_ok = stated_fpp is not None and stated_fpp < verdict.FPP and not label_is_pc
    if zs == "LIVE" or ws == "PUBLISHED":
        return ("PUBLISHED PLANET" if odds_ok else "PUBLISHED CANDIDATE"), "published", None
    if ws in ("READY", "SUBMITTED"):
        if odds_ok:
            return "IN BATCH", "batch", None
        why = f"registry: old odds FPP={stated_fpp:.4g} >= {verdict.FPP}" if stated_fpp is not None else f"registry: unvalidated candidate (no FPP below {verdict.FPP})"
        return "STOPPED", "earlier", (f"the chance of another cause is below {verdict.FPP}", stated_fpp, verdict.FPP, "below", why)
    return None, None, None


# ---------------------------------------------------------------- materialization

def _star_key_of(tic=None, kic=None, epic=None, star_name=None):
    if tic:
        return f"TIC {tic}"
    if kic:
        return f"KIC {kic}"
    if epic:
        return f"EPIC {epic}"
    sp = star_part(star_name or "")
    return sp or "UNKNOWN"


def _match_record_signal(cand_signal, listed_period, rec_signals, bulk_number=None):
    """Match a candidate to a signal dict inside a parsed record."""
    if not rec_signals:
        return None
    if bulk_number:
        nn = str(bulk_number).zfill(2)
        if nn in rec_signals:
            return rec_signals[nn]
    if listed_period:
        best = []
        for nn, s in rec_signals.items():
            ps = [p for p in (s.get("our_period"), s.get("listed_period"), s.get("period"), *(s.get("listings_periods") or ())) if p]
            if ps:
                diff = min(abs(p/listed_period-1) for p in ps)
                if diff < SAME_POOL:
                    best.append((diff, nn, s))
        if best:
            best.sort()
            return best[0][2]
    m = re.search(r"\.(\d+)$", str(cand_signal or ""))
    if m:
        nn = m[1].zfill(2)
        if nn in rec_signals:
            s = rec_signals[nn]
            if not (listed_period and s.get("period") and abs(s["period"]/listed_period-1) >= .05):
                return s
    return None


def _best_rec_signal(recs, cand_signal, period, bulk_number=None):
    """Best (record, rec_sig) across all records for a star, preferring measured fpp + verdict marks."""
    hits = []
    for i, rec in enumerate(recs or ()):
        m = _match_record_signal(cand_signal, period, rec.get("signals"), bulk_number)
        if m:
            hits.append((
                int(bool(m.get("has_fpp"))),
                int(bool(m.get("waits_for_candidates") or m.get("family_confirmed"))),
                int(bool(m.get("has_planet"))),
                -i,
                rec, m,
            ))
    if not hits:
        return (recs[0] if recs else None), None
    hits.sort(reverse=True)
    return hits[0][4], hits[0][5]


def _materialize(db):
    """Rebuild star, alias, candidate, candidate_step, book_meta from src_* staging tables, and append any new transitions."""
    now_ts = now()
    prev_states = {
        r["signal_id"]: (r["state"], r["stage"], r["stop_why"] or r["waits_for"] or r["settled_by"] or "", r["last_commit"] or "")
        for r in db.execute("select signal_id, state, stage, stop_why, waits_for, settled_by, last_commit from candidate").fetchall()
    }
    recorded_trans = {
        (r["signal_id"], r["at"], r["new_state"], r["stage"] or "", r["version"] or "")
        for r in db.execute("select signal_id, at, new_state, stage, version from transition").fetchall()
    }
    latest_trans_by_sig = {}
    existing_trans_triples = collections.defaultdict(set)
    for r in db.execute("select signal_id, new_state, stage, version from transition order by id").fetchall():
        triple = (r["new_state"], r["stage"] or "", r["version"] or "")
        latest_trans_by_sig[r["signal_id"]] = triple
        existing_trans_triples[r["signal_id"]].add(triple)

    # 1. Load records and index by star_key / tic / normalized star name
    records = [json.loads(r["data_json"]) for r in db.execute("select data_json from src_record order by path").fetchall()]
    records.sort(key=lambda d: (tuple(d.get("completeness") or ()), d.get("path") or ""), reverse=True)
    recs_by_tic = collections.defaultdict(list)
    recs_by_norm = collections.defaultdict(list)
    for rec in records:
        if rec.get("tic"):
            recs_by_tic[rec["tic"]].append(rec)
        for nm in rec.get("names") or ():
            k = norm_name(nm)
            if k:
                recs_by_norm[k].append(rec)
        k0 = norm_name(rec.get("star_name"))
        if k0:
            recs_by_norm[k0].append(rec)

    # 2. Load bulk.jsonl lines (all lines in order per signal, plus embedded record bulk.json history)
    bulk_lines_by_sig = collections.defaultdict(list)
    for r in db.execute("select source_file, seq, signal_id, at, line_json from src_bulk order by at, seq").fetchall():
        x = json.loads(r["line_json"])
        x["_source"] = r["source_file"]
        bulk_lines_by_sig[r["signal_id"]].append(x)
    for rec in records:
        for sig, raw_v in (rec.get("bulk") or {}).items():
            items = raw_v if isinstance(raw_v, list) else ([raw_v] if isinstance(raw_v, dict) else [])
            existing_keys = {(b.get("at"), b.get("end"), b.get("stage")) for b in bulk_lines_by_sig.get(sig, ())}
            for x in items:
                if not isinstance(x, dict):
                    continue
                k_item = (x.get("at"), x.get("end"), x.get("stage"))
                if k_item not in existing_keys:
                    bulk_lines_by_sig[sig].append(dict(x, _source=rec["path"]+"/bulk.json"))
                    existing_keys.add(k_item)
    for sig in bulk_lines_by_sig:
        bulk_lines_by_sig[sig].sort(key=lambda b: b.get("at") or "")

    # 3. Load pool rows (signals.csv + out.csv)
    pool_rows = [(r["signal_id"], r["kind"], json.loads(r["row_json"])) for r in db.execute("select signal_id, kind, row_json from src_pool order by signal_id, kind").fetchall()]
    pool_signals_count = sum(1 for _, k, _ in pool_rows if k == "pool")
    pool_out_count = sum(1 for _, k, _ in pool_rows if k == "out")

    # 4. Load registry rows
    reg_rows = [json.loads(r["row_json"]) for r in db.execute("select row_json from src_registry order by planet_id").fetchall()]

    # Helper to maintain star rows and aliases
    stars = {}
    aliases = set()    # (norm, raw, kind, star_key)

    def ensure_star(star_key, *, name=None, tic=None, kic=None, epic=None, gaia_dr3=None, gaia_dr4=None,
                    names=(), ra=None, dec=None, pmra=None, pmdec=None, tess_mag=None, g_mag=None, ks_mag=None,
                    teff=None, radius=None, mass=None, density=None, logg=None, distance_pc=None, extinction_v=None,
                    companion_state=None, companion_why=None, record_path=None, source_list=None):
        s = stars.get(star_key)
        if s is None:
            s = dict(
                star_key=star_key, name=name or star_key, tic=tic or "", kic=kic or "", epic=epic or "",
                gaia_dr3=gaia_dr3 or "", gaia_dr4=gaia_dr4 or "", names=[],
                ra=ra, dec=dec, pmra=pmra, pmdec=pmdec,
                tess_mag=tess_mag, g_mag=g_mag, ks_mag=ks_mag,
                teff=teff, radius=radius, mass=mass, density=density, logg=logg,
                distance_pc=distance_pc, extinction_v=extinction_v,
                companion_state=companion_state, companion_why=companion_why,
                record_path=record_path, record_paths=[], source_lists=[], updated_at=now_ts,
            )
            stars[star_key] = s
        else:
            if name and (s["name"] == s["star_key"] or s["name"].startswith("TIC ") and not name.startswith("TIC ")):
                s["name"] = name
            for k, v in (
                ("tic", tic), ("kic", kic), ("epic", epic), ("gaia_dr3", gaia_dr3), ("gaia_dr4", gaia_dr4),
                ("ra", ra), ("dec", dec), ("pmra", pmra), ("pmdec", pmdec),
                ("tess_mag", tess_mag), ("g_mag", g_mag), ("ks_mag", ks_mag),
                ("teff", teff), ("radius", radius), ("mass", mass), ("density", density), ("logg", logg),
                ("distance_pc", distance_pc), ("extinction_v", extinction_v),
                ("companion_state", companion_state), ("companion_why", companion_why),
            ):
                if v not in (None, "") and s[k] in (None, ""):
                    s[k] = v
            if record_path and not s["record_path"]:
                s["record_path"] = record_path
        if record_path and record_path not in s["record_paths"]:
            s["record_paths"].append(record_path)
        if source_list and source_list not in s["source_lists"]:
            s["source_lists"].append(source_list)
        all_names = [star_key, name, *names]
        if tic:
            all_names.append(f"TIC {tic}")
        if kic:
            all_names.append(f"KIC {kic}")
        if epic:
            all_names.append(f"EPIC {epic}")
        if gaia_dr3:
            all_names.append(f"Gaia DR3 {gaia_dr3}")
        if gaia_dr4:
            all_names.append(f"Gaia DR4 {gaia_dr4}")
        for raw in all_names:
            raw = str(raw or "").strip()
            if not raw:
                continue
            if raw not in s["names"]:
                s["names"].append(raw)
            nk = norm_name(raw)
            if nk:
                aliases.add((nk, raw, name_kind(raw), star_key))
            sp = star_part(raw)
            if sp and sp != raw:
                nk2 = norm_name(sp)
                if nk2:
                    aliases.add((nk2, sp, name_kind(sp), star_key))
        return s

    def star_records_for(tic, star_name):
        out, seen_p = [], set()
        for rec in (recs_by_tic.get(tic, []) if tic else []):
            if rec["path"] not in seen_p:
                seen_p.add(rec["path"])
                out.append(rec)
        nk = norm_name(star_name)
        for rec in (recs_by_norm.get(nk, []) if nk else []):
            if rec["path"] not in seen_p:
                seen_p.add(rec["path"])
                out.append(rec)
        out.sort(key=lambda d: (tuple(d.get("completeness") or ()), d.get("path") or ""), reverse=True)
        return out

    def attach_records(star_key, recs, source_list=None):
        for rec in recs:
            ensure_star(
                star_key, name=rec.get("star_name"), tic=rec.get("tic"), kic=rec.get("kic"), epic=rec.get("epic"),
                gaia_dr3=rec.get("gaia_dr3"), gaia_dr4=rec.get("gaia_dr4"), names=rec.get("names") or (),
                ra=rec.get("ra"), dec=rec.get("dec"), pmra=rec.get("pmra"), pmdec=rec.get("pmdec"),
                tess_mag=rec.get("tess_mag"), g_mag=rec.get("g_mag"), ks_mag=rec.get("ks_mag"),
                teff=rec.get("teff"), radius=rec.get("radius"), mass=rec.get("mass"), density=rec.get("density"),
                logg=rec.get("logg"), distance_pc=rec.get("distance_pc"), extinction_v=rec.get("extinction_v"),
                companion_state=rec.get("companion_state"), companion_why=rec.get("companion_why"),
                record_path=rec["path"], source_list=source_list or rec.get("folder_kind"),
            )

    # First ensure every record star exists (even if no pool is given)
    for rec in records:
        sk = _star_key_of(rec.get("tic"), rec.get("kic"), rec.get("epic"), rec.get("star_name"))
        attach_records(sk, [rec], rec.get("folder_kind"))

    candidates = {}    # signal_id -> dict
    cand_steps = {}    # signal_id -> {step_name: dict}
    new_transitions = []
    bulk_handled = set()

    def add_steps_from_rec(sig_id, rec, nn):
        st = cand_steps.setdefault(sig_id, {})
        for k, s in (rec.get("steps") or {}).items():
            step_name, _, step_nn = k.partition(" ")
            if step_nn and nn and step_nn != nn:
                continue
            if step_nn and not nn:
                continue
            cur = st.get(step_name)
            c_sha = _commit(s.get("commit"))
            if cur is None or (s.get("at") or "") > (cur.get("at") or "") or (not cur.get("commit_sha") and c_sha):
                st[step_name] = dict(step=step_name, state=s.get("state"), commit_sha=c_sha, at=s.get("at"), seconds=s.get("seconds"), digest=s.get("digest"), why=s.get("why"))

    def add_steps_from_bulk(sig_id, line):
        st = cand_steps.setdefault(sig_id, {})
        for k, info in (line.get("steps") or {}).items():
            step_name = k.split()[0]
            if isinstance(info, dict):
                cur = st.get(step_name)
                c_sha = _commit(info.get("commit"))
                if cur is None or (info.get("at") or "") > (cur.get("at") or "") or (not cur.get("commit_sha") and c_sha):
                    st[step_name] = dict(step=step_name, state=info.get("state"), commit_sha=c_sha, at=info.get("at"), seconds=None, digest=None, why=None)
        if line.get("stage"):
            stage_key = line["stage"]
            if stage_key not in st:
                st[stage_key] = dict(step=stage_key, state=line.get("end"), commit_sha=_commit(line.get("commit")), at=line.get("at"), seconds=None, digest=None, why=line.get("why"))

    # 5. Build candidates from pool (signals.csv & out.csv), merging same-star same-period aliases (e.g. KOI + TIC) into ONE row
    pool_alias_map = {}    # pool_signal_id -> (canonical_signal_id, pool_kind)
    resolved_pool = []
    bulk_stars = set()
    for sig_id, pkind, row in pool_rows:
        tic = _digits(row.get("tic"))
        kic = _digits(row.get("kic"))
        sname = star_part(sig_id)
        epic = _digits(sname) if sname.upper().startswith("EPIC") else ""
        recs = star_records_for(tic, sname)
        if not tic and recs and recs[0].get("tic"):
            tic = recs[0]["tic"]
        sk = _star_key_of(tic, kic, epic, sname)
        if sig_id in bulk_lines_by_sig:
            bulk_stars.add(sk)
        resolved_pool.append((sig_id, pkind, row, tic, kic, epic, sname, recs, sk, _num(row.get("period_days"))))
    for sig_b, blist in bulk_lines_by_sig.items():
        if blist:
            t_b = _digits(blist[-1].get("tic"))
            if t_b:
                bulk_stars.add(f"TIC {t_b}")

    # Merge duplicate pool rows that resolve to the same star_key and same period (Decision 2: KOI + TIC = one row with both names)
    src_rank = {"TOI": 0, "CTOI": 1, "K2": 2, "KOI": 3}
    resolved_pool.sort(key=lambda item: (
        0 if item[0] in bulk_lines_by_sig else 1,
        0 if item[1] == "out" else 1,
        src_rank.get((item[2].get("source") or "").upper(), 9),
        item[0],
    ))
    merged_groups = []    # [(canonical_item, [dup_items])]
    groups_by_star = collections.defaultdict(list)
    merged_pool_dups = 0
    for item in resolved_pool:
        sig_id, pkind, row, tic, kic, epic, sname, recs, sk, listed_p = item
        hit_grp = None
        if listed_p:
            for grp in groups_by_star[sk]:
                gp = grp[0][9]
                if gp and same_period(listed_p, gp):
                    hit_grp = grp
                    break
        if hit_grp is not None:
            hit_grp[1].append(item)
            merged_pool_dups += 1
        else:
            grp = (item, [])
            merged_groups.append(grp)
            groups_by_star[sk].append(grp)

    for canon, dups in merged_groups:
        sig_id, pkind, row, tic, kic, epic, sname, recs, sk, listed_p = canon
        pool_alias_map[sig_id] = (sig_id, pkind)
        dup_names = []
        combined_blines = list(bulk_lines_by_sig.get(sig_id, []))
        for d in dups:
            dsig, dpkind, drow, dtic, dkic, depic, dsname, drecs, _, _ = d
            pool_alias_map[dsig] = (sig_id, dpkind)
            dup_names.append(dsig)
            if dsname and dsname != sname:
                dup_names.append(dsname)
            if not kic and dkic:
                kic = dkic
            if not epic and depic:
                epic = depic
            for bl in bulk_lines_by_sig.get(dsig, []):
                combined_blines.append(bl)
            if not recs and drecs:
                recs = drecs
        combined_blines.sort(key=lambda b: b.get("at") or "")
        also = [x.strip() for x in (row.get("also") or "").split() if x.strip()]
        ensure_star(
            sk, name=sname, tic=tic, kic=kic, epic=epic,
            names=[sname, sig_id, *also, *dup_names],
            ra=_num(row.get("ra")), dec=_num(row.get("dec")),
            pmra=_num(row.get("pmra")), pmdec=_num(row.get("pmdec")),
            tess_mag=_num(row.get("tess_mag")), radius=_num(row.get("star_radius")),
            source_list="pool" if pkind == "pool" else "out",
        )
        if recs:
            attach_records(sk, recs)

        blines = combined_blines
        last_b = _pick_last_bulk(blines) if blines else None
        b_num = last_b.get("number") if last_b else None

        best_rec, rec_sig = _best_rec_signal(recs, sig_id, listed_p, b_num)

        # Determine initial state & details (Decision 2: states belong to signals, not stars)
        state, stage, state_source = "LISTED", "listed", "pool"
        waits_for = stop_rule = stop_val = stop_lim = stop_room = stop_why = failed_rules = None
        settled_kind = settled_by = earlier_work = None
        bulk_end = last_commit = last_at = None

        if pkind == "out":
            # Check all out.csv rows in this merged signal group for contradicting verdicts (CONFIRMED/VALIDATED vs FALSE POSITIVE)
            out_verdicts = []
            for item_x in (canon, *dups):
                if item_x[1] != "out":
                    continue
                rsn = (item_x[2].get("reason") or "").strip().upper()
                wh = (item_x[2].get("who") or "").strip()
                knd = "planet" if rsn in ("CONFIRMED", "VALIDATED") else "false" if rsn == "FALSE POSITIVE" else "disagree" if rsn == "DISAGREE" else "ours" if rsn == "OURS" else (rsn.lower() or "other")
                out_verdicts.append((item_x[0], rsn, wh, knd))
            out_kinds = {k for _, _, _, k in out_verdicts}
            reason = (row.get("reason") or "").strip().upper()
            who_str = (row.get("who") or "").strip()
            state_source = "out.csv"
            if "planet" in out_kinds and "false" in out_kinds:
                both = " vs ".join(f"{s_}: {r_} ({w_})" if w_ else f"{s_}: {r_}" for s_, r_, w_, _ in out_verdicts)
                state, stage, state_source, settled_kind, settled_by, earlier_work = "CONTRADICTED", "listed", "out.csv (contradicted)", "contradicted", both, both
            elif reason in ("CONFIRMED", "VALIDATED"):
                state, stage, settled_kind, settled_by, earlier_work = "SETTLED ELSEWHERE", "listed", "planet", who_str, f"{reason}: {who_str}"
            elif reason == "FALSE POSITIVE":
                state, stage, settled_kind, settled_by, earlier_work = "SETTLED ELSEWHERE", "listed", "false", who_str, f"{reason}: {who_str}"
            elif reason == "DISAGREE":
                state, stage, waits_for, settled_kind, settled_by, earlier_work = "WAITS", "listed", "person: sources disagree", "disagree", who_str, f"DISAGREE: {who_str}"
            elif reason == "OURS":
                wup = who_str.upper()
                state = "PUBLISHED PLANET" if "PUBLISHED" in wup else "IN BATCH" if ("SUBMITTED" in wup or "READY" in wup) else "VALIDATED"
                stage = "published" if state == "PUBLISHED PLANET" else "batch"
                state_source = "out.csv (registry)"
            else:
                state, stage, settled_kind, settled_by = "SETTLED ELSEWHERE", "listed", reason.lower() or "other", who_str
        elif last_b is not None:
            state, stage, stop_rule, stop_val, stop_lim, stop_room, stop_why, failed_rules, settled_kind, settled_by, waits_for = _classify_bulk_stop(last_b, rec_sig)
            state_source = "bulk"
            bulk_end = last_b.get("end")
            last_commit = _commit(last_b.get("commit"))
            last_at = last_b.get("at")
            if last_b.get("earlier_work"):
                earlier_work = last_b["earlier_work"]
            # Record historical bulk.jsonl transitions in order, using previous state if already known
            bulk_handled.add(sig_id)
            prev_b = None
            init_old = prev_states[sig_id][0] if sig_id in prev_states else (latest_trans_by_sig[sig_id][0] if sig_id in latest_trans_by_sig else "LISTED")
            for bi, bl in enumerate(blines):
                bs, bst, _, _, _, _, bwhy, _, _, bsb, bwf = _classify_bulk_stop(bl, rec_sig)
                raw_at = bl.get("at")
                b_at = raw_at or now_ts
                b_ver = _commit(bl.get("commit")) or ""
                key_t = (sig_id, b_at, bs, bst or "", b_ver)
                triple = (bs, bst or "", b_ver)
                is_last = bi == len(blines) - 1
                already = key_t in recorded_trans or (
                    not raw_at and (
                        (is_last and latest_trans_by_sig.get(sig_id) == triple)
                        or (not is_last and triple in existing_trans_triples.get(sig_id, ()))
                    )
                )
                if prev_b != (bs, bst, b_ver) and not already:
                    new_transitions.append((b_at, sig_id, prev_b[0] if prev_b else init_old, bs, bst, (bwhy or bwf or bsb or "")[:240], b_ver or None, bl.get("_source") or "bulk.jsonl"))
                    recorded_trans.add(key_t)
                    latest_trans_by_sig[sig_id] = triple
                    existing_trans_triples[sig_id].add(triple)
                prev_b = (bs, bst, b_ver)
        elif best_rec is not None:
            sig_nn = (rec_sig or {}).get("nn")
            st_keys = set((best_rec.get("steps") or {}).keys())
            my_sig_steps = bool(sig_nn and any(k.endswith(" "+sig_nn) for k in st_keys))
            if rec_sig and rec_sig.get("verdict"):
                v = rec_sig["verdict"]
                state_source = "record"
                if v == "VALIDATED":
                    state, stage = "VALIDATED", "earlier"
                elif v == "UNDECIDED":
                    state, stage, waits_for = "WAITS", "earlier", _classify_waits("earlier", "", best_rec.get("open_parts"))
                elif v == "TO BE EXPLAINED":
                    state, stage, waits_for = "WAITS", "earlier", "to be explained"
                else:
                    state, stage = "STOPPED", "earlier"
                    failed_rules = [dict(stage="earlier", rule=fr.get("rule") or f"verdict: {v}", value=fr.get("value"), limit=fr.get("limit"), better=fr.get("better") or "none", room=fr.get("room"), why=fr.get("why") or "") for fr in (rec_sig.get("failed_rules") or [])] or [dict(stage="earlier", rule=f"verdict: {v}", value=None, limit=None, better="none", room=None, why="")]
                    stop_rule, stop_val, stop_lim, stop_room, stop_why = failed_rules[0]["rule"], failed_rules[0]["value"], failed_rules[0]["limit"], failed_rules[0]["room"], failed_rules[0]["why"]
            elif my_sig_steps or (rec_sig and rec_sig.get("has_planet")):
                state = "IN WORK"
                stage = "odds" if (sig_nn and f"fpp {sig_nn}" in st_keys) else "gates" if (sig_nn and f"followup {sig_nn}" in st_keys) else "measured"
                state_source = "record"
            elif best_rec.get("has_steps_file") and sk not in bulk_stars:
                state = "IN WORK"
                stage = "period" if ("explain" in st_keys or "settle" in st_keys) else "star" if "star" in st_keys else "light"
                state_source = "record"
            else:
                state, stage, state_source = "LISTED", "identity", "pool+record"

        # Assemble measurements (prefer measured record > bulk line > pool CSV)
        b_settle = (last_b or {}).get("settle") or {}
        our_period = (rec_sig or {}).get("our_period") or (_num(b_settle.get("period")) if b_settle.get("state") in ("SETTLED", "CORRECTED") else None)
        epoch = (rec_sig or {}).get("epoch") or _num((last_b or {}).get("epoch")) or _num(b_settle.get("epoch")) or _num(row.get("epoch_bjd"))
        hours = (rec_sig or {}).get("hours") or _num((last_b or {}).get("hours")) or _num(b_settle.get("hours")) or _num(row.get("hours"))
        depth = (rec_sig or {}).get("depth_ppm") or _num((last_b or {}).get("depth_ppm")) or _num(b_settle.get("depth_ppm")) or _num(row.get("depth_ppm"))
        radius = (rec_sig or {}).get("radius") or _num((last_b or {}).get("radius")) or _num(row.get("radius_earth"))
        transits = (rec_sig or {}).get("transits") or _int((last_b or {}).get("transits")) or _int(row.get("transits_mission"))

        lc_kind = (best_rec or {}).get("light_kind") or (last_b or {}).get("rests_on")
        lc_curves = (best_rec or {}).get("light_curves") or _int((last_b or {}).get("light_curves"))
        lc_files = (best_rec or {}).get("light_files") or []
        lc_sum = (best_rec or {}).get("light_sum") or (last_b or {}).get("light_sum")

        fpp = (rec_sig or {}).get("fpp") if (rec_sig or {}).get("fpp") is not None else _num((last_b or {}).get("fpp"))
        fpp_plain = (rec_sig or {}).get("fpp_plain") if (rec_sig or {}).get("fpp_plain") is not None else _num((last_b or {}).get("fpp_plain"))
        fpp_used = (rec_sig or {}).get("fpp_used") if (rec_sig or {}).get("fpp_used") is not None else _num((last_b or {}).get("fpp_used"))
        fpp_upper = (rec_sig or {}).get("fpp_upper_95") if (rec_sig or {}).get("fpp_upper_95") is not None else _num((last_b or {}).get("fpp_upper_95"))
        nfpp = (rec_sig or {}).get("nfpp") if (rec_sig or {}).get("nfpp") is not None else _num((last_b or {}).get("nfpp_corrected"))
        nfpp_plain = (rec_sig or {}).get("nfpp_plain") if (rec_sig or {}).get("nfpp_plain") is not None else _num((last_b or {}).get("nfpp"))
        verdict_word = (rec_sig or {}).get("verdict") or (last_b or {}).get("verdict")
        pixels_word = (rec_sig or {}).get("pixels_word") or (last_b or {}).get("pixels_word")
        if not earlier_work and best_rec and best_rec.get("prior_summary"):
            earlier_work = best_rec["prior_summary"]

        nn = (rec_sig or {}).get("nn") or b_num
        for rec in recs:
            add_steps_from_rec(sig_id, rec, nn)
        if last_b:
            add_steps_from_bulk(sig_id, last_b)
        if not last_at and sig_id in cand_steps:
            last_at = max((s.get("at") or "" for s in cand_steps[sig_id].values()), default=None) or None
        if not last_commit and sig_id in cand_steps:
            commits = [s["commit_sha"] for s in sorted(cand_steps[sig_id].values(), key=lambda x: x.get("at") or "") if s.get("commit_sha")]
            last_commit = commits[-1] if commits else None

        sig_names = list(dict.fromkeys([sig_id, *also, *dup_names, *((rec_sig or {}).get("names") or ())]))
        candidates[sig_id] = dict(
            signal_id=sig_id, star_key=sk, tic=tic, kic=kic, nn=nn,
            names=sig_names, source=row.get("source") or "", pool_kind=pkind,
            listed_period=listed_p, our_period=our_period, epoch_bjd=epoch, duration_hours=hours,
            depth_ppm=depth, radius_earth=radius, transits=transits,
            light_kind=lc_kind, light_curves=lc_curves, light_files=lc_files, light_sum=lc_sum,
            stage=stage, state=state, state_source=state_source,
            waits_for=waits_for, stop_rule=stop_rule, stop_value=stop_val, stop_limit=stop_lim, stop_room=stop_room,
            stop_why=stop_why, failed_rules=failed_rules,
            settled_kind=settled_kind, settled_by=settled_by,
            fpp=fpp, fpp_plain=fpp_plain, fpp_used=fpp_used, fpp_upper_95=fpp_upper,
            fpp_m1=None, fpp_m20=None,
            nfpp=nfpp, nfpp_plain=nfpp_plain,
            verdict=verdict_word, pixels_word=pixels_word, earlier_work=earlier_work,
            last_commit=last_commit, last_at=last_at, bulk_end=bulk_end,
            batch=None, doi=None, page=None,
            record_path=best_rec["path"] if best_rec else None,
            registry_note=row.get("registry") or None,
            _rec_wf=(rec_sig or {}).get("waits_for_candidates") or (last_b or {}).get("waits_for_candidates"),
            _rec_cf=(rec_sig or {}).get("family_confirmed") or (last_b or {}).get("family_confirmed"),
        )

    # 6. Add any unlisted / extra signals from bulk.jsonl not in pool
    unlisted_count = 0
    for sig_id, blines in bulk_lines_by_sig.items():
        if sig_id in candidates or sig_id in pool_alias_map:
            continue
        unlisted_count += 1
        last_b = _pick_last_bulk(blines)
        tic = _digits(last_b.get("tic"))
        sname = last_b.get("star") or star_part(sig_id)
        recs = star_records_for(tic, sname)
        sk = _star_key_of(tic, None, None, sname)
        ensure_star(sk, name=sname, tic=tic, names=[sname, sig_id], source_list="bulk")
        if recs:
            attach_records(sk, recs)
        b_settle = last_b.get("settle") or {}
        best_rec, rec_sig = _best_rec_signal(recs, sig_id, _num(b_settle.get("period")), last_b.get("number"))
        state, stage, stop_rule, stop_val, stop_lim, stop_room, stop_why, failed_rules, settled_kind, settled_by, waits_for = _classify_bulk_stop(last_b, rec_sig)
        nn = (rec_sig or {}).get("nn") or last_b.get("number")
        for rec in recs:
            add_steps_from_rec(sig_id, rec, nn)
        add_steps_from_bulk(sig_id, last_b)
        candidates[sig_id] = dict(
            signal_id=sig_id, star_key=sk, tic=tic, kic="", nn=nn,
            names=[sig_id], source="unlisted" if last_b.get("found_by") == FOUND_BY_EXPLAIN else "bulk", pool_kind="unlisted",
            listed_period=None, our_period=(rec_sig or {}).get("our_period") or _num(b_settle.get("period")),
            epoch_bjd=(rec_sig or {}).get("epoch") or _num(b_settle.get("epoch")),
            duration_hours=(rec_sig or {}).get("hours") or _num(b_settle.get("hours")),
            depth_ppm=(rec_sig or {}).get("depth_ppm") or _num(b_settle.get("depth_ppm")),
            radius_earth=(rec_sig or {}).get("radius") or _num(last_b.get("radius")),
            transits=(rec_sig or {}).get("transits") or _int(last_b.get("transits")),
            light_kind=(best_rec.get("light_kind") if best_rec else None) or last_b.get("rests_on"),
            light_curves=(best_rec.get("light_curves") if best_rec else None) or _int(last_b.get("light_curves")),
            light_files=best_rec.get("light_files", []) if best_rec else [],
            light_sum=(best_rec.get("light_sum") if best_rec else None) or last_b.get("light_sum"),
            stage=stage, state=state, state_source="bulk",
            waits_for=waits_for, stop_rule=stop_rule, stop_value=stop_val, stop_limit=stop_lim, stop_room=stop_room,
            stop_why=stop_why, failed_rules=failed_rules, settled_kind=settled_kind, settled_by=settled_by,
            fpp=(rec_sig or {}).get("fpp") or _num(last_b.get("fpp")),
            fpp_plain=(rec_sig or {}).get("fpp_plain") or _num(last_b.get("fpp_plain")),
            fpp_used=(rec_sig or {}).get("fpp_used") or _num(last_b.get("fpp_used")),
            fpp_upper_95=(rec_sig or {}).get("fpp_upper_95") or _num(last_b.get("fpp_upper_95")),
            fpp_m1=None, fpp_m20=None,
            nfpp=(rec_sig or {}).get("nfpp") or _num(last_b.get("nfpp_corrected")),
            nfpp_plain=(rec_sig or {}).get("nfpp_plain") or _num(last_b.get("nfpp")),
            verdict=(rec_sig or {}).get("verdict") or last_b.get("verdict"),
            pixels_word=(rec_sig or {}).get("pixels_word") or last_b.get("pixels_word"),
            earlier_work=last_b.get("earlier_work") or (best_rec.get("prior_summary") if best_rec else None),
            last_commit=_commit(last_b.get("commit")) or next((s["commit_sha"] for s in sorted(cand_steps.get(sig_id, {}).values(), key=lambda x: x.get("at") or "", reverse=True) if s.get("commit_sha")), None), last_at=last_b.get("at"), bulk_end=last_b.get("end"),
            batch=None, doi=None, page=None,
            record_path=best_rec["path"] if best_rec else None, registry_note=None,
            _rec_wf=(rec_sig or {}).get("waits_for_candidates") or last_b.get("waits_for_candidates"),
            _rec_cf=(rec_sig or {}).get("family_confirmed") or last_b.get("family_confirmed"),
        )

    # 7. Merge own registry of the old pipeline (read-only src_registry; Decision 5: published numbers & fpp_m1/fpp_m20 named)
    cands_by_tic = collections.defaultdict(list)
    for c in candidates.values():
        if c["tic"]:
            cands_by_tic[c["tic"]].append(c)

    reg_added = 0
    reg_matched = 0
    registry_link_map = {}    # planet_id -> candidate signal_id
    for reg in reg_rows:
        tic = _digits(reg.get("tic"))
        p_d = _num(reg.get("period_d"))
        label = (reg.get("toi_label") or reg.get("prospective_ctoi") or f"TIC {tic}").strip()
        r_state, r_stage, r_stop = _registry_state(reg)
        reg_note = f"{label} ({reg.get('wave_id')}: {reg.get('wave_status')}/{reg.get('novelty_class')})"
        reg_m1, reg_m20 = _num(reg.get("fpp_m1")), _num(reg.get("fpp_m20"))
        reg_rp = _num(reg.get("rp_rearth"))
        is_pub_state = r_state in ("PUBLISHED PLANET", "PUBLISHED CANDIDATE")

        matches = [c for c in cands_by_tic.get(tic, ()) if p_d and (c["listed_period"] or c["our_period"]) and same_period(p_d, c["listed_period"] or c["our_period"])]
        matches.sort(key=lambda c: (0 if (c["pool_kind"] == "out" and "registry" in (c["state_source"] or "")) else 1 if norm_name(label) in {norm_name(n) for n in c["names"]} else 2, abs((c["listed_period"] or c["our_period"])/p_d-1)))
        hit = matches[0] if matches else None

        recs = star_records_for(tic, star_part(label))
        if hit is not None:
            reg_matched += 1
            registry_link_map[reg["id"]] = hit["signal_id"]
            if label not in hit["names"]:
                hit["names"].append(label)
            if reg.get("prospective_ctoi") and reg["prospective_ctoi"] not in hit["names"]:
                hit["names"].append(reg["prospective_ctoi"])
            hit["registry_note"] = reg_note
            ensure_star(hit["star_key"], name=star_part(label) if not label.startswith("TIC ") else None, tic=tic, names=[label, reg.get("prospective_ctoi") or ""], distance_pc=_num(reg.get("dist_pc")), teff=_num(reg.get("teff_k")), mass=_num(reg.get("stellar_mass_msun")), source_list="registry")
            if r_state is not None:
                hit["state"] = r_state
                hit["stage"] = r_stage
                hit["state_source"] = "exoplanet_registry.db"
                hit["batch"] = reg.get("wave_id")
                hit["doi"] = reg.get("zenodo_doi") if is_pub_state else None
                hit["page"] = reg.get("skydex_url") if is_pub_state else None
                if r_stop is not None:
                    rn, rv, rl, rb, rw = r_stop
                    rv, rl, rb, rrm = _normalize_stop_bound(rv, rl, rb)
                    hit["stop_rule"], hit["stop_value"], hit["stop_limit"], hit["stop_room"], hit["stop_why"] = rn, rv, rl, rrm, rw
                    hit["failed_rules"] = [dict(stage=r_stage, rule=rn, value=rv, limit=rl, better=rb, room=rrm, why=rw[:200])]
                if p_d is not None:
                    hit["our_period"] = p_d
                if reg_rp is not None:
                    hit["radius_earth"] = reg_rp    # published radius overrides pre-validation out.csv radius
                if _num(reg.get("t0_bjd")) is not None and hit["epoch_bjd"] is None:
                    hit["epoch_bjd"] = _num(reg.get("t0_bjd"))
                if reg_m1 is not None:
                    hit["fpp_m1"] = reg_m1
                if reg_m20 is not None:
                    hit["fpp_m20"] = reg_m20
                if hit["fpp"] is None:
                    hit["fpp"] = reg_m1 if reg_m1 is not None else reg_m20
                if hit["fpp_used"] is None:
                    hit["fpp_used"] = reg_m20 if reg_m20 is not None else reg_m1
                if not hit["last_at"]:
                    hit["last_at"] = reg.get("pub_date") or reg.get("created_date")
            if recs:
                attach_records(hit["star_key"], recs)
                brec, rs = _best_rec_signal(recs, label, p_d)
                if rs:
                    if not hit["record_path"] and brec:
                        hit["record_path"] = brec["path"]
                    for ck, rk in (("fpp", "fpp"), ("fpp_plain", "fpp_plain"), ("fpp_used", "fpp_used"), ("fpp_upper_95", "fpp_upper_95"), ("nfpp", "nfpp"), ("nfpp_plain", "nfpp_plain"), ("pixels_word", "pixels_word"), ("verdict", "verdict"), ("transits", "transits"), ("depth_ppm", "depth_ppm"), ("duration_hours", "hours"), ("epoch_bjd", "epoch")):
                        if hit[ck] is None and rs.get(rk) is not None:
                            hit[ck] = rs[rk]
                    if not hit.get("_rec_wf") and rs.get("waits_for_candidates"):
                        hit["_rec_wf"] = rs["waits_for_candidates"]
                    if not hit.get("_rec_cf") and rs.get("family_confirmed"):
                        hit["_rec_cf"] = rs["family_confirmed"]
                    if not hit["light_sum"] and brec and brec.get("light_sum"):
                        hit["light_kind"], hit["light_curves"], hit["light_files"], hit["light_sum"] = brec["light_kind"], brec["light_curves"], brec["light_files"], brec["light_sum"]
                    if brec:
                        add_steps_from_rec(hit["signal_id"], brec, rs.get("nn"))
        else:
            reg_added += 1
            sig_id = label if label not in candidates else f"{label} (reg#{reg['id']})"
            registry_link_map[reg["id"]] = sig_id
            sname = star_part(label)
            sk = _star_key_of(tic, None, None, sname)
            ensure_star(sk, name=sname, tic=tic, names=[sname, label, reg.get("prospective_ctoi") or ""], distance_pc=_num(reg.get("dist_pc")), teff=_num(reg.get("teff_k")), mass=_num(reg.get("stellar_mass_msun")), source_list="registry")
            if recs:
                attach_records(sk, recs)
            brec, rs = _best_rec_signal(recs, label, p_d)
            ws = (reg.get("wave_status") or "").upper()
            nc = (reg.get("novelty_class") or "").upper()
            sval = slim = sroom = None
            if r_state is not None:
                st_, stg_ = r_state, r_stage
                if r_stop is not None:
                    rn, rv, rl, rb, rw = r_stop
                    sval, slim, rb, sroom = _normalize_stop_bound(rv, rl, rb)
                    srule, swhy = rn, rw
                    fr = [dict(stage=r_stage, rule=rn, value=sval, limit=slim, better=rb, room=sroom, why=rw[:200])]
                else:
                    srule = swhy = fr = None
            elif nc == "PARKED" or ws == "ARCHIVED":
                stated = reg_m20 if reg_m20 is not None else reg_m1
                st_, stg_ = "STOPPED", "earlier"
                if stated is not None and stated >= verdict.FPP:
                    srule = f"the chance of another cause is below {verdict.FPP}"
                    sval, slim, sb, sroom = _normalize_stop_bound(stated, verdict.FPP, "below")
                    swhy = f"registry ({nc or ws}): old odds FPP={stated:.4g} >= {verdict.FPP}"
                    fr = [dict(stage="earlier", rule=srule, value=sval, limit=slim, better=sb, room=sroom, why=swhy[:200])]
                else:
                    srule = f"registry: {nc or ws}"
                    swhy = (reg.get("notes") or f"{ws}/{nc}")[:300]
                    fr = [dict(stage="earlier", rule=srule, value=None, limit=None, better="none", room=None, why=swhy[:200])]
            else:
                st_, stg_, srule, swhy, fr = "IN WORK", "earlier", None, (reg.get("notes") or ws)[:300], None
            if brec and rs:
                add_steps_from_rec(sig_id, brec, rs.get("nn"))
            c = dict(
                signal_id=sig_id, star_key=sk, tic=tic, kic="", nn=(rs or {}).get("nn"),
                names=list(dict.fromkeys([label, *(x for x in (reg.get("prospective_ctoi"),) if x), *((rs or {}).get("names") or ())])),
                source="registry", pool_kind="registry",
                listed_period=p_d, our_period=(rs or {}).get("our_period") or p_d,
                epoch_bjd=(rs or {}).get("epoch") or _num(reg.get("t0_bjd")),
                duration_hours=(rs or {}).get("hours"), depth_ppm=(rs or {}).get("depth_ppm"),
                radius_earth=reg_rp if (r_state is not None and reg_rp is not None) else ((rs or {}).get("radius") or reg_rp),
                transits=(rs or {}).get("transits"),
                light_kind=(brec.get("light_kind") if brec else None),
                light_curves=(brec.get("light_curves") if brec else None),
                light_files=(brec.get("light_files", []) if brec else []),
                light_sum=(brec.get("light_sum") if brec else None),
                stage=stg_, state=st_, state_source="exoplanet_registry.db",
                waits_for=None, stop_rule=srule, stop_value=sval, stop_limit=slim, stop_room=sroom,
                stop_why=swhy, failed_rules=fr, settled_kind=None, settled_by=None,
                fpp=(rs or {}).get("fpp") if (rs or {}).get("fpp") is not None else (reg_m1 if reg_m1 is not None else reg_m20),
                fpp_plain=(rs or {}).get("fpp_plain"),
                fpp_used=(rs or {}).get("fpp_used") if (rs or {}).get("fpp_used") is not None else (reg_m20 if reg_m20 is not None else reg_m1),
                fpp_upper_95=(rs or {}).get("fpp_upper_95"),
                fpp_m1=reg_m1, fpp_m20=reg_m20,
                nfpp=(rs or {}).get("nfpp"),
                nfpp_plain=(rs or {}).get("nfpp_plain"),
                verdict=(rs or {}).get("verdict"),
                pixels_word=(rs or {}).get("pixels_word"),
                earlier_work=(brec.get("prior_summary") if brec else None),
                last_commit=None, last_at=reg.get("pub_date") or reg.get("created_date"), bulk_end=None,
                batch=reg.get("wave_id"), doi=reg.get("zenodo_doi") if is_pub_state else None,
                page=reg.get("skydex_url") if is_pub_state else None,
                record_path=brec["path"] if brec else None,
                registry_note=reg_note,
                _rec_wf=(rs or {}).get("waits_for_candidates"),
                _rec_cf=(rs or {}).get("family_confirmed"),
            )
            candidates[sig_id] = c
            if tic:
                cands_by_tic[tic].append(c)

    # 8. Include any record-only signals (e.g. standalone `ours` records in synthetic tests without pool)
    for rec in records:
        if rec["folder_kind"] != "ours":
            continue
        tic = rec.get("tic") or ""
        sk = _star_key_of(tic, rec.get("kic"), rec.get("epic"), rec.get("star_name"))
        for nn, rs in (rec.get("signals") or {}).items():
            p_d = rs.get("our_period") or rs.get("listed_period") or rs.get("period")
            if tic and p_d and any(same_period(p_d, c["listed_period"] or c["our_period"]) for c in cands_by_tic.get(tic, ()) if c["listed_period"] or c["our_period"]):
                continue
            sig_id = rs.get("name") or f"{rec['star_name']}.{nn}"
            if sig_id in candidates:
                continue
            v = rs.get("verdict")
            if v == "VALIDATED":
                st_, stg_, wf, srule, sv, sl, sr, swhy, fr = "VALIDATED", "earlier", None, None, None, None, None, None, None
            elif v == "UNDECIDED":
                st_, stg_, wf, srule, sv, sl, sr, swhy, fr = "WAITS", "earlier", _classify_waits("earlier", "", rec.get("open_parts")), None, None, None, None, None, None
            elif v == "TO BE EXPLAINED":
                st_, stg_, wf, srule, sv, sl, sr, swhy, fr = "WAITS", "earlier", "to be explained", None, None, None, None, None, None
            elif v in ("CANDIDATE", "FALSE POSITIVE"):
                fr = [dict(stage="earlier", rule=x.get("rule") or f"verdict: {v}", value=x.get("value"), limit=x.get("limit"), better=x.get("better") or "none", room=x.get("room"), why=x.get("why") or "") for x in (rs.get("failed_rules") or [])] or [dict(stage="earlier", rule=f"verdict: {v}", value=None, limit=None, better="none", room=None, why="")]
                f0 = fr[0]
                st_, stg_, wf, srule, sv, sl, sr, swhy = "STOPPED", "earlier", None, f0["rule"], f0["value"], f0["limit"], f0["room"], f0["why"]
            else:
                st_, stg_, wf, srule, sv, sl, sr, swhy, fr = "IN WORK" if rec.get("has_steps_file") else "LISTED", "measured" if rs.get("has_planet") else "light", None, None, None, None, None, None, None
            add_steps_from_rec(sig_id, rec, nn)
            st_map = cand_steps.get(sig_id, {})
            commits = [s["commit_sha"] for s in sorted(st_map.values(), key=lambda x: x.get("at") or "") if s.get("commit_sha")]
            last_at = max((s.get("at") or "" for s in st_map.values()), default=None) or None
            c = dict(
                signal_id=sig_id, star_key=sk, tic=tic, kic=rec.get("kic") or "", nn=nn,
                names=rs.get("names") or [sig_id], source=rs.get("listed_by") or "ours", pool_kind="ours",
                listed_period=rs.get("listed_period"), our_period=rs.get("our_period"),
                epoch_bjd=rs.get("epoch"), duration_hours=rs.get("hours"), depth_ppm=rs.get("depth_ppm"),
                radius_earth=rs.get("radius"), transits=rs.get("transits"),
                light_kind=rec.get("light_kind"), light_curves=rec.get("light_curves"),
                light_files=rec.get("light_files", []), light_sum=rec.get("light_sum"),
                stage=stg_, state=st_, state_source="record",
                waits_for=wf, stop_rule=srule, stop_value=sv, stop_limit=sl, stop_room=sr,
                stop_why=swhy, failed_rules=fr, settled_kind=None, settled_by=None,
                fpp=rs.get("fpp"), fpp_plain=rs.get("fpp_plain"), fpp_used=rs.get("fpp_used"), fpp_upper_95=rs.get("fpp_upper_95"),
                fpp_m1=None, fpp_m20=None,
                nfpp=rs.get("nfpp"), nfpp_plain=rs.get("nfpp_plain"),
                verdict=v, pixels_word=rs.get("pixels_word"), earlier_work=rec.get("prior_summary"),
                last_commit=commits[-1] if commits else None, last_at=last_at, bulk_end=None,
                batch=None, doi=None, page=None, record_path=rec["path"], registry_note=None,
                _rec_wf=rs.get("waits_for_candidates"),
                _rec_cf=rs.get("family_confirmed"),
            )
            candidates[sig_id] = c
            if tic:
                cands_by_tic[tic].append(c)

    # 8b. Store only what verdict.judge() wrote for candidate marks and confirmed partners (never calculate factors in ledger.py).
    # Re-judge through verdict.star_signals() whenever a star has multiple folders or siblings, clearing any mark that no longer holds.
    cands_by_star = collections.defaultdict(list)
    for c in candidates.values():
        cands_by_star[c["star_key"]].append(c)
    for c in candidates.values():
        wf = c.pop("_rec_wf", None)
        cf = c.pop("_rec_cf", None)
        c_fpp = max((x for x in (c["fpp"], c.get("fpp_plain")) if x is not None), default=None)
        if c["state"] not in CLOSED_MARK_STATES and c.get("verdict") != "FALSE POSITIVE" and c["record_path"] and c["nn"] and verdict.needs_family(c_fpp, c["fpp_upper_95"]):
            s_rpaths = (stars.get(c["star_key"]) or {}).get("record_paths") or []
            r_main = Path(c["record_path"])
            extras = [p for p in s_rpaths if p and os.path.realpath(p) != os.path.realpath(c["record_path"])]
            sibs_star = [s for s in (cands_by_star.get(c["star_key"]) or ()) if s["signal_id"] != c["signal_id"]]
            if wf is not None or extras or sibs_star:
                j_x = _judge_on_disk(r_main, c["nn"], extra_folders=extras, ledger_rows=sibs_star)
                if j_x is not None:
                    wf = j_x.get("waits_for")
                    jo = j_x.get("odds") or {}
                    if jo.get("partners"):
                        cf = dict(partners=jo["partners"], factor=jo["factor"], fpp_alone=jo["alone"], fpp_with_factor=jo["used"], rule_version=jo.get("rule_version") or verdict.FAMILY_RULE_VERSION)
        if wf and (c["state"] in CLOSED_MARK_STATES or c.get("verdict") == "FALSE POSITIVE"):
            wf = None
        if wf and c["state"] == "STOPPED":
            frs = c.get("failed_rules") or []
            allowed_fail = ("the chance of another cause", "that is sure", *verdict.WAITS) + (("the part of known neighbours", "no neighbour can be the source") if wf.get("nfpp_fails") else ())
            if any(not str(fr.get("rule") or "").startswith(allowed_fail) for fr in frs):
                wf = None
        c["family_mark"] = wf.get("mark") if wf else None
        c["family_confirmed"] = ", ".join(cf["partners"]) if (cf and cf.get("partners")) else None
        c["family_confirmed_factor"] = _num(cf.get("factor")) if cf else None
        c["family_factor"] = _num(wf["factor"]) if wf else (_num(cf.get("factor")) if cf else None)
        c["family_fpp_with"] = _num(wf["fpp_with_factor"]) if wf else (_num(cf.get("fpp_with_factor")) if cf else None)
        c["family_rule_version"] = (wf.get("rule_version") if wf else None) or (cf.get("rule_version") if cf else None)
        c["family_json"] = json.dumps({k: v for k, v in (("waits_for", wf), ("confirmed", cf)) if v}) if (wf or cf) else None

    # 9. Record state changes into append-only transition table
    bulk_emitted = {t[1] for t in new_transitions} | bulk_handled
    for sig_id, c in candidates.items():
        cur_sig = (c["state"], c["stage"], c["stop_why"] or c["waits_for"] or c["settled_by"] or "", c["last_commit"] or "")
        cur_triple = (c["state"], c["stage"] or "", c["last_commit"] or "")
        prev = prev_states.get(sig_id)
        if prev is None:
            if sig_id in bulk_emitted:
                continue
            last_tr = latest_trans_by_sig.get(sig_id)
            if last_tr == cur_triple:
                continue
            t_at = c["last_at"] or now_ts
            key_t = (sig_id, t_at, c["state"], c["stage"] or "", c["last_commit"] or "")
            if key_t not in recorded_trans:
                new_transitions.append((t_at, sig_id, last_tr[0] if last_tr else None, c["state"], c["stage"], cur_sig[2][:240], c["last_commit"], c["state_source"]))
                recorded_trans.add(key_t)
        elif prev[0] != cur_sig[0] or prev[1] != cur_sig[1] or (cur_sig[3] and prev[3] != cur_sig[3]):
            t_at = c["last_at"] or now_ts
            key_t = (sig_id, t_at, c["state"], c["stage"] or "", c["last_commit"] or "")
            if key_t not in recorded_trans:
                new_transitions.append((t_at, sig_id, prev[0], c["state"], c["stage"], cur_sig[2][:240], c["last_commit"], c["state_source"]))
                recorded_trans.add(key_t)

    # 10. Write materialized tables cleanly in the same transaction
    for t in ("star", "alias", "candidate", "candidate_step", "candidate_stop", "pool_alias", "registry_link", "book_meta"):
        db.execute(f"delete from {t}")
    db.executemany(
        f"insert into star values({','.join('?'*28)})",
        [(
            s["star_key"], s["name"], s["tic"], s["kic"], s["epic"], s["gaia_dr3"], s["gaia_dr4"],
            json.dumps(s["names"]), s["ra"], s["dec"], s["pmra"], s["pmdec"],
            s["tess_mag"], s["g_mag"], s["ks_mag"], s["teff"], s["radius"], s["mass"], s["density"], s["logg"],
            s["distance_pc"], s["extinction_v"], s["companion_state"], s["companion_why"],
            s["record_path"], json.dumps(s["record_paths"]), ",".join(s["source_lists"]), s["updated_at"],
        ) for s in stars.values()],
    )
    alias_map = {}
    for nk, raw, kind, sk in aliases:
        alias_map.setdefault((nk, sk), (nk, raw, kind, sk))
    db.executemany("insert or replace into alias values(?,?,?,?)", list(alias_map.values()))

    cand_rows, step_rows, stop_rows = [], [], []
    for sig_id, c in candidates.items():
        st_map = cand_steps.get(sig_id, {})
        steps_json = json.dumps({k: {f: v[f] for f in ("state", "commit_sha", "at") if v.get(f) is not None} for k, v in sorted(st_map.items())}) if st_map else None
        cand_rows.append((
            c["signal_id"], c["star_key"], c["tic"], c["kic"], c["nn"],
            json.dumps(c["names"]), c["source"], c["pool_kind"],
            c["listed_period"], c["our_period"], c["epoch_bjd"], c["duration_hours"],
            c["depth_ppm"], c["radius_earth"], c["transits"],
            c["light_kind"], c["light_curves"], json.dumps(c["light_files"]) if c["light_files"] else None, c["light_sum"],
            c["stage"], c["state"], c["state_source"],
            c["waits_for"], c["stop_rule"], c["stop_value"], c["stop_limit"], c["stop_room"],
            c["stop_why"], json.dumps(c["failed_rules"]) if c["failed_rules"] else None,
            c["settled_kind"], c["settled_by"],
            c["fpp"], c["fpp_plain"], c["fpp_used"], c["fpp_upper_95"], c["fpp_m1"], c["fpp_m20"], c["nfpp"], c["nfpp_plain"],
            c["verdict"], c["pixels_word"], c["earlier_work"], steps_json,
            c["last_commit"], c["last_at"], c["bulk_end"],
            c["batch"], c["doi"], c["page"], c["record_path"], c["registry_note"],
            c["family_mark"], c["family_confirmed"], c["family_confirmed_factor"],
            c["family_factor"], c["family_fpp_with"], c["family_rule_version"], c["family_json"],
        ))
        for k, s in st_map.items():
            step_rows.append((sig_id, k, s.get("state"), s.get("commit_sha"), s.get("at"), s.get("seconds"), s.get("digest"), s.get("why")))
        if c["state"] == "STOPPED":
            frs = c.get("failed_rules") or [dict(stage=c["stage"], rule=c["stop_rule"] or c["stage"] or "stopped", value=c["stop_value"], limit=c["stop_limit"], better="none", room=c["stop_room"], why=(c["stop_why"] or "")[:200])]
            for idx, fr in enumerate(frs):
                v, l, b, rm = _normalize_stop_bound(fr.get("value"), fr.get("limit"), fr.get("better") or _rule_better(fr.get("rule")))
                stop_rows.append((sig_id, idx, fr.get("stage") or c["stage"], fr.get("rule") or c["stage"] or "stopped", v, l, b, rm, (fr.get("why") or "")[:200]))
    db.executemany(f"insert into candidate values({','.join('?'*58)})", cand_rows)
    if step_rows:
        db.executemany("insert or replace into candidate_step values(?,?,?,?,?,?,?,?)", step_rows)
    if stop_rows:
        db.executemany("insert or replace into candidate_stop values(?,?,?,?,?,?,?,?,?)", stop_rows)
    if pool_alias_map:
        db.executemany("insert or replace into pool_alias values(?,?,?)", [(ps, cs, pk) for ps, (cs, pk) in pool_alias_map.items()])
    if registry_link_map:
        db.executemany("insert or replace into registry_link values(?,?)", list(registry_link_map.items()))
    if new_transitions:
        db.executemany("insert into transition(at, signal_id, old_state, new_state, stage, why, version, source) values(?,?,?,?,?,?,?,?)", new_transitions)
    meta = dict(
        pool_signals_count=str(pool_signals_count),
        pool_out_count=str(pool_out_count),
        pool_merged_dups=str(merged_pool_dups),
        registry_rows_count=str(len(reg_rows)),
        registry_matched_count=str(reg_matched),
        registry_added_count=str(reg_added),
        unlisted_count=str(unlisted_count),
        stars_count=str(len(stars)),
        candidates_count=str(len(candidates)),
        last_take_at=now_ts,
    )
    db.executemany("insert or replace into book_meta values(?,?)", list(meta.items()))


# ---------------------------------------------------------------- from the records into the books

def take(db, local=LOCAL, planets=None, theirs=None, *, pool_dir=None, bulk_dirs=(), record_dirs=(), registry_path=None, include_ours=True, force=False):
    """All records, pool, bulk lines and registry, read incrementally by mtime/size. One transaction: either all of it is in the books or nothing."""
    import pipe
    local = Path(local)
    ours_folders = folders(local) if include_ours else []
    theirs = {} if not include_ours else (nasa(local) if theirs is None else theirs)
    for path in [*(bulk_dirs or ()), *(record_dirs or ())]:
        if not Path(path).is_dir():
            raise ValueError(f"missing ledger input {path}")
    jsonl_files, ext_records = discover_bulk_and_records(bulk_dirs, record_dirs)
    ours_records = [(folder.name, p.parent) for folder in ours_folders for p in sorted(folder.glob("*/star.txt")) if not is_exam(p.parent, folder)]
    all_records = [("ours", p) for _, p in ours_records] + ext_records

    with db:
        if not db.in_transaction:
            db.execute("begin immediate")
        version = db.execute("pragma user_version").fetchone()[0]
        if version > SHAPE:
            raise ValueError("book needs a newer ledger take")
        if version < SHAPE:
            drop_derived(db)
        decided = {(r["tic"], r["period"]): dict(r) for r in db.execute("select * from find where word is not null")}
        # 1. Legacy ours tables (goal, record, step, signal, search, peak, run, find) — incremental by record_fingerprint!
        db.execute("delete from goal")
        for r in planets or []:
            db.execute("insert into goal values(?,?,?,?,?,?)", ("ours", str(r["tic"]), str(r["tic"]), r["label"], r["period"], r["status"]))
        existing_ours = {r["path"]: r["fingerprint"] for r in db.execute("select path, fingerprint from seen_source where kind='ours_legacy'").fetchall()}
        active_ours = set()
        ours_changed = 0
        for fname, rec_dir in ours_records:
            pstr = str(rec_dir)
            active_ours.add(pstr)
            max_mtime, total_size, fp = record_fingerprint(rec_dir)
            if force or existing_ours.get(pstr) != fp:
                ours_changed += 1
                for t in ("record", "step", "signal", "run"):
                    db.execute(f"delete from {t} where path=?", (pstr,))
                for old_s in db.execute("select key from search where file like ?", (pstr+"/%",)).fetchall():
                    db.execute("delete from peak where key=?", (old_s["key"],))
                db.execute("delete from search where file like ?", (pstr+"/%",))
                one_record(db, rec_dir, fname, theirs, pipe)
                _mark_seen(db, pstr, "ours_legacy", max_mtime, total_size, fp)
        stale_ours = [p for p in existing_ours if p not in active_ours]
        for pstr in stale_ours:
            ours_changed += 1
            for t in ("record", "step", "signal", "run"):
                db.execute(f"delete from {t} where path=?", (pstr,))
            for old_s in db.execute("select key from search where file like ?", (pstr+"/%",)).fetchall():
                db.execute("delete from peak where key=?", (old_s["key"],))
            db.execute("delete from search where file like ?", (pstr+"/%",))
            db.execute("delete from seen_source where path=? and kind='ours_legacy'", (pstr,))
        if not include_ours:
            for t in ("record", "step", "signal", "search", "peak", "run"):
                db.execute(f"delete from {t}")
            db.execute("delete from seen_source where kind='ours_legacy'")

        # Rebuild find table from search + preserved decisions
        db.execute("delete from find")
        mine = {}
        for r in planets or []:
            mine.setdefault(str(r["tic"]), []).append((r["label"], r["period"]))
        kept_decided = set()
        for s in db.execute("select * from search order by at").fetchall():
            for x in json.loads(Path(s["file"]).read_text())["found"]:
                if not x["holds"]:
                    continue
                at = next((f["period"] for f in db.execute("select period from find where tic=?", (s["tic"],)) if abs(f["period"]/x["period_days"]-1) < .002), round(x["period_days"], 5))
                match_k = next(((t, p) for (t, p) in decided if t == s["tic"] and abs(p/at-1) < .002), None)
                if match_k is not None:
                    kept_decided.add(match_k)
                    drow = decided[match_k]
                    word, why, when = drow["word"], drow["why"], drow["at"]
                else:
                    word, why, when = None, None, None
                hit = lambda some: next((n for n, p, *_ in some if same(x["period_days"], p)), None)
                db.execute("insert or replace into find values(?,?,?,?,?,?,?,?,?,?)", (s["tic"], at, s["key"], x["sigma"], x["transits"], hit(mine.get(s["tic"], [])), hit(theirs.get(s["tic"], [])), word, why, when))
        for k, drow in decided.items():
            if k not in kept_decided:
                db.execute("insert or replace into find values(?,?,?,?,?,?,?,?,?,?)", (drow["tic"], drow["period"], drow["key"], drow["sigma"], drow["transits"], drow["ours"], drow["nasa"], drow["word"], drow["why"], drow["at"]))

        # 2. Incremental star-book staging tables (only re-read files/records whose mtime or size changed)
        c_pool = _sync_pool(db, pool_dir, force=force)
        c_bulk = _sync_bulk_lines(db, jsonl_files, force=force)
        c_reg = _sync_registry(db, registry_path, force=force)
        c_rec, total_rec = _sync_records(db, all_records, force=force)
        empty_book = db.execute("select count(*) from book_meta").fetchone()[0] == 0
        if force or empty_book or c_pool or c_bulk or c_reg or c_rec:
            _materialize(db)

        told(db, "take",
             stars=db.execute("select count(*) from star").fetchone()[0],
             candidates=db.execute("select count(*) from candidate").fetchone()[0],
             changed_records=c_rec, changed_ours=ours_changed, total_records=total_rec,
             **{t: db.execute(f"select count(*) from {t}").fetchone()[0] for t in ("goal", "record", "step", "signal", "search", "find")})
    return dict(changed_records=c_rec, changed_ours=ours_changed, total_records=total_rec, changed_pool=c_pool, changed_bulk=c_bulk, changed_registry=c_reg)


OLD = HERE.parents[1]/"data"    # the searches of the old system, frozen on 25 December 2026: 97,407 of 62,502 stars, with the version of the program where it is known
NEVER_LOOKED = re.compile(r"SKIP|EXCLUDED|FAIL|ERROR|NO_DATA|EMPTY", re.I)    # such a line says that the star was on the list, and not that anybody looked at its light


def old_searches(db, folder=OLD):
    """Loads them once. They tell what was tried before, and with what. They never count as done: the old searches had been over TOI-173 and TIC 235713297 and had not found the planets that are there."""
    for name, table in (("old_searches.csv.gz", "old"), ("old_peaks.csv.gz", "old_peak")):
        p = Path(folder)/name
        if not p.is_file():
            continue
        body = p.read_bytes()
        total = hashlib.sha256(body).hexdigest()
        if db.execute("select 1 from loaded where file=? and sum=?", (name, total)).fetchone():
            continue
        rows = list(csv.reader(gzip.decompress(body).decode().splitlines()))[1:]
        rows = [[x or None for x in r]+([int(not NEVER_LOOKED.search(r[10] or ""))] if table == "old" else []) for r in rows]
        with db:
            db.execute(f"delete from {table}")
            db.executemany(f"insert into {table} values({','.join('?'*len(rows[0]))})", rows)
            db.execute("insert or replace into loaded values(?,?)", (name, total))
            told(db, "old searches loaded", file=name, rows=len(rows), sum=total)


def maker(file):
    """Who made this light curve, from the name of its file."""
    f = file.lower()
    return next((m for sign, m in (("qlp", "QLP"), ("tess-spoc", "TESS-SPOC"), ("everest", "EVEREST"), ("k2sff", "K2SFF"), ("tglc", "TGLC"), ("kplr", "Kepler"), ("ktwo", "K2")) if sign in f), "20 s of the mission" if "a_fast" in f else "mission" if f.startswith("tess2") else "other")


def one_record(db, r, name, theirs, pipe):
    star, who = (r/"star.txt").read_text().strip(), verdict.read(r/"identity.json") or {}
    tic, files = str(who.get("tic") or ""), [f for f in (verdict.read(r/"data.json") or {}).get("files", []) if f.get("what") == "light curve"]
    values = (verdict.read(r/"star.json") or {}).get("values", {})
    lacks = "" if files and all((values.get(k) or {}).get("value") for k in ("star_density", "star_radius")) else "no light curve" if not files else "no size or density of the star"
    db.execute("insert into record values(?,?,?,?,?,?,?)", (str(r), name, star, tic, hashlib.sha256("\n".join(sorted(f["name"] for f in files)).encode()).hexdigest()[:16], len(files), lacks))
    for k, s in (verdict.read(r/"steps.json") or {}).items():
        step, _, nn = k.partition(" ")
        try:
            due = s.get("state") == "DONE" and not pipe.fresh(r, step, nn or None, s)
        except (OSError, ValueError, KeyError):
            due = True
        db.execute("insert into step values(?,?,?,?,?,?,?)", (str(r), k, s.get("state"), s.get("digest"), s.get("at"), s.get("why"), int(due)))
    log = r/"log.txt"
    for x in re.finditer(r"(?m)^(\S+Z) (\w+)(?: (\d\d))? DONE ([\d.]+) s", log.read_text(errors="replace") if log.is_file() else ""):    # every run that ever was, not only the last
        db.execute("insert into run values(?,?,?,?,?)", (str(r), x[2], x[3], x[1], float(x[4])))
    judged = (verdict.read(r/"verdict.json") or {}).get("signals", {})
    for s in (verdict.read(r/"signals.json") or {}).get("signals", []):
        nn = str(s["number"]).zfill(2)
        planet, v = verdict.read(r/f"planet_{nn}.json"), judged.get(nn) or {}
        period, odds = verdict.number(planet, "period") or s.get("period"), v.get("odds") or {}
        there = next(((n, size) for n, p, size in theirs.get(tic, []) if same(period, p)), (None, None))
        db.execute("insert into signal values(?,?,?,?,?,?,?,?,?,?,?,?)", (str(r), nn, tic, s.get("name"), period, verdict.number(planet, "planet_radius"), v.get("verdict"), odds.get("alone"), odds.get("used"), s.get("listed_by"), *there))
    for p in sorted((r/"searches").glob("*.json")):
        x = json.loads(p.read_text())
        key, lights, known = key_of_result(tic, x)
        need(key == p.stem, f"{p} was changed after it was filed")
        names = [f["file"] for f in x["light_curves"]]
        light = ", ".join(f"{sum(maker(n) == m for n in names)} {m}" for m in dict.fromkeys(map(maker, names)))
        low, high = x["plan"]["periods_days"] if x.get("plan") else (None, None)
        db.execute(f"insert or replace into search values({','.join('?'*24)})", (key, tic, x["telescope"], lights, known, x["plan_sum"], x["program"], x.get("version"), x["at"], low, min(high, x["span_days"]/2) if high and x.get("span_days") else high, light, len(names),
                   " ".join(f["name"].split(" S")[-1] if " S" in f["name"] else f["name"] for f in x["light_curves"]), x.get("lacking"), x.get("days_of_data"), x.get("span_days"), x.get("periods_tried"), len(x["known"]),
                   "; ".join(f"{r['from_days']:g}-{r['to_days']:g} d: {r['earth_radii']:g} R_E" for r in x.get("reach") or []), len(x.get("planted") or []), sum(r["found"] for r in x.get("planted") or []), sum(f["holds"] for f in x["found"]), str(p)))
        db.executemany("insert into peak values(?,?,?,?,?,?,?,?,?,?)", [(key, tic, f["period_days"], f.get("epoch_bjd"), f.get("hours"), f.get("depth_ppm"), f["sigma"], f["transits"], int(f["holds"]), ", ".join(k for k, t in (f.get("tests") or {}).items() if not t["holds"])) for f in x["found"]])


# ---------------------------------------------------------------- what is missing (sums must close)

def gaps(db):
    """[(kind, what)]. An empty list is the only good answer."""
    out, rows = [], lambda q, *a: db.execute(q, a).fetchall()
    # 1. Legacy ours gaps
    for g in rows("select * from goal"):
        mine = rows("select * from record where list=? and (tic=? or star=?)", g["list"], g["tic"], g["star"])
        if not mine:
            out.append(("no record", f"{g['list']} {g['planet']}"))
        elif not any(same(s["period"], g["period"]) for r in mine for s in rows("select period from signal where path=?", r["path"])) and g["period"]:
            out.append(("planet without a signal", f"{g['list']} {g['planet']}, {g['period']:.5g} days, {g['status']}"))
    for r in rows("select list, tic, group_concat(path, ' and ') p, count(*) n from record where tic!='' group by list, tic having n>1"):
        out.append(("one star, two records", f"{r['list']}: {r['p']}"))
    for r in rows("select * from record"):
        who = f"{r['list']} {r['star']}"
        steps = {s["step"]: s for s in rows("select * from step where path=?", r["path"])}
        for k, s in steps.items():
            if s["state"] not in ("DONE", "NOT NEEDED"):
                out.append(("a step failed", f"{who}: {k}, {s['state']}. {(s['why'] or '')[:100]}"))
        if "verdict" not in steps:
            out.append(("never judged", who))
        elif any(s["due"] for s in steps.values()):
            out.append(("older program or data", f"{who}: {', '.join(k for k, s in steps.items() if s['due'])}"))
        for s in rows("select * from signal where path=? and verdict is null", r["path"]):
            out.append(("signal without a verdict", f"{who} {s['nn']}"))
        for s in rows("select * from signal where path=? and verdict='UNDECIDED'", r["path"]):
            out.append(("waits for an archive or a step", f"{who} {s['nn']}"))
        if r["searchable"]:
            out.append(("cannot be searched", f"{who}: {r['searchable']}"))
        elif not rows("select 1 from search where tic=?", r["tic"]):
            out.append(("never searched", who))
        elif not rows("select 1 from search where file like ? and program=(select program from search order by at desc limit 1) and plan=(select plan from search order by at desc limit 1)", r["path"]+"/%"):
            out.append(("searched by an older program", who))
    for f in rows("select * from find where word is null and ours is null and nasa is null"):
        out.append(("find without a decision", f"TIC {f['tic']}, {f['period']} days, {f['sigma']:.1f} sigma, {f['transits']} transits"))

    # 2. Star-book closing & integrity checks
    for c in rows(f"select signal_id, state from candidate where state is null or state not in ({','.join('?'*len(STATES))})", *STATES):
        out.append(("unknown state", f"{c['signal_id']}: {c['state']!r}"))
    for c in rows("select signal_id, star_key from candidate where star_key not in (select star_key from star)"):
        out.append(("signal without a star", f"{c['signal_id']} -> {c['star_key']}"))
    for c in rows("select signal_id, stage from candidate where state='STOPPED' and (stop_rule is null or stop_rule='') and (stop_why is null or stop_why='')"):
        out.append(("stopped without a reason", f"{c['signal_id']} at {c['stage']}"))
    for c in rows("select signal_id, stage from candidate where state='WAITS' and (waits_for is null or waits_for='')"):
        out.append(("waits without saying for what", f"{c['signal_id']} at {c['stage']}"))
    for c in rows("select signal_id from candidate where state='SETTLED ELSEWHERE' and ((settled_kind is null or settled_kind='') or (settled_by is null or settled_by=''))"):
        out.append(("settled elsewhere without saying how or by whom", c["signal_id"]))
    for c in rows("select signal_id from candidate where state='CONTRADICTED' and (settled_by is null or settled_by='')"):
        out.append(("contradicted without naming both sources", c["signal_id"]))
    for c in rows("select signal_id, stage, stop_why from candidate where bulk_end='ERROR'"):
        out.append(("bulk error", f"{c['signal_id']} at {c['stage']}: {(c['stop_why'] or '')[:100]}"))
    # Exam folders must never appear anywhere in the book
    for r in rows("select path from src_record"):
        parts = Path(r["path"]).parts
        if any(p.lower().startswith("exam") for p in parts[-3:]):
            out.append(("exam folder in book", r["path"]))
    for r in rows("select path from record where lower(list) like 'exam%'"):
        out.append(("exam folder in book", r["path"]))
    # Row-by-row closure (forward: every source row -> exactly 1 candidate; reverse: every candidate -> >=1 real source row)
    for m in rows("select p.signal_id, p.kind from src_pool p left join pool_alias a on a.pool_signal_id=p.signal_id left join candidate c on c.signal_id=a.signal_id where c.signal_id is null"):
        out.append(("pool signal missing from book", f"{m['kind']} {m['signal_id']}"))
    for m in rows("select distinct b.signal_id from src_bulk b left join pool_alias a on a.pool_signal_id=b.signal_id left join candidate c on c.signal_id=coalesce(a.signal_id, b.signal_id) where c.signal_id is null"):
        out.append(("bulk signal missing from book", m["signal_id"]))
    for m in rows("select r.planet_id, r.label from src_registry r left join registry_link l on l.planet_id=r.planet_id left join candidate c on c.signal_id=l.signal_id where c.signal_id is null"):
        out.append(("registry row missing from book", f"id={m['planet_id']} {m['label']}"))
    for m in rows("select a.pool_signal_id, a.signal_id from pool_alias a left join src_pool p on p.signal_id=a.pool_signal_id left join candidate c on c.signal_id=a.signal_id where p.signal_id is null or c.signal_id is null"):
        out.append(("dangling pool alias", f"{m['pool_signal_id']} -> {m['signal_id']}"))
    for m in rows("select l.planet_id, l.signal_id from registry_link l left join src_registry r on r.planet_id=l.planet_id left join candidate c on c.signal_id=l.signal_id where r.planet_id is null or c.signal_id is null"):
        out.append(("dangling registry link", f"id={m['planet_id']} -> {m['signal_id']}"))
    for m in rows("""
        select c.signal_id, c.pool_kind from candidate c
        where not exists (select 1 from pool_alias a join src_pool p on p.signal_id=a.pool_signal_id where a.signal_id=c.signal_id)
          and not exists (select 1 from src_bulk b where b.signal_id=c.signal_id)
          and not exists (select 1 from registry_link l join src_registry r on r.planet_id=l.planet_id where l.signal_id=c.signal_id)
          and not (c.pool_kind='ours' and exists (select 1 from src_record sr where sr.path=c.record_path and sr.folder_kind='ours'))
    """):
        out.append(("candidate without a source row", f"{m['signal_id']} ({m['pool_kind']})"))
    total_c = db.execute("select count(*) from candidate").fetchone()[0]
    by_state_sum = sum(r[0] for r in db.execute(f"select count(*) from candidate where state in ({','.join('?'*len(STATES))}) group by state", STATES).fetchall())
    if by_state_sum != total_c:
        out.append(("state sum does not close", f"by_state={by_state_sum} vs total={total_c}"))
    return out


# ---------------------------------------------------------------- going back (`again`)

def _parse_utc(ts):
    """Parse an ISO-8601 timestamp or date into a timezone-aware UTC datetime, or None."""
    s = str(ts or "").strip()
    if not s:
        return None
    try:
        if len(s) == 10 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return datetime.datetime(int(s[:4]), int(s[5:7]), int(s[8:10]), tzinfo=datetime.timezone.utc)
        dt = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.astimezone(datetime.timezone.utc)
    except ValueError:
        return None


def _git_info(repo):
    repo = Path(repo or HERE)

    def run(*args):
        try:
            g = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
            return g.returncode, g.stdout.strip()
        except OSError:
            return 1, ""

    return run


def _is_older_commit(step_commit, step_at, target_commit, repo=None, cache=None):
    """True if step_commit (or step_at compared as UTC datetime when commit is unknown) is strictly older than target_commit."""
    cache = {} if cache is None else cache
    target = str(target_commit or "").strip()
    if not target:
        return False
    sc = str(step_commit or "").strip()
    if sc and (sc.startswith(target) or target.startswith(sc)):
        return False
    run = _git_info(repo)
    if "target_full" not in cache:
        rc, out = run("rev-parse", "--verify", target)
        cache["target_full"] = out if rc == 0 else None
        rc2, ts = run("show", "-s", "--format=%cI", target)
        cache["target_at"] = ts if rc2 == 0 else None
        rc3, ct = run("show", "-s", "--format=%ct", target)
        cache["target_ct"] = int(ct) if rc3 == 0 and ct.isdigit() else None
    t_full = cache["target_full"]
    if sc and t_full:
        key = ("anc", sc)
        if key not in cache:
            rc_s, s_full = run("rev-parse", "--verify", sc)
            if rc_s == 0:
                if s_full == t_full:
                    cache[key] = False
                else:
                    rc_a, _ = run("merge-base", "--is-ancestor", s_full, t_full)
                    if rc_a == 0:
                        cache[key] = True
                    else:
                        rc_b, _ = run("merge-base", "--is-ancestor", t_full, s_full)
                        if rc_b == 0:
                            cache[key] = False
                        else:
                            rc_ct, s_ct = run("show", "-s", "--format=%ct", s_full)
                            cache[key] = int(s_ct) < cache["target_ct"] if (rc_ct == 0 and s_ct.isdigit() and cache["target_ct"] is not None) else False
            else:
                cache[key] = None
        if cache[key] is not None:
            return cache[key]
    # Compare timestamps as UTC instants (Decision 3: times are compared as times)
    dt_step = _parse_utc(step_at)
    dt_target = datetime.datetime.fromtimestamp(cache["target_ct"], datetime.timezone.utc) if cache.get("target_ct") is not None else _parse_utc(cache.get("target_at"))
    if not sc:
        if dt_step is not None and dt_target is not None:
            return dt_step < dt_target
        return True    # no recorded commit and no comparable timestamp -> predates commit
    if dt_step is not None and dt_target is not None:
        return dt_step < dt_target
    return sc < target


def _stop_matches(stop_row, rule_q, factor=None):
    """Does ONE candidate_stop row match rule_q (and optionally within factor F of its own limit)?
    An alias never hides a rule whose own name contains rule_q; better='none' never turns up in a --factor list."""
    q = str(rule_q or "").strip().lower()
    rl = (stop_row["rule"] or "").lower()
    st = (stop_row["stage"] or "").lower()
    phrases = (q, *RULE_ALIASES.get(q, ()))
    hit = any(p in rl or p == st for p in phrases)
    if not hit:
        return False
    if factor is None:
        return True
    F = float(factor)
    need(F >= 1.0, "--factor must be at least 1")
    better = stop_row["better"] or "none"
    val, lim = stop_row["measured"], stop_row["lim"]
    if better == "none" or val is None or lim is None or lim <= 0:
        return False
    if better == "below":
        return val >= lim - 1e-12 and val <= F * lim + 1e-12
    if better == "above":
        return val > 0 and val <= lim + 1e-12 and val >= lim / F - 1e-12
    return False


ACTIVE_LIGHT_STATES = frozenset({"STOPPED", "WAITS", "IN WORK", "PASSED STEP 1", "VALIDATED"})
_EMPTY_FAMILY_LIVE = dict(
    marked=False, missing=False, revoked=False, waits_for=None,
    ready_label="",
    confirmed_names=(), confirmed_factor=None, rule_version="",
)


def _col(c, k, default=None):
    """Read key `k` from either a dict or a sqlite3.Row safely."""
    try:
        return c[k]
    except (KeyError, IndexError):
        return default


def _is_several_rule(rule_q):
    """Exact match for the `several` mark query — never a substring hijack."""
    q = str(rule_q or "").strip().lower()
    return q in ("several", verdict.SEVERAL_CANDIDATES)


def _is_partner_waits(waits):
    """Partner-readiness query (`--waits partner`, `partner confirmed`, `partner validated`, `partner candidate`)."""
    wq = str(waits or "").strip().lower()
    return wq in ("partner", "partner confirmed", "partner validated", "partner candidate")


def _partner_waits_hit(live, waits):
    if not live.get("marked") or live.get("missing"):
        return False
    if (live.get("waits_for") or {}).get("nfpp_fails"):
        return False
    wq = str(waits or "").strip().lower()
    rl = live["ready_label"]
    if wq == "partner":
        return True
    if wq == "partner confirmed":
        return rl == "partner confirmed"
    if wq == "partner validated":
        return rl in ("partner confirmed", "partner validated (ours)")
    if wq == "partner candidate":
        return rl == "partner candidate"
    return False


def _judge_on_disk(rec_dir, nn, extra_folders=(), ledger_rows=()):
    """Run verdict.family() + verdict.judge() afresh on rec_dir/nn using ONE clock-keyed table (verdict.star_signals)."""
    r = Path(rec_dir)
    nn_pad = str(nn).zfill(2)
    p_j, f_j = _read_json(r/f"planet_{nn_pad}.json"), _read_json(r/f"fpp_{nn_pad}.json")
    if not p_j or not f_j:
        return None
    pinfo = beats.period_of(r, nn_pad)
    p_eval = dict(p_j, explained=pinfo["explained"]) if (pinfo and pinfo.get("explained") is not None) else p_j
    for fname in ("signals.json", "own_signals.json"):
        for s in (_read_json(r/fname) or {}).get("signals") or []:
            if s.get("number") and str(s["number"]).zfill(2) == nn_pad and s.get("listed_by") == "this project":
                p_eval = dict(p_eval, only_ours=True)
    follow_s = _read_json(r/f"followup_{nn_pad}.json") or verdict.of_this(_read_json(r/"followup.json"), nn_pad)
    fam = verdict.family(r, nn_pad, extra_folders=extra_folders, ledger_rows=ledger_rows)
    return verdict.judge(p_eval, f_j, verdict.with_alone(r, _read_json(r/"star.json") or None), follow=follow_s, prior=_read_json(r/"prior.json") or None, number_=nn_pad, family=fam)


def _rejudge_marked(db, c, star_rows=None, star_record_paths=None):
    """Re-judge a signal afresh via verdict.judge() across ALL record folders of the star on disk.
    Never falls back to an old stored factor: if the record is missing, returns missing=True ('record missing').
    If a stored mark no longer holds, clears it in the ledger too (when DB is writable)."""
    fj = json.loads(c["family_json"]) if c["family_json"] else {}
    stored_wf = fj.get("waits_for")
    stored_cf = fj.get("confirmed")
    base_conf = tuple(stored_cf.get("partners") or ()) if stored_cf else ()
    base_cf_fac = _num(stored_cf.get("factor")) if stored_cf else None
    base_ver = (stored_wf or stored_cf or {}).get("rule_version") or c["family_rule_version"] or ""
    if c["state"] in CLOSED_MARK_STATES or not stored_wf:
        return dict(_EMPTY_FAMILY_LIVE, confirmed_names=base_conf, confirmed_factor=base_cf_fac, rule_version=base_ver)

    rp, nn = c["record_path"], c["nn"]
    if not rp or not nn:
        return dict(_EMPTY_FAMILY_LIVE, missing=True, ready_label="record missing", confirmed_names=base_conf, confirmed_factor=base_cf_fac, rule_version=base_ver)
    if star_record_paths is None:
        srow = db.execute("select record_paths from star where star_key=?", (c["star_key"],)).fetchone()
        star_record_paths = json.loads(srow["record_paths"]) if (srow and srow["record_paths"]) else []
    extras = [p for p in (star_record_paths or ()) if p and os.path.realpath(p) != os.path.realpath(rp)]
    sibs = [s for s in (star_rows if star_rows is not None else db.execute("select * from candidate where star_key=?", (c["star_key"],)).fetchall()) if s["signal_id"] != c["signal_id"]]
    j = _judge_on_disk(rp, nn, extra_folders=extras, ledger_rows=sibs)
    if j is None:
        return dict(_EMPTY_FAMILY_LIVE, missing=True, ready_label="record missing", confirmed_names=base_conf, confirmed_factor=base_cf_fac, rule_version=base_ver)
    j_odds = j.get("odds") or {}
    conf_names = tuple(j_odds.get("partners") or ()) or base_conf
    conf_fac = _num(j_odds.get("factor")) if j_odds.get("partners") else base_cf_fac
    wf = j.get("waits_for")
    if not wf:
        new_cf = dict(partners=list(conf_names), factor=conf_fac, fpp_alone=j_odds.get("alone"), fpp_with_factor=j_odds.get("used"), rule_version=j_odds.get("rule_version") or base_ver) if j_odds.get("partners") else stored_cf
        new_ver = (new_cf.get("rule_version") or base_ver) if new_cf else None
        # Live reassessment belongs to this answer only.
        return dict(_EMPTY_FAMILY_LIVE, revoked=True, confirmed_names=conf_names, confirmed_factor=conf_fac, rule_version=new_ver or "")
    ready = "partner confirmed" if wf.get("partner_confirmed") else "partner validated (ours)" if wf.get("partner_validated") else "partner candidate"
    return dict(
        marked=True, missing=False, revoked=False, waits_for=wf,
        ready_label=ready,
        confirmed_names=conf_names, confirmed_factor=conf_fac,
        rule_version=wf.get("rule_version") or base_ver,
    )


def _mark_waits_text(wf, ready_label):
    own_v = set(wf.get("own_validated_partners") or ())
    p_names = ", ".join(f"{p} [own validated]" if p in own_v else p for p in wf["partners"])
    bits = [
        f"{wf['mark']} ({p_names}; FPP {wf['fpp_alone']:.4g} -> {wf['fpp_with_factor']:.4g} if {wf['factor']:.4g}x)",
        ready_label,
        wf.get("status") or verdict.TO_BE_LOOKED_AT,
    ]
    if wf.get("note"):
        bits.append(wf["note"])
    return "; ".join(b for b in bits if b)


def _query_marked(db, *, want_state=None, rule=None, factor=None, stage=None, waits=None, light=None, older_than=None, step=None, repo=None, active_light=False):
    """Live-rejudged query ONLY for exact `--rule several` or `--waits partner*`. Every other query runs unchanged code."""
    is_sev = _is_several_rule(rule)
    is_pw = _is_partner_waits(waits)
    if factor is not None:
        need(float(factor) >= 1.0, "--factor must be at least 1")
    rows = db.execute("""
        select c.*, s.radius as star_radius, s.tess_mag as star_tess_mag, s.record_paths as star_record_paths
        from candidate c left join star s on s.star_key=c.star_key
        where c.family_mark=?
        order by cast(coalesce(nullif(c.tic, ''), '0') as integer), c.signal_id
    """, (verdict.SEVERAL_CANDIDATES,)).fetchall()
    if not rows:
        return []
    star_keys = sorted({r["star_key"] for r in rows})
    by_star = collections.defaultdict(list)
    for sk in star_keys:
        by_star[sk] = db.execute("select * from candidate where star_key=?", (sk,)).fetchall()
    steps_by_sig = {}
    if older_than is not None:
        for r in db.execute("select signal_id, step, state, commit_sha, at from candidate_step where lower(step)=lower(?)", (step,)).fetchall():
            steps_by_sig[r["signal_id"]] = r
    git_cache = {}
    out = []
    for c in rows:
        if c["state"] in CLOSED_MARK_STATES:
            continue
        if want_state and c["state"] != want_state:
            continue
        if stage is not None and (c["stage"] or "").lower() != stage.lower():
            continue
        if light is not None:
            lq = light.strip().lower()
            lk = (c["light_kind"] or "").lower()
            if lq not in lk or (active_light and c["state"] not in ACTIVE_LIGHT_STATES):
                continue
        if older_than is not None:
            st = steps_by_sig.get(c["signal_id"])
            if st is None or not _is_older_commit(st["commit_sha"], st["at"], older_than, repo=repo, cache=git_cache):
                continue
        s_rpaths = json.loads(c["star_record_paths"]) if c["star_record_paths"] else []
        live = _rejudge_marked(db, c, star_rows=by_star.get(c["star_key"]), star_record_paths=s_rpaths)
        if live["missing"]:
            if not is_sev or is_pw or factor is not None:
                continue
            d = dict(c)
            d["_family_live"] = live
            d["matched_rules"] = [verdict.SEVERAL_CANDIDATES]
            d["stop_rule"] = verdict.SEVERAL_CANDIDATES
            d["stop_value"] = None
            d["stop_limit"] = None
            d["stop_room"] = None
            d["waits_for"] = "record missing"
            d["stop_why"] = "record missing"
            out.append(d)
            continue
        if not live["marked"]:
            continue
        if is_pw and not _partner_waits_hit(live, waits):
            continue
        if waits is not None and not is_pw:
            wq = waits.strip().lower()
            if wq and wq != "all" and wq not in (c["waits_for"] or "").lower():
                continue
        wf = live["waits_for"]
        if factor is not None and wf["fpp_alone"] > float(factor) * verdict.FPP + 1e-12:
            continue
        d = dict(c)
        d["_family_live"] = live
        d["matched_rules"] = [verdict.SEVERAL_CANDIDATES]
        d["stop_rule"] = verdict.SEVERAL_CANDIDATES
        d["stop_value"] = wf["fpp_alone"]
        d["stop_limit"] = verdict.FPP
        d["stop_room"] = round(verdict.FPP / wf["fpp_alone"], 4) if wf["fpp_alone"] > 0 else None
        d["waits_for"] = _mark_waits_text(wf, live["ready_label"])
        d["stop_why"] = d["waits_for"]
        out.append(d)
    out.sort(key=lambda d: (
        0 if d["_family_live"]["ready_label"] == "partner confirmed" else 1 if d["_family_live"]["ready_label"] == "partner validated (ours)" else 2 if d["_family_live"]["marked"] else 3,
        0 if not (d["_family_live"]["waits_for"] or {}).get("nfpp_fails") else 1,
        (d["_family_live"]["waits_for"] or {}).get("fpp_with_factor") if (d["_family_live"]["waits_for"] or {}).get("fpp_with_factor") is not None else 9.0,
        int(d["tic"] or 0),
        d["signal_id"],
    ))
    return out


def _apply_matched_stops(d, matched_stops):
    names = list(dict.fromkeys(sr["rule"] for sr in matched_stops))
    d["matched_rules"] = names
    best = next((sr for sr in matched_stops if sr["better"] != "none" and sr["measured"] is not None), matched_stops[0])
    d["stop_rule"] = "; ".join(names)
    d["stop_value"] = best["measured"]
    d["stop_limit"] = best["lim"]
    d["stop_room"] = best["room"]
    whys = [sr["why"] for sr in matched_stops if sr["why"]]
    if whys:
        d["stop_why"] = "; ".join(dict.fromkeys(whys))


def matched_rules_summary(rows):
    counts = collections.Counter()
    for r in rows:
        for nm in r.get("matched_rules") or (([r["stop_rule"]] if r.get("stop_rule") else [])):
            counts[nm] += 1
    if not counts:
        return ""
    return "rules matched: " + "; ".join(f"{nm} ({n})" for nm, n in counts.most_common())


def again(db, *, rule=None, factor=None, older_than=None, step=None, waits=None, stage=None, light=None, repo=None):
    """Returns candidate rows (as dicts, with matched stop row details when --rule is given) to ask again (for tools/bulk).
    With --light L, returns signals already run on measured light L (excludes unrun LISTED, SETTLED ELSEWHERE, CONTRADICTED, and PUBLISHED/WITHDRAWN)."""
    need(any(x is not None for x in (rule, older_than, waits, stage, light)), "give at least one of --rule, --older-than, --waits, --stage, or --light")
    if factor is not None:
        need(rule is not None, "--factor needs --rule")
    if older_than is not None:
        need(step is not None, "--older-than needs --step")
    if _is_several_rule(rule) or _is_partner_waits(waits):
        return _query_marked(db, rule=rule, factor=factor, stage=stage, waits=waits, light=light, older_than=older_than, step=step, repo=repo, active_light=True)
    rows = db.execute("""
        select c.*, s.radius as star_radius, s.tess_mag as star_tess_mag
        from candidate c left join star s on s.star_key=c.star_key
        order by cast(coalesce(nullif(c.tic, ''), '0') as integer), c.signal_id
    """).fetchall()
    stops_by_sig = collections.defaultdict(list)
    if rule is not None:
        for r in db.execute("select * from candidate_stop order by signal_id, idx").fetchall():
            stops_by_sig[r["signal_id"]].append(r)
    steps_by_sig = {}
    if older_than is not None:
        for r in db.execute("select signal_id, step, state, commit_sha, at from candidate_step where lower(step)=lower(?)", (step,)).fetchall():
            steps_by_sig[r["signal_id"]] = r
    git_cache = {}
    out = []
    for c in rows:
        if stage is not None and (c["stage"] or "").lower() != stage.lower():
            continue
        if light is not None:
            lq = light.strip().lower()
            lk = (c["light_kind"] or "").lower()
            if lq not in lk or c["state"] not in ACTIVE_LIGHT_STATES:
                continue
        matched_stops = None
        if rule is not None:
            if c["state"] != "STOPPED":
                continue
            matched_stops = [sr for sr in stops_by_sig.get(c["signal_id"], ()) if _stop_matches(sr, rule, factor)]
            if not matched_stops:
                continue
        if waits is not None:
            if c["state"] != "WAITS":
                continue
            wq = waits.strip().lower()
            if wq and wq != "all" and wq not in (c["waits_for"] or "").lower():
                continue
        if older_than is not None:
            st = steps_by_sig.get(c["signal_id"])
            if st is None:
                continue
            if not _is_older_commit(st["commit_sha"], st["at"], older_than, repo=repo, cache=git_cache):
                continue
        d = dict(c)
        if matched_stops:
            _apply_matched_stops(d, matched_stops)
        out.append(d)
    return out


def bulk_csv_row(c):
    live = _col(c, "_family_live")
    period_v = _col(c, "listed_period")
    if period_v is None:
        period_v = _col(c, "our_period")
    wf = (live or {}).get("waits_for") if (live and live.get("marked")) else None
    is_miss = bool(live and live.get("missing"))
    if live is not None:
        f_mark = verdict.SEVERAL_CANDIDATES if (wf or is_miss) else ""
        f_stat = (wf.get("status") or verdict.TO_BE_LOOKED_AT) if wf else ""
        f_conf = ", ".join(live.get("confirmed_names") or ())
        own_v = set((wf or {}).get("own_validated_partners") or ())
        f_part = ", ".join(f"{p} [own validated]" if p in own_v else p for p in wf["partners"]) if wf else ""
        f_fac = wf["factor"] if wf else ""
        f_alone = wf["fpp_alone"] if wf else ""
        f_with = wf["fpp_with_factor"] if wf else ""
        f_ready = "record missing" if is_miss else (live.get("ready_label") or "")
        f_ver = live.get("rule_version") or ""
    else:
        f_mark = f_stat = f_part = f_fac = f_alone = f_with = f_ready = ""
        f_conf = _col(c, "family_confirmed") or ""
        f_ver = (_col(c, "family_rule_version") or "") if f_conf else ""
    return dict(
        signal=_col(c, "signal_id") or "",
        tic=_col(c, "tic") or "",
        kic=_col(c, "kic") or "",
        source=_col(c, "source") or "",
        period_days="" if period_v is None else period_v,
        epoch_bjd="" if _col(c, "epoch_bjd") is None else _col(c, "epoch_bjd"),
        hours="" if _col(c, "duration_hours") is None else _col(c, "duration_hours"),
        depth_ppm="" if _col(c, "depth_ppm") is None else _col(c, "depth_ppm"),
        radius_earth="" if _col(c, "radius_earth") is None else _col(c, "radius_earth"),
        star_radius="" if _col(c, "star_radius") is None else _col(c, "star_radius"),
        tess_mag="" if _col(c, "star_tess_mag") is None else _col(c, "star_tess_mag"),
        stage=_col(c, "stage") or "",
        state=_col(c, "state") or "",
        stop_rule=_col(c, "stop_rule") or "",
        stop_value="" if _col(c, "stop_value") is None else _col(c, "stop_value"),
        stop_limit="" if _col(c, "stop_limit") is None else _col(c, "stop_limit"),
        stop_room="" if _col(c, "stop_room") is None else _col(c, "stop_room"),
        waits_for=_col(c, "waits_for") or "",
        why=_col(c, "stop_why") or _col(c, "waits_for") or _col(c, "settled_by") or "",
        family_mark=f_mark,
        family_status=f_stat,
        family_confirmed=f_conf,
        family_partners=f_part,
        family_factor=f_fac,
        family_fpp_alone=f_alone,
        family_fpp_with=f_with,
        family_partner_ready=f_ready,
        family_rule_version=f_ver,
    )


def write_bulk_csv(rows, dest=None):
    buf = io.StringIO()
    w = csv.DictWriter(buf, AGAIN_CSV_KEYS, lineterminator="\n")
    w.writeheader()
    for c in rows:
        w.writerow(bulk_csv_row(c))
    text = buf.getvalue()
    if dest is not None:
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        Path(dest).write_text(text)
    return text


# ---------------------------------------------------------------- looking up (`star`, `list`, `summary`)

def lookup_star(db, name):
    """Finds matching star_key(s) for any astronomical name (TIC, TOI, KOI, EPIC, Kepler-, K2-, Gaia DR3/DR4, 2MASS, HD, with or without blanks)."""
    keys = lookup_keys(name)
    found = []
    for k in keys:
        for r in db.execute("select distinct star_key from alias where norm=?", (k,)).fetchall():
            if r["star_key"] not in found:
                found.append(r["star_key"])
        if found:
            break
    if not found:
        # direct match on star_key or candidate signal_id
        for r in db.execute("select distinct star_key from candidate where lower(signal_id)=lower(?)", (str(name).strip(),)).fetchall():
            if r["star_key"] not in found:
                found.append(r["star_key"])
    return found


def _fmt(v, fmt=".4g", suffix=""):
    return "-" if v is None else f"{v:{fmt}}{suffix}"


def star_page(db, name):
    """One short page for a star: who it is, each signal, its way through the stages, what stopped it, where the record lies."""
    keys = lookup_star(db, name)
    if not keys:
        return [f"not in the book: {name}"]
    out = []
    for sk in keys:
        s = db.execute("select * from star where star_key=?", (sk,)).fetchone()
        if not s:
            continue
        if out:
            out.append("")
        names = json.loads(s["names"]) if s["names"] else [s["name"]]
        ids = [x for x in (
            f"TIC {s['tic']}" if s["tic"] else None,
            f"KIC {s['kic']}" if s["kic"] else None,
            f"EPIC {s['epic']}" if s["epic"] else None,
            f"Gaia DR3 {s['gaia_dr3']}" if s["gaia_dr3"] else None,
            f"Gaia DR4 {s['gaia_dr4']}" if s["gaia_dr4"] else None,
        ) if x]
        other_names = [n for n in names if n not in ids and n != s["name"]][:12]
        out.append(f"=== {s['name']} ({s['star_key']}) ===")
        if ids:
            out.append("  ids:       " + " · ".join(ids))
        if other_names:
            out.append("  also:      " + ", ".join(other_names))
        if s["ra"] is not None and s["dec"] is not None:
            pm = f", pm ({s['pmra']:.1f}, {s['pmdec']:.1f}) mas/yr" if s["pmra"] is not None and s["pmdec"] is not None else ""
            out.append(f"  place:     RA {s['ra']:.5f}, Dec {s['dec']:+.5f}{pm}")
        mags = [x for x in (
            f"T={s['tess_mag']:.2f}" if s["tess_mag"] is not None else None,
            f"G={s['g_mag']:.2f}" if s["g_mag"] is not None else None,
            f"Ks={s['ks_mag']:.2f}" if s["ks_mag"] is not None else None,
        ) if x]
        if mags:
            out.append("  bright:    " + ", ".join(mags))
        svals = [x for x in (
            f"Teff={s['teff']:.0f} K" if s["teff"] is not None else None,
            f"R={s['radius']:.3f} R_sun" if s["radius"] is not None else None,
            f"M={s['mass']:.3f} M_sun" if s["mass"] is not None else None,
            f"rho={s['density']:.3g} g/cm3" if s["density"] is not None else None,
            f"logg={s['logg']:.2f}" if s["logg"] is not None else None,
            f"d={s['distance_pc']:.1f} pc" if s["distance_pc"] is not None else None,
            f"Av={s['extinction_v']:.2f}" if s["extinction_v"] is not None else None,
        ) if x]
        if svals:
            out.append("  star:      " + ", ".join(svals))
        if s["companion_state"]:
            out.append(f"  companion: {s['companion_state']}" + (f" · {s['companion_why']}" if s["companion_why"] else ""))
        rpaths = json.loads(s["record_paths"]) if s["record_paths"] else ([s["record_path"]] if s["record_path"] else [])
        out.append("  record:    " + (rpaths[0] if rpaths else "none yet") + (f" (+{len(rpaths)-1} more)" if len(rpaths) > 1 else ""))

        cands = db.execute("select * from candidate where star_key=? order by signal_id", (sk,)).fetchall()
        for c in cands:
            out.append(f"\n  signal {c['signal_id']}  [{c['state']}]  stage={c['stage'] or '-'}  source={c['source'] or c['pool_kind']}")
            per = f"listed {_fmt(c['listed_period'], '.6g')} d" + (f" -> ours {_fmt(c['our_period'], '.6g')} d" if c["our_period"] is not None else "")
            meas = [per]
            if c["epoch_bjd"] is not None:
                meas.append(f"t0={c['epoch_bjd']:.4f}")
            if c["duration_hours"] is not None:
                meas.append(f"dur={c['duration_hours']:.2f} h")
            if c["depth_ppm"] is not None:
                meas.append(f"depth={c['depth_ppm']:.0f} ppm")
            if c["radius_earth"] is not None:
                meas.append(f"R={c['radius_earth']:.2f} R_E")
            if c["transits"] is not None:
                meas.append(f"N={c['transits']}")
            out.append("    values:  " + ", ".join(meas))
            if c["light_kind"] or c["light_sum"]:
                out.append(f"    light:   {c['light_kind'] or '?'} ({c['light_curves'] or 0} curves, sum {c['light_sum'] or '-'})")
            if c["state"] == "STOPPED":
                stops = db.execute("select rule, measured, lim, better, room, why from candidate_stop where signal_id=? order by idx", (c["signal_id"],)).fetchall()
                if stops:
                    for sr in stops:
                        lim_s = f" (measured {sr['measured']:.4g} vs limit {sr['lim']:.4g}, better {sr['better']}, room {sr['room']:.3g})" if sr["better"] != "none" and sr["measured"] is not None and sr["lim"] is not None and sr["room"] is not None else " (no numerical limit)"
                        out.append(f"    stopped: {sr['rule']}{lim_s}")
                        if sr["why"]:
                            out.append(f"      why:   {sr['why'][:200]}")
                else:
                    out.append(f"    stopped: {c['stop_rule'] or '-'}")
                    if c["stop_why"]:
                        out.append(f"    why:     {c['stop_why'][:240]}")
            elif c["state"] == "WAITS":
                out.append(f"    waits:   {c['waits_for'] or '-'}")
                if c["stop_why"] and c["stop_why"] != c["waits_for"]:
                    out.append(f"    why:     {c['stop_why'][:240]}")
            elif c["state"] == "SETTLED ELSEWHERE":
                out.append(f"    settled: {c['settled_kind'] or '-'} by {c['settled_by'] or '-'}")
            elif c["state"] == "CONTRADICTED":
                out.append(f"    contradicted: {c['settled_by'] or '-'}")
            odds_parts = [x for x in (
                f"FPP_m1 (alone)={c['fpp_m1']:.3g}" if c["fpp_m1"] is not None else None,
                f"FPP_m20 (multiplicity)={c['fpp_m20']:.3g}" if c["fpp_m20"] is not None else None,
                f"FPP={c['fpp']:.3g}" if c["fpp"] is not None and c["fpp_m1"] is None else None,
                f"FPP_plain={c['fpp_plain']:.3g}" if c["fpp_plain"] is not None else None,
                f"FPP_used={c['fpp_used']:.3g}" if c["fpp_used"] is not None and c["fpp_m20"] is None else None,
                f"FPP_95={c['fpp_upper_95']:.3g}" if c["fpp_upper_95"] is not None else None,
                f"NFPP={c['nfpp']:.3g}" if c["nfpp"] is not None else None,
                f"NFPP_plain={c['nfpp_plain']:.3g}" if c["nfpp_plain"] is not None else None,
            ) if x]
            if odds_parts:
                out.append("    odds:    " + ", ".join(odds_parts))
            live = _rejudge_marked(db, c, star_rows=cands, star_record_paths=rpaths)
            if live["confirmed_names"]:
                fac_s = f" ({live['confirmed_factor']:.4g}x)" if live["confirmed_factor"] is not None else ""
                out.append(f"    family:  confirmed partner(s) {', '.join(live['confirmed_names'])}{fac_s}")
            if live["missing"]:
                out.append("    family:  record missing")
            elif live["marked"]:
                out.append(f"    family:  {_mark_waits_text(live['waits_for'], live['ready_label'])}")
            elif live["revoked"]:
                out.append("    family:  mark revoked (partner no longer holds)")
            if c["pixels_word"]:
                out.append(f"    pixels:  {c['pixels_word']}")
            if c["earlier_work"]:
                out.append(f"    earlier: {c['earlier_work'][:220]}")
            if c["batch"] or c["doi"] or c["page"]:
                out.append("    release: " + " · ".join(x for x in (f"batch {c['batch']}" if c["batch"] else None, f"DOI {c['doi']}" if c["doi"] else None, c["page"]) if x))
            if c["registry_note"]:
                out.append(f"    reg:     {c['registry_note']}")
            steps = db.execute("select step, state, commit_sha, at from candidate_step where signal_id=? order by at, step", (c["signal_id"],)).fetchall()
            if steps:
                out.append("    steps:   " + "; ".join(f"{r['step']}={r['state'] or '?'}({r['commit_sha'] or '-'}@{(r['at'] or '-')[:10]})" for r in steps))
            trans = db.execute("select at, old_state, new_state, stage, why, version from transition where signal_id=? order by id", (c["signal_id"],)).fetchall()
            if trans:
                out.append("    history:")
                for tr in trans[-8:]:
                    out.append(f"      {(tr['at'] or '-')[:19]}  {(tr['old_state'] or 'NEW')} -> {tr['new_state']} [{tr['stage'] or '-'}] ({tr['version'] or '-'}) {(tr['why'] or '')[:100]}")

        # Legacy searches / old searches for this TIC
        if s["tic"]:
            for t in ("search", "find", "old"):
                cnt = db.execute(f"select count(*) from {t} where tic=?", (s["tic"],)).fetchone()[0]
                if cnt:
                    out.append(f"  {t:9}  {cnt} row{'s' if cnt != 1 else ''}")
    return out


def list_candidates(db, state=None, rule=None, factor=None, stage=None, waits=None, light=None):
    """Returns candidate rows (as dicts) filtered by STATE and optional rule/factor/stage/waits/light (measured light_kind)."""
    if factor is not None:
        need(rule is not None, "--factor needs --rule")
    want_state = state.strip().upper() if state and state.strip().upper() != "ALL" else None
    if want_state:
        need(want_state in STATES, f"unknown state {want_state!r}; one of {', '.join(STATES)}")
    if _is_several_rule(rule) or _is_partner_waits(waits):
        return _query_marked(db, want_state=want_state, rule=rule, factor=factor, stage=stage, waits=waits, light=light)
    rows = db.execute("""
        select c.*, s.radius as star_radius, s.tess_mag as star_tess_mag
        from candidate c left join star s on s.star_key=c.star_key
        order by cast(coalesce(nullif(c.tic, ''), '0') as integer), c.signal_id
    """).fetchall()
    stops_by_sig = collections.defaultdict(list)
    if rule is not None:
        for r in db.execute("select * from candidate_stop order by signal_id, idx").fetchall():
            stops_by_sig[r["signal_id"]].append(r)
    out = []
    for c in rows:
        if want_state and c["state"] != want_state:
            continue
        if stage and (c["stage"] or "").lower() != stage.lower():
            continue
        if light is not None:
            lq = light.strip().lower()
            lk = (c["light_kind"] or "").lower()
            if lq not in lk:
                continue
        matched_stops = None
        if rule is not None:
            if c["state"] != "STOPPED":
                continue
            matched_stops = [sr for sr in stops_by_sig.get(c["signal_id"], ()) if _stop_matches(sr, rule, factor)]
            if not matched_stops:
                continue
        if waits is not None:
            wq = waits.strip().lower()
            if wq and wq != "all" and wq not in (c["waits_for"] or "").lower():
                continue
        d = dict(c)
        if matched_stops:
            _apply_matched_stops(d, matched_stops)
        out.append(d)
    return out


# ---------------------------------------------------------------- decisions, effort, times, summary

def decide(db, tic, period, word, why=""):
    need(word in WORDS, f"the word is one of {', '.join(WORDS)}")
    hit = [r for r in db.execute("select * from find where tic=?", (str(tic),)) if abs(r["period"]/period-1) < .002]
    need(len(hit) == 1, f"{len(hit)} finds of TIC {tic} have {period} days")
    with db:
        db.execute("update find set word=?, why=?, at=? where tic=? and period=?", (word, why, now(), str(tic), hit[0]["period"]))
        told(db, "decide", tic=str(tic), period=hit[0]["period"], word=word, why=why, before=hit[0]["word"])


def spent(db, what, stars=None, tokens=None, minutes=None, model=None, note=""):
    """Work of a model or a person, which leaves no trace in a record. The programs of the pipeline ask no model, so they cost no token."""
    need(what and (tokens is not None or minutes is not None), "what was done, and its tokens or minutes")
    with db:
        db.execute("insert into effort(at, what, stars, tokens, minutes, model, note) values(?,?,?,?,?,?,?)", (now(), what, stars, tokens, minutes, model, note))
        told(db, "effort", work=what, stars=stars, tokens=tokens, minutes=minutes, model=model, note=note)


def middle(x, q=.5):
    x = sorted(x)
    return x[min(len(x)-1, int(q*len(x)))] if x else 0.


def times(db):
    """How long a star takes, step by step: for each step the longest run of each star, as a later one finds most of the work done."""
    steps, stars = {}, {}
    for r in db.execute("select path, step, sum(m) s from (select path, step, nn, max(seconds) m from run group by 1,2,3) group by 1,2"):
        steps.setdefault(r["step"], []).append(r["s"]/60)
        stars.setdefault(r["path"], {})[r["step"]] = r["s"]/60
    whole = [sum(s.values()) for s in stars.values() if "fpp" in s and "short" in s]
    out = [f"from the name of a star to its paper: half of {len(whole)} stars within {middle(whole):.0f} minutes, 9 of 10 within {middle(whole, .9):.0f}. No model is asked: 0 tokens"]
    for k, v in sorted(steps.items(), key=lambda x: -middle(x[1])):
        if middle(v, .9) >= .1:
            out.append(f"  {k:9} {middle(v):5.1f} minutes, 9 of 10 within {middle(v, .9):5.1f}")
    for r in db.execute("select what, count(*) n, sum(stars) s, sum(tokens) t, sum(minutes) m from effort group by 1 order by 4 desc"):
        out.append(f"  {r['what']}: {r['n']} times, {r['s'] or 0} stars, {(r['t'] or 0)/1e6:.2f} million tokens"+(f", {r['t']/r['s']/1e3:.0f} thousand for each star" if r["t"] and r["s"] else "")+(f", {r['m']:.0f} minutes" if r["m"] else ""))
    return out


def summary(db):
    one = lambda q, *a: db.execute(q, a).fetchone()[0]
    n_star, n_cand = one("select count(*) from star"), one("select count(*) from candidate")
    out = []
    if n_cand:
        out.append(f"star book: {n_star:,} stars, {n_cand:,} signals")
        out.append("  states:")
        counts = dict(db.execute("select state, count(*) from candidate group by state").fetchall())
        for st in STATES:
            n = counts.get(st, 0)
            out.append(f"    {st:20} {n:7,}")
        out.append(f"    {'TOTAL':20} {sum(counts.values()):7,}")
        out.append("  funnel by stage:")
        by_stage = collections.defaultdict(collections.Counter)
        for stg, st, n in db.execute("select coalesce(stage, 'listed'), state, count(*) from candidate group by 1, 2").fetchall():
            by_stage[stg][st] += n
        stage_order = list(STAGES) + [k for k in sorted(by_stage) if k not in STAGES]
        for stg in stage_order:
            if stg not in by_stage:
                continue
            tot = sum(by_stage[stg].values())
            bits = ", ".join(f"{n:,} {s}" for s, n in sorted(by_stage[stg].items(), key=lambda x: STATES.index(x[0]) if x[0] in STATES else 99))
            out.append(f"    {stg:12} {tot:7,}  ({bits})")
    n_rec = one("select count(*) from record")
    if n_rec or not n_cand:
        out.append(f"{n_rec} records, {one('select count(distinct tic) from record')} stars, {one('select count(*) from signal')} signals, {one('select count(*) from search')} searches of {one('select count(distinct tic) from search')} stars")
    for r in db.execute("select g.status, s.verdict, count(distinct g.planet) n from goal g join record r on r.list='ours' and r.tic=g.tic join signal s on s.path=r.path where g.list='ours' and abs(s.period/g.period-1)<.003 group by 1,2 order by 1,3 desc"):
        out.append(f"  ours, {r['status'].lower()}: {r['n']} {r['verdict']}")
    known = db.execute("select s.radius a, s.nasa_radius b from signal s where s.nasa is not null and s.radius is not null and s.nasa_radius is not null").fetchall()
    if known:
        valid = one("select count(distinct nasa) from signal where nasa is not null and verdict='VALIDATED'")
        off = sorted(abs(r["a"]/r["b"]-1) for r in known)
        out.append(f"  against NASA: {one('select count(distinct nasa) from signal where nasa is not null')} of its planets measured here, {valid} of them VALIDATED; half of the sizes within {100*off[len(off)//2]:.1f} per cent, 9 of 10 within {100*off[int(.9*len(off))]:.0f}")
    if one("select count(*) from old"):
        out.append(f"  old system: {one('select count(*) from old where looked=1'):,} searches of {one('select count(distinct tic) from old where looked=1'):,} stars, and {one('select count(distinct tic) from old where tic not in (select tic from old where looked=1)'):,} stars that were on a list and never looked at. They do not count as done")
    if n_rec or one("select count(*) from find"):
        out.append(f"  finds: {one('select count(*) from find')}, of which {one('select count(*) from find where ours is not null')} are planets of ours already and {one('select count(*) from find where nasa is not null')} are known to NASA")
    return out


# Closing inventory. A source is evidence of entry, not necessarily a live place.
CLOSE_FIELDS = ("tic", "days", "signal", "place", "issues", "stage", "reason", "age_min",
                "usual_min", "last_bulk", "pass", "odds", "aliases", "sources")


def _tic_number(value):
    m = re.fullmatch(r"(?:TIC[ _-]*)?0*([1-9]\d*)", str(value or "").strip(), re.I)
    return m[1] if m else ""


def _day(value):
    if isinstance(value, dict):
        value = value.get("value")
    value = _num(value)
    return value if value and value > 0 else None


def home_books(storage, bulk_dirs=()):
    # Files in the last take plus later receipts from the same mirrors and
    # earlier runs outside those mirrors. Do not descend into exam trees.
    roots = [storage/d for d in ("book", "in", "skydex_runs", "w3_home", "s2x_home",
             "old_planets", "images252", "request3", "flow/forgotten", "flow/odds_queue",
             "flow/remeasure208", "flow/remeasure_old", "experiments/bulk/kept")]
    roots.extend(sorted(storage.glob("board_*")))
    roots.extend(bulk_dirs)
    files = set()
    def scan(root, depth):
        if is_exam(root) or not root.is_dir() or (root/"star.txt").exists():
            return
        if (root/"bulk.jsonl").is_file() and not (root/"bulk.jsonl").is_symlink():
            files.add((root/"bulk.jsonl").resolve())
            return
        if depth:
            with os.scandir(root) as entries:
                for item in entries:
                    if (not item.name.startswith(".") and not item.name.endswith("_uploads")
                            and item.is_dir(follow_symlinks=False) and item.name not in ("tree", "data")):
                        scan(Path(item.path), depth-1)

    for root in roots:
        if not any(p.lower().startswith("exam") for p in root.resolve().parts):
            scan(root, 3)
    return files


def run_lines(path, sha):
    """Final physical line per slot. A damaged run is never safe to retire."""
    last = {}
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for n, line in enumerate(f, 1):
            digest.update(line)
            try:
                row = json.loads(line)
                if not isinstance(row, dict) or not isinstance(row.get("signal"), str) or not row["signal"].strip():
                    raise ValueError("missing signal")
                last[row["signal"]] = row
            except (ValueError, TypeError) as exc:
                raise ValueError(f"{path} line {n}: {exc}") from exc
    if not last or digest.hexdigest() != sha:
        raise ValueError(f"{path} empty or differs from final copy: {', '.join(last)}")
    return {s: routed(r) for s, r in last.items()}


def onward(storage, pending, source=None):
    """A later attempt must reach the requested stage or explicitly stop.
    The home odds index already consumes dated gate passes in these books."""
    proof = {}
    if source and any(r["next"] == "odds" for r in pending.values()):
        # odds_queue.Index.load keys its cache by absolute path and file stamp.
        cache = storage/"flow/odds_queue/cache"/hashlib.sha256(str(source).encode()).hexdigest()
        index = _read_json(cache) or {}
        st = source.stat()
        if index.get("v") == 2 and index.get("stat") == [st.st_size, st.st_mtime_ns]:
            for gate in index["data"][1].values():
                row = pending.get(gate["signal"])
                at = _parse_utc(row.get("at")) if row else None
                if at and row["next"] == "odds" and at.timestamp() == gate["ts"]:
                    proof[gate["signal"]] = "odds_queue.Index"
    for path in sorted(home_books(storage)):
        if path == source:
            continue
        with path.open("rb") as f:
            for n, line in enumerate(f, 1):
                try:
                    row = json.loads(line)
                    signal = row.get("signal") if isinstance(row, dict) else None
                    old = pending.get(signal)
                    if not old or signal in proof:
                        continue
                    at, then = _parse_utc(row.get("at")), _parse_utc(old.get("at"))
                    if not at or not then or at <= then:
                        continue
                    tic, previous = _tic_number(row.get("tic")), _tic_number(old.get("tic"))
                    if tic and previous and tic != previous:
                        continue
                    days = _day((row.get("settle") or {}).get("period")) or _day(row.get("period_days"))
                    prior = _day((old.get("settle") or {}).get("period")) or _day(old.get("period_days"))
                    if days and prior and not same_period(days, prior, .003):
                        continue
                    if row.get("stage") not in BULK_STAGES:
                        continue
                    if row.get("end") != "STOPPED" and STAGES.index(row["stage"]) < STAGES.index(old["next"]):
                        continue
                    place = routed(row)["next"]
                    if row["end"] == "STOPPED" and not place.startswith("stopped:"):
                        continue
                except (AttributeError, KeyError, TypeError, ValueError):
                    continue  # damage in another run is never a receipt
                proof[signal] = f"{path}:{n}"
    return proof


def queued(local):
    """Read only exact, committed handoffs. No fuzzy matches to older passes."""
    path = local/"board/status/status.sqlite"
    if not path.is_file():
        return {}
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)
    try:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='handoff'").fetchone():
            return {}
        return {(src, s, step): json.loads(raw) for src, s, step, raw in
                db.execute("SELECT source,signal,step,payload FROM handoff WHERE proof='queue'")}
    finally:
        db.close()


def _receipts(db, storage, local, bulk_dirs=()):
    """Yield observations with provenance. Use the signal slot in its own
    run to recover missing coordinates BEFORE matching across runs."""
    flow, public = storage/"flow", storage/"public_now"
    board = local/"experiments/board"

    aliases = collections.defaultdict(set)
    for alias, tic in db.execute("select norm, tic from alias join star using(star_key) where tic != ''"):
        if _tic_number(tic):
            aliases[alias].add(_tic_number(tic))

    def label(path):
        return str(path.relative_to(storage)) if path.is_relative_to(storage) else str(path)

    def event(kind, path, row, **kw):
        name = row.get("signal") or row.get("planet") or row.get("slug") or ""
        days = next((_day(row.get(k)) for k in ("period_days", "period_d", "period", "days")
                     if _day(row.get(k))), None)
        tic = _tic_number(row.get("tic"))
        # A catalogue alias may supply a unique host, never a period.
        host = norm_name(star_part(name))
        if not tic and days and len(aliases[host]) == 1:
            tic = next(iter(aliases[host]))
        return dict(kind=kind, src=label(path), name=name, tic=tic,
                    days=days, **kw)

    def table(path):
        with path.open(newline="", encoding="utf-8-sig") as f:
            yield from csv.DictReader(f)

    def alert(path, reason):
        return event("alarm", path, {}, why=reason)

    snapshots = list((flow/"run").glob("state[0-9]*.csv"))
    if not snapshots and (flow/"state.csv").is_file():
        snapshots.append(flow/"state.csv")
    if not snapshots:
        yield alert(flow/"run", "missing flow state")
    for path in sorted(snapshots, key=lambda p: (p.stat().st_mtime_ns, p.name)):
        stamp = path.stat().st_mtime
        count = 0
        for r in table(path):
            count += 1
            yield event("flow", path, r, stamp=stamp, stage=r["stage"].strip().lower(), why=r.get("stops") or "",
                        out=r.get("out") or "", since=_parse_utc(r.get("stage_since")))
        if not count:
            yield alert(path, "empty flow state")

    for path in (flow/"forgotten/list.csv", storage/"skydex_watch/taken.csv"):
        if not path.is_file():
            yield alert(path, "missing intake list")
    for path in (public/"planets_1.csv", public/"planets_2.csv"):
        if not path.is_file():
            yield alert(path, "missing public table")
    for directory in sorted((public/"batches").glob("batch-*")):
        if not (directory/"planets.csv").is_file():
            yield alert(directory, "missing batch table")
    for kind, paths in (("public", public.glob("planets_[0-9]*.csv")),
                        ("batch", (public/"batches").glob("batch-*/planets.csv"))):
        for path in sorted(paths):
            count = 0
            for r in table(path):
                count += 1
                yield event(kind, path, r, withdrawn=(r.get("status") or "").lower() == "withdrawn")
            if not count:
                yield alert(path, "empty table")

    old = board/"96_old_planets_science/list.csv"
    if old.is_file():
        for row in table(old):
            yield event("old", old, dict(signal=row["planet_label"], tic=row["tic"], period=row["pub_period_d"]))

    for kind, paths in (("forgotten", (flow/"forgotten").glob("*.csv")),
                        ("sky", (storage/"skydex_watch").glob("*.csv")),
                        ("sky", (storage/"in").glob("skydex*/list.csv"))):
        for path in sorted(paths):
            if ".before" in path.name:
                continue
            for r in table(path):
                if path.name in ("list.csv", "open_candidates.csv") and "claim_type" in r:
                    # Pages include asteroids and free-text periods. Only structured
                    # transit entries are countable. Keep incomplete open claims apart.
                    if path.name == "list.csv" and not re.search(r"exoplanet|transit.*planet", r.get("kind", ""), re.I):
                        continue
                    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(?:±.*|d(?:ays?)?)?$", r["period"] or "")
                    if path.name == "list.csv" and not m:
                        continue
                    r["period"] = m[1] if m else None
                if path.name == "taken.csv":
                    r["tic"] = _tic_number(r.get("star"))
                yield event(kind, path, r)

    for root in (flow/"records", flow/"records_paused_skydex"):
        if not root.is_dir() and root == flow/"records":
            yield alert(root, "missing records")
        for rec in sorted(root.glob("*")):
            if is_exam(rec) or not rec.is_dir() or rec.name.startswith("."):
                continue
            who = _read_json(rec/"identity.json") or {}
            listed = _slots(rec)
            nums = {m[1] for p in rec.iterdir()
                    if (m := re.fullmatch(r"(?:planet|fpp)_(\d+)\.json", p.name))}
            if not nums and (rec/"star.txt").is_file():
                nums.update(listed)
                if not nums:
                    yield alert(rec, "record without signal")
            for nn in sorted(nums):
                planet = _read_json(rec/f"planet_{nn}.json") or {}
                days = _day((planet.get("values") or {}).get("period")) or listed.get(nn)
                odds = (_read_json(rec/f"fpp_{nn}.json") or {}).get("values") or {}
                yield event("record", rec, dict(tic=who.get("tic"), period=days, signal=f"{rec.name}.{nn}"),
                            odds=_odds_pair(odds))

    # The two production judge lanes. The accompanying bundle identifies
    # the signals put to that judge, including stars no longer in records.
    hand = board/"98_one_reading_per_star/hand"
    split = board/"106_split_readers"
    for folder, bundles in ((hand/"judge", [hand/"bundle", flow/"bundles", split/"bundles"]),
                            (split/"judge", [flow/"bundles", split/"bundles", hand/"bundle"])):
        if not folder.is_dir():
            yield alert(folder, "missing judge lane")
        for path in sorted(folder.glob("*.judge.json")):
            slug = path.name.split(".")[0]
            if slug.startswith("exam") or not re.fullmatch("[a-zA-Z0-9_-]+", slug):
                continue
            judge = _read_json(path) or {}
            bundle = next((_read_json(b/f"{slug}.json") for b in bundles
                           if (b/f"{slug}.json").is_file()), {}) or {}
            bundle = bundle.get("bundle", bundle)
            tic = (bundle.get("star") or {}).get("tic")
            measured = dict(re.findall(r"Signal (\d+): period=([.\deE+-]+)", judge.get("our_values") or ""))
            slots = {str(r["number"]).zfill(2): r.get("period") for r in bundle.get("signals", [])}
            if measured:
                slots = measured
            if not slots:
                yield event("judge", path, dict(signal=slug, tic=tic))
                continue
            for nn, days in slots.items():
                yield event("judge", path, dict(tic=tic, period=days, signal=f"{slug}.{nn}"))

    files = home_books(storage, bulk_dirs)
    waiting = queued(local)
    # Never open arbitrary paths supplied by a database. Retain vanished
    # receipts as evidence, with an alarm for the vanished source.
    for (source,) in db.execute("select distinct source_file from src_bulk"):
        path = Path(source)
        if any(p.lower().startswith("exam") for p in path.parts):
            continue
        if path.resolve() in files:
            continue
        yield alert(path, "bulk source outside scan")
        for (line,) in db.execute("select line_json from src_bulk where source_file=?", (source,)):
            yield _bulk_event(event, path, json.loads(line), False)
    if not files:
        yield alert(storage, "no bulk receipts")
    for path in sorted(files):
        with path.open() as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict) or not row.get("signal"):
                        raise ValueError
                except ValueError:
                    yield alert(path, f"bad bulk line {n}")
                    continue
                receipt = _bulk_event(event, path, row, True)
                if row.get("end") == "PASSED":
                    try:
                        step = routed(row)["next"]
                    except ValueError as exc:
                        yield alert(path, str(exc))
                    else:
                        if waiting.get((label(path), row["signal"], step)) == dict(row, next=step):
                            receipt["queue"] = step
                yield receipt


def _odds_pair(row):
    # Descriptive only. Individual odds do not include a family correction.
    def value(key):
        x = row.get(key)
        return _num(x.get("value") if isinstance(x, dict) else x)
    f, n = value("fpp"), value("nfpp")
    if f is None or n is None:
        return ""
    return "below" if f < verdict.FPP and n < verdict.NFPP else "at or above"


def _slots(rec):
    result = {}
    for name in ("signals.json", "own_signals.json"):
        for row in (_read_json(rec/name) or {}).get("signals") or []:
            if row.get("number") and _day(row.get("period")):
                result[str(row["number"]).zfill(2)] = _day(row["period"])
    return result


def _bulk_event(event, path, r, on_disk):
    tic = _tic_number(r.get("tic"))
    days = _day((r.get("settle") or {}).get("period")) or _day(r.get("period_days")) or _day(r.get("period"))
    star = re.sub("[^a-z0-9]", "", (r.get("star") or r["signal"].rsplit(".", 1)[0]).lower())
    if on_disk and star and not star.startswith("exam") and (not tic or not days):
        rec = path.parent/star
        actual = _tic_number((_read_json(rec/"identity.json") or {}).get("tic"))
        if actual and tic and tic != actual:
            return event("alarm", path, r, why="run TIC conflict")
        tic = tic or actual
        nn = str(r.get("number") or r["signal"].rsplit(".", 1)[-1]).zfill(2)
        days = days or _slots(rec).get(nn)
    return event("bulk", path, dict(tic=tic, period=days, signal=r["signal"]), raw=r)


def _groups(events):
    """Fixed anchors prevent a chain of approximate matches from bridging
    two periods. A direct match beats a harmonic. Never choose between ties."""
    index = collections.defaultdict(list)
    for e in events:
        if not e["tic"] or not e["days"] or e["kind"] == "alarm":
            yield [e]
            continue
        groups = index[e["tic"]]
        for factors in ((1,), (.5, 2)):
            hits = [g for g in groups if any(abs(e["days"]/g[0]["days"]*k-1) < .003 for k in factors)]
            if hits:
                break
        if len(hits) == 1:
            hits[0].append(e)
        elif hits:
            e["ambiguous"] = True
            yield [e]
        else:
            groups.append([e])
    for groups in index.values():
        yield from groups


def _clocks(groups, stamps):
    """Lower bound on current age, compared to typical observed time to
    exit that stage. Never time across a missing observation."""
    samples = collections.defaultdict(list)
    for group in groups:
        # A mirrored line is one observation. Time from a gate pass or
        # retry to the next different outcome for the same matched signal.
        bulk = set()
        for e in group:
            if e["kind"] == "bulk":
                row = e["raw"]
                at = _parse_utc(row.get("at"))
                if at:
                    bulk.add((at.timestamp(), row.get("stage") or "", row.get("end") or ""))
        prev = None
        for at, stage, end in sorted(bulk):
            if prev and prev[1:] != (stage, end) and at > prev[0]:
                samples[prev[1:]].append(at-prev[0])
            prev = at, stage, end
        flow = {e["stamp"]: e for e in group if e["kind"] == "flow"}
        if not flow:
            continue
        prev = None
        for at in stamps:
            curr = flow.get(at)
            if curr:
                start = curr["since"].timestamp() if curr["since"] else at
                if prev and prev["stage"] == curr["stage"]:
                    start = min(start, prev["start"])
                elif prev:
                    samples[prev["stage"]].append(at-prev["start"])
                curr["start"] = start
            prev = curr
    return {s: middle(values) for s, values in samples.items()}


def _balance(group, latest, usual, hosts=()):
    first = group[0]
    issues = []
    places = set()
    by = collections.defaultdict(list)
    for e in group:
        by[e["kind"]].append(e)
    out = dict(tic=first["tic"], days=first["days"] or "", signal=first["name"],
               aliases="|".join(sorted({e["name"] for e in group})),
               sources="|".join(sorted({e["src"] for e in group})),
               age_min="", usual_min="", stage="", reason="", last_bulk="", odds="", **{"pass": ""})
    if by["alarm"]:
        return dict(out, place="alarm", issues=first["why"])
    if not first["days"] or not first["tic"] or first.get("ambiguous"):
        if by["bulk"]:
            raw = first["raw"]
            out.update(stage=raw.get("stage"), last_bulk=raw.get("end"), reason=raw.get("why"))
        return dict(out, place="unknown", issues="ambiguous identity" if first.get("ambiguous") else "incomplete identity")

    current = [e for e in by["flow"] if e["stamp"] == latest]
    if by["flow"] and not current:
        issues.append("lost from flow")
    public = [e for e in by["public"] if not e["withdrawn"]]
    if public:
        places.add("public")
        if not current:
            issues.append("public outside flow")
        if not by["batch"]:
            issues.append("public without batch")
    if any(e["withdrawn"] for e in by["public"]):
        places.add("settled")
        out["reason"] = "withdrawn"
    if by["batch"] and by["public"] and any(not e["withdrawn"] for e in by["batch"]) != bool(public):
        issues.append("batch status differs")
    if by["batch"] and not by["public"]:
        issues.append("batch outside public")
    if len(by["public"]) > 1 or len(current) > 1 or len(by["batch"]) > 1:
        issues.append("two places")

    for f in current:
        stage = f["stage"]
        if f["out"] and f["out"].lower() != stage:
            issues.append("two places")
        out.update(stage=stage, reason=f["why"] or out["reason"])
        if stage == "public":
            if not public:
                issues.append("flow public without page")
                if by["public"]:
                    issues.append("two places")
        elif stage in ("settled", "confirmed (nasa)", "old 172", "withdrawn"):
            places.add("settled")
        elif stage == "stopped":
            if f["why"]:
                places.add("stopped")
            else:
                issues.append("stop without rule")
        elif stage.startswith("in batch") and public:
            pass
        elif stage in ("passed", "record final", "searched", "read", "judged", "checked",
                       "held", "waiting") or stage.startswith("in batch"):
            places.add("waiting")
            age, typical = latest-f.get("start", latest), usual.get(stage)
            out.update(age_min=round(age/60, 2), usual_min=round(typical/60, 2) if typical else "")
            # A blanket HOLD or WAITS is not evidence of a blocked dependency.
            reason = re.search(r"not covered by passed exam|missing (?:Gaia|public_odds)|"
                               r"gate WAITS: (?:doubted|unanswered)|incomplete prior search:|"
                               r"companion star known|instrumental noise [0-9]", f["why"], re.I)
            if typical and age > typical and not reason:
                issues.append("overdue")
        else:
            issues.append("unknown stage")

    lines = [e["raw"] for e in by["bulk"]]
    last = _pick_last_bulk(lines)
    queue = next((e["queue"] for e in by["bulk"] if e.get("queue") and e["raw"] == last), None)
    pairs = {_odds_pair(r) for r in lines} | {e["odds"] for e in by["record"]}
    out["odds"] = "|".join(sorted(pairs-{""}))
    if last:
        stage = last.get("stage") or ""
        end = last.get("end")
        out["last_bulk"] = f"{end} {stage}"
        passes = [e["raw"] for e in by["bulk"] if e["raw"].get("end") == "PASSED" and
                  any(re.search(rf"(?:^|/){re.escape(h)}(?:[/_]|$)", e["src"]) for h in hosts)]
        if passes and not current and not queue:
            issues.append("server pass outside flow")
            out["pass"] = ",".join(sorted({r.get("stage") or "?" for r in passes}))
        # Bulk lines are history once the signal has a downstream home.
        if not (current or by["public"]):
            why = str(last.get("why") or "").strip()
            out.update(stage=stage, reason=why)
            if end == "STOPPED":
                if stage == "earlier" and why and not last.get("rules") and not last.get("verdict"):
                    places.add("settled")
                elif last.get("stop_rule") or last.get("rules") or last.get("failed_rules") or (
                        stage == "odds" and ((_num(last.get("fpp")) or 0) >= verdict.FPP or
                                             (_num(last.get("nfpp")) or 0) >= verdict.NFPP)) or (
                        stage in BULK_STAGES and why and stage not in ("gates", "odds", "earlier")):
                    rule = _classify_bulk_stop(last)[2]
                    if rule:
                        out["reason"] = rule
                        places.add("stopped")
                if not places:
                    issues.append("stop without rule")
            elif end in ("WAITS", "ERROR"):
                places.add("waiting")
                if end == "ERROR" or not why:
                    issues.append("retry needs review")
            elif queue:
                places.add("waiting")
                out["reason"] = queue+" queue"
            elif end == "PASSED" and stage == "gates" and _parse_utc(last.get("at")):
                # odds_queue.Index enumerates all gate passes, including pauses.
                places.add("waiting")
                out["reason"] = "odds queue"
            at = _parse_utc(last.get("at"))
            if at and latest and "waiting" in places and latest >= at.timestamp():
                age = latest-at.timestamp()
                typical = usual.get((stage, end))
                out.update(age_min=round(age/60, 2), usual_min=round(typical/60, 2) if typical else "")
                if typical and age > typical and not any(e.get("paused") for e in group):
                    issues.append("overdue")
    if by["old"] and not current and not by["public"]:
        issues.append("old list outside flow")
    if not places and any(e.get("paused") for e in group):
        places.add("waiting")
        out["reason"] = "Skydex owner pause (stop_watch)"
    if not places and "two places" not in issues:
        issues.append("no place")
    if len(places) > 1:
        issues.append("two places")
    place = "multiple" if "two places" in issues else next(iter(places), "none")
    return dict(out, place=place, issues="|".join(dict.fromkeys(issues)))


def _hosts(local):
    """The other computers, by the names of their private settings and of what was kept from them. No name stands in the program."""
    return sorted({p.stem for p in (local/"servers").glob("*.sh")} |
                  {p.name for p in (local/"experiments/bulk/kept").glob("*") if p.is_dir()})


def close_books(db, storage, local=LOCAL, bulk_dirs=()):
    public = Path(storage)/"public_now"
    before = public.resolve()
    events = list(_receipts(db, Path(storage), Path(local), bulk_dirs))
    if before != public.resolve():
        raise ValueError("publication changed during check, repeat on one release")
    if (Path(storage)/"skydex_watch/stop_watch").is_file():
        for event in events:
            if "skydex" in event["src"].lower():
                event["paused"] = True
    stamps = sorted({e["stamp"] for e in events if e["kind"] == "flow"})
    # Anchor on the most recent flow snapshot before historical rows.
    events.sort(key=lambda e: -e.get("stamp", 0))
    groups = list(_groups(events))
    usual = _clocks(groups, stamps)
    hosts = _hosts(Path(local))
    return [_balance(g, stamps[-1] if stamps else None, usual, hosts) for g in groups]


def check_books(db, a):
    # An explicit isolated test/legacy book can still check its internal
    # invariants without consulting production. Default CLI checks both.
    storage = a.storage or Path("/mnt/storage/autolab")
    if not a.storage and a.db and not a.balance and a.local != LOCAL:
        storage = a.local if (a.local/"flow").is_dir() else None
    rows = close_books(db, storage, a.local, a.bulk or ()) if storage else []
    problems = [(k, w) for k, w in gaps(db) if a.kind in k and w.startswith(a.list)]
    if not storage and a.bulk:
        # Inspect unfiled errors without refreshing the book.
        for path in discover_bulk_and_records(a.bulk, ())[0]:
            with path.open() as f:
                for line in f:
                    if line.strip():
                        row = json.loads(line)
                        if row.get("end") == "ERROR":
                            problems.append(("bulk error", row.get("signal", str(path))))
    stream = sys.stderr if a.balance else sys.stdout
    if a.balance:
        writer = csv.DictWriter(sys.stdout, CLOSE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    elif rows:
        for r in rows:
            if r["issues"]:
                print(r["issues"], r["signal"], r["tic"], r["days"], r["sources"])
    for kind, what in problems:
        print(kind, what, file=stream)
    if rows:
        totals = collections.Counter(r["place"] for r in rows)
        entered = len(rows)-totals["alarm"]-totals["unknown"]
        accounted = sum(r["place"] in ("waiting", "stopped", "settled", "public")
                        and "two places" not in r["issues"] for r in rows)
        print(f"entered {entered}, singly accounted {accounted}, {dict(totals)}", file=stream)
        print(dict(collections.Counter(i for r in rows for i in r["issues"].split("|") if i)), file=stream)
    print(f"{len(problems)} internal gaps", file=stream)
    return int(bool(problems) or any(r["issues"] for r in rows))


def _build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    subs = ap.add_subparsers(dest="do", required=True)
    def add_db(p):
        p.add_argument("--db", type=Path, default=None, help="path to ledger SQLite file (default .local/ledger.db)")
    def add_take_opts(p):
        add_db(p)
        p.add_argument("--local", type=Path, default=LOCAL, help="local working directory (default .local)")
        p.add_argument("--pool", type=Path, default=None, help="pool directory holding signals.csv and out.csv")
        p.add_argument("--bulk", type=Path, nargs="*", default=None, help="bulk folders (bulk.jsonl + star records)")
        p.add_argument("--records", type=Path, nargs="*", default=None, help="extra star record folders (e.g. survivors/records)")
        p.add_argument("--registry", type=Path, default=None, help="read-only old-pipeline registry SQLite path")
        p.add_argument("--no-registry", action="store_true", help="do not read the old-pipeline registry")
        p.add_argument("--no-ours", action="store_true", help="skip reading .local/ours legacy goal list")
        p.add_argument("--force", action="store_true", help="re-read all sources even if mtime/size did not change")

    first = subs.add_parser("first", help="signals with no earlier dated candidate or validation in saved evidence")
    first.add_argument("folder", type=Path, help="findings folder containing stars/")
    first.add_argument("--day", type=datetime.date.fromisoformat, help="comparison day, defaults to the recorded release or search day")

    p_take = subs.add_parser("take", allow_abbrev=False, help="read records, pool, bulk lines and registry incrementally")
    add_take_opts(p_take)

    p_check = subs.add_parser("check", allow_abbrev=False, help="read-only balance and every gap (exit 1 if any)")
    add_db(p_check)
    p_check.add_argument("--local", type=Path, default=LOCAL)
    p_check.add_argument("--bulk", type=Path, nargs="*")
    # Accept legacy invocations, but never ingest their sources on a read.
    for opt in ("--no-ours", "--no-registry", "--force"):
        p_check.add_argument(opt, action="store_true", help=argparse.SUPPRESS)
    for opt in ("--pool", "--registry"):
        p_check.add_argument(opt, help=argparse.SUPPRESS)
    p_check.add_argument("--records", nargs="*", help=argparse.SUPPRESS)
    p_check.add_argument("--storage", type=Path, help="flow, public_now and server mirrors")
    p_check.add_argument("--balance", action="store_true", help="print the full closing CSV on stdout")
    p_check.add_argument("--kind", default="", help="only gaps of this kind")
    p_check.add_argument("--list", default="", help="only gaps of this list, for example ours")

    p_star = subs.add_parser("star", allow_abbrev=False, help="one short page for a star by any catalogue name")
    p_star.add_argument("words", nargs="+", help="star name (e.g. TIC 101641905 or TOI-1225)")
    add_db(p_star)

    p_list = subs.add_parser("list", allow_abbrev=False, help="list signals by state and optional filters")
    p_list.add_argument("words", nargs="*", help="state name (or ALL)")
    add_db(p_list)
    p_list.add_argument("--rule", default=None, help="filter STOPPED signals by rule name or alias")
    p_list.add_argument("--factor", type=float, default=None, help="with --rule: within factor F of the limit")
    p_list.add_argument("--stage", default=None, help="filter by stage")
    p_list.add_argument("--waits", default=None, help="filter by waits_for substring")
    p_list.add_argument("--light", default=None, help="filter by measured light kind (e.g. K2, two-minute, full images)")
    p_list.add_argument("--csv", "--out", dest="csv_out", type=Path, default=None, help="write CSV output to FILE")

    p_again = subs.add_parser("again", allow_abbrev=False, help="signals to ask again, in tools/bulk CSV form")
    add_db(p_again)
    p_again.add_argument("--rule", default=None, help="STOPPED signals matching rule name or alias")
    p_again.add_argument("--factor", type=float, default=None, help="with --rule: within factor F of the limit")
    p_again.add_argument("--older-than", default=None, help="signals whose --step ran before commit C")
    p_again.add_argument("--step", default=None, help="with --older-than: step name S")
    p_again.add_argument("--waits", default=None, help="WAITS signals waiting for archive/source Y")
    p_again.add_argument("--stage", default=None, help="filter by stage")
    p_again.add_argument("--light", default=None, help="ran signals whose measured light kind matches L (excludes LISTED/SETTLED/PUBLISHED)")
    p_again.add_argument("--csv", "--out", dest="csv_out", type=Path, default=None, help="write CSV output to FILE")
    p_again.add_argument("--repo", type=Path, default=None, help="git repository for commit ancestry (read-only)")

    p_summary = subs.add_parser("summary", allow_abbrev=False, help="the funnel, one line per state and per stage")
    add_db(p_summary)

    p_search = subs.add_parser("search", allow_abbrev=False, help="file a search result under its content key")
    p_search.add_argument("words", nargs=2, metavar=("RECORD", "FILE"))

    p_decide = subs.add_parser("decide", allow_abbrev=False, help="record a human decision on a find")
    p_decide.add_argument("words", nargs="+", help="TIC PERIOD WORD [WHY...]")
    add_db(p_decide)

    p_times = subs.add_parser("times", allow_abbrev=False, help="how long each step takes")
    add_db(p_times)

    p_spent = subs.add_parser("spent", allow_abbrev=False, help="record external model/human effort")
    p_spent.add_argument("words", nargs="+", help="WHAT STARS TOKENS [MINUTES] [NOTE...]")
    add_db(p_spent)
    return ap


def main(argv=None):
    ap = _build_parser()
    a = ap.parse_args(argv)
    if a.do == "first":
        import first_evidence as evidence
        if not (a.folder/"stars").is_dir():
            ap.error("expected a findings folder with stars/")
        columns = ["planet", "comparison_day", "first_listing_state", "first_listed_by", *evidence.DETAILS]
        out = csv.DictWriter(sys.stdout, columns, lineterminator="\n")
        out.writeheader()
        out.writerows(evidence.first_rows(a.folder, a.day or ""))
        return 0
    db = None
    try:
        if a.do == "search":
            key, new = file_search(*a.words)
            print(key, "filed" if new else "was there already")
            return 0
        db = book(a.db, readonly=a.do not in ("take", "decide", "spent"))
        if a.do != "take" and db.execute("pragma user_version").fetchone()[0] != SHAPE:
            raise ValueError("old book shape, run ledger take first")
        if a.do not in ("take", "decide", "spent"):
            db.execute("begin")  # One snapshot for all queries in this answer.
        if a.do == "take":
            d_pool, d_bulk, d_recs, d_reg = default_sources(a.local)
            pool_dir = a.pool if a.pool is not None else d_pool
            bulk_dirs = a.bulk if a.bulk is not None else d_bulk
            record_dirs = a.records if a.records is not None else d_recs
            reg_path = None if a.no_registry else (a.registry if a.registry is not None else d_reg)
            planets = []
            if not a.no_ours and not a.no_registry and reg_path and Path(reg_path).is_file():
                import ours
                planets = ours.planets(reg_path)
            take(db, a.local, planets=planets, theirs={} if a.no_ours else None,
                 pool_dir=pool_dir, bulk_dirs=bulk_dirs, record_dirs=record_dirs, registry_path=reg_path,
                 include_ours=not a.no_ours, force=a.force)
            if a.db is None:
                old_searches(db)
        if a.do == "spent":
            spent(db, a.words[0], int(a.words[1]), int(a.words[2]), float(a.words[3]) if len(a.words) > 3 else None, None, " ".join(a.words[4:]))
        if a.do in ("times", "spent"):
            print("\n".join(times(db)))
            return 0
        if a.do == "decide":
            decide(db, a.words[0], float(a.words[1]), a.words[2], " ".join(a.words[3:]))
        elif a.do == "check":
            return check_books(db, a)
        elif a.do == "star":
            print("\n".join(star_page(db, " ".join(a.words))))
            return 0
        elif a.do == "list":
            state_arg = " ".join(a.words) if a.words else "ALL"
            rows = list_candidates(db, state=state_arg, rule=a.rule, factor=a.factor, stage=a.stage, waits=a.waits, light=a.light)
            rsumm = matched_rules_summary(rows) if a.rule else ""
            if a.csv_out:
                write_bulk_csv(rows, a.csv_out)
                print(f"{len(rows)} signals written to {a.csv_out}")
                if rsumm:
                    print(rsumm)
            else:
                for c in rows:
                    detail = c["stop_rule"] or c["waits_for"] or c["settled_by"] or c["doi"] or ""
                    print(f"{c['signal_id']:20} {c['state']:19} {(c['stage'] or '-'):10} {detail[:90]}")
                print(f"{len(rows)} signals")
                if rsumm:
                    print(rsumm)
            return 0
        elif a.do == "again":
            rows = again(db, rule=a.rule, factor=a.factor, older_than=a.older_than, step=a.step, waits=a.waits, stage=a.stage, light=a.light, repo=a.repo)
            rsumm = matched_rules_summary(rows) if a.rule else ""
            text = write_bulk_csv(rows, a.csv_out)
            if a.csv_out:
                print(f"{len(rows)} signals written to {a.csv_out}")
                if rsumm:
                    print(rsumm)
            else:
                print(text, end="")
                if rsumm:
                    print(rsumm, file=sys.stderr)
            return 0
        else:
            print("\n".join(summary(db)))
        return 0
    except BrokenPipeError:
        return 0
    except (ValueError, OSError, KeyError, sqlite3.Error) as exc:
        print("HOLD", exc)
        return 2
    finally:
        if db is not None:
            db.close()


if __name__ == "__main__":
    raise SystemExit(main())
