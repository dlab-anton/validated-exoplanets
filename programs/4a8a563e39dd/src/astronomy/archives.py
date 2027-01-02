"""The one gate to all archives. Every question of every program goes through here, and what comes back is the whole answer or a reason, never something in between.

An archive has many ways to fail that look like an answer: a page for people in place of a table, a table without its rows, half a list without a word, or the sentence that its database cannot be reached, all with the
status of a good answer. So this file knows, and no other has to know:

  how often   each archive may be asked, by all programs of this computer together
  what is whole   an answer is looked at before anybody reads it. What is not whole is asked for again, with longer and longer pauses, and then at a copy of the archive if the question can prove that the copy has it all
  how it goes   who answered last when, who is silent or refuses, and since when. A silent archive is left alone for a while, and one that has shut its door for hours is asked once a day

  known answers   once a day each archive that measurements rest on is asked something whose answer we know: TOI-700. If it gives other numbers, it has changed a column, a unit or a catalogue, and everything stops

  tools/archives           what each archive did lately
  tools/archives --check   the questions with known answers, now
  tools/archives --ask     looks at the front page of each one that does not answer
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import contextlib
import csv
import datetime
import fcntl
import gzip
import zlib
import hashlib
import html
import io
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import source_routes as routes
import vizier_gap


def home_dir(root=None):
    """Where cache/prior lives: the shelf beside the program (a fixed copy links to it), ~/.cache/autolab/prior in a packaged copy."""
    if os.environ.get("AUTOLAB_PRIOR"):    # a service names the folder of the lists itself
        return Path(os.environ["AUTOLAB_PRIOR"])
    r = Path(root) if root is not None else HERE.parent.parent
    local = r/".local/prior"
    if local.is_symlink() or local.is_dir() or (r/".git").exists():
        return local.resolve()    # code_files opens no link
    return Path.home()/".cache/autolab/prior"


def lists_dir():
    """One selected shelf, including when it is incomplete."""
    if os.environ.get("AUTOLAB_FROZEN"):
        return Path(os.environ["AUTOLAB_PRIOR_SHELF"])
    named = os.environ.get("AUTOLAB_PRIOR_SHELF") or os.environ.get("AUTOLAB_PRIOR_LISTS")
    if named:
        return Path(named)
    root = os.environ.get("AUTOLAB_PRIOR") or HERE.parent.parent/".local/prior"
    return Path(root).resolve()/"lists"


def no_shelf():
    """Nobody named a shelf and none lies beside the program, not even a broken link: a copy on somebody else's computer."""
    named = any(os.environ.get(k) for k in ("AUTOLAB_FROZEN", "AUTOLAB_PRIOR_SHELF", "AUTOLAB_PRIOR_LISTS", "AUTOLAB_PRIOR"))
    return not named and not os.path.lexists(HERE.parent.parent/".local/prior")


HOME = home_dir()
WAITS = (3, 9, 20, 60, 120)    # seconds before the second, third, ... try
MAXIMUM = 80_000_000    # bytes of one answer
KEEP = 5    # hours an answer may be used again in an exam. Less than prior.SAMEDAY, so that a star and its control still belong together
PATIENCE = 1200    # seconds that one question waits for our own net. After that the step ends without it, and tools/pipe waits as long as it takes
PACE = {"stpubdata.s3.amazonaws.com": (.2, 6),    # as for mast.stsci.edu. Amazon S3, performance guidelines: no limit for the number of connections to a bucket, several requests at once are advised
        routes.CHINA: (1., 2),
        "export.arxiv.org": (3, 1), "arxiv.org": (3, 1), "oaipmh.arxiv.org": (3.2, 1), "zenodo.org": (.6, 3), "api.openalex.org": (.3, 2), "api.github.com": (2, 1), "gh code": (6.5, 1), "gh": (2.1, 1), "exofop.ipac.caltech.edu": (.2, 4),
        "exoplanetarchive.ipac.caltech.edu": (.2, 4), "vizier.cfa.harvard.edu": (.2, 9), "vizier.idia.ac.za": (.2, 3), "cds.unistra.fr": (1.0, 1), "cdsweb.u-strasbg.fr": (1.0, 1),
        "simbad.cds.unistra.fr": (1.0, 1), "simbad.u-strasbg.fr": (1.0, 1), "simbad.cfa.harvard.edu": (1.0, 1), "simbad.harvard.edu": (1.0, 1), "simbad.idia.ac.za": (1.0, 1), "api.semanticscholar.org": (3, 1), "skydex.org": (.5, 2),
        "koa.ipac.caltech.edu": (.2, 8), "neid.ipac.caltech.edu": (.2, 4), "gea.esac.esa.int": (.2, 5), "auto-fpp.com": (.4, 2), "archive.stsci.edu": (.3, 4), "mast.stsci.edu": (.2, 6),
        "archive.eso.org": (1., 1), "spectroscopy-webapp-pg.obsuksprd2.unige.ch": (1., 1)}    # seconds between two questions, and how many at once. SIMBAD/CDS: 1 s and 1 at a time (CDS warns against >5-6/s across all hosts). MAST: two for the large questions of a run and four for the stars. With two places in all, two questions that hung kept thirty workers waiting for seven minutes (28 December 2026)
COPIES = routes.ACCEPTED['vizier']
HOSTS, GATE = {}, threading.Lock()    # the pauses hold for the whole program, however many stars it asks about


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def number(x):
    try:
        x = float(str(x).strip())
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def question(form, how="get", data=None, names=(), each="{}", join=" OR ", **values):
    """A question and its form. The form is the address before the star is put in. A control star asked in another form proves nothing."""
    names = list(dict.fromkeys(names))
    if names:
        values["names"] = join.join(each.format(n) for n in names)
    fill = lambda x: x.format(**{k: urllib.parse.quote(str(v), safe="") for k, v in values.items()}) if x else x
    return dict(url=fill(form), data=fill(data), form=f"{how} {form} {data or ''} {each if names else ''}".strip(), how=how, names=names)


# ---- is it the whole answer?
# Each of these gets the question and the body, and says what is wrong with it, or nothing. A question can say what it expects: `rows`, the number of rows of its table, and `tables`, the tables that have to be named.
def after_rule(lines):
    """The rows of a table of VizieR: what follows the line of dashes. A line of units stands before it only if there are units."""
    return lines[next((i+1 for i, x in enumerate(lines[:4]) if re.fullmatch(r"[-\s]*-[-\s]*", x)), len(lines)):]


GAP = "VizieR left out"


def vizier(ask, body):
    """VizieR sends its errors with status 200. "No catalogue was found" is an answer when a subject has nothing at a place. A misspelled subject brings the same words, and the control star notices that."""
    text = body.decode(errors="replace")
    if "#INFO" not in text[:4000]:
        return "no answer of VizieR"
    if ask.get("tables") or ask.get("split_tables"):
        # A broken transfer can end with a newline inside the column metadata.
        # Do not let Join salvage that last section as a named empty table.
        end = len(text.rstrip("\r\n"))
        last = text[text.rfind("\n", 0, end)+1:end]
        if ("****Unclosed" in text or "****(Skipped)" in text
                or ("#Column\t" in text and not body.endswith(b"\n"))
                or (last.startswith("#Column\t") and "[ucd=" in last and not last.rstrip().endswith("]"))):
            return "incomplete table of VizieR"
        if last and not last.startswith("#") and "#Table" in text:
            block = text[text.rfind("\n#Table"):]
            rule = re.search(r"(?m)^-+(?:\t-+)+\r?$", block)
            if rule and last.count("\t") != rule[0].count("\t"):
                return "incomplete last row of VizieR"
    gone = [x for x in ask.get("tables") or ask.get("split_tables") or [] if not re.search(rf"(?m)^#Name: {re.escape(x)}\s*$", text)]
    for m in re.finditer(r"(?m)^#INFO\s+(?:Error|Fatal)\w*=([^\t\n]*)", text):
        said = m[1].strip()
        if said.startswith("No catalogue"):
            continue
        if said.startswith("Table or Catalog not found: ") and said.split(": ", 1)[1] in gone:
            continue
        if said:
            return f"VizieR says: {said[:80]}"
    if gone and ask.get("tables"):
        return f"{GAP} {', '.join(gone[:4])}"+(f" and {len(gone)-4} more" if len(gone) > 4 else "")
    if ask.get("rows") is not None:
        came = len(after_rule([x for x in text.splitlines() if x.strip() and not x.startswith("#")]))
        if came != ask["rows"]:
            return f"{came} of {ask['rows']} rows came"
        url = urllib.parse.urlsplit(ask.get("url", ""))
        if url.hostname == routes.CHINA:
            name = routes.china_table(ask, url)
            if not name or ask.get("tables") != [name] or text.count("\n#Table\t") != 1:
                return "unverified VizieR table"
            # Bind the complete projection to the compared IDIA values. Ignore
            # site comments, dash widths and row order, retaining duplicate rows.
            lines = [x for x in body.splitlines() if x.strip() and not x.startswith(b"#")]
            digest = hashlib.sha256()
            for line in lines[:-came-1]:
                digest.update(line+b"\n")
            for line in sorted(lines[-came:], key=lambda row: row.split(b"\t")):
                digest.update(line+b"\n")
            if digest.hexdigest() != routes.CHINA_WHOLE[name][1]:
                return f"VizieR values differ from the verified copy of {name}"


