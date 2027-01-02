"""Local arXiv astro-ph metadata store harvested politely via arXiv OAI-PMH (https://oaipmh.arxiv.org/oai).

arXiv API Terms of Use (https://info.arxiv.org/help/api/tou.html):
  "When using the legacy APIs (including OAI-PMH, RSS, and the arXiv API), make no more than
   one request every three seconds, and limit requests to a single connection."

arXiv OAI-PMH docs (https://info.arxiv.org/help/oa/index.html):
  Provides metadata for all submissions updated each night after announcement; metadataPrefix=arXivRaw
  carries id, version history + dates, title, authors, categories, comments, journal-ref, report-no,
  doi, and abstract — a strict superset of the metadata fields searched by export.arxiv.org `all:`.

All network requests go strictly through archives.send_ (OneDoor invariant) with User-Agent `source-check`.
Stored in AUTOLAB_ARXIV_OAI (or /mnt/storage/autolab/arxiv_oai, else HOME/arxiv_oai) as:
  index.sqlite  — WAL SQLite with `paper`, `paper_name` (normalized star keys), and `paper_fts` (FTS5)
  meta.json     — atomic harvest metadata (url, as_of, max_datestamp, paper counts, control verification)
"""
import argparse
import datetime
import email.utils
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "autolab")]
import archives

OAI_BASE = "https://oaipmh.arxiv.org/oai"
DEFAULT_SET = "physics:astro-ph"
DEFAULT_PREFIX = "arXivRaw"
MIN_PAUSE_S = 3.2          # arXiv Terms of Use: <= 1 request every 3 seconds, single connection
MAX_AGE_DAYS = 7.0         # matches prior.OLDEST
CONTROL_STAR = "TOI-700"
CONTROL_NAMES = ["TOI-700", "TIC 150428135"]
CONTROL_KNOWN = "2001.00952"

STORAGE_DIR = Path("/mnt/storage/autolab/arxiv_oai")

SCHEMA = """
CREATE TABLE IF NOT EXISTS paper (
    id TEXT PRIMARY KEY,
    version TEXT NOT NULL DEFAULT '',
    created TEXT NOT NULL DEFAULT '',
    updated TEXT NOT NULL DEFAULT '',
    datestamp TEXT NOT NULL DEFAULT '',
    title TEXT NOT NULL DEFAULT '',
    abstract TEXT NOT NULL DEFAULT '',
    authors TEXT NOT NULL DEFAULT '',
    comments TEXT NOT NULL DEFAULT '',
    journal_ref TEXT NOT NULL DEFAULT '',
    report_no TEXT NOT NULL DEFAULT '',
    categories TEXT NOT NULL DEFAULT '',
    doi TEXT NOT NULL DEFAULT '',
    deleted INT NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_paper_datestamp ON paper(datestamp);
CREATE INDEX IF NOT EXISTS idx_paper_deleted ON paper(deleted);

CREATE TABLE IF NOT EXISTS paper_name (
    name TEXT NOT NULL,
    paper_id TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_paper_name_name ON paper_name(name);
CREATE INDEX IF NOT EXISTS idx_paper_name_pid ON paper_name(paper_id);

CREATE VIRTUAL TABLE IF NOT EXISTS paper_fts USING fts5(
    title, abstract, authors, comments, journal_ref, report_no, categories,
    content='paper', content_rowid='rowid', tokenize='unicode61'
);

CREATE TRIGGER IF NOT EXISTS paper_ai AFTER INSERT ON paper BEGIN
    INSERT INTO paper_fts(rowid, title, abstract, authors, comments, journal_ref, report_no, categories)
    VALUES (new.rowid, new.title, new.abstract, new.authors, new.comments, new.journal_ref, new.report_no, new.categories);
END;
CREATE TRIGGER IF NOT EXISTS paper_ad AFTER DELETE ON paper BEGIN
    INSERT INTO paper_fts(paper_fts, rowid, title, abstract, authors, comments, journal_ref, report_no, categories)
    VALUES ('delete', old.rowid, old.title, old.abstract, old.authors, old.comments, old.journal_ref, old.report_no, old.categories);
END;
CREATE TRIGGER IF NOT EXISTS paper_au AFTER UPDATE ON paper BEGIN
    INSERT INTO paper_fts(paper_fts, rowid, title, abstract, authors, comments, journal_ref, report_no, categories)
    VALUES ('delete', old.rowid, old.title, old.abstract, old.authors, old.comments, old.journal_ref, old.report_no, old.categories);
    INSERT INTO paper_fts(rowid, title, abstract, authors, comments, journal_ref, report_no, categories)
    VALUES (new.rowid, new.title, new.abstract, new.authors, new.comments, new.journal_ref, new.report_no, new.categories);
END;

CREATE TABLE IF NOT EXISTS harvest_state (
    k TEXT PRIMARY KEY,
    v TEXT NOT NULL
);
"""


