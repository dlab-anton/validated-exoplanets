"""First public days and candidate-only rows. The year in a citation can be later."""
import csv
import hashlib
import math
import re
from collections import defaultdict
from datetime import date
from functools import cache
from pathlib import Path

DATES = Path(__file__).with_name("listing_dates.csv")
CANDIDATES = DATES.with_name("k2_candidates.csv")


def same_period(listed, measured):
    try:
        return float(measured) > 0 and abs(float(listed) / float(measured) - 1) < .002
    except (TypeError, ValueError):
        return False


@cache
def papers():
    with DATES.open(encoding="utf-8") as f:
        return {r["url"].split("/")[-1]: r for r in csv.DictReader(f)}


@cache
def catalogs():
    return {r["table"].split("?-source=")[1].rsplit("/", 1)[0]: r
            for r in papers().values() if "?-source=" in r["table"]}


def catalog(part):
    m = re.search(r"\bJ/[^/]+/[^/]+/[^/:\s]+", part)
    return catalogs().get(m[0]) if m else None


def vizier_day(part, year):
    """The day on which the paper of this VizieR catalogue became public, if I read it in the original; else the year it is cited by."""
    m = re.search(r"\bJ/[^/]+/[^/]+/[^/:\s]+", part)
    return next((r["day"] for r in papers().values() if m and r["who"].endswith(f"(VizieR {m[0]})")), year)


def public_day(who, when, hits=()):
    """Use a verified paper date or the row date. Disambiguate author-years by signal."""
    if "Zenodo record" in (who or "") or "GitHub" in (who or ""):
        return when
    name = (who or "").split(" (VizieR")[0]
    if aid := re.search(r"arXiv:(\d{4}\.\d+)", name, re.I):
        if paper := papers().get(aid[1]):
            return paper["day"]
    days = {r["day"] for r in papers().values() if r["who"] == name}
    if len(days) == 1:
        return next(iter(days))
    if when and len(str(when)) >= 10:
        return when
    return min((h["when"] for h in hits if h["who"] == name and h.get("when")
                and not h.get("is_copy") and not h.get("date_uncertain")
                and (not days or h["when"] in days)), default=when)


def iso(value):
    try:
        return date.fromisoformat(str(value)[:10]).isoformat()
    except ValueError:
        return ""


def exofop_day(row, ctoi, seen=""):
    """Return (day, precision, evidence field). Never reinterpret an edit as creation."""
    fields = {k.strip().lower().replace(" ", "_"): v for k, v in row.items()}
    exact = (("ctoi_created", "date_created") if ctoi else
             ("date_toi_alerted_(utc)", "date_toi_alerted", "toidate1", "toi_created"))
    for key in exact:
        if when := iso(fields.get(key)):
            return when, "exact", key
    limits = [(iso(fields.get(k)), k) for k in ("ctoi_lastmod", "date_modified", "lastmod",
                                                "date_toi_updated_(utc)", "rowupdate", "cdate", "ctoi_date")]
    when, field = min(((d,k) for d,k in limits if d),default=(iso(seen),"shelf observation"))
    return when, "upper limit", field


def row_day(row):
    if not row.get("toi") and any(k.lower() in ("ctoi", "ctoi_created", "ctoi created", "ctoi lastmod", "cdate", "cuser") for k in row):
        when, precision, _ = exofop_day(row, True)
        return when if precision == "exact" else ""
    for key in ("listed_on", "date_created", "toidate1", "toi_created", "Date TOI Alerted (UTC)",
                "Date TOI Alerted", "koi_created", "koi_date", "KOI Created"):
        if when := iso(row.get(key)):
            return when
    return ""


def unversioned(file):
    """The name of a file without the number of the edition in it: tool-v1.2.0.zip and tool-v1.10.0.zip are one file in two editions."""
    return re.sub(r"(?i)(?<![a-z0-9])v\d+(?:\.\d+)*(?![a-z0-9])|(?<![\d.])\d+\.\d+\.\d+(?!\d)", "#", file)


def earlier_files(files, key, own=()):
    """The files of an earlier version that can hold the same rows: the one of this name, else those of this name in another edition,
    else the tables and texts that the later version (its files are own) no longer has: candidates.csv became tier_1_candidates.csv."""
    import prior
    here = {unversioned(f) for f in own}
    return ([f for f in files if f[0] == key] or [f for f in files if unversioned(f[0]) == unversioned(key)]
            or [f for f in files if own and unversioned(f[0]) not in here and f[0].lower().rsplit(".",1)[-1] in prior.TEXT | prior.PACKED
                and not REJECTED.fullmatch(f[0].lower().rsplit("/",1)[-1].rsplit(".",1)[0])])