def as_json(ask, body):
    try:
        json.loads(body.decode("utf-8", errors="strict"))
    except ValueError:
        return "the answer breaks off in the middle" if body.lstrip()[:1] in (b"{", b"[") else f"no table of values: {' '.join(body[:200].decode(errors='replace').split())[:90]}"


def mast(ask, body):
    """An answer that is still being made, or has more pages, is no answer."""
    wrong = as_json(ask, body)
    if wrong:
        return wrong
    d = json.loads(body)
    if "status" not in d or not {"data", "msg"} & set(d):    # the older way of asking has another form
        return None
    if d["status"] != "COMPLETE" or not isinstance(d.get("data"), list):
        return f"MAST says: {d['status']} {str(d.get('msg') or '')[:120]}".strip()
    total = (d.get("paging") or {}).get("rowsFiltered") or (d.get("paging") or {}).get("rows")
    return f"MAST sent {len(d['data'])} of {total} rows" if total and len(d["data"]) < int(total) else None


def datacite(ask, body):
    """A page of a long list. On 25 December 2026 the first page ended after 684 of 25042 records without a next one, and an hour later it was whole."""
    wrong = as_json(ask, body)
    if wrong or ask.get("sofar") is None:
        return wrong
    d = json.loads(body)
    n, total = ask["sofar"]+len(d.get("data") or []), (d.get("meta") or {}).get("total") or 0
    return f"the list ends after {n} of {total} records" if n < .97*total and not (d.get("links") or {}).get("next") else None