def store_dir(path=None, for_write=False):
    """Resolve the arXiv OAI store folder: explicit path > AUTOLAB_ARXIV_OAI > /mnt/storage/autolab/arxiv_oai > HOME/arxiv_oai."""
    if path is not None:
        return Path(path)
    if os.environ.get("AUTOLAB_ARXIV_OAI"):
        return Path(os.environ["AUTOLAB_ARXIV_OAI"])
    if (STORAGE_DIR / "index.sqlite").is_file() or (for_write and STORAGE_DIR.parent.is_dir() and os.access(STORAGE_DIR.parent, os.W_OK)):
        return STORAGE_DIR
    return Path(archives.HOME) / "arxiv_oai"


def open_db(folder, readonly=False):
    folder = Path(folder)
    db_path = folder / "index.sqlite"
    if readonly:
        c = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=30.0)
        c.row_factory = sqlite3.Row
        return c
    folder.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(db_path), timeout=30.0, isolation_level=None)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("PRAGMA busy_timeout=30000")
    c.executescript(SCHEMA)
    return c


def _clean_ws(s):
    return " ".join(str(s or "").split())


def _parse_oai_date(text):
    """Parse arXivRaw <date> ('Sat, 05 Dec 2020 14:32:06 GMT') or YYYY-MM-DD into 'YYYY-MM-DD'."""
    s = str(text or "").strip()
    if not s:
        return ""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return s
    try:
        dt = email.utils.parsedate_to_datetime(s)
        if dt is not None:
            return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError, OverflowError):
        pass
    m = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", s)
    return m[1] if m else ""


def parse_oai_page(xml_bytes):
    """Parse one OAI-PMH ListRecords XML response -> dict(response_date, records, token, error_code, error_msg)."""
    root = ET.fromstring(xml_bytes)
    tag = lambda el: el.tag.rsplit("}", 1)[-1]
    response_date = ""
    err_code, err_msg = None, None
    token = None
    records = []

    for child in root:
        t = tag(child)
        if t == "responseDate":
            response_date = (child.text or "").strip()
        elif t == "error":
            err_code = child.attrib.get("code") or "error"
            err_msg = (child.text or "").strip()
        elif t == "ListRecords":
            for item in child:
                it = tag(item)
                if it == "resumptionToken":
                    tok = (item.text or "").strip()
                    token = tok if tok else None
                elif it == "record":
                    rec = _parse_record(item)
                    if rec is not None:
                        records.append(rec)
    return dict(response_date=response_date, records=records, token=token, error_code=err_code, error_msg=err_msg)