def zenodo_day(db, part, pairs, period, checksum=None):
    """The day of one already matched file row: that of the first version of the record in which it stands. An earlier version that nobody could read proves nothing."""
    rid, _, key = part.partition("/")
    # Archived prior rows retain a member path and line inside the deposit.
    # Only the enclosing upload has a checksum in Zenodo's version history.
    if ".zip/" in key:
        key = key.partition(".zip/")[0]+".zip"
    row = db.execute("SELECT concept,version,checksum FROM files WHERE record=? AND file=?",
                     (rid,key)).fetchone()
    if not row and key=="record.md":
        dep = db.execute("SELECT created,publication_date FROM records WHERE record=?",(rid,)).fetchone()
        if dep:
            # Metadata can be edited later. Neither date proves that a particular mention was present.
            return "", "upper limit", f"https://zenodo.org/records/{rid} (editable summary)"
    if not row or (checksum and checksum != row[2]):
        return "", "upper limit", f"missing file proof for {part}"
    cid, version, current = row
    unresolved = False
    expected = 1
    files = defaultdict(list)
    for old, *file in db.execute("SELECT f.record,f.file,f.checksum,f.size,d.parsed FROM files f LEFT JOIN downloads d USING(checksum) WHERE f.concept=?",(cid,)):
        files[old].append(file)
    for old, created, pub, number in db.execute("SELECT record,created,publication_date,version FROM records WHERE concept=? AND version<=? ORDER BY version",(cid,version)).fetchall():
        if number != expected:
            unresolved = True
        expected = number+1
        found = None
        for file, digest, size, parsed in earlier_files(files[old], key, [f[0] for f in files[rid]]):
            if digest == current or any(same_period(p,period) for kind,ident in pairs for p, in db.execute(
                    "SELECT period FROM signals WHERE checksum=? AND star=?",(digest,kind+" "+ident))):
                found = file, digest
                break
            if size >= 200_000_000 or not parsed or not pairs or not period:
                unresolved = True
        if not found:
            continue
        when = max(iso(created),iso(pub)) if iso(created) else ""
        address = "https://zenodo.org/records/{}/files/{} {}".format(old, *found)
        if unresolved or not when:
            return when, "upper limit", address+" (earlier file unresolved)"
        return when, "exact", address
    return "", "upper limit", f"missing version history for {part}"


def pc_hits(db, pairs, period, epoch=None):
    """Explicit PC labels only. Apply the phase test when an epoch is available."""
    import math
    for kind, ident in pairs:
        if kind != "tic":
            continue
        for p,t,duration,line,key,digest in db.execute("""
            SELECT p.period,p.epoch,p.duration,p.line,f.file,f.checksum
            FROM pc p JOIN files f USING(checksum) WHERE p.star=? AND f.record='17707413'""",("tic "+ident,)):
            if abs(p/period-1) > .005:
                continue
            if epoch is None:
                if not same_period(p,period):
                    continue
            elif abs(math.remainder(t-epoch,period))>duration/2:
                continue
            part = "17707413/"+key
            when, precision, ref = zenodo_day(db,part,pairs,p,digest)
            yield dict(source="zenodo_files", who="Martinho and Valizadegan in Zenodo record 17707413",
                       level="CANDIDATE", disposition="PC", epoch_check="match" if epoch is not None else "unknown",
                       when=when, precision=precision, date_source=ref, place=f"{part}:{line}", part=part,
                       url="https://zenodo.org/records/17707413", period=str(p), relation="same",
                       is_copy=False, date_uncertain=precision!="exact", question="",
                       excerpt=f"TIC {ident} PC P={p} epoch={t} duration={duration} d")


@cache
def index():
    rows = defaultdict(list)
    blocks = defaultdict(list)
    with CANDIDATES.open(encoding="ascii") as f:
        next(f)
        for line in f:
            aid, epic, period = line.rstrip().split(",")
            rows[epic].append((papers()[aid], period))
            blocks[aid].append(line)
    for aid, paper in papers().items():
        if not paper["table"]:
            continue
        digest = hashlib.sha256("".join(blocks[aid]).encode()).hexdigest()
        if digest != paper["rows_sha256"] or len(blocks[aid]) != int(paper["rows"]):
            raise ValueError(f"{CANDIDATES}: damaged rows for {aid}")
    return rows