def as_csv(ask, body):
    text = body.decode(errors="replace")
    if text.lstrip()[:1] == "<" or text.lstrip()[:5] == "ERROR":
        said = re.search(r"(?is)QUERY_STATUS\"?\s+value=\"ERROR\"[^>]*>(.*?)<", text)
        return f"no table: {' '.join(html.unescape(said[1] if said else re.sub(r'<[^>]*>', ' ', text[:3000])).split())[:120]}"
    if not body.endswith((b"\n", b"\r")):
        return "the table breaks off in the middle"
    lines = [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    rows = [r for r in csv.reader(lines) if r]
    if not rows or any(len(r) != len(rows[0]) for r in rows[1:]):
        return "the table breaks off in the middle"
    if ask.get("rows") is not None:
        came = len(rows)-1
        return None if came == ask["rows"] else f"{came} of {ask['rows']} rows came"


def as_votable(ask, body):
    """IVOA VOTable from a TAP service: must close cleanly and carry no QUERY_STATUS=ERROR (and no OVERFLOW when asked to reject truncation)."""
    text = body.decode(errors="replace")
    if "<VOTABLE" not in text[:4000] or "</VOTABLE>" not in text[-2000:]:
        return "the VOTable breaks off in the middle"
    err = re.search(r'(?is)<INFO\b[^>]*(?:name=["\']QUERY_STATUS["\'][^>]*value=["\']ERROR["\']|value=["\']ERROR["\'][^>]*name=["\']QUERY_STATUS["\'])[^>]*>(.*?)</INFO>', text) or re.search(r'(?is)<INFO\b[^>]*(?:name=["\']QUERY_STATUS["\'][^>]*value=["\']ERROR["\']|value=["\']ERROR["\'][^>]*name=["\']QUERY_STATUS["\'])[^>]*/?>', text)
    if err:
        said = " ".join(html.unescape(re.sub(r"<[^>]*>", " ", err[1] if err.lastindex else "")).split())[:140]
        return f"TAP error: {said or 'QUERY_STATUS=ERROR'}"
    if ask.get("no_overflow") and re.search(r'(?is)<INFO\b[^>]*(?:name=["\']QUERY_STATUS["\'][^>]*value=["\']OVERFLOW["\']|value=["\']OVERFLOW["\'][^>]*name=["\']QUERY_STATUS["\'])', text):
        return "the answer overflowed (QUERY_STATUS=OVERFLOW)"


def feed(ask, body):
    return None if body.rstrip().endswith(b"</feed>") else "the feed breaks off in the middle"


def oai_xml(ask, body):
    return None if b"</OAI-PMH>" in body[-4096:] else "the OAI-PMH response breaks off in the middle"


def pdf(ask, body):
    return None if body[:1024].lstrip().startswith(b"%PDF") else "no PDF"


HOW = ((r"/viz-bin/asu-tsv", vizier), (r"//mast\.stsci\.edu/api/v0/invoke", mast), (r"//api\.datacite\.org/", datacite), (r"//export\.arxiv\.org/api/", feed), (r"//oaipmh\.arxiv\.org/oai", oai_xml), (r"//arxiv\.org/pdf/", pdf),
       (r"(?i)format=json|wt=json|[?&]json\b|/jsonsummary/|/api/(?:records(?!.*/files/)|v1|citations)|//api\.(?:openalex|semanticscholar|github|crossref)\.|//spectroscopy-webapp-pg\.obsuksprd2\.unige\.ch/", as_json), (r'(?is)format=votable|name=["\']FORMAT["\']\s+votable', as_votable), (r"(?i)format=csv", as_csv))


def page_for_people(body):
    """What a server sends when it was moved, closed or is full: its heading, or nothing if this is no such page."""
    text = body[:20000].decode(errors="replace")
    if not re.match(r"(?is)\s*(?:<!doctype html|<html)", text):
        return None
    m = re.search(r"(?is)<title>(.*?)</title>", text) or re.search(r"(?is)<h1[^>]*>(.*?)</h1>", text)
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", m[1])).split())[:80] if m else "without a title"


def broken(ask, body):
    """What is wrong with this answer, or None if it is whole."""
    if not body.strip():
        return "an empty answer"
    if ask.get("split_columns"):
        try:
            rows = csv.reader(io.StringIO(body.decode()), strict=True)
            header = next(rows, [])
            if header != ask["split_columns"] or not body.endswith(b"\n"):
                return "unexpected Gaia table or truncated result"
            col = header.index("source_id")
            seen, wanted = {}, set(ask["split_ids"])
            for row in rows:
                if (len(row) != len(header) or row[col] not in wanted or row[col] in seen
                        or "NULL" in row):
                    return "unverified Gaia row, duplicate or null format"
                seen[row[col]] = row
            if os.environ.get("AUTOLAB_GAIA_SHELF"):
                release, table = ask["split_tag"].split("_", 1)
                for sid in wanted:
                    stored = gaia_read(["together", release, table, sid])
                    if stored is not None:
                        text = io.StringIO()
                        csv.writer(text, lineterminator="\n").writerows(
                            [header, seen[sid]] if sid in seen else [header])
                        if text.getvalue().encode() != stored[1]:
                            return "Gaia copy disagrees with a saved per-star answer"
        except (UnicodeError, csv.Error, ValueError):
            return "invalid Gaia CSV"
    wrong = ask["check"](body) if ask.get("check") else None
    if wrong:
        return wrong
    data = ask.get("data") or ""
    hint = f"{ask['url']} {data[:4000].decode('latin1', errors='ignore') if isinstance(data, (bytes, bytearray)) else data}"
    how = next((f for p, f in HOW if re.search(p, hint)), None)
    if how:
        people = page_for_people(body)
        return f"a page for people came in its place: {people}" if people else how(ask, body)


# ---- are we in the net at all?
KNOCK = ("exofop.ipac.caltech.edu", "mast.stsci.edu", "gea.esac.esa.int", "arxiv.org")


DOOR = dict(at=0., open=True, lock=threading.Lock())


def _proxy_target():
    for k in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        val = os.environ.get(k)
        if val:
            u = urllib.parse.urlsplit(val if "://" in val else "http://"+val)
            if u.hostname:
                return (u.hostname, u.port or (443 if u.scheme == "https" else 80))
    return None


def online():
    """Is this computer in the net at all? One of four archives on two continents (or the configured HTTP proxy) has to open its door. Thirty questions that fail together knock once."""
    with DOOR["lock"]:
        if time.monotonic()-DOOR["at"] > 3 or not DOOR["at"]:
            DOOR["open"] = False
            proxy = _proxy_target()
            targets = [proxy] if proxy else [(host, 443) for host in KNOCK]
            for target in targets:
                try:
                    socket.create_connection(target, timeout=6).close()
                    DOOR["open"] = True
                    break
                except OSError:
                    continue
            DOOR["at"] = time.monotonic()
        return DOOR["open"]


def wait_for_the_net(say=lambda x: None, sleep=time.sleep, limit=None):
    """Waits until this computer is in the net again. The seconds it took, or None if the limit came first. An evening without a connection is no answer of any archive."""
    begin, told = time.monotonic(), False
    while not online():
        if limit is not None and time.monotonic()-begin > limit:
            return None
        if not told:
            say("this computer is not in the net. Everything waits until it is")
            told = True
        sleep(5)
    return time.monotonic()-begin


# ---- what all programs know together
class Health:
    """What all programs on this computer know together about each archive: is it down, how many questions are out, and when it last gave a whole answer. Ten programs that each find out alone that an archive
    is silent wait ten times, and keep it busy with questions that nobody will read. After FAILS failures in a row it is left alone, longer each time, then one question tries it.
    An archive that has refused every question for SHUT seconds has shut its door: a login, a new address. It is asked once a day, and tools/archives says so. Before that was written down, three of them had
    refused 329 stars, two questions each, and nobody knew."""
    FAILS, FIRST, LONGEST, APART = 4, 60, 900, 10
    SHUT, SHUT_AFTER, DAY = 6*3600, 20, 86400

    def __init__(self, folder):
        self.folder = Path(folder)

    def path(self, name, what):
        self.folder.mkdir(parents=True, exist_ok=True)
        return self.folder/f"{re.sub(r'[^A-Za-z0-9.]', '_', name)}.{what}"

    @contextlib.contextmanager
    def book(self, name):
        """The page of one archive, read and written by one program at a time. A page that cannot be read is an empty one."""
        with open(self.path(name, "json"), "a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            try:
                page = dict(json.loads(f.read() or "{}"))
            except ValueError:
                page = {}
            was = dict(page)
            yield page
            if page != was:
                f.seek(0), f.truncate(), f.write(json.dumps(page)), f.flush()

    def shut(self, page):
        """Has it refused everything for hours?"""
        return page.get("no", 0) >= self.SHUT_AFTER and time.time()-page.get("bad", time.time()) > self.SHUT and re.match(r"HTTP 4(?!08|29)", page.get("said", ""))

    def rests(self, name):
        """Why nobody should ask now, or None. Who comes first after the rest is the one that tries, and the others wait another minute for what it finds."""
        with self.book(name) as b:
            left = b.get("until", 0)-time.time()
            if self.shut(b):
                if 0 < left <= self.DAY:
                    return f"{b['said']} to every question since {day(b['bad'])}. It is asked once a day"
                b["until"] = time.time()+self.DAY
                return None
            if 0 < left:
                return f"{b.get('why', 'no answer')}, {b.get('fails', 0)} times in a row. It is left alone for {max(1, math.ceil(left/60))} more minutes"
            if b.get("fails", 0) >= self.FAILS:
                b["until"] = time.time()+60
        return None

    def told(self, name, good, why="", wait=0, silent=True):
        """An answer or none. `silent` says that the archive gave no answer at all: then it needs a rest. One that refuses, or sends something broken, is alive."""
        with self.book(name) as b:
            at = time.time()
            if good:
                last = b.get("good", 0)
                b.clear()
                b["good"] = at if at-last > 60 else last
                return
            b.update(no=b.get("no", 0)+1, bad=b.get("bad", at), said=str(why)[:160])
            if not silent:
                for k in ("fails", "why", "at") + (() if self.shut(b) else ("until",)):
                    b.pop(k, None)
                return
            if at-b.get("at", 0) < self.APART and not wait:    # thirty questions that broke in the same second are one failure
                return
            b.update(fails=b.get("fails", 0)+1, why=str(why)[:120], at=at)
            rest = min(self.LONGEST, self.FIRST*2**(b["fails"]-self.FAILS)) if b["fails"] >= self.FAILS else 0
            if max(rest, wait):
                b["until"] = at+max(rest, wait)

    @contextlib.contextmanager
    def place(self, name, many, pause, sleep=time.sleep):
        """One of the places for questions to this archive, over all programs, and the pause between two questions. The system frees the place when a program ends."""
        # Keep one of the shared MAST places available for catalogue and
        # coverage questions even when large files occupy every file slot.
        if name == "mast.stsci.edu|file":
            many = min(many, max(1, PACE["mast.stsci.edu"][1]-1))
        files = [open(self.path(name, f"place{i}"), "a") for i in range(many)]
        try:
            while True:
                for f in files:
                    try:
                        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except OSError:
                        continue
                else:
                    sleep(.1)
                    continue
                break
            with self.book(name+".last") as b:
                at = max(time.time(), min(b.get("next", 0), time.time()+60))
                b["next"] = at+pause
            sleep(max(0, at-time.time()))
            yield
        finally:
            for f in files:
                f.close()


def day(at):
    return datetime.datetime.fromtimestamp(at, datetime.timezone.utc).strftime("%-d %B %Y")


# ---- one question
def gaia_path(root, key):
    digest = hashlib.sha256(json.dumps(key, separators=(",", ":")).encode()).hexdigest()
    return Path(root)/digest[:2]/(digest+".gz")


def gaia_read(key, ask=None):
    """Read one immutable receipt, failing closed on an interrupted or damaged copy."""
    root = os.environ.get("AUTOLAB_GAIA_SHELF")
    if not root or not key:
        return
    try:
        with gzip.open(gaia_path(root, key)) as stream:
            head = json.loads(stream.readline(1_000_000))
            done = head["done"]
            body = stream.read(MAXIMUM+1)
        if (head["key"] != key or not isinstance(done, dict) or done.get("status") != 200
                or done.get("error") or not done.get("at") or not body or len(body) > MAXIMUM
                or done["bytes"] != len(body) or done["sha256"] != hashlib.sha256(body).hexdigest()
                or not routes.gaia_request(done) or routes.changed_site(done["url"], done.get("came_from"))):
            return
        if ask is not None:
            if done["url"] != ask["url"] or broken(ask, body):
                return
            done.update(form=ask.get("form", ""), names=ask.get("names", []))
        done.pop("file", None)
        done.setdefault("error", None)
        done.setdefault("tries", 0)
        return dict(done, kept_since=done["at"]), body
    except (OSError, EOFError, ValueError, KeyError, TypeError, zlib.error):
        return


def gaia_answer(ask):
    if os.environ.get("AUTOLAB_GAIA_SHELF") and not (ask.get("live_only") or ask.get("canary")):
        return gaia_read(routes.gaia_request(ask), ask)


class Net:
    """Asks one question and writes down what happened: address, time, status, number of tries, size and checksum.
    It never reads a refusal, a cut answer or an empty one as an answer."""

    def __init__(self, folder=None, send=None, sleep=time.sleep, keep=None, asks_db=None):
        self.folder, self.send, self.sleep, self.keep = Path(folder) if folder else None, send or send_, sleep, Path(keep) if keep else None
        self.lock, self.hosts, self.count = threading.Lock(), HOSTS if send is None else {}, 0
        self.health = Health(HOME/"hosts") if send is None else None
        self.asks_db = asks_db
        self.service_db = None
        if self.asks_db is None and send is None and os.environ.get("AUTOLAB_ASKS"):
            try:
                import asks as _asks
                self.asks_db = _asks.shared_db()
            except Exception:
                self.asks_db = None
        if self.folder:
            (self.folder/"raw").mkdir(parents=True, exist_ok=True)

    def host(self, name):
        with GATE:
            pause, many = PACE.get(name, (.4, 2))
            return self.hosts.setdefault(name, dict(many=many, gate=threading.Semaphore(many), lock=threading.Lock(), last=0., pause=pause))

    def bring(self, ask, tag=""):
        """(what happened, the body). The body is None whenever there is an error. For the exam a good answer is kept some hours, with the time it was given."""
        if not self.keep or ask.get("unsaved"):
            done, body = self.ask_now(ask, tag)
            if body and tag == "list" and re.fullmatch(r"https://zenodo.org/api/records/\d+/files/.+/content", ask["url"]):
                import fixed_tables
                fixed_tables.remember(body)
            return done, body
        kept = self.keep/hashlib.sha256(f"{ask['url']} {ask.get('data')}".encode()).hexdigest()
        if kept.is_file() and time.time()-kept.stat().st_mtime < KEEP*3600:
            head, body = gzip.decompress(kept.read_bytes()).split(b"\n", 1)
            cached = routes.qualify(json.loads(head))
            # A keep directory may predate table proofs or contain a withdrawn route.
            matched = next((v for v in routes.variants(ask) if v['url'] == cached.get('url')), None)
            if (matched and not routes.changed_site(cached["url"],cached.get("came_from"))
                    and not broken(matched, body)):
                return self.saved(dict(cached, form=matched.get("form", ""), names=ask.get("names", [])), body, tag), body
        done, body = self.ask_now(ask, tag)
        if body is not None:
            self.keep.mkdir(parents=True, exist_ok=True)
            part = kept.with_suffix(f".{threading.get_ident()}")
            part.write_bytes(gzip.compress(json.dumps(done).encode()+b"\n"+body, 3))
            part.replace(kept)
        return done, body

    def saved(self, done, body, tag):
        """The raw answer goes beside the record."""
        if self.folder:
            with self.lock:
                self.count += 1
                name = f"raw/{self.count:03d}_{re.sub(r'[^A-Za-z0-9]+', '_', tag)[:50]}"+("" if len(body) < 1_000_000 else ".gz")
            (self.folder/name).write_bytes(body if len(body) < 1_000_000 else gzip.compress(body, mtime=0))
            done["file"] = name
        return done

    def ask_now(self, ask, tag):
        """At the archive, and then at its copies if the question can prove that a copy has everything it asks for."""
        hit = gaia_answer(ask)
        if hit is not None and self.asks_db and not ask.get("unsaved"):
            earlier = self.cached_answer(ask, tag)
            if earlier is not None:
                return earlier
        if hit is not None:
            done, body = hit
            return (done if ask.get("unsaved") else self.saved(done, body, tag)), body
        home = urllib.parse.urlsplit(ask["url"]).hostname
        if home == routes.ESA and ask.get("unsaved") and tag and tag.startswith("dr4_"):
            ask = dict(ask, split_tag=tag)
        if home in routes.MANAGED and self.health and not self.asks_db and not self.service_db:
            # Track direct fetchers in the same queue, without changing their cache contract.
            import asks
            with self.lock:
                if self.service_db is None:
                    self.service_db = asks.shared_db()
        db = self.asks_db or self.service_db
        variants = list(routes.variants(ask))
        if db and len(variants) > 1:
            # A healthy copy must not pre-empt a fresh answer under the original key.
            cached = self.cached_answer(ask, tag)
            if cached is not None:
                return cached
            ranked = db.mirror_candidates(ask)
            variants = [v for _,_,_,_,v,_,_,_ in ranked]
        first = None
        join = vizier_gap.Join(ask) if vizier_gap.eligible(ask) else None
        for v in variants:
            if join:
                v = join.narrow(v)
            done, body = self.ask_at(v, tag, join) if join else self.ask_at(v, tag)
            if join and join.parts:
                if body is not None:  # a complete reply for the narrowed question
                    join.take(done, body)
                combined, answer = join.result()
                if answer is None:
                    continue
                wrong = broken(ask, answer)
                if wrong:
                    return dict(combined, error=wrong), None
                mirror = urllib.parse.urlsplit(combined["url"]).hostname
                if db:
                    db.note_route(ask, mirror)
                if mirror != home:
                    combined["instead_of"] = f"{home}: {first['error'] if first else 'slow or unavailable'}"
                if not ask.get("unsaved"):
                    if self.asks_db:
                        import asks
                        db.cache_put(asks.req_key(ask), mirror, combined["url"], combined, answer, asks.ttl_for(ask))
                    self.saved(combined, answer, tag)
                return combined, answer
            if body is not None:
                mirror = urllib.parse.urlsplit(v['url']).hostname
                if db:
                    db.note_route(ask,mirror)
                if v is not ask:
                    done['instead_of'] = f"{home}: {first['error'] if first else 'slow or unavailable'}"
                if v.get('answered_by'):
                    done['answered_by'] = v['answered_by']
                return routes.qualify(done), body
            if first is None or v['url'] == ask['url']:
                first = done
        if join and join.parts:
            return join.result()
        return first, None

    def cached_answer(self, ask, tag):
        if self.asks_db is not None and not ask.get("unsaved"):
            import asks
            cached = self.asks_db.cache_get(asks.req_key(ask))
            if cached is not None:
                done, body, _ = cached
                form = done.get("form") if ask.get("or") and done.get("instead_of") else None
                done = dict(done, form=form or ask.get("form", ""), names=ask.get("names", []))
                return self.saved(done, body, tag), body

    def ask_at(self, ask, tag, join=None):
        url = ask["url"]
        server = ("gh code" if "/search/code" in url else "gh") if ask.get("how") == "gh" else urllib.parse.urlsplit(url).hostname
        host = self.host(server)
        adb = self.asks_db or (self.service_db if server in routes.MANAGED else None)
        key = routes.service(ask,server)
        health = None if adb else self.health
        local_key = key if routes.kind(ask) != 'lookup' else server
        service = self.host(key)
        done, secret = dict(url=url, form=ask.get("form", ""), names=ask.get("names", []), at=now(), status=None, tries=0, error=None), os.environ.get("OPENALEX_API_KEY") if "//api.openalex.org/" in url else None
        body = None
        cached = self.cached_answer(ask, tag)
        if cached is not None:
            return cached
        if adb:
            can, why, delay = adb.host_can_ask(key)
            if not can:
                return dict(done, seconds=0., error=why, next_try_at=time.time()+delay), None
        elif host.get("redirect_until", 0) > time.time():
            return dict(done, seconds=0., error="redirect loop", next_try_at=host["redirect_until"]), None
        if not adb and (time.monotonic() < service.get("limited", 0) or ask.get("fragile") and time.monotonic() < service.get("down", 0)):    # nobody wants to wait again for a server that was silent a minute ago
            return dict(done, seconds=0., error=f"{service.get('why', 'timeout')} (a moment ago)"), None

        timeout = ask.get("timeout") or (adb.adaptive_timeout(key) if adb else 60)

        def attempt():
            """Asks once and writes down what happened. The body, whatever it is worth."""
            body = None
            place = adb.place(key) if adb else health.place(server, host["many"], host["pause"]) if health else contextlib.nullcontext()
            with host["gate"], place:
                # Re-check global aside/backoff AFTER acquiring place() so queued workers never hammer a newly-aside archive
                if adb is not None:
                    can, why, delay = adb.host_can_ask(key)
                    if not can:
                        done.update(status=None, error=why, seconds=0., next_try_at=time.time()+delay)
                        return None
                if not adb:
                    with host["lock"]:
                        self.sleep(max(0, host["last"]+host["pause"]-time.monotonic()))
                        host["last"] = time.monotonic()
                done["tries"] += 1
                done["at"] = now()
                begin = time.monotonic()
                try:
                    status, headers, came, body = self.send(url+(f"&api_key={secret}" if secret else ""), ask.get("data"), timeout, ask.get("how", "get"))
                    limited, delay = routes.refusal(status, headers, body)
                    loop = routes.redirect_loop(status, headers, body, url, came)
                    if loop:
                        delay = max(delay, routes.REDIRECT_REST)
                        if not adb:
                            host["redirect_until"] = time.time()+delay
                    elif limited:
                        status = 429
                        service.update(limited=time.monotonic()+delay, why="HTTP 429 rate limit")
                    done.update(status=status, error=None, came_from=came if came and came != url and not secret else None)
                    done.pop("said", None)
                    if status != 200:    # the number alone does not help anybody
                        said = page_for_people(body) or " ".join(re.sub(r"<[^>]*>", " ", body[:3000].decode(errors="replace")).split())[:160]
                        done.update(error=f"HTTP {status}", **({"wait": delay} if loop or status in (408, 429) or status >= 500 else {}), **({"said": said.replace(secret, "...") if secret else said} if said else {}))
                        if loop:
                            done.update(error=f"HTTP {status} redirect loop", next_try_at=time.time()+delay)
                    elif headers.get("content-length") and number(headers["content-length"]) != len(body) and not headers.get("content-encoding"):
                        done.update(error=f"cut off after {len(body)} of {headers['content-length']} bytes")
                    else:
                        done.update(error=routes.changed_site(url, came) or broken(ask, body))
                except Exception as exc:    # whatever happens on the way, it is no answer
                    text = f"{type(exc).__name__}: {exc}"
                    done.update(status=None, error=("timeout" if "time" in text.lower() and "out" in text.lower() else text.replace(secret, "...") if secret else text)[:160])
                done["seconds"] = round(time.monotonic()-begin, 1)
            return body
        for wait in (0, *WAITS[:ask.get("tries", 3)-1]):
            if wait:
                self.sleep(max(wait, min(60, done.pop("wait", 0) or 0)))
            tired = health and health.rests(local_key)
            if tired:
                done["error"] = done["error"] or tired
                break
            attempts = done["tries"]
            body, ours = attempt(), False
            if attempts == done["tries"]:
                break
            while self.health and done["error"] and done["status"] is None and done["tries"] > 0 and not online():    # it is our own net that is gone. This try does not count, and nothing is learned about the archive
                waited = wait_for_the_net(sleep=self.sleep, limit=PATIENCE)
                if waited is None:
                    ours = True
                    done["error"] = f"this computer was not in the net ({done['error']})"[:160]
                    break
                done["waited_for_our_net"] = round(done.get("waited_for_our_net", 0)+waited)
                done["tries"] -= 1
                body = attempt()
            if ours:
                break
            gap = join is not None and done["status"] == 200 and str(done["error"]).startswith(GAP)
            loop = done["status"] in routes.REDIRECTS and bool(done.get("next_try_at"))
            silent = bool(done["error"]) and (loop or done["status"] is None or done["status"] in (408, 429) or done["status"] >= 500)
            if health and done["tries"] > 0 and not (key.endswith("|file") and done["status"] in (404, 410)):
                health.told(local_key, gap or not done["error"], f"{done['error']}: {done['said']}" if done.get("said") else done["error"], done.get("wait") or 0, silent)
            if adb is not None and done["tries"] > 0:
                adb.record_outcome(key, ok=gap or not done["error"], seconds=done.get("seconds", 0.), status=done.get("status"), nbytes=len(body) if body else 0, error=f"{done['error']}: {done['said']}" if done.get("said") else (done.get("error") or ""), wait_s=done.get("wait") or 0, silent=silent)
            if gap:
                join.take(done, body)
                return done, None
            if loop:
                break
            long_wait = (done.get("wait") or 0) > (15 if ask.get("fragile") else 60)
            if long_wait:
                done["error"] += f", the server asks to wait {max(1, done['wait']/60):.0f} minutes"
            if done["status"] == 429 or adb and not adb.host_can_ask(key)[0]:
                done['next_try_at'] = time.time()+(done.get('wait') or adb.host_can_ask(key)[2])
                break
            if not done["error"] or done["status"] and 400 <= done["status"] < 500 and done["status"] not in (408, 429) or ask.get("brief") and str(done["error"]).startswith("timeout") or done["tries"] == 0:    # who took a minute in vain takes another
                break
            if long_wait:
                break
        if ask.get("fragile") and (str(done["error"]).startswith("timeout") or (done.get("wait") or 0) > 15):
            service.update(down=time.monotonic()+300, why=done["error"])
        done.pop("wait", None), done.setdefault("seconds", 0.)
        if body is not None and not (join and join.parts):
            done.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
            routes.qualify(done)
            if self.asks_db is not None and not done["error"] and not ask.get("unsaved"):
                import asks as _asks
                adb.cache_put(_asks.req_key(ask), server, url, done, body, _asks.ttl_for(ask))
            if not ask.get("unsaved"):
                self.saved(done, body, tag)
        return done, None if done["error"] else body


def _sock_of(r):
    if getattr(r, "isclosed", lambda: False)():
        return None
    sock = getattr(getattr(getattr(r, "fp", None), "raw", None), "_sock", None)
    return sock if sock is not None and not getattr(sock, "_closed", False) else None


def _read_all(r, end, limit):
    """Read an HTTPResponse up to `limit` bytes before monotonic deadline `end`, enforcing the deadline on every packet."""
    parts, size = [], 0
    reader = getattr(r, "read1", r.read)
    while True:
        left = end-time.monotonic()
        if left <= 0:
            raise TimeoutError(f"timed out after {size} bytes")
        if (sock := _sock_of(r)) is not None:
            sock.settimeout(left)
        part = reader(1 << 16)
        if not part:
            break
        parts.append(part)
        size += len(part)
        need(size <= limit, "too large")
        if time.monotonic() > end:
            raise TimeoutError(f"timed out after {size} bytes")
    return b"".join(parts)


def send_(url, data=None, timeout=60, how="get"):
    """The only function that touches the network. The time limit is for the whole answer, because a server can drip for ever."""
    if how == "gh":    # code search on GitHub needs somebody who is logged in, so the program gh asks, and its key stays with it
        r = subprocess.run(["gh", "api", "-H", "User-Agent: source-check", "-H", "Accept: application/vnd.github.text-match+json", url.replace("https://api.github.com/", "", 1)], capture_output=True, timeout=timeout)
        m = re.search(rb"HTTP (\d{3})", r.stderr)
        if r.returncode and not m:
            raise OSError("the program gh is not logged in or not there")
        if r.returncode and int(m[1]) in (403, 429) and b"rate limit" in r.stdout+r.stderr:
            # GitHub says "too fast" with 403 as well: wait for the next minute, the question itself is good.
            # https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
            return 429, {"retry-after": "60"}, url, r.stdout
        return int(m[1]) if r.returncode else 200, {}, url, r.stdout
    end = time.monotonic()+timeout

    def ask(url, data=None):
        left = end-time.monotonic()
        if left <= 0:
            raise TimeoutError("timed out before request")
        payload = data if isinstance(data, (bytes, bytearray)) else data.encode() if data else None
        kind = "application/vnd.api+json; version=1" if url.startswith("https://www.zooniverse.org/api/") else "application/json"    # Zooniverse knows no other name for it: 404
        extra = ({"Accept": kind, **({"Content-Type": "application/json"} if payload else {})} if how == "json"
                 else {"Content-Type": f"multipart/form-data; boundary={payload.split(b'\r\n', 1)[0][2:].decode('ascii')}"} if payload and payload.startswith(b"--") and b"\r\n" in payload[:120]
                 else {})
        auth = {}
        if url.startswith("https://api.semanticscholar.org/") and os.environ.get("S2_API_KEY"):
            auth["x-api-key"] = os.environ["S2_API_KEY"]
        elif url.startswith("https://zenodo.org/api/") and (token := os.environ.get("ZENODO_KEY")):
            auth["Authorization"] = f"Bearer {token}"
        elif url.startswith("https://api.adsabs.harvard.edu/") and os.environ.get("ADS_DEV_KEY"):
            auth["Authorization"] = f"Bearer {os.environ['ADS_DEV_KEY']}"
        request = urllib.request.Request(url, data=payload, headers={"User-Agent": "source-check", **extra})
        for field, value in auth.items():
            request.add_unredirected_header(field, value)
        try:
            r = urllib.request.urlopen(request, timeout=min(left, 60) if timeout < 300 else left)
        except urllib.error.HTTPError as exc:
            with exc:
                return exc.code, {k.lower(): v for k, v in (exc.headers or {}).items()}, exc.geturl(), _error_body(exc, 3000)
        with r:
            headers, body = {k.lower(): v for k, v in r.headers.items()}, _read_all(r, end, MAXIMUM*5)
            for _ in range(5):    # Zenodo often stops in the middle. The rest is asked for, and the length is checked again later
                full = number(headers.get("content-length"))
                if data or not full or len(body) >= full or headers.get("accept-ranges") != "bytes":
                    break
                left = end-time.monotonic()
                if left <= 0:
                    raise TimeoutError(f"timed out after {len(body)} bytes")
                try:
                    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "source-check", "Range": f"bytes={len(body)}-"}), timeout=min(left, 60)) as rest:
                        if rest.status != 206 or not str(rest.headers.get("Content-Range")).startswith(f"bytes {len(body)}-"):
                            break
                        body += _read_all(rest, end, MAXIMUM*5-len(body))
                except TimeoutError:
                    raise
                except OSError:
                    break
            return r.status, headers, r.geturl(), body
    if how != "job":
        return ask(url, data)
    gaia = urllib.parse.urlsplit(url).hostname == routes.ESA
    failures = 0

    def pause(reply):
        nonlocal failures
        _, minimum = routes.refusal(reply[0], reply[1], reply[3])
        wait = max(minimum, WAITS[min(failures, len(WAITS)-1)]) if gaia else 3.
        failures += 1
        if gaia and time.monotonic()+wait >= end:
            return False
        time.sleep(wait)
        return True

    for attempt in range(3):
        status, headers, job, body = ask(url, data)    # an archive that works on a question first and hands out the answer later
        if routes.refusal(status, headers, body)[0]:
            return status, headers, job, body
        if status not in (502, 503, 504) or time.monotonic() > end:
            break
        if attempt == 2 or not pause((status, headers, job, body)):
            break
    base, started = job.rstrip("/"), False
    while status == 200:
        phase_reply = ask(base+"/phase")
        pstatus, headers_, _, pbody = phase_reply
        if routes.refusal(pstatus, headers_, pbody)[0]:
            return phase_reply
        if pstatus in (502, 503, 504):
            if time.monotonic() > end:
                raise TimeoutError("timed out while the archive was working")
            if not pause(phase_reply):
                return phase_reply
            continue
        if pstatus != 200:
            raise OSError(f"the job status returned HTTP {pstatus}")
        phase = pbody.decode(errors="replace").strip()
        if phase == "PENDING" and not started:    # ESO UWS ignores PHASE=RUN on create and waits for an explicit POST to /phase
            start_reply = ask(base+"/phase", "PHASE=RUN")
            rstatus, headers_, _, reply = start_reply
            if routes.refusal(rstatus, headers_, reply)[0]:
                return start_reply
            if 200 <= rstatus < 400:
                started = True
                continue
            if rstatus in (502, 503, 504):
                if time.monotonic() > end:
                    raise TimeoutError("timed out while starting the archive job")
                if not pause(start_reply):
                    return start_reply
                continue
            raise OSError(f"the job could not be started (HTTP {rstatus})")
        if phase == "COMPLETED":
            res = None
            for attempt in range(3):
                res = ask(base+"/results/result")
                if routes.refusal(res[0],res[1],res[3])[0] or res[0] not in (502, 503, 504) or time.monotonic() > end:
                    return res
                if attempt == 2 or not pause(res):
                    return res
            return res
        if phase == "ERROR":
            _, _, _, ebody = ask(base+"/error")
            msg = " ".join(re.sub(r"<[^>]*>", " ", ebody[:2000].decode(errors="replace")).split())[:160]
            raise OSError(f"the job of the archive failed: {msg or 'ERROR'}")
        if phase not in ("PENDING", "QUEUED", "EXECUTING", "RUN", "UNKNOWN"):
            raise OSError(f"the job of the archive ended as {phase[:40]!r}")
        if time.monotonic() > end:
            raise TimeoutError("timed out while the archive was working")
        time.sleep(1.5)
    return status, headers, job, body