def _parse_record(rec_el):
    tag = lambda el: el.tag.rsplit("}", 1)[-1]
    hdr = next((c for c in rec_el if tag(c) == "header"), None)
    if hdr is None:
        return None
    deleted = (hdr.attrib.get("status") or "").lower() == "deleted"
    ident = ""
    datestamp = ""
    for c in hdr:
        ct = tag(c)
        if ct == "identifier":
            ident = (c.text or "").strip()
        elif ct == "datestamp":
            datestamp = (c.text or "").strip()
    pid = re.sub(r"^oai:arXiv\.org:", "", ident)
    if not pid:
        return None
    if deleted:
        return dict(id=pid, version="", created="", updated="", datestamp=datestamp,
                    title="", abstract="", authors="", comments="", journal_ref="",
                    report_no="", categories="", doi="", deleted=1)

    meta_el = next((c for c in rec_el if tag(c) == "metadata"), None)
    if meta_el is None or len(meta_el) == 0:
        return None
    body = meta_el[0]
    btag = tag(body)

    fields = dict(id=pid, version="", created="", updated="", datestamp=datestamp,
                  title="", abstract="", authors="", comments="", journal_ref="",
                  report_no="", categories="", doi="", deleted=0)
    versions = []
    author_list = []

    for c in body:
        ct = tag(c)
        txt = _clean_ws(c.text)
        if ct == "id" and txt:
            fields["id"] = txt
        elif ct == "title":
            fields["title"] = txt
        elif ct == "abstract":
            fields["abstract"] = txt
        elif ct == "comments":
            fields["comments"] = txt
        elif ct == "journal-ref":
            fields["journal_ref"] = txt
        elif ct == "report-no":
            fields["report_no"] = txt
        elif ct == "categories":
            fields["categories"] = txt
        elif ct == "doi":
            fields["doi"] = txt
        elif ct == "created":
            fields["created"] = _parse_oai_date(txt)
        elif ct == "updated":
            fields["updated"] = _parse_oai_date(txt)
        elif ct == "version":
            vnum = c.attrib.get("version") or ""
            vdate = ""
            for vc in c:
                if tag(vc) == "date":
                    vdate = _parse_oai_date(vc.text)
            versions.append((vnum, vdate))
        elif ct == "authors":
            if btag == "arXivRaw" and txt:
                fields["authors"] = txt
            else:
                for au in c:
                    if tag(au) == "author":
                        kn = next((_clean_ws(x.text) for x in au if tag(x) == "keyname"), "")
                        fn = next((_clean_ws(x.text) for x in au if tag(x) == "forenames"), "")
                        author_list.append(f"{fn} {kn}".strip() if fn else kn)

    if author_list and not fields["authors"]:
        fields["authors"] = ", ".join(a for a in author_list if a)
    if versions:
        fields["version"] = versions[-1][0]
        if not fields["created"]:
            fields["created"] = versions[0][1]
        if not fields["updated"]:
            fields["updated"] = versions[-1][1]
    if not fields["created"]:
        fields["created"] = datestamp
    if not fields["updated"]:
        fields["updated"] = fields["created"]
    return fields


def _extract_star_keys(rec):
    """Canonical star keys from title + abstract + comments using prior.names_in (excluding bare '#' numbers)."""
    import prior
    blob = " ".join(x for x in (rec["title"], rec["abstract"], rec["comments"]) if x)
    if not blob:
        return ()
    return tuple(sorted({k for k, _, _, _ in prior.names_in(blob) if not k.startswith("# ")}))


def _state_get(c, key, default=""):
    row = c.execute("SELECT v FROM harvest_state WHERE k=?", (key,)).fetchone()
    return row[0] if row else default


def _state_set(c, **items):
    for k, v in items.items():
        if v is None:
            c.execute("DELETE FROM harvest_state WHERE k=?", (k,))
        else:
            c.execute("INSERT OR REPLACE INTO harvest_state(k, v) VALUES (?,?)", (k, str(v)))