def k2_hits(pairs, period):
    """Rows of candidate tables in the source files of dated papers: EPIC stars, and TIC stars where the row says so."""
    for kind, number in pairs:
        if kind not in ("epic", "tic"):
            continue
        star = f"{kind.upper()} {number}"
        for paper, value in index().get(number if kind=="epic" else star, ()):
            if same_period(value, period):
                yield dict(source="k2_candidates", who=paper["who"], when=paper["day"],
                           place=f"{paper['table']} {star} P={value}", part=paper["table"],
                           url=paper["url"], period=value, relation="same", is_copy=False,
                           date_uncertain=False, date_source=paper["url"], question="",
                           excerpt=f"{star} P={value} d")


# Posts of volunteers on Zooniverse. talk_posts.py adds them, with the numbers of the post itself.
POSTS = DATES.with_name("talk_posts.csv")


@cache
def posts():
    with POSTS.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def posted_period(told, period):
    """A volunteer may give a period with few digits, so all that its last digit leaves open is the same."""
    return same_period(told, period) or abs(float(told)-float(period)) <= .5*10**-len(told.partition(".")[2])


def post_hits(pairs, period):
    for r in posts():
        kind, number = r["star"].lower().split()
        if (kind, number) in pairs and posted_period(r["period_days"], period):
            yield dict(source="talk_posts", who=f"{r['who']} on Zooniverse", when=r["day"], level=r["level"],
                       place=f"{r['url'].split('=')[-1]} {r['star']} P={r['period_days']}", part="talk_posts",
                       url=r["url"], period=r["period_days"], relation="same", is_copy=False, date_uncertain=False,
                       date_source=f"post of {r['day']}", question="", checksum=r["sha256"],
                       excerpt=f"{r['star']} P={r['period_days']} d, epoch {r['epoch_bjd'] or 'not given'}")


# Public creation metadata. A fork has its own clock, independent of its parent.
REPOSITORIES = DATES.with_name("repos_created.csv")


@cache
def repositories():
    with REPOSITORIES.open(encoding="utf-8") as f:
        return {r["repo"].lower(): iso(r["created_at"]) for r in csv.DictReader(f)
                if iso(r["created_at"])}


@cache
def ctoi_days():
    """The day on which ExoFOP gave out a CTOI number, as its page of the star told it. The list that it gives out has only the last change."""
    with DATES.with_name("ctoi_created.csv").open(encoding="utf-8") as f:
        return {r["ctoi"].removeprefix("CTOI-"): r["created"] for r in csv.DictReader(f)}


def creation(hit, db):
    url = hit.get("url") or ""
    repo = re.search(r"github\.com/([^/]+/[^/#?]+)", url, re.I)
    if repo:
        return repositories().get(repo[1].lower().removesuffix(".git"), ""), repo[1]
    if db is not None and hit["source"].removeprefix("prior.json:") in ("zenodo_files", "zenodo", "raven"):
        # zenodo_day may have traced the file back to a different version.
        version = re.search(r"zenodo.org/records/(\d+)/files/", hit.get("date_source") or "")
        rid = version[1] if version else hit["part"].partition("/")[0]
        row = db.execute("SELECT created FROM records WHERE record=?", (rid,)).fetchone()
        if row:
            return iso(row[0]), "Zenodo " + rid
    return "", ""


def designation(fields):
    """Only an explicit signal identifier, never a star number or a prose mention."""
    for key in ("ctoi", "toi", "kepoi_name", "koi", "target_ref", "name", "object_name", "pl"):
        value = str(fields.get(key) or "").upper().strip()
        match = re.fullmatch(r"(CTOI|TOI|KOI|K|TIC)?[ _-]*0*(\d+\.\d+)", value)
        if match:
            family = match[1] or key.upper()
            if key == "ctoi" and family == "TIC":
                family = "CTOI"
            if family in ("K", "KEPOI_NAME"):
                family = "KOI"
            if family in ("KOI", "TOI", "CTOI"):
                return family+"-"+match[2]
    return ""


def numbered(text, period):
    """The KOI or TOI number that stands directly before this period in a row of a paper's text."""
    found = {f"{kind}-{int(star)}.{planet}" for kind, star, planet, told in
             re.findall(r"\b(KOI|TOI)[- ]?0*(\d+)\.(\d\d)[ \t|&,;$]{1,4}(\d+\.\d+)", text) if same_period(told, period)}
    return found.pop() if len(found)==1 else ""