def _error_body(exc, size):
    # urllib reports exhausted redirect chains in the exception, not the HTTP body.
    if exc.code in routes.REDIRECTS and "infinite loop" in str(exc.reason).lower():
        return str(exc.reason).encode()[:size]
    return exc.read(size)


def take(url, path, gate, sleep=time.sleep, db=None):
    """Stream downloads under the same file breaker and per-host gate as Net."""
    if db is not None:
        return _take(url,path,gate,sleep,db)
    import asks
    return _take(url,path,gate,sleep,asks.shared_db())


class _ShortTransfer(OSError):
    """A partial file that we can try to resume."""


def _take(url, path, gate, sleep, db):
    """Brings one file. A broken one goes on where it stopped. What happened is told, and the file only gets its name when it is whole."""
    part = path.with_name(path.name+".part")
    done = dict(url=url, at=now(), status=None, tries=0, error=None)
    begin, end = time.monotonic(), time.monotonic()+3600
    key = urllib.parse.urlsplit(url).hostname+'|file'
    waits = [0, 3, 10, 30, 60]
    while waits:
        sleep(waits.pop(0))
        have = part.stat().st_size if part.is_file() else 0    # the size in the list of the archive is not always that of the file, so only the store says when it is whole
        allowed,reason,delay = db.host_can_ask(key)
        if not allowed:
            done.update(error=reason,next_try_at=time.time()+delay)
            break
        started = time.monotonic()
        try:
            with gate, db.place(key), contextlib.ExitStack() as stack:
                allowed,reason,delay = db.host_can_ask(key)
                if not allowed:
                    done.update(error=reason,next_try_at=time.time()+delay)
                    break
                done["tries"] += 1
                started = time.monotonic()
                r = stack.enter_context(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "source-check", **({"Range": f"bytes={have}-"} if have else {})}), timeout=90))
                done["status"] = r.status
                done["came_from"] = r.geturl() if r.geturl()!=url else None
                on = r.status == 206 and str(r.headers.get("Content-Range")).startswith(f"bytes {have}-")
                if have and on:
                    done["went_on_at"] = have
                full = (have if on else 0)+int(r.headers["Content-Length"]) if r.headers.get("Content-Length") else None
                with open(part, "ab" if on else "wb") as f:
                    reader = getattr(r, "read1", r.read)
                    while True:
                        left = end-time.monotonic()
                        if left <= 0:
                            raise TimeoutError("an hour was not enough")
                        if (sock := _sock_of(r)) is not None:
                            sock.settimeout(min(90, left))
                        piece = reader(1 << 18)
                        if not piece:
                            break
                        f.write(piece)
                        if time.monotonic() > end:
                            raise TimeoutError("an hour was not enough")
            got = part.stat().st_size
            if got < 8000:
                limited,delay = routes.refusal(r.status, r.headers, part.read_bytes())
                if limited:
                    db.record_outcome(key,False,time.monotonic()-started,429,error='too many requests',wait_s=delay)
                    done.update(status=429,error='too many requests',next_try_at=time.time()+delay)
                    part.unlink(missing_ok=True)
                    break
            if full and got != full:
                raise _ShortTransfer(f"cut off after {got} of {full} bytes")
            done.update(bytes=got, error=None)
            db.record_outcome(key,True,time.monotonic()-started,r.status,nbytes=got)
            if key in ('mast.stsci.edu|file','stpubdata.s3.amazonaws.com|file'):
                db.note_route({'url':'https://mast.stsci.edu/api/v0.1/Download/file'},key.split('|')[0])
            break
        except urllib.error.HTTPError as exc:
            done.update(status=exc.code, error=f"HTTP {exc.code}")
            with exc:
                body = _error_body(exc, 8000)
                limited,delay = routes.refusal(exc.code,exc.headers or {},body)
                loop = routes.redirect_loop(exc.code, exc.headers or {}, body, url, exc.geturl())
            if loop:
                limited, delay = False, max(delay, routes.REDIRECT_REST)
            if loop or limited or exc.code>=500:
                db.record_outcome(key,False,time.monotonic()-started,429 if limited else exc.code,
                                  error=done['error'],wait_s=delay)
                done.update(next_try_at=time.time()+db.host_can_ask(key)[2])
                break
            if exc.code == 416 and have and str(exc.headers.get("Content-Range")).endswith(f"*/{have}"):    # it was whole already
                done.update(bytes=have, error=None)
                break
            if exc.code == 416:    # what is there is longer than the file
                part.unlink(missing_ok=True)
            elif 400 <= exc.code < 500 and exc.code not in (408, 429):
                break
        except (OSError, ValueError) as exc:
            done["error"] = f"{type(exc).__name__}: {exc}"[:200]
            if not online() and (gone := wait_for_the_net(sleep=sleep, limit=PATIENCE)) is not None:    # our own net was gone. This try does not count
                done["waited_for_our_net"] = round(done.get("waited_for_our_net", 0)+gone)
                end += gone
                waits.insert(0, 0)
            elif not isinstance(exc, _ShortTransfer) or not waits:
                # Do not block this file's Range retry with a service-wide pause.
                db.record_outcome(key,False,time.monotonic()-started,error=done["error"])
                # fetch can now try MAST. Keep Range retries on the same
                # store when any of the file has already arrived.
                if (url.startswith(PUBLIC) and isinstance(exc, (urllib.error.URLError, TimeoutError, ConnectionError))
                        and not part.exists()):
                    break
    done["seconds"] = round(time.monotonic()-begin, 1)
    return done, part


