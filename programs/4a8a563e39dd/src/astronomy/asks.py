"""One shared per-archive question queue for the whole computer: no star process ever waits for an archive.

Every (star, source) question is one row in one SQLite WAL database (default /mnt/storage/autolab/asks/asks.sqlite,
override via AUTOLAB_ASKS). Host slots and start rates follow the published pace.
Each host/service pair has its own latency measurements (Tukey outer fence) and AIMD backoff.

All network I/O goes strictly through archives.send_ (OneDoor invariant).
Answers are stored atomically as content-addressed gzipped blobs on receipt, so a SIGKILL loses nothing and
no fresh question is ever asked twice by any copy of the program.
"""
import contextlib
import csv
import datetime
import gzip
import functools
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import threading
import time
import urllib.parse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "autolab")]
import archives
import source_routes as routes
import vizier_gap

STORAGE_ASKS = Path("/mnt/storage/autolab/asks")

# Published / documented rate limits and concurrency (same baseline as archives.PACE).
# Each entry: (min_pause_s, max_concurrent, published_basis)
LIMITS = {
    "export.arxiv.org": (3.0, 1, "arXiv API Terms of Use: 1 req / 3 s, single connection"),
    "arxiv.org": (3.0, 1, "arXiv API Terms of Use: 1 req / 3 s, single connection"),
    "oaipmh.arxiv.org": (3.2, 1, "arXiv API Terms of Use: 1 req / 3 s, single connection (OAI-PMH)"),
    "api.github.com": (2.1, 1, "GitHub REST Search API: 30 req/min"),
    "gh": (2.1, 1, "GitHub REST Search API: 30 req/min"),
    "gh code": (6.5, 1, "GitHub Code Search API: 10 req/min"),
    "api.semanticscholar.org": (3.0, 1, "Semantic Scholar unauthenticated pool: 100 req / 5 min"),
    "zenodo.org": (0.6, 3, "Zenodo REST API: 60-100 req/min"),
    "api.openalex.org": (0.3, 2, "OpenAlex polite pool: 10 req/s"),
    "cds.unistra.fr": (1.0, 1, "CDS policy: stay well below 5-6 req/s across all CDS hosts"),
    "cdsweb.u-strasbg.fr": (1.0, 1, "CDS policy: 1 req/s, single connection"),
    "simbad.cds.unistra.fr": (1.0, 1, "CDS policy (Card 62): 1 req/s, single connection"),
    "simbad.cfa.harvard.edu": (1.0, 1, "CDS mirror (Card 62): 1 req/s, single connection"),
    "simbad.idia.ac.za": (1.0, 1, "CDS mirror (Card 62): 1 req/s, single connection"),
    "simbad.u-strasbg.fr": (1.0, 1, "CDS legacy host (Card 62): 1 req/s, single connection"),
    "simbad.harvard.edu": (1.0, 1, "CDS legacy mirror (Card 62): 1 req/s, single connection"),
    "vizier.cfa.harvard.edu": (0.2, 9, "CDS VizieR Harvard polite pool (archives.PACE)"),
    "vizier.idia.ac.za": (0.2, 3, "CDS VizieR IDIA polite pool (archives.PACE)"),
    routes.CHINA: (1., 2, "China-VO: at most one start per second, two outstanding"),
    "vizier.cds.unistra.fr": (0.5, 3, "CDS VizieR Strasbourg polite pool (archives.PACE)"),
    "exofop.ipac.caltech.edu": (0.2, 4, "IPAC ExoFOP polite concurrency (archives.PACE)"),
    "exoplanetarchive.ipac.caltech.edu": (0.2, 4, "NASA Exoplanet Archive TAP polite concurrency"),
    "koa.ipac.caltech.edu": (0.2, 8, "IPAC KOA TAP polite concurrency"),
    "neid.ipac.caltech.edu": (0.2, 4, "IPAC NEID TAP polite concurrency"),
    "gea.esac.esa.int": (0.2, 5, "ESA Gaia TAP polite concurrency"),
    "mast.stsci.edu": (0.2, 6, "MAST API polite concurrency"),
    "archive.stsci.edu": (0.3, 4, "MAST static/bulk polite concurrency"),
    "archive.eso.org": (1.0, 1, "ESO TAP async single queue slot (Card 66)"),
    "spectroscopy-webapp-pg.obsuksprd2.unige.ch": (1.0, 1, "DACE public API polite limit (Card 66)"),
    "archives.ia2.inaf.it": (1.0, 1, "IA2 TNG async TAP: 1 job at a time (2 concurrent timed out in live test)"),
    "ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca": (0.5, 2, "CADC TAP polite limit"),
    "auto-fpp.com": (0.4, 2, "auto-fpp polite limit"),
    "skydex.org": (0.5, 2, "Skydex polite limit"),
}

# Cache TTLs in seconds: immutable data releases live 1 year; dynamic catalogues live 7 days (= prior.OLDEST);
# control stars live 3 hours (= prior.SAMEDAY / 2).
IMMUTABLE_HOSTS = frozenset({"gea.esac.esa.int"})
TTL_IMMUTABLE = 365 * 86400
TTL_DEFAULT = 7 * 86400
TTL_CONTROL = 3 * 3600

# Statistical / protocol constants (published, not invented):
# Tukey (1977) outer fence = Q3 + 3 * IQR; Jacobson (1988) AIMD multiplicative decrease 0.5, additive increase +1.
TUKEY_K = 3.0
MIN_BASELINE_N = 20
RECENT_WINDOW = 15
BACKOFF_BASE = 15.0
BACKOFF_CAP = 900.0
SHUT_FAILS = 20
SHUT_SPAN = 6 * 3600
SHUT_REST = 86400
APART_S = 10.0

# Only services with a matching background control in source_watch. A science
# request must not be the outage probe. Keep all existing host and service rests.
PROBED = {"ntrs.nasa.gov|lookup", "vizier.cfa.harvard.edu|name",
          "vizier.cfa.harvard.edu|cone", "vizier.cfa.harvard.edu|catalogue"}

# Start at serve_stars' 600 s interval. Use the queue's default three
# attempts and exponential backoff. Server holds still take precedence.
PRIOR_PAUSES = tuple(600 * 2**i for i in range(3))

SCHEMA = """
CREATE TABLE IF NOT EXISTS prior_retry (
    slug TEXT NOT NULL, source_id TEXT NOT NULL, attempt INTEGER NOT NULL,
    due REAL, started REAL, reason TEXT NOT NULL, PRIMARY KEY(slug, source_id)
);
CREATE TABLE IF NOT EXISTS hosts (
    host TEXT PRIMARY KEY,
    pause REAL NOT NULL DEFAULT 0.4,
    many INT NOT NULL DEFAULT 2,
    cur_many INT NOT NULL DEFAULT 2,
    state TEXT NOT NULL DEFAULT 'ok',
    aside_until REAL,
    aside_why TEXT,
    backoff_until REAL NOT NULL DEFAULT 0,
    consec_fail INT NOT NULL DEFAULT 0,
    consec_ok INT NOT NULL DEFAULT 0,
    shut_count INT NOT NULL DEFAULT 0,
    shut_since REAL,
    last_ok REAL,
    last_err REAL,
    last_err_msg TEXT,
    base_p50 REAL,
    base_q75 REAL,
    base_iqr REAL,
    base_p95 REAL,
    base_p99 REAL,
    recent_p50 REAL,
    recent_n INT NOT NULL DEFAULT 0,
    updated_at REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS services (
    key TEXT PRIMARY KEY, state TEXT DEFAULT 'unknown', since REAL, last_probe REAL,
    limited_until REAL DEFAULT 0, alerted REAL, mirror TEXT, hint TEXT, hint_at REAL
);
CREATE TABLE IF NOT EXISTS source_messages (
    id INTEGER PRIMARY KEY, service TEXT, since REAL, at REAL, recovered INT, sentence TEXT,
    UNIQUE(service, since, recovered)
);
CREATE TABLE IF NOT EXISTS samples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    host TEXT NOT NULL,
    at REAL NOT NULL,
    ok INT NOT NULL,
    status INT,
    seconds REAL,
    bytes INT,
    error TEXT,
    batch_n INT NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_samples_host_at ON samples(host, at);

CREATE TABLE IF NOT EXISTS cache (
    req_key TEXT PRIMARY KEY,
    host TEXT NOT NULL,
    url TEXT NOT NULL,
    at REAL NOT NULL,
    ttl_s REAL NOT NULL,
    done_json TEXT NOT NULL,
    body_path TEXT NOT NULL,
    body_sha256 TEXT NOT NULL,
    body_bytes INT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_cache_host ON cache(host);

CREATE TABLE IF NOT EXISTS stars (
    slug TEXT PRIMARY KEY,
    label TEXT NOT NULL,
    record_dir TEXT NOT NULL,
    periods_json TEXT NOT NULL DEFAULT '[]',
    depth REAL,
    quick INT NOT NULL DEFAULT 1,
    priority REAL NOT NULL DEFAULT 1.0,
    who_json TEXT,
    status TEXT NOT NULL DEFAULT 'queued',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    assembled_at REAL,
    prior_sha256 TEXT,
    error TEXT
);
CREATE INDEX IF NOT EXISTS idx_stars_status ON stars(status, priority);

CREATE TABLE IF NOT EXISTS asks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    star_slug TEXT NOT NULL,
    source_id TEXT NOT NULL,
    host TEXT NOT NULL,
    must INT NOT NULL DEFAULT 1,
    phase TEXT NOT NULL DEFAULT 'source',
    priority REAL NOT NULL DEFAULT 1.0,
    req_key TEXT NOT NULL,
    ask_json TEXT NOT NULL,
    batch_kind TEXT,
    state TEXT NOT NULL DEFAULT 'pending',
    claimed_by TEXT,
    claimed_at REAL,
    lease_until REAL,
    tries INT NOT NULL DEFAULT 0,
    max_tries INT NOT NULL DEFAULT 3,
    next_try_at REAL NOT NULL DEFAULT 0,
    answered_host TEXT,
    answered_at REAL,
    done_json TEXT,
    body_path TEXT,
    error TEXT,
    late_checked INT NOT NULL DEFAULT 0,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    UNIQUE(star_slug, source_id, req_key)
);
CREATE INDEX IF NOT EXISTS idx_asks_dequeue ON asks(host, state, next_try_at, priority, id);
CREATE INDEX IF NOT EXISTS idx_asks_star ON asks(star_slug, must, state);
CREATE INDEX IF NOT EXISTS idx_asks_req ON asks(req_key, state);
CREATE INDEX IF NOT EXISTS idx_asks_late ON asks(late_checked, must, state);
"""


def asks_dir(path=None):
    """One shared directory for the whole computer: AUTOLAB_ASKS > /mnt/storage/autolab/asks > archives.HOME/asks."""
    if path is not None:
        return Path(path)
    if os.environ.get("AUTOLAB_ASKS"):
        return Path(os.environ["AUTOLAB_ASKS"])
    if STORAGE_ASKS.parent.is_dir() and os.access(STORAGE_ASKS.parent, os.W_OK):
        return STORAGE_ASKS
    return Path(archives.HOME) / "asks"


def host_of(ask):
    """Canonical host/bucket name for an ask dict."""
    url = ask.get("url") or ""
    if ask.get("how") == "gh":
        return "gh code" if "/search/code" in url else "gh"
    return urllib.parse.urlsplit(url).hostname or "unknown"


def pace_of(host):
    """(pause_s, max_concurrent) from LIMITS / archives.PACE."""
    host = host.partition("|")[0]
    if host == "api.semanticscholar.org" and os.environ.get("S2_API_KEY"):
        return 1.1, 1
    if host in LIMITS:
        return LIMITS[host][0], LIMITS[host][1]
    if host in archives.PACE:
        return archives.PACE[host]
    if host in routes.MANAGED:
        return 1., 1
    return 0.4, 2