def upsert_records(c, records, state_updates=None):
    """Atomically upsert a batch of parsed OAI records into paper + paper_name (and triggers update paper_fts)."""
    c.execute("BEGIN IMMEDIATE")
    try:
        for r in records:
            c.execute(
                "INSERT INTO paper(id, version, created, updated, datestamp, title, abstract, authors, "
                "comments, journal_ref, report_no, categories, doi, deleted) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?) "
                "ON CONFLICT(id) DO UPDATE SET "
                "version=excluded.version, created=excluded.created, updated=excluded.updated, "
                "datestamp=excluded.datestamp, title=excluded.title, abstract=excluded.abstract, "
                "authors=excluded.authors, comments=excluded.comments, journal_ref=excluded.journal_ref, "
                "report_no=excluded.report_no, categories=excluded.categories, doi=excluded.doi, "
                "deleted=excluded.deleted",
                (r["id"], r["version"], r["created"], r["updated"], r["datestamp"], r["title"],
                 r["abstract"], r["authors"], r["comments"], r["journal_ref"], r["report_no"],
                 r["categories"], r["doi"], r["deleted"]),
            )
            c.execute("DELETE FROM paper_name WHERE paper_id=?", (r["id"],))
            if not r["deleted"]:
                keys = _extract_star_keys(r)
                if keys:
                    c.executemany("INSERT INTO paper_name(name, paper_id) VALUES (?,?)", [(k, r["id"]) for k in keys])
        if state_updates:
            _state_set(c, **state_updates)
        c.execute("COMMIT")
    except Exception:
        c.execute("ROLLBACK")
        raise


def _oai_fetch(url, send=None, sleep=time.sleep, max_tries=8):
    """Fetch one OAI-PMH page politely through archives.send_, obeying HTTP 503 Retry-After."""
    send = send or archives.send_
    for attempt in range(1, max_tries + 1):
        try:
            status, headers, came, body = send(url, None, 90, "get")
        except Exception as exc:
            if attempt >= max_tries:
                raise
            wait = min(120.0, 5.0 * (2 ** min(attempt - 1, 5)))
            sleep(wait)
            continue
        if status == 200 and body and b"</OAI-PMH>" in body[-4096:]:
            return body
        if status in (429, 500, 502, 503, 504):
            ra = archives.number((headers or {}).get("retry-after"))
            wait = max(float(ra or 0.0), min(120.0, 10.0 * attempt))
            if attempt >= max_tries:
                raise OSError(f"OAI-PMH HTTP {status} after {attempt} tries")
            sleep(wait)
            continue
        raise OSError(f"OAI-PMH unexpected HTTP {status} ({len(body or b'')} bytes)")
    raise OSError("OAI-PMH failed")


def _fts_phrases(names):
    """Build FTS5 phrase queries from star name spellings (handles TOI-700, TIC 150428135, 2MASS J..., etc.)."""
    out = []
    seen = set()
    for raw in names or ():
        s = str(raw or "").strip()
        if not s:
            continue
        toks = re.findall(r"[A-Za-z0-9]+", s)
        if not toks:
            continue
        phrase = '"' + " ".join(toks) + '"'
        if phrase.lower() not in seen:
            seen.add(phrase.lower())
            out.append(phrase)
        # Also catch glued spelling like TOI700 or TIC150428135 when 2 tokens (prefix + digits)
        if len(toks) == 2 and toks[0].isalpha() and toks[1].isdigit():
            glued = f'"{toks[0]}{toks[1]}"'
            if glued.lower() not in seen:
                seen.add(glued.lower())
                out.append(glued)
    return out


