"""First public days and candidate-only rows. The year in a citation can be later."""
import csv
import hashlib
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


def public_day(who, when, hits=()):
    """Use a verified paper date or the row date. Disambiguate author-years by signal."""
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


def row_day(row):
    for key in ("listed_on", "ctoi_created", "date_created", "CTOI Created", "cdate", "toidate1",
                "toi_created", "Date TOI Alerted (UTC)", "Date TOI Alerted",
                "koi_created", "koi_date", "KOI Created", "date"):
        if row.get(key):
            try:
                return date.fromisoformat(str(row[key])[:10]).isoformat()
            except ValueError:
                continue
    return ""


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
    for kind, epic in pairs:
        if kind != "epic":
            continue
        for paper, value in index().get(epic, ()):
            if same_period(value, period):
                yield dict(source="k2_candidates", who=paper["who"], when=paper["day"],
                           place=f"{paper['table']} EPIC {epic} P={value}", part=paper["table"],
                           url=paper["url"], period=value, relation="same", is_copy=False,
                           date_uncertain=False, date_source=paper["url"], question="",
                           excerpt=f"EPIC {epic} P={value} d")