def req_key(ask):
    """Deterministic SHA-256 identity of a question (method, URL, body, completeness constraints)."""
    data = ask.get("data")
    if isinstance(data, (bytes, bytearray)):
        d_sig = hashlib.sha256(data).hexdigest()
    elif data:
        d_sig = hashlib.sha256(str(data).encode("utf-8")).hexdigest()
    else:
        d_sig = ""
    parts = dict(
        how=ask.get("how", "get"),
        url=ask.get("url", ""),
        data=d_sig,
        tables=sorted(ask.get("tables") or []),
        rows=ask.get("rows"),
        no_overflow=bool(ask.get("no_overflow")),
    )
    if ask.get("code_retry"):
        parts["code_retry"] = True
    return hashlib.sha256(json.dumps(parts, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def ttl_for(ask, phase="source"):
    """Lifetime in seconds for a cached answer."""
    if ask.get("ttl_s") is not None:
        return float(ask["ttl_s"])
    if phase == "control":
        return TTL_CONTROL
    env = os.environ.get("AUTOLAB_ASK_TTL")
    if env:
        return float(env)
    h = host_of(ask)
    if h in IMMUTABLE_HOSTS:
        return TTL_IMMUTABLE
    if h == "mast.stsci.edu" and "Mast.Catalogs.Filtered.Tic" in str(ask.get("url", "")) + str(ask.get("data", "")):
        return TTL_IMMUTABLE
    return TTL_DEFAULT


def quantile(xs, q):
    if not xs:
        return None
    s = sorted(xs)
    idx = (len(s) - 1) * q
    lo = int(idx)
    hi = min(len(s) - 1, lo + 1)
    return s[lo] + (s[hi] - s[lo]) * (idx - lo)


def parse_until(spec, now_ts=None):
    """Parse --until DAY ('YYYY-MM-DD', 'YYYY-MM-DDTHH:MM', '24h', '2d', 'tomorrow') into UTC epoch seconds."""
    now_ts = time.time() if now_ts is None else float(now_ts)
    s = str(spec).strip()
    if s.lower() == "tomorrow":
        dt = datetime.datetime.fromtimestamp(now_ts, datetime.timezone.utc) + datetime.timedelta(days=1)
        return dt.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([smhd])", s, re.I)
    if m:
        unit = {"s": 1, "m": 60, "h": 3600, "d": 86400}[m[2].lower()]
        return now_ts + float(m[1]) * unit
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        dt = datetime.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc) + datetime.timedelta(days=1)
        return dt.timestamp()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"):
        try:
            return datetime.datetime.strptime(s, fmt).replace(tzinfo=datetime.timezone.utc).timestamp()
        except ValueError:
            continue
    raise ValueError(f"cannot parse --until value {spec!r}; use YYYY-MM-DD, YYYY-MM-DDTHH:MM, 24h, or 2d")


def fmt_age(sec):
    if sec is None or sec < 0:
        return "-"
    if sec < 60:
        return f"{sec:.0f}s"
    if sec < 3600:
        return f"{sec/60:.0f}m"
    if sec < 86400:
        return f"{sec/3600:.1f}h"
    return f"{sec/86400:.1f}d"


def _pid_alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except (OSError, ValueError):
        return False


def _prep_serialize(obj):
    import base64
    if isinstance(obj, (bytes, bytearray)):
        return {"__b64__": base64.b64encode(bytes(obj)).decode("ascii")}
    if isinstance(obj, dict):
        return {k: _prep_serialize(v) for k, v in obj.items() if not callable(v)}
    if isinstance(obj, (list, tuple)):
        return [_prep_serialize(x) for x in obj]
    return obj


def _serialize_ask(ask):
    """JSON-safe serialization of an ask dict (bytes data encoded as base64)."""
    return json.dumps(_prep_serialize(ask), separators=(",", ":"), default=str)


def _deserialize_ask(text):
    import base64
    d = json.loads(text)
    def fix(obj):
        if isinstance(obj, dict):
            if "__b64__" in obj and len(obj) == 1:
                return base64.b64decode(obj["__b64__"])
            return {k: fix(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [fix(x) for x in obj]
        return obj
    return fix(d)


_SHARED_LOCK = threading.Lock()
_HELD, _HELD_LOCK = {}, threading.Lock()    # database file: [(thread, connection)]


def shared_db():
    """Reuse the existing thread-local connections across direct fetchers and streamed files."""
    # lru_cache allows concurrent misses. Only one thread should initialise
    # the WAL and schema when the first batch of files starts together.
    with _SHARED_LOCK:
        return _shared_db(asks_dir())


@functools.lru_cache(maxsize=4)
def _shared_db(folder):
    return AsksDB(folder)


class AsksDB:
    """Thread-safe, multi-process-safe WAL SQLite store for all archive questions, health, and cached blobs."""

    def __init__(self, folder=None):
        self.folder = asks_dir(folder)
        self.db_path = self.folder / "asks.sqlite"
        self.blobs_dir = self.folder / "blobs"
        self.late_log = self.folder / "late_corrections.jsonl"
        self._local = threading.local()
        self.folder.mkdir(parents=True, exist_ok=True)
        self.blobs_dir.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def conn(self):
        c = getattr(self._local, "conn", None)
        if c is None:
            c = self._of_the_dead()
            if c is None:
                c = sqlite3.connect(str(self.db_path), timeout=30.0, isolation_level=None, check_same_thread=False)
            with _HELD_LOCK:
                _HELD.setdefault(str(self.db_path), []).append((threading.current_thread(), c))
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA journal_mode=WAL")
            c.execute("PRAGMA synchronous=NORMAL")
            c.execute("PRAGMA busy_timeout=30000")
            c.execute("PRAGMA foreign_keys=ON")
            self._local.conn = c
        return c

    def _of_the_dead(self):
        """A connection whose thread has ended, to be used again. SQLite keeps the file of a closed connection open while another connection holds a lock, so short threads would use up the open files of the process."""
        with _HELD_LOCK:
            held = _HELD.get(str(self.db_path), [])
            for i, (thread, c) in enumerate(held):
                if not thread.is_alive():
                    del held[i]
                    if c.in_transaction:
                        c.rollback()
                    return c
        return None

    def close(self):
        c = getattr(self._local, "conn", None)
        if c is not None:
            with _HELD_LOCK:
                held = _HELD.get(str(self.db_path), [])
                held[:] = [h for h in held if h[1] is not c]
            c.close()
            self._local.conn = None

    def _init_schema(self):
        c = self.conn()
        c.executescript(SCHEMA)
        with self._tx():
            if 'service' not in {r[1] for r in c.execute('PRAGMA table_info(asks)')}:
                c.execute("ALTER TABLE asks ADD COLUMN service TEXT")
            # The table keeps what it learned (cur_many), but the limits are those of this program.
            for host, pause, many, cur in c.execute("SELECT host, pause, many, cur_many FROM hosts").fetchall():
                want = pace_of(host)
                if (pause, many) != want:
                    c.execute("UPDATE hosts SET pause=?, many=?, cur_many=? WHERE host=?",
                              (*want, want[1] if cur >= many else min(cur, want[1]), host))
            c.execute("CREATE INDEX IF NOT EXISTS idx_service ON asks(service, state)")
            for row in c.execute("SELECT id,host,ask_json FROM asks WHERE service IS NULL"):
                ask = _deserialize_ask(row['ask_json'])
                key = routes.service(ask,row['host'])
                c.execute("UPDATE asks SET service=? WHERE id=?", (key,row['id']))


    @contextlib.contextmanager
    def _tx(self, c=None):
        c = c or self.conn()
        for attempt in range(20):
            try:
                c.execute("BEGIN IMMEDIATE")
                break
            except sqlite3.OperationalError as exc:
                if "locked" in str(exc).lower() and attempt < 19:
                    time.sleep(0.02 * (attempt + 1))
                    continue
                raise
        try:
            yield c
            c.execute("COMMIT")
        except Exception:
            try:
                c.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise

    # ---- content-addressed atomic blobs
    def write_blob(self, body: bytes):
        sha = hashlib.sha256(body).hexdigest()
        rel = f"{sha[:2]}/{sha}.gz"
        dst = self.blobs_dir / rel
        if not dst.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_name(f".{sha}.{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_bytes(gzip.compress(body, compresslevel=3, mtime=0))
            os.replace(tmp, dst)
        return sha, rel

    def read_blob(self, rel: str) -> bytes:
        return gzip.decompress((self.blobs_dir / rel).read_bytes())

    # ---- host health, Tukey slow detection, Jacobson AIMD, aside/back
    def ensure_host(self, host, c=None):
        pause, many = pace_of(host)
        now_ts = time.time()
        def _do(conn):
            conn.execute(
                "INSERT OR IGNORE INTO hosts(host, pause, many, cur_many, state, updated_at) VALUES (?,?,?,?,'ok',?)",
                (host, pause, many, many, now_ts),
            )
        if c is not None:
            _do(c)
        else:
            with self._tx() as conn:
                _do(conn)

    def seed_baselines(self, baseline_json_path):
        """Seed baseline latency quantiles from historical prior.json measurements (only where no samples yet)."""
        data = json.loads(Path(baseline_json_path).read_text())
        now_ts = time.time()
        with self._tx() as c:
            for host, v in data.items():
                if not v.get("n_ok") or v["n_ok"] < MIN_BASELINE_N:
                    continue
                self.ensure_host(host, c)
                c.execute(
                    "UPDATE hosts SET base_p50=COALESCE(base_p50, ?), base_q75=COALESCE(base_q75, ?), "
                    "base_iqr=COALESCE(base_iqr, ?), base_p95=COALESCE(base_p95, ?), base_p99=COALESCE(base_p99, ?), "
                    "updated_at=? WHERE host=?",
                    (v.get("p50"), v.get("p75"), v.get("iqr"), v.get("p95"), v.get("p99"), now_ts, host),
                )

    def get_host(self, host, now_ts=None):
        now_ts = time.time() if now_ts is None else now_ts
        row = self.conn().execute("SELECT * FROM hosts WHERE host=?", (host,)).fetchone()
        if row is None:
            self.ensure_host(host)
            row = self.conn().execute("SELECT * FROM hosts WHERE host=?", (host,)).fetchone()
        d = dict(row)
        # Auto-expire aside if until has passed
        if d["state"] == "aside" and d["aside_until"] and now_ts >= d["aside_until"]:
            self.back(host)
            row = self.conn().execute("SELECT * FROM hosts WHERE host=?", (host,)).fetchone()
            d = dict(row)
        return d

    def aside(self, host, until_ts, why=""):
        """Manually set an archive aside until until_ts (epoch seconds). Global across all repo copies."""
        now_ts = time.time()
        with self._tx() as c:
            self.ensure_host(host, c)
            c.execute(
                "UPDATE hosts SET state='aside', aside_until=?, aside_why=?, updated_at=? WHERE host=?",
                (float(until_ts), str(why)[:240], now_ts, host),
            )

    def back(self, host):
        """Bring a manually set-aside or backed-off archive back online immediately."""
        now_ts = time.time()
        with self._tx() as c:
            self.ensure_host(host, c)
            row = c.execute("SELECT many FROM hosts WHERE host=?", (host,)).fetchone()
            many = row["many"] if row else pace_of(host)[1]
            c.execute(
                "UPDATE hosts SET state='ok', aside_until=NULL, aside_why=NULL, backoff_until=0, "
                "consec_fail=0, consec_ok=0, shut_count=0, shut_since=NULL, cur_many=?, updated_at=? WHERE host=?",
                (many, now_ts, host),
            )

            # Restoring a manually paused host must also release rows deferred to its deadline.
            c.execute("UPDATE asks SET next_try_at=0 WHERE state='pending' AND (host=? OR service=?) "
                      "AND error LIKE 'set aside%'", (host,host))

    def host_can_ask(self, host, now_ts=None, *, probe=False):
        """Return (can_ask: bool, reason: str, wait_s: float)."""
        now_ts = time.time() if now_ts is None else now_ts
        if '|' in host:
            parent = self.get_host(host.split('|')[0], now_ts)
            if parent["state"] == "aside" or (parent["backoff_until"] > now_ts
                                               and parent["last_err_msg"] == "redirect loop"):
                return self.host_can_ask(parent["host"], now_ts)
            row = self.conn().execute("SELECT limited_until FROM services WHERE key=?", (host,)).fetchone()
            if row and row[0] > now_ts:
                return False, f"rate limit, retry in {fmt_age(row[0]-now_ts)}", row[0]-now_ts
        h = self.get_host(host, now_ts)
        if h["state"] == "aside":
            left = max(0.0, (h["aside_until"] or now_ts) - now_ts)
            until_str = datetime.datetime.fromtimestamp(h["aside_until"], datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if h["aside_until"] else ""
            why = f" ({h['aside_why']})" if h.get("aside_why") else ""
            return False, f"set aside until {until_str}{why}", left
        if h["backoff_until"] and h["backoff_until"] > now_ts:
            left = h["backoff_until"] - now_ts
            if h["state"] == "shut":
                return False, f"{h['last_err_msg'] or 'refuses'}; asked once a day ({fmt_age(left)} left)", left
            return False, f"{h['last_err_msg'] or 'backing off'} ({h['consec_fail']} fails; retry in {fmt_age(left)})", left
        if not probe and host in PROBED and h["consec_fail"]:
            service = self.conn().execute("SELECT state FROM services WHERE key=?", (host,)).fetchone()
            if service and service[0] == "down":
                return False, f"{h['last_err_msg'] or 'silent'} (awaiting archive control)", BACKOFF_CAP
        return True, "", 0.0

    @contextlib.contextmanager
    def place(self, key):
        """Global start rate and slots on the answering host, adaptive slots per service."""
        host = key.partition('|')[0]
        pause, many = pace_of(host)
        info = self.get_host(key)
        places = archives.Health(self.folder/"pace")
        with places.place(key, info['cur_many'], pause*many/info['cur_many']):
            with places.place(host, many, pause):
                yield

    def record_outcome(self, host, ok, seconds=0.0, status=None, nbytes=0, error="", wait_s=0.0, silent=True, batch_n=1, now_ts=None):
        """Record one network attempt: updates samples, measured baseline/recent latency, Tukey slow state, and AIMD backoff.
        Crucially, ONE good answer NEVER wipes prior failure history (gradual AIMD recovery)."""
        # Guessed product names routinely miss. Neither punish the archive nor
        # clear an earlier outage on the strength of a missing file.
        if host.endswith("|file") and status in (404, 410):
            return
        now_ts = time.time() if now_ts is None else now_ts
        with self._tx() as c:
            self.ensure_host(host, c)
            c.execute(
                "INSERT INTO samples(host, at, ok, status, seconds, bytes, error, batch_n) VALUES (?,?,?,?,?,?,?,?)",
                (host, now_ts, 1 if ok else 0, status, round(float(seconds or 0.0), 3), int(nbytes or 0), (str(error)[:200] if error else None), int(batch_n)),
            )
            h = dict(c.execute("SELECT * FROM hosts WHERE host=?", (host,)).fetchone())
            many = h["many"]
            cur_many = h["cur_many"]
            consec_fail = h["consec_fail"]
            consec_ok = h["consec_ok"]
            backoff_until = h["backoff_until"]
            shut_count = h["shut_count"]
            shut_since = h["shut_since"]
            state = h["state"]
            last_ok = h["last_ok"]
            last_err = h["last_err"]
            last_err_msg = h["last_err_msg"]

            if ok:
                last_ok = now_ts
                consec_ok += 1
                # Gradual recovery: one good answer steps consec_fail down by 1 (never wipes a bad streak!)
                consec_fail = max(0, consec_fail - 1)
                shut_count = 0
                shut_since = None
                # Jacobson AIMD additive increase: only raise concurrency after cur_many clean answers in a row
                if consec_fail == 0 and consec_ok >= cur_many:
                    cur_many = min(many, cur_many + 1)
                    consec_ok = 0
                if consec_fail == 0:
                    backoff_until = 0.0
            else:
                last_err_msg = str(error or f"HTTP {status}")[:200]
                consec_ok = 0
                # Collapse simultaneous failures within APART_S unless Retry-After was given
                apart_ok = (last_err is None) or (now_ts - last_err >= APART_S) or (wait_s > 0)
                if apart_ok:
                    last_err = now_ts    # apart from the last one that counted, or a quick stream of failures would never count
                outage = host in PROBED and (status is None or status in routes.REDIRECTS or
                                             status == 408 or status >= 500)
                if outage and apart_ok and not shut_count and consec_fail >= SHUT_FAILS:
                    # Older versions counted only client errors towards the daily rest.
                    # Require a continuous run of failed samples within this outage.
                    failures = c.execute("SELECT at,ok FROM samples WHERE host=? ORDER BY id DESC LIMIT ?",
                                         (host, SHUT_FAILS)).fetchall()
                    if len(failures) == SHUT_FAILS and not any(f["ok"] for f in failures):
                        shut_count = SHUT_FAILS-1
                        shut_since = failures[-1]["at"]
                        old = c.execute("SELECT since FROM services WHERE key=? AND state='down'", (host,)).fetchone()
                        if old and old["since"]:
                            shut_since = min(shut_since, old["since"])
                client_error = not silent and status and 400 <= status < 500 and status not in (408, 429)
                if (outage and apart_ok) or client_error:
                    shut_count += 1
                    shut_since = shut_since or now_ts
                    if shut_count >= SHUT_FAILS and (now_ts - shut_since) >= SHUT_SPAN:
                        state = "shut"
                        backoff_until = max(backoff_until, now_ts + SHUT_REST, now_ts + (wait_s or 0.))
                if apart_ok and state != "shut":    # a refusal counts like a silence: on 30 Dec 2026 a host that answered 404 to everything was asked 13,605 times in 5 h
                    consec_fail += 1
                    # Jacobson AIMD multiplicative decrease
                    cur_many = max(1, cur_many // 2)
                    exp_wait = min(BACKOFF_CAP, BACKOFF_BASE * (2 ** min(10, consec_fail - 3))) if consec_fail >= 3 else 0.0
                    rest = (wait_s or 60.) if status==429 else max(exp_wait, float(wait_s or 0.0))
                    if '|' in host and (status is None or status == 408 or status >= 500):
                        rest = max(rest, BACKOFF_BASE)
                    if rest > 0:
                        backoff_until = max(backoff_until, now_ts + rest)

            if "|" in host:
                c.execute("INSERT OR IGNORE INTO services(key) VALUES(?)", (host,))
                if status in routes.REDIRECTS and wait_s >= routes.REDIRECT_REST:
                    # The same broken redirect can otherwise be hit again by each service.
                    parent = host.partition('|')[0]
                    self.ensure_host(parent, c)
                    c.execute("UPDATE hosts SET backoff_until=MAX(backoff_until,?), "
                              "last_err_msg='redirect loop',last_err=?,updated_at=? WHERE host=?",
                              (now_ts + wait_s, now_ts, now_ts, parent))
                if not ok and (wait_s or status == 429):
                    c.execute("UPDATE services SET limited_until=MAX(limited_until,?) WHERE key=?",
                              (now_ts + (wait_s or 60), host))
                service = c.execute("SELECT * FROM services WHERE key=?", (host,)).fetchone()
                if service['limited_until'] > now_ts:
                    backoff_until = max(backoff_until, service['limited_until'])
                elif ok and state != 'aside':
                    backoff_until = 0.
            # Recompute recent median and baseline quantiles from samples
            recent_rows = [r[0] for r in c.execute(
                "SELECT seconds FROM samples WHERE host=? AND ok=1 AND seconds IS NOT NULL ORDER BY id DESC LIMIT ?",
                (host, RECENT_WINDOW),
            ).fetchall()]
            recent_n = len(recent_rows)
            recent_p50 = round(quantile(recent_rows, 0.50), 3) if recent_rows else h["recent_p50"]

            base_p50, base_q75, base_iqr, base_p95, base_p99 = h["base_p50"], h["base_q75"], h["base_iqr"], h["base_p95"], h["base_p99"]
            if ok and (base_p50 is None or recent_n % 10 == 0):
                all_ok = [r[0] for r in c.execute(
                    "SELECT seconds FROM samples WHERE host=? AND ok=1 AND seconds IS NOT NULL ORDER BY id DESC LIMIT 500",
                    (host,),
                ).fetchall()]
                if len(all_ok) >= MIN_BASELINE_N:
                    q25 = quantile(all_ok, 0.25)
                    q50 = quantile(all_ok, 0.50)
                    q75 = quantile(all_ok, 0.75)
                    q95 = quantile(all_ok, 0.95)
                    q99 = quantile(all_ok, 0.99)
                    base_p50, base_q75, base_iqr, base_p95, base_p99 = round(q50, 3), round(q75, 3), round(q75 - q25, 3), round(q95, 3), round(q99, 3)

            # Determine state (preserving explicit 'aside')
            if state != "aside":
                if state == "shut" and shut_count >= SHUT_FAILS and backoff_until > now_ts:
                    pass
                elif backoff_until > now_ts:
                    state = "backing_off"
                elif (
                    recent_n >= 5
                    and base_p50 is not None
                    and base_q75 is not None
                    and base_iqr is not None
                    and recent_p50 is not None
                    and recent_p50 > max(base_q75 + TUKEY_K * base_iqr, 2.0 * base_p50)
                ):
                    state = "slow"
                else:
                    state = "ok"

            c.execute(
                "UPDATE hosts SET cur_many=?, state=?, backoff_until=?, consec_fail=?, consec_ok=?, "
                "shut_count=?, shut_since=?, last_ok=?, last_err=?, last_err_msg=?, "
                "base_p50=?, base_q75=?, base_iqr=?, base_p95=?, base_p99=?, recent_p50=?, recent_n=?, updated_at=? "
                "WHERE host=?",
                (cur_many, state, backoff_until, consec_fail, consec_ok, shut_count, shut_since,
                 last_ok, last_err, last_err_msg, base_p50, base_q75, base_iqr, base_p95, base_p99,
                 recent_p50, recent_n, now_ts, host),
            )

            if "|" in host:
                display = 'down' if not ok or backoff_until > now_ts else 'slow' if state == 'slow' else 'up'
                if display != service['state']:
                    c.execute("UPDATE services SET state=?,since=? WHERE key=?", (display,now_ts,host))
                    if display != 'down' and service['state'] in ('down', 'unknown'):
                        if service['alerted'] is not None:
                            c.execute("INSERT OR IGNORE INTO source_messages(service,since,at,recovered,sentence) VALUES(?,?,?,1,?)",
                                      (host,service['alerted'],now_ts,f"{host} is back."))
                            c.execute("UPDATE services SET alerted=NULL WHERE key=?", (host,))
                        self._wake(c, host, now_ts)

    @staticmethod
    def _wake(c, key, now):
        """A real answer wakes even a pre-migration backlog. Don't replay permanent client errors."""
        update = """UPDATE asks SET state='pending',tries=0,next_try_at=0,updated_at=?
                    WHERE must=1 AND state IN ('pending','failed')
                    AND (state='pending' OR COALESCE(json_extract(done_json,'$.status'),503)
                         NOT BETWEEN 400 AND 499 OR json_extract(done_json,'$.status') IN (408,429))"""
        c.execute(update+" AND service=?", (now,key))
        mirror, _, kind = key.partition('|')
        origins = {origin for (origin, _, service, _, _), sites in routes.PROVEN.items()
                   if service == kind and mirror in sites}
        origins.update(origin for origin, sites in routes.ACCEPTED['vizier'].items() if mirror in sites)
        for group in ('simbad', 'sesame'):
            if mirror in routes.ACCEPTED[group]:
                origins.update(routes.ACCEPTED[group])
        if mirror in routes.ACCEPTED['eso']:
            origins.add('archive.eso.org')
        if mirror == 'stpubdata.s3.amazonaws.com' and kind=='file':
            origins.add(routes.MAST)
        for host in origins:
            waiting = c.execute("""SELECT id,ask_json FROM asks WHERE host=? AND must=1
                                   AND state IN ('pending','failed') AND service!=?""", (host,key)).fetchall()
            for row in waiting:
                if any(routes.service(v)==key for v in routes.variants(_deserialize_ask(row['ask_json']))):
                    c.execute(update+" AND id=?", (now,row['id']))

    def note_route(self, ask, answering):
        key = routes.service(ask, host_of(ask))
        self.conn().execute("""INSERT INTO services(key,mirror) VALUES(?,?)
                             ON CONFLICT(key) DO UPDATE SET mirror=excluded.mirror""",
                            (key,answering if answering!=host_of(ask) else None))

    def adaptive_timeout(self, host, default_timeout=60.0):
        """Timeout derived from the archive's own measured latency distribution (no arbitrary constant when baseline exists)."""
        h = self.get_host(host)
        if h["base_p95"] is not None and h["base_p99"] is not None:
            measured = max(2.0 * h["base_p95"], 1.5 * h["base_p99"], 10.0)
            return min(300.0, max(float(default_timeout), measured))
        return float(default_timeout)

    # ---- mirror ranking (in turn, by measured health + median latency)
    def mirror_candidates(self, ask, now_ts=None):
        """Rank available services by health, then primary before copies, then latency."""
        now_ts = time.time() if now_ts is None else now_ts
        scored = []
        for idx, v in enumerate(routes.variants(ask)):
            h, is_pri = host_of(v), idx == 0
            key = routes.service(v,h)
            info = self.get_host(key, now_ts)
            can, why, wait_s = self.host_can_ask(key, now_ts)
            lat = info["recent_p50"] if info["recent_p50"] is not None else (info["base_p50"] if info["base_p50"] is not None else 10.0)
            status = self.conn().execute("SELECT state FROM services WHERE key=?", (key,)).fetchone()
            state = status[0] if status else 'unknown'
            tier = {'up': 0, 'unknown': 1, 'slow': 2, 'down': 3}[state] if can else 4
            if info['state'] == 'slow':
                tier = max(tier, 2)
            scored.append((tier, lat, idx, h, v, is_pri, can, why))
        scored.sort(key=lambda x: (x[0], not x[5], x[1], x[2]))
        if host_of(ask) == routes.ESA:
            scored.sort(key=lambda x: not x[5])  # host_can_ask still defers a blocked service
        return scored

    # ---- cache lookup & storage (immediate durability)
    def cache_get(self, rkey, now_ts=None):
        now_ts = time.time() if now_ts is None else now_ts
        row = self.conn().execute(
            "SELECT * FROM cache WHERE req_key=? AND (at + ttl_s) > ?",
            (rkey, now_ts),
        ).fetchone()
        if not row:
            return None
        try:
            body = self.read_blob(row["body_path"])
        except OSError:
            return None
        if hashlib.sha256(body).hexdigest() != row["body_sha256"]:
            return None
        done = routes.qualify(json.loads(row["done_json"]))
        return done, body, row["body_path"]

    def cache_put(self, rkey, host, url, done, body, ttl_s, now_ts=None, c=None):
        now_ts = time.time() if now_ts is None else now_ts
        sha, rel = self.write_blob(body)
        done_copy = {k: v for k, v in done.items() if k != "file"}
        done_copy["bytes"] = len(body)
        done_copy["sha256"] = sha
        def _do(conn):
            conn.execute(
                "INSERT OR REPLACE INTO cache(req_key, host, url, at, ttl_s, done_json, body_path, body_sha256, body_bytes) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (rkey, host, url, now_ts, float(ttl_s), json.dumps(done_copy, separators=(",", ":")), rel, sha, len(body)),
            )
        if c is not None:
            _do(c)
        else:
            with self._tx() as conn:
                _do(conn)
        return sha, rel

    # ---- star submission & one-query completeness seam (Card 128)
    def submit_star(self, slug, label, record_dir, periods=(), depth=None, priority=1.0, quick=True):
        """Enqueue a star for prior search without waiting (< 2 ms). Idempotent."""
        now_ts = time.time()
        pjson = json.dumps(list(periods))
        with self._tx() as c:
            row = c.execute("SELECT status, priority FROM stars WHERE slug=?", (slug,)).fetchone()
            if row is None:
                c.execute(
                    "INSERT INTO stars(slug, label, record_dir, periods_json, depth, quick, priority, status, created_at, updated_at) "
                    "VALUES (?,?,?,?,?,?,?,'queued',?,?)",
                    (slug, label, str(record_dir), pjson, depth, 1 if quick else 0, float(priority), now_ts, now_ts),
                )
            else:
                new_pri = min(float(priority), float(row["priority"]))
                c.execute(
                    "UPDATE stars SET priority=?, record_dir=?, periods_json=?, depth=COALESCE(?, depth), updated_at=? WHERE slug=?",
                    (new_pri, str(record_dir), pjson, depth, now_ts, slug),
                )
                # Re-queue any failed required asks for this star
                c.execute(
                    "UPDATE asks SET state='pending', next_try_at=0, tries=0, error=NULL, updated_at=? "
                    "WHERE star_slug=? AND must=1 AND state='failed'",
                    (now_ts, slug),
                )

    def enqueue_ask(self, star_slug, source_id, ask, must=True, phase="source", priority=1.0, batch_kind=None, max_tries=None, now_ts=None):
        """Insert one (star, source) question row. Immediately satisfied from cache if a fresh answer exists!"""
        now_ts = time.time() if now_ts is None else now_ts
        h = host_of(ask)
        rkey = req_key(ask)
        key = routes.service(ask,h)
        mt = int(max_tries if max_tries is not None else ask.get("tries", 3))
        cached = self.cache_get(rkey, now_ts)
        if cached is None and (hit := archives.gaia_answer(ask)) is not None:
            done, body = hit
            cached = done, body, self.write_blob(body)[1]
        with self._tx() as c:
            self.ensure_host(h, c)
            if cached is not None:
                done, _body, rel = cached
                c.execute(
                    "INSERT INTO asks(star_slug, source_id, host, service, must, phase, priority, req_key, ask_json, batch_kind, "
                    "state, answered_host, answered_at, done_json, body_path, created_at, updated_at) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,'done',?,?,?,?,?,?) "
                    "ON CONFLICT(star_slug, source_id, req_key) DO UPDATE SET "
                    "state='done', answered_host=excluded.answered_host, answered_at=excluded.answered_at, "
                    "done_json=excluded.done_json, body_path=excluded.body_path, error=NULL, updated_at=excluded.updated_at",
                    (star_slug, source_id, h, key, 1 if must else 0, phase, float(priority), rkey, _serialize_ask(ask),
                     batch_kind, host_of(done), now_ts, json.dumps(done, separators=(",", ":")), rel, now_ts, now_ts),
                )
                return "cached"
            c.execute(
                "INSERT INTO asks(star_slug, source_id, host, service, must, phase, priority, req_key, ask_json, batch_kind, "
                "state, max_tries, created_at, updated_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,'pending',?,?,?) "
                "ON CONFLICT(star_slug, source_id, req_key) DO UPDATE SET "
                "service=excluded.service, must=excluded.must, priority=MIN(asks.priority, excluded.priority), updated_at=excluded.updated_at",
                (star_slug, source_id, h, key, 1 if must else 0, phase, float(priority), rkey, _serialize_ask(ask),
                 batch_kind, mt, now_ts, now_ts),
            )
            return "pending"

    def ask_again(self, star_slug, source_id, ask, phase="source", now_ts=None):
        """A required question whose answer is missing or too old: it goes out (again), whatever its row says."""
        now_ts = time.time() if now_ts is None else now_ts
        rkey = req_key(ask)
        with self._tx() as c:
            c.execute("DELETE FROM cache WHERE req_key=?", (rkey,))
        self.enqueue_ask(star_slug, source_id, ask, must=True, phase=phase, priority=0.0, now_ts=now_ts)
        with self._tx() as c:
            c.execute("UPDATE asks SET state='pending', must=1, tries=0, next_try_at=0, error=NULL, updated_at=? "
                      "WHERE star_slug=? AND source_id=? AND req_key=? AND state IN ('done','failed')", (now_ts, star_slug, source_id, rkey))

    def note_prior(self, slug, sha, record, now_ts=None):
        """Observe one assembled generation. Restarting feed never resets a clock."""
        now = time.time() if now_ts is None else now_ts
        holes = {x["id"]: x.get("reason") or x.get("state") or "unknown"
                 for x in record.get("not_reached", ()) if x.get("must", True)
                 } if record.get("complete") is False else {}
        if not holes and not self.tracking_prior(slug):
            return
        with self._tx() as c:
            star = c.execute("SELECT * FROM stars WHERE slug=? AND status='assembled' AND prior_sha256 IS ?",
                             (slug, sha)).fetchone()
            if not star:
                return
            old = {r["source_id"]: r for r in c.execute("SELECT * FROM prior_retry WHERE slug=?", (slug,))}
            for sid in old.keys() - holes.keys():
                c.execute("DELETE FROM prior_retry WHERE slug=? AND source_id=?", (slug, sid))
            for sid, why in holes.items():
                # A pre-existing exhausted job must not race the generic
                # service wakeup or block assembly of the next round.
                c.execute("UPDATE asks SET state='spent' WHERE star_slug=? AND source_id=? "
                          "AND must=1 AND state='failed'", (slug, sid))
                r = old.get(sid)
                if r and r["started"] is None:
                    c.execute("UPDATE prior_retry SET reason=? WHERE slug=? AND source_id=?", (why, slug, sid))
                    continue
                n = r["attempt"] if r else 0
                due = (star["assembled_at"] or now) + PRIOR_PAUSES[n] if n < len(PRIOR_PAUSES) else None
                c.execute("INSERT OR REPLACE INTO prior_retry(slug,source_id,attempt,due,reason) VALUES(?,?,?,?,?)",
                          (slug, sid, n, due, why))

    def search_again(self, slug, keep_s, now_ts=None):
        """The search of this star grows stale: all its questions are asked again, except where the answer is younger than keep_s. The old prior.json
        stays until the new one is put together. False while a search runs, or when the last one was put together less than keep_s ago."""
        now = time.time() if now_ts is None else now_ts
        with self._tx() as c:
            if c.execute("UPDATE stars SET status='queued',error=NULL,updated_at=? WHERE slug=? AND status='assembled' AND COALESCE(assembled_at,0)<?",
                         (now, slug, now-keep_s)).rowcount != 1:
                return False
            c.execute("DELETE FROM cache WHERE at<? AND req_key IN (SELECT req_key FROM asks WHERE star_slug=?)", (now-keep_s, slug))
            c.execute("DELETE FROM asks WHERE star_slug=?", (slug,))
            c.execute("DELETE FROM prior_retry WHERE slug=?", (slug,))
        return True

    def reopen_due(self, now_ts=None):
        """Only schedule local assembly. Replay decides which questions are missing."""
        now = time.time() if now_ts is None else now_ts
        with self._tx() as c:
            due = [r[0] for r in c.execute(
                "SELECT DISTINCT slug FROM prior_retry JOIN stars USING(slug) "
                "WHERE due<=? AND status='assembled' ORDER BY slug", (now,))]
            for slug in due:
                c.execute("UPDATE prior_retry SET started=?,due=NULL,attempt=attempt+1 WHERE slug=? AND due<=?",
                          (now, slug, now))
                c.execute("UPDATE stars SET status='asking',updated_at=? WHERE slug=?", (now, slug))
        return due

    def tracking_prior(self, slug):
        return self.conn().execute("SELECT 1 FROM prior_retry WHERE slug=?", (slug,)).fetchone() is not None

    def retry_sources(self, slug):
        return {r[0] for r in self.conn().execute(
            "SELECT source_id FROM prior_retry WHERE slug=? AND started IS NOT NULL", (slug,))}

    def prior_stops(self):
        return [tuple(r) for r in self.conn().execute(
            "SELECT slug,source_id,attempt,reason FROM prior_retry "
            "WHERE due IS NULL AND started IS NULL ORDER BY slug,source_id")]

    def write_prior_stops(self):
        """One entry per exhausted (star, required source), also readable without SQLite."""
        path = self.folder / "prior_stops.json"
        data = json.dumps([dict(slug=s, source=sid, attempts=n, cause=why)
                           for s, sid, n, why in self.prior_stops()], indent=2) + "\n"
        if not path.exists() or path.read_text() != data:
            tmp = path.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(data)
            tmp.replace(path)

    def retry_missing(self, slug, sid, ask):
        """Refresh only this unresolved question, once per round, including a stale control.
        Scope the repair to this star. Never evict a shared cache entry or steal a lease."""
        rk, host = req_key(ask), host_of(ask)
        now = time.time()
        with self._tx() as c:
            r = c.execute("SELECT started FROM prior_retry WHERE slug=? AND source_id=?", (slug, sid)).fetchone()
            if not r or r[0] is None:
                return False
            row = c.execute("SELECT state,updated_at FROM asks WHERE star_slug=? AND source_id=? AND req_key=?",
                            (slug, sid, rk)).fetchone()
            if row and row["state"] in ("pending", "claimed"):
                return True
            if row and row["updated_at"] >= r[0]:
                return False
            self.ensure_host(host, c)
            c.execute("""INSERT INTO asks(star_slug,source_id,host,service,must,phase,priority,req_key,
                         ask_json,state,max_tries,created_at,updated_at)
                         VALUES(?,?,?,?,1,'source',0,?,?,'pending',?,?,?)
                         ON CONFLICT(star_slug,source_id,req_key) DO UPDATE SET
                         state='pending',tries=0,next_try_at=0,error=NULL,batch_kind=NULL,
                         ask_json=excluded.ask_json,updated_at=excluded.updated_at""",
                      (slug, sid, host, routes.service(ask, host), rk, _serialize_ask(ask),
                       ask.get("tries", 3), now, now))
            return True

    def star_status(self, slug):
        """ONE SQLite query: is the search of this star complete? (Card 128 seam)."""
        c = self.conn()
        row = c.execute(
            "SELECT s.slug, s.status, s.record_dir, s.prior_sha256, s.updated_at, s.error, "
            "EXISTS (SELECT 1 FROM prior_retry p WHERE p.slug=s.slug) AS owes_prior, "
            "COALESCE(SUM(CASE WHEN a.must=1 AND a.state IN ('pending','claimed') THEN 1 ELSE 0 END), 0) AS req_waiting, "
            "COALESCE(SUM(CASE WHEN a.must=1 AND a.state IN ('failed','spent') THEN 1 ELSE 0 END), 0) AS req_failed, "
            "COALESCE(SUM(CASE WHEN a.must=1 AND a.state='done' THEN 1 ELSE 0 END), 0) AS req_done, "
            "COALESCE(SUM(CASE WHEN a.must=0 AND a.state IN ('pending','claimed','aside') THEN 1 ELSE 0 END), 0) AS opt_waiting "
            "FROM stars s LEFT JOIN asks a ON a.star_slug=s.slug WHERE s.slug=? GROUP BY s.slug",
            (slug,),
        ).fetchone()
        if row is None:
            return dict(slug=slug, known=False, complete=False, status="unknown",
                        waiting_req=[], failed_req=[], waiting_opt=[], prior_path=None, prior_sha256=None, updated_at=None)
        waiting_req = [r[0] for r in c.execute(
            "SELECT DISTINCT source_id FROM asks WHERE star_slug=? AND must=1 AND state IN ('pending','claimed') ORDER BY source_id", (slug,)
        )]
        failed_req = [r[0] for r in c.execute(
            "SELECT DISTINCT source_id FROM asks WHERE star_slug=? AND must=1 AND state IN ('failed','spent') ORDER BY source_id", (slug,)
        )]
        waiting_opt = [r[0] for r in c.execute(
            "SELECT DISTINCT source_id FROM asks WHERE star_slug=? AND must=0 AND state IN ('pending','claimed','aside') ORDER BY source_id", (slug,)
        )]
        complete = (row["status"] == "assembled" and row["req_waiting"] == 0 and row["req_failed"] == 0 and not row["owes_prior"])
        p = Path(row["record_dir"]) / "prior.json" if row["record_dir"] else None
        return dict(
            slug=slug, known=True, complete=complete, status=row["status"],
            waiting_req=waiting_req, failed_req=failed_req, waiting_opt=waiting_opt,
            req_done=row["req_done"], prior_path=str(p) if (p and p.is_file()) else None,
            prior_sha256=row["prior_sha256"], updated_at=row["updated_at"], error=row["error"],
        )

    def all_star_statuses(self):
        """ONE SQL query returning completeness for ALL stars in asks.sqlite (< 10 ms for 6,661 stars)."""
        rows = self.conn().execute(
            "SELECT s.slug, s.status, s.record_dir, s.prior_sha256, s.assembled_at, s.updated_at, "
            "EXISTS (SELECT 1 FROM prior_retry p WHERE p.slug=s.slug) AS owes_prior, "
            "COALESCE(SUM(CASE WHEN a.must=1 AND a.state IN ('pending','claimed') THEN 1 ELSE 0 END), 0) AS req_waiting, "
            "COALESCE(SUM(CASE WHEN a.must=1 AND a.state IN ('failed','spent') THEN 1 ELSE 0 END), 0) AS req_failed, "
            "COALESCE(SUM(CASE WHEN a.must=0 AND a.state IN ('pending','claimed','aside') THEN 1 ELSE 0 END), 0) AS opt_waiting "
            "FROM stars s LEFT JOIN asks a ON a.star_slug=s.slug GROUP BY s.slug"
        ).fetchall()
        out = {}
        for r in rows:
            out[r["slug"]] = dict(
                slug=r["slug"], known=True,
                complete=(r["status"] == "assembled" and r["req_waiting"] == 0 and r["req_failed"] == 0 and not r["owes_prior"]),
                status=r["status"], assembled_at=r["assembled_at"], req_waiting=r["req_waiting"], req_failed=r["req_failed"],
                opt_waiting=r["opt_waiting"], record_dir=r["record_dir"],
                prior_sha256=r["prior_sha256"], updated_at=r["updated_at"],
            )
        return out

    # ---- crash-safe lease claiming & completion
    def reclaim_expired(self, now_ts=None):
        """Reclaim any claimed rows whose lease expired or whose local worker PID died (SIGKILL-safe)."""
        now_ts = time.time() if now_ts is None else now_ts
        my_host = os.uname().nodename
        c = self.conn()
        claimed = c.execute("SELECT id, claimed_by, lease_until FROM asks WHERE state='claimed'").fetchall()
        dead_ids = []
        for r in claimed:
            expired = (r["lease_until"] is not None and r["lease_until"] <= now_ts)
            pid_dead = False
            cb = r["claimed_by"] or ""
            m = re.match(r"^([^:]+):(\d+):", cb)
            if m and m[1] == my_host and not _pid_alive(int(m[2])):
                pid_dead = True
            if expired or pid_dead:
                dead_ids.append(r["id"])
        if dead_ids:
            with self._tx(c):
                for i in range(0, len(dead_ids), 200):
                    chunk = dead_ids[i:i + 200]
                    c.execute(
                        f"UPDATE asks SET state='pending', claimed_by=NULL, claimed_at=NULL, lease_until=NULL, updated_at=? "
                        f"WHERE state='claimed' AND id IN ({','.join('?' * len(chunk))})",
                        [now_ts, *chunk],
                    )
        return len(dead_ids)

    def claim_for_host(self, host, limit=1, lease_s=180.0, worker_id=None, now_ts=None):
        """Atomically claim up to `limit` pending rows for `host` (highest priority first).
        First satisfies any row already in fresh cache without making a network call."""
        now_ts = time.time() if now_ts is None else now_ts
        worker_id = worker_id or f"{os.uname().nodename}:{os.getpid()}:{threading.get_ident()}"
        with self._tx() as c:
            rows = c.execute(
                "SELECT * FROM asks WHERE host=? AND state='pending' AND next_try_at <= ? "
                "ORDER BY priority ASC, id ASC LIMIT ?",
                (host, now_ts, max(limit * 4, 20)),
            ).fetchall()
            if not rows:
                return []
            claimed = []
            first_batch_key = None
            for r in rows:
                # Instant cache dedup before claiming for network
                # A question asked again because star and control stood too far apart needs a new
                # answer: the week-old cached one repeats the gap (1 January 2027, seven searches stopped so).
                again = c.execute("SELECT started FROM prior_retry WHERE slug=? AND source_id=? AND started IS NOT NULL",
                                  (r["star_slug"], r["source_id"])).fetchone()
                crow = c.execute(
                    "SELECT done_json, body_path, host FROM cache WHERE req_key=? AND (at + ttl_s) > ? AND at > ?",
                    (r["req_key"], now_ts, again["started"] - TTL_CONTROL if again else 0),
                ).fetchone()
                if crow is not None and (self.blobs_dir / crow["body_path"]).is_file():
                    c.execute(
                        "UPDATE asks SET state='done', answered_host=?, answered_at=?, done_json=?, body_path=?, error=NULL, updated_at=? WHERE id=?",
                        (crow["host"], now_ts, crow["done_json"], crow["body_path"], now_ts, r["id"]),
                    )
                    continue
                if len(claimed) >= limit:
                    break
                # Only group compatible batch_kind + source_id together when claiming a batch > 1
                bk = (r["batch_kind"], r["source_id"], r["service"]) if r["batch_kind"] else None
                if claimed:
                    if not first_batch_key or bk != first_batch_key:
                        continue
                    if len(claimed) >= BATCH_LIMITS.get(first_batch_key[0], 1):
                        break
                else:
                    first_batch_key = bk
                c.execute(
                    "UPDATE asks SET state='claimed', claimed_by=?, claimed_at=?, lease_until=?, updated_at=? WHERE id=?",
                    (worker_id, now_ts, now_ts + lease_s, now_ts, r["id"]),
                )
                claimed.append(dict(r))
                if not first_batch_key or limit <= 1:
                    break
            return claimed

    def finish_ok(self, ask_id, answered_host, done, body, ttl_s=None, now_ts=None):
        """Atomically persist blob + cache + asks='done' + satisfy any duplicate pending rows with same req_key."""
        now_ts = time.time() if now_ts is None else now_ts
        sha, rel = self.write_blob(body)
        done_copy = {k: v for k, v in done.items() if k != "file"}
        done_copy["bytes"] = len(body)
        done_copy["sha256"] = sha
        djson = json.dumps(done_copy, separators=(",", ":"))
        with self._tx() as c:
            row = c.execute("SELECT req_key, phase, ask_json FROM asks WHERE id=?", (ask_id,)).fetchone()
            if row is None:
                return
            ask = _deserialize_ask(row["ask_json"])
            ttl = float(ttl_s if ttl_s is not None else ttl_for(ask, row["phase"]))
            c.execute(
                "INSERT OR REPLACE INTO cache(req_key, host, url, at, ttl_s, done_json, body_path, body_sha256, body_bytes) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (row["req_key"], answered_host, done_copy.get("url") or ask.get("url", ""), now_ts, ttl, djson, rel, sha, len(body)),
            )
            c.execute(
                "UPDATE asks SET state='done', claimed_by=NULL, lease_until=NULL, answered_host=?, answered_at=?, "
                "done_json=?, body_path=?, error=NULL, updated_at=? WHERE id=? OR (req_key=? AND state='pending')",
                (answered_host, now_ts, djson, rel, now_ts, ask_id, row["req_key"]),
            )

    def finish_fail(self, ask_id, error, done=None, retry_after=0.0, permanent=False, now_ts=None):
        """Record a failed attempt: requeue with exponential retry delay if tries < max_tries, else mark 'failed' (or keep pending for optional/backed-off retry)."""
        now_ts = time.time() if now_ts is None else now_ts
        with self._tx() as c:
            row = c.execute("SELECT tries, max_tries, must FROM asks WHERE id=?", (ask_id,)).fetchone()
            if row is None:
                return
            tries = row["tries"] + 1
            djson = json.dumps({k: v for k, v in (done or {}).items() if k != "file"}, separators=(",", ":")) if done else None
            if permanent or tries >= row["max_tries"]:
                # An exhausted repair is assembled as incomplete. It must not
                # join the service's unconditional failed-row wakeup loop.
                c.execute(
                    "UPDATE asks SET state=CASE WHEN EXISTS (SELECT 1 FROM prior_retry p "
                    "WHERE p.slug=asks.star_slug AND p.source_id=asks.source_id AND p.started IS NOT NULL) "
                    "THEN 'spent' ELSE 'failed' END, claimed_by=NULL, lease_until=NULL, tries=?, done_json=COALESCE(?, done_json), "
                    "error=?, updated_at=? WHERE id=?",
                    (tries, djson, str(error)[:240], now_ts, ask_id),
                )
            else:
                delay = max(float(retry_after or 0.0), float(archives.WAITS[min(tries - 1, len(archives.WAITS) - 1)]))
                c.execute(
                    "UPDATE asks SET state='pending', claimed_by=NULL, lease_until=NULL, tries=?, next_try_at=?, "
                    "done_json=COALESCE(?, done_json), error=?, updated_at=? WHERE id=?",
                    (tries, now_ts + delay, djson, str(error)[:240], now_ts, ask_id),
                )

    def requeue_deferred(self, ask_ids, next_try_at, reason=None, now_ts=None):
        """Return claimed rows to pending without consuming a retry (e.g., host backed off or aside or batch split)."""
        now_ts = time.time() if now_ts is None else now_ts
        with self._tx() as c:
            for aid in ask_ids:
                c.execute(
                    "UPDATE asks SET state='pending', claimed_by=NULL, lease_until=NULL, next_try_at=?, "
                    "error=COALESCE(?, error), updated_at=? WHERE id=?",
                    (float(next_try_at), str(reason)[:240] if reason else None, now_ts, aid),
                )

    def record_late_correction(self, slug, source_id, detail):
        """Append a late optional answer finding to late_corrections.jsonl."""
        rec = dict(at=archives.now(), slug=slug, source_id=source_id, **detail)
        with open(self.late_log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # ---- metrics for tools/archives and Card 121 watchman
    def host_metrics(self, now_ts=None):
        """Per-archive table: state, line, answers in last hour, median time, oldest question, what waits for it, growing flag."""
        now_ts = time.time() if now_ts is None else now_ts
        hour_ago = now_ts - 3600.0
        c = self.conn()
        hosts = {r["host"]: dict(r) for r in c.execute("SELECT * FROM hosts").fetchall()}
        # Include any host present in asks or samples
        for r in c.execute("SELECT DISTINCT host FROM asks UNION SELECT DISTINCT host FROM samples").fetchall():
            if r[0] not in hosts:
                self.ensure_host(r[0])
                hosts[r[0]] = dict(c.execute("SELECT * FROM hosts WHERE host=?", (r[0],)).fetchone())

        out = []
        for hname, h in sorted(hosts.items()):
            # Auto-expire aside for reporting accuracy
            if h["state"] == "aside" and h["aside_until"] and now_ts >= h["aside_until"]:
                self.back(hname)
                h = dict(c.execute("SELECT * FROM hosts WHERE host=?", (hname,)).fetchone())
            q = c.execute(
                "SELECT "
                "COALESCE(SUM(CASE WHEN state IN ('pending','claimed') THEN 1 ELSE 0 END), 0) AS line, "
                "MIN(CASE WHEN state IN ('pending','claimed') THEN created_at ELSE NULL END) AS oldest_at, "
                "COUNT(DISTINCT CASE WHEN state IN ('pending','claimed') AND must=1 THEN star_slug END) AS wait_req, "
                "COUNT(DISTINCT CASE WHEN state IN ('pending','claimed') AND must=0 THEN star_slug END) AS wait_opt, "
                "COALESCE(SUM(CASE WHEN created_at >= ? THEN 1 ELSE 0 END), 0) AS enqueued_1h "
                "FROM asks WHERE host=?",
                (hour_ago, hname),
            ).fetchone()
            s = c.execute(
                "SELECT "
                "COALESCE(SUM(CASE WHEN ok=1 THEN batch_n ELSE 0 END), 0) AS ans_1h, "
                "COALESCE(SUM(CASE WHEN ok=0 THEN 1 ELSE 0 END), 0) AS err_1h "
                "FROM samples WHERE host=? AND at >= ?",
                (hname, hour_ago),
            ).fetchone()
            line = int(q["line"])
            oldest_s = round(max(0.0, now_ts - q["oldest_at"]), 1) if q["oldest_at"] is not None else None
            ans_1h = int(s["ans_1h"])
            err_1h = int(s["err_1h"])
            enq_1h = int(q["enqueued_1h"])
            base_p95 = h["base_p95"] or 30.0
            # Line grows faster than it empties (Card 121 watchman condition):
            # never alarms when explicitly set aside; alarms when active queue has more arriving than draining
            # OR zero answers while oldest waiting item exceeds max(600s, 3 * base_p95).
            growing = (
                line > 0
                and h["state"] != "aside"
                and (
                    (enq_1h > ans_1h and (oldest_s or 0) >= 60.0)
                    or (ans_1h == 0 and (oldest_s or 0) >= max(600.0, 3.0 * base_p95))
                )
            )
            out.append(dict(
                host=hname,
                state=h["state"],
                line=line,
                answers_1h=ans_1h,
                errors_1h=err_1h,
                enqueued_1h=enq_1h,
                recent_p50=h["recent_p50"],
                base_p50=h["base_p50"],
                base_p95=h["base_p95"],
                cur_many=h["cur_many"],
                many=h["many"],
                pause=h["pause"],
                oldest_s=oldest_s,
                waiting_req=int(q["wait_req"]),
                waiting_opt=int(q["wait_opt"]),
                growing=bool(growing),
                aside_until=h["aside_until"],
                aside_why=h["aside_why"],
                backoff_until=h["backoff_until"],
                last_err_msg=h["last_err_msg"],
                last_ok=h["last_ok"],
            ))
        # Sort: troubles / active queues first, then alphabetical
        rank = {"backing_off": 0, "shut": 0, "slow": 1, "aside": 2, "ok": 3}
        out.sort(key=lambda r: (0 if r["growing"] else 1, rank.get(r["state"], 4), -r["line"], r["host"]))
        return out


# ---- Single-request execution through archives.send_ (strictly OneDoor compliant)
GAP_REST = 3600.    # a table that a copy does not hold is not there a minute later either


def execute_one(db: AsksDB, ask: dict, send=None, now_fn=time.time, check_online=True):
    """Execute one HTTP ask via archives.send_, trying mirrors IN TURN ordered by measured health + latency.
    Returns (answered_host, done_dict, body_or_None, retry_after_s, permanent_bool)."""
    send = send or archives.send_
    if (hit := archives.gaia_answer(ask)) is not None:
        return routes.ESA, hit[0], hit[1], 0., False
    candidates = db.mirror_candidates(ask, now_ts=now_fn())
    primary_host = host_of(ask)
    primary_err = None
    delays = []
    last_failure = None
    join = vizier_gap.Join(ask) if vizier_gap.eligible(ask) else None

    for _, _, _, h, variant, is_pri, _, _ in candidates:
        if join:
            variant = join.narrow(variant)
        key = routes.service(variant,h)
        allowed, why, delay = db.host_can_ask(key, now_fn(), probe=bool(ask.get("canary")))
        if not allowed:
            delays.append(delay)
            if is_pri and primary_err is None:
                primary_err = why
            continue
        url = variant["url"]
        secret = os.environ.get("OPENALEX_API_KEY") if "//api.openalex.org/" in url else None
        timeout = variant.get("timeout") or db.adaptive_timeout(key, 60.0)
        done = dict(
            url=url, form=variant.get("form", ""), names=variant.get("names", []),
            at=archives.now(), status=None, tries=1, error=None,
        )
        if variant.get("answered_by"):
            done["answered_by"] = variant["answered_by"]
        begin = time.monotonic()
        body = None
        wait_s = 0.0
        try:
            with db.place(key):
                allowed, why, delay = db.host_can_ask(key, now_fn(), probe=bool(ask.get("canary")))
                if not allowed:
                    delays.append(delay)
                    primary_err = primary_err or why
                    continue
                begin = time.monotonic()
                status, headers, came, body = send(
                    url + (f"&api_key={secret}" if secret else ""),
                    variant.get("data"), timeout, variant.get("how", "get"))
                limited, wait_s = routes.refusal(status,headers,body,now_fn())
                loop = routes.redirect_loop(status, headers, body, url, came)
                if loop:
                    wait_s = max(wait_s, routes.REDIRECT_REST)
                elif limited:
                    status = 429
            done.update(status=status, error=None, came_from=came if came and came != url and not secret else None)
            if status != 200:
                said = archives.page_for_people(body) or " ".join(re.sub(r"<[^>]*>", " ", body[:3000].decode(errors="replace")).split())[:160]
                done["error"] = f"HTTP {status}"
                if loop:
                    done.update(error=f"HTTP {status} redirect loop", next_try_at=now_fn()+wait_s)
                if said:
                    done["said"] = said.replace(secret, "...") if secret else said

            elif headers.get("content-length") and archives.number(headers["content-length"]) != len(body) and not headers.get("content-encoding"):
                done["error"] = f"cut off after {len(body)} of {headers['content-length']} bytes"
            else:
                done["error"] = routes.changed_site(url, came) or archives.broken(variant, body)
        except Exception as exc:
            text = f"{type(exc).__name__}: {exc}"
            done["error"] = ("timeout" if "time" in text.lower() and "out" in text.lower() else (text.replace(secret, "...") if secret else text))[:160]
        elapsed = round(time.monotonic() - begin, 3)
        done["seconds"] = round(elapsed, 1)

        if join and body is not None and (str(done["error"]).startswith(archives.GAP)
                                          or (join.parts and done["error"] is None)):
            join.take(done, body)
            if join.parts:
                db.record_outcome(key, ok=True, seconds=elapsed, status=200, nbytes=len(body), now_ts=now_fn())
                combined, answer = join.result()
                if answer is None:
                    continue
                wrong = archives.broken(ask, answer)
                first = host_of(combined)
                if wrong:
                    return first, dict(combined, error=wrong), None, GAP_REST, False
                if first != primary_host:
                    combined["instead_of"] = f"{primary_host}: {primary_err or 'slow or unavailable'}"
                if not ask.get("canary"):
                    db.note_route(ask, first)
                return first, combined, answer, 0., False

        if done["error"] is None and body is not None:
            done["bytes"] = len(body)
            done["sha256"] = hashlib.sha256(body).hexdigest()
            if not is_pri:
                done["instead_of"] = f"{primary_host}: {primary_err or 'slow or unavailable'}"
            db.record_outcome(key, ok=True, seconds=elapsed, status=done["status"], nbytes=len(body), now_ts=now_fn())
            if not ask.get('canary'):
                db.note_route(ask, h)
            return h, routes.qualify(done), body, 0.0, False

        # Failure path
        if check_online and done["status"] is None and not (join and join.parts) and not archives.online():
            return h, dict(done, error=f"this computer was not in the net ({done['error']})"), None, 5.0, False

        silent = (done["status"] is None or done["status"] in (408, 429) or (done["status"] or 0) >= 500)
        err_msg = f"{done['error']}: {done['said']}" if done.get("said") else (done["error"] or "error")
        # A copy of VizieR that lacks one of the tables has answered. The gap belongs to the question, not to the
        # archive: on 31 Dec 2026 two missing tables shut the only copy that still worked for every other question.
        gap = done["status"] == 200 and str(done["error"]).startswith(archives.GAP)
        db.record_outcome(key, ok=gap, seconds=elapsed, status=done["status"], error=err_msg, wait_s=wait_s, silent=silent, now_ts=now_fn())
        wait_s = max(wait_s, GAP_REST) if gap else wait_s
        if is_pri and primary_err is None:
            primary_err = err_msg
        # Try next healthy mirror in turn if available; otherwise return failure
        permanent = bool(done["status"] and 400 <= done["status"] < 500 and done["status"] not in (408, 429))
        delay = max(db.host_can_ask(key, now_fn())[2] or 0., wait_s if gap else 0.)
        delays.append(delay or wait_s or archives.WAITS[0])
        last_failure = h, done, None, min(delays), permanent and len(candidates)==1
    if join and join.parts:
        partial, _ = join.result()
        return host_of(partial), partial, None, GAP_REST, False
    if last_failure:
        return last_failure
    # All mirrors failed or unavailable
    err = primary_err or "all mirrors unavailable"
    return primary_host, dict(url=ask.get("url", ""), form=ask.get("form", ""), names=ask.get("names", []), at=archives.now(), status=None, tries=0, seconds=0.0, error=err), None, min(delays, default=15.), False


# ---- Multi-star batchers (empirically verified on live public archives!)
BATCH_LIMITS = {
    "tap_or": 50,        # KOA, NEID, ESO async ADQL OR boxes
    "tng_or": 5,         # TNG async TAP: 5 stars = 9s (empirically measured; >15 stars triggers full table scan)
    "cadc_or": 25,       # CADC INTERSECTS(CIRCLE(...)) OR
    "vizier_mp": 30,     # VizieR multipart -c target list (surveys, B/eso/eso_arc)
    "lit_or": 4,         # arXiv, Zenodo, OpenAlex, Semantic Scholar, HAL, NTRS, Europe PMC (capped at <=12 OR terms)
}


def _between_arcsec(ra1, dec1, ra2, dec2):
    a, d, e = math.radians(ra2 - ra1), math.radians(dec1), math.radians(dec2)
    s = math.sin((e - d) / 2) ** 2 + math.cos(d) * math.cos(e) * math.sin(a / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(max(0.0, s))))) * 3600.0


def _multipart_form(params, files, boundary="----autolab-asks-vizier-mp-9c3a"):
    out = []
    for k, v in params.items():
        out.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
    for k, (filename, ctype, raw) in files.items():
        out.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{filename}"\r\n'
            f'Content-Type: {ctype}\r\n\r\n'.encode("utf-8") + raw + b"\r\n"
        )
    out.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(out)


def _extract_where(sql):
    """Extract (prefix_before_where, where_clause) from a TAP SQL query."""
    m = re.search(r"(?is)^(.*?\bWHERE\b\s+)(.+)$", sql.strip())
    return (m[1], m[2]) if m else (None, None)


def _decode_tap_query(ask):
    """Return (mode, qkey, query_str, qs) for a TAP GET or POST/job ask."""
    data = ask.get("data")
    if isinstance(data, str) and "QUERY=" in data.upper():
        qs = urllib.parse.parse_qs(data, keep_blank_values=True)
        qkey = next((k for k in qs if k.lower() == "query"), None)
        if qkey:
            return "data", qkey, qs[qkey][0], qs
    u = urllib.parse.urlsplit(ask["url"])
    qs = urllib.parse.parse_qs(u.query, keep_blank_values=True)
    qkey = next((k for k in qs if k.lower() == "query"), None)
    if qkey:
        return "url", qkey, qs[qkey][0], qs
    return None, None, None, None


def build_tap_or_batch(rows):
    """Combine multiple TAP rows for the same source into ONE ADQL OR query (KOA, NEID, TNG, ESO, CADC)."""
    asks = [_deserialize_ask(r["ask_json"]) for r in rows]
    first = asks[0]
    mode, qkey, sql0, qs0 = _decode_tap_query(first)
    if not sql0:
        return None
    prefix0, _ = _extract_where(sql0)
    if not prefix0:
        return None
    clauses = []
    for a in asks:
        _, _, sqli, _ = _decode_tap_query(a)
        pref, wh = _extract_where(sqli or "")
        if not pref or pref.lower() != prefix0.lower():
            return None
        clauses.append(f"({wh})")
    batch_prefix = re.sub(r"(?i)\bTOP\s+2000\b", "TOP 10000", prefix0, count=1)
    combined_sql = batch_prefix + " OR ".join(clauses)
    batch_ask = dict(first)
    batch_ask.pop("or", None)
    if mode == "data":
        new_qs = {k: v[0] for k, v in qs0.items()}
        new_qs[qkey] = combined_sql
        batch_ask["data"] = urllib.parse.urlencode(new_qs)
    else:
        u = urllib.parse.urlsplit(first["url"])
        new_qs = {k: v[0] for k, v in qs0.items()}
        new_qs[qkey] = combined_sql
        batch_ask["url"] = urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, "", ""))
        batch_ask["how"] = "post"
        batch_ask["data"] = urllib.parse.urlencode(new_qs)
    batch_ask["timeout"] = max(float(first.get("timeout") or 60), 90.0)
    return batch_ask


def _split_csv_for_star(body: bytes, orig_ask: dict) -> bytes:
    """Filter a batched TAP CSV body down to only rows within this star's cone/box (preserving header verbatim)."""
    meta = orig_ask.get("batch_meta")
    if not meta or meta.get("ra") is None or meta.get("dec") is None:
        return body
    text = body.decode("utf-8", errors="replace")
    raw_lines = text.splitlines(keepends=True)
    header_idx = next((i for i, l in enumerate(raw_lines) if l.strip() and not l.lstrip().startswith("#")), None)
    if header_idx is None:
        return body
    head_row = next(csv.reader([raw_lines[header_idx]]))
    cols = [c.strip().lower() for c in head_row]
    ra_col = str(meta.get("col_ra") or "").lower()
    dec_col = str(meta.get("col_dec") or "").lower()
    if ra_col not in cols or dec_col not in cols:
        return body
    ira, idec = cols.index(ra_col), cols.index(dec_col)
    scale = float(meta.get("scale") or 1.0)
    s_ra, s_dec, rad_as = float(meta["ra"]), float(meta["dec"]), float(meta.get("radius_arcsec") or 120.0)
    out = list(raw_lines[: header_idx + 1])
    for line in raw_lines[header_idx + 1 :]:
        if not line.strip():
            continue
        try:
            cells = next(csv.reader([line]))
            r_ra = float(cells[ira]) / scale
            r_dec = float(cells[idec]) / scale
        except (ValueError, IndexError):
            out.append(line)
            continue
        if _between_arcsec(s_ra, s_dec, r_ra, r_dec) <= rad_as:
            out.append(line)
    return "".join(out).encode("utf-8")


def build_vizier_mp_batch(rows):
    """Combine multiple VizieR asu-tsv queries for the same table list into ONE multipart -c target list upload."""
    asks = [_deserialize_ask(r["ask_json"]) for r in rows]
    first = asks[0]
    u0 = urllib.parse.urlsplit(first["url"])
    if "/viz-bin/asu-tsv" not in u0.path:
        return None
    qs0 = urllib.parse.parse_qs(u0.query, keep_blank_values=True)
    src0 = (qs0.get("-source") or [""])[0]
    if not src0:
        return None
    coords = []
    max_rs = 0.0
    for a in asks:
        ui = urllib.parse.urlsplit(a["url"])
        qsi = urllib.parse.parse_qs(ui.query, keep_blank_values=True)
        if (ui.netloc != u0.netloc or ui.path != u0.path or qsi.get("-out") != qs0.get("-out")
                or (qsi.get("-source") or [""])[0] != src0):
            return None
        cval = (qsi.get("-c") or [""])[0]
        if not cval:
            return None
        coords.append(cval)
        max_rs = max(max_rs, archives.number((qsi.get("-c.rs") or [""])[0]) or 10.0)
    params = {"-source": src0, "-c.rs": f"{max_rs:.1f}", "-out.max": "2000"}
    if qs0.get("-out"):
        params["-out"] = qs0["-out"][0]
    out_add = (qs0.get("-out.add") or [""])[0]
    adds = [x for x in out_add.split(",") if x]
    for need_col in ("_RAJ", "_DEJ", "_q"):
        if need_col not in adds:
            adds.append(need_col)
    params["-out.add"] = ",".join(adds)
    mp = _multipart_form(params, {"-c": ("targets.txt", "text/plain", ("\n".join(coords) + "\n").encode("utf-8"))})
    batch_ask = dict(first)
    batch_ask.pop("or", None)
    # The envelope must be a VizieR reply. Check each cone's own constraints after splitting.
    batch_ask["split_tables"] = batch_ask.pop("tables", None)
    batch_ask.pop("rows", None)
    batch_ask["url"] = urllib.parse.urlunsplit((u0.scheme, u0.netloc, u0.path, "", ""))
    batch_ask["how"] = "post"
    batch_ask["data"] = mp
    batch_ask["timeout"] = max(float(first.get("timeout") or 60), 90.0)
    return batch_ask


def _split_vizier_for_star(body: bytes, orig_ask: dict) -> bytes:
    """Filter a batched VizieR asu-tsv response to rows within this star's cone, preserving all #INFO/#Name headers."""
    meta = orig_ask.get("batch_meta")
    if not meta or meta.get("ra") is None or meta.get("dec") is None:
        return body
    s_ra, s_dec, rad_as = float(meta["ra"]), float(meta["dec"]), float(meta.get("radius_arcsec") or 30.0)
    text = body.decode("utf-8", errors="replace")
    parts = re.split(r"(?m)(?=^#Table\b)", text)
    out = [parts[0]]
    for blk in parts[1:]:
        lines = blk.splitlines(keepends=True)
        # Keep header comments + column header + units + dashes
        hdr_out = []
        data_start = len(lines)
        col_names = None
        for i, line in enumerate(lines):
            hdr_out.append(line)
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if col_names is None:
                col_names = [c.strip() for c in line.rstrip("\r\n").split("\t")]
            elif re.fullmatch(r"[-\s]*-[-\s]*", s):
                data_start = i + 1
                break
        if col_names is None:
            out.append(blk)
            continue
        ira = next((i for i, c in enumerate(col_names) if c in ("_RAJ2000", "RAJ2000", "_RA")), None)
        idec = next((i for i, c in enumerate(col_names) if c in ("_DEJ2000", "DEJ2000", "_DE")), None)
        for line in lines[data_start:]:
            s = line.strip()
            if not s or s.startswith("#"):
                hdr_out.append(line)
                continue
            if ira is None or idec is None:
                hdr_out.append(line)
                continue
            cells = line.rstrip("\r\n").split("\t")
            try:
                r_ra, r_dec = float(cells[ira]), float(cells[idec])
            except (ValueError, IndexError):
                hdr_out.append(line)
                continue
            if _between_arcsec(s_ra, s_dec, r_ra, r_dec) <= rad_as:
                hdr_out.append(line)
        out.append("".join(hdr_out))
    return "".join(out).encode("utf-8")


def build_lit_or_batch(rows):
    """Combine multiple literature OR-search rows for the same source into ONE OR query (Zenodo, OpenAlex, HAL, NTRS, Europe PMC, Scholar, arXiv)."""
    asks = [_deserialize_ask(r["ask_json"]) for r in rows]
    first = asks[0]
    meta0 = first.get("batch_meta") or {}
    form_tpl = meta0.get("lit_form")
    if not form_tpl:
        return None
    each = meta0.get("each", '"{}"')
    join = meta0.get("join", " OR ")
    names = []
    for a in asks:
        m = a.get("batch_meta") or {}
        if m.get("lit_form") != form_tpl:
            return None
        for n in a.get("names") or []:
            if n not in names:
                names.append(n)
    if not names or len(names) > 12:
        return None
    q = archives.question(form_tpl, names=names, each=each, join=join)
    batch_ask = dict(first, url=q["url"], data=q["data"], names=names)
    batch_ask.pop("or", None)
    batch_ask["timeout"] = max(float(first.get("timeout") or 45), 60.0)
    return batch_ask


def batch_hit_cap(ask, body, batch_kind):
    """True if a batched response likely hit a server TOP/row/page cap and must be split in half."""
    if not body:
        return False
    if batch_kind in ("tap_or", "tng_or", "cadc_or"):
        lines = [l for l in body.decode("utf-8", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
        n_rows = max(0, len(lines) - 1)
        if n_rows >= 2000:
            _, _, sq, _ = _decode_tap_query(ask)
            m = re.search(r"(?i)\bTOP\s+(\d+)", sq or "")
            cap = int(m[1]) if m else 2000
            return n_rows >= cap
    if batch_kind == "vizier_mp":
        text = body.decode("utf-8", errors="replace")
        if "****(Skipped)" in text or "****Unclosed" in text:
            return True
        for blk in re.split(r"(?m)^#Table\b", text)[1:]:
            lines = [x for x in blk.split("\n#RESOURCE")[0].splitlines() if x.strip() and not x.startswith("#")]
            if len(archives.after_rule(lines)) >= 2000:
                return True
    if batch_kind == "lit_or":
        try:
            d = json.loads(body.decode("utf-8", errors="strict"))
            # Zenodo (25/page), OpenAlex (100), HAL (100), NTRS (100), EuropePMC (100), Scholar (100)
            if isinstance(d, dict):
                if "hits" in d and isinstance(d["hits"], dict) and int(d["hits"].get("total") or 0) > len(d["hits"].get("hits") or []):
                    return True
                if "meta" in d and isinstance(d["meta"], dict) and int(d["meta"].get("count") or 0) > len(d.get("results") or []):
                    return True
                if "response" in d and isinstance(d["response"], dict) and int(d["response"].get("numFound") or 0) > len(d["response"].get("docs") or []):
                    return True
                if "stats" in d and isinstance(d["stats"], dict) and int(d["stats"].get("total") or 0) > len(d.get("results") or []):
                    return True
                if "hitCount" in d and int(d.get("hitCount") or 0) > len((d.get("resultList") or {}).get("result") or []):
                    return True
                if "total" in d and "data" in d and int(d.get("total") or 0) > len(d.get("data") or []):
                    return True
        except ValueError:
            # arXiv Atom XML feed
            if b"<opensearch:totalResults" in body:
                m = re.search(rb"<opensearch:totalResults[^>]*>(\d+)<", body)
                if m and int(m[1]) >= 100:
                    return True
    return False


def _fanout_body(body: bytes, orig_ask: dict, batch_kind: str) -> bytes:
    if batch_kind in ("tap_or", "tng_or", "cadc_or"):
        return _split_csv_for_star(body, orig_ask)
    if batch_kind == "vizier_mp":
        return _split_vizier_for_star(body, orig_ask)
    return body


# ---- Per-host asker worker & full Dispatcher daemon
class Dispatcher:
    """Runs one isolated asker pool per archive host against AsksDB.
    A dead or 60s archive occupies ONLY its own worker(s); every other archive runs at full speed."""

    def __init__(self, db: AsksDB, send=None, sleep=time.sleep, stop_file=None, batching=True, check_online=True, assemble_cb=None):
        self.db = db
        self.send = send or archives.send_
        self.sleep = sleep
        self.stop_file = Path(stop_file) if stop_file else None
        self.batching = batching
        self.check_online = check_online
        self.assemble_cb = assemble_cb
        self.stop_event = threading.Event()
        self._threads = {}
        self.stats_lock = threading.Lock()
        self.stats = dict(http_requests=0, rows_answered=0, cache_hits=0, batch_splits=0, errors=0)

    def _should_stop(self):
        return self.stop_event.is_set() or bool(self.stop_file and self.stop_file.exists())

    def _process_one_row(self, host, row):
        ask = _deserialize_ask(row["ask_json"])
        ans_host, done, body, wait_s, perm = execute_one(self.db, ask, send=self.send, check_online=self.check_online)
        with self.stats_lock:
            self.stats["http_requests"] += 1
        if body is not None:
            self.db.finish_ok(row["id"], ans_host, done, body)
            with self.stats_lock:
                self.stats["rows_answered"] += 1
        else:
            with self.stats_lock:
                self.stats["errors"] += 1
            # If the host was just backed off / aside (tries == 0), defer without burning retries
            if done.get("tries", 0) == 0 or done.get("status") == 429 or done.get("next_try_at"):
                self.db.requeue_deferred([row["id"]], time.time() + wait_s, reason=done.get("error"))
            else:
                self.db.finish_fail(row["id"], done.get("error") or "no answer", done=done, retry_after=wait_s, permanent=perm)

    def _process_batch(self, host, rows):
        """Execute a batch of compatible rows in ONE HTTP request; auto-split in half on overflow/error."""
        if len(rows) == 1 or not self.batching:
            for r in rows:
                self._process_one_row(host, r)
            return
        bkind = rows[0]["batch_kind"]
        questions = [_deserialize_ask(r["ask_json"]) for r in rows]
        # Choose before building the multipart body. A single-query PROVEN entry
        # never authorizes a new batch route, nor may row one authorize its neighbours.
        selected = questions
        if bkind == "vizier_mp" or host == "archive.eso.org":
            selected = [self.db.mirror_candidates(q)[0][4] for q in questions]
        target = host_of(selected[0])
        if target != host and target in routes.VIZ:
            bkind = "vizier_mp"
        if bkind == "vizier_mp":
            batch_ask = None
            # The approved GET forms do not cover rewritten multipart projections.
            if target != routes.CHINA and (target == host or all(target in routes.accepted_vizier(q) for q in questions)
                    or (host == 'archive.eso.org' and target in routes.ACCEPTED['eso'])):
                batch_ask = build_vizier_mp_batch([dict(ask_json=_serialize_ask(q)) for q in selected])
        elif any(next(routes.copies(q), None) for q in questions):
            batch_ask = None
        elif bkind in ("tap_or", "tng_or", "cadc_or"):
            batch_ask = build_tap_or_batch(rows)
        elif bkind == "lit_or":
            batch_ask = build_lit_or_batch(rows)
        else:
            batch_ask = None
        if batch_ask is None:
            for r in rows:
                self._process_one_row(host, r)
            return
        ans_host, done, body, wait_s, perm = execute_one(self.db, batch_ask, send=self.send, check_online=self.check_online)
        if target != host and body is not None:
            done["instead_of"] = f"{host}: slow or unavailable"
            self.db.note_route(questions[0], ans_host)
        with self.stats_lock:
            self.stats["http_requests"] += 1
        if body is not None and not batch_hit_cap(batch_ask, body, bkind):
            with self.db._tx() as c:
                c.execute(
                    "UPDATE samples SET batch_n=? WHERE id=(SELECT MAX(id) FROM samples WHERE host=? AND ok=1)",
                    (len(rows), routes.service(batch_ask, ans_host)),
                )
            whole_sha = hashlib.sha256(body).hexdigest()
            answered = 0
            for r, orig_ask, variant in zip(rows, questions, selected):
                star_body = _fanout_body(body, variant, bkind)
                details = done
                if bkind == "vizier_mp" and vizier_gap.eligible(orig_ask) and str(archives.broken(variant, star_body)).startswith(archives.GAP):
                    join = vizier_gap.Join(orig_ask)
                    join.take(dict(done, url=variant["url"]), star_body)
                    joined, answer = join.result()
                    if answer is not None:
                        details, star_body = joined, answer
                if bkind == "vizier_mp" and archives.broken(variant, star_body):
                    # Retry only this cone individually. Never cache another table's answer.
                    self.db.conn().execute("""UPDATE asks SET batch_kind=NULL, state='pending',
                        claimed_by=NULL, lease_until=NULL, next_try_at=0 WHERE id=?""", (r["id"],))
                    continue
                per_done = dict(
                    details,
                    url=variant["url"],
                    form=variant.get("form", done.get("form", "")),
                    names=orig_ask.get("names", []),
                    together_with=len(rows) - 1,
                    sha256_of_the_whole_answer=whole_sha,
                )
                self.db.finish_ok(r["id"], ans_host, per_done, star_body)
                answered += 1
            with self.stats_lock:
                self.stats["rows_answered"] += answered
            return
        if (body is not None and batch_hit_cap(batch_ask, body, bkind)) or (done.get("status") in (400, 413, 414, 500)) or (done.get("status") is None and "timeout" in str(done.get("error") or "").lower()):
            with self.stats_lock:
                self.stats["batch_splits"] += 1
            if len(rows) <= 2:
                with self.db._tx() as c:
                    for r in rows:
                        c.execute("UPDATE asks SET batch_kind=NULL, state='pending', claimed_by=NULL, lease_until=NULL, next_try_at=0 WHERE id=?", (r["id"],))
            else:
                mid = len(rows) // 2
                self._process_batch(host, rows[:mid])
                self._process_batch(host, rows[mid:])
            return
        with self.stats_lock:
            self.stats["errors"] += 1
        if done.get("tries", 0) == 0 or done.get("status") == 429 or done.get("next_try_at"):
            self.db.requeue_deferred([r["id"] for r in rows], time.time() + wait_s, reason=done.get("error"))
        else:
            for r in rows:
                self.db.finish_fail(r["id"], done.get("error") or "no answer", done=done, retry_after=wait_s, permanent=perm)

    def _host_loop(self, host, slot_idx, idle_exit=False):
        worker_id = f"{os.uname().nodename}:{os.getpid()}:{host}:{slot_idx}"
        while not self._should_stop():
            # Peek whether pending rows are batchable
            limit = BATCH_LIMITS.get("tap_or", 1) if self.batching else 1
            batch = self.db.claim_for_host(host, limit=limit, worker_id=worker_id)
            if not batch:
                if idle_exit:
                    # Check if any pending rows exist for this host with future next_try_at
                    rem = self.db.conn().execute(
                        "SELECT MIN(next_try_at) FROM asks WHERE host=? AND state='pending'", (host,)
                    ).fetchone()[0]
                    if rem is None:
                        return
                    wait = max(0.05, rem - time.time())
                    if wait > 30.0:
                        return
                    self.sleep(min(wait, 0.2))
                    continue
                self.sleep(0.2)
                continue
            self._process_batch(host, batch)
            if self.assemble_cb:
                try:
                    self.assemble_cb(self.db)
                except Exception:
                    pass

    def drain_all(self, hosts=None, timeout_s=None):
        """Run isolated per-host worker pools until all reachable pending rows are drained (or timeout/stop)."""
        self.db.reclaim_expired()
        if hosts is None:
            hosts = [r[0] for r in self.db.conn().execute("SELECT DISTINCT host FROM asks WHERE state='pending'").fetchall()]
        threads = []
        for h in hosts:
            self.db.ensure_host(h)
            _, many = pace_of(h)
            for slot in range(many):
                t = threading.Thread(target=self._host_loop, args=(h, slot, True), name=f"ask-{h}-{slot}", daemon=True)
                t.start()
                threads.append(t)
        deadline = (time.monotonic() + timeout_s) if timeout_s else None
        for t in threads:
            rem = max(0.05, deadline - time.monotonic()) if deadline else None
            t.join(timeout=rem)
            if deadline and time.monotonic() >= deadline:
                self.stop_event.set()
                break
        if self.assemble_cb:
            self.assemble_cb(self.db)
        return dict(self.stats)

    def serve_forever(self, poll_s=1.0):
        """Long-running daemon loop: dynamically spawns per-host worker threads as new hosts appear in asks."""
        import source_watch
        active = {}
        def watch():
            while not self._should_stop():
                try:
                    source_watch.probe(self.db, self.send, active=True)
                except Exception as exc:
                    print(f"source controls: {exc}",file=sys.stderr,flush=True)
                self.stop_event.wait(60)
        monitor = threading.Thread(target=watch,name="source-controls",daemon=True)
        monitor.start()
        last_reclaim = 0.0
        while not self._should_stop():
            now_m = time.monotonic()
            if now_m - last_reclaim >= 10.0:
                self.db.reclaim_expired()
                source_watch.notify(self.db)
                last_reclaim = now_m
            hosts = [r[0] for r in self.db.conn().execute("SELECT DISTINCT host FROM asks WHERE state='pending'").fetchall()]
            for h in hosts:
                self.db.ensure_host(h)
                _, many = pace_of(h)
                for slot in range(many):
                    key = (h, slot)
                    if key not in active or not active[key].is_alive():
                        t = threading.Thread(target=self._host_loop, args=(h, slot, False), name=f"ask-{h}-{slot}", daemon=True)
                        t.start()
                        active[key] = t
            if self.assemble_cb:
                try:
                    self.assemble_cb(self.db)
                except Exception:
                    pass
            self.sleep(poll_s)
        self.stop_event.set()
        monitor.join(timeout=5.)
        for t in active.values():
            t.join(timeout=5.0)


# ---- Module-level convenience seam (Card 128)
def star_status(slug, db_dir=None):
    db = AsksDB(db_dir)
    try:
        return db.star_status(slug)
    finally:
        db.close()


def all_star_statuses(db_dir=None):
    db = AsksDB(db_dir)
    try:
        return db.all_star_statuses()
    finally:
        db.close()


def submit_star(slug, label, record_dir, periods=(), depth=None, priority=1.0, quick=True, db_dir=None):
    db = AsksDB(db_dir)
    try:
        db.submit_star(slug, label, record_dir, periods=periods, depth=depth, priority=priority, quick=quick)
    finally:
        db.close()


# ---- CLI formatting for tools/archives
def format_table(metrics, now_ts=None):
    now_ts = time.time() if now_ts is None else now_ts
    if not metrics:
        return "No archive activity recorded yet."
    lines = [f"{'ARCHIVE':42s} {'STATE':11s} {'LINE':>5s} {'1H_OK':>6s} {'P50':>7s} {'OLDEST':>7s}  WAITS / NOTE"]
    for m in metrics:
        p50 = f"{m['recent_p50']:.1f}s" if m["recent_p50"] is not None else (f"({m['base_p50']:.1f}s)" if m["base_p50"] is not None else "-")
        old = fmt_age(m["oldest_s"])
        waits = []
        if m["waiting_req"]:
            waits.append(f"{m['waiting_req']} req")
        if m["waiting_opt"]:
            waits.append(f"{m['waiting_opt']} opt")
        if m["errors_1h"]:
            waits.append(f"{m['errors_1h']} err/1h")
        if m["state"] == "aside" and m["aside_until"]:
            until_d = datetime.datetime.fromtimestamp(m["aside_until"], datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
            waits.append(f"aside until {until_d}" + (f": {m['aside_why']}" if m.get("aside_why") else ""))
        elif m["state"] in ("backing_off", "shut") and m.get("last_err_msg"):
            waits.append(m["last_err_msg"][:60])
        elif m["state"] == "slow" and m["base_p50"] is not None:
            waits.append(f"base p50 {m['base_p50']:.1f}s")
        if m["growing"]:
            waits.append("GROWING")
        lines.append(
            f"{m['host']:42s} {m['state']:11s} {m['line']:5d} {m['answers_1h']:6d} {p50:>7s} {old:>7s}  {'; '.join(waits)}"
        )
    return "\n".join(lines)