def query_rows(db_path, who, *, strict=False):
    """Search the local arXiv OAI SQLite + FTS5 for one star -> list of read_arxiv-compatible paper dicts."""
    import prior
    ask_names = list(dict.fromkeys([*prior.spelled(who, 12), *(who.get("literal") or [])]))
    keys = sorted({k for k in (who.get("keys") or ()) if not k.startswith("# ")})

    c = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=30.0)
    c.row_factory = sqlite3.Row
    try:
        pids = set()
        if keys:
            marks = ",".join("?" * len(keys))
            for (pid,) in c.execute(f"SELECT DISTINCT paper_id FROM paper_name WHERE name IN ({marks})", keys):
                pids.add(pid)
        for q in _fts_phrases(ask_names):
            try:
                for (pid,) in c.execute(
                    "SELECT id FROM paper WHERE rowid IN (SELECT rowid FROM paper_fts WHERE paper_fts MATCH ?) "
                    "AND deleted = 0",  # the word index first: a join let SQLite walk through all papers
                    (q,),
                ):
                    pids.add(pid)
            except sqlite3.OperationalError:
                if strict:
                    raise
                continue
        if not pids:
            return []
        pid_list = sorted(pids)
        rows = []
        for i in range(0, len(pid_list), 500):
            chunk = pid_list[i : i + 500]
            marks = ",".join("?" * len(chunk))
            for r in c.execute(
                f"SELECT id, version, created, updated, datestamp, title, abstract, authors, "
                f"comments, journal_ref, report_no, categories, doi "
                f"FROM paper WHERE deleted = 0 AND id IN ({marks}) ORDER BY id",
                chunk,
            ):
                pid = r["id"]
                text = r["abstract"] or ""
                if r["comments"]:
                    text = (text + "\nComments: " + r["comments"]).strip()
                if r["journal_ref"]:
                    text = (text + "\nJournal: " + r["journal_ref"]).strip()
                yr = (r["created"] or "")[:4]
                if not yr and len(pid) >= 4 and pid[:4].isdigit():
                    yr = "20" + pid[:2]
                rows.append(dict(
                    id="arXiv:" + pid,
                    arxiv=pid,
                    title=r["title"] or "",
                    text=text,
                    year=yr,
                    date=r["created"] or r["datestamp"] or "",
                    version=r["version"] or "",
                    authors=r["authors"] or "",
                    categories=r["categories"] or "",
                    url="https://arxiv.org/abs/" + pid,
                    doi=r["doi"] or None,
                    work=True,
                ))
        return rows
    finally:
        c.close()


def verify_control(folder):
    """Verify the control star (TOI-700 -> 2001.00952) comes back from the local index."""
    import prior
    ctrl = prior.star(*CONTROL_NAMES)
    rows = query_rows(Path(folder) / "index.sqlite", ctrl)
    return any(CONTROL_KNOWN in json.dumps(r, ensure_ascii=False) for r in rows)


def write_meta(folder, c, set_spec=DEFAULT_SET, prefix=DEFAULT_PREFIX):
    folder = Path(folder)
    total_papers = c.execute("SELECT COUNT(*) FROM paper").fetchone()[0]
    active_papers = c.execute("SELECT COUNT(*) FROM paper WHERE deleted = 0").fetchone()[0]
    max_ds = c.execute("SELECT MAX(datestamp) FROM paper WHERE deleted = 0").fetchone()[0] or _state_get(c, "max_datestamp", "")
    complete = _state_get(c, "complete", "0") == "1"
    ctrl_ok = verify_control(folder) if active_papers > 0 else False
    url = f"{OAI_BASE}?verb=ListRecords&metadataPrefix={prefix}&set={set_spec}"
    meta = dict(
        id="arxiv_oai",
        url=url,
        set=set_spec,
        metadata_prefix=prefix,
        at=archives.now(),
        response_date=_state_get(c, "last_response_date", archives.now()),
        max_datestamp=max_ds,
        papers=int(total_papers),
        active_papers=int(active_papers),
        control_star=CONTROL_STAR,
        control_known=CONTROL_KNOWN,
        control_ok=bool(ctrl_ok),
        complete=bool(complete),
    )
    tmp = folder / f".meta.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(meta, indent=1) + "\n")
    os.replace(tmp, folder / "meta.json")
    return meta