def phase(fields, epoch, period):
    """Compare absolute epochs only where units and the transit window are known."""
    fields = {k.lower(): v for k,v in fields.items()}
    try:
        t = float(fields.get("epoch_bjd") or fields.get("pl_tranmid") or fields.get("epoch"))
        duration = float(fields.get("duration_hours") or fields.get("pl_trandur"))
        if not (epoch and t >= 2400000 and epoch >= 2400000 and 0 < duration < period*24):
            return "unknown"
        return "match" if abs(math.remainder(t-epoch, period)) <= duration/48 else "different"
    except (TypeError, ValueError):
        return "unknown"


# A file whose own name says that its author put the signals in it aside: rejected, rejected_leads, dropped_after_vetting, negatives.
# A table of probabilities, false_positive_probability, is none.
REJECTED = re.compile(r"(?:rejected|rejects|dropped_after|negatives|(?:toi_)?false_positives|false_alarms)(?:_.*)?")

# The tables in which the Bayesian Exoplanets catalogue keeps binaries and signals that it took out of its lists of planets.
ASIDE = re.compile(r"tess_ebs|eb_.*|tois_new_dropped.*|tois_retired|tois_removed_low_transit|manual_exclusions")


def table_facts(source, part, fields):
    """Read table identity and coded dispositions. Unknown signals retain credit."""
    src = source.removeprefix("prior.json:")
    fields = {k.lower().strip(): v for k,v in fields.items()}
    table = part.lower().split(":")[0].removesuffix(".gz")
    file = table.rsplit("/",1)[-1].split(".")[0]
    disp = next((str(fields[k]).upper().strip() for k in
                 ("koi_disposition", "disposition", "disp", "tfopwg_disp", "tfopwg disposition",
                  "toi_disposition", "vetting_status", "modellabel", "classification", "class", "label", "status")
                 if fields.get(k)), "")
    facts = {}
    if table.startswith("j/aj/170/216/fig3") and str(fields.get("name",""))[:1].isdigit():
        fields["toi"] = fields["name"]
    if number := designation(fields):
        facts["designation"] = number
    elif star := next((f"{k.upper()}-{int(v)}" for k in ("koi", "toi") if (v := str(fields.get(k) or "").strip()).isdigit()), ""):
        facts["star_number"] = star
    if disp:
        facts["disposition"] = disp
    if src == "encyclopaedia" and re.fullmatch(r"[12]\d{3}", year := str(fields.get("discovered") or "").strip()):
        facts["collection_year"] = year
    if src in ("stars", "star_list", "targets") or file in ("stars","star_list","target_list","stars_only"):
        return dict(level=None)
    if (src == "mission_tce" or file.startswith(("all_signals","false_alarm_classifier_table"))
            or "_unk_tces_" in file or (file=="search" and ".peaks." in part)
            or REJECTED.fullmatch(file) or "bayesianexoplanets" in src+part.lower() and ASIDE.fullmatch(file) or any(str(fields.get(k) or "").upper().strip() in ("REJECT","REJECTED") for k in ("decision","verdict"))
            or file in ("tce","tces","raw_peaks","threshold_crossing_events","triage")
            or table.startswith("j/apj/812/46/table1")
            or disp in ("FP","FA","FALSE POSITIVE","FALSE ALARM","FALSE_POSITIVE","FALSE_ALARM",
                        "REJECTED","FAIL","FAILED","FALSE","EB","NTP","BEB","NOT PLANET",
                        "UNCLASSIFIED","UNGRADED","TCE","NON-PC","NON_PC")
            or ("modellabel" in fields and disp in ("","UNK","UNKNOWN","NTP","AFP"))):
        return dict(facts, level="SEEN")
    if src in ("nea_ps","nea_comp") or (src in ("nea_k2","papers_vizier","papers_arxiv",
            "viz_kepler","viz_tess","publications") and disp in ("VALIDATED","CONFIRMED","CP")):
        return dict(facts, level="VALIDATED")
    known = (src in ("nea_koi","nea_koi25","nea_toi","exofop_toi","exofop_ctoi","k2_candidates","nea_k2")
             or disp in ("PC","CANDIDATE","PLANET CANDIDATE","KP","CP")
             or file.startswith(("candidates_", "planet_candidates", "nsfp09_table"))
             or file == "candidates" or table.startswith("candidates/"))
    return dict(facts, level="CANDIDATE", **({} if known else {"assumed": True}))