DOWNLOAD = "https://mast.stsci.edu/api/v0.1/Download/file?uri="
PUBLIC = "https://stpubdata.s3.amazonaws.com/"    # MAST's own public copy at AWS, without a login


def file_urls(uri, original):
    """Use the measured route for MAST products. A record may already name
    the public copy, in which case the second address must be the archive."""
    copy = verified_copy(uri) if uri else None
    if not copy:
        return (original,)
    if original == copy:
        return copy, DOWNLOAD + urllib.parse.quote(uri, safe=":/")
    if original.startswith(DOWNLOAD) and copy.startswith(PUBLIC):
        return copy, original
    return original, copy    # preserve other stores and their own priorities


def verified_copy(uri):
    """The public copy of a file whose equality was measured: TESS and Kepler on 28 December 2026 (12 of 12, see copy_of), TESS -s_lc.fits again on 31 December (20 of 20). Verified again on 1 January 2027 (15 files in each of four classes), plus QLP v01 and TESS-SPOC v1 (28 paired downloads). K2 stays with the archive itself."""
    return copy_of(uri)


def copy_of(uri):
    """Where MAST's public copy has a file of the archive, or None. Include only the measured products and versions of TESS, Kepler and HLSP.
    Compared on 28 December 2026 with the checksums of our records: 12 of 12 files of TESS and Kepler were the same. Eight of K2 were not, though light curves had the same size, so K2 is left to the archive itself."""
    m = re.fullmatch(r"mast:TESS/product/(tess\d+-s(\d{4})-(\d{4})(\d{4})(\d{4})(\d{4})-\d{4}-[a-z]_(?:fast-)?(?:lc|tp)\.fits)", uri)
    if m:
        return f"{PUBLIC}tess/public/tid/s{m[2]}/{m[3]}/{m[4]}/{m[5]}/{m[6]}/{m[1]}"
    # The public HLSP keys retain the path after mast:HLSP/, including
    # the release. Match the sector and all four groups of the TIC twice.
    if (re.fullmatch(r"mast:HLSP/qlp/(s[0-9]{4})/([0-9]{4})/([0-9]{4})/([0-9]{4})/([0-9]{4})/"
                     r"hlsp_qlp_tess_ffi_\1-\2\3\4\5_tess_v01_llc\.fits", uri)
            or re.fullmatch(r"mast:HLSP/tess-spoc/(s[0-9]{4})/target/([0-9]{4})/([0-9]{4})/([0-9]{4})/([0-9]{4})/"
                            r"hlsp_tess-spoc_tess_phot_\2\3\4\5-\1_tess_v1_(?:lc|tp)\.fits", uri)):
        return PUBLIC+"mast/hlsp/"+uri.removeprefix("mast:HLSP/")
    m = re.fullmatch(r"mast:KEPLER/url/missions/kepler/((?:lightcurves|target_pixel_files)/\S+)", uri)
    return f"{PUBLIC}kepler/public/{urllib.parse.quote(m[1])}" if m else None