def meta_if_fresh(folder=None, max_age_days=MAX_AGE_DAYS):
    """Return meta dict if a complete, control-verified, fresh local arXiv OAI store exists, else None."""
    d = store_dir(folder)
    mp, dbp = d / "meta.json", d / "index.sqlite"
    if not (mp.is_file() and dbp.is_file()):
        return None
    try:
        meta = json.loads(mp.read_text())
        if not (meta.get("complete") and meta.get("control_ok") and meta.get("at")):
            return None
        at_ts = datetime.datetime.strptime(meta["at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
        if (time.time() - at_ts) > float(max_age_days) * 86400.0:
            return None
        return meta
    except (ValueError, KeyError, OSError):
        return None


def harvest(folder=None, *, set_spec=DEFAULT_SET, prefix=DEFAULT_PREFIX, from_date=None,
            full=False, pause_s=MIN_PAUSE_S, send=None, sleep=time.sleep, say=print, max_pages=None):
    """Harvest arXiv OAI-PMH metadata into local SQLite+FTS5.
    - If not yet complete (or full=True): resumes from saved resumptionToken or starts full set harvest.
    - If already complete (and full=False): incremental harvest with from=(max_datestamp - 1 day) or given from_date.
    Strictly obeys single-connection >= 3.2 s pace between requests (arXiv API Terms of Use).
    """
    folder = store_dir(folder, for_write=True)
    c = open_db(folder, readonly=False)
    try:
        complete = _state_get(c, "complete", "0") == "1"
        saved_token = _state_get(c, "resumption_token", "")
        max_ds = _state_get(c, "max_datestamp", "")
        pages_done = int(_state_get(c, "pages_done", "0") or 0)
        records_total = 0

        if full:
            complete = False
            saved_token = ""
            _state_set(c, complete="0", resumption_token=None, pages_done="0")

        if not complete and saved_token:
            mode = "resume"
            next_url = f"{OAI_BASE}?verb=ListRecords&resumptionToken={urllib.parse.quote(saved_token, safe='')}"
            if say:
                say(f"arxiv_oai: resuming full harvest of {set_spec} from page {pages_done + 1}")
        elif not complete:
            mode = "full"
            params = dict(verb="ListRecords", metadataPrefix=prefix, set=set_spec)
            if from_date:
                params["from"] = from_date
            next_url = f"{OAI_BASE}?{urllib.parse.urlencode(params)}"
            if say:
                say(f"arxiv_oai: starting full harvest of {set_spec} ({prefix})")
        else:
            mode = "incremental"
            if not from_date:
                if max_ds and re.fullmatch(r"\d{4}-\d{2}-\d{2}", max_ds):
                    d0 = datetime.date.fromisoformat(max_ds) - datetime.timedelta(days=1)
                    from_date = d0.isoformat()
                else:
                    from_date = (datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=2)).isoformat()
            params = dict(verb="ListRecords", metadataPrefix=prefix, set=set_spec, **{"from": from_date})
            next_url = f"{OAI_BASE}?{urllib.parse.urlencode(params)}"
            if say:
                say(f"arxiv_oai: incremental refresh of {set_spec} from={from_date}")

        last_req_start = 0.0
        page_idx = 0
        while next_url:
            if max_pages is not None and page_idx >= max_pages:
                break
            if last_req_start > 0:
                gap = float(pause_s) - (time.monotonic() - last_req_start)
                if gap > 0:
                    sleep(gap)
            last_req_start = time.monotonic()
            body = _oai_fetch(next_url, send=send, sleep=sleep)
            parsed = parse_oai_page(body)

            if parsed["error_code"]:
                if parsed["error_code"] == "noRecordsMatch":
                    _state_set(c, last_response_date=parsed["response_date"] or archives.now(), resumption_token=None)
                    if say:
                        say(f"arxiv_oai: up to date (0 new records since {from_date})")
                    break
                if parsed["error_code"] == "badResumptionToken" and mode == "resume":
                    if say:
                        say("arxiv_oai: saved resumptionToken expired; restarting full harvest cleanly")
                    mode = "full"
                    _state_set(c, resumption_token=None, pages_done="0")
                    next_url = f"{OAI_BASE}?{urllib.parse.urlencode(dict(verb='ListRecords', metadataPrefix=prefix, set=set_spec))}"
                    continue
                raise OSError(f"OAI-PMH error {parsed['error_code']}: {parsed['error_msg']}")

            recs = parsed["records"]
            page_idx += 1
            pages_done += 1
            records_total += len(recs)
            page_max_ds = max((r["datestamp"] for r in recs if r.get("datestamp")), default="")
            if page_max_ds and page_max_ds > max_ds:
                max_ds = page_max_ds

            tok = parsed["token"]
            updates = dict(
                last_response_date=parsed["response_date"] or archives.now(),
                max_datestamp=max_ds,
                pages_done=str(pages_done),
                set_spec=set_spec,
                metadata_prefix=prefix,
                base_url=OAI_BASE,
                resumption_token=tok if (tok and mode != "incremental") else None,
            )
            if not tok and mode in ("full", "resume"):
                updates["complete"] = "1"
            upsert_records(c, recs, state_updates=updates)

            if say and (page_idx == 1 or page_idx % 10 == 0 or not tok):
                total_in_db = c.execute("SELECT COUNT(*) FROM paper WHERE deleted = 0").fetchone()[0]
                say(f"arxiv_oai: page {page_idx} (+{len(recs)} recs, db={total_in_db}, max_ds={max_ds}, more={'yes' if tok else 'no'})", flush=True)

            if tok:
                next_url = f"{OAI_BASE}?verb=ListRecords&resumptionToken={urllib.parse.quote(tok, safe='')}"
            else:
                next_url = None

        meta = write_meta(folder, c, set_spec=set_spec, prefix=prefix)
        return meta
    finally:
        c.close()


def main():
    ap = argparse.ArgumentParser(description="Harvest or query the local arXiv astro-ph OAI-PMH SQLite index.")
    sub = ap.add_subparsers(dest="cmd")

    p_harv = sub.add_parser("harvest", help="Full initial harvest (resumable) or incremental refresh if already complete")
    p_harv.add_argument("--dir", type=Path, default=None, help="Target directory (default: AUTOLAB_ARXIV_OAI or /mnt/storage/autolab/arxiv_oai)")
    p_harv.add_argument("--set", dest="set_spec", default=DEFAULT_SET, help="OAI setSpec (default: physics:astro-ph)")
    p_harv.add_argument("--from", dest="from_date", default=None, help="Override OAI from=YYYY-MM-DD")
    p_harv.add_argument("--full", action="store_true", help="Force full re-harvest from scratch")
    p_harv.add_argument("--pause", type=float, default=MIN_PAUSE_S, help="Seconds between requests (default: 3.2)")

    p_stat = sub.add_parser("status", help="Show local harvest metadata and health")
    p_stat.add_argument("--dir", type=Path, default=None)

    p_q = sub.add_parser("query", help="Search local index for star name(s)")
    p_q.add_argument("names", nargs="+")
    p_q.add_argument("--dir", type=Path, default=None)

    args = ap.parse_args()
    if args.cmd == "harvest":
        meta = harvest(args.dir, set_spec=args.set_spec, from_date=args.from_date, full=args.full, pause_s=max(3.0, args.pause))
        print(json.dumps(meta, indent=2))
        return 0 if (meta.get("complete") and meta.get("control_ok")) else 2
    if args.cmd == "status":
        d = store_dir(args.dir)
        mp = d / "meta.json"
        if not mp.is_file():
            print(f"No arXiv OAI index in {d}")
            return 2
        print(mp.read_text().strip())
        return 0
    if args.cmd == "query":
        import prior
        d = store_dir(args.dir)
        who = prior.star(*args.names)
        rows = query_rows(d / "index.sqlite", who)
        print(f"{len(rows)} papers:")
        for r in rows[:30]:
            print(f"  {r['id']:16s} ({r['year']}) {r['title'][:90]}")
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