def load(url, timeout=90, **more):
    """The body of one address, for a program that keeps no record of its questions. What is not the whole answer is an error, as if the network had made it."""
    done, body = Net().ask_now(dict(url=url, timeout=timeout, **more), "")
    if body is None and (done["status"] or 0) >= 400:
        raise urllib.error.HTTPError(url, done["status"], done.get("said") or done["error"], None, None)
    if body is None:
        raise OSError(f"{urllib.parse.urlsplit(url).hostname}: {done['error']}")
    return body


# ---- questions with known answers
def rows_(text):
    return list(csv.DictReader(io.StringIO(text)))


def tsv(text):
    lines = [x for x in text.splitlines() if x.strip() and not x.startswith("#")]
    return [dict(zip(lines[0].split("\t"), (c.strip() for c in x.split("\t")))) for x in after_rule(lines)]


GAIA, NEA = "https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY={q}", "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?format=csv&query={q}"
MAST = "https://mast.stsci.edu/api/v0/invoke?request={q}"
STAR = "SELECT source_id, ra, dec, parallax, pmra, pmdec, phot_g_mean_mag FROM {}.gaia_source WHERE source_id=5284517766615850752"
G700 = dict(parallax=(32.09, .05), pmra=(-102.7, .3), pmdec=(161.7, .3), phot_g_mean_mag=(12.07, .03), dec=(-65.5785, .001))
# (what, the question, how its answer is read, what has to stand there: a number with its room, or a word). All about TOI-700, looked up on 25 December 2026 and the same as in the answers kept from the days before
KNOWN = (
    ("Gaia DR4", question(GAIA, q=STAR.format("gaiadr4")), lambda t: rows_(t)[0], G700),
    ("Gaia DR3", question(GAIA, q=STAR.format("gaiadr3")), lambda t: rows_(t)[0], G700),
    ("the TESS catalogue", question(MAST, q=json.dumps(dict(service="Mast.Catalogs.Filtered.Tic", format="json", pagesize=10, page=1, params=dict(columns="*", filters=[dict(paramName="ID", values=["150428135"])])))), lambda t: json.loads(t)["data"][0],
     dict(ID="150428135", Tmag=(10.910, .01), Jmag=(9.469, .002), Kmag=(8.634, .002), plx=(32.098, .01), pmDEC=(161.8, .1), dec=(-65.5793, .001), Teff=(3480, 150), rad=(.42, .03))),
    ("the list of observations at MAST", question(MAST, q=json.dumps(dict(service="Mast.Caom.Filtered", format="json", pagesize=2000, page=1, params=dict(columns="obs_id,sequence_number,provenance_name,dataURL", filters=[dict(paramName="target_name", values=["150428135"]), dict(paramName="obs_collection", values=["TESS"])])))),
     lambda t: next(r for r in json.loads(t)["data"] if r["obs_id"] == "tess2020186164531-s0027-0000000150428135-0189-a_fast"), dict(sequence_number=(27, 0), provenance_name="SPOC", dataURL="mast:TESS/product/tess2020186164531-s0027-0000000150428135-0189-a_fast-lc.fits")),
    ("the sectors of TESS", question("https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={dec}", ra="97.09680", dec="-65.57930"), lambda t: json.loads(t)["results"][0], dict(sector="0001", camera="4", ccd="3")),
    ("the planets of the NASA Exoplanet Archive", question(NEA, q="select pl_name,pl_orbper,pl_rade from ps where pl_name='TOI-700 d' and default_flag=1"), lambda t: rows_(t)[0], dict(pl_orbper=(37.423, .01), pl_rade=(1.15, .1))),
    ("the candidates of the NASA Exoplanet Archive", question(NEA, q="select toi,tid,pl_orbper,pl_tranmid,pl_trandep,pl_trandurh from toi where toi=700.02"), lambda t: rows_(t)[0], dict(tid="150428135", pl_orbper=(37.4237, .01), pl_tranmid=(2458330.486, .05), pl_trandep=(740, 200), pl_trandurh=(3.37, .5))),
    ("ExoFOP", question("https://exofop.ipac.caltech.edu/tess/target.php?id={id}&json", id="150428135"), lambda t: dict((d := json.loads(t))["basic_info"], **d["coordinates"], **{m["band"]: m["value"] for m in d["magnitudes"]}), dict(tic_id="150428135", TESS=(10.910, .01), pm_dec=(161.8, .2))),
    ("VizieR", dict(question("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=II/246/out&-c={c}&-c.rs=5&-out=2MASS,Jmag,Kmag", c="97.0968-65.5793"), tables=["II/246/out"]), lambda t: tsv(t)[0], dict(Jmag=(9.469, .002), Kmag=(8.634, .002))),
    ("the dust", question("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust?locstr={ra}+{dec}+equ+j2000", ra="97.0968", dec="-65.5793"), lambda t: dict(ebv=re.search(r"<refPixelValueSandF>\s*([\d.]+)", t)[1]), dict(ebv=(.0576, .003))),
)


def known(net=None):
    """[(archive, OK | CHANGED | SILENT, what is wrong)]."""
    def one(k):
        what, ask, read, want = k
        for wait in (0, 30):    # one stumble changes nothing
            net.sleep(wait)
            done, body = net.ask_now(dict(ask, timeout=90, unsaved=True), "known")
            if body is None:
                return what, "SILENT", done["error"]
            try:
                got = read(body.decode(errors="replace"))
                wrong = [f"{n} is {str(got.get(n))[:60]} and should be {w[0] if isinstance(w, tuple) else w}" for n, w in want.items() if not (number(got.get(n)) is not None and abs(number(got.get(n))-w[0]) <= w[1] if isinstance(w, tuple) else str(got.get(n)) == w)]
            except (ValueError, KeyError, IndexError, TypeError, StopIteration, AttributeError) as exc:
                wrong = [f"it cannot be read any more ({type(exc).__name__}: {str(exc)[:80]})"]
            if not wrong:
                return what, "OK", ""
        return what, "CHANGED", "; ".join(wrong)
    net = net or Net()
    with ThreadPoolExecutor(5) as pool:
        return list(pool.map(one, KNOWN))


def daily(ask=known, hours=24):
    """The archives that give other answers than they should. Asked once a day on this computer, by whoever comes first, and again after an hour if one was silent."""
    path = HOME/"known.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            page = json.loads(f.read() or "{}")
        except ValueError:
            page = {}
        rows = page.get("rows") or []
        if time.time()-page.get("at", 0) > (1 if any(s != "OK" for _, s, _ in rows) else hours)*3600:
            rows = ask()
            f.seek(0), f.truncate(), f.write(json.dumps(dict(at=time.time(), day=now(), rows=rows), indent=1)), f.flush()
    return [(w, why) for w, s, why in rows if s == "CHANGED"]


# ---- what each one did lately
WHO = {routes.CHINA: "VizieR, China-VO (2MASS control and verified whole tables)",
       "vizier.cfa.harvard.edu": "VizieR, the copy at Harvard: published catalogues", "vizier.idia.ac.za": "VizieR, the copy in South Africa: some catalogues are missing there", "vizier.cds.unistra.fr": "VizieR, at home in Strasbourg", "simbad.cds.unistra.fr": "SIMBAD: which papers name the star",
       "simbad.u-strasbg.fr": "SIMBAD at its older address", "simbad.cfa.harvard.edu": "SIMBAD, the copy at Harvard", "simbad.harvard.edu": "the same copy without encryption, often overloaded", "simbad.idia.ac.za": "SIMBAD, the copy in South Africa (IDIA)", "cds.unistra.fr": "the names of stars (Sesame). The TESS catalogue, ExoFOP and Gaia have them too", "cdsweb.u-strasbg.fr": "the names of stars (Sesame) at its older address",
       "mast.stsci.edu": "MAST: light curves, images and the TESS catalogue", "exofop.ipac.caltech.edu": "ExoFOP: notes, images and spectra of candidates", "exoplanetarchive.ipac.caltech.edu": "NASA Exoplanet Archive", "gea.esac.esa.int": "Gaia",
       "archive.gemini.edu": "the archive of the Gemini telescopes: what was observed there. Its images of candidates are at ExoFOP", "atlas.obs-hp.fr": "the spectra of SOPHIE and ELODIE", "koa.ipac.caltech.edu": "the archive of the Keck telescopes", "archive.eso.org": "the archive of ESO",
       "spectroscopy-webapp-pg.obsuksprd2.unige.ch": "DACE (University of Geneva): public high-resolution spectra",
       "neid.ipac.caltech.edu": "the spectra of NEID", "archives.ia2.inaf.it": "the archive of the Italian telescope on La Palma", "ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca": "the Canadian archive", "api.openalex.org": "OpenAlex: papers", "api.semanticscholar.org": "Semantic Scholar: papers",
       "api.datacite.org": "DataCite: papers, data and all catalogues of VizieR", "export.arxiv.org": "the search of arXiv", "oaipmh.arxiv.org": "the OAI-PMH metadata harvest of arXiv", "arxiv.org": "the papers of arXiv", "zenodo.org": "Zenodo", "www.ebi.ac.uk": "Europe PMC: papers", "ntrs.nasa.gov": "the reports of NASA", "api.archives-ouvertes.fr": "HAL: papers",
       "irsa.ipac.caltech.edu": "the dust on the line of sight", "argonaut.skymaps.info": "the dust by distance", "gh": "GitHub", "gh_code": "the code on GitHub", "api.crossref.org": "Crossref: the notes of the AAS"}


def lately(folder=None, at=None):
    """[(archive, state, what is known)], the ones with trouble first."""
    at, out, health = at or time.time(), [], Health(folder or HOME/"hosts")
    for p in sorted(health.folder.glob("*.json")) if health.folder.is_dir() else []:
        try:
            page = json.loads(p.read_text() or "{}")
        except ValueError:
            continue
        if p.name.endswith(".last.json") or not page:
            continue
        name = p.name[:-5]
        name = next((w for w in WHO if re.sub(r"[^A-Za-z0-9.]", "_", w) == name), name)
        good, bad = page.get("good"), page.get("bad")
        last = f"last good answer {day(good)}" if good else "no good answer since this is written down"
        if not bad:
            out.append((2, name, "answers", last))
        elif at-bad < 3600:
            out.append((1, name, "stumbles", f"{page['no']} questions in vain in the last hour: {page['said']}. {last}"))
        else:
            out.append((0, name, "refuses" if health.shut(page) else "silent", f"since {day(bad)}, {page['no']} questions in vain: {page['said']}. {last}"))
    return [x[1:] for x in sorted(out)]


def main():
    import asks as _asks
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ask", action="store_true", help="look at the front page of each archive that does not answer")
    ap.add_argument("--check", action="store_true", help="the questions with known answers")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--asks-dir", type=Path, default=None, help="override shared asks directory (default /mnt/storage/autolab/asks)")
    sub = ap.add_subparsers(dest="cmd")

    p_aside = sub.add_parser("aside", help="set an archive aside globally until DAY")
    p_aside.add_argument("name", help="archive host name (e.g. archive.eso.org)")
    p_aside.add_argument("--until", required=True, help="UTC day or duration (YYYY-MM-DD, 24h, 2d, tomorrow)")
    p_aside.add_argument("--why", default="", help="reason for setting aside")

    p_back = sub.add_parser("back", help="bring a set-aside or backed-off archive back online")
    p_back.add_argument("name", help="archive host name")

    p_stat = sub.add_parser("status", help="one-query star completeness check")
    p_stat.add_argument("slug", nargs="?", help="star slug (omit for summary of all queued stars)")

    p_dmn = sub.add_parser("daemon", help="run per-archive askers and star assembler")
    p_dmn.add_argument("--once", action="store_true", help="drain currently queued work once and exit")
    p_dmn.add_argument("--stop-file", type=Path, default=None, help="stop cleanly when this file appears")
    p_dmn.add_argument("--hosts", default="", help="comma-separated subset of hosts to serve")
    p_dmn.add_argument("--no-batch", action="store_true", help="disable multi-star batching")
    p_dmn.add_argument("--seed", type=Path, default=None, help="seed baseline latency quantiles from JSON")

    a = ap.parse_args()
    if a.check:
        got = known()
        for what, state, why in got:
            print(f"{state:8} {what}"+(f": {why}" if why else ""))
        return 1 if any(s == "CHANGED" for _, s, _ in got) else 2 if any(s == "SILENT" for _, s, _ in got) else 0

    db = _asks.AsksDB(a.asks_dir)
    if a.cmd == "aside":
        until_ts = _asks.parse_until(a.until)
        db.aside(a.name, until_ts, a.why)
        until_s = datetime.datetime.fromtimestamp(until_ts, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        print(f"aside {a.name} until {until_s}" + (f": {a.why}" if a.why else ""))
        return 0
    if a.cmd == "back":
        db.back(a.name)
        print(f"back {a.name}")
        return 0
    if a.cmd == "status":
        if a.slug:
            st = db.star_status(a.slug)
            print(json.dumps(st, indent=1) if a.json else f"{st['slug']:20s} complete={st['complete']} status={st['status']} req_wait={st['waiting_req']} req_fail={st['failed_req']} opt_wait={st['waiting_opt']}")
        else:
            all_st = db.all_star_statuses()
            if a.json:
                print(json.dumps(all_st, indent=1))
            else:
                done_n = sum(1 for v in all_st.values() if v["complete"])
                print(f"{len(all_st)} stars in asks.sqlite: {done_n} complete, {len(all_st)-done_n} waiting")
        return 0
    if a.cmd == "daemon":
        if a.seed and a.seed.is_file():
            db.seed_baselines(a.seed)
        import prior as _prior
        disp = _asks.Dispatcher(db, stop_file=a.stop_file, batching=not a.no_batch, assemble_cb=_prior.assemble_ready)
        if a.once:
            _prior.prepare_queued_stars(db)
            hosts = [x.strip() for x in a.hosts.split(",") if x.strip()] or None
            stats = disp.drain_all(hosts=hosts)
            _prior.assemble_ready(db)
            print(json.dumps(stats))
        else:
            disp.assemble_cb = None
            _prior.serve_stars(db, disp._should_stop)
            disp.serve_forever()
        return 0

    metrics = db.host_metrics()
    if a.json:
        out = [dict(m, archive=m["host"], what=WHO.get(m["host"])) for m in metrics]
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    if metrics:
        print(_asks.format_table(metrics))
        if a.ask:
            for m in metrics:
                name = m["host"]
                if m["state"] in ("backing_off", "shut", "slow") and "." in name:
                    try:
                        status, _, _, body = send_(f"https://{name}/", timeout=25)
                        text = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", body[:60000].decode(errors="replace"))
                        print(f"  {name} front page (HTTP {status}): {' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', text)).split())[:300]}")
                    except Exception as exc:
                        print(f"  {name} front page does not come: {type(exc).__name__}: {exc}"[:200])
        return 0
    rows = lately()
    for name, state, why in rows:
        print(f"{state:9} {name:36} {why}" if state != "answers" else f"{state:9} {name:36} {WHO.get(name, '')}")
        if state != "answers" and WHO.get(name):
            print(f"{'':47}{WHO[name]}")
        if a.ask and state != "answers" and "." in name:
            try:
                status, _, _, body = send_(f"https://{name}/", timeout=25)
                text = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", body[:60000].decode(errors="replace"))
                print(f"{'':47}its front page (HTTP {status}): {' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', text)).split())[:300]}")
            except Exception as exc:
                print(f"{'':47}its front page does not come: {type(exc).__name__}: {exc}"[:200])
    if not rows:
        print("Nothing was asked on this computer yet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
