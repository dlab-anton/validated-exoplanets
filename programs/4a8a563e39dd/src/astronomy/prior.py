"""Has anybody written about this planet candidate before? One search of everything that is open, for every star the same.

Earlier an agent wrote a new search for each star. A refusal, a timeout or a query in the wrong syntax then became "no hits",
and a paper said that nothing was found. Here every source ends in exactly one of five states, made in one place, decide():

  FOUND                 something about this star came back
  NOTHING               the answer was complete and empty, and the control star came back with its known entry in the same run,
                        by the same function and the same kind of question
  NOT REACHED           no answer, or one that cannot be trusted, with the reason
  NOT ANSWERED IN FULL  there is more than was read
  CANNOT HOLD IT        this star cannot be in there, with the reason

Lists are downloaded whole once a day and searched here. The rest is asked per star, side by side, with a pause for each host.
What comes from the web is data. It is never run and never obeyed. Runs on the host, where the network is.
"""
import argparse
import contextlib
import csv
import datetime
import decimal
import fcntl
from functools import lru_cache
import gzip
import html
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tarfile
import threading
import time
import urllib.parse
import xml.etree.ElementTree as ET
import collections
import zipfile
import zlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from multiprocessing import get_context

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import passage_files
import verdict as vd
import archives
from archives import after_rule, now, number, question
import cited
import code_files
import code_rows
import columns
import table_words
import pointers
import questions
import zenodo_files
import small_lists
import listing_dates
import own

HOME = archives.home_dir(HERE.parent.parent)
STATES = ("FOUND", "NOTHING", "NOT REACHED", "NOT ANSWERED IN FULL", "CANNOT HOLD IT")
AGREE = 3.    # arcseconds two sources may differ in the place of one star, its proper motion counted
SAMEDAY = 6*3600    # seconds between the question about the star and the one about the control star
AROUND = 300    # characters of a text kept on each side of a name
RATIOS = ((1, "the same period"), (.5, "half the period"), (2, "twice the period"), (1/3, "a third of the period"), (3, "three times the period"))


# ---- names of stars
# Every character is replaced by exactly one other, so that a place in the cleaned text is the same place in the text itself.
CLEAN = {**{ord(c): "-" for c in "‐‑‒–—−﹣－"}, **{ord(c): " " for c in "      ​­﻿"}}
GAP = r"(?:\\[,;! ]|[\s~$\\{}_=:\"'#*|-]){0,7}"
STARS = "And Ant Aps Aqr Aql Ara Ari Aur Boo Cae Cam Cnc CVn CMa CMi Cap Car Cas Cen Cep Cet Cha Cir Col Com CrA CrB Crv Crt Cru Cyg Del Dor Dra Equ Eri For Gem Gru Her Hor Hya Hyi Ind Lac Leo LMi Lep Lib Lup Lyn Lyr Men Mic Mon Mus Nor Oct Oph Ori Pav Peg Per Phe Pic Psc PsA Pup Pyx Ret Sge Sgr Sco Scl Sct Ser Sex Tau Tel Tri TrA Tuc UMa UMi Vel Vir Vol Vul".split()
NAME = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"(?P<kind>(?i:TIC)(?:[\s_-]?(?i:ID))?s?|(?i:C?TOI)(?:[\s_-]?(?i:ID))?s?|(?i:KOI)s?|(?i:KIC)(?:[\s_-]?(?i:ID))?|(?i:kepid)|(?i:EPIC)(?:[\s_-]?(?i:ID))?)"+GAP+r"0*(?P<no>\d{1,11})(?!\d)"
    r"|(?P<koi>K0*(?P<koino>[1-9]\d{0,4})(?=\.\d\d(?!\d)))"
    r"|(?P<gaia>(?i:gaia)[\s_-]{0,2}(?:E?DR\d)?"+GAP+r"(?:source[\s_-]?id"+GAP+r")?(?P<gaiano>\d{9,19})(?!\d))"
    r"|(?P<mass>(?:2MASS|TWOMASS)?[\s-]?J?(?P<massno>\d{8}[+-]\d{7})(?!\d))"
    r"|(?P<tyc>TYC[\s-]{0,2}0*(?P<tycno>\d{1,4}-\d{1,5}-\d)(?!\d))"
    r"|(?P<bd>(?P<bdkind>BD|CD|CPD)[\s~$]{0,2}(?P<bdno>[+-]\s?\d\d(?:[\s~d°]{1,3})0*\d{1,5})(?!\d))"
    r"|(?P<cat>(?P<catkind>(?:HD|HIP|GJ|SAO|NLTT|LTT|LHS|WASP|HATS|KELT|Kepler|TRAPPIST|NGTS)(?=\d)|(?:HD|HIP|HR|SAO|GJ|Gl|Gliese|LHS|LTT|NLTT|WASP|HAT-P|HATS|HAT|TrES|XO|KELT|KPS|MASCARA|NGTS|Qatar|CoRoT|TRAPPIST|K2|Kepler|WD|Wolf|Ross|PPM|SPECULOOS|LP|L|G|WTS|OGLE-TR)(?=[\s~\\$-]))(?:[\s~-]|\\,|\$-\$){0,3}0*(?P<catno>\d{1,7}(?:-\d{1,4})?)(?![\d]))"
    r"|(?P<con>(?P<condes>V\d{3,4}|[A-Z]{1,2}|\d{1,3}|alf|bet|gam|del|eps|zet|eta|tet|iot|kap|lam|mu\.?|nu\.?|ksi|omi|pi\.?|rho|sig|tau|ups|phi|chi|psi|ome)[\s~](?P<constar>"+"|".join(STARS)+r")(?![A-Za-z]))"
    r"|(?P<bare>(?<![\d.])(?P<bareno>\d{7,19})(?!\d|\.\d{3,}|[+-]\d{7}))"
    r")")
PLANET = re.compile(r"\.(\d\d?)(?!\d)|[\s~]{0,2}([b-i])(?![A-Za-z0-9'’])")
NUMBERED = dict(TIC="TIC", CTOI="TIC", KIC="KIC", KEPID="KIC", EPIC="EPIC", KOI="KOI", TOI="TOI")


def names_in(text):
    return list(_names(text))


def _names(text):
    """Every name of a star in a text, in one spelling: (name, planet, begin, end). Two names are the same star only if they are equal,
    so TOI-71 is never seen in TOI-714 and a number never inside a longer one. A number without a catalogue in front of it is "# number"."""
    clean = text.translate(CLEAN)
    for m in NAME.finditer(clean):
        kind, end = m.lastgroup, m.end()
        if m["kind"]:
            head = re.sub(r"(?i)[\s_-]?ids?$|s$", "", m["kind"]).upper()
            key = f"{'TIC' if head == 'TOI' and len(m['no']) > 6 else NUMBERED.get(head, head)} {m['no']}"
        elif m["koi"]:
            key = f"KOI {m['koino']}"
        elif m["gaia"]:
            key = f"GAIA {m['gaiano']}"
        elif m["mass"]:
            key = f"2MASS {m['massno']}"
        elif m["tyc"]:
            key = "TYC "+"-".join(str(int(x)) for x in m["tycno"].split("-"))
        elif m["bd"]:
            sign, zone, no = re.fullmatch(r"([+-])\s?(\d\d)\D+(\d+)", m["bdno"]).groups()
            key = f"{m['bdkind']} {sign}{zone} {int(no)}"
        elif m["cat"]:
            key = f"{dict(GL='GJ', GLIESE='GJ').get(m['catkind'].upper(), m['catkind'].upper())} {m['catno']}"
        elif m["con"]:
            key = f"{m['condes'].rstrip('.')} {m['constar']}"
        else:
            key = f"GAIA {m['bareno']}" if len(m["bareno"]) > 14 else f"# {m['bareno'].lstrip('0')}"
        after = PLANET.match(clean, end)
        yield key, (after[1] or after[2]) if after and kind != "gaia" else "", m.start(), after.end() if after and kind != "gaia" else end


def keys_of(names):
    """What to look for: each name in one spelling, and its number alone where a table may give no more than that."""
    out = {k for n in names for k, _, _, _ in names_in(n) if not k.startswith("# ") and (not k.startswith("GAIA ") or "gaia" in n.lower())}    # other surveys have long numbers too
    return out | {"# "+k.split()[1] for k in out if k.split()[0] in ("TIC", "KIC", "EPIC") and len(k.split()[1]) > 6}


# ---- places in the sky
def angle(x, hours=False):
    """Degrees, from a number or from hours or degrees with minutes and seconds."""
    plain = number(x)
    if plain is not None:
        return plain
    m = re.fullmatch(r"\s*([+-]?)(\d{1,3})[:\sh°d]+(\d{1,2})[:\sm']+(\d{1,2}(?:\.\d*)?)[s\"]?\s*", str(x or ""))
    if not m:
        return None
    value = (int(m[2])+int(m[3])/60+float(m[4])/3600)*(15 if hours else 1)
    return -value if m[1] == "-" else value


def between(ra, dec, ra2, dec2):
    """Arcseconds between two places."""
    a, d, e = (math.radians(x) for x in (ra2-ra, dec, dec2))
    s = math.sin((e-d)/2)**2+math.cos(d)*math.cos(e)*math.sin(a/2)**2
    return math.degrees(2*math.asin(min(1, math.sqrt(s))))*3600


def moved(place, year):
    """Where a star with a known proper motion was in another year."""
    t = (year-(place.get("year") or 2000))/3.6e6
    dec = place["dec"]+(place.get("pmdec") or 0)*t
    return (place["ra"]+(place.get("pmra") or 0)*t/max(.01, math.cos(math.radians(place["dec"])))) % 360, max(-90, min(90, dec))


def apart(who, ra, dec, years=None):
    """The smallest distance in arcseconds between the star and a place given for an unknown year. A catalogue seldom says which year its place is for."""
    fast = math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)
    steps = [years] if years else [1991+i for i in range(36)] if fast > 20 else [2000, 2008, 2016]
    return min(between(*moved(who, y), ra, dec) for y in steps)


# ---- the net: archives.py asks, for all programs. Here a question can be put ahead of time, and the lists on this computer answer like an archive
class Net(archives.Net):
    def __init__(self, folder=None, send=None, sleep=time.sleep, keep=None, asks_db=None):
        super().__init__(folder, send, sleep, keep, asks_db)
        self.shelf, self.ahead = None, {}

    def look(self, ask, who):
        return (self.shelf or Shelf()).look(ask, who)

    def bring(self, ask, tag=""):
        ahead = self.ahead.pop((ask["url"], ask.get("data")), None) if self.ahead else None
        if ask.get("code_retry") and self.keep:
            return self.ask_now(ask, tag)
        return ahead.result() if ahead else super().bring(ask, tag)

    def begin(self, sources, who):
        """Ask what needs only the place of the star while its names are still being looked up. The later question is the same one and gets this answer. If the place turns out otherwise, the question is another one and is asked then."""
        pool, bring = ThreadPoolExecutor(30), super().bring
        for source in sources:
            if not cannot(source, who):
                for ask in source["ask"](who):
                    ask = hurried(source, ask)
                    self.ahead[ask["url"], ask.get("data")] = pool.submit(bring, ask, source["id"]+"_star")
        pool.shutdown(wait=False)


# ---- from answers to a state
def ratio(p, q):
    """How the period p of a source stands to the period q of the candidate, if it does."""
    if not p or not q or p <= 0 or q <= 0:
        return None
    return next((words for r, words in RATIOS if abs(p/q/r-1) < (.005 if r == 1 else .003)), None)


def _row_planets(row, who):
    """Planet numbers/letters from structured table columns (e.g. TOI='198.01', CTOI='154809195.01', EPIC='201092629.01', KOI='K00072.01', Pl='b'), skipping IDs that belong to a different star."""
    d = row.get("data")
    if not isinstance(d, dict):
        return set()
    by_kind = {}
    for k in who.get("keys") or ():
        head, _, no = k.partition(" ")
        if head in ("TIC", "TOI", "KOI", "KIC", "EPIC"):
            by_kind.setdefault(head, set()).add(no)
    out = set()
    for col, val in d.items():
        if not val or not re.fullmatch(r"(?i)(?:c?toi|koi|epic|tic|kic|kepoi(?:_name)?|pl_name|planet|pl|cand(?:idate)?|kepler(?:_name)?|k2(?:_name)?)", str(col)):
            continue
        s = str(val).strip()
        m = re.fullmatch(r"(?:[A-Za-z-]+[\s_-]*)?0*(\d+)\.(\d\d?)", s)
        if m:
            cu = str(col).upper()
            ck = "TIC" if cu in ("TIC", "CTOI") else "TOI" if cu == "TOI" else "KOI" if "KOI" in cu else "EPIC" if cu == "EPIC" else "KIC" if cu == "KIC" else None
            if ck and ck in by_kind and m[1] not in by_kind[ck]:
                continue
            out.add(m[2].zfill(2) if len(m[2]) == 1 else m[2])
            continue
        m = re.fullmatch(r"(?:[A-Za-z0-9-]+[\s_-]+)([b-i])", s)
        if m:
            out.add(m[1])
            continue
        if re.fullmatch(r"(?i)pl|planet", str(col)):
            if re.fullmatch(r"[b-i]", s):
                out.add(s)
            elif re.fullmatch(r"\d\d?", s):
                out.add(s.zfill(2))
    return out


def match(row, who, source):
    """Is this about the star, and how do we know? Nothing but an equal name or the same place counts."""
    text = " ".join(str(row.get(k) or "") for k in ("names", "planet_names", "title", "text"))
    said = names_in(text)
    bare_planets = {n[1] for n in said if n[0].startswith("# ") and n[1] and n[0] in who["keys"]}
    if row.get("known") is not None:    # the index has read the columns of the table and knows whose number is whose
        said = [n for n in said if not n[0].startswith("# ")]+[(k, "", 0, 0) for k in row["known"]]
    mine = [n for n in said if n[0] in who["keys"]]
    place = apart(who, row["ra"], row["dec"]) if row.get("ra") is not None and row.get("dec") is not None and who.get("ra") is not None else None
    sure = [n for n in mine if not n[0].startswith("# ")]
    literal = next((x for x in who.get("literal", ()) if re.search(r"(?<![A-Za-z0-9])"+r"[\s~_-]*".join(map(re.escape, x.split()))+r"(?![A-Za-z0-9])", text.translate(CLEAN))), None)
    by = ("name" if sure else "a name" if literal else "place" if place is not None and place <= source.get("near", AGREE) else "number" if mine else "answer" if row.get("mine") else None)
    if by is None and not source.get("loose"):
        return None
    if by in ("place", "number") and not row.get("mine"):    # a neighbour has a name of its own
        kinds = {k.split()[0] for k in who["keys"]}
        other = next((n[0] for n in said if n[0].split()[0] in ("TIC", "KIC", "EPIC") and n[0].split()[0] in kinds and n[0] not in who["keys"]), None)
        if other and by == "number":
            return None
        row = dict(row, other_number=other) if other else row
    if who.get("related") and source["id"] != "around":
        data = row.get("data") if isinstance(row.get("data"), dict) else {}
        target = str(data.get("TIC ID") or data.get("tid") or data.get("tic_id") or "").removeprefix("TIC ")
        for star in _other_searches(who):
            # A name in the text does not transfer the row to another star.
            if target == star["tic"]:
                row = dict(row, related_target=star["name"])
                break
    planets = sorted({n[1] for n in mine if n[1]} | bare_planets | _row_planets(row, who))
    return dict({k: v for k, v in row.items() if k not in ("mine", "known", "planet_names")}, by=by or "not seen", names_seen=sorted({n[0] for n in sure} | ({literal} if literal else set())), planets=planets, arcsec=None if place is None else round(place, 1))


def about(hit, who, single_ok=False):
    """Does it speak of this signal? By the period first, then by the number of the planet; for period-less refereed odds tables without a planet number, only if the star has just one signal."""
    mine, p = who.get("periods") or [], hit.get("period")
    if p and mine:
        same = next((w for q in mine for w in [ratio(p, q)] if w), None)
        if same and same != RATIOS[0][1] and any(ratio(p, q) == RATIOS[0][1] for q in who.get("others", [])):
            same = None    # it is a known neighbour at a round ratio
        return ("this", same) if same else ("other", None)
    label = who.get("planet")
    if hit.get("planets"):
        if label and all(x[0].isdigit() == label[0].isdigit() for x in hit["planets"]):
            return ("this", "the same number") if label.lstrip("0") in [x.lstrip("0") for x in hit["planets"]] else ("other", None)
        if not label and single_ok and all(x[0].isdigit() for x in hit["planets"]):
            return "this", "by planet number"
    if single_ok and not p:
        if len(mine) == 1 and not (who.get("others") or []):
            return "this", "the star's only signal"
        return "star", "no period or planet number; note for a person"
    return "star", None


def _shelf_lists_dir(shelf=None):
    """Return the lists/ directory for either a Shelf instance or a Path (pointing to HOME or HOME/lists)."""
    if shelf is None:
        return HOME/"lists"
    if hasattr(shelf, "home"):
        return Path(shelf.home)
    p = Path(shelf)
    return p/"lists" if (p/"lists").is_dir() else p


def star_pos(d):
    """Return (ra, dec) in degrees from an identity/star dict (ra_deg/dec_deg or ra/dec), or (None, None)."""
    if not isinstance(d, dict):
        return None, None
    ra = d.get("ra_deg") if d.get("ra_deg") is not None else d.get("ra")
    dec = d.get("dec_deg") if d.get("dec_deg") is not None else d.get("dec")
    return (float(ra), float(dec)) if ra is not None and dec is not None else (None, None)


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def strip_emails(text):
    """Remove any e-mail address from incoming text before storage or display."""
    if not isinstance(text, str) or "@" not in text:
        return text
    s = EMAIL_RE.sub("", text)
    s = re.sub(r"\(\s*[,;:\s]+", "(", s)
    s = re.sub(r"[,;:\s]+\)", ")", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip() if text == text.strip() else s


def scrub_obj(x):
    """Strip e-mail addresses recursively from incoming text (one place for all sources)."""
    if isinstance(x, str):
        return strip_emails(x)
    if isinstance(x, list):
        return [scrub_obj(v) for v in x]
    if isinstance(x, dict):
        return {k: (v if k in ("sha256", "sha", "id", "part", "place") and (not isinstance(v, str) or not EMAIL_RE.search(v)) else scrub_obj(v)) for k, v in x.items()}
    return x


def hurried(source, ask):
    """Nobody waits minutes for a source that others can stand in for."""
    return ask if source.get("must", True) else dict(dict(timeout=40, tries=2), **ask)


def collect(source, who, net, tag):
    """Ask everything a source needs for one star and read it. Whatever goes wrong is written into `broken`, and the source cannot take it out again."""
    out = dict(of=who["name"], answers=[], forms=set(), hits=[], near=0, rows=0, broken=None, left=None)
    try:
        todo = list(source["ask"](who))
        if not todo:
            out["broken"] = "the star has no name that this source could be asked for"
        pages = 0
        limit = source.get("pages", 6)
        while todo and not out["broken"]:
            ask = hurried(source, todo.pop(0))
            # Page buffers belong to this replay only, never to the queue or wire.
            files = ask.get("_files")
            if files:
                ask = {k: v for k, v in ask.items() if k != "_files"}
            if ask.get("how") == "arxiv_oai":
                answer, body = kept_arxiv_oai(who, ask)
                if body is not None and not ask.get("unsaved"):
                    answer = net.saved(answer, body, f"{source['id']}_{tag}")
            else:
                answer, body = kept_simbad_refs(ask["star_key"], ask) if ask.get("how") == "simbad_pool" else net.look(ask, who) if ask.get("how") == "list" else net.bring(ask, f"{source['id']}_{tag}")
            if body is not None and ask.get("or"):
                # The dispatcher and Net use the same ranked forms. Read the one that answered.
                ask = next((v for v in archives.routes.variants(ask) if v["url"] == answer["url"]), ask)
            answer["source"], answer["star"] = source["id"], who["name"]
            if body is not None and ask.get("answered_by") and not answer.get("answered_by"):
                answer["answered_by"] = ask["answered_by"]
            out["answers"].append(answer)
            if body is None:
                out["broken"] = answer["error"] or "no answer"
                break
            out["last_body"] = body
            try:
                got = source["read"](body, dict(ask, _files=files) if files else ask)
                rows, total = scrub_obj(got["rows"]), got["total"]
                need(isinstance(rows, list) and all(isinstance(r, dict) for r in rows) and isinstance(total, int) and total >= 0, "no list of entries")
                if got.get("cut") and not ask.get("second"):
                    todo.insert(0, dict(ask, second=True))    # VizieR often sends in full the second time what it broke off the first time
                    continue
            except Exception as exc:
                answer["error"] = out["broken"] = f"it answered, but not with what was asked for ({type(exc).__name__}: {str(exc)[:90]})"
                break
            answer["n"] = got.get("reported", total)
            if got.get("note"):
                answer["note"] = got["note"]
            if got.get("count_gap"):
                out["count_gap"] = got["note"]
                if hasattr(net, "invalid"):
                    net.invalid.append((source["id"], tag, ask))
            out["forms"].add(ask["form"])
            out["rows"] += len(rows)
            for row in rows:
                hit = match(row, who, source)
                if hit:
                    out["hits"].append(hit)
                else:
                    out["near"] += 1
            pages += 1
            following, sofar = got.get("next"), ask.get("sofar", 0)+got.get("read", len(rows))
            if following and (limit is None or pages < limit):
                todo.insert(0, dict(following, form=ask["form"], sofar=sofar))
            elif following or total > sofar:
                out["left"] = got.get("why") or f"{total} entries, {sofar} read"
                if hasattr(net, "invalid"):
                    net.invalid.append((source["id"], tag, ask))
    except Exception as exc:
        out["broken"] = f"{type(exc).__name__}: {str(exc)[:120]}"
    if out["broken"] and out["answers"] and hasattr(net, "invalid"):
        net.invalid.append((source["id"], tag, ask))
    return out


def cannot(source, who):
    """A star that an archive can never have seen."""
    low, high = source.get("dec", (-90, 90))
    if who.get("dec") is not None and not low <= who["dec"] <= high:
        return f"only stars between {low:+d} and {high:+d} degrees of declination are in there, and this one is at {who['dec']:+.1f}"
    field = source.get("field")
    return field(who) if field and who.get("ra") is not None else None


def decide(source, who, star, control):
    """The only place where a state is made. (state, reason)"""
    why = cannot(source, who)
    if why:
        return "CANNOT HOLD IT", why
    if not star or not star["answers"] or star["broken"]:
        return "NOT REACHED", (star or {}).get("broken") or "it was not asked"
    if any(a["error"] for a in star["answers"][-1:]) or not star["forms"]:
        return "NOT REACHED", "an answer is missing"
    if star["left"]:
        return "NOT ANSWERED IN FULL", star["left"]
    if star["hits"]:
        return "FOUND", star.get("count_gap", "")
    if star.get("count_gap"):
        return "NOT ANSWERED IN FULL", star["count_gap"]
    known = source.get("known")
    if not known or not control or control["of"] == who["name"]:
        return "NOT REACHED", "it gave no entry, and no control star was asked, so that proves nothing"
    if control["broken"]:
        return "NOT REACHED", f"it gave no entry, and the control star {control['of']} got no answer ({control['broken']}), so that proves nothing"
    if not proves(source, control):
        return "NOT REACHED", f"it gave no entry, but none for the control star {control['of']} either, which must have {known!r}, so that proves nothing"
    if not star["forms"] <= control["forms"]:
        return "NOT REACHED", f"it gave no entry, but the control star {control['of']} was asked in another way, so that proves nothing"
    times = [stamp(a.get("looked") or a["at"]) for a in star["answers"]+control["answers"]]
    if max(times)-min(times) > SAMEDAY:
        return "NOT REACHED", "it gave no entry, and the control star was asked at another time"
    return "NOTHING", ""


def stamp(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()


def proves(source, control):
    """Did the control star really come back with the entry that is known to be there?"""
    known = source.get("known")
    return bool(known and len(str(known)) > 3 and control and not control["broken"] and any(known in json.dumps(h, ensure_ascii=False) for h in control["hits"]))


def _other_searches(who, source=None):
    """Keep search identities separate. Even an old duplicate can have notes on blended light."""
    if source and source["id"] == "around":
        return  # one contamination test, centred on the target aperture
    for link in who.get("related", ()):
        yield dict(link, keys=keys_of(link["names"]), literal=[n for n in link["names"] if not names_in(n)],
                   periods=who.get("periods", []), unsure=who.get("unsure", []), depths=[], others=[],
                   planet="", simbad=None)


def _include_search(main, other, star):
    """A failure in either search stays open. Hits still go to the independent reader."""
    for field in ("answers", "control_answers"):
        if field in other:
            main[field].extend(other[field])
    for field in ("queries_on_the_star", "near", "seconds"):
        if field in other:
            main[field] += other[field]
    # A foreign TIC column warrants a separate reading, never a replacement
    # for the original host match. The second index may not return that row.
    linked = [dict(h, related_target=star["name"]) for h in other["hits"]]
    for i, hit in enumerate(main["hits"]):
        if hit.get("related_target") == star["name"]:
            main["hits"][i] = {k: v for k, v in hit.items() if k != "related_target"}
            if not any(all(hit.get(k) == h.get(k) for k in ("id", "part", "text", "data", "title")) for h in linked):
                linked.append(hit)
    main["hits"].extend(linked)
    if other["state"] in ("NOT REACHED", "NOT ANSWERED IN FULL"):
        main.update(state=other["state"], reason=f"{star['name']}: {other['reason']}")
    elif main["state"] in ("NOTHING", "CANNOT HOLD IT"):
        if other["state"] in ("NOTHING", "FOUND"):
            main.update(state=other["state"], reason=other["reason"])
            if "control" in other:
                main["control"] = other["control"]


def search(source, who, net, controls=None):
    main = _search_one(source, who, net, controls)
    for star in _other_searches(who, source):
        _include_search(main, _search_one(source, star, net, controls), star)
    return main


def _search_one(source, who, net, controls=None):
    """One source from the question to the state. The control star is asked at the same time, by the same function."""
    keep, lock = controls if controls is not None else ({}, threading.Lock())
    begin = time.monotonic()
    if cannot(source, who):
        star = control = None
    else:
        with lock:
            mark = keep.setdefault(source["id"], dict(lock=threading.Lock(), got=None))

        def controlled(mode=None):
            ckey = f"{source['id']}:{mode}" if mode else source["id"]
            with lock:
                cmark = keep.setdefault(ckey, dict(lock=threading.Lock(), got=None))
            with cmark["lock"]:    # one control for all stars of one run
                reused = True
                if cmark["got"] is None or cmark["got"]["broken"] or time.time()-stamp(cmark["got"]["answers"][0].get("looked") or cmark["got"]["answers"][0]["at"]) > SAMEDAY/2:
                    ctrl_who = dict(source["control"], **({"simbad_mode": mode} if source["id"] == "simbad" else {"eso_host": mode})) if mode else source["control"]
                    cmark["got"] = collect(source, ctrl_who, net, "control")
                    reused = False
                return cmark["got"], reused
        if source.get("lazy"):    # a slow source, whose control is needed only for a nothing
            star = collect(source, who, net, "star")
            mode = ("pool" if "simbad pool" in star["forms"] else "live") if source["id"] == "simbad" else None
            control = controlled(mode)[0] if not star["hits"] and not star["broken"] and not star["left"] and source["control"]["name"] != who["name"] else None
        else:
            with ThreadPoolExecutor(2) as pool:
                other = pool.submit(controlled) if source.get("control") and source["control"]["name"] != who["name"] else None
                star = collect(source, who, net, "star")
                control, reused = other.result() if other else (None, False)
            if source["id"] == "eso" and star and not star["hits"] and not star["broken"] and not star["left"] and control and not star["forms"] <= control["forms"]:
                won_s = next((a for a in reversed(star["answers"]) if not a.get("error")), None)
                shost = urllib.parse.urlsplit(won_s["url"]).hostname if won_s and won_s.get("url") else None
                if shost:
                    retry_ctrl = controlled(shost)[0]
                    if proves(source, retry_ctrl):
                        control = retry_ctrl
    state, reason = decide(source, who, star, control)
    if (state == "NOT REACHED" and "but none for the control star" in reason
            and hasattr(net, "invalid")):
        net.invalid.extend((sid, side, q) for sid, side, q, done in getattr(net, "asked", ())
                           if sid == source["id"] and side == "control")
    won = next((a for a in reversed(star["answers"]) if not a.get("error")), None) if star and star["answers"] and state in ("FOUND", "NOTHING", "NOT ANSWERED IN FULL") else None
    answered_by = won.get("answered_by") if won else None
    reaches = won.get("reaches") if won else None
    if won and source.get("reaches"):
        host = urllib.parse.urlsplit(won["url"]).hostname or ""
        with mark["lock"]:
            got_r = mark.setdefault("reaches", {}).get(host)
            if got_r is None or got_r[1] is None or time.time()-got_r[0] > SAMEDAY/2:
                val = source["reaches"](net, won, star.get("last_body") or b"")
                if val is not None:
                    mark["reaches"][host] = (time.time(), val)
                reaches = val
            else:
                reaches = got_r[1]
    papers_n = won.get("papers") if won else None
    return dict(id=source["id"], name=source["name"], archive=source["archive"], kind=source["kind"], group=source.get("group"), part=source.get("part"), must=bool(source.get("must", True)), state=state, reason=reason,
                asked_utc=(star["answers"][-1].get("looked") or star["answers"][-1]["at"]) if star and star["answers"] else None, as_of=star["answers"][-1].get("as_of") if star and star["answers"] else None,
                **(dict(answered_by=answered_by) if answered_by else {}), **(dict(reaches=reaches) if reaches else {}), **(dict(papers=papers_n) if papers_n else {}),
                control=dict(star=source["control"]["name"], must_have=source.get("known"), came_back=proves(source, control)) if source.get("control") else None,
                queries_on_the_star=len(star["answers"]) if star else 0, near=star["near"] if star else 0, seconds=round(time.monotonic()-begin, 1),
                hits=star["hits"] if star else [], answers=star["answers"] if star else [], control_answers=control["answers"] if control else [])


def audit(found):
    """Look at the finished record as a stranger would. A NOTHING that the kept answers do not carry stops the program."""
    for s in found:
        need(s["state"] in STATES, f"{s['name']} has no state")
        if s["state"] == "NOTHING":
            need(s["answers"] and not s["answers"][-1]["error"] and s["control"] and s["control"]["came_back"] and s["control_answers"] and not s["control_answers"][-1]["error"] and not s["hits"], f"{s['name']} says NOTHING without a proof")
            need({a["form"] for a in s["answers"] if not a["error"]} <= {a["form"] for a in s["control_answers"] if not a["error"]}, f"{s['name']} says NOTHING, but its control was asked in another way")
        if s["state"] in ("NOT REACHED", "CANNOT HOLD IT", "NOT ANSWERED IN FULL"):
            need(s["reason"], f"{s['name']} gives no reason")
    return found


# ---- lists that are kept whole
SMALL, LARGE = 40_000_000, 500_000_000    # bytes of one attached file and of one unpacked archive. Larger ones are named, not read
ROOM = 20_000_000    # bytes read of one deposit on Zenodo, the small files first
BUDGET = 25*60    # seconds that one renewal may spend on attached files. The rest waits for the next one, and the list says so
OURS = re.compile(r"(?i)\b(?:TESS|Kepler|K2)\b(?=[\s\S]*(?:transit|planet|\bTOI|\bTIC\b|\bKOI|eclips))|(?:transit|planet|\bTOI|\bTIC\b|\bKOI|eclips)(?=[\s\S]*\b(?:TESS|Kepler|K2)\b)")
TEXT = {"csv", "tsv", "psv", "txt", "md", "json", "jsonl", "tex", "dat", "tbl", "mrt", "ecsv", "html", "rst", "bib", "yml", "yaml", "log", "out", "cff"}
PACKED = {"zip", "gz", "tgz", "pdf"}
COLUMNS = (("TIC", r"tic|tics|tic_?id|tid|ctoi|tic_no|tic_number"), ("TOI", r"(?:full_?)?toi(?:_?id|_?no|_?number|_?name)?"), ("KIC", r"kic|kic_?id|kepid|kepler_?id"), ("KOI", r"koi|koi_?name|kepoi_name|koi_?id"),
           ("EPIC", r"epic|epic_?id|epic_no"), ("HD", r"hd"), ("HIP", r"hip"), ("GAIA", r"(?:gaia|source|dr[234]).*(?:id|dr[1234]|edr3|source)|gaia|dr[234]"), ("", r"id|star|target|target_?id|name|object|host"))
RA, DEC = (re.compile(p) for p in (r"_?ra(?:j?2000|_?j2000|_?deg|_?icrs|_?\(?deg\)?|_?\(?j2000\)?|_hours?|s?tr|_d|_epoch\w*)?", r"_?de(?:c)?(?:j?2000|_?j2000|_?deg|_?icrs|_?\(?deg\)?|_?\(?j2000\)?|str|_d|_epoch\w*)?"))
PERIOD = re.compile(r"(?:pl_orb|orb(?:ital)?_?|koi_|planet_|best_?|bls_?|tls_?|juliet_?|fit_?|true_?|p_?|cand\w*_|sig\w*_)?per(?:iod)?(?:_?(?:d|day|days|bls|tls|best))?|p|p_?d(?:ays?)?|p_?orb(?:_?d(?:ays?)?)?|period_\(days\)")
PLACE = re.compile(r"\bra(?:_?deg|_?j2000)?\"?\s*[:=]\s*\"?([\d.]+)\D[\s\S]{0,160}?\bdec?(?:_?deg|_?j2000)?\"?\s*[:=]\s*\"?([+-]?[\d.]+)")


def headed(header):
    """What the columns of a table hold: numbers of catalogues, a place, a period."""
    clean = [re.sub(r"[\s.]+", "_", re.sub(r"[\[\]#\"']", "", h).strip().lower()) for h in header]
    kinds = [(i, kind) for i, h in enumerate(clean) for kind, p in COLUMNS if re.fullmatch(p, h)]
    first = lambda pattern: next((i for i, h in enumerate(clean) if pattern.fullmatch(h)), None)
    return kinds, first(RA), first(DEC), [i for i, h in enumerate(clean) if PERIOD.fullmatch(h)]


def row_of(cells, heads, line):
    """(names, right ascension, declination, period) of one row of a table."""
    kinds, ra, dec, periods = heads
    keys = {n[0] for n in names_in(line)}
    for i, kind in kinds:
        v = re.sub(r"\.0+$", "", cells[i].strip()) if i < len(cells) else ""
        m = re.fullmatch(r"0*(\d+)(?:\.\d+)?", v)
        if m and int(m[1]):
            digits = m[1]
            if kind and kind != "GAIA":
                keys.discard(f"# {digits}")    # the column says whose number it is
            keys.add(f"GAIA {digits}" if len(digits) > 14 else f"{kind} {digits}" if kind and kind != "GAIA" else f"# {digits}")
    get = lambda i: cells[i] if i is not None and i < len(cells) else None
    a, d = angle(get(ra), hours=True), angle(get(dec))
    p = next((x for i in periods for x in [number(get(i))] if x and 0 < x < 1e5), None)
    return keys, *((a, d) if a is not None and d is not None and 0 <= a <= 360 and -90 <= d <= 90 else (None, None)), p


def rows_of(name, raw, depth=0):
    """Every row of a table and every passage of a text that has the name or the place of a star: (where, header, text, names, ra, dec, period).
    An archive is opened in memory, and nothing in it is ever run."""
    end = name.lower().rsplit(".", 1)[-1]
    if raw[:4] == b"PK\x03\x04" and depth < 2:
        out, room = [], LARGE
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for m in z.infolist():
                kind = m.filename.lower().rsplit(".", 1)[-1]
                if not m.is_dir() and kind in TEXT | PACKED and m.file_size <= min(SMALL, room) and not m.flag_bits & 1:
                    room -= m.file_size
                    try:
                        out += rows_of(f"{name}/{m.filename}", z.read(m), depth+1)
                    except (OSError, ValueError, zipfile.BadZipFile, NotImplementedError, RuntimeError, zlib.error):
                        continue
        return out
    if raw[:2] == b"\x1f\x8b" and depth < 2:
        with gzip.open(io.BytesIO(raw)) as f:
            raw = f.read(LARGE)
        if raw[257:262] == b"ustar":
            out = []
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as t:
                for m in t:
                    if m.isfile() and m.size <= SMALL and m.name.lower().rsplit(".", 1)[-1] in TEXT | PACKED:
                        out += rows_of(f"{name}/{m.name}", t.extractfile(m).read(), depth+1)
            return out
        return rows_of(re.sub(r"(?i)\.gz$", "", name), raw, depth+1)
    if raw[:5] == b"%PDF-":
        raw = cited.text_of(raw)
    elif end in PACKED or b"\0" in raw[:4000]:
        return []
    text = raw.decode("utf-8-sig", errors="replace")
    in_name = {n[0] for n in names_in(name)}
    out = table(name, text) if end not in ("md", "tex", "json", "jsonl", "html", "pdf", "bib") else None
    if out is None and end in ("json", "jsonl"):
        out = objects(name, text)
    if out is None:
        out = passages(name, text)
    if in_name:    # a file named after the star speaks of the star, even if the text inside gives only a period
        out = [(w, h, t, k | in_name, a, d, p) for w, h, t, k, a, d, p in out] if len(out) < 400 else out
        out = out or [(name, None, text, in_name, None, None, None)]
    return out


def table(name, text):
    raw_lines = text.splitlines()
    lines = [x for x in raw_lines if x.strip() and not x.lstrip().startswith("#")]
    if text.lstrip().startswith("#") and (len(lines) < 2 or max(lines[0].count(c) for c in ",\t;|") < 1):    # a header behind a sign of a comment
        lines = [x.lstrip("# ") for x in raw_lines if x.strip() and not x.lstrip().startswith("##")]
    if len(lines) < 2:
        return None
    count, cut = max((lines[0].count(c), c) for c in ",\t;|")
    if count < 1 or lines[1].count(cut) < count*.6:
        return None
    header = next(csv.reader([lines[0]], delimiter=cut))
    skip = 3 if len(lines) > 2 and re.fullmatch(r"[-\s]+", lines[2]) and "-" in lines[2] else 2 if re.fullmatch(r"[-\s|:]+", lines[1]) and "-" in lines[1] else 1
    heads, out, at = headed(header), [], skip+1
    reader = csv.reader(lines[skip:], delimiter=cut)
    begin = 0
    for cells in reader:
        whole, begin = "\n".join(lines[skip+begin:skip+reader.line_num]), reader.line_num
        keys, ra, dec, p = row_of(cells, heads, whole)
        if keys or ra is not None:
            out.append((f"{name}:{skip+begin}", cut+lines[0], whole, keys, ra, dec, p))
    return out


def objects(name, text):
    """The entries of a JSON file. What stands above an entry, such as the number of the star, belongs to it too."""
    try:
        whole = [json.loads(x) for x in text.splitlines() if x.strip()] if name.lower().endswith("jsonl") else json.loads(text)
    except (ValueError, RecursionError):
        return None
    out = []

    def walk(x, above, where, depth):
        if isinstance(x, dict):
            own = {str(k): v for k, v in x.items() if isinstance(v, (str, int, float, bool))}
            line = json.dumps(own, ensure_ascii=False)
            header = list(own)
            keys, ra, dec, p = row_of([str(own[h]) for h in header], headed(header), line)
            keys |= {n[0] for n in names_in(where[-120:])}
            if keys or ra is not None or above and p:
                out.append((f"{name}:{where}"[:300], "json", line, keys | above, ra, dec, p))
            above = above | keys if len(keys) < 12 else above
        for k, v in (x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ()):
            if isinstance(v, (dict, list)) and depth < 9 and len(out) < 500_000:
                walk(v, above, f"{where}.{k}", depth+1)
            elif isinstance(x, list) and isinstance(v, str) and names_in(v):
                out.append((f"{name}:{where}.{k}"[:300], None, v, {n[0] for n in names_in(v)}, None, None, None))
    walk(whole, frozenset(), "", 0)
    return out


def _csv_cols(header_line, cut=None):
    if not header_line:
        return frozenset()
    if cut is None:
        _, cut = max((header_line.count(c), c) for c in ",\t;|")
    try:
        return frozenset(c.strip().lower() for c in next(csv.reader([header_line], delimiter=cut)) if c.strip())
    except csv.Error:
        return frozenset()


# Exact known headers of verbatim public archive exports (ExoFOP TOI/CTOI, exoplanet.eu CSV/TAP, NEA TAP).
# Older ExoFOP TOI exports renamed two columns and omitted Planet Name; any table with even ONE extra/derived column is NOT a copy and stays.
_EXOFOP_TOI_ALIASES = {
    "planet num": "pipeline signal id",
    "predicted radial velocity semi-amplitude (m/s)": "predicted rv semi-amplitude (m/s)",
}
_EXOFOP_TOI_COLS = _csv_cols("TIC ID,TOI,Previous CTOI,Master,SG1A,SG1B,SG2,SG3,SG4,SG5,ESM,TSM,Predicted Mass (M_Earth),Predicted RV Semi-amplitude (m/s),Time Series Observations,Spectroscopy Observations,Imaging Observations,TESS Disposition,TFOPWG Disposition,TESS Mag,TESS Mag err,Planet Name,Pipeline Signal ID,Source,Detection,RA,Dec,PM RA (mas/yr),PM RA err (mas/yr),PM Dec (mas/yr),PM Dec err (mas/yr),Epoch (BJD),Epoch (BJD) err,Period (days),Period (days) err,Duration (hours),Duration (hours) err,Depth (mmag),Depth (mmag) err,Depth (ppm),Depth (ppm) err,Planet Radius (R_Earth),Planet Radius (R_Earth) err,Planet Insolation (Earth Flux),Planet Equil Temp (K),Planet SNR,Stellar Distance (pc),Stellar Distance (pc) err,Stellar Eff Temp (K),Stellar Eff Temp (K) err,Stellar log(g) (cm/s^2),Stellar log(g) (cm/s^2) err,Stellar Radius (R_Sun),Stellar Radius (R_Sun) err,Stellar Metallicity,Stellar Metallicity err,Stellar Mass (M_Sun),Stellar Mass (M_Sun) err,Sectors,Date TOI Alerted (UTC),Date TOI Updated (UTC),Date Modified,Comments", ",")
_EXOFOP_CTOI_COLS = _csv_cols("TIC ID,CTOI,Promoted to TOI,Discovery Data Source,Candidate Name,MASTER,SG1A,SG1B,SG2,SG3,SG4,SG5,User Disposition,TFOPWG Disposition,TESS Mag,TESS Mag err,RA,Dec,PM RA (mas/yr),PM RA err (mas/yr),PM Dec (mas/yr),PM Dec err (mas/yr),Transit Epoch (BJD),Transit Epoch (BJD) err,Period (days),Period (days) Error,Depth mmag,Depth mmag Error,Depth ppm,Depth ppm Error,Duration (hrs),Duration (hrs) Error,Inclination (deg),Inclination (deg) Error,Impact Param,Impact Param Error,Rad_p/Rad_s,Rad_p/Rad_s Error,a/Rad_s,a/Rad_s Error,Planet Radius (R_Earth),Planet Radius (R_Earth) Error,Mass (M_Earth),Mass (M_Earth) Error,Insolation (Earth Flux),Insolation (Earth Flux) Error,Equilibrium Temp (K),Equilibrium Temp (K) Error,Fitted Stellar Density (g/cm^3),Fitted Stellar Density (g/cm^3) Error,Semi-Major Axis (AU),Semi-Major Axis (AU) Error,Eccentricity,Eccentricity (Error),Arg of Periastron,Arg of Periastron Error,Time of Periastron (BJD),Time of Periastron (BJD) Error,Velocity Semi-amp (m/s),Velocity Semi-amp (m/s) Error,Stellar Distance (pc),Stellar Distance (pc) err,Stellar Eff Temp (K),Stellar Eff Temp (K) err,Stellar log(g) (cm/s^2),Stellar log(g) (cm/s^2) err,Stellar Radius (R_Sun),Stellar Radius (R_Sun) err,CTOI lastmod,User,Group,Tag,Paper,Notes", ",")
_EXOPLANET_EU_CSV_COLS = _csv_cols("name,planet_status,mass,mass_error_min,mass_error_max,mass_sini,mass_sini_error_min,mass_sini_error_max,radius,radius_error_min,radius_error_max,orbital_period,orbital_period_error_min,orbital_period_error_max,semi_major_axis,semi_major_axis_error_min,semi_major_axis_error_max,eccentricity,eccentricity_error_min,eccentricity_error_max,inclination,inclination_error_min,inclination_error_max,angular_distance,discovered,updated,omega,omega_error_min,omega_error_max,tperi,tperi_error_min,tperi_error_max,tconj,tconj_error_min,tconj_error_max,tzero_tr,tzero_tr_error_min,tzero_tr_error_max,tzero_tr_sec,tzero_tr_sec_error_min,tzero_tr_sec_error_max,lambda_angle,lambda_angle_error_min,lambda_angle_error_max,impact_parameter,impact_parameter_error_min,impact_parameter_error_max,tzero_vr,tzero_vr_error_min,tzero_vr_error_max,k,k_error_min,k_error_max,temp_calculated,temp_calculated_error_min,temp_calculated_error_max,temp_measured,hot_point_lon,geometric_albedo,geometric_albedo_error_min,geometric_albedo_error_max,log_g,publication,detection_type,mass_measurement_type,radius_measurement_type,alternate_names,molecules,star_name,ra,dec,mag_v,mag_i,mag_j,mag_h,mag_k,star_distance,star_distance_error_min,star_distance_error_max,star_metallicity,star_metallicity_error_min,star_metallicity_error_max,star_mass,star_mass_error_min,star_mass_error_max,star_radius,star_radius_error_min,star_radius_error_max,star_sp_type,star_age,star_age_error_min,star_age_error_max,star_teff,star_teff_error_min,star_teff_error_max,star_detected_disc,star_magnetic_field,star_alternate_names", ",")
_EXOPLANET_EU_TAP_COLS = _csv_cols("target_name,alt_target_name,star_name,ra,dec,period,radius,mass,detection_type,publication_status,discovered,bib_reference,external_link", ",")
PUBLIC_EXACT_HEADERS = (
    _EXOFOP_TOI_COLS,
    _EXOFOP_TOI_COLS - {"comments"},
    _EXOFOP_TOI_COLS - {"planet name"},
    _EXOFOP_TOI_COLS - {"planet name", "comments"},
    _EXOFOP_CTOI_COLS,
    _EXOPLANET_EU_CSV_COLS,
    _EXOPLANET_EU_TAP_COLS,
    _csv_cols("pl_name,hostname,hd_name,hip_name,tic_id,default_flag,soltype,pl_controv_flag,pl_refname,disc_refname,disc_pubdate,discoverymethod,pl_orbper,pl_rade,pl_bmasse,rv_flag,tran_flag,ttv_flag,ra,dec,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur", ","),
    _csv_cols("pl_name,hostname,hd_name,hip_name,tic_id,disc_refname,disc_pubdate,discoverymethod,pl_orbper,pl_rade,ra,dec,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur", ","),
    _csv_cols("toi,tid,ctoi_alias,tfopwg_disp,pl_orbper,pl_tranmid,pl_trandep,pl_rade,ra,dec,toi_created,rowupdate", ","),
    _csv_cols("kepid,kepoi_name,kepler_name,koi_disposition,koi_pdisposition,koi_score,koi_period,koi_prad,koi_fpflag_nt,koi_fpflag_ss,koi_fpflag_co,koi_fpflag_ec,koi_comment,ra,dec", ","),
    _csv_cols("kepid,kepoi_name,kepler_name,koi_disposition,koi_pdisposition,koi_score,koi_period,koi_comment,ra,dec", ","),
    _csv_cols("pl_name,hostname,epic_candname,epic_hostname,k2_name,tic_id,hd_name,hip_name,default_flag,disposition,disp_refname,pl_refname,pl_orbper,pl_rade,ra,dec", ","),
)
# Official NASA Exoplanet Archive column naming (ps, pscomppars, toi, cumulative, k2pandc) — ZERO extra/custom columns allowed
_NEA_OFFICIAL_COL = re.compile(r"^(?:rowid|systemid|objectid|pl_name|hostname|pl_letter|hd_name|hip_name|tic_id|gaia_id|gaia_dr\d_id|default_flag|soltype|discoverymethod|disc_[a-z0-9_]+|rv_flag|pul_flag|ptv_flag|tran_flag|ast_flag|obm_flag|micro_flag|etv_flag|ima_flag|dkin_flag|ttv_flag|cb_flag|ra|rastr|ra_err|ra_str|dec|decstr|dec_err|dec_str|glat|glon|elat|elon|rowupdate|releasedate|release_date|toi|tid|toidisplay|toipfx|ctoi_alias|tfopwg_disp|toi_created|kepid|kepoi_name|kepler_name|koi_[a-z0-9_]+|epic_candname|epic_hostname|k2_name|k2_campaigns[a-z0-9_]*|disposition|disp_refname|pl_[a-z0-9_]+|st_[a-z0-9_]+|sy_[a-z0-9_]+)$")
_NEA_PRIMARY_KEYS = (frozenset({"pl_name", "hostname"}), frozenset({"toi", "tid"}), frozenset({"kepid", "kepoi_name"}), frozenset({"epic_candname", "epic_hostname"}))


PUBLIC_LIST_IDS = ("exofop_ctoi", "exofop_toi", "nea_toi", "nea_ps", "nea_koi", "nea_k2", "encyclopaedia")


def _public_row_keys(d):
    """Extract star lookup keys from one CSV/JSON row dict for public-table comparison."""
    if not isinstance(d, dict):
        return []
    dl = {str(k).strip().lower(): str(v or "").strip() for k, v in d.items() if k is not None}
    out = []
    for ks, pref in ((("tic id", "tid", "tic_id", "tic"), "TIC"), (("kepid", "kic", "kic_id"), "KIC")):
        for k in ks:
            v = re.sub(rf"(?i)^{pref}\s*", "", dl.get(k) or "").strip()
            if v.isdigit():
                out.append(f"{pref} {int(v)}")
    if (toi := dl.get("toi") or "") and (m := re.match(r"^(?:TOI[-\s]*)?0*(\d+)(?:\.\d+)?$", toi, re.I)):
        out.append(f"TOI {int(m[1])}")
    for k in ("epic_hostname", "epic_candname", "epic"):
        if m := re.search(r"(\d{6,})", dl.get(k) or ""):
            out.append(f"EPIC {int(m[1])}")
    for k in ("hostname", "star_name", "pl_name", "planet name", "name", "target_name"):
        if dl.get(k):
            out.extend(keys_of([dl[k]]))
    return list(dict.fromkeys(out))


def _close_public_cache(cache):
    for db in (cache or {}).values():
        if db is not None:
            try:
                db.close()
            except Exception:
                pass


def _norm_row_map(d):
    return {_EXOFOP_TOI_ALIASES.get(str(k).strip().lower(), str(k).strip().lower()): " ".join(str(v or "").split()) for k, v in (d or {}).items() if k is not None}


def row_in_public_tables(row_data, shelf=None, table_lists=None, _cache=None):
    """True ONLY if a matching row in the public list SQLite(s) on shelf has identical text across every non-empty column of `row_data`.
    Returns None if no matching public SQLite is available on disk; False otherwise."""
    if not isinstance(row_data, dict) or shelf is None:
        return None
    lists = table_lists or PUBLIC_LIST_IDS
    cache = _cache if _cache is not None else {}
    own_cache = _cache is None
    try:
        dbs = []
        for lid in lists:
            if lid not in cache:
                p = _shelf_lists_dir(shelf)/lid/"index.sqlite"
                cache[lid] = sqlite3.connect(f"file:{p}?mode=ro", uri=True) if p.is_file() else None
            if cache[lid] is not None:
                dbs.append(cache[lid])
        if not dbs:
            return None
        star_keys = _public_row_keys(row_data)
        if not star_keys:
            return False
        want = {k: v for k, v in _norm_row_map(row_data).items() if v}
        if not want:
            return False
        marks = ",".join("?"*len(star_keys))
        for db in dbs:
            for rhead, rtxt in db.execute(f"SELECT DISTINCT row.head, row.text FROM name JOIN row ON row.id=name.row WHERE name.name IN ({marks})", star_keys):
                if rhead and rhead != "json":
                    hcols = [_EXOFOP_TOI_ALIASES.get(h.strip().lower(), h.strip().lower()) for h in next(csv.reader([rhead[1:]], delimiter=rhead[0]))]
                    vals = [" ".join(c.split()) for c in next(csv.reader(io.StringIO(rtxt or ""), delimiter=rhead[0]))]
                    pub = dict(zip(hcols, vals))
                    if all(pub.get(k, "") == v for k, v in want.items()):
                        return True
                elif rtxt:
                    cells = {" ".join(c.split()) for c in next(csv.reader(io.StringIO(rtxt)))}
                    if all(v in cells for v in want.values()):
                        return True
        return False
    finally:
        if own_cache:
            _close_public_cache(cache)


def _public_lists_for_header(norm_cols):
    if norm_cols == _EXOFOP_CTOI_COLS:
        return ("exofop_ctoi", "exofop_toi", "nea_toi")
    if norm_cols in (_EXOFOP_TOI_COLS, _EXOFOP_TOI_COLS - {"comments"}, _EXOFOP_TOI_COLS - {"planet name"}, _EXOFOP_TOI_COLS - {"planet name", "comments"}):
        return ("exofop_toi", "nea_toi", "exofop_ctoi")
    if norm_cols in (_EXOPLANET_EU_CSV_COLS, _EXOPLANET_EU_TAP_COLS):
        return ("encyclopaedia", "nea_ps")
    return ("nea_ps", "nea_toi", "nea_koi", "nea_k2", "exofop_toi", "exofop_ctoi")


def _public_header_cols(head, raw_bytes=None):
    cols = frozenset()
    if head and head != "json":
        cols = _csv_cols(head[1:], head[0])
    elif raw_bytes is not None:
        text = raw_bytes.decode("utf-8-sig", errors="replace") if isinstance(raw_bytes, (bytes, bytearray)) else str(raw_bytes)
        lines = [x for x in text.splitlines() if x.strip() and not x.lstrip().startswith("#")]
        if lines and max(lines[0].count(c) for c in ",\t;|") >= 5:
            cols = _csv_cols(lines[0])
    if not cols:
        return None
    norm_cols = frozenset(_EXOFOP_TOI_ALIASES.get(c, c) for c in cols)
    ok = (norm_cols in PUBLIC_EXACT_HEADERS) or (len(norm_cols) >= 12 and any(pk <= norm_cols for pk in _NEA_PRIMARY_KEYS) and all(_NEA_OFFICIAL_COL.fullmatch(c) for c in norm_cols))
    return norm_cols if ok else None


def is_public_table_copy(place, head, raw_bytes=None, first_row_text=None, row_data=None, shelf=None, _cache=None):
    """True ONLY when the header matches a public archive export AND `row_data` is verified identical to the matching row on `shelf`."""
    norm_cols = _public_header_cols(head, raw_bytes)
    if not norm_cols or row_data is None or shelf is None:
        return False
    tlists = _public_lists_for_header(norm_cols)
    sample = row_data if isinstance(row_data, list) else [row_data]
    return bool(sample) and all(row_in_public_tables(r, shelf=shelf, table_lists=tlists, _cache=_cache) is True for r in sample)


PAPER_PART_WORDS = 12000    # split one paper's pages into parts if over ~12,000 words; never cut


def _has_star(text, keys):
    return any(m[0] in keys and not (m[0].startswith("# ") and re.search(r"(?i)\b(?:arxiv|doi|figure|page)\W*$", text[max(0, m[2]-12):m[2]])) for m in _names(text))    # up to the first


def _pack_parts(chunks, limit=PAPER_PART_WORDS):
    """Pack whole chunks into ONE string, or multiple whole-chunk parts if total words > limit. Never cuts inside a chunk."""
    chunks = [c.strip() for c in chunks if c and c.strip()]
    if not chunks:
        return []
    full = "\n\n".join(chunks)
    if len(full.split()) <= limit or len(chunks) == 1:
        return [full]
    parts, cur, cur_w = [], [], 0
    for c in chunks:
        w = len(c.split())
        if cur and cur_w + w > limit:
            parts.append("\n\n".join(cur))
            cur, cur_w = [c], w
        else:
            cur.append(c)
            cur_w += w
    if cur:
        parts.append("\n\n".join(cur))
    return [f"[Part {i}/{len(parts)}]\n{p}" for i, p in enumerate(parts, 1)] if len(parts) > 1 else parts


_LATEX_TABLE = re.compile(r"(?s)\\begin\{(?:deluxe|long|sideways)?table\*?\}.*?\\end\{(?:deluxe|long|sideways)?table\*?\}")
_HTML_TABLE = re.compile(r"(?is)<table\b.*?</table>")


def _extract_nonpdf(raw_text, tagged_text, keys):
    """For LaTeX, HTML, or plain text without \\x0c: return whole matching table environments and whole matching paragraphs."""
    out, covered = [], []
    for pat in (_LATEX_TABLE, _HTML_TABLE):
        for m in pat.finditer(raw_text):
            seg = m.group(0)
            if _has_star(seg, keys) or _has_star(with_names(seg, raw_text[:3000]), keys):
                out.append(seg)
                covered.append((m.start(), m.end()))
    pos = 0
    for para in re.split(r"(\n[ \t]*\n)", raw_text):
        end = pos + len(para)
        if para.strip() and not any(a <= pos and end <= b for a, b in covered):
            if _has_star(para, keys) or _has_star(with_names(para, raw_text[:3000]), keys):
                out.append(para.strip())
        pos = end
    return out


PERIOD_COL_HEAD = re.compile(r"(?i)^(?:P(?:\s*[\[(]\s*d(?:ays?)?\s*[\])])?|Period(?:\s*[\[(]\s*d(?:ays?)?\s*[\])])?|P_?orb(?:\s*[\[(]\s*d(?:ays?)?\s*[\])])?|Orbital\s+period(?:\s*[\[(]\s*d(?:ays?)?\s*[\])])?)$")
ID_COL_HEAD = re.compile(r"(?i)^(?:TOI(?:\s*(?:ID|name|number))?|KOI(?:\s*(?:ID|name|number))?|TIC(?:\s*ID)?|Target\s*(?:ID|\(TOI\)|\(KOI\))?|UID|Name|Star|Planet)$")


def _extract_table_periods(block_text, n_cols):
    """Extract cell-0 period values from a horizontal/wrapped PDF column group starting with P [d] across n_cols columns. Returns list of floats or None if structure is ambiguous."""
    lines = [x.strip() for x in block_text.splitlines() if x.strip()]
    merged = []
    i = 0
    while i < len(lines):
        if re.fullmatch(r"[−-]\d+", lines[i]) and i+1 < len(lines) and re.search(r"×\s*10\b", lines[i+1]):
            merged.append(re.sub(r"×\s*10\b", f"×10{lines[i]}", lines[i+1], count=1))
            i += 2
        elif re.fullmatch(r"[−-]\d+", lines[i]) and merged and re.search(r"×\s*10\b", merged[-1]):
            merged[-1] = re.sub(r"×\s*10\b", f"×10{lines[i]}", merged[-1], count=1)
            i += 1
        else:
            merged.append(lines[i])
            i += 1
    data_lines = [ln for ln in merged if re.search(r"\d", ln)]
    cell_re = re.compile(r"[+-]?\d+(?:\.\d+)?(?:\s*(?:±|\+/-)\s*[0-9.]+(?:\s*(?:×|x)\s*10[+−-]?\d+)?|[eE][+-]?\d+)?[∗*]?")
    cells = [m[0] for ln in data_lines for m in cell_re.finditer(ln)]
    if not cells or len(cells) % n_cols != 0:
        return None
    out = []
    for k in range(0, len(cells), n_cols):
        v = number(cells[k].split()[0].rstrip("∗*"))
        if v is None or not (0.05 < v < 1e5):
            return None
        out.append(v)
    return out


def _structured_table_rows(name, text):
    """Strict header-matched table parser for PDF text. A period counts ONLY if it stands in a column/row whose OWN header names a period, in the same table block, with matching column/row counts. Unreadable tables emit period=None with 'table not read, look at the paper'."""
    out = []
    chunks = re.split(r"(?m)(?=^[ \t]*Table\s+[A-Z0-9.]+)", text)
    for ci, chunk in enumerate(chunks):
        if not re.match(r"^[ \t]*Table\s+[A-Z0-9.]+", chunk):
            continue
        body_chunk = re.split(r"(?m)\x0c|^[ \t]*Notes?\.\s", chunk, maxsplit=1)[0]
        blocks = [b.strip() for b in re.split(r"\n[ \t]*\n", body_chunk) if b.strip()]
        if len(blocks) < 3:
            continue
        if blocks and re.match(r"(?i)^Table\s+[A-Z0-9.]+", blocks[0]):
            rest0 = blocks[0].splitlines()[1:]
            blocks = (["\n".join(rest0).strip()] if rest0 and "\n".join(rest0).strip() else []) + blocks[1:]
        chunk_matched = False

        # Strategy 1: Horizontal cell-per-block table
        h_end = 0
        while h_end < min(len(blocks), 18) and "\n" not in blocks[h_end] and len(blocks[h_end]) < 45 and not re.match(r"^(?:TOI|KOI|TIC)[-\s]\d|^\d{2,5}\.\d", blocks[h_end]):
            h_end += 1
        if h_end >= 3:
            hdrs = blocks[:h_end]
            i_id = next((k for k, h in enumerate(hdrs) if ID_COL_HEAD.fullmatch(h)), None)
            i_per = next((k for k, h in enumerate(hdrs) if PERIOD_COL_HEAD.fullmatch(h)), None)
            data_cells = blocks[h_end:]
            if i_id is not None and i_per is not None and len(data_cells) >= h_end and len(data_cells) % h_end == 0:
                rows_ok, parsed_rows = 0, []
                for r0 in range(0, len(data_cells), h_end):
                    row_c = data_cells[r0:r0+h_end]
                    if any("\n" in c for c in row_c):
                        rows_ok = -1
                        break
                    id_cell, per_cell = row_c[i_id], row_c[i_per]
                    hs = names_in(id_cell)
                    pv = number(per_cell.split()[0].rstrip(",;∗*"))
                    if hs and pv is not None and 0.05 < pv < 1e5:
                        rows_ok += 1
                        parsed_rows.append((r0//h_end + 1, "  ".join(row_c), {n[0] for n in hs}, pv))
                if rows_ok >= 1 and rows_ok >= .6*(len(data_cells)//h_end):
                    for rnum, rline, keys, pv in parsed_rows:
                        out.append((f"{name}@tbl{ci}:{rnum}", None, rline, keys, None, None, pv))
                    chunk_matched = True

        # Strategy 2: Pure column-major table
        if not chunk_matched:
            for s in range(len(blocks)):
                k = s
                while k < len(blocks) and "\n" not in blocks[k] and len(blocks[k]) < 45 and not re.search(r"\d", blocks[k]):
                    k += 1
                ncol = k - s
                if ncol < 2 or k + ncol > len(blocks):
                    continue
                hdrs = blocks[s:k]
                i_id = next((idx for idx, h in enumerate(hdrs) if ID_COL_HEAD.fullmatch(h)), None)
                i_per = next((idx for idx, h in enumerate(hdrs) if PERIOD_COL_HEAD.fullmatch(h)), None)
                if i_id is None or i_per is None:
                    continue
                cols = [[x.strip() for x in blocks[k+idx].splitlines() if x.strip()] for idx in range(ncol)]
                if len(set(len(c) for c in cols)) != 1 or len(cols[0]) < 2:
                    continue
                tic_col = bool(re.search(r"(?i)\btic\b|target", hdrs[i_id]))
                added = 0
                for ridx, (id_ln, per_ln) in enumerate(zip(cols[i_id], cols[i_per]), 1):
                    hs = names_in(id_ln)
                    pv = number(per_ln.split()[0].rstrip(",;∗*"))
                    if hs and pv is not None and 0.05 < pv < 1e5:
                        keys = {n[0] for n in hs}
                        if tic_col:
                            keys |= {f"TIC {kk[2:]}" for kk in list(keys) if kk.startswith("# ")}
                        out.append((f"{name}@col{ci}:{ridx}", None, f"{id_ln}  P = {pv:g} d", keys, None, None, pv))
                        added += 1
                if added:
                    chunk_matched = True
                    break

        # Strategy 3: Split column-group table within the SAME table chunk
        if not chunk_matched:
            id_hdr_idx = next((idx for idx, b in enumerate(blocks) if "\n" not in b and ID_COL_HEAD.fullmatch(b)), None)
            per_hdr_idx = next((idx for idx, b in enumerate(blocks) if PERIOD_COL_HEAD.fullmatch(b.splitlines()[0].strip())), None)
            if id_hdr_idx is not None and per_hdr_idx is not None and id_hdr_idx < per_hdr_idx:
                g1_end = id_hdr_idx
                while g1_end < per_hdr_idx and "\n" not in blocks[g1_end] and len(blocks[g1_end]) < 45 and not re.search(r"\d", blocks[g1_end]):
                    g1_end += 1
                g1_cols = g1_end - id_hdr_idx
                g1_data = blocks[g1_end:per_hdr_idx]
                if g1_cols >= 1 and g1_data and len(g1_data) % g1_cols == 0:
                    id_lines = []
                    counts_ok = True
                    for sub in range(0, len(g1_data), g1_cols):
                        sub_cols = [[x.strip() for x in g1_data[sub+c].splitlines() if x.strip()] for c in range(g1_cols)]
                        if len(set(len(c) for c in sub_cols)) != 1:
                            counts_ok = False
                            break
                        id_lines.extend(sub_cols[0])
                    if counts_ok and len(id_lines) >= 2:
                        p_block = blocks[per_hdr_idx]
                        p_lines = p_block.splitlines()
                        if len(p_lines) == 1 and per_hdr_idx + 1 < len(blocks):
                            nxt = blocks[per_hdr_idx + 1]
                            nxt_lines = nxt.splitlines()
                            hdr_lines = [p_block]
                            d_start = 0
                            while d_start < len(nxt_lines) and not re.search(r"\d+\.\d+", nxt_lines[d_start]):
                                if not re.match(r"(?i)^(?:newly|validated|previously|other|table|continued)", nxt_lines[d_start].strip()):
                                    hdr_lines.append(nxt_lines[d_start])
                                d_start += 1
                            col_toks = []
                            for hl in hdr_lines:
                                col_toks.extend(re.findall(r"[A-Za-z][^\[(]*?(?:\[[^\]]+\]|\([^)]+\))", hl) or [hl.strip()])
                            n_g2_cols = len(col_toks)
                            data_text = "\n".join(nxt_lines[d_start:])
                            periods = _extract_table_periods(data_text, n_g2_cols) if n_g2_cols >= 1 else None
                            if periods and len(periods) == len(id_lines):
                                tic_col = bool(re.search(r"(?i)\btic\b|target", blocks[id_hdr_idx]))
                                for ridx, (id_ln, pv) in enumerate(zip(id_lines, periods), 1):
                                    hs = names_in(id_ln)
                                    if hs:
                                        keys = {n[0] for n in hs}
                                        if tic_col:
                                            keys |= {f"TIC {kk[2:]}" for kk in list(keys) if kk.startswith("# ")}
                                        out.append((f"{name}@grp{ci}:{ridx}", None, f"{id_ln}  P = {pv:g} d", keys, None, None, pv))
                                chunk_matched = True

        # Strategy 4: Single-line horizontal table
        if not chunk_matched:
            tlines = [ln.strip() for ln in body_chunk.splitlines() if ln.strip() and not re.match(r"(?i)^Table\s+[A-Z0-9.]+", ln.strip())]
            for li, hln in enumerate(tlines[:-1]):
                hcols = [c.strip() for c in re.split(r"\t|\|| {2,}", hln) if c.strip()]
                if len(hcols) < 2:
                    continue
                i_id = next((idx for idx, h in enumerate(hcols) if ID_COL_HEAD.fullmatch(h)), None)
                i_per = next((idx for idx, h in enumerate(hcols) if PERIOD_COL_HEAD.fullmatch(h)), None)
                if i_id is None or i_per is None:
                    continue
                added = 0
                for ridx, rln in enumerate(tlines[li+1:], 1):
                    rcols = [c.strip() for c in re.split(r"\t|\|| {2,}", rln) if c.strip()]
                    if len(rcols) != len(hcols):
                        continue
                    hs = names_in(rcols[i_id])
                    pv = number(rcols[i_per].split()[0].rstrip(",;∗*"))
                    if hs and pv is not None and 0.05 < pv < 1e5:
                        out.append((f"{name}@row{ci}:{ridx}", None, rln, {n[0] for n in hs}, None, None, pv))
                        added += 1
                if added:
                    chunk_matched = True
                    break

        # Safe fallback: unreadable table emits period=None with "table not read, look at the paper"
        if not chunk_matched and any(PERIOD_COL_HEAD.fullmatch(ln.strip()) for ln in body_chunk.splitlines()):
            t_keys = {n[0] for n in names_in(body_chunk) if not n[0].startswith("# ")}
            if t_keys:
                out.append((f"{name}@unread{ci}", None, f"table not read, look at the paper: {body_chunk[:300]}", t_keys, None, None, None))
    return out


FIXED_WIDTH = re.compile(r"\.(?:dat|mrt|tbl)(?:\.gz)?(?:@\d+)?$", re.I)


def own_lines(place, text, keys):
    """Of a table without separators, only the lines that name this star. Indexes made before 31 December 2026 kept the neighbours too, and their flags were read as this star's."""
    if not FIXED_WIDTH.search(place) or "@" not in place or not text:
        return text
    mine = [line for line in text.split("\n") if any(n[0] in keys for n in names_in(line))]
    return "\n".join(mine) if mine else text


def passages(name, text):
    """For PDF text (split at \\x0c): one entry per page naming a star (whole page as-is). For non-PDF text: passages around every star name or coordinate."""
    if "\x0c" in text:
        out = []
        for pi, page in enumerate(text.split("\x0c")):
            ks = {n[0] for n in names_in(page)}
            spot = next(((number(m[1]), number(m[2])) for m in PLACE.finditer(page) if None not in (number(m[1]), number(m[2])) and number(m[1]) <= 360 and -90 <= number(m[2]) <= 90), (None, None))
            if ks or spot != (None, None):
                out.append((f"{name}@p{pi+1}", None, page, ks, *spot, None))
        return out + _structured_table_rows(name, text)
    found, out = [(n[2], n[3], n[0], None) for n in names_in(text)]+[(m.start(), m.end(), None, (number(m[1]), number(m[2]))) for m in PLACE.finditer(text)], []
    group = []

    def close():
        a, b = group[0][0], max(g[1] for g in group)
        lo = text.rfind("\n\n", 0, max(0, a-AROUND))
        lo = lo+2 if lo != -1 else text.rfind("\n", 0, max(0, a-AROUND))+1
        hi = text.find("\n\n", min(len(text), b+AROUND))
        if hi == -1:
            hi_n = text.find("\n", min(len(text), b+AROUND))
            hi = hi_n if hi_n != -1 else len(text)
        # Never cut inside an XML <system>...</system> element
        if "<system" in text and "</system>" in text:
            sys_open = text.rfind("<system", 0, a + 1)
            sys_close = text.find("</system>", b)
            if sys_open != -1 and sys_close != -1:
                # Ensure no closing </system> lies between sys_open and a
                between = text.find("</system>", sys_open, a)
                if between == -1:
                    lo = min(lo, sys_open)
                    hi = max(hi, sys_close + len("</system>"))
        if FIXED_WIDTH.search(name):
            # One line is one object. The lines beside it are other stars, and their flags are not this one's
            lo = text.rfind("\n", 0, a)+1
            hi = text.find("\n", b)
            hi = len(text) if hi == -1 else hi
        spot = next((g[3] for g in group if g[3] and None not in g[3] and g[3][0] <= 360 and -90 <= g[3][1] <= 90), (None, None))
        out.append((f"{name}@{a}", None, text[lo:hi].strip() or text[max(0, a-AROUND):b+AROUND], {g[2] for g in group if g[2]}, *spot, None))
    for g in sorted(found, key=lambda g: g[:2]):
        if group and (g[0]-group[-1][1] > AROUND or g[0]-group[0][0] > 6*AROUND or FIXED_WIDTH.search(name) and "\n" in text[group[-1][1]:g[0]]):
            close()
            group = []
        group.append(g)
    if group:
        close()
    return out + _structured_table_rows(name, text)


def parsed(part):
    """For a second process. A file that cannot be read is said to be so and does not stop the others."""
    name, raw = part
    try:
        return rows_of(name, raw), None
    except Exception as exc:
        return [], f"{type(exc).__name__}: {str(exc)[:80]}"


def abridged(db, ids, most=None):
    """Return `(kept_ids, left_out, truncated_files)`. With `most=None` (default), NOTHING is cut.
    If an explicit `most` cap is passed, any inner table file exceeding `most` is named in `truncated_files` so it goes into `needs_open`."""
    if most is None:
        return sorted(ids), 0, []
    parts, out, trunc = {}, [], []
    for k in range(0, len(ids), 500):
        some = ids[k:k+500]
        for r, part, place, head, period in db.execute(f"SELECT id, part, place, head, period FROM row WHERE id IN ({','.join('?'*len(some))})", some):
            fbase = re.split(r"[:@]", str(place or ""))[0]
            is_tbl = bool(head) and head != "json" and not str(head).startswith("table:")
            parts.setdefault((part, fbase, is_tbl), []).append((r, period))
    for (_, fbase, is_tbl), rows in parts.items():
        rows.sort()
        if is_tbl and len(rows) > most:
            seen, first = set(), rows[:most]
            seen.update(None if p is None else round(p, 4) for _, p in first)
            for r, p in rows[most:]:
                if p is not None and round(p, 4) not in seen:
                    seen.add(round(p, 4)), first.append((r, p))
            if len(first) < len(rows):
                trunc.append(dict(file=fbase, kept=len(first), total=len(rows)))
            rows = first
        out += [r for r, _ in rows]
    return sorted(out), len(ids)-len(out), trunc


class Shelf:
    """The lists on this computer, each with its day, its address and its checksum, and an index of the names and places in it."""

    def __init__(self, home=HOME):
        self.home = Path(home)/"lists"

    def meta(self, name):
        p = self.home/name/"meta.json"
        return json.loads(p.read_text()) if p.is_file() else {}

    def refresh(self, one, net, hours=24, workers=None, patient=False):
        """Bring one list up to date. If that fails the old one stays, and says how old it is. Only a patient call also fetches what an earlier one had to leave."""
        folder, old = self.home/one["id"], self.meta(one["id"])

        def enough(old):
            """New enough, or tried without success within the last hour. A list with files still to be fetched goes on after an hour: 49 of them once kept eight stars waiting for a day."""
            limit = max(hours, one.get("every", 0)) if hours else 0
            if one.get("max_hours") is not None and hours:
                limit = min(limit, one["max_hours"])
            return bool(old.get("at") and old.get("made") == MADE and not (old.get("waiting") and (patient or time.time()-stamp(old["at"]) > 3600)) and (one.get("fresh") == "never" or time.time()-stamp(old["at"]) < limit*3600)
                        or hours > 0 and not patient and old.get("failed_at") and stamp(old["failed_at"]) > time.time()-3600)
        if enough(old):
            return old
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder/"lock", "w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:    # another program renews it just now. A star does not wait for that if there is a copy
                if not patient and (old.get("at") or one.get("grows")):    # a long list can take an hour the first time
                    return old or dict(id=one["id"], failed="another program is fetching it for the first time")
                fcntl.flock(lock, fcntl.LOCK_EX)
            old = self.meta(one["id"])
            if enough(old):
                return old
            fresh, begin = folder/f"new{os.getpid()}.sqlite", now()
            fresh.unlink(missing_ok=True)
            half = folder/f"half{MADE}.sqlite"    # what a broken attempt had already fetched
            base = half if half.is_file() else folder/"index.sqlite" if old.get("made") == MADE and (folder/"index.sqlite").is_file() else None
            if base:
                shutil.copyfile(base, fresh)
            db = sqlite3.connect(fresh)
            db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; CREATE TABLE IF NOT EXISTS part(id INTEGER PRIMARY KEY, name TEXT UNIQUE, url TEXT, title TEXT, mark TEXT, sha TEXT, bytes INT, rows INT, wrong TEXT);"
                             "CREATE TABLE IF NOT EXISTS row(id INTEGER PRIMARY KEY, part INT, place TEXT, head TEXT, text TEXT, ra REAL, dec REAL, period REAL); CREATE TABLE IF NOT EXISTS name(name TEXT, row INT);"
                             "CREATE INDEX IF NOT EXISTS by_name ON name(name); CREATE INDEX IF NOT EXISTS by_row ON name(row); CREATE INDEX IF NOT EXISTS by_dec ON row(dec) WHERE dec IS NOT NULL; CREATE INDEX IF NOT EXISTS by_part ON row(part);")
            columns.ensure_column_doc_table(db)
            have = {n: (m, i) for n, m, i in db.execute("SELECT name, mark, id FROM part")}
            seen, notes, wait = set(), [], []
            try:
                executor = ThreadPoolExecutor(workers) if workers == 1 else ProcessPoolExecutor(
                    workers or min(8, os.cpu_count() or 2), mp_context=get_context("forkserver"))
                with executor as pool:    # up to Python 3.13 a helper would be a copy of this program with all its locks, and an archive then stayed locked for ever
                    def put(part, job):
                        rows, wrong = job.result()
                        if one["id"] == "small_lists":
                            need(not wrong and len(rows) == part["expected_rows"], f"unread rows in {part['name']}")
                        if one["id"] == "zenodo_files" and rows:
                            by_file = {}
                            for row in rows:
                                by_file.setdefault(re.split(r"[:@]", row[0])[0], []).append(row)
                            kept_rows, pub_cache = [], {}
                            try:
                                for fbase, frows in by_file.items():
                                    head0 = next((r[1] for r in frows if r[1]), None)
                                    first_txt = frows[0][2] if head0 is None else None
                                    if head0 and head0 != "json" and _public_header_cols(head0):
                                        hcols = [h.strip() for h in next(csv.reader([head0[1:]], delimiter=head0[0]))]
                                        for r in frows:
                                            rd = dict(zip(hcols, (c.strip() for c in next(csv.reader(io.StringIO(r[2]), delimiter=head0[0])))))
                                            if not is_public_table_copy(r[0], head0, row_data=rd, shelf=self, _cache=pub_cache):
                                                kept_rows.append(r)
                                    else:
                                        kept_rows.extend(frows)
                            finally:
                                _close_public_cache(pub_cache)
                            rows = kept_rows
                        if part["name"] in have:
                            db.execute("DELETE FROM name WHERE row IN (SELECT id FROM row WHERE part=?)", (have[part["name"]][1],))
                            db.execute("DELETE FROM row WHERE part=?", (have[part["name"]][1],))
                            db.execute("DELETE FROM part WHERE id=?", (have[part["name"]][1],))
                            db.execute("DELETE FROM column_doc WHERE part=?", (part["name"],))
                        at = db.execute("INSERT INTO part(name, url, title, mark, sha, bytes, rows, wrong) VALUES (?,?,?,?,?,?,?,?)", (part["name"], part["url"], part.get("title"), part["mark"], part["sha"], part["bytes"], len(rows), wrong)).lastrowid
                        if part.get("column_docs"):
                            columns.store_column_docs(db, part["name"], part["column_docs"], part.get("url") or part["name"])
                        for place, head, text, keys, ra, dec, period in rows:
                            if one["id"] == "small_lists":
                                keys = small_lists.identifiers(head, text)
                            r = db.execute("INSERT INTO row(part, place, head, text, ra, dec, period) VALUES (?,?,?,?,?,?,?)", (at, place, head, text, ra, dec, period)).lastrowid
                            db.executemany("INSERT INTO name VALUES (?,?)", [(k, r) for k in keys])
                    known = lambda name, mark: name in have and have[name][0] == mark
                    known.patient = patient
                    known.home = self.home
                    known.names, known.extra = list(have), {k: old[k] for k in ("whole_at", "waiting") if old.get(k)}
                    known.marks = {n: v[0] for n, v in have.items()}
                    for part in one["fetch"](net, known, notes, old):
                        need(part["name"] not in seen, f"{part['name']} came twice")
                        seen.add(part["name"])
                        if part.get("raw") is None:
                            need(part["name"] in have, f"{part['name']} is not here")
                            continue
                        raw = part.pop("raw")
                        part.update(sha=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
                        wait.append((part, pool.submit(parsed, (part["name"], raw))))
                        while len(wait) > 40 or wait and wait[0][1].done():
                            put(*wait.pop(0))
                    for w in wait:
                        put(*w)
                for gone in set(have)-seen:
                    db.execute("DELETE FROM name WHERE row IN (SELECT id FROM row WHERE part=?)", (have[gone][1],))
                    db.execute("DELETE FROM row WHERE part=?", (have[gone][1],))
                    db.execute("DELETE FROM part WHERE id=?", (have[gone][1],))
                    db.execute("DELETE FROM column_doc WHERE part=?", (gone,))
                rows, = db.execute("SELECT count(*) FROM row").fetchone()
                need(rows, "the list is empty")
                need(rows > .7*old.get("rows", 0) or old.get("made") != MADE, f"only {rows} rows, and {old.get('rows')} before")
                parts = db.execute("SELECT name, url, sha, bytes, wrong FROM part ORDER BY name").fetchall()
                db.commit()
                db.close()
                meta = dict(id=one["id"], name=one["name"], at=begin, made=MADE, url=one["url"], rows=rows, parts=len(parts), bytes=sum(p[3] for p in parts), sha256=hashlib.sha256("".join(p[2] for p in parts).encode()).hexdigest(),
                            unread=sorted(set([p[0] for p in parts if p[4]]+notes+([n for n in old.get("unread", []) if n.split(":")[0].split("/")[0] in {x.split("/")[0] for x in seen}] if one.get("grows") else []))), **known.extra)
                fresh.replace(folder/"index.sqlite")
                half.unlink(missing_ok=True)
            except Exception as exc:
                try:
                    db.commit()
                    db.close()
                    fresh.replace(half) if one.get("grows") else fresh.unlink(missing_ok=True)
                except (sqlite3.Error, OSError):
                    fresh.unlink(missing_ok=True)
                meta = dict(old, id=one["id"], failed=f"{type(exc).__name__}: {str(exc)[:160]}", failed_at=begin)
            part = folder/"meta.part"
            part.write_text(json.dumps(meta, indent=1)+"\n")
            part.replace(folder/"meta.json")
            return meta

    def look(self, ask, who):
        """Every row with a name of the star or at its place. The same as an answer of an archive, with the day of the copy."""
        one, meta = ask["list"], self.meta(ask["list"]["id"])
        done = dict(url=meta.get("url") or one["url"], form=ask["form"], names=sorted(who["keys"]), at=meta.get("at") or now(), as_of=meta.get("at"), looked=now(), status=None, tries=1, error=None, sha256=meta.get("sha256"), bytes=meta.get("bytes"))
        path = self.home/one["id"]/"index.sqlite"
        if not meta.get("at") or meta.get("made") != MADE or not path.is_file():
            return dict(done, error=f"the list could not be fetched ({meta.get('failed', 'never tried')})"), None
        if one.get("fresh") != "never" and time.time()-stamp(meta["at"]) > OLDEST*86400+2*3600*one.get("every", 0):
            return dict(done, error=f"the copy is of {meta['at'][:10]} and could not be renewed ({meta.get('failed', 'not tried')})"), None
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            ids = {r for k in who["keys"] for r, in db.execute("SELECT row FROM name WHERE name=?", (k,))}
            if who.get("ra") is not None:
                fast = math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*30/3.6e6
                wide = one.get("near", AGREE)/3600+fast
                ids |= {r for r, ra in db.execute("SELECT id, ra FROM row WHERE dec BETWEEN ? AND ?", (who["dec"]-wide, who["dec"]+wide)) if abs((ra-who["ra"]+180) % 360-180)*math.cos(math.radians(who["dec"])) <= wide}
            wanted, left_out, truncated = abridged(db, sorted(ids), most=one.get("row_cap"))
            rows, skipped, pub_cache = [], 0, {}
            try:
                for r in wanted:
                    place, head, text, ra, dec, period, part_id, name, url, title, sha = db.execute("SELECT row.place, head, text, ra, dec, period, row.part, part.name, url, title, sha FROM row JOIN part ON part.id=row.part WHERE row.id=?", (r,)).fetchone()
                    whole_text, text = text, own_lines(place, text, who["keys"])
                    data, table_heading = None, ""
                    if head == "json":
                        try:
                            data = json.loads(text)
                        except ValueError:
                            data = None
                    elif head and head.startswith("table:"):
                        table_heading = head[6:]
                    elif head:
                        data = dict(zip((h.strip() for h in next(csv.reader([head[1:]], delimiter=head[0]))), (c.strip() for c in next(csv.reader(io.StringIO(text), delimiter=head[0])))))
                    if one["id"] == "zenodo_files" and data and head and not table_heading and head != "json":
                        if is_public_table_copy(place, head, row_data=data, shelf=self, _cache=pub_cache):
                            skipped += 1
                            continue
                    keys = [k for k, in db.execute("SELECT name FROM name WHERE row=?", (r,))]
                    if text != whole_text:
                        here = {n[0] for n in names_in(text)}
                        keys = [k for k in keys if k in here]
                    planets = [f"{kind} {m[1]}.{m[2]}" for i, kind in (headed(list(data))[0] if data and head != "json" else ()) if kind for m in [re.fullmatch(r"0*(\d+)\.(\d\d)", str(list(data.values())[i]).strip())] if m]
                    rows.append(scrub_obj(dict(known=keys, planet_names=" ; ".join(planets), id=place, title=title or "", text=text, names=" ; ".join(k if not k.startswith("# ") else k[2:] for k in keys if k in who["keys"] or len(keys) < 9), data=data, url=url, ra=ra, dec=dec, period=period, sha256=sha, part=name, **(dict(table_heading=table_heading) if table_heading else {}))))
            finally:
                _close_public_cache(pub_cache)
        finally:
            db.close()
        waiting_raw = meta.get("waiting", [])
        waiting = len(waiting_raw) if isinstance(waiting_raw, (list, dict)) else (1 if waiting_raw else 0)
        wait_msg = None
        if isinstance(waiting_raw, dict) and waiting_raw.get("missing"):
            wait_msg = str(waiting_raw["missing"])
        elif waiting:
            wait_msg = one.get("rest", "the attached files of {} deposits are still to be fetched").format(waiting)
        return done, dict(rows=rows, total=max(0, len(ids)-left_out-skipped)+waiting, **(dict(truncated=truncated) if truncated else {}), **(dict(why=wait_msg) if wait_msg else {}))


MADE = 1    # a new way to read lists makes the old indexes useless
OLDEST = 7    # days a list may be old when it cannot be renewed


# ---- what each list is and how it is fetched
NEA = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?format=csv&query={q}"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"


def whole(net, form, tag="list", rows=None, sofar=None, **values):
    """One download for a list. A list is worth nothing if a part of it is missing, so what is not whole is asked for with patience, and then stops the list. `rows` says how many have to come, `sofar` how many of a long list came before."""
    ask = dict(question(form, **values), unsaved=True, timeout=400, tries=6 if getattr(net, "patient", True) else 4, **{k: v for k, v in (("rows", rows), ("sofar", sofar)) if v is not None})
    done, body = net.bring(ask, tag)
    need(body is not None, f"{done['error']} at {urllib.parse.urlsplit(done['url']).hostname}")
    return done, body


def tap_table(table, columns="*"):
    """A table of the NASA Exoplanet Archive, checked against the number of rows that the archive itself counts."""
    def fetch(net, have, notes, old):
        done, body = whole(net, NEA, q=f"select count(*) from {table}")
        count = int(body.decode().split()[1])
        done, body = whole(net, NEA, rows=count, q=f"select {columns} from {table}")
        yield dict(name=f"{table}.csv", url=done["url"], mark=done["sha256"], raw=body)
    return fetch


def csv_file(url, *columns):
    """A table at a fixed address. Its last row has to be as long as its first, or it was cut off."""
    def fetch(net, have, notes, old):
        done, body = whole(net, url)
        rows = list(csv.reader(io.StringIO(body.decode(errors="replace"))))
        need(len(rows) > 2 and all(c in rows[0] for c in columns), "it is not the table it should be")
        need(all(len(r) == len(rows[0]) for r in rows if r) and body.endswith(b"\n"), "the table was cut off")
        yield dict(name=url.split("?")[0].rsplit("/", 1)[-1]+".csv", url=url, mark=done["sha256"], raw=body)
    return fetch


def vizier_rows(text):
    """The rows of every table in an answer of VizieR: (name of the table, the row)."""
    for block in re.split(r"(?m)^#Table[^\n]*\n", text)[1:]:
        name = re.search(r"(?m)^#Name: (\S+)", block)
        lines = [x for x in block.split("\n#RESOURCE")[0].splitlines() if x.strip() and not x.startswith("#")]
        if name and len(lines) > 2:
            header = [h.strip() for h in lines[0].split("\t")]
            yield from ((name[1], dict(zip(header, (c.strip() for c in x.split("\t"))))) for x in after_rule(lines))


def vizier_tables(catalogues, most=130_000):
    """Published tables at VizieR. A catalogue that is not there answers 200 with an empty page, so the number of rows is asked first."""
    def one(net, have, code):
        _, head = whole(net, VIZIER+"-meta.all&-source={c}", c=code)
        text = head.decode(errors="replace")
        tables = re.findall(r"(?m)^#Name: (\S+)\n#Title:\s*\n#INFO\s+nrows=(\d+)[^\n]*(?:\n#[ \t]+(\S.*))?", text)
        called = re.search(r"(?m)^#Title: (\S.*)", text)
        need(tables, f"VizieR has no catalogue {code}")
        out = []
        for name, rows, title in tables:
            title = called[1] if called else title
            if not 0 < int(rows) <= most:
                continue
            part = dict(name=name+".tsv", url=f"https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source={urllib.parse.quote(name)}", title=title.strip(), mark=rows, raw=None)
            if not have(part["name"], rows):
                _, body = whole(net, VIZIER+"-source={c}&-out.max=unlimited&-out.all&-out.add=_RAJ,_DEJ", rows=int(rows), c=name)
                decoded = body.decode(errors="replace")
                col_docs = columns.parse_vizier_columns(decoded, source=part["url"])
                if col_docs:
                    part["column_docs"] = col_docs
                part["raw"] = "\n".join(x for x in decoded.splitlines() if x.strip() and not x.startswith("#")).encode()+b"\n"
            out.append(part)
        return out

    def fetch(net, have, notes, old):
        with ThreadPoolExecutor(5) as pool:
            for job in [pool.submit(one, net, have, c) for c in catalogues]:
                yield from job.result()
    return fetch


def deposits(queries=(), records=(), most=300):
    """The newest version of records of Zenodo with their attached tables and texts. The search of Zenodo does not look into attached files."""
    keep = ("csv tsv psv txt md json jsonl tex dat tbl mrt ecsv zip gz tgz pdf".split())

    def fetch(net, have, notes, old):
        found, begin, since = {}, now(), getattr(have, "extra", {}).get("whole_at") if queries else None
        patient = getattr(have, "patient", True)
        if since and patient and time.time()-stamp(since) > 7*86400 or not old.get("at"):
            since = None
        for q in queries:    # once a week everything, on the other days what has changed since the last time
            page, total = 1, 1
            q += f" AND updated:[{old['at'][:10]} TO *]" if since else ""
            while (page-1)*10 < total:
                need(page <= most, f"more than {most*10} records for one question")
                _, body = whole(net, "https://zenodo.org/api/records?size=10&page={page}&sort=oldest&q={q}", q=q, page=page)    # longer pages are often cut off
                got = json.loads(body)["hits"]
                total = got["total"]
                found.update({str(r["id"]): r for r in got["hits"]})
                page += 1
        end, waiting = time.monotonic()+(BUDGET if patient or not since else 60), {}
        for r, title in (getattr(have, "extra", {}).pop("waiting", None) or {}).items():
            if since and r not in found:
                found[r] = dict(id=int(r), later=True, metadata=dict(title=title))
        for r in set(map(str, records))-set(found):
            one_record = json.loads(whole(net, "https://zenodo.org/api/records/{r}", r=r)[1])    # the number of all versions together gives the newest one
            found[str(one_record["id"])] = one_record

        if since:
            yield from (dict(name=n, url=None, mark=None, raw=None) for n in have.names if n.split("/")[0] not in found)
        elif queries:
            have.extra["whole_at"] = begin

        def one(r):
            data, out = found[r], []
            if data.get("later"):    # left over from the last time
                if time.monotonic() > end:
                    waiting[r] = data["metadata"]["title"]
                    return [dict(name=n, url=None, mark=None, raw=None) for n in have.names if n.split("/")[0] == r]
                data = json.loads(whole(net, "https://zenodo.org/api/records/{r}", r=r)[1])
            about, link = data["metadata"], f"https://zenodo.org/records/{r}"
            title = re.sub(r"<[^>]+>", "", about.get("title") or "")
            text = f"{title}\n\n"+re.sub(r"<[^>]+>", " ", str(about.get("description") or ""))+"\n\n"+" ; ".join([*(about.get("keywords") or []), *(str(c.get("name")) for c in about.get("creators") or [])])+f"\n\npublished {about.get('publication_date')} doi {data.get('doi')}, all versions {data.get('conceptdoi')}\n"
            out.append(dict(name=f"{r}/record.md", url=link, title=title, mark=str(data.get("modified")), raw=None if have(f"{r}/record.md", str(data.get("modified"))) else text.encode()))
            files, room, most_files = data.get("files") or [], ROOM if queries else 2*SMALL, 25
            if queries and r not in records and (str(about.get("publication_date")) < "2024" or not OURS.search(text)):
                files = []    # a talk or a paper of long ago. Its title and summary are enough
            elif queries and names_in(title) and r not in records:
                room, most_files = 4_000_000, 6    # about one star, which its title names
            wanted = []
            for f in sorted(files, key=lambda f: (f["key"].lower().rsplit(".", 1)[-1] not in ("md", "csv", "pdf"), int(f["size"]))):
                size = int(f["size"])
                if f["key"].lower().rsplit(".", 1)[-1] not in keep or size < 3:    # an empty file would be taken for an answer that did not come
                    continue
                if size > room or len(wanted) >= most_files:
                    notes.append(f"{r}/{f['key']}: {size/1e6:.0f} MB")
                    continue
                room -= size
                wanted.append(dict(name=f"{r}/{f['key']}", url=link, title=title, mark=str(f.get("checksum")), raw=None, size=size))
            new = [p for p in wanted if not have(p["name"], p["mark"])]
            for p in new:
                if queries and time.monotonic() > end:
                    waiting[r] = title
                    wanted.remove(p)
                    continue
                try:
                    p["raw"] = whole(net, "https://zenodo.org/api/records/{r}/files/{f}/content", r=data["id"], f=p["name"].split("/", 1)[1])[1]
                    need(not p["mark"].startswith("md5:") or hashlib.md5(p["raw"]).hexdigest() == p["mark"][4:], f"{p['name']} is not the file that its checksum names")
                except ValueError as exc:
                    if not queries:
                        raise
                    wanted.remove(p)    # one file must not stop hundreds of others
                    if re.search(r"HTTP 4(?!08|29)|too large", str(exc)):
                        notes.append(f"{p['name']}: {str(exc)[:80]}")
                    else:
                        waiting[r] = title
            for p in wanted:
                p.pop("size")
            out += wanted
            return out

        def first(r):
            """Lists of candidates before deposits about one star, whose name stands in the title where the live search of Zenodo finds it."""
            title = str(found[r]["metadata"].get("title"))
            return r not in records, bool(names_in(title)), not re.search(r"(?i)candidate|catalog|search|survey", title), -int(r)
        with ThreadPoolExecutor(3) as pool:
            wrong = None
            for r, job in [(r, pool.submit(one, r)) for r in sorted(found, key=first)]:
                try:
                    yield from job.result()
                except ValueError as exc:
                    if queries:    # it waits for the next time, with what is here of it
                        waiting[r] = str(found[r]["metadata"].get("title"))
                        yield from (dict(name=n, url=None, mark=None, raw=None) for n in have.names if n.split("/")[0] == r)
                    else:
                        wrong = wrong or exc
            need(not wrong, f"{wrong}")
            if waiting:
                have.extra["waiting"] = waiting
    return fetch


def once(name, days, make):
    """A long listing that two steps need, kept for some days."""
    path = HOME/name
    if path.is_file() and time.time()-path.stat().st_mtime < days*86400:
        return json.loads(path.read_text())
    got = make()
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(f".{os.getpid()}.{threading.get_ident()}")
    part.write_text(json.dumps(got, ensure_ascii=False))
    part.replace(path)
    return got


def catalogues(net):
    """Every catalogue of VizieR with its paper, from DataCite, where the CDS registers each. VizieR itself has no list that can be asked for whole."""
    def make():
        out = {}
        for a in registered(net, "prefix=10.26093&fields[dois]=identifiers,titles,descriptions,subjects,relatedIdentifiers,publicationYear,creators", "catalogues of VizieR"):
            said = html.unescape(" ".join(x.get("description") or "" for x in a.get("descriptions") or []))
            others = [str(r.get("relatedIdentifier")) for r in a.get("relatedIdentifiers") or [] if r.get("relationType") == "IsSupplementTo"]
            full = re.search(r"with title '\s*(.+?)\.?[`\s]*'\s*\(bibcode", said, re.S)
            short = html.unescape(" ".join(str(x.get("title")) for x in a.get("titles") or []))
            for i in a.get("identifiers") or []:
                if i.get("identifierType") == "internal ID":
                    out[i["identifier"]] = dict(id=i["identifier"], short=short, title=" ".join(full[1].split()) if full else short, who=str((a.get("creators") or [{}])[0].get("name") or ""), year=str(a.get("publicationYear") or ""),
                                                bibcode=html.unescape(next((x for x in others if re.fullmatch(r"\d{4}[A-Za-z&;.]+.*\w", x)), "")), doi=next((x for x in others if x.startswith("10.") and not x.startswith("10.26093")), ""), about=" ; ".join(str(x.get("subject")) for x in a.get("subjects") or []))
        need(out, "DataCite has no catalogue of VizieR")
        return sorted(out.values(), key=lambda c: c["id"])
    return once("catalogues.json", 6, make)


SKY, SKY_LOCK = {}, threading.Lock()    # the listing in memory: code of the catalogue -> its paper


def paper_of(table):
    """The paper behind a table of VizieR, or nothing. J/AJ/161/24/table1 belongs to J/AJ/161/24."""
    with SKY_LOCK:
        if not SKY and (HOME/"catalogues.json").is_file():
            SKY.update({c["id"]: c for c in json.loads((HOME/"catalogues.json").read_text())})
    parts = table.split("/")
    return next((SKY[c] for n in range(len(parts), 1, -1) for c in ["/".join(parts[:n])] if c in SKY), None)


PLANETS = re.compile(r"(?i)exoplanet|planet|\bTESS\b|\bKepler\b|\bK2\b|\bKOIs?\b|\bTOIs?\b|transit(?:s|ing)?\b|CoRoT|\bWASP|\bHATS?\b|CHEOPS|PLATO")
NO_PLANETS = re.compile(r"(?i)galax|quasar|asteroid|jovian|saturn|uranus|satellites? pos|planetary nebula|microlens|lensing|comet|supernova|\bAGN\b|\bmercury\b|\bmars\b|\bpluto\b|white dwarf")
BAD = ("****Unclosed", "****(Skipped)", "Error=The database is not", "Error=Table or Catalog")


def vizier_answer(net, words, timeout=300, tries=4):
    """One question to VizieR in the body of the request, because a list of catalogues is longer than an address may be."""
    done, body = net.bring(dict(url=VIZIER.rstrip("?"), data=words.replace("+", "%2B"), form="vizier tables", unsaved=True, timeout=timeout, tries=tries), "list")
    return done, "" if body is None else body.decode(errors="replace")


def described(text, asked):
    """{catalogue: its tables with rows and columns} from an answer about several catalogues. The last one counts only if the answer was not broken off."""
    blocks, out = re.split(r"(?m)^#RESOURCE=", text)[1:], {}
    for i, block in enumerate(blocks):
        name = re.search(r"(?m)^#Name: (\S+)", block)
        if not name or i == len(blocks)-1 and len(blocks) < len(asked) or any(b in block for b in BAD):
            continue
        if name[1] not in asked:    # a catalogue with one table goes under the name of the table, and its number of rows stands above
            code, rows = next((c for c in asked if name[1].startswith(c+"/")), None), re.search(r"(?m)^#INFO\tnrows=(\d+)", block)
            if code and rows:
                out[code] = [dict(name=name[1], rows=int(rows[1]), title="", columns=[(c[0], c[1]) for c in re.findall(r"(?m)^#Column\t(\S+)[^\n]*?\[ucd=([^\]\n]*)\]", block)])]
            continue
        out[name[1]] = [dict(name=m[1], rows=int(m[2]), title=(m[3] or "").strip(), columns=[(c[0], c[1]) for c in re.findall(r"(?m)^#Column\t(\S+)[^\n]*?\[ucd=([^\]\n]*)\]", part)])
                        for part in re.split(r"(?m)^#Table\t", block)[1:] for m in [re.search(r"(?m)^#Name: (\S+)\n#Title:[^\n]*\n#INFO\s+nrows=(\d+)[^\n]*(?:\n#[ \t]+(\S.*))?", part)] if m]
    return out


def of_stars(table, most):
    """Is this a table with one row for a star or planet? The points of one light curve or one spectrum name nobody."""
    names = [c for c, ucd in table["columns"] if ucd.startswith(("meta.id", "pos.eq.ra")) or any(re.fullmatch(p, c.lower()) for _, p in COLUMNS)]
    return 0 < table["rows"] <= most and not (all(c.lower() in ("filename", "file", "filekey", "index", "seq", "inst", "tel", "telescope", "instrument", "ref", "r_name", "filter", "obs") for c in names))


def published(net, have, notes, old, most=30_000):
    """The tables of every paper about planets, TESS, Kepler or K2 that VizieR has, and the titles of all other catalogues. The first time takes about an hour, so a run stops after BUDGET and the next goes on."""
    every, patient = catalogues(net), getattr(have, "patient", True)
    end = time.monotonic()+(BUDGET if patient else 60)
    lines = {}
    for c in every:
        lines.setdefault(c["year"] or "none", []).append(json.dumps(c, ensure_ascii=False))
    for year, some in sorted(lines.items()):
        raw = "\n".join(some).encode()+b"\n"
        mark = hashlib.sha256(raw).hexdigest()
        yield dict(name=f"index/{year}.jsonl", url="https://vizier.cfa.harvard.edu/", title="", mark=mark, raw=None if have(f"index/{year}.jsonl", mark) else raw)
    of = lambda c: c["short"]+" ; "+c["title"]+" ; "+c["about"]
    chosen = {c["id"]: c for c in every if c["id"].startswith("J/") and PLANETS.search(of(c)) and (not NO_PLANETS.search(of(c)) or "Exoplanets" in c["about"])}
    here = {}
    for n in getattr(have, "names", []):
        if not n.startswith("index/"):
            here.setdefault(n.rsplit("/", 1)[0], []).append(n)
    for c in set(here) & set(chosen):
        yield from (dict(name=n, url=None, mark=None, raw=None) for n in here[c])
    urgent = lambda c: (bool(names_in(c["short"]+" "+c["title"])), not re.search(r"(?i)candidate|false.positive|validat|\bTOIs?\b|\bKOIs?\b|TESS|K2", of(c)), not re.search(r"(?i)stars|planets|hosts|catalog|survey|systems|candidates", of(c)), -int(c["year"] or 0) if c["year"].isdigit() else 0)
    todo = [c["id"] for c in sorted((c for i, c in chosen.items() if i not in here), key=urgent)]
    left = {i: chosen[i]["short"] for i in todo}

    def some(ids):
        """The parts of a few catalogues. What does not come whole is asked for once more alone, and after that it waits for the next run."""
        out, tables = {}, []
        if time.monotonic() > end:
            return out
        got = {}
        for group in [ids]+[[i] for i in ids]:
            group = [i for i in group if i not in got]
            if group and time.monotonic() < end+60:
                done, text = vizier_answer(net, "-meta.all&-source="+",".join(group), 120, 2)
                got.update(described(text, group))
                if len(group) == 1 and not got.get(group[0]) and ("Catalog not found" in str(done["error"]) or text and "#RESOURCE=" not in text):    # DataCite knows it, and VizieR has no table of it
                    got[group[0]] = []
                    notes.append(f"{group[0]}: no table at VizieR")
        for i in ids:
            if i in got:
                room = most*(4 if re.search(r"(?i)candidate|false.positive|\bTOIs?\b|\bKOIs?\b", of(chosen[i])) else 1)    # the largest tables hold every star of a mission, and the question by place finds those
                good = [t for t in got[i] if of_stars(t, room)]
                notes.extend(f"{t['name']}: {t['rows']} rows" for t in got[i] if t["rows"] > room)
                tables += good
                out[i] = [] if good else [dict(name=f"{i}/none.txt", url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source="+urllib.parse.quote(i), title="", mark="0", raw=b"no table with one row for each star\n")]
        wanted, size = [[]], 0
        for t in sorted(tables, key=lambda t: t["rows"]):
            if wanted[-1] and (size+t["rows"] > 12_000 or len(wanted[-1]) > 11):
                wanted.append([])
                size = 0
            wanted[-1].append(t)
            size += t["rows"]
        failed = set()
        for group in wanted:
            came = {}
            for again in [group]+[[t] for t in group]:
                again = [t for t in again if t["name"] not in came]
                if again and time.monotonic() < end+180:
                    text = vizier_answer(net, "-source="+",".join(t["name"] for t in again)+"&-out.max=unlimited&-out.all&-out.add=_RAJ,_DEJ", 240, 2)[1]
                    for block in re.split(r"(?m)^#Table[^\n]*\n", text)[1:]:
                        name = re.search(r"(?m)^#Name: (\S+)", block)
                        section = block.split("\n#RESOURCE")[0]
                        lines = [x for x in section.splitlines() if x.strip() and not x.startswith("#")]
                        t = next((t for t in again if name and t["name"] == name[1]), None)
                        if t and len(after_rule(lines)) == t["rows"]:
                            came[t["name"]] = ("\n".join(lines).encode()+b"\n", columns.parse_vizier_columns(section, source="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source="+urllib.parse.quote(t["name"])))
            for t in group:
                i = next(i for i in ids if t["name"].startswith(i+"/") or t["name"] == i)
                if t["name"] not in came:
                    failed.add(i)
                    continue
                c = chosen[i]
                raw_bytes, col_docs = came[t["name"]]
                part = dict(name=f"{i}/{t['name'][len(i)+1:] or 'table'}.tsv", url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source="+urllib.parse.quote(t["name"]), mark=str(t["rows"]), raw=raw_bytes, title=json.dumps(dict(c, table=t["title"], about=""), ensure_ascii=False))
                if col_docs:
                    part["column_docs"] = col_docs
                out[i].append(part)
        return {i: parts for i, parts in out.items() if i not in failed}
    with ThreadPoolExecutor(6) as pool:
        for job in as_completed([pool.submit(some, todo[n:n+8]) for n in range(0, len(todo), 8)]):
            for i, parts in job.result().items():
                left.pop(i, None)
                yield from parts
    getattr(have, "extra", {}).pop("waiting", None)
    if left:
        have.extra["waiting"] = left


DISPOSITION = re.compile(r"(?i)[a-z]{0,6}[-_.]?disp\w*|koi_pdisposition|v?flag(?:fp|v)?|verdict|vet\w*|(?:final|new|our)[-_]?(?:class|status)|status|elab\w*|ml_?\w+|pred\w*")
FOLLOWED = re.compile(r"(?i)companion|speckle|imaging|adaptive|multiplicity|binar|radial.?veloc|\bRVs?\b|v\W?sin|high.resolution|follow.?up|eclips|false.positive|contrast|double star|visual")


def kind_of(d, *titles):
    """What a row of a published table is for somebody who looks for earlier work: a planet, an observation that tests one, or only the star."""
    heads, _, _, periods = headed(list(d))
    values, words = list(d.values()), " ".join(titles)
    if any(number(values[i]) for i in periods) or any(v and DISPOSITION.fullmatch(k) for k, v in d.items()) or re.search(r"(?i)candidate|false.positive|validat|planet param|\bTOIs?\b|\bKOIs?\b", titles[-1] or ""):
        return "planet"
    return "follow-up" if FOLLOWED.search(words) or any(re.fullmatch(r"(?i)e?_?(?:RV|HRV|vsini|Sep|rho|DKmag|dmag|K|RUWE)", k) and v for k, v in d.items()) else "star"


def cells(d, most=None):
    """A row in words, with what says most about a planet in front and without the empty columns."""
    first = lambda k: 0 if re.search(r"(?i)^(?:TIC|TOI|CTOI|KOI|KIC|EPIC|Name|Star|Planet|HD)$", k) else 1 if PERIOD.fullmatch(k.lower()) or DISPOSITION.fullmatch(k) or re.search(r"(?i)fpp|prob|comm|note", k) else 3 if k.startswith(("e_", "E_", "r_", "u_", "_", "recno")) else 2
    s = "; ".join(f"{k} {v}" for k, v in sorted(d.items(), key=lambda x: first(x[0])) if v and not k.startswith(("_RA", "_DE", "recno")))
    return s[:most] if most is not None else s


def named(who):
    return who.split(",")[0].split()[0] if who.strip() else ""


def from_vizier(row):
    """A row of the shelf becomes a paper with this row as its passage."""
    if row["part"].startswith("index/"):
        c = row["data"] or {}
        return dict(row, work=True, id=c.get("id"), title=c.get("title") or "", short=c.get("short"), doi=c.get("doi") or "", bibcode=c.get("bibcode"), year=c.get("bibcode", "")[:4] or c.get("year"), text=c.get("short") or "", data=None, period=None,
                    url="https://ui.adsabs.harvard.edu/abs/"+urllib.parse.quote(c["bibcode"]) if c.get("bibcode") else "https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source="+urllib.parse.quote(str(c.get("id"))))
    c, d = json.loads(row["title"]), row["data"] or {}
    return paper_row(dict(row, id=row["part"].rsplit(".", 1)[0]), c, d, c.get("table") or "")


def paper_row(row, c, d, about):
    """The same for a row that VizieR gave today."""
    return dict(row, work=True, title=c["title"], short=c["short"], doi=c["doi"], bibcode=c["bibcode"], year=c["bibcode"][:4] or c["year"], author=named(c["who"]), row_kind=kind_of(d, c["short"], about), row_text=f"{row['id']}"+(f" ({about})" if about else "")+": "+cells(d), data=d,
                url="https://ui.adsabs.harvard.edu/abs/"+urllib.parse.quote(c["bibcode"]) if c["bibcode"] else row.get("url"))


def published_says(d, row):
    """What a published table says about a candidate, via JUDGED_BY. Unlisted and PROGRAM/ODDS tables are notes ('MENTION')."""
    if not row.get("row_kind"):
        return "MENTION", ""
    return _table_says(d, row, f"{row.get('author') or 'a paper'} {row.get('year')} ({row.get('bibcode')}), {row['id']}", strict=True)


SURVEYS_SAY = ((3, r"\b(?:candidates|TOIs|KOIs|objects of interest)\b"), (2, r"\bvalidat"), (2, r"\bcatalog(?:ue)?\b"), (2, r"false.positive"), (3, r"\b(?:\d{2,}|dozens of|hundreds of|thousands of)(?:[ -](?!and\b)[\w/-]+){0,4} (?:planets|candidates|stars|systems|hosts|signals|dwarfs|exoplanets|targets|binaries)\b"), (2, r"speckle|adaptive.optics|stellar companions|high.resolution imaging"),
               (1, r"follow.up"), (1, r"\bvetting\b|\bsearch\b|\bpipeline\b"), (1, r"homogeneous|stellar (?:parameters|properties)|spectroscop"), (1, r"machine learning|neural network"), (-4, r"JWST|transmission spectr|emission spectr|retrieval|biosignature"), (-2, r"white dwarf|microlens|supernova|galax|pulsat"))
TEXTS = 1800    # papers of the arXiv that are kept with their text


def many_stars(entry):
    """How likely a paper has a table of many candidates. A paper about one star names it in its title, and the search of arXiv finds that."""
    text = entry["title"]+" . "+entry["text"]
    return sum(n for n, p in SURVEYS_SAY if re.search("(?i)"+p, text))-(5 if names_in(entry["title"]) or re.search(r"\b(?:TOI|KOI|TIC|EPIC|Kepler|K2|WASP|HAT-P|HATS|LHS|GJ|HD)[ -]?\d", entry["title"]) else 0)


def registered(net, words, tag):
    """All records of DataCite for one question, page after page: (the attributes with the DOI as id). It has every catalogue of VizieR and every paper of the arXiv, needs no key and answers on days when their own servers do not."""
    url, total, n = "https://api.datacite.org/dois?page[size]=1000&page[cursor]=1&disable-facets=true&"+words, None, 0
    while url:
        done, body = net.bring(dict(url=url, form=tag, unsaved=True, timeout=240, tries=6 if getattr(net, "patient", True) else 4, sofar=n), "list")
        need(body is not None, f"{done['error']} at DataCite")
        d = json.loads(body)
        total = d["meta"]["total"] if total is None else total
        for w in d["data"]:
            n += 1
            yield dict(w["attributes"], id=w["id"])
        url = (d.get("links") or {}).get("next") if d["data"] else None
    need(n >= .97*total, f"only {n} of {total} records came from DataCite")


def arxiv_listing(net):
    """Titles and summaries of all papers of the arXiv about TESS, Kepler or K2 and planets."""
    def make():
        of = lambda words: f"(titles.title:({words}) OR descriptions.description:({words}))"
        q, out = of("TESS OR Kepler OR K2 OR TOI OR TOIs OR KOI OR KOIs")+" AND "+of("planet* OR exoplanet* OR transit* OR candidates OR TOI* OR KOI*"), {}
        for a in registered(net, "prefix=10.48550&fields[dois]=titles,descriptions,publicationYear,relatedIdentifiers&query="+urllib.parse.quote(q), "papers of the arXiv"):
            no = re.sub(r"(?i)^10\.48550/arxiv\.", "", a["id"])
            out[no] = dict(id=no, title=" ".join(str((a.get("titles") or [{}])[0].get("title")).split()), text=" ".join(" ".join(str(x.get("description") or "") for x in a.get("descriptions") or [] if x.get("descriptionType") == "Abstract").split()), year=str(a.get("publicationYear") or ""),
                           doi=next((str(r["relatedIdentifier"]).lower() for r in a.get("relatedIdentifiers") or [] if r.get("relatedIdentifierType") == "DOI" and "arxiv" not in str(r.get("relatedIdentifier")).lower()), ""))
        return sorted(out.values(), key=lambda e: e["id"])
    return once("arxiv.json", 2, make)


BARE_TOI_HEAD = re.compile(r"(?m)^[ \t]*(?:TOI(?:\s*(?:ID|name|number))?|Target\s*\(TOI\))[ \t]*(?:$|[\t,|&]| {2,})|\bTable\b[^\n]*\bTOIs?\b")
BARE_KOI_HEAD = re.compile(r"(?m)^[ \t]*(?:KOI(?:\s*(?:ID|name|number))?|Target\s*\(KOI\))[ \t]*(?:$|[\t,|&]| {2,})|\bTable\b[^\n]*\bKOIs?\b")
BARE_TOI_CAND = re.compile(r"(?m)^([ \t]*)(?=[1-9]\d{2,4}\.0[1-9](?:[ \t,;&|]|$))(?!\S+[ \t]*[±+])")
BARE_KOI_CAND = re.compile(r"(?m)^([ \t]*)(?=[1-9]\d{1,4}\.0[1-9](?:[ \t,;&|]|$))(?!\S+[ \t]*[±+])")
BARE_PLANET = re.compile(r"(?m)^([ \t]*)(?=(?:1\d{2}|[2-9]\d{2}|[1-9]\d{3,4})[ \t]+[b-i](?:[ \t]{2,}|[\t,;&|]|$))")


def _table_footnote_letters(chunk):
    """Single lowercase footnote letters explicitly defined in this table's own footnotes (Note. / Notes. / standalone footnote markers)."""
    m = re.search(r"(?m)^[ \t]*Notes?\.\s", chunk)
    if not m:
        return set()
    foot = chunk[m.start():]
    letters = set(re.findall(r"(?m)^[ \t]*(?:Notes?\.\s+)?([a-z])\s+[A-Z]", foot))
    letters |= set(re.findall(r"(?m)^[ \t]*([a-z])[ \t]*$", foot))
    letters |= set(re.findall(r"(?m)^[ \t]*\(?([a-z])\)\s+\S", foot))
    letters |= set(re.findall(r"\^([a-z])\s+[A-Z]", foot))
    return letters


def with_names(text, about):
    """A table of candidates often gives 1234.01 or 233 b alone. Decide per table by its header or its other rows, whatever other mission the abstract names. Strip a footnote letter after a planet letter (233 ba, 233 b^a) ONLY if that letter is in the table's own footnotes."""
    fallback = "TOI" if re.search(r"\bTOIs?\b|TESS", about) and not re.search(r"\bKOIs?\b|Kepler", about) else "KOI" if re.search(r"\bKOIs?\b|Kepler", about) and not re.search(r"\bTOIs?\b|TESS", about) else None
    parts = re.split(r"(?im)(?=\x0c|^[ \t]*table\s+[A-Z0-9.]+)", text)
    out, loose_chunks = [], []
    for chunk in parts:
        toi, koi, k0 = (x in chunk for x in ("TOI", "KOI", "K0"))    # found at once, and without them the searches below are in vain
        toi_h, koi_h = toi and bool(BARE_TOI_HEAD.search(chunk)), koi and bool(BARE_KOI_HEAD.search(chunk))
        n_toi = len(re.findall(r"\bTOI[\s-]\d{2,5}\b", chunk)) if toi else 0
        n_koi = len(re.findall(r"\bKOI[\s-]\d{1,5}\b|\bK0\d{4}\.\d\d\b", chunk)) if koi or k0 else 0
        n_k0 = len(re.findall(r"(?m)^[ \t]*K0\d{2,4}\b", chunk)) if k0 else 0
        by_table = "TOI" if toi_h and not koi_h else "KOI" if koi_h and not toi_h else "TOI" if n_toi >= 1 and not (n_koi or n_k0 >= 3) else "KOI" if (n_koi >= 1 or n_k0 >= 3) and not n_toi else "TOI" if n_toi >= 2*n_koi and n_toi >= 2 else "KOI" if n_koi >= 2*n_toi and n_koi >= 2 else None
        if by_table:
            fletters = _table_footnote_letters(chunk)
            if fletters:
                fl = "".join(sorted(fletters))
                chunk = re.sub(rf"(?m)^([ \t]*)((?:1\d{{2}}|[2-9]\d{{2}}|[1-9]\d{{3,4}})[ \t]+[b-i])\^?[{re.escape(fl)}](?=[ \t]{{2,}}|[\t,;&|]|$)", rf"\1{by_table}-\2", chunk)
                chunk = re.sub(rf"\b({by_table}[-\s]\d{{2,5}}[ \t]+[b-i])\^?[{re.escape(fl)}](?=[ \t]{{2,}}|[\t,;&|]|$)", r"\1", chunk)
            if by_table == "KOI":
                chunk = re.sub(r"(?m)^([ \t]*)K0*([1-9]\d{0,4})(?=[ \t]|$|[^\w.])", r"\1KOI-\2", chunk)
            cand_re = BARE_TOI_CAND if by_table == "TOI" else BARE_KOI_CAND
            chunk = cand_re.sub(rf"\1{by_table}-", chunk)
            chunk = BARE_PLANET.sub(rf"\1{by_table}-", chunk)
            out.append(chunk)
        else:
            loose_chunks.append(len(out))
            out.append(chunk)
    if fallback and loose_chunks:
        total_cand = sum(len(BARE_KOI_CAND.findall(out[i])) for i in loose_chunks)
        if total_cand >= 10:
            for i in loose_chunks:
                out[i] = BARE_KOI_CAND.sub(rf"\1{fallback}-", out[i])
    return "".join(out)


def survey_texts(net, have, notes, old):
    """The whole text of the papers with many candidates, so that a star which only stands in a table of theirs is found without anybody else's index. arXiv wants three seconds between two papers."""
    every, patient = arxiv_listing(net), getattr(have, "patient", True)
    end = time.monotonic()+(BUDGET if patient else 45)
    raw = "".join(json.dumps(e, ensure_ascii=False)+"\n" for e in every).encode()
    mark = hashlib.sha256(raw).hexdigest()
    yield dict(name="listing/arxiv.jsonl", url="https://arxiv.org/", title="", mark=mark, raw=None if have("listing/arxiv.jsonl", mark) else raw)
    ranked = sorted(((many_stars(e), e["id"], e) for e in every), key=lambda x: x[:2], reverse=True)
    chosen = {e["id"]: e for n, _, e in ranked if n >= 4 or n == 3 and PLANETS.search(e["title"])}
    here = {n.split("/", 1)[1].removesuffix(".txt").replace("_", "/"): n for n in getattr(have, "names", []) if n.startswith("text/")}
    yield from (dict(name=n, url=None, mark=None, raw=None) for n in here.values())
    left = {i: e["title"] for i, e in chosen.items() if i not in here}
    for i in list(left):
        if time.monotonic() > end:
            break
        done, body = net.bring(dict(question("https://arxiv.org/pdf/{n}", n=i), unsaved=True, timeout=90, tries=2), "list")
        if body is None or body[:5] != b"%PDF-":
            if done["status"] in (404, 403, 410):    # withdrawn
                left.pop(i)
                yield dict(name=f"text/{i.replace('/', '_')}.txt", url="https://arxiv.org/abs/"+i, title=json.dumps(dict(chosen[i], text="")), mark="0", raw=b"withdrawn\n")
            continue
        e = chosen[i]
        try:
            text = with_names(cited.text_of(body).decode(errors="replace"), e["title"]+" "+e["text"])
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            notes.append(f"arXiv:{i}: {str(exc)[:60]}")
            text = "not readable\n"
        left.pop(i)
        yield dict(name=f"text/{i.replace('/', '_')}.txt", url="https://arxiv.org/abs/"+i, title=json.dumps(dict(e, text=""), ensure_ascii=False), mark=done["sha256"], raw=text.encode())
    getattr(have, "extra", {}).pop("waiting", None)
    if left:
        have.extra["waiting"] = left


def from_arxiv(row):
    e = (row["data"] if row["part"].startswith("listing/") else json.loads(row["title"])) or {}
    text = e.get("text") if row["part"].startswith("listing/") else row["text"]
    return dict(row, work=True, id="arXiv:"+str(e.get("id")), arxiv=e.get("id"), title=e.get("title") or "", text=text or "", year=e.get("year"), doi=e.get("doi") or "", data=None, url=f"https://arxiv.org/abs/{e.get('id')}", period=None if row["part"].startswith("listing/") else row.get("period"))


def git(folder, *words, feed=None):
    """Git only carries the files here. No setting, key or hook of this computer takes part, and nothing is checked out."""
    quiet = dict(PATH=os.environ.get("PATH", ""), HOME=str(folder), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", GIT_TERMINAL_PROMPT="0", GIT_HTTP_USER_AGENT="source-check")
    r = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-C", str(folder), *words], capture_output=True, input=feed, env=quiet, timeout=1500)
    need(r.returncode == 0, "git: "+r.stderr.decode(errors="replace").strip()[-120:])
    return r.stdout


def texts_of(folder, name, fetch_tree):
    """The ls-tree of a repository whose pictures outweigh its tables a hundred times. Git brings the names of all files, then the texts and tables alone."""
    for key, value in (("remote.origin.url", f"https://github.com/{name}.git"), ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none")):
        git(folder, "config", key, value)
    fetch_tree("--filter=blob:none", "origin")
    files = [m for line in git(folder, "ls-tree", "-r", "-z", "refs/heads/kept").decode(errors="replace").split("\0")
             if (m := re.fullmatch(r"(100\d+ blob ([0-9a-f]{40}))\t(.*)", line, re.S)) and m[3].lower().rsplit(".", 1)[-1] in TEXT | PACKED]
    here = set(git(folder, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").decode().split())
    if wanted := sorted({m[2] for m in files}-here):
        git(folder, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "origin", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no", "--filter=blob:none", "--stdin",
            feed="".join(w+"\n" for w in wanted).encode())
    sizes = dict(line.split() for line in git(folder, "cat-file", "--batch-check=%(objectname) %(objectsize)", feed="".join(m[2]+"\n" for m in files).encode()).decode().splitlines())
    return "\0".join(f"{m[1]} {sizes[m[2]]}\t{m[3]}" for m in files)


def repository(name, only="", pictures=True):
    """The texts and tables of a repository on GitHub, as they are today. Only what is new since yesterday is fetched. pictures=False: its plots are not fetched at all."""
    def fetch(net, have, notes, old):
        folder = HOME/"git"/name.replace("/", "_")
        if not (folder/"HEAD").is_file():
            folder.mkdir(parents=True, exist_ok=True)
            git(folder, "init", "--bare", "-q", ".")
        fetch_tree = lambda *source: git(folder, "fetch", "-q", "--depth", "1", "--no-tags", *source, "+HEAD:refs/heads/kept")
        tree = texts_of(folder, name, fetch_tree) if not pictures else fetch_tree(f"https://github.com/{name}.git")
        git(folder, "symbolic-ref", "HEAD", "refs/heads/kept")    # a batch freezes a copy of the repository at its HEAD, so HEAD must name what was fetched
        head = git(folder, "rev-parse", "refs/heads/kept").decode().strip()
        parts = []
        for line in (tree or git(folder, "ls-tree", "-r", "-l", "-z", "refs/heads/kept").decode(errors="replace")).split("\0"):
            m = re.fullmatch(r"100\d+ blob ([0-9a-f]{40})\s+(\d+)\t(.*)", line, re.S)
            if m and m[3].startswith(only) and m[3].lower().rsplit(".", 1)[-1] in TEXT | PACKED:
                if int(m[2]) > SMALL:
                    notes.append(f"{m[3]}: {int(m[2])/1e6:.0f} MB")
                else:
                    parts.append((m[3], m[1], int(m[2])))
        page = lambda path: f"https://github.com/{name}/blob/{head[:12]}/{urllib.parse.quote(path)}"
        missing = [p for p in parts if not have(p[0], p[1])]
        yield from (dict(name=p[0], url=page(p[0]), mark=p[1], raw=None) for p in parts if have(p[0], p[1]))
        while missing:
            some, size = [], 0
            while missing and size < 60_000_000:
                some.append(missing.pop())
                size += some[-1][2]
            out, at = git(folder, "cat-file", "--batch", feed="".join(p[1]+"\n" for p in some).encode()), 0
            for path, mark, size in some:
                line = out.index(b"\n", at)
                need(out[at:line].decode() == f"{mark} blob {size}", f"{path} could not be read")
                yield dict(name=path, url=page(path), mark=mark, raw=out[line+1:line+1+size])
                at = line+size+2
    return fetch


def one_text(url):
    def fetch(net, have, notes, old):
        done, body = whole(net, url)
        need(b"<html" not in body[:300].lower(), "a page for people came in place of the list")
        yield dict(name=url.rsplit("/", 1)[-1], url=url, mark=done["sha256"], raw=body)
    return fetch


def names_per_line(url):
    """A list with one star in each line is a table with one column."""
    def fetch(net, have, notes, old):
        for part in one_text(url)(net, have, notes, old):
            lines = [x.strip() for x in part["raw"].decode(errors="replace").splitlines() if x.strip()]
            yield dict(part, name="stars.jsonl", raw="\n".join(json.dumps(dict(star=x)) for x in lines).encode())
    return fetch


def auto_fpp(net, have, notes, old):
    rows, page, total = [], 1, 1
    while len(rows) < total:
        got = json.loads(whole(net, "https://auto-fpp.com/api/v1/catalog?limit=50&page={page}", page=page)[1])["data"]
        need(got["items"], f"page {page} is empty, and {len(rows)} of {total} entries came")
        rows, total, page = rows+got["items"], got["total"], page+1
    chart = {p["ref"]: p for p in json.loads(whole(net, "https://auto-fpp.com/api/v1/catalog/map/targets")[1])["data"]["points"]}
    for r in rows:
        p = chart.get(r["target_ref"], {})
        r.update(kind=p.get("kind"), ra_deg=p.get("ra"), dec_deg=p.get("dec"))
    raw = "\n".join(json.dumps(r) for r in rows).encode()
    yield dict(name="catalog.jsonl", url="https://auto-fpp.com/", mark=hashlib.sha256(raw).hexdigest(), raw=raw)


def eblm_pairs(net, have, notes, old):
    """Table C.1 of Triaud et al. (2017, A&A 608, A129): 118 stars that a red dwarf goes round, with an orbit from speeds for each. VizieR does not have the paper's tables, so its text on arXiv is read. For one of the 118, J0339+03, the table prints no declination, so it
    cannot be found by its place."""
    _, pdf = whole(net, "https://arxiv.org/pdf/1707.07521v1")
    text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=pdf, capture_output=True, timeout=120, check=True).stdout.decode(errors="replace").replace("\u2212", "-").replace("\u2013", "-")
    rows = {}
    for name, a, d, p, first in re.findall(r"(?m)^\s*(EBLM J\d{4}[-+]\d\d[A-Z]?)\s+(\d\d \d\d \d\d\.\d+)\s+([-+]\d\d \d\d \d\d\.\d+)?\s+(\d+\.\d{1,4})\s+(\d+\.\d+)\s", text):
        rows[name] = (name, a if d else "", d, p, f"{2455000+float(first):.4f}")
    need(len(rows) == 118 and sum(bool(r[2]) for r in rows.values()) == 117, f"{len(rows)} of the 118 pairs of the paper were read, {sum(bool(r[2]) for r in rows.values())} with a place")
    raw = "\n".join("\t".join(x) for x in [("name", "RAJ2000", "DEJ2000", "period", "eclipse_bjd"), *rows.values()]).encode()+b"\n"
    yield dict(name="eblm.tsv", url="https://arxiv.org/abs/1707.07521", mark=hashlib.sha256(raw).hexdigest(), raw=raw)


def journal_table(text):
    """Every row of a table of the AAS journals as {label: value}, each value cut out at the bytes that the table itself names for it."""
    rule = re.compile(r"(?m)^-{20,}\n")
    head, rows = text[:[m.end() for m in rule.finditer(text)][-1]], text[[m.end() for m in rule.finditer(text)][-1]:]
    cells = [(label, int(a)-1, int(b)) for a, b, label in re.findall(r"(?m)^ *(\d+)- *(\d+) +[AIFE][\d.]+ +\S+ +(\S+)", head)]
    return [{label: line[a:b].strip() for label, a, b in cells} for line in rows.splitlines() if line.strip()]


T16 = "https://content.cld.iop.org/journals/0067-0049/284/1/19/revision3/apjsae5b6ct{n}_mrt.txt"
T16_PAPER = "https://doi.org/10.3847/1538-4365/ae5b6c"
T16_ROWS = 11143, 411    # its candidates with a period, and its single transits, as the paper counts them


def small_tables(net, have, notes, old):
    return small_lists.parts(lambda url: whole(net, url)[1], have)


def t16_tables(net, have, notes, old):
    """The two candidate tables of the T16 Planet Hunt (Roth et al. 2026, ApJS 284, 19, CC BY 4.0). The text on arXiv describes their columns and prints no row. Their middle times are BJD-2457000, and the duration is a part of the period (Table 1) or in days (Table 2)."""
    day = decimal.Decimal
    for n, name, count in ((1, "candidates", T16_ROWS[0]), (2, "single_transits", T16_ROWS[1])):
        rows = journal_table(whole(net, T16, n=str(n))[1].decode())
        need(len(rows) == count and all(re.fullmatch(r"\d{15,19}", r["GAIAID"]) and re.fullmatch(r"\d{1,10}", r["TICID"]) for r in rows), f"{len(rows)} of the {count} {name} of the paper were read")
        lines = [("TIC", "gaia_dr3_source_id", "sector", "epoch_bjd", "duration_hours", *(("period", "period_err", "rp_rs", "snr_pink", "transits", "ra", "dec") if n == 1 else ("depth_mag",)))]
        for r in rows:
            hours = day(r["qtran"])*day(r["P"])*24 if n == 1 else day(r["Duration"])*24
            more = (r["P"], r["E_P"], r["rp/rs"], r["S/PN"], r["Ntransits"], r["RAdeg"], r["DEdeg"]) if n == 1 else (r["Depth"],)
            lines.append((r["TICID"], r["GAIAID"], r["Sector"], str(day(r["Tc"])+2457000), f"{hours:.3f}", *more))
        raw = "\n".join("\t".join(x) for x in lines).encode()+b"\n"
        yield dict(name=f"{name}.tsv", url=T16_PAPER, mark=hashlib.sha256(raw).hexdigest(), raw=raw)


def research_notes(net, have, notes, old):
    """Titles and abstracts of the Research Notes of the AAS. Few of them are on arXiv, and Crossref cannot search for an exact name."""
    rows, cursor, total = [], "*", None
    while total is None or len(rows) < total:
        got = json.loads(whole(net, "https://api.crossref.org/works?rows=1000&select=DOI,title,abstract,issued&filter=issn:2515-5172&cursor={c}", c=cursor)[1])["message"]
        need(got["items"], f"{len(rows)} of {total} notes came")
        total, cursor = total or got["total-results"], got["next-cursor"]
        rows += got["items"]
    lines = "\n".join(json.dumps(dict(doi=r["DOI"], title=" ".join(r.get("title") or []), abstract=re.sub(r"<[^>]+>", " ", r.get("abstract") or ""), year=str((r.get("issued") or {}).get("date-parts", [[""]])[0][0])), ensure_ascii=False) for r in rows).encode()
    yield dict(name="notes.jsonl", url="https://api.crossref.org/works?filter=issn:2515-5172", mark=hashlib.sha256(lines).hexdigest(), raw=lines)


def encyclopaedia(net, have, notes, old):
    base = "http://voparis-tap-planeto.obspm.fr/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&MAXREC=100000&QUERY={q}"
    count = int(whole(net, base, q="select count(*) as n from exoplanet.epn_core")[1].decode().split()[1])
    done, body = whole(net, base, q="select target_name, alt_target_name, star_name, ra, dec, period, radius, mass, detection_type, publication_status, discovered, bib_reference, external_link from exoplanet.epn_core")
    got = sum(1 for _ in csv.reader(io.StringIO(body.decode())))-1
    need(got == count, f"{got} of {count} planets came")
    yield dict(name="planets.csv", url="https://exoplanet.eu/", mark=done["sha256"], raw=body)


def skydex_submissions(net, have, notes, old):
    """All pull requests of macrogrants/skydex, fetched in pages of 100 and kept for an hour. Incremental after the first full fetch; retries rate limits and finishes waiting pages in the same run."""
    waiting_old = (getattr(have, "extra", {}).pop("waiting", None) or {})
    since = old.get("at") if old.get("at") and getattr(have, "names", []) and not waiting_old and time.time()-stamp(old["at"]) < 86400 else None
    if waiting_old:    # the boundary of the walk that was broken off. Without it the rest was the whole history, 68 pages on 2 Jan 2027, more than GitHub gives an hour without a login
        since = waiting_old.get("since")
    buckets, paused, way = {}, None, {}
    start_pages = [int(waiting_old.get("next_page", 1))] if (waiting_old and getattr(have, "names", [])) else [1]
    if waiting_old and getattr(have, "names", []) and start_pages[0] > 1:
        start_pages.append(1)    # after finishing old tail pages, also check page 1 for newest updates
    for phase_idx, first_page in enumerate(start_pages):
        page = first_page
        phase_since = since if phase_idx == 0 else old.get("at")
        while True:
            ask = dict(question("https://api.github.com/repos/macrogrants/skydex/pulls?state=all&sort=updated&direction=desc&per_page=100&page={p}", p=page), unsaved=True, timeout=60, tries=2, **way)
            done, body = net.bring(ask, "list")
            # Limited now (403, 429), or limited a moment ago and therefore not asked at all (no status, but a time to come back)
            if body is None and (done.get("status") in (403, 429) or done.get("status") is None and done.get("next_try_at")):
                way = dict(how="gh")    # the rest of the pages goes the same way, without a wait before each
                gh_done, gh_body = net.bring(dict(ask, how="gh"), "list")
                if gh_body is not None:
                    done, body = gh_done, gh_body
                else:
                    net.sleep(2)
                    gh_done2, gh_body2 = net.bring(dict(ask, how="gh"), "list")
                    if gh_body2 is not None:
                        done, body = gh_done2, gh_body2
            if body is None:
                if buckets or getattr(have, "names", []):
                    err = str(done.get("error") or "rate limited")
                    paused = dict(next_page=page, reason=err, missing=f"Skydex PR pages from page {page} onward still to be fetched ({err})", since=phase_since)
                    notes.append(paused["missing"])
                    break
                need(False, f"{done['error']} at api.github.com")
            items = json.loads(body)
            need(isinstance(items, list), "GitHub gave no list of pull requests")
            if not items:
                break
            stop = False
            for x in items:
                upd = str(x.get("updated_at") or "")
                if phase_since and upd and upd < phase_since:
                    stop = True
                    continue
                num = int(x["number"])
                rec = dict(id=x["html_url"], number=num, title=x.get("title") or "", text=(x.get("body") or ""), url=x["html_url"], state=x.get("state") or "", year=str(x.get("created_at") or "")[:4], date=str(x.get("created_at") or "")[:10])
                buckets.setdefault(f"prs_{num // 500:03d}.jsonl", {})[num] = rec
            if stop or len(items) < 100 or page >= 200:
                break
            page += 1
        if paused:
            break
    if paused and hasattr(have, "extra"):
        have.extra["waiting"] = paused
    keep_old = bool(since or waiting_old or paused)
    if keep_old:
        for n in getattr(have, "names", []):
            if n not in buckets:
                yield dict(name=n, url=None, mark=None, raw=None)
    if keep_old and buckets:
        idx_path = (net.shelf.home/"skydex/index.sqlite") if hasattr(net, "shelf") and net.shelf else (HOME/"lists/skydex/index.sqlite")
        if idx_path.is_file():
            with contextlib.closing(sqlite3.connect(f"file:{idx_path}?mode=ro", uri=True)) as db:
                for bname, updates in buckets.items():
                    for (txt,) in db.execute("SELECT row.text FROM row JOIN part ON part.id=row.part WHERE part.name=?", (bname,)):
                        try:
                            d = json.loads(txt)
                            if int(d["number"]) not in updates:
                                updates[int(d["number"])] = d
                        except (ValueError, KeyError):
                            continue
    for bname, recs in sorted(buckets.items()):
        raw = "".join(json.dumps(r, ensure_ascii=False)+"\n" for _, r in sorted(recs.items())).encode()
        mark = hashlib.sha256(raw).hexdigest()
        yield dict(name=bname, url="https://github.com/macrogrants/skydex/pulls", title="", mark=mark, raw=None if have(bname, mark) else raw)


def from_skydex(row):
    d = row.get("data") or {}
    return dict(row, id=d.get("id") or row["id"], title=d.get("title") or "", text=d.get("text") or row.get("text") or "", url=d.get("url") or row.get("url"), year=d.get("year"), date=d.get("date"), data=None)


# ---- what a row says about a planet
NOT_AUTHORS = {"sector", "sectors", "tess", "toi", "tois", "ctoi", "ctois", "table", "figure", "note", "notes", "updated", "created", "exofop", "spoc", "qlp", "raven", "exomast", "single", "multi", "possible", "potential", "candidate", "candidates", "planet", "planets", "period", "transit", "transits", "high", "low", "crowded", "new", "detected", "check", "weak", "shallow", "variable", "confirmed", "validated", "likely", "probable", "strong", "second", "third", "fourth", "fifth", "inner", "outer", "found", "reported", "archived", "published", "submitted", "bright", "faint"}


# A family name with its particles: in "Bryant & Van Eylen (2025)" the second author is Van Eylen
FAMILY = r"(?:(?:[Vv][ao]n|[Dd]e[nrl]?|[Dd][aiu]|[Ll][ae])\s+){0,3}[A-Z][A-Za-z\u00C0-\u024F'-]{2,}"


def citations_in(text):
    """Extract structured paper references (arXiv, DOI, ADS bibcode, 'Author (year)') from ExoFOP notes or paper fields."""
    text = str(text or "")
    if not text.strip():
        return []
    out, seen = [], set()

    def add(key, ref):
        if key not in seen:
            seen.add(key)
            out.append(ref)
    for m in re.finditer(r"(?i)(?:arxiv[.:/\s]+(?:org/(?:abs|pdf|html)/)?|arxiv\.org/(?:abs|pdf|html)/)(\d{4}\.\d{4,5}|[a-z-]+/\d{7})(?:v\d+)?(?:\.pdf)?", text):
        no = m[1]
        yr = f"20{no[:2]}" if no[:4].isdigit() else ""
        dt = f"20{no[:2]}-{no[2:4]}" if no[:4].isdigit() else ""
        add("arxiv:"+no, dict(id=f"arXiv:{no}", arxiv=no, title=f"arXiv:{no}", year=yr, date=dt, url=f"https://arxiv.org/abs/{no}"))
    for m in re.finditer(r"(?i)(?:doi[:\s]*|https?://(?:dx\.)?doi\.org/)(10\.\d{4,9}/[^\s,;)\]>\"']+)", text):
        doi = m[1].rstrip(".,;:")
        add("doi:"+doi.lower(), dict(id=doi, doi=doi, title=doi, year="", date="", url=f"https://doi.org/{doi}"))
    for m in re.finditer(r"(?:abs/|(?<![A-Za-z0-9./]))((?:19|20)\d{2}[A-Za-z][A-Za-z0-9&.+]{10,14}[A-Za-z])(?=/|$|[^A-Za-z0-9&.+])", text):
        bib = m[1]
        add("bib:"+bib, dict(id=bib, bibcode=bib, title=bib, year=bib[:4], date=bib[:4], url=f"https://ui.adsabs.harvard.edu/abs/{bib}"))
    for m in re.finditer(rf"(?<![A-Za-z])({FAMILY}(?:\s+(?:et\s+al\.?|&(?:amp;)?\s+{FAMILY}|and\s+{FAMILY}))?)\s*(?:\(\s*((?:19|20)\d{{2}}[a-z]?)\s*\)|,\s*((?:19|20)\d{{2}})\b|(?<=et al\.)\s+((?:19|20)\d{{2}})\b|(?<=et al)\s+((?:19|20)\d{{2}})\b)", text):
        who_s = " ".join(m[1].split())
        yr = next(x for x in (m[2], m[3], m[4], m[5]) if x)
        who_s = who_s.replace("&amp;", "&")
        first = re.match(FAMILY, who_s)[0].lower()
        if first.split()[0] in NOT_AUTHORS:
            continue
        add(f"author:{first}:{yr[:4]}", dict(id=f"{who_s} ({yr})", title=f"{who_s} ({yr})", year=yr[:4], date=yr[:4], url=""))
    return out


def encyclopaedia_says(d, row):
    """What the Extrasolar Planets Encyclopaedia (exoplanet.eu) says about a planet."""
    status = " ".join(str(d.get("publication_status") or "").split())
    low = status.lower()
    if "retract" in low or "refut" in low or "false positive" in low:
        kind = "FALSE POSITIVE"
    elif "published in a refereed paper" in low:
        kind = "CONFIRMED"
    else:
        kind = "CANDIDATE"
    more = ", ".join(x for x in (status or "listed", str(d.get("discovered") or "").strip(), str(d.get("detection_type") or "").strip()) if x)
    return kind, f"{d.get('target_name') or row.get('names') or 'planet'}: {more}"


# One key per table actually read: key -> (PEOPLE|PROGRAM|ODDS, col, odds_cols, against_words, planet_words, weak_against_words), from each paper's ReadMe.
# PEOPLE may give FALSE POSITIVE / CONFIRMED / VALIDATED / CANDIDATE; PROGRAM is a note (except NASA archive confirmations); ODDS go through TO BE EXPLAINED. Unlisted tables: note.
_E = lambda who, col="", odds=(), bad=(), good=(), weak=(): (who, col, odds, bad, good, weak)
JUDGED_BY = {
    "nea_ps": _E("PEOPLE", "soltype", (), ("published refuted", "refuted"), ("published confirmed", "confirmed")), "nea_comp": _E("PEOPLE", "soltype", (), ("published refuted", "refuted"), ("published confirmed", "confirmed")),
    "nea_toi": _E("PEOPLE", "tfopwg_disp", (), ("fp", "fa", "beb", "neb"), ("cp", "kp")), "exofop_toi": _E("PEOPLE", "TFOPWG Disposition", (), ("fp", "fa", "beb", "neb"), ("cp", "kp")), "exofop_ctoi": _E("PEOPLE", "TFOPWG Disposition", (), ("fp", "fa", "beb", "neb"), ("cp", "kp")),
    "nea_k2": _E("PEOPLE", "disposition", (), ("false positive", "refuted"), ("confirmed",)), "nea_koi": _E("PEOPLE", "koi_disposition", (), ("false positive",), ("confirmed",)), "nea_koi25": _E("PROGRAM", "koi_pdisposition", (), ("false positive",), ("confirmed",)),
    "wasp_false": _E("PEOPLE", "Flag", (), ("eb", "eblm", "blend")), "eblm": _E("PEOPLE"), "t16": _E("PEOPLE"), "small_lists": _E("PEOPLE", "role", (), ("against",)), "encyclopaedia": _E("PEOPLE", "publication_status", (), ("retracted", "refuted", "false positive"), ("published in a refereed paper",)), "raven": _E("PROGRAM"), "auto_fpp": _E("PROGRAM", "kind", (), (), ("validated",)), "mission_tce": _E("PROGRAM"),
    "J/AJ/161/24/table7": _E("ODDS", "Class", ("FPP", "NFPP"), (), ("validated",), ("likely nfp",)), "J/AJ/170/280/table4": _E("ODDS", "", ("FPP", "NFPP", "APP0", "Score")),
    "J/AJ/170/287/table14": _E("ODDS", "ELab", ("EScore",), ("fp",), ("vp", "cp", "kp")), "J/AJ/170/287/table16": _E("ODDS", "", ("EScore",)),
    "J/ApJ/822/86/table6": _E("ODDS", "Disp", ("FPP",), ("fp",), ("pl",)), "J/ApJS/226/7/table8": _E("ODDS", "Disp", ("FPP",), ("false positive",), ("planet",)), "J/ApJS/226/7/table9": _E("ODDS", "", ("FPP",)),
    "J/AJ/155/136/Planets": _E("ODDS", "Disp", ("FPP",), (), ("planet",)), "J/AJ/156/78/table5": _E("ODDS", "Disp", ("FPP",), ("fp",), ("vp",)), "J/AJ/156/78/vespa": _E("ODDS", "", ("FPP",)), "J/AJ/156/277/table23": _E("ODDS", "Disp", ("FPP3", "FPP2"), ("fp",), ("vp",)),
    **{f"J/AJ/166/28/table{n}": _E("ODDS", "", ("Score2",)) for n in (9, 11, 13, 14, 15)}, **{f"J/ApJS/235/38/table{n}": _E("PROGRAM", "Disp", (), ("fp",)) for n in (1, 2)},
    "J/AJ/162/259/table1": _E("PROGRAM", "VFlag", (), ("fp",), ("kp",)), "J/MNRAS/513/102/table2": _E("PROGRAM", "Disp", (), ("fp",), (), ("pfp",)),
    "J/A+A/587/A64/table1": _E("PEOPLE", "Type", (), ("eb", "ceb", "bd"), ("planet",)), "J/AJ/155/21/table2": _E("PEOPLE", "Type", (), ("eb",)), "J/AJ/155/21/table1": _E("PEOPLE", "EB", (), (), (), ("1", "2")),
    "J/AJ/169/45/table1": _E("PEOPLE", "Vet", (), ("secondary eclipse detected", "nearby eclipsing binary detected", "false positive on exofop"), (), ("failed spoc comparison", "failed triceratops analysis")),
    "J/AJ/167/233/table4": _E("PEOPLE", "Disp", (), (), ("confirmed", "vp"), ("lfp", "pfp")), "J/ApJS/254/39/table2": _E("PEOPLE", "Edisp", (), ("fp", "fa"), ("cp", "kp")), "J/AJ/171/23/table5": _E("PEOPLE", "Disp", (), (), ("cp", "kp")),
    "J/ApJS/222/14/table1": _E("PEOPLE", "Type", (), (), (), ("1",)),
    "J/AJ/156/22/table3": _E("PEOPLE", weak=("eclipsing binary",)), "J/A+A/594/A100/table5": _E("PROGRAM", weak=("eclipsing binary",)), "J/ApJS/244/11/table9": _E("PROGRAM", weak=("eclipsing binary",)),
    **{t: _E("PEOPLE") for t in ("J/AJ/155/136/table1 J/AJ/155/136/table3 J/AJ/155/136/table4 J/AJ/156/22/candidates J/AJ/156/22/table4 J/AJ/156/277/table1 J/AJ/156/277/table4 J/AJ/156/277/table5 "
        "J/AJ/156/78/table1 J/AJ/156/78/table4 J/AJ/156/78/table6 J/AJ/156/78/table9 J/AJ/156/78/table11 J/AJ/156/78/table12 J/ApJS/222/14/table2 J/ApJS/222/14/table3 J/ApJS/222/14/table4 "
        "J/ApJS/226/7/table3 J/ApJS/226/7/table4 J/ApJS/226/7/table5 J/ApJS/226/7/table7 J/ApJS/226/7/table10 J/A+A/587/A64/tableb1 J/A+A/587/A64/tableb2 J/A+A/587/A64/tableb3 J/AJ/154/109/table2 "
        "J/ApJ/784/45/table2 J/ApJ/784/45/table3 J/ApJ/784/45/table4 J/ApJ/822/86/table3 J/ApJ/822/86/table5 J/AJ/167/233/table5 J/AJ/170/183/table4 J/AJ/170/183/table5 J/AJ/170/183/table6 J/AJ/170/183/table7 "
        "J/AJ/171/23/table1 J/AJ/171/23/table3 J/ApJS/259/33/table1").split()},
    **{t: _E("PROGRAM") for t in "J/A+A/594/A100/table3 J/ApJS/244/11/stars J/ApJS/244/11/table7 J/ApJ/809/8/table1 J/ApJ/809/8/table3 J/ApJS/235/38/kic J/ApJS/235/38/table6 J/ApJS/235/38/table7 J/ApJS/235/38/table8 J/AJ/161/273/table1 J/MNRAS/498/1726/table7".split()},
}


def judged_by(row, source=None):
    """Ask JUDGED_BY with everything known of a row (part, id, catalogue, source id); never stops at the first non-empty name."""
    raw = [row] if isinstance(row, str) else [row.get("part"), row.get("id"), row.get("catalogue")] if isinstance(row, dict) else []
    raw.append(source.get("id") if isinstance(source, dict) else source)
    for x in raw:
        if x and (k := str(x).removesuffix(".tsv").removesuffix(".csv").split(":")[0]) in JUDGED_BY:
            return JUDGED_BY[k]
    return None


def _table_says(d, row, base, strict=False):
    spec = judged_by(row)
    if not spec:
        return "MENTION", base
    who, col, odds, bad, good, weak = spec
    val = " ".join(str(d.get(col) or "").split()) if col else ""
    low = val.lower()
    chance = "; ".join(f"{k} {(d.get('l_'+k) or '').strip()}{d[k]}" for k in odds if d.get(k))
    kind = None
    if who == "PEOPLE" and low:
        kind = "FALSE POSITIVE" if low in bad else "MENTION" if low in weak else ("VALIDATED" if low in ("vp", "validated", "validated planet") else "CONFIRMED") if low in good else (said_by(val) if not strict or len(val) > 1 and val.upper() not in ("CO", "CA") else None)
    elif who == "PROGRAM" and low in good:
        kind = "CONFIRMED"
    return kind or "MENTION", base+(f": {col} {val}" if val else "")+(f"; {chance}" if chance else "")


def said_by(words):
    """The class that the words of a human-vetted catalogue stand for."""
    w = " ".join(str(words or "").split()).upper()
    table = ((r"CP|KP|CO|CONFIRMED|PUBLISHED CONFIRMED", "CONFIRMED"), (r"VP|VALIDATED|VALIDATED PLANET", "VALIDATED"),
             (r"FP|FA|AFP|NEB|EB|BEB|NEB\b.*|.*\b(?:FALSE POSITIVE|FALSE ALARM|ECLIPSING BINARY|SECONDARY ECLIPSE)\b.*|REFUTED|PUBLISHED REFUTED|CERTIFIED FP|CERTIFIED FA", "FALSE POSITIVE"),
             (r"PC|APC|CPC|VPC\+?|LPC|C|CA|CANDIDATE|PUBLISHED CANDIDATE|TESS PROJECT CANDIDATE|KEPLER PROJECT CANDIDATE", "CANDIDATE"))
    return next((c for p, c in table if re.fullmatch(p, w)), None)


def ps_says(d, row):
    kind = said_by(d.get("soltype")) or "CONFIRMED"
    return kind, f"{d.get('pl_name')}: {d.get('soltype')}, {re.sub(r'<[^>]+>', '', d.get('pl_refname') or d.get('disc_refname') or '').strip()}"


def toi_says(d, row):
    word = d.get("tfopwg_disp") or d.get("TFOPWG Disposition") or d.get("TESS Disposition") or ""
    return said_by(word) or "CANDIDATE", f"TOI-{d.get('toi') or d.get('TOI')}: {word or 'no disposition'}"+(f", note: {d['Comments']}" if d.get("Comments") else "")


def ctoi_says(d, row):
    word = d.get("TFOPWG Disposition") or d.get("User Disposition") or ""
    return said_by(word) or "CANDIDATE", f"CTOI {d.get('CTOI')}: {word or 'no disposition'}"+(f", note: {d['Notes']}" if d.get("Notes") else "")+(f", paper: {d['Paper']}" if d.get("Paper") else "")


def k2_says(d, row):
    return said_by(d.get("disposition")) or "CANDIDATE", f"{d.get('pl_name') or d.get('epic_candname')}: {d.get('disposition')}, {re.sub(r'<[^>]+>', '', d.get('disp_refname') or d.get('pl_refname') or '').strip()}"


def koi_says(d, row):
    """NASA cumulative KOI table (koi_disposition) is PEOPLE; Q1-Q17 DR25 KOI table (Robovetter) is PROGRAM (note), except NASA-confirmed KOIs stay CONFIRMED."""
    says = f"{d.get('kepoi_name')} {d.get('kepler_name') or ''}: {d.get('koi_disposition') or d.get('koi_pdisposition')}"+(f", score {d['koi_score']}" if d.get("koi_score") else "")+(f", comment: {d['koi_comment']}" if d.get("koi_comment") else "")
    disp = said_by(d.get("koi_disposition"))
    if "DR25" in str((row or {}).get("part") or ""):
        return ("CONFIRMED" if disp == "CONFIRMED" else "MENTION"), says
    return disp or "CANDIDATE", says


def raven_says(d, row):
    p = d.get("prob_raven")
    table = row["part"].rsplit("/", 1)[-1]
    if table == "val_table.csv":
        return "VALIDATED", f"in the table of validated planets, RAVEN probability {p}"
    if table == "vet_table.csv":
        return "CANDIDATE", f"in the table of vetted candidates, RAVEN probability {p}"+(". That is above the 0.99 asked for a validation, but it is not in the table of validated planets" if (number(p) or 0) > .99 else "")
    return "CANDIDATE", f"in {table}, mean score for a planet against non-simulated false positives {d.get('prob_NSFP_mean')}"


def fpp_says(d, row):
    return "VALIDATED" if d.get("kind") == "validated" else "CANDIDATE", f"{d.get('target_ref')}: {d.get('kind') or d.get('status')}"+(f", false-positive probability {d['latest_fpp_mean']}" if d.get("latest_fpp_mean") is not None else "")+(f", {d['gated_reason']}" if d.get("gated_reason") else "")


def catalogue_says(d, row):
    """A published table at VizieR, read strictly through JUDGED_BY (PEOPLE vs PROGRAM vs ODDS). Any unlisted table is a note ('MENTION')."""
    return _table_says(d, row, f"{row['title']}, {row['part'].rsplit('.', 1)[0]}")


def eblm_says(d, row):
    return "FALSE POSITIVE", f"{d.get('name')}: a red dwarf goes round this star, its orbit measured with speeds (Triaud et al. 2017)"


def t16_says(d, row):
    if not d.get("period"):
        return "CANDIDATE", f"a single transit at BJD {d.get('epoch_bjd')}, in the table of single transits of the T16 Planet Hunt (Roth et al. 2026)"
    return "CANDIDATE", f"in the table of candidates of the T16 Planet Hunt (Roth et al. 2026): period {d['period']} days, {d.get('transits')} transits, signal to pink noise {d.get('snr_pink')}"


WASP_SAYS = {"EB": "an eclipsing pair of stars", "EBLM": "a pair with a star of low mass", "Blend": "another star near it is eclipsed"}


def wasp_says(d, row):
    """Schanche et al. (2019, MNRAS 488, 4905), table 2: candidates of SuperWASP that turned out to be no planets. Their flag says why. RAF (the star is a giant) and X (does not fit the others) are no word about what makes the dip, so they are only told."""
    flag = " ".join(str(d.get("Flag") or "").split())
    more = ", ".join(x for x in (d.get("Ffollowup"), str(d.get("Comments") or "").strip('" ')) if x)
    return "FALSE POSITIVE" if flag in WASP_SAYS else "MENTION", f"{WASP_SAYS.get(flag, 'no planet for SuperWASP')}, {flag}{f' ({more})' if more else ''}: the false positives of SuperWASP (Schanche et al. 2019)"


def spectra_say(d, row):
    return "OBSERVED", "the star is in this list of stars with precise radial velocities"


def star_says(d, row):
    return "MENTION", ""


CLAIM = ((r"(?i)\bfalse[ -]positive\b(?! prob)|\bnot a planet\b|\bdisqualif", "FALSE POSITIVE"), (r"(?i)\bun-?validated\b|\bnot validated\b|\b(?:towards?|without|fails?|no) (?:\w+ )?validat", "CANDIDATE"), (r"(?i)\bvalidat(?:ion|ed|es|ing)\b", "VALIDATED"), (r"(?i)\bconfirm(?:ation|ed|s|ing)\b", "CONFIRMED"), (r"(?i)\bcandidates?\b|\bsearch\b", "CANDIDATE"))


BY_TITLE = "says its title"


def _title_planet_verdict(title, who, hit=None):
    """When a title (or sentence) names two or more distinct planets of this star and makes a claim, decide which planet is claimed.
    Returns None if fewer than two planets of this star are named or no claim is made;
    ('CLEAR', verdict) when each named planet has an unambiguous clause and the target planet is known;
    ('AMBIGUOUS', None) when it cannot be read safely (must go to 'a person reads', neither CLAIMED nor free)."""
    keys = who.get("keys") or ()
    own_mentions = [(n[1].lstrip("0").lower(), n[2], n[3]) for n in names_in(title) if n[0] in keys and n[1]]
    distinct = list(dict.fromkeys(p for p, _, _ in own_mentions))
    if len(distinct) < 2:
        return None
    clean = re.sub(r"(?i)\b(?:recover|rescu|reviv|resurrect|reclaim|sav|retriev|not)\w*\b[^.:;]{0,40}?\bfalse[ -]positives?\b", "planet found again", title)
    if not re.search(r"(?i)\bvalidat(?:ion|ed|es|ing)\b|\bconfirm(?:ation|ed|s|ing)\b|\bfalse[ -]positive\b(?! prob)|\bnot a planet\b|\bdisqualif", clean):
        return None
    wp = str(who.get("planet") or "").lstrip("0").lower()
    target = wp if wp in distinct else None
    if target is None and hit:
        hp = list(dict.fromkeys(str(x).lstrip("0").lower() for x in (hit.get("planets") or []) if str(x).lstrip("0").lower() in distinct))
        if len(hp) == 1:
            target = hp[0]
    if target is None:
        return ("AMBIGUOUS", None)
    clauses = [c.strip() for c in re.split(r"\s+(?:and|&|while|whereas|plus)\s+|;\s*|,\s+", clean) if c.strip()]
    by_p = {}
    for cl in clauses:
        cl_p = list(dict.fromkeys(n[1].lstrip("0").lower() for n in names_in(cl) if n[0] in keys and n[1]))
        cl_claim = next((c for pat, c in CLAIM if re.search(pat, cl)), None)
        if cl_claim in ("VALIDATED", "CONFIRMED") and CLAIM_NEGATION.search(cl):
            cl_claim = "CANDIDATE"
        cl_nonval = bool(re.search(r"(?i)\bcandidates?\b|\bcharacteriz\w*|\bfollow[- ]?up\b|\bsearch\b|\bmonit\w*|\banalys\w*|\bstud(?:y|ies)\b", cl))
        if len(cl_p) > 1:
            return ("AMBIGUOUS", None)
        if not cl_p:
            if cl_claim is not None or cl_nonval:
                return ("AMBIGUOUS", None)
            continue
        p = cl_p[0]
        status = cl_claim if cl_claim in ("FALSE POSITIVE", "VALIDATED", "CONFIRMED") else ("CANDIDATE" if (cl_claim == "CANDIDATE" or cl_nonval) else None)
        if status is None or (p in by_p and by_p[p] != status):
            return ("AMBIGUOUS", None)
        by_p[p] = status
    if target not in by_p or any(p not in by_p for p in distinct):
        return ("AMBIGUOUS", None)
    return ("CLEAR", by_p[target])


def title_says(title, who):
    """What a title claims, if it names the star itself. A longer text can say anything, so only a reader decides about that."""
    if not {n[0] for n in names_in(title)} & who["keys"]:
        return None
    mp = _title_planet_verdict(title, who)
    if mp is not None:
        return mp[1] if mp[0] == "CLEAR" else None
    # "Twin resonant Earth-sized planets around Kepler-1972 recovered from Kepler's false positive" (Leleu et al. 2022) is the paper that confirms them
    title = re.sub(r"(?i)\b(?:recover|rescu|reviv|resurrect|reclaim|sav|retriev|not)\w*\b[^.:;]{0,40}?\bfalse[ -]positives?\b", "planet found again", title)
    return next((c for p, c in CLAIM if re.search(p, title)), None)


KEPLER_FIELD = lambda who: None if 278.5 < who["ra"] < 303 and 36 < who["dec"] < 53 else "only stars of the first Kepler field are in there, and this one is outside"


def ecliptic(who):
    a, d, e = math.radians(who["ra"]), math.radians(who["dec"]), math.radians(23.4393)
    return math.degrees(math.asin(math.sin(d)*math.cos(e)-math.cos(d)*math.sin(e)*math.sin(a)))


K2_FIELD = lambda who: None if abs(ecliptic(who)) < 18 else f"only stars near the ecliptic are in there, and this one is {abs(ecliptic(who)):.0f} degrees away from it"


def star(*names, **place):
    """A control star, with what has to be known to find it."""
    return dict(name=names[0], names=list(names), keys=keys_of(names), periods=[], literal=[], **place)


K2_CATALOGUES = "J/AJ/155/136 J/AJ/156/277 J/AJ/156/78 J/ApJS/226/7 J/AJ/162/259 J/ApJS/244/11 J/ApJS/222/14 J/A+A/594/A100 J/AJ/156/22 J/AJ/155/21".split()
KEPLER_CATALOGUES = "J/ApJ/822/86 J/ApJ/784/45 J/AJ/166/28 J/A+A/587/A64 J/ApJS/235/38 J/ApJ/809/8 J/AJ/154/109".split()
TESS_CATALOGUES = "J/AJ/161/24 J/MNRAS/513/102 J/MNRAS/498/1726 J/AJ/161/273 J/ApJS/259/33 J/AJ/169/45 J/AJ/167/233 J/ApJS/254/39 J/AJ/171/23 J/AJ/170/183".split()
# Tables of refereed vetting/validation papers at VizieR that publish FPP, NFPP, or an equal validation/vetting score:
# Kunimoto+ 2025 (AJ 170, 280 Table 4), Giacalone+ 2021 (AJ 161, 24 Table 7), Valizadegan+ 2025 (AJ 170, 287 Tables 14 & 16),
# Morton+ 2016 (ApJ 822, 86 Table 6), Valizadegan+ 2023 (AJ 166, 28 Tables 9/11/13), Crossfield+ 2016 (ApJS 226, 7 Tables 8 & 9),
# Mayo+ 2018 (AJ 155, 136 Planets), Livingston+ 2018a (AJ 156, 78 table5 & vespa), Livingston+ 2018b (AJ 156, 277 Table 23).
ODDS_TABLES = ("J/AJ/170/280/table4 J/AJ/161/24/table7 J/AJ/170/287/table14 J/AJ/170/287/table16 "
               "J/ApJ/822/86/table6 J/AJ/166/28/table9 J/AJ/166/28/table11 J/AJ/166/28/table13 "
               "J/ApJS/226/7/table8 J/ApJS/226/7/table9 J/AJ/155/136/Planets J/AJ/156/78/table5 J/AJ/156/78/vespa J/AJ/156/277/table23").split()
SPEED_CATALOGUES = "J/AJ/153/208 J/ApJS/255/8 J/A+A/670/A139 J/A+A/636/A74 J/ApJS/272/32".split()
SEARCHES = ('(TESS OR "TESS FFI") AND (transit OR transiting OR transits OR exoplanet OR planet OR planets OR TOI OR CTOI OR TIC) AND publication_date:[2019-01-01 TO *]',
            '(Kepler OR K2 OR KOI OR EPIC) AND (transiting OR exoplanet OR exoplanets OR "planet candidate" OR "planet candidates") AND publication_date:[2016-01-01 TO *]')
WATCHED = (("eumemic/exoplanets", "469822077", "TIC469822077_P0.521"), ("derek/transit-trials", "93716498", "ops/verdicts"), ("colindm/exofinder", "421334320", "checked/421334320"), ("nrolabs/tess-open-tois", "147950620", "exofop_toi.csv"),
           ("killercatfish/tess-hunt", "306990399", "ecn_summary.json"), ("rpinho/planet-hunt", "144439305", "PAPER-openversions.md"), ("AClaybrook/tess-planet-candidates", "262843927", "candidates.json"),
           ("bayesianexoplanets/bayesianexoplanets.github.io", "95079513", "tois_new.csv"))
PLOTS = {"bayesianexoplanets/bayesianexoplanets.github.io"}    # 700 MB of plots beside 30 MB of tables and texts
KEPLER10, K218, TOI700 = (star("Kepler-10", "KIC 11904151", "TIC 377780790", "KOI-72", ra=285.6794, dec=50.2413),
                                 star("K2-18", "EPIC 201912552", "TIC 388804061", ra=172.5603, dec=7.5883, pmra=-80., pmdec=-133.), star("TOI-700", "TIC 150428135", ra=97.0968, dec=-65.5793, pmra=-102., pmdec=161.))
# ---- what the mission found itself, and what else varies in the same light
TCE = "https://archive.stsci.edu"
TCE_COLUMNS = (("TIC", "ticid"), ("tce", "tce_plnt_num"), ("search", "sectors"), ("period", "tce_period"), ("e_period", "tce_period_err"), ("bjd", "tce_time0"), ("hours", "tce_duration"), ("depth_ppm", "tce_depth"), ("transits", "tce_num_transits"), ("strength", "tce_max_mult_ev"),
               ("offset_arcsec", "tce_ditco_msky"), ("e_offset_arcsec", "tce_ditco_msky_err"))


def mission_searches(net, have, notes, old):
    """The statistics of every dip that the mission's own searches of TESS found, one table for each search. ExoFOP lists only those that became a TOI. Kept are the columns that say which dip it is, how strong, and
    where its light is lost."""
    _, body = whole(net, TCE+"/tess/bulk_downloads/bulk_downloads_tce.html")
    links = sorted(set(re.findall(r'href="([^"]*_dvr-tcestats\.csv)"', body.decode(errors="replace"))))
    need(len(links) >= len([n for n in have.names if n.endswith(".csv")]) and links, f"the page of MAST names {len(links)} searches")

    def one(link):
        name = link.rsplit("/", 1)[1]
        first, last = re.search(r"s0*(\d+)-s0*(\d+)", name).groups()
        part = dict(name=name, url=TCE+link, title=f"the mission's own search of the sectors {first} to {last}", mark=name, raw=None)
        if have(name, name):    # a search that is done does not change
            return part
        _, body = whole(net, TCE+link)
        lines = [x for x in body.decode(errors="replace").splitlines() if x.strip() and not x.startswith("#")]
        rows = list(csv.DictReader(lines))
        need(rows and body.endswith(b"\n") and all(b in rows[0] for _, b in TCE_COLUMNS) and None not in rows[-1].values(), f"{name} is not the table it should be")
        text = io.StringIO()
        out = csv.writer(text, lineterminator="\n")
        out.writerow([a for a, _ in TCE_COLUMNS])
        which = re.search(r"s\d{4}-s\d{4}", name)[0]
        out.writerows([str(int(r["ticid"])) if b == "ticid" else which if b == "sectors" else f"{number(r[b]):.10g}" if number(r[b]) is not None else "" for _, b in TCE_COLUMNS] for r in rows)
        return dict(part, raw=text.getvalue().encode())
    with ThreadPoolExecutor(4) as pool:    # the largest table has 37 MB, and one connection brings 0.3 MB in a second
        jobs = [pool.submit(one, x) for x in links]
        for job in jobs:
            yield job.result()


# A star nearby whose light changes puts its own period into the light of this one. Three quarters of the false signals that were found around stars without a listed one had such a cause, up to 80 arcsec away (27 December 2026), and
# the question for the star itself (`surveys`) cannot see them.
def tce_says(d, row):
    a, b = re.fullmatch(r"s0*(\d+)-s0*(\d+)", d["search"]).groups()
    off, wrong = number(d.get("offset_arcsec")), number(d.get("e_offset_arcsec"))
    where = f", centroid offset of {off:.1f} +- {wrong:.1f} arcsec" if off is not None and wrong and wrong > 0 and off > 3*wrong else f", its light is lost {off:.1f} +- {wrong:.1f} arcsec from the star" if off is not None and wrong and wrong > 0 else ""
    return "CANDIDATE", f"found by the mission's own search of sector{'s' if a != b else ''} {a}{' to '+b if a != b else ''}: strength {number(d['strength']) or 0:.1f}, {number(d['depth_ppm']) or 0:.0f} ppm{where}"


# A star nearby whose light changes puts its own period into the light of this one. Three quarters of the false signals that were found around stars without a listed one had such a cause, up to 80 arcsec away (27 December 2026), and
# the question for the star itself (`surveys`) cannot see them.
WING = 1.0    # the most of a star's light that one pixel gets at r pixels: this much / r^3. 99 of 100 pixels of 21 stars without a bright neighbour have less, half have .1 (measured in 1039 pixels, 1.5 to 6 pixels from the star)
PIXELS = ((8, 40), (9, 29), (10, 24), (11, 21), (99, 13))    # the largest aperture of the mission for stars up to this brightness: 95 of 100 have fewer pixels (the same files)
PIXEL = 21.    # arcsec, TESS
FLOOR = 60.    # ppm. Where nobody says how deep the dip is, the search goes as far as for the shallowest that an hour of TESS can show
COLOUR = {"G": 1.45, "V": 3.36}    # how much brighter than in this band a star can be for TESS: 99 of 100 stars of the TESS catalogue are not redder (2326 stars). Any other band: as for V
DRIFT, TAIL = 1.8e-5, 1.5    # how much a period can be off, as a part of it, for each day of the period, where nobody gives an error: width and tail of Student's law, from 932 pairs of entries of one star in two catalogues, whose width is that of one times the root of two
CAUSED = .17    # the share of signals that a star nearby makes: 505 of the 2,891 settled ones in the TOI table of 27 December 2026 are false and say so. Of 16 that stood in no list it was 6
WRONG = .01    # the odds that a published validation may leave (Giacalone et al. 2021, section 4). A signal is struck off with no less certainty than it is validated with
AROUND_TABLES = ("B/vsx/vsx", "I/358/veb", "I/358/vrrlyr", "I/358/vcep", "I/357/tboeb", "J/ApJS/249/18/table2", "J/ApJS/258/16/tess-ebs", "J/ApJS/279/50/table3", "J/AJ/151/68/catalog")
CATALOGUES_AROUND = dict(zip(AROUND_TABLES, ("VSX", "the eclipsing binaries of Gaia DR3", "the RR Lyrae stars of Gaia DR3", "the Cepheids of Gaia DR3", "the binaries of Gaia DR3", "the variables of ZTF (Chen et al. 2020)", "the eclipsing binaries of TESS (Prsa et al. 2022)",
                                             "the eclipsing binaries of TESS (Kostov et al. 2025)", "the eclipsing binaries of Kepler (Kirk et al. 2016)")))
MOST_AROUND = 5000


def reach(tmag, depth, brighter=0.):
    """How far away, in arcsec, a star `brighter` magnitudes brighter than this one can stand and still make a dip of this depth, if all of its light goes out: its light in the wings falls with the third power."""
    pixels = next(n for m, n in PIXELS if (tmag or 99) <= m)
    return PIXEL*(pixels*WING*10**(.4*brighter)/(depth*1e-6))**(1/3)


def ask_around(who):
    """The variable stars as far as their light can reach, in catalogues that VizieR has to name. Two more questions go to VSX alone for bright ones, which reach farther."""
    need(who.get("ra") is not None and who.get("tmag"), "the place or the brightness of the star is not known")
    depth = min([d for d in who.get("depths") or [] if d] or [FLOOR])
    about = dict(place=dict(who), depth=depth)
    c = "{:.6f}{:+.6f}".format(*moved(who, 2000))
    form = VIZIER+"-source={s}&-c={c}&-c.rs={r}&-out.max="+str(MOST_AROUND)+"&-out.add=_RAJ,_DEJ"
    out = [dict(question(form, s=",".join(AROUND_TABLES), c=c, r=round(reach(who["tmag"], depth))), tables=list(AROUND_TABLES), around=about, timeout=120)]
    for brighter in (0., 3.75):    # what the question before has covered is not read twice
        out.append(dict(question(form+"&max=<{m}", s="B/vsx/vsx", c=c, r=round(reach(who["tmag"], depth, brighter+3.75)), m=round(who["tmag"]-brighter+COLOUR["V"], 1)), tables=["B/vsx/vsx"], around=about, timeout=120, beyond=reach(who["tmag"], depth, brighter)))
    return out


def variable(table, d):
    """One row of any of these catalogues in the same words: name, type, period, the error it gives, brightness, band, and which part of its light it loses at most."""
    f = lambda k: number(d.get(k))
    part = lambda mag: None if mag is None else 1-10**(-.4*abs(mag))
    if table == "B/vsx/vsx":
        return dict(name=d["Name"], type=d.get("Type") or "", period=f("Period"), wrong=None, digits=(d.get("Period") or "").rstrip("0"), mag=f("max"), band="G" if d.get("n_max") == "G" else "V", loses=part(f("min") if d.get("f_min") == "Y" else (f("min")-f("max")) if f("min") and f("max") else None))
    if table == "I/358/veb":
        return dict(name=f"Gaia DR3 {d['Source']}", type="E", period=1/f("Freq") if f("Freq") else None, wrong=None, digits="", mag=f("magModRef"), band="G", loses=part(max([x for x in (f("DepthGauss1"), f("DepthGauss2"), f("DepthE1"), f("DepthE2")) if x] or [99])))
    if table in ("I/358/vrrlyr", "I/358/vcep"):
        return dict(name=f"Gaia DR3 {d['Source']}", type="RR" if "rr" in table else "CEP", period=f("PF") or f("P1O"), wrong=None, digits="", mag=f("Gmagavg"), band="G", loses=None)
    if table == "I/357/tboeb":
        return dict(name=f"Gaia DR3 {d['Source']}", type="E", period=f("Per"), wrong=None, digits="", mag=None, band="G", loses=None)
    if table.startswith("J/ApJS/249"):
        return dict(name=d["ID"], type=d.get("Type") or "", period=f("Per"), wrong=None, digits=d.get("Per") or "", mag=f("rmag") or f("gmag"), band="r", loses=part(max([x for x in (f("rAmp"), f("gAmp")) if x] or [99])))
    if table.startswith("J/AJ/151"):
        return dict(name=f"KIC {int(d['KIC'])}", type="E", period=f("Per"), wrong=f("e_Per"), digits=d.get("Per") or "", mag=f("Kpmag"), band="G", loses=None)
    return dict(name=f"TIC {int(d['TIC'])}", type="E", period=f("Per"), wrong=f("e_Per"), digits=d.get("Per") or "", mag=f("Tmag"), band="T", loses=f("Depth-pri")/1000 if f("Depth-pri") else None)


def unsure(period, wrong=None, digits=""):
    """How far off a period can be, one sigma: its own error, or what two catalogues differ by if it has none, and never less than half of its last digit."""
    return max(wrong or DRIFT*period**2, .5*10**-len(digits.partition(".")[2]) if "." in digits else 0)


def same_clock(p, dp, q, dq):
    """How does the period p go with the signal q, with half or with twice of it? (words, how far off in widths of both errors, that width as a part of the period), the nearest of the three."""
    wide = math.hypot(dp/p, dq/q)
    return min(((words, abs(p/q/r-1)/wide, wide) for r, words in RATIOS[:3]), key=lambda x: x[1])


def by_chance(off, wide, like):
    """How likely is it that an agreement of two periods means nothing? The density of an agreement as close as this if both are one signal, against that of `like` other variables for each factor e in the period, three ratios each."""
    one = math.gamma((TAIL+1)/2)/math.gamma(TAIL/2)/math.sqrt(TAIL*math.pi)*(1+off*off/TAIL)**(-(TAIL+1)/2)/wide
    return 1/(1+one/(3*like)*CAUSED/(1-CAUSED))


NO_PLANET = re.compile(r"(?<![A-Z])(?:EW|EB|ELL|EC|RR\w*|\w*CEP\w*|DSCT|HADS|SXPHE|NL|AM)(?![A-Z])")    # what no planet can look like, however shallow it is: the light changes all the time. An EA of a catalogue can be a planet


def read_around(body, ask):
    """Of all variables around, those whose period is that of the signal, half or twice of it, and which are bright enough to make the dip. The others are counted: they say how easily two periods agree by chance."""
    text, about = body.decode(errors="replace"), ask["around"]
    who, stars = about["place"], []
    counts = collections.Counter()
    for table, d in vizier_rows(text):
        counts[table] += 1
        ra, dec = number(d.get("_RAJ2000")), number(d.get("_DEJ2000"))
        v = variable(table, d)
        if ra is None or dec is None or re.search(r"(?<![A-Z])EP(?![A-Z])", v["type"]):    # EP: the variable star is one because of its planet
            continue
        away = apart(who, ra, dec)
        if away < ask.get("beyond", 0):
            continue
        t = v["mag"]-({"T": 0}.get(v["band"], COLOUR.get(v["band"], COLOUR["V"]))) if v["mag"] is not None else None
        near = away < PIXEL/2    # not to be told from the star itself by its light
        able = math.inf if near else reach(who["tmag"], about["depth"]/max(v["loses"] or 1, 1e-6), who["tmag"]-(t if t is not None else who["tmag"]))/away    # how many times farther away it could stand and still make this dip
        if able < 1:
            continue
        stars.append(dict(v, table=table, ra=ra, dec=dec, away=away, able=able, text=" ; ".join(f"{k}={x}" for k, x in d.items() if x and not k.startswith("_"))))
    # A partial cone changes the chance calculation. Replace the whole
    # answer before matching. Never add a partial cone to its replacement.
    limit = ask.get("around_limit", MOST_AROUND)
    cut = (max(counts.values(), default=0) >= limit or
           bool(re.search(r"(?im)^#INFO\s+.*(?:truncat|overflow|limit of [0-9]+ rows)", text)))
    if "url" in ask:
        if any(previous in counts.values() for previous in ask.get("earlier_limits", ())):
            return dict(rows=[], total=1, why="VizieR still returned the old row limit")
        if cut:
            larger = limit*4
            url = ask["url"].replace(f"-out.max={limit}", f"-out.max={larger}")
            earlier = [*ask.get("earlier_limits", ()), limit]
            if len(earlier) > 1 and not any(n >= limit for n in counts.values()):
                return dict(rows=[], total=1, why=f"VizieR still truncated the cone below {limit} rows")
            return dict(works([], 0, dict(ask, url=url, around_limit=larger, earlier_limits=earlier)),
                        why=f"VizieR stopped at {limit} rows")
    rows, places = [], []
    for v in sorted((v for v in stars if v["period"]), key=lambda v: v["dec"]):    # one star stands in several catalogues, a little apart and with periods of different care
        same = next((p for p in reversed(places) if v["dec"]-p[0]["dec"] < AGREE/3600 and between(v["ra"], v["dec"], p[0]["ra"], p[0]["dec"]) < AGREE), None)
        same.append(v) if same else places.append([v])
    for q, dq in zip(who.get("periods") or [], who.get("unsure") or []):
        for entries in places:
            some = []
            for v in entries:
                words, off, wide = same_clock(v["period"], unsure(v["period"], v["wrong"], v["digits"]), q, dq)
                some.append((by_chance(off, wide, 1+sum(p is not entries and abs(math.log(p[0]["period"]/v["period"])) < .5 and max(x["able"] for x in p) >= max(x["able"] for x in entries) for p in places)), off, words, v))    # by chance: this one, or any other that could make the dip as easily
            chance, off, words, v = min(some, key=lambda x: x[:2])
            if chance > .5:
                continue
            types = {x["type"] for x in entries if x["type"]}
            itself = v["away"] < AGREE
            what = "FALSE POSITIVE" if chance < WRONG and (not itself or any(NO_PLANET.search(x) for x in types)) else "MENTION"
            place = "the star itself" if itself else f"a star {v['away']:.0f} arcsec away"
            rows.append(dict(id=v["name"], title="", text=v["text"], ra=v["ra"], dec=v["dec"], period=v["period"], mine=True, what=what, signal="this", how=words, chance=float(f"{chance:.2g}"), url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source="+urllib.parse.quote(v["table"]), of=q,
                             says=f"{place} has {'this period' if words == RATIOS[0][1] else words}: {v['name']}, {'type '+' or '.join(sorted(types))+', ' if types else ''}{v['period']:.7g} days in {CATALOGUES_AROUND[v['table']]}, {off:.1f} widths off. That this is chance: {100*chance:.2g} per cent"))
    return dict(rows=rows, total=len(rows)+cut, why="more variables stand there than VizieR sends at once", **({"truncated": [dict(file="around", kept=len(rows), total=len(rows)+1)]} if cut else {}))


L = lambda id, name, archive, fetch, url, control, known, says=star_says, **more: dict(id=id, name=name, archive=archive, fetch=fetch, url=url, control=control, known=known, says=says, **more)
NEA_PAGE = "https://exoplanetarchive.ipac.caltech.edu/"
LISTS = [
    L("nea_ps", "the table of planetary systems of the NASA Exoplanet Archive", "NASA Exoplanet Archive", tap_table("ps", "pl_name,hostname,hd_name,hip_name,tic_id,default_flag,soltype,pl_controv_flag,pl_refname,disc_refname,disc_pubdate,discoverymethod,pl_orbper,pl_rade,pl_bmasse,rv_flag,tran_flag,ttv_flag,ra,dec,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur"), NEA_PAGE, TOI700, "TOI-700 d", ps_says, group="tables of the NASA Exoplanet Archive", part="planetary systems"),
    L("nea_comp", "the table of composite planet data of the NASA Exoplanet Archive", "NASA Exoplanet Archive", tap_table("pscomppars", "pl_name,hostname,hd_name,hip_name,tic_id,disc_refname,disc_pubdate,discoverymethod,pl_orbper,pl_rade,ra,dec,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur"), NEA_PAGE, TOI700, "TOI-700 d", ps_says, group="tables of the NASA Exoplanet Archive", part="composite planet data"),
    L("nea_toi", "the table of TESS project candidates of the NASA Exoplanet Archive", "NASA Exoplanet Archive", tap_table("toi", "toi,tid,ctoi_alias,tfopwg_disp,pl_orbper,pl_tranmid,pl_trandep,pl_rade,ra,dec,toi_created,rowupdate"), NEA_PAGE, TOI700, "700.01", toi_says, group="tables of the NASA Exoplanet Archive", part="TESS project candidates"),
    L("nea_k2", "the table of K2 planets and candidates of the NASA Exoplanet Archive", "NASA Exoplanet Archive", tap_table("k2pandc", "pl_name,hostname,epic_candname,epic_hostname,k2_name,tic_id,hd_name,hip_name,default_flag,disposition,disp_refname,pl_refname,pl_orbper,pl_rade,ra,dec"), NEA_PAGE, K218, "K2-18 b", k2_says, field=K2_FIELD, group="tables of the NASA Exoplanet Archive", part="K2 planets and candidates"),
    L("nea_koi", "the cumulative table of Kepler objects of interest of the NASA Exoplanet Archive", "NASA Exoplanet Archive", tap_table("cumulative", "kepid,kepoi_name,kepler_name,koi_disposition,koi_pdisposition,koi_score,koi_period,koi_prad,koi_fpflag_nt,koi_fpflag_ss,koi_fpflag_co,koi_fpflag_ec,koi_comment,ra,dec"), NEA_PAGE, KEPLER10, "K00072.01", koi_says, field=KEPLER_FIELD, group="tables of the NASA Exoplanet Archive", part="Kepler objects of interest"),
    L("nea_koi25", "the DR25 table of Kepler objects of interest of the NASA Exoplanet Archive", "NASA Exoplanet Archive", tap_table("Q1_Q17_DR25_KOI", "kepid,kepoi_name,kepler_name,koi_disposition,koi_pdisposition,koi_score,koi_period,koi_comment,ra,dec"), NEA_PAGE, KEPLER10, "K00072.01", koi_says, field=KEPLER_FIELD, group="tables of the NASA Exoplanet Archive", part="Kepler objects of interest of DR25"),
    L("exofop_toi", "the TOI table of ExoFOP", "ExoFOP", csv_file("https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv", "TIC ID", "TOI", "Period (days)", "Comments"), "https://exofop.ipac.caltech.edu/tess/view_toi.php", TOI700, "700.01", toi_says, group="tables of ExoFOP", part="TOIs"),
    L("exofop_ctoi", "the table of community candidates (CTOIs) of ExoFOP", "ExoFOP", csv_file("https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv", "TIC ID", "CTOI", "Period (days)", "Notes"), "https://exofop.ipac.caltech.edu/tess/view_ctoi.php", star("TIC 17361", ra=219.336233, dec=-24.958522), "17361.01", ctoi_says, group="tables of ExoFOP", part="community candidates"),
    L("raven", "the tables of the RAVEN validation of TESS candidates (Lafarga et al. 2026)", "RAVEN", deposits(records=["19661443"]), "https://zenodo.org/records/19661443", star("TIC 4165850", "TOI-5160", ra=114.6394, dec=31.3945), "val_table.csv", raven_says, fresh="never"),
    L("auto_fpp", "the auto-fpp catalogue", "auto-fpp", auto_fpp, "https://auto-fpp.com/", star("TOI-1011", "TIC 114018671"), "TOI-1011.01", fpp_says),
    L("zenodo_files", "the deposits on Zenodo about TESS, Kepler and K2 planets, with the files attached to those since 2024 (up to 20 MB each)", "Zenodo", deposits(SEARCHES, ["23541981", "24094455", "24212168", "24222273", "24236098", "23297362", "23824790", "24946743", "24969301", "24974694", "24988002"]), "https://zenodo.org/", star("TIC 188725145"), "24222273", grows=True),
    L("skydex_files", "the repository of Skydex", "Skydex", repository("macrogrants/skydex", "findings/"), "https://github.com/macrogrants/skydex", star("TIC 7586789"), "tic-7586789"),
    L("skydex", "the submissions to Skydex, open and merged", "Skydex", skydex_submissions, "https://github.com/macrogrants/skydex/pulls", star("TIC 7586789"), "skydex/pull/1064", max_hours=1, grows=True, turn=from_skydex, rest="some pages of Skydex pull requests are still to be fetched"),
    L("mission_tce", "the mission's own searches of TESS (every dip that they found, candidate or not)", "MAST", mission_searches, TCE+"/tess/bulk_downloads/bulk_downloads_tce.html", star("TIC 260608820"), "s0001-s0096", tce_says, every=24*7, grows=True, rest="{} searches are still to be fetched"),
    *(L("git_"+r.split("/")[0].lower(), f"the repository {r} on GitHub", "GitHub", repository(r, pictures=r not in PLOTS), f"https://github.com/{r}", star("TIC "+tic), known, group="repositories of planet searches on GitHub", part=r) for r, tic, known in WATCHED),
    L("speeds", "a list of stars with radial velocities from a repository on GitHub (lfinnerty/RVfitting, rv_systems.txt)", "a list of stars on GitHub", names_per_line("https://raw.githubusercontent.com/lfinnerty/RVfitting/main/RVdatabases/rv_systems.txt"), "https://github.com/lfinnerty/RVfitting", star("HD 219134"), "HD 219134", spectra_say),
    L("viz_k2", "ten published catalogues of K2 planets and candidates at VizieR", "VizieR", vizier_tables(K2_CATALOGUES), "https://vizier.cfa.harvard.edu/", K218, "201912552", catalogue_says, fresh="never", field=K2_FIELD, group="published catalogues at VizieR", part="ten of K2 planets and candidates"),
    L("viz_kepler", "seven published catalogues of Kepler planets, candidates and false positives at VizieR", "VizieR", vizier_tables(KEPLER_CATALOGUES), "https://vizier.cfa.harvard.edu/", KEPLER10, "J/ApJ/822/86", catalogue_says, fresh="never", field=KEPLER_FIELD, group="published catalogues at VizieR", part="seven of Kepler planets, candidates and false positives"),
    L("viz_tess", "ten published catalogues of TESS candidates, validations and false positives at VizieR", "VizieR", vizier_tables(TESS_CATALOGUES), "https://vizier.cfa.harvard.edu/", TOI700, "J/ApJS/254/39", catalogue_says, fresh="never", group="published catalogues at VizieR", part="ten of TESS candidates, validations and false positives"),
    L("viz_odds", "published tables of FPP, NFPP and vetting scores from refereed papers at VizieR (Kunimoto 2025, Giacalone 2021, Valizadegan 2023 & 2025, Morton 2016, Crossfield 2016, Mayo 2018, Livingston 2018)", "VizieR", vizier_tables(ODDS_TABLES), "https://vizier.cfa.harvard.edu/", star("TOI-198", "TIC 12421862", ra=2.26816, dec=-27.12213), "J/AJ/170/280/table4", catalogue_says, fresh="never", group="published catalogues at VizieR", part="tables of FPP, NFPP and vetting scores from refereed papers"),
    L("viz_speeds", "five published catalogues of stars with precise radial velocities at VizieR (HARPS, HIRES, CARMENES)", "VizieR", vizier_tables(SPEED_CATALOGUES, 20_000), "https://vizier.cfa.harvard.edu/", star("HD 10700", "GJ 71", ra=26.0170, dec=-15.9375, pmra=-1721., pmdec=854.), "J/A+A/636/A74", spectra_say, fresh="never", near=8., group="published catalogues at VizieR", part="five of stars with precise radial velocities from HARPS, HIRES, APF and CARMENES"),
    L("wasp_false", "the false positives of SuperWASP (Schanche et al. 2019)", "VizieR", vizier_tables(["J/MNRAS/488/4905"]), "https://vizier.cfa.harvard.edu/", star("TIC 380152938", ra=.131128, dec=20.508548), "J000031.46+203030.6", wasp_says, fresh="never", group="published catalogues at VizieR", part="the false positives of SuperWASP"),
    L("eblm", "118 pairs of a star and a red dwarf with orbits from speeds (Triaud et al. 2017)", "arXiv", eblm_pairs, "https://arxiv.org/abs/1707.07521", star("TIC 38850860", ra=8.9183, dec=-69.8145), "EBLM J0035-69", eblm_says, fresh="never"),
    L("small_lists", "small lists of transit candidates", "MAST, GitHub, arXiv and Zenodo", small_tables,
      small_lists.SOURCES[0][2], star("TIC 274151135"), "10.86795", small_lists.says, turn=small_lists.turn),
    L("t16", "the two tables of candidates of the T16 Planet Hunt (Roth et al. 2026)", "the Astrophysical Journal Supplement Series", t16_tables, T16_PAPER, star("TIC 206711980", ra=54.537129, dec=-13.972659), "5112648259349822976", t16_says, fresh="never"),
    L("papers_vizier", "the tables at VizieR of the papers about planets and about TESS, Kepler and K2 (up to 30,000 rows each, and 120,000 where they are about candidates), and the titles of all its catalogues", "VizieR", published, "https://vizier.cfa.harvard.edu/", TOI700, "J/ApJS/254/39", published_says, every=168, grows=True, turn=from_vizier, rest="the tables of {} papers are still to be fetched"),
    L("papers_arxiv", "the texts of the papers on arXiv that treat many candidates of TESS, Kepler and K2, and the summaries of all others about these missions", "arXiv", survey_texts, "https://arxiv.org/", TOI700, "2001.00952", every=48, grows=True, turn=from_arxiv, rest="the texts of {} papers are still to be fetched"),
    L("notes", "titles and abstracts of the Research Notes of the AAS, from Crossref", "Research Notes of the AAS", research_notes, "https://api.crossref.org/", star("TIC 22760643"), "10.3847/2515-5172/ae3758"),
    L("encyclopaedia", "the Extrasolar Planets Encyclopaedia", "Extrasolar Planets Encyclopaedia", encyclopaedia, "https://exoplanet.eu/", TOI700, "TOI-700", encyclopaedia_says),
]


def as_source(one):
    turn = one.get("turn") or (lambda row: row)
    return dict(one, kind="list", ask=lambda who: [dict(url=one["url"], how="list", form=f"list {one['id']}", names=[], list=one)], read=lambda body, ask: dict(body, read=len(body["rows"]), rows=[turn(r) for r in body["rows"]]))


def search_shelf(who, shelf=None, only_ids=None):
    """Search local shelf lists through as_source() -> shelf.look() -> read() -> match(), gathering every hit without typing or dropping."""
    sh = shelf if isinstance(shelf, Shelf) else Shelf.__new__(Shelf)
    if not isinstance(shelf, Shelf):
        sh.home = _shelf_lists_dir(shelf)
    results = []
    for one in LISTS:
        if only_ids is not None and one["id"] not in only_ids:
            continue
        if not (sh.home/one["id"]/"index.sqlite").is_file():
            continue
        src = as_source(dict(one, fresh="never"))
        if why := cannot(src, who):
            results.append(dict(id=one["id"], name=one["name"], archive=one["archive"], kind="list", must=True, state="CANNOT HOLD IT", reason=why, hits=[]))
            continue
        ask = src["ask"](who)[0]
        done, got = sh.look(ask, who)
        if not got:
            results.append(dict(id=one["id"], name=one["name"], archive=one["archive"], kind="list", must=True, state="NOT REACHED", reason=(done or {}).get("error") or "no list", hits=[]))
            continue
        body = src["read"](got, ask)
        hits = [m for r in body["rows"] if (m := match(r, who, src)) is not None]
        results.append(dict(id=one["id"], name=one["name"], archive=one["archive"], kind="list", must=True, state="FOUND" if hits else "NOTHING", reason="", as_of=(done or {}).get("as_of"), asked_utc=(done or {}).get("looked"), hits=hits))
    for star in _other_searches(who):
        for main, other in zip(results, search_shelf(star, shelf, only_ids)):
            _include_search(main, other, star)
    return results


# ---- sources that are asked for each star
CIRCLE = .0014    # degrees around the place of a star in which its entry in Gaia is looked for
TAP = "?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY={q}"


def spelled(who, most=12):
    """The names worth asking for, the most telling ones first."""
    return who.get("ask", who["names"])[:most]


def for_full_text(who):
    """OpenAlex reads whole papers. A long number is found there only without the letters in front of it, and any other name only in quotation marks."""
    out = []
    for n in [*spelled(who, 14), *(who.get("by_source") or {})]:    # every name that any catalogue gives, UCAC, APASS and WISE too: one question holds them all
        m = re.fullmatch(r"(?:TIC|KIC|EPIC|Gaia DR\d) (\d{7,}(?:\.\d\d)?)", n)
        out.append(m[1] if m else f'"{n}"')
    return list(dict.fromkeys(out))[:40]


def js(body):
    return json.loads(body.decode("utf-8", errors="strict"))


def table_of(body, *columns):
    """The rows of a CSV answer that has the columns it should have. An error page or another table does not."""
    rows = csv.DictReader(io.StringIO(body.decode(errors="replace")))
    have = [str(h).strip().lower() for h in rows.fieldnames or []]
    need(all(c in have for c in columns), f"no column {next((c for c in columns if c not in have), '')}")
    return [{str(k).strip().lower(): (v or "").strip() if isinstance(v, str) else v for k, v in r.items()} for r in rows]


def works(rows, total, following=None):
    return dict(rows=scrub_obj(rows), total=total, read=len(rows), next=following)


def arxiv_of(*texts):
    m = next((m for t in texts for m in [re.search(r"(?i)arxiv[.:/]*(?:org/)?(?:abs/|pdf/)?\s*(\d{4}\.\d{4,5}|[a-z-]+/\d{7})", str(t or ""))] if m), None)
    return m[1] if m else None


def read_arxiv(body, ask):
    if body.lstrip()[:1] == b"{":
        d = js(body)
        need(isinstance(d.get("rows"), list) and isinstance(d.get("total"), int), "no arXiv OAI rows")
        return works(d["rows"], int(d["total"]))
    text = body.decode("utf-8")
    total = int(re.search(r"<opensearch:totalResults[^>]*>(\d+)<", text)[1])
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", text, re.S):
        get = lambda tag: html.unescape(" ".join((re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", e, re.S) or ["", ""])[1].split()))
        no = re.search(r"/abs/(.+?)(?:v\d+)?$", get("id"))[1]
        out.append(dict(id="arXiv:"+no, arxiv=no, title=get("title"), text=get("summary"), year=get("published")[:4], url="https://arxiv.org/abs/"+no, doi=(re.search(r"<arxiv:doi[^>]*>(.*?)<", e) or [None, None])[1], work=True))
    return works(out, total)


def read_openalex(body, ask):
    d, out = js(body), []
    for w in d["results"]:
        placed = sorted((i, x) for x, at in (w.get("abstract_inverted_index") or {}).items() for i in at)
        doi = str(w.get("doi") or "").replace("https://doi.org/", "")
        out.append(dict(id=doi or w["id"], doi=doi, arxiv=arxiv_of(doi, *((p or {}).get("landing_page_url") for p in w.get("locations") or [])), title=w.get("title") or "", text=" ".join(x for _, x in placed), year=str(w.get("publication_year") or ""), url=w.get("doi") or w["id"], work=True, subject=((w.get("primary_topic") or {}).get("subfield") or {}).get("display_name") or ""))
    return works(out, int(d["meta"]["count"]))


def read_zenodo(body, ask):
    d = js(body)["hits"]
    out = [dict(id=f"10.5281/zenodo.{r['id']}", doi=r.get("doi") or f"10.5281/zenodo.{r['id']}", title=re.sub(r"<[^>]+>", "", r["metadata"].get("title") or ""), text=re.sub(r"<[^>]+>", " ", str(r["metadata"].get("description") or "")), year=max(listing_dates.iso(r.get("created")),listing_dates.iso(r["metadata"].get("publication_date")))[:4],
                url=f"https://zenodo.org/records/{r['id']}", work=True, creators=[str(c.get("name")) for c in r["metadata"].get("creators") or []], concept=str(r.get("conceptdoi") or "")) for r in d["hits"]]
    page = int(re.search(r"&page=(\d+)", ask["url"])[1])
    more = dict(ask, url=ask["url"].replace(f"&page={page}", f"&page={page+1}")) if page*25 < d["total"] else None
    return works(out, d["total"], more)


def read_datacite(body, ask):
    d, out = js(body), []
    for w in d["data"]:
        a = w["attributes"]
        out.append(dict(id=a["doi"], doi=a["doi"], arxiv=arxiv_of(a["doi"]), title=" ".join(t.get("title") or "" for t in a.get("titles") or []), text=" ".join(t.get("description") or "" for t in a.get("descriptions") or []), year=str(a.get("publicationYear")), url="https://doi.org/"+a["doi"], work=True))
    return works(out, int(d["meta"]["total"]))


def read_europe(body, ask):
    d = js(body)
    out = [dict(id=w.get("doi") or w["id"], doi=w.get("doi") or "", title=w.get("title") or "", text=w.get("abstractText") or "", year=w.get("pubYear") or "", url="https://doi.org/"+w["doi"] if w.get("doi") else f"https://europepmc.org/article/{w['source']}/{w['id']}", work=True) for w in d["resultList"]["result"]]
    return works(out, int(d["hitCount"]))


def read_hal(body, ask):
    d, one = js(body)["response"], lambda x: str(x[0] if isinstance(x, list) else x or "")
    return works([dict(id=w.get("doiId_s") or w["uri_s"], doi=w.get("doiId_s") or "", arxiv=w.get("arxivId_s"), title=one(w.get("title_s")), text=one(w.get("abstract_s")), year=str(w.get("producedDateY_i") or ""), url=w["uri_s"], work=True) for w in d["docs"]], int(d["numFound"]))


def read_ntrs(body, ask):
    d = js(body)
    doi = lambda w: next((str(p["doi"]) for p in w.get("publications") or [] if p.get("doi")), "")
    return works([dict(id=doi(w) or f"NTRS {w['id']}", doi=doi(w), title=w.get("title") or "", text=w.get("abstract") or "", year=str(w.get("distributionDate") or "")[:4], url=f"https://ntrs.nasa.gov/citations/{w['id']}", work=True) for w in d["results"]], int(d["stats"]["total"]))


def read_scholar(body, ask):
    d = js(body)
    out = [dict(id=(w.get("externalIds") or {}).get("DOI") or w["paperId"], doi=(w.get("externalIds") or {}).get("DOI") or "", arxiv=(w.get("externalIds") or {}).get("ArXiv"), title=w.get("title") or "", text=w.get("abstract") or "", year=str(w.get("year") or ""), url="https://www.semanticscholar.org/paper/"+w["paperId"], work=True) for w in d["data"]]
    return works(out, int(d["total"]))


# https://docs.github.com/en/rest/search/search#search-code
# https://docs.github.com/en/rest/search/search#timeouts-and-incomplete-results
# 1,000 files (10 pages of 100) per query, not across aliases and slices.
# No shared page budget: each inclusive byte interval gets at most one retry
# before it shrinks or fails. The whole-query recount is terminal.
CODE_RANGE = (0, 384*1024)


def read_code(body, ask):
    d = js(body)
    need(d["incomplete_results"] is False, "GitHub says that its answer is incomplete")
    total = d["total_count"]
    need(type(total) is int and total >= 0, "missing GitHub count")
    page = ask.get("page", 1)
    sizes = [tuple(s) for s in ask.get("sizes") or [CODE_RANGE]]
    low, high = sizes[0]
    leaf, joined = ask.get("_files", ({}, {}))
    sp = urllib.parse.urlsplit(ask["url"])
    qs = urllib.parse.parse_qs(sp.query, keep_blank_values=True)
    words = qs["q"][0].partition(" size:")[0]

    def follow(parts, number=1, retry=False, check=False):
        lo, hi = parts[0]
        query = words if (lo, hi) == CODE_RANGE else f"{words} size:{lo}..{hi}"
        params = {**qs, "q": [query], "page": [str(number)]}
        url = sp._replace(query=urllib.parse.urlencode(params, doseq=True)).geturl()
        nxt = dict(ask, url=url, sizes=parts, page=number, code_retry=retry,
                   check_union=check, expected=expected, _files=(leaf, joined))
        return dict(works([], 0, nxt), reported=total)

    def finish(rows):
        return dict(works(list(rows.values()), len(rows)), reported=total)

    expected = ask.get("expected", total)
    if ask.get("check_union"):
        # Recheck a moving index once. Keep positive rows, but a discrepancy
        # cannot prove that a listing was absent.
        got = finish(joined)
        if total != len(joined):
            got["note"] = f"GitHub counts {total} files for the whole question. Read size by size, each to its own last count, they are {len(joined)}. I cannot explain the difference of {abs(total-len(joined))}"
            got["count_gap"] = True
        if not joined and (expected or total):
            got.update(total=total or expected, why=got.get("note") or
                       f"GitHub first counted {expected} files but the size ranges returned none")
        return got
    split = total > 1000 or (total == 1000 and sizes != [CODE_RANGE])
    if split and low < high:
        # The count may cross the ceiling even on page ten. No partial
        # parent rows can then count towards either of the children.
        leaf = {}
        # Start with the measured 64 KiB boundary, then split geometrically. Small
        # files in the first interval are often concentrated near zero.
        mid = 65535 if (low, high) == CODE_RANGE else min(high-1, int(((low+1)*high)**.5))
        if (low, high) == CODE_RANGE:
            expected = total
        return follow([(low, mid), (mid+1, high), *sizes[1:]])

    for x in d["items"]:
        repo = x["repository"]["full_name"]
        key = f"{repo}/{x['path']}"
        leaf[key] = dict(id=key, title=f"{repo}: {x['path']}", url=x["html_url"], repository=repo,
                         text=" ... ".join(m.get("fragment") or "" for m in x.get("text_matches") or []))
    if len(leaf) < total and len(d["items"]) == 100 and page < 10:
        return follow(sizes, page+1, ask.get("code_retry", False))
    if len(leaf) != total or split:
        if not ask.get("code_retry"):
            leaf = {}
            return follow(sizes, retry=True)
        if low < high and not split and len(leaf) < total:    # still short: size by size each part shows its own last count, and so does a part of a part
            leaf = {}
            if (low, high) == CODE_RANGE:
                expected = total
            mid = 65535 if (low, high) == CODE_RANGE else min(high-1, int(((low+1)*high)**.5))
            return follow([(low, mid), (mid+1, high), *sizes[1:]])
        partial = {**joined, **leaf}
        got = dict(works(list(partial.values()), len(partial)+1), reported=total)
        got["why"] = f"{total} entries, {len(leaf)} distinct files read"
        if split:
            got["why"] = f"GitHub size {low}..{high} still has {total} entries"
        return got
    joined.update(leaf)
    leaf = {}
    if len(sizes) > 1:
        return follow(sizes[1:])
    if (low, high) != CODE_RANGE and len(joined) != expected:
        return follow([CODE_RANGE], retry=True, check=True)
    return finish(joined)


def read_issues(body, ask):
    d = js(body)
    need(d["incomplete_results"] is False, "GitHub says that its answer is incomplete")
    return works([dict(id=x["html_url"], title=x["title"], text=x.get("body") or "", url=x["html_url"], year=x["created_at"][:4]) for x in d["items"]], d["total_count"])


def votable_rows(body, *columns):
    """Rows of an IVOA VOTable (TABLEDATA): (list of dicts, overflow_bool). Rejects HTML, cut-off XML, and QUERY_STATUS=ERROR."""
    text = body.decode(errors="replace")
    need("<VOTABLE" in text[:4000] and "</VOTABLE>" in text[-2000:], "the VOTable breaks off in the middle")
    root = ET.fromstring(body)
    tag = lambda el: el.tag.rsplit("}", 1)[-1]
    overflow = False
    for el in root.iter():
        if tag(el) == "INFO" and el.attrib.get("name") == "QUERY_STATUS":
            val = (el.attrib.get("value") or "").upper()
            if val == "ERROR":
                need(False, f"TAP error: {(' '.join((el.text or '').split()))[:140] or 'QUERY_STATUS=ERROR'}")
            if val == "OVERFLOW":
                overflow = True
    tables = [el for el in root.iter() if tag(el) == "TABLE"]
    need(tables, "no TABLE in VOTable")
    fields = [el.attrib.get("name", "") for el in tables[0] if tag(el) == "FIELD"]
    for c in columns:
        need(c in fields, f"no column {c}")
    rows = []
    for tr in tables[0].iter():
        if tag(tr) == "TR":
            cells = ["".join(td.itertext()) for td in tr if tag(td) == "TD"]
            need(len(cells) == len(fields), "a VOTable row breaks off in the middle")
            rows.append(dict(zip(fields, cells)))
    return rows, overflow


SIMBAD_SCRIPT = "https://simbad.idia.ac.za/simbad/sim-script"


def simbad_script_objects(text):
    """Parse SIMBAD sim-script ::data:: output formatted with OBJ|main|ra|dec|pmra|pmdec|otype|ids|bibs|END."""
    need("::data::" in text, "no answer of SIMBAD sim-script")
    data_part = text.split("::data::", 1)[1]
    out = []
    for m in re.finditer(r"OBJ\|(.*?)\|END", data_part, re.S):
        parts = m[1].split("|")
        if len(parts) < 8:
            continue
        main = " ".join(parts[0].split())
        ra, dec, pmra, pmdec = (number(parts[k]) for k in (1, 2, 3, 4))
        otype = parts[5].strip()
        raw_ids = parts[6]
        sep = ";" if ";" in raw_ids else ","
        ids = [" ".join(x.split()) for x in raw_ids.split(sep) if x.strip()]
        bibs = re.findall(r"(?:18|19|20)\d{2}[A-Za-z][A-Za-z0-9&.+]{14}", parts[7])
        out.append(dict(main=main, ra=ra, dec=dec, pmra=pmra, pmdec=pmdec, type=otype, names=ids, bibs=bibs))
    return out


def simbad_script_bibs(text):
    """Parse SIMBAD sim-script 'query bibcode ...' output into reference rows (id, title, doi, year, arxiv, url)."""
    need("::data::" in text, "no answer of SIMBAD sim-script")
    data_part = text.split("::data::", 1)[1]
    rows, cur = [], None
    for line in data_part.splitlines():
        m = re.match(r"^(\d{4}[A-Za-z0-9&.+]{15})\s*=\s*(.*)$", line.strip())
        if m:
            if cur:
                rows.append(cur)
            doi_m = re.search(r"(?i)\bDOI\s+(10\.\d{4,9}/\S+)", m[2])
            cur = dict(bib=m[1], doi=doi_m[1].rstrip(".,;") if doi_m else "", lines=[])
        elif cur is not None and line.strip():
            cur["lines"].append(line.strip())
    if cur:
        rows.append(cur)
    out = []
    for r in rows:
        body_lines = [x for x in r["lines"] if not x.startswith(("Files:", "Notes:", "Abstract:"))]
        title = body_lines[2] if len(body_lines) >= 3 else (body_lines[-1] if body_lines else "")
        bib = r["bib"]
        out.append(dict(id=bib, title=title, doi=r["doi"], arxiv=arxiv_of(bib, r["doi"]), text="", year=bib[:4], url="https://ui.adsabs.harvard.edu/abs/"+bib, mine=True, work=True))
    return out


def _simbad_bib_ask(bibs, total):
    batch, rest = bibs[:60], bibs[60:]
    script = "output console=off\noutput script=off\n" + "\n".join(f"query bibcode {b}" for b in batch) + "\n"
    return dict(url=SIMBAD_SCRIPT, data=urllib.parse.urlencode({"script": script}), how="post", timeout=45, tries=2, sim_script="bibdetail", bib_queue=rest, bib_total=total, names=[])


def read_references(body, ask):
    """References from SIMBAD TAP (VOTable or CSV), simbad_pool snapshot, or sim-script fallback. Cut-off, ERROR, OVERFLOW, or TOP cap never count as whole."""
    top = ask.get("top", 900)
    if b"<VOTABLE" in body[:4000]:
        rows, overflow = votable_rows(body, "bibcode", "title", "year")
        out = [dict(id=r["bibcode"], title=r["title"], doi=r.get("doi") or "", arxiv=arxiv_of(r["bibcode"]), text="", year=r["year"], url="https://ui.adsabs.harvard.edu/abs/"+r["bibcode"], mine=True, work=True) for r in rows]
        capped = bool(top and len(rows) >= top)
        why = "SIMBAD TAP returned QUERY_STATUS=OVERFLOW" if overflow else (f"SIMBAD reached the {top}-row limit" if capped else None)
        return dict(rows=scrub_obj(out), total=len(out)+int(overflow or capped), **({"why": why} if why else {}))
    if ask.get("sim_script") == "bibdetail":
        rows = simbad_script_bibs(body.decode("utf-8", errors="replace"))
        rest = ask.get("bib_queue") or []
        nxt = _simbad_bib_ask(rest, ask.get("bib_total", len(rows))) if rest else None
        return dict(rows=scrub_obj(rows), total=ask.get("bib_total", len(rows)), read=len(rows), next=nxt)
    if ask.get("sim_script") == "biblist" or b"::data::" in body[:200]:
        objs = simbad_script_objects(body.decode("utf-8", errors="replace"))
        bibs = sorted({b for o in objs for b in o["bibs"]}, reverse=True)
        if not bibs:
            return dict(rows=[], total=0, read=0)
        return dict(rows=[], total=len(bibs), read=0, next=_simbad_bib_ask(bibs, len(bibs)))
    need(body.endswith((b"\n", b"\r")), "the table breaks off in the middle")
    rows = table_of(body, "bibcode", "title", "year")
    out = [dict(id=r["bibcode"], title=r["title"], doi=r.get("doi") or "", arxiv=arxiv_of(r["bibcode"]), text="", year=r["year"], url="https://ui.adsabs.harvard.edu/abs/"+r["bibcode"], mine=True, work=True) for r in rows]
    capped = bool(top and len(rows) >= top)
    why = f"SIMBAD reached the {top}-row limit" if capped else None
    return dict(rows=scrub_obj(out), total=len(out)+int(capped), **({"why": why} if why else {}))


# Allow-list of ExoFOP fields we actually use. Everything else (including cuser, scuser, tfopwg_user, and any unknown/new personal key) is dropped BEFORE anything is stored.
EXOFOP_ALLOW = {
    "tois": frozenset({"toi", "ctoi", "disp_tfop", "disp_tess", "tfopwg_disp", "tess_disp", "notes", "comments", "date", "toidate1", "toidate2", "date_toi_alerted", "toi_created", "source", "discovery", "sector", "signal", "per", "period"}),
    "ctois": frozenset({"ctoi", "candname", "tdisp", "cdisp", "cnotes", "notes", "paper", "cdate", "ctoi_created", "date_created", "ctoi_date", "lastmod", "discovery", "per", "period", "dep_p", "dur", "epoch", "rad"}),
    "planet_parameters": frozenset({"toi", "name", "candname", "per", "per_e", "disp", "pdate", "pnotes", "prov", "prov_title", "rad", "dep_p", "dur", "epoch", "snr"}),
    "spectroscopy": frozenset({"stel", "sinst", "sdate", "snotes", "stoi", "splname", "swave", "ssres"}),
    "imaging": frozenset({"itel", "iinst", "ifilt", "idate", "inotes", "itype", "itoi", "iplname"}),
    "time_series": frozenset({"tstel", "tscam", "tsfilt", "tsdate", "tsdur", "tsnotes", "tsnum", "tstype", "tstoi", "tsplname"}),
    "stellar_companions": frozenset({"sep", "sep_e", "separation", "pa", "pa_e", "dmag", "dmag_e", "deltamag", "filt", "odate", "scdate", "scnotes"}),
    "files": frozenset({"fid", "ftype", "fname", "fdesc", "fdate", "ftoi", "fplname"}),
    "confirmed_planets": frozenset({"confirmed_planets"}),
}
EXOFOP_CSV_ALLOW = frozenset({"tic id", "toi", "ctoi", "previous ctoi", "promoted to toi", "discovery data source", "candidate name", "tess disposition", "tfopwg disposition", "planet name", "source", "detection", "ra", "dec", "epoch (bjd)", "transit epoch (bjd)", "period (days)", "duration (hours)", "duration (hrs)", "depth (ppm)", "depth ppm", "planet radius (r_earth)", "sectors", "date toi alerted (utc)", "date toi updated (utc)", "date modified", "ctoi lastmod", "ctoi created", "ctoi_created", "date_created", "date created", "toi_created", "lastmod", "paper", "notes", "comments"})


def _allow_exofop(section, row):
    keep = EXOFOP_ALLOW.get(section, frozenset())
    return {k: v for k, v in (row or {}).items() if k.lower() in keep and v not in ("", None)}


def read_exofop(body, ask):
    """All sections of the page of one star. Only allow-listed keys are kept; everything else is dropped before anything is stored."""
    d = js(body)
    tic = d["basic_info"]["tic_id"]
    need(f"id={tic}&" in ask["url"], f"the page is of TIC {tic}")
    need(all(isinstance(d[k], list) for k in ("tois", "ctois", "planet_parameters", "spectroscopy", "imaging", "time_series", "files", "stellar_companions")), "a section is missing")
    rows, page = [], f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}"
    add = lambda section, no, x, says, **more: (
        (clean := _allow_exofop(section, x)),
        rows.append(dict(id=f"{section} {no}", title="", text=" ; ".join(f"{k}={v}" for k, v in clean.items()), data=clean, url=page, mine=True, says=says, section=section, **more))
    )
    for i, raw_x in enumerate(d["tois"]):
        x = _allow_exofop("tois", raw_x)
        word = x.get("tfopwg_disp") or x.get("disp_tfop") or x.get("tess_disp") or x.get("disp_tess") or ""
        note = x.get("notes") or x.get("comments") or ""
        refs = citations_in(note)
        dt = str(x.get("date_toi_alerted") or x.get("toidate1") or x.get("toi_created") or "")[:10] or None
        add("tois", x.get("toi") or i, x, f"TOI {x.get('toi')}: {word or 'no disposition'}"+(f", note: {note}" if note else ""), period=number(x.get("per") or x.get("period")), names=f"TOI-{x.get('toi')}", date=dt, **(dict(references=refs) if refs else {}))
    for i, raw_x in enumerate(d["ctois"]):
        x = _allow_exofop("ctois", raw_x)
        note = x.get("notes") or x.get("cnotes") or ""
        paper = x.get("paper") or ""
        refs = citations_in(f"{paper} {note}")
        dt, precision, field = listing_dates.exofop_day(x, True)
        add("ctois", x.get("ctoi") or i, x, f"CTOI {x.get('ctoi')}: {note}"+(f", paper: {paper}" if paper else ""), period=number(x.get("per") or x.get("period")), date=dt or None, precision=precision, date_source=field, **(dict(references=refs) if refs else {}))
    for i, raw_x in enumerate(d["planet_parameters"]):
        x = _allow_exofop("planet_parameters", raw_x)
        pnote = x.get("pnotes") or ""
        refs = citations_in(pnote)
        dt = str(x.get("pdate") or "")[:10] or None
        add("planet_parameters", i, x, f"parameters of {x.get('name') or x.get('toi') or 'a planet'} on {dt or '-'}: {pnote}", period=number(x.get("per")), date=dt, **(dict(references=refs) if refs else {}))
    for section, tel, inst, day in (("spectroscopy", "stel", "sinst", "sdate"), ("imaging", "itel", "iinst", "idate"), ("time_series", "tstel", "tscam", "tsdate")):
        for i, raw_x in enumerate(d[section]):
            x = _allow_exofop(section, raw_x)
            add(section, str(i), x, f"{x.get(tel)} {x.get(inst)} on {str(x.get(day))[:10]}", **(dict(instrument=x.get(inst), day=str(x.get(day))[:10]) if section != "time_series" else {}))
    for i, raw_x in enumerate(d["stellar_companions"]):
        x = _allow_exofop("stellar_companions", raw_x)
        sep, dmag = x.get("sep") or x.get("separation"), x.get("dmag") or x.get("deltamag")
        detail = f" (sep {sep}\"" + (f", dmag {dmag}" if dmag not in ("", None) else "") + ")" if sep not in ("", None) else ""
        add("stellar_companions", i, x, f"a companion star is listed{detail}")
    for i, raw_x in enumerate(d["files"]):
        x = _allow_exofop("files", raw_x)
        add("files", x.get("fid") or i, x, f"{x.get('fname')}: {x.get('fdesc')}")
    planets = d["basic_info"].get("confirmed_planets")
    if planets:
        add("confirmed_planets", 0, dict(confirmed_planets=planets), f"confirmed planets of this star: {planets}")
    return works(rows, len(rows))


def _read_csv_prefix(line, n_fields):
    """Parse exactly `n_fields` leading RFC-4180 CSV fields from `line`, returning `(fields, remainder)` or `None`.
    Respects quoted fields containing commas (e.g. `"Smith, Jane"`), leaving broken HTML quotes solely inside the trailing notes remainder."""
    fields, i, n = [], 0, len(line)
    for _ in range(n_fields):
        if i >= n:
            return None
        if line[i] == '"':
            i += 1
            buf = []
            closed = False
            while i < n:
                ch = line[i]
                if ch == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        buf.append('"')
                        i += 2
                        continue
                    i += 1
                    closed = True
                    break
                buf.append(ch)
                i += 1
            if not closed or i >= n or line[i] != ",":
                return None
            fields.append("".join(buf))
            i += 1
        else:
            j = line.find(",", i)
            if j < 0:
                return None
            fields.append(line[i:j])
            i = j + 1
    return fields, line[i:]


def _parse_exofop_notes_rows(body):
    """Parse ExoFOP download_obsnotes.php CSV using CSV rules for the leading fields and handling broken HTML quotes only inside the trailing `notes` column."""
    text = body.decode("utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    first = next((i for i, ln in enumerate(lines) if ln.strip()), None)
    need(first is not None, "no header in ExoFOP observing notes")
    hdr = [c.strip().lower() for c in next(csv.reader([lines[first]]))]
    need("tic id" in hdr and "notes" in hdr, "no column notes")
    if hdr[-1] != "notes":
        return table_of(body, "tic id", "notes")
    n_prefix = len(hdr) - 1
    id_idx = hdr.index("id") if "id" in hdr[:n_prefix] else None
    tic_idx = hdr.index("tic id")
    date_idxs = [idx for idx, col in enumerate(hdr[:n_prefix]) if any(k in col for k in ("lastmod", "date"))]
    date_pat = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2})?)?$")

    def _starts_row(ln):
        parsed = _read_csv_prefix(ln, n_prefix)
        if parsed is None:
            return None
        fields, rest = parsed
        if id_idx is not None and not fields[id_idx].strip().isdigit():
            return None
        tic_val = fields[tic_idx].strip()
        if not tic_val.isdigit():
            return None
        if date_idxs:
            if not any((fields[di].strip() == "" or date_pat.match(fields[di].strip())) for di in date_idxs):
                return None
        return fields, rest

    records, cur_fields, cur_note = [], None, None
    for ln in lines[first+1:]:
        if not ln.strip():
            if cur_note is not None:
                cur_note += "\n"
            continue
        hit = _starts_row(ln)
        if hit is not None:
            if cur_fields is not None:
                records.append((cur_fields, cur_note))
            cur_fields, cur_note = hit
        elif cur_fields is not None:
            cur_note += "\n" + ln
    if cur_fields is not None:
        records.append((cur_fields, cur_note))
    rows = []
    for fields, raw_note in records:
        row = {hdr[i]: fields[i].strip() for i in range(n_prefix)}
        note = raw_note.strip()
        if len(note) >= 2 and note[0] == '"' and note[-1] == '"':
            note = note[1:-1].replace('""', '"')
        row["notes"] = note
        rows.append(row)
    need(rows or not any(line.strip() for line in lines[first+1:]), "unreadable observing notes")
    return rows


def read_notes(body, ask):
    """Observing notes of ExoFOP: allow-list only (id, tic id, lastmod, notes); full note text kept without truncation."""
    rows = _parse_exofop_notes_rows(body)
    out = []
    for r in rows:
        keep = {k: r.get(k) for k in ("id", "tic id", "lastmod", "notes") if r.get(k) not in ("", None)}
        raw_note = html.unescape(re.sub(r"<[^>]+>", " ", str(keep.get("notes") or "")))
        clean = " ".join(raw_note.split())
        refs = citations_in(clean)
        dt = str(keep.get("lastmod") or "")[:10]
        out.append(dict(id=f"note {keep.get('id', '')}".strip(), title="", text=clean, url="https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id="+str(keep.get("tic id") or ""), mine=True, what="MENTION", says=f"observing note last changed on {dt}: {clean}", section="notes", date=dt, precision="upper limit", date_source="lastmod", **(dict(references=refs) if refs else {})))
    return works(out, len(out))


def boxes(who, width):
    """One box around the star, wide enough for its own motion, or two where the count of right ascension begins again."""
    fast = math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*30/3.6e6
    w = width/3600+fast
    d1, d2, wide = max(-90, who["dec"]-w), min(90, who["dec"]+w), min(180, w/max(.001, math.cos(math.radians(min(89.9, abs(who["dec"])+w)))))
    a, b = (who["ra"] % 360)-wide, (who["ra"] % 360)+wide
    return [(max(0, a), min(360, b), d1, d2)]+([(a+360, 360, d1, d2)] if a < 0 else [(0, b-360, d1, d2)] if b > 360 else [])


def spectra(id, name, archive, base, sql, columns, control, known, how="get", data=None, scale=1., most=2000, **more):
    """An archive of observations, asked by place. Entries of a neighbour are counted, and are no hits."""
    ra, dec, target, instrument, day = columns

    def ask(who):
        need(who.get("ra") is not None, "the place of the star is not known")
        some = boxes(who, 60) if "{3}" in sql else [(*moved(who, 2010), 60/3600+math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*16/3.6e6)]
        return [dict(question(base+(TAP if how == "get" else ""), how=how, data=data, q=sql.format(*(f"{x*scale:.7f}" for x in box))), brief=True) for box in some]

    def read(body, ask):
        rows = table_of(body, ra, dec, target, day)
        if id == "tng" and len(rows) == most and ask.get("larger"):
            return dict(rows=[], total=1, why="TNG still returned the old row limit")
        if id == "tng" and len(rows) >= most and not ask.get("larger"):
            # TOP is our own limit. This goes out alone, outside TAP batching.
            data = ask["data"].replace(f"TOP%20{most}", f"TOP%20{most*4}")
            return works([], 0, dict(ask, data=data, larger=most*4))
        out = [dict(id=str(r.get("id") or next(iter(r.values()))), title="", names=str(r[target] or "").upper(), text=" ; ".join(f"{k}={v}" for k, v in r.items() if v), ra=number(r[ra])/scale if number(r[ra]) is not None else None, dec=number(r[dec])/scale if number(r[dec]) is not None else None,
                    what="OBSERVED", instrument=str(r.get(instrument) or instrument), target=r[target], day=str(r[day])[:10], url="https://"+urllib.parse.urlsplit(base).hostname) for r in rows]
        return dict(rows=out, total=len(rows)+(len(rows) >= ask.get("larger", most)))
    return dict(id=id, name=name, archive=archive, kind="live", ask=ask, read=read, control=control, known=known, near=20., by_place=True, **more)


SURVEYS = dict(zip("J/MNRAS/506/150/stars J/other/PASA/42.51/allstar III/286/catalog III/283/ravedr6 V/164/dr5 V/156/dr7lrs B/sb9/main I/357/tbosb1 B/wds/wds J/MNRAS/506/2269/catalog J/ApJS/258/16/tess-ebs J/AJ/151/68/catalog B/vsx/vsx B/gcvs/gcvs_cat".split(),
                   ("spectrum of GALAH DR3", "spectrum of GALAH DR4", "spectrum of APOGEE DR17", "spectrum of RAVE DR6", "spectrum of LAMOST DR5", "spectrum of LAMOST DR7", "spectroscopic binary in SB9", "spectroscopic binary in Gaia DR3", "double star in the WDS", "wide binary of El-Badry et al. (2021)", "eclipsing binary of Prsa et al. (2022)", "eclipsing binary in the Kepler catalogue", "variable star in VSX", "variable star in the GCVS")))


def ask_surveys(who):
    """One question to large surveys at once. A catalogue that VizieR no longer has would be left out without a word, so the question names them all."""
    wide = 3+min(20, math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*.016)
    return [dict(question(VIZIER+"-source="+",".join(SURVEYS)+"&-c={c}&-c.rs={r}&-out.max=5&-out.add=_r", c="{:.6f}{:+.6f}".format(*moved(who, 2000)), r=round(wide, 1)), tables=list(SURVEYS))]


def ask_subject(word):
    """All of VizieR at one place takes longer than its server works on one question, and then the answer ends in the middle. One subject at a time is answered in full, because the server looks at its maps of the sky first."""
    def ask(who):
        need(who.get("ra") is not None, "the place of the star is not known")
        wide = 3+min(7, math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*.016)
        return [dict(question(VIZIER+"-kw={k}&-c={c}&-c.rs={r}&-out.max=2", k=word, c="{:.6f}{:+.6f}".format(*moved(who, 2000)), r=round(wide, 1)), timeout=55, tries=2, brief=True)]
    return ask


def surveys_say(d, row):
    what = SURVEYS.get(row["id"], row["id"])
    kind = d.get("Type") or d.get("VarType")
    return ("OBSERVED" if what.startswith("spectrum") else "MENTION"), what+(f", type {kind}" if kind else "")


def read_vizier(body, ask):
    """Every catalogue of VizieR that has a row at the place of the star. The names of the tables say what it was observed for."""
    text = body.decode(errors="replace")
    need("#INFO" in text and "VizieR" in text[:400], "no answer of VizieR")
    sent, looked = len(re.findall(r"(?m)^#RESOURCE=", text)), re.search(r"CatalogsExamined=(\d+)", text)
    cut = any(b in text for b in BAD[:2]) or looked and int(looked[1]) > sent    # it names every catalogue that it looked into, also those without a row
    rows, title = [], {}
    for block in re.split(r"(?m)^#RESOURCE=", text)[1:]:
        m = re.search(r"(?m)^#Name: (\S+)\n#Title: (.*)", block)
        if m:
            title[m[1]] = m[2]
    for name, d in vizier_rows(text):
        seen = SURVEYS.get(name, "") if ask.get("tables") else ""
        paper = paper_of(name) if name.startswith("J/") and not ask.get("tables") else None
        if paper:
            about = re.search(rf"(?m)^#Name: {re.escape(name)}\n#Title: [* ]*(.*)", text)
            rows.append(paper_row(dict(id=name, text=" ; ".join(f"{h}={c}" for h, c in d.items() if c), mine=True), paper, d, about[1].strip() if about else ""))
            continue
        rows.append(dict(**(dict(instrument=seen.removeprefix("spectrum of ")) if seen.startswith("spectrum") else {}), id=name, title=title.get(name.rsplit("/", 1)[0]) or title.get(name) or seen or "", text=" ; ".join(f"{h}={c}" for h, c in d.items() if c), mine=True, data=d, url="https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source="+urllib.parse.quote(name)))
    return dict(works(rows, len(rows)+bool(cut)), cut=bool(cut), why=f"VizieR broke its answer off after {sent} of {looked[1] if looked else 'its'} catalogues")


SPECTROGRAPHS = re.compile(r"(?i)galah|apogee|lamost|\brave\b|gaia-eso|spectrosc|radial veloc|\bRVs?\b|harps|hires|sdss|segue|\bSB9\b|spectroscopic binar|speckle|adaptive optics")
PLANETARY = re.compile(r"(?i)planet|\bTESS\b.*(?:candidate|object)|\bTOIs?\b|\bKOIs?\b|transit|eclipsing|kepler obj|false.positive")


def vizier_says(row):
    t = f"{row['title']}"
    if row.get("row_kind"):
        return published_says(row.get("data") or {}, row)
    if row["id"].startswith(("I/", "II/")):
        return "MENTION", f"{row['id']}: a survey of the whole sky"
    if re.search(r"(?i)input catalog|EPIC\) cat|yields", t):
        return "MENTION", ""
    return ("MENTION" if PLANETARY.search(t) else "OBSERVED" if SPECTROGRAPHS.search(t) else "MENTION"), f"{row['id']}: {t}"


GALAH = star("TIC 347940884", "EPIC 249865296", ra=234.5423454, dec=-17.0637715)
YY_GEM = star("YY Gem", ra=113.6545, dec=31.8695, pmra=-201., pmdec=-97.)
SUBJECTS = (("Exoplanets", "planets", GALAH, "J/ApJS/247/28"), ("Velocities", "velocities", GALAH, "J/MNRAS/508/4202"), ("Spectroscopy", "spectra", GALAH, "J/ApJS/264/41"), ("Abundances", "abundances", GALAH, "J/MNRAS/506/150"), ("Rotational_Velocities", "rotation", KEPLER10, "J/AJ/154/107"),
            ("Multiple_Stars", "multiple stars", YY_GEM, "J/A+A/593/A38"), ("Binaries:eclipsing", "eclipsing binaries", GALAH, "J/AJ/156/241"), ("Binaries:spectroscopic", "spectroscopic binaries", YY_GEM, "B/sb9/main"), ("Stars:variable", "variable stars", GALAH, "J/AJ/156/241"), ("Stars:late-type", "cool stars", TOI700, "J/MNRAS/520/5283"),
            ("Masses", "masses", GALAH, "J/ApJS/247/28"), ("Diameters", "diameters", GALAH, "J/ApJS/264/41"))    # subject at VizieR, in words, a star with an entry there, and that entry
OR = '"{}"'
HD219134 = star("HD 219134", "HIP 114622", ra=348.3207, dec=57.1684, pmra=2075., pmdec=295.)
L9859 = star("L 98-59", "TOI-175", "TIC 307210830", ra=124.5318, dec=-68.3130, pmra=95., pmdec=-340.)
AUMIC = star("AU Mic", "HD 197481", "TOI-540", ra=311.2897, dec=-31.3409, pmra=281., pmdec=-361.)
EDWARDS = star("TIC 188725145")
W = lambda id, name, archive, form, read, control, known, each=OR, join=" OR ", most=12, **more: dict(id=id, name=name, archive=archive, kind="live", read=read, control=control, known=known, ask=lambda who, **v: [question(form, names=spelled(who, most), each=each, join=join)], **more)
SIMBAD_HOSTS = ("simbad.idia.ac.za", "simbad.cds.unistra.fr", "simbad.cfa.harvard.edu")    # three distinct sites listed on cds.unistra.fr (simbad.u-strasbg.fr is the same IP as simbad.cds.unistra.fr; simbad.harvard.edu is the same IP as simbad.cfa.harvard.edu)
SIMBADS = [f"https://{h}/simbad/sim-tap/sync" for h in SIMBAD_HOSTS]
SIMBAD_ASYNC = [f"https://{h}/simbad/sim-tap/async" for h in SIMBAD_HOSTS]
TAP_VO = "?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY={q}"
SIMBAD_TOP = 5000    # high enough for bright stars like HD 219134 while still flagging truncation
SIMBAD_POOL_DAYS = 14


def simbad_pool_meta(home=None):
    """Metadata of a fresh, control-verified bulk SIMBAD snapshot built by tools/simbad_ahead, or None."""
    folder = Path(home or HOME)/"simbad_pool"
    mp, dbp = folder/"meta.json", folder/"index.sqlite"
    if not (mp.is_file() and dbp.is_file()):
        return None
    try:
        meta = json.loads(mp.read_text())
        if not meta.get("control_ok") or not meta.get("at"):
            return None
        age = (time.time() - stamp(meta["at"])) / 86400.
        return meta if age <= SIMBAD_POOL_DAYS else None
    except (ValueError, KeyError, OSError):
        return None


def simbad_pool_key(names, home=None):
    """(star_key, meta) in the bulk SIMBAD snapshot if any of `names` is indexed there, else (None, None)."""
    meta = simbad_pool_meta(home)
    if not meta or not names:
        return None, None
    path = Path(home or HOME)/"simbad_pool/index.sqlite"
    cands = list(dict.fromkeys(x for x in names if x))
    if not cands:
        return None, None
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        marks = ",".join("?"*len(cands))
        row = db.execute(f"SELECT star_key FROM star WHERE star_key IN ({marks}) LIMIT 1", cands).fetchone()
        if not row:
            row = db.execute(f"SELECT star_key FROM alias WHERE name IN ({marks}) LIMIT 1", cands).fetchone()
        return (row[0], meta) if row else (None, None)
    finally:
        db.close()


def kept_simbad_names(names, home=None):
    """Names & coordinates of a star from the bulk SIMBAD snapshot, matching sesame()'s dict shape, or None if not in snapshot."""
    key, meta = simbad_pool_key(names, home)
    if not key:
        return None
    path = Path(home or HOME)/"simbad_pool/index.sqlite"
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        s = db.execute("SELECT main_id, ra, dec, pmra, pmdec, otype, nrefs, found, (SELECT COUNT(*) FROM ref r WHERE r.star_key=star.star_key) FROM star WHERE star_key=?", (key,)).fetchone()
        if not s:
            return None
        if not s[7]:
            return dict(error=None, names=[], pooled=True, refs=int(s[8] or 0))
        aliases = [r[0] for r in db.execute("SELECT name FROM alias WHERE star_key=?", (key,))]
        return dict(error=None, by=f"SIMBAD bulk snapshot of {meta['at'][:10]} ({meta.get('host', 'TAP')})", address=meta.get("url") or SIMBADS[0],
                    main=s[0] or "", names=aliases, type=s[5], papers=int(s[6] or 0), ra=s[1], dec=s[2], pmra=s[3], pmdec=s[4], year=2000, pooled=True, refs=int(s[8] or 0))
    finally:
        db.close()


def kept_simbad_refs(star_key, ask, home=None):
    """SIMBAD references of one star from the bulk snapshot, as (done, body)."""
    meta = simbad_pool_meta(home)
    if not meta:
        return dict(url=ask["url"], form=ask["form"], names=ask.get("names", []), at=now(), looked=now(), status=None, tries=1, error="simbad_pool snapshot is missing or stale"), None
    path = Path(home or HOME)/"simbad_pool/index.sqlite"
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = db.execute("SELECT bibcode, title, year, doi FROM ref WHERE star_key=? ORDER BY bibcode", (star_key,)).fetchall()
    finally:
        db.close()
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["bibcode", "title", "year", "doi"])
    w.writerows(rows)
    body = buf.getvalue().encode("utf-8")
    done = dict(url=meta.get("url") or ask["url"], form=ask["form"], names=ask.get("names", []), at=meta["at"], as_of=meta["at"], looked=now(), status=200, tries=1, error=None, bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), said=f"from simbad_pool snapshot of {meta['at'][:10]} ({meta.get('host', 'TAP')})")
    return done, body


def ask_simbad(who):
    """SIMBAD knows a name only in its own spelling, so its main name goes first and those written the same everywhere follow.
    Uses a fresh bulk snapshot on disk when the star is in it; otherwise asks TAP sync then TAP async across the three distinct mirrors, including child planets via h_link."""
    known = [n for n in [who.get("simbad")] if n]+[n for n in who["names"] if n.split()[0] in ("TIC", "EPIC", "KIC", "2MASS", "HIP", "TYC", "Gaia")]
    if who.get("simbad_mode") != "live":
        key, meta = simbad_pool_key([*known, *who["names"]])
        if key:
            return [dict(url=meta.get("url") or SIMBADS[0], how="simbad_pool", form="simbad pool", names=known, star_key=key, top=None)]
    # A planet has an entry of its own there, and with it the papers that tried to validate it: EPIC 247164043.01 led to a table where the star itself did not (TOI-4611).
    known += [f"{n}.{k:02d}" for n in who["names"] if n.split()[0] in ("TIC", "EPIC", "KIC") or re.match(r"(TOI|KOI)-", n) for k in range(1, 7)]+[f"{n} {x}" for n in who["names"] if n.split()[0] in ("HD", "HIP") or n.startswith("TOI-") for x in "bcdef"]
    known += [re.sub(r"^HD (\d+)", lambda m: "HD "+m[1].rjust(6), n) for n in who["names"] if n.startswith("HD ")]    # SIMBAD fills up the numbers of HD with blanks
    uniq = list(dict.fromkeys(known))
    names = ", ".join("'"+n.replace("'", "''")+"'" for n in uniq)
    sql = f"SELECT DISTINCT TOP {SIMBAD_TOP} r.bibcode, r.title, r.\"year\", r.doi FROM ident AS i LEFT JOIN h_link AS l ON l.parent=i.oidref JOIN has_ref AS h ON (h.oidref=i.oidref OR h.oidref=l.child) JOIN ref AS r ON r.oidbib=h.oidbibref WHERE i.id IN ({names})"
    q = question("{host}"+TAP_VO, host="", q=sql)
    async_data = "REQUEST=doQuery&LANG=ADQL&FORMAT=votable&PHASE=RUN&QUERY="+urllib.parse.quote(sql, safe="")
    script_lines = ["output console=off", "output script=off", 'format object "OBJ|%MAIN_ID|%COO(d;A)|%COO(d;D)|%PM(A)|%PM(D)|%OTYPE|%IDLIST(;)|%BIBCODELIST(1850-2099)|END"', *(f"query id {n}" for n in uniq[:20])]
    fallback_script = dict(url=SIMBAD_SCRIPT, data=urllib.parse.urlencode({"script": "\n".join(script_lines)+"\n"}), how="post", timeout=45, tries=2, fragile=False, sim_script="biblist")
    fallbacks = [dict(url=x+q["url"]) for x in SIMBADS[1:]]+[dict(url=x, how="job", data=async_data, timeout=90) for x in SIMBAD_ASYNC]+[fallback_script]
    return [dict(q, url=SIMBADS[0]+q["url"], timeout=30, tries=1, fragile=True, top=SIMBAD_TOP, **{"or": fallbacks})] if known else []


SURVEY_PREFIXES = ("2MASS ", "TYC ", "Gaia ")


def code_names(who, most=3):
    """Names to ask GitHub code search: drop 2MASS/TYC/Gaia survey IDs (0 unique to_read or claim hits across 498 audited stars, ~46% of live bulk queries)."""
    picked = [n for n in spelled(who, 12) if not n.startswith(SURVEY_PREFIXES)][:most]
    return picked or spelled(who, 1)


def discover_github_repos(net, limit=30):
    """One GitHub repository search (30 req/min authenticated) to surface active exoplanet candidate repos for local watching."""
    url = "https://api.github.com/search/repositories?q={q}&sort=updated&per_page={n}"
    ask = dict(question(url, q="(TESS OR TOI OR CTOI) exoplanet candidates", n=int(limit)), unsaved=True, timeout=30, tries=2)
    done, body = net.bring(ask, "gh_repos")
    if body is None:
        return [], done.get("error")
    d = js(body)
    out = [dict(full_name=x["full_name"], updated_at=x.get("updated_at", "")[:10], size_kb=x.get("size", 0),
                url=x.get("html_url", ""), description=(x.get("description") or "")[:160])
           for x in d.get("items") or [] if not x.get("archived") and not x.get("fork")]
    return out, None


def kept_arxiv_oai(who, ask, folder=None):
    """Search the local arXiv OAI-PMH astro-ph SQLite+FTS5 harvest for one star -> (done, body_bytes)."""
    import arxiv_oai
    meta = arxiv_oai.meta_if_fresh(folder)
    if not meta:
        return dict(url=ask["url"], form=ask["form"], names=ask.get("names", []), at=now(), looked=now(), status=None, tries=1, error="arXiv OAI harvest is missing or stale"), None
    db_path = arxiv_oai.store_dir(folder) / "index.sqlite"
    t0 = time.monotonic()
    rows = arxiv_oai.query_rows(db_path, who)
    elapsed = round(time.monotonic() - t0, 3)
    payload = dict(source="arxiv_oai", set=meta["set"], url=meta["url"], as_of=meta["at"],
                   max_datestamp=meta.get("max_datestamp") or "", papers=meta["active_papers"],
                   total=len(rows), rows=rows)
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    done = dict(
        url=meta["url"], form=ask["form"], names=ask.get("names", []),
        at=meta["at"], as_of=meta["at"], looked=now(), status=200, tries=1, error=None,
        seconds=elapsed, bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
        papers=meta["active_papers"], reaches=meta.get("max_datestamp") or "",
        answered_by=ask.get("answered_by") or f"arXiv OAI-PMH {meta['set']} ({meta['active_papers']:,} papers, up to {meta.get('max_datestamp', '')})",
        said=f"from arXiv OAI-PMH {meta['set']} harvest of {meta['at'][:10]} ({meta['active_papers']:,} papers, up to {meta.get('max_datestamp', '')})",
    )
    return done, body


def ask_arxiv(who):
    """Use the local arXiv OAI-PMH astro-ph SQLite+FTS5 harvest when fresh; otherwise fall back to export.arxiv.org."""
    if who.get("arxiv_mode") != "live":
        import arxiv_oai
        meta = arxiv_oai.meta_if_fresh()
        if meta:
            return [dict(
                url=meta["url"], how="arxiv_oai", form="arxiv_oai", names=spelled(who, 12),
                answered_by=f"arXiv OAI-PMH {meta['set']} ({meta['active_papers']:,} papers, up to {meta.get('max_datestamp', '')})",
                reaches=meta.get("max_datestamp") or "", papers=meta["active_papers"], as_of=meta["at"],
            )]
    return [question("https://export.arxiv.org/api/query?max_results=100&search_query={names}", names=spelled(who, 12), each='all:"{}"')]


def one_each(form, most=3, **more):
    """A service that knows no OR gets one question for each name."""
    return lambda who: [question(form, names=[n], each=OR, **more) for n in spelled(who, most)]


def by_tic(form):
    return lambda who: [question(form, id=n.split()[1]) for n in who["names"] if n.startswith("TIC ")][:1]


ESO_ASYNC = "https://archive.eso.org/tap_obs/async"
ESO_SQL = "SELECT TOP 2000 dp_id, instrument, object, ra, dec, dp_tech, prog_id, exp_start, telescope FROM dbo.raw WHERE {where} AND dp_cat='SCIENCE'"
ESO_MIRRORS = (("vizier.cfa.harvard.edu", "VizieR Harvard B/eso/eso_arc (vizier.cfa.harvard.edu)"),
               ("vizier.idia.ac.za", "VizieR IDIA B/eso/eso_arc (vizier.idia.ac.za)"))


def eso_reaches(net, won, body):
    """Newest observation day (YYYY-MM-DD) held by whichever ESO archive or VizieR mirror answered, bounded to the last 60 days."""
    host = urllib.parse.urlsplit(won["url"]).hostname or ""
    if host == "archive.eso.org":
        since = (datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=60)).isoformat()
        sql = f"SELECT TOP 1 exp_start FROM dbo.raw WHERE dp_cat='SCIENCE' AND exp_start >= '{since}' ORDER BY exp_start DESC"
        ask = dict(question(ESO_ASYNC, how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", q=sql), timeout=45, tries=1, unsaved=True)
        _, raw = net.bring(ask, "eso_reaches")
        m = re.search(r"(\d{4}-\d{2}-\d{2})", raw.decode(errors="replace")) if raw else None
        return m[1] if m else None
    if host not in {h for h, _ in ESO_MIRRORS}:
        return None
    pub = re.search(rb"publication_date=(\d{4}-\d{2}-\d{2})", (body or b"")[:4000])
    hi = datetime.date.fromisoformat(pub[1].decode()) if pub else datetime.datetime.now(datetime.timezone.utc).date()

    def has_day(d):
        url = f"https://{host}/viz-bin/asu-tsv?-source=B/eso/eso_arc&Obs=>={d.isoformat()}&-out.max=1&-out=Obs"
        _, raw = net.bring(dict(url=url, form="eso_reaches", how="get", tables=["B/eso/eso_arc"], no_copies=True, timeout=25, tries=1, unsaved=True), "eso_reaches")
        if not raw:
            return None
        lines = [l for l in raw.decode(errors="replace").splitlines() if l.strip() and not l.startswith("#")]
        rows = after_rule(lines)
        m = re.search(r"(\d{4}-\d{2}-\d{2})", rows[0]) if rows else None
        return m[1] if m else None

    empty_d = None
    for delta in (0, 1, 2, 3, 4, 7, 14, 30, 60):
        d = hi - datetime.timedelta(days=delta)
        got = has_day(d)
        if got:
            lo, best = d, got
            while empty_d and (empty_d - lo).days > 1:
                mid = lo + datetime.timedelta(days=(empty_d - lo).days // 2)
                g = has_day(mid)
                if g:
                    lo, best = mid, g
                else:
                    empty_d = mid
            return best
        empty_d = d
    return None


def eso_source():
    """ESO raw science archive (dbo.raw): one plain ra/dec box query (two RA ranges in one SQL when crossing 0/360, avoiding POINT/CONTAINS error 24201) via tap_obs/async, then VizieR Harvard B/eso/eso_arc, then IDIA. True spherical distance and dp_id deduplication are applied locally."""
    def ask(who):
        need(who.get("ra") is not None, "the place of the star is not known")
        ra_m, dec_m = moved(who, 2008)
        ra_m %= 360.
        r_arcsec = round(60 + math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0) * 20 / 1000, 1)
        r_deg = r_arcsec / 3600.
        d1, d2 = max(-90., dec_m - r_deg), min(90., dec_m + r_deg)
        if abs(dec_m) + r_deg >= 89.9:
            where = f"dec BETWEEN {d1:.7f} AND {d2:.7f}"
        else:
            dra = r_deg / math.cos(math.radians(dec_m))
            a, b = ra_m - dra, ra_m + dra
            if a < 0.:
                ra_clause = f"((ra BETWEEN {a + 360.:.7f} AND 360.0) OR (ra BETWEEN 0.0 AND {b:.7f}))"
            elif b > 360.:
                ra_clause = f"((ra BETWEEN {a:.7f} AND 360.0) OR (ra BETWEEN 0.0 AND {b - 360.:.7f}))"
            else:
                ra_clause = f"ra BETWEEN {a:.7f} AND {b:.7f}"
            where = f"{ra_clause} AND dec BETWEEN {d1:.7f} AND {d2:.7f}"
        primary = dict(question(ESO_ASYNC, how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}",
                                q=ESO_SQL.format(where=where)),
                       timeout=50, tries=1, brief=True, eso_cone=(ra_m, dec_m, r_arcsec),
                       answered_by="ESO (archive.eso.org/tap_obs/async)")
        c = f"{ra_m:.6f}{dec_m:+.6f}"
        fallbacks = [dict(question(f"https://{host}/viz-bin/asu-tsv?-source=B/eso/eso_arc&-c={{c}}&-c.rs={{r}}&-out.max=2000&-out=DataID,InstrID,Target,RAJ2000,DEJ2000,ObsTech,ProgID,Obs,TelID", c=c, r=r_arcsec),
                          how="get", data=None, tables=["B/eso/eso_arc"], no_copies=True, eso_cone=(ra_m, dec_m, r_arcsec), answered_by=label)
                     for host, label in ESO_MIRRORS]
        pinned = who.get("eso_host")
        if pinned == "archive.eso.org":
            return [primary]
        if pinned:
            one_fb = [fb for fb in fallbacks if urllib.parse.urlsplit(fb["url"]).hostname == pinned]
            if one_fb:
                return one_fb
        return [dict(primary, **{"or": fallbacks})]

    def read(body, ask):
        cone = ask.get("eso_cone")
        def keep(rows_in, raw_n):
            out, seen = [], set()
            for r in rows_in:
                rid = r.get("id") or ""
                if rid and rid in seen:
                    continue
                if cone and r.get("ra") is not None and r.get("dec") is not None:
                    if between(cone[0], cone[1], r["ra"], r["dec"]) > cone[2]:
                        continue
                if rid:
                    seen.add(rid)
                out.append(r)
            return dict(rows=out, total=len(out) + (raw_n >= 2000))

        if b"#INFO" in body[:4000]:
            text = body.decode(errors="replace")
            need("#Name: B/eso/eso_arc" in text, "no table B/eso/eso_arc in VizieR answer")
            host = urllib.parse.urlsplit(ask["url"]).hostname or "vizier.cfa.harvard.edu"
            rows = [d for name, d in vizier_rows(text) if name == "B/eso/eso_arc"]
            raw = [dict(id=d.get("DataID") or "", title="", names=str(d.get("Target") or "").upper(),
                        text=" ; ".join(f"{k}={v}" for k, v in d.items() if v),
                        ra=number(d.get("RAJ2000")), dec=number(d.get("DEJ2000")),
                        what="OBSERVED", instrument=str(d.get("InstrID") or ""), target=d.get("Target") or "",
                        day=str(d.get("Obs") or "")[:10],
                        url=f"https://{host}/viz-bin/VizieR?-source=B/eso/eso_arc") for d in rows]
            return keep(raw, len(rows))
        rows = table_of(body, "ra", "dec", "object", "exp_start")
        raw = [dict(id=str(r.get("dp_id") or next(iter(r.values()))), title="", names=str(r["object"] or "").upper(),
                    text=" ; ".join(f"{k}={v}" for k, v in r.items() if v),
                    ra=number(r["ra"]), dec=number(r["dec"]), what="OBSERVED",
                    instrument=str(r.get("instrument") or ""), target=r["object"],
                    day=str(r["exp_start"])[:10], url="https://archive.eso.org") for r in rows]
        return keep(raw, len(rows))

    return dict(id="eso", name="the archive of the European Southern Observatory", archive="ESO", kind="live",
                ask=ask, read=read, reaches=eso_reaches, control=L9859, known="L98-59", near=20., by_place=True, dec=(-90, 50), must=False)


DACE_API = "https://spectroscopy-webapp-pg.obsuksprd2.unige.ch/search/"
DACE_BAD_TARGETS = frozenset({"", "none", "solar_spectrum", "sun", "sky", "twilight", "daytime", "calib", "calibration", "test", "dark", "bias", "flat", "lamp", "thar", "fp"})


def _dace_columns(d):
    """Unpack DACE protobuf-JSON parameter columns into {name: list}."""
    cols = {}
    for p in d.get("parameters") or []:
        vals = next((p[k] for k in ("stringValues", "doubleValues", "floatValues", "intValues", "boolValues") if p.get(k) is not None), [])
        occ = p.get("occurrences")
        if occ is not None and len(occ) == len(vals):
            vals = [v for v, n in zip(vals, occ) for _ in range(int(n))]
        cols[p["variableName"]] = vals
    return cols


def dace_reaches(net, won, body):
    """Newest public science night (YYYY-MM-DD) in DACE spectroscopy, found by asking."""
    ask = dict(question(DACE_API+"?limit=1&filters={f}&sort={s}", how="json", f='{"dpr_catg":{"equal":["SCIENCE"]}}', s='{"date_night":"desc"}'), timeout=25, tries=1, unsaved=True)
    _, raw = net.bring(ask, "dace_reaches")
    if not raw:
        return None
    try:
        cols = _dace_columns(js(raw))
        nights = cols.get("date_night") or []
        return str(nights[0])[:10] if nights and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(nights[0])[:10]) else None
    except (ValueError, KeyError, TypeError):
        return None


def dace_source():
    """Anonymous public science spectroscopy search at DACE (University of Geneva, CC BY 4.0 for public ESO/Euler data). Drops CALIB, solar, and empty-target park frames."""
    def ask(who):
        need(who.get("ra") is not None, "the place of the star is not known")
        ra_m, dec_m = moved(who, 2008)
        ra_m %= 360.
        r_deg = round((60 + math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0) * 20 / 1000) / 3600, 6)
        flt = json.dumps({"pos": {"ra": round(ra_m, 6), "dec": round(dec_m, 6), "radius": r_deg}, "dpr_catg": {"equal": ["SCIENCE"]}}, separators=(",", ":"))
        return [dict(question(DACE_API+"?limit=2000&filters={f}", how="json", f=flt), brief=True,
                     answered_by="DACE (spectroscopy-webapp-pg.obsuksprd2.unige.ch)")]

    def read(body, ask):
        d = js(body)
        need(isinstance(d, dict), "no JSON object from DACE")
        if not d:
            return works([], 0)
        need(isinstance(d.get("parameters"), list), "no parameters in DACE answer")
        cols = _dace_columns(d)
        n = max((len(v) for v in cols.values()), default=0)
        get = lambda k, i: cols[k][i] if k in cols and i < len(cols[k]) else ""
        has_catg = "dpr_catg" in cols
        out = []
        for i in range(n):
            if has_catg and str(get("dpr_catg", i) or "").strip().upper() != "SCIENCE":
                continue
            dpr_type = str(get("dpr_type", i) or "").strip().upper()
            if dpr_type.startswith(("BIAS", "DARK", "FLAT", "LAMP", "WAVE", "CALIB")):
                continue
            t1, t2 = str(get("target_name", i) or "").strip(), str(get("target_catname", i) or "").strip()
            t1l, t2l = t1.lower(), t2.lower()
            if (t1l in DACE_BAD_TARGETS and t2l in DACE_BAD_TARGETS) or "solar" in t1l or "solar" in t2l:
                continue
            inst, day_ = str(get("instrument_name", i) or ""), str(get("date_night", i) or "")[:10]
            rid = str(get("file_rootname", i) or get("spectrum_id", i) or i)
            prog = str(get("program_code", i) or get("program_name", i) or "")
            out.append(dict(id=rid, title="", names=" ; ".join(x for x in (t1, t2) if x).upper(),
                            text=" ; ".join(f"{k}={v}" for k, v in (("file_rootname", rid), ("instrument_name", inst), ("target_name", t1), ("target_catname", t2), ("program_code", prog), ("date_night", day_)) if v),
                            ra=number(get("ra_deg", i)), dec=number(get("dec_deg", i)), what="OBSERVED",
                            instrument=inst, target=t1 or t2, day=day_, url="https://dace.unige.ch/radialVelocities/"))
        return dict(rows=out, total=len(out) + (n >= 2000))

    return dict(id="dace", name="the public spectroscopy archive of DACE (University of Geneva)", archive="DACE", kind="live",
                ask=ask, read=read, reaches=dace_reaches, control=L9859, known="L 98-59", near=20., by_place=True, must=False)


LIVE = [
    dict(id="exofop", name="the ExoFOP page of the star", archive="ExoFOP", kind="live", ask=by_tic("https://exofop.ipac.caltech.edu/tess/target.php?id={id}&json"), read=read_exofop, control=star("TIC 233056078"), known="TIC 233056078.01"),
    dict(id="exofop_notes", name="the observing notes of ExoFOP", archive="ExoFOP", kind="live", ask=by_tic("https://exofop.ipac.caltech.edu/tess/download_obsnotes.php?tid={id}"), read=read_notes, control=star("TIC 347940884"), known="No secondary sources were detected"),
    dict(id="simbad", name="the references of SIMBAD", archive="SIMBAD", kind="live", ask=ask_simbad, read=read_references, control=star("HD 219134", "HIP 114622"), known="2015A&A...584A..72M", must=False, lazy=True, pages=16, field=lambda who: "SIMBAD knows none of the names of this star" if who.get("simbad") is False else None),
    dict(id="openalex", name="the full-text search of OpenAlex", archive="OpenAlex", kind="live", ask=lambda who: [dict(question("https://api.openalex.org/works?per-page=100&select=id,doi,title,publication_year,locations,primary_topic,abstract_inverted_index&filter=fulltext.search:{names}", names=for_full_text(who)), fragile=True)],
         read=read_openalex, control=star("TOI-700", "TIC 150428135"), known="2001.00952", must=False),    # its free allowance is often used up. Only rows showing the star's name count as hits
    W("hal", "the full-text search of HAL", "HAL", "https://api.archives-ouvertes.fr/search/?wt=json&rows=100&fl=title_s,doiId_s,arxivId_s,producedDateY_i,uri_s,abstract_s&q=fulltext_t:({names})", read_hal, star("TOI-700", "TIC 150428135"), "2001.00952", loose=True, must=False),
    W("ntrs", "the full-text search of the NASA Technical Reports Server", "NASA Technical Reports Server", "https://ntrs.nasa.gov/api/citations/search?page.size=100&q={names}", read_ntrs, star("TOI-700", "TIC 150428135"), "Spitzer Confirms TOI-700 d", join="|", loose=True, must=False),
    dict(id="arxiv", name="the search of arXiv in titles and abstracts", archive="arXiv", kind="live", ask=ask_arxiv, read=read_arxiv, control=star("TOI-700", "TIC 150428135"), known="2001.00952"),
    W("zenodo", "the search of Zenodo", "Zenodo", "https://zenodo.org/api/records?size=25&all_versions=true&page=1&q={names}", read_zenodo, EDWARDS, "zenodo.24222273", pages=8),
    W("datacite", "DataCite", "DataCite", "https://api.datacite.org/dois?page[size]=100&query={names}", read_datacite, EDWARDS, "zenodo.24222273", must=False),
    W("europe", "Europe PMC", "Europe PMC", "https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=100&query={names}", read_europe, star("TOI-700"), "rs-5161135", must=False),
    W("scholar", "Semantic Scholar", "Semantic Scholar", "https://api.semanticscholar.org/graph/v1/paper/search/bulk?fields=title,abstract,year,externalIds&query={names}", read_scholar, star("TOI-700"), "2001.00952", join=" | ", must=False),
    dict(id="code", name="the code search of GitHub", archive="GitHub", kind="live", ask=lambda who: [question("https://api.github.com/search/code?per_page=100&q={names}", names=[n], each=OR, how="gh") for n in dict.fromkeys([*code_names(who), *spelled(who, 3)])], read=read_code, pages=None, control=star("TIC 7586789"), known="/skydex", must=True),
    eso_source(),
    dace_source(),
    *(spectra("koa_"+t, f"the Keck Observatory Archive ({t.upper()})", "Keck Observatory Archive", "https://koa.ipac.caltech.edu/TAP/sync", f"select koaid, targname, object, ra, dec, date_obs from koa_{t} where ra between {{0}} and {{1}} and dec between {{2}} and {{3}}", ("ra", "dec", "targname", t.upper(), "date_obs"), HD219134, known, most=10**9, dec=(-55, 90), group="Keck Observatory Archive", part=t.upper()) for t, known in (("hires", "HR 8832"), ("kpf", "KP.20221110"), ("nirspec", "HD219134"), ("nirc2", "hd219134"))),
    *(spectra("neid_"+t, f"the NEID archive ({n})", "NEID", "https://neid.ipac.caltech.edu/TAP/sync", f"select object, qobject, qrad, qdecd, obsdate, program, piname from {t} where qrad between {{0}} and {{1}} and qdecd between {{2}} and {{3}}", ("qrad", "qdecd", "qobject", "NEID", "obsdate"), HD219134, "2009481748875806976", most=10**9, dec=(-42, 90), group="NEID archive", part=n) for t, n in (("neidl0", "raw frames"), ("neidl2_all", "reduced spectra"))),
    spectra("tng", "the archive of the Telescopio Nazionale Galileo (HARPS-N)", "TNG", "http://archives.ia2.inaf.it/vo/tap/tng/async", "SELECT TOP 5000 INSTRUMENT, OBJECT, DATE_OBS, PROGRAM, RA_RAD, DEC_RAD FROM tng.TNG_TAP WHERE RA_RAD BETWEEN {0} AND {1} AND DEC_RAD BETWEEN {2} AND {3}", ("ra_rad", "dec_rad", "object", "instrument", "date_obs"), HD219134, "HARPN", how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", scale=math.pi/180, most=5000, dec=(-45, 90)),
    spectra("cadc", "the Canadian Astronomy Data Centre (spectra of CFHT, Gemini, HST and JWST)", "CADC", "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync", "SELECT TOP 2000 obs_id, obs_collection, instrument_name, target_name, s_ra, s_dec, t_min FROM ivoa.ObsCore WHERE 1=INTERSECTS(CIRCLE('ICRS', {0}, {1}, {2}), s_region) AND dataproduct_type='spectrum'", ("s_ra", "s_dec", "target_name", "instrument_name", "t_min"), AUMIC, "SPIRou"),
    dict(id="surveys", name="surveys and catalogues of double and variable stars at VizieR (GALAH, APOGEE, RAVE, LAMOST, SB9, WDS, VSX, GCVS and six more)", archive="VizieR", kind="live", ask=ask_surveys, read=read_vizier, says=surveys_say, by_place=True, control=star("EPIC 249865296", ra=234.542399, dec=-17.063728), known="J/MNRAS/506/150/stars"),
    dict(id="around", name="variable stars and pairs of stars around it whose light can reach it, compared by period (VSX, Gaia DR3, ZTF, Prsa, Kostov and Kirk)", archive="VizieR", kind="live", ask=ask_around, read=read_around, control=dict(star("TIC 372922994", ra=293.186612, dec=23.716003, pmra=8.5, pmdec=-.5, tmag=9.64), periods=[6.79897], unsure=[1e-4], depths=[620.]),
         known="Gaia DR3 2019575437472375552", field=lambda who: None if who.get("periods") else "no period is known for the signal, and without one nothing can be compared"),
    *(dict(id="vizier_"+re.sub(r"\W", "_", word.lower()), name=f"the catalogues of VizieR about {about} at the place of the star", archive="VizieR", kind="live", ask=ask_subject(word), read=read_vizier, control=control, known=known, must=False, lazy=True, slow=True, by_place=True, group="catalogues of VizieR with a row at this place, by subject", part=about) for word, about, control, known in SUBJECTS),
    dict(id="gemini", name="the Gemini Observatory Archive", archive="Gemini", kind="live", ask=lambda who: [question("https://archive.gemini.edu/jsonsummary/canonical/ra={0}-{1}/dec={2}-{3}".replace("{0}", "{a}").replace("{1}", "{b}").replace("{2}", "{c}").replace("{3}", "{d}"), a=round(x[0], 4), b=round(x[1], 4), c=round(x[2], 4), d=round(x[3], 4)) for x in boxes(who, 60)],
         read=lambda body, ask: works([dict(id=x["name"], names=str(x["object"]).upper(), text=str(x["object"]), ra=x["ra"], dec=x["dec"], what="OBSERVED", instrument=x["instrument"], day=str(x["ut_datetime"])[:10], url="https://archive.gemini.edu/") for x in js(body)], len(js(body))), control=HD219134, known="HD219134", must=False, near=20.),
]


# ---- who the star is
class Unsure(ValueError):
    """The sources do not agree on which star this is, or too few of them know it. A search under a wrong name is worse than none."""


SURE = "HD 219134"    # a bright star with planets that SIMBAD has had for decades


SESAMES = tuple("https://"+host+prefix+archives.routes.SESAME+"?{n}"
                for host, prefix in archives.routes.ACCEPTED['sesame'].items())


class ResolverControl:
    """One lot of identities. Only coalesce controls for overlapping requests."""
    def __init__(self):
        self.lock = threading.Lock()
        self.last = {}

    def check(self, net, ask, site, since):
        with self.lock:
            kept = self.last.get(site)
            if kept and kept[0] >= since:
                _, done, body = kept
                return saved_identity(net, dict(done, kept_since=done["at"]), body, "who_sesame")
            done, body = net.bring(ask, "who_sesame")
            if (body and done.get("at") and done.get("status") == 200 and not done.get("error")
                    and not done.get("kept_since") and done.get("sha256") == hashlib.sha256(body).hexdigest()
                    and done.get("url", "").partition("?")[0] == site
                    and b"<jradeg>" in body and b"</Sesame>" in body):
                self.last[site] = time.monotonic(), done, body
            return done, body


def saved_identity(net, done, body, tag):
    """Keep the original address and time, and a copy of the bytes in this record."""
    done = net.saved(dict(done), body, tag)
    if hasattr(net, "asked"):
        with net.lock:
            net.asked.append({a: b for a, b in done.items() if b not in (None, [], "") and a != "form"})
    return done, body


def sesame_known(net, name):
    """The answer of the resolver, where "nothing found" counts only if it finds a star that is there for certain. With SIMBAD out of reach it says "nothing found" to every name, and the record of TOI-173, which is HD 14603,
    said that SIMBAD does not know the star."""
    pooled = kept_simbad_names([name])
    if pooled is not None:
        return pooled
    started = time.monotonic()
    got = sesame(net, name)
    if got.get("error") or got.get("ra") is not None or name == SURE:
        return got
    if not hasattr(net, "resolver_works"):
        net.resolver_works = sesame(net, SURE, since=started).get("ra") is not None
    return got if net.resolver_works else dict(error=f"the resolver of names does not even find {SURE}, so it cannot ask SIMBAD")


def simbad_script_star(net, query_line):
    """Query simbad.cfa.harvard.edu/simbad/sim-script for one star's main ID, aliases, place, proper motion and bibcode count."""
    script = f'output console=off\noutput script=off\nformat object "OBJ|%MAIN_ID|%COO(d;A)|%COO(d;D)|%PM(A)|%PM(D)|%OTYPE|%IDLIST(;)|%BIBCODELIST(1850-2099)|END"\n{query_line}\n'
    done, body = net.bring(dict(url=SIMBAD_SCRIPT, data=urllib.parse.urlencode({"script": script}), form="simbad sim-script star", how="post", names=[], timeout=35, tries=2), "who_simbad_script")
    if body is None:
        return dict(error=done["error"] or "no answer of SIMBAD sim-script")
    text = body.decode("utf-8", errors="replace")
    if "::data::" not in text:
        return dict(error="no answer of SIMBAD sim-script")
    objs = simbad_script_objects(text)
    if not objs:
        return dict(error=None, names=[])
    o = objs[0]
    if o["ra"] is None or o["dec"] is None:
        return dict(error="SIMBAD sim-script gave no coordinates")
    return dict(error=None, by="Simbad (sim-script)", address=SIMBAD_SCRIPT, main=o["main"], names=o["names"], type=o["type"], papers=len(o["bibs"]), ra=o["ra"], dec=o["dec"], pmra=o["pmra"], pmdec=o["pmdec"], year=2000)


def sesame(net, name, since=None):
    """The names that SIMBAD gives a star, from the name resolver of the CDS, falling back to simbad.cfa.harvard.edu/simbad/sim-script when all Sesame mirrors refuse."""
    # Net ranks all three Sesame sites for this query.
    ask = dict(question(SESAMES[0], n=name), timeout=15, tries=1, fragile=True)
    control = getattr(net, "resolver_control", None)
    if since is not None and control and getattr(net, "resolver_site", None):
        done, body = control.check(net, ask, net.resolver_site, since)
    else:
        done, body = net.bring(ask, "who_sesame")
        if control:
            net.resolver_site = done.get("url", "").partition("?")[0]
    err = None
    if body is None:
        err = done["error"]
    else:
        text = body.decode(errors="replace")
        if "<Sesame" not in text or "</Sesame>" not in text:
            err = "no answer of the resolver"
        else:
            m = re.search(r'<Resolver name="([^"]*)"', text)
            if m and "<jradeg>" in text:
                get = lambda tag: (re.search(rf"<{tag}>([^<]*)</{tag}>", text) or [None, None])[1]
                return dict(error=None, by=m[1], address=done.get("came_from") or done["url"], main=html.unescape(get("oname") or "").strip(), names=[" ".join(html.unescape(x).split()) for x in re.findall(r"<alias>([^<]*)</alias>", text)], type=get("otype"), papers=int(get("nrefs") or 0),
                            ra=number(get("jradeg")), dec=number(get("jdedeg")), pmra=number(get("pmRA")), pmdec=number(get("pmDE")), year=2000)
            if "Nothing found" in text:
                return dict(error=None, names=[])
            err = "the resolver could not ask SIMBAD"
    fb = simbad_script_star(net, f"query id {name}")
    if not fb.get("error"):
        return fb
    return dict(error=err or fb["error"])


def kept_row(k, v, home=HOME):
    """A row of the TESS Input Catalog that tools/tic_ahead has brought, as the archive would answer: (what happened, body), or None."""
    p = Path(home)/"tic_rows"/f"{k}_{v}.json"
    if not p.is_file():
        return None
    d = json.loads(p.read_text())
    body = json.dumps(dict(status="COMPLETE", data=[d["row"]])).encode()
    return dict(d["done"], bytes=len(body), sha256=hashlib.sha256(body).hexdigest()), body


def keep_row(k, v, row, done, many, home=HOME):
    p = Path(home)/"tic_rows"/f"{k}_{v}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    part = p.with_suffix(f".{threading.get_ident()}")
    part.write_text(json.dumps(dict(row=row, done=dict(url=done["url"], form=done.get("form", ""), names=[], at=done.get("at"), status=200, tries=done.get("tries"), seconds=done.get("seconds"), error=None, said=f"asked by place, together with {many-1} other stars (tools/tic_ahead)"))))
    part.replace(p)


def input_catalogue(net, *, include_flagged=False, allow_empty=False, **by):
    """The TESS Input Catalog at MAST, by its own number or that of another catalogue."""
    (k, v), = by.items()
    got = kept_row(k, v) or getattr(net, "lot_rows", {}).get((k, str(v)))
    if got:
        done, body = saved_identity(net, *got, "who_tic")
    else:
        ask = json.dumps(dict(service="Mast.Catalogs.Filtered.Tic", format="json", pagesize=20, page=1, params=dict(columns="*", filters=[dict(paramName=k, values=[str(v)])])))
        done, body = net.bring(question("https://mast.stsci.edu/api/v0/invoke?request={q}", q=ask), "who_tic")
    if body is None:
        return None, (done or {}).get("error") or "no answer of the catalogue"
    d = js(body)
    if d.get("status") != "COMPLETE" or not isinstance(d.get("data"), list):
        return None, "no answer of the catalogue"
    if allow_empty and not d["data"]:
        return None, None  # only a complete, unfiltered zero
    rows = [r for r in d["data"] if include_flagged or str(r.get("disposition") or "") not in ("DUPLICATE", "ARTIFACT")]
    return (rows[0] if len(rows) == 1 else None), None if len(rows) == 1 else f"{len(rows)} stars have {k} {v}"


# Native coordinate epoch when TIC v8 coordinates were not moved to J2000.0; Posflag definitions in Stassun et al. (2019, AJ 158, 138, Appendix B).
TIC_EPOCH = {"gaia2": 2015.5, "tmgaia2": 2015.5, "tmmgaia": 2015.5, "tmgaia": 2015.5, "hip": 1991.25, "tycho2": 1991.25}
GAIA_RES = .7    # arcsec: Gaia close-pair completeness drops rapidly below ~0.7" (Fabricius et al. 2021, A&A 649, A5)


def _tic_epoch(row):
    unmoved = not row or row.get("pmRA") is None or row.get("pmDEC") is None or (row.get("RA_orig") is not None and row.get("ra") == row.get("RA_orig") and (row.get("Dec_orig") is None or row.get("dec") == row.get("Dec_orig")))
    return TIC_EPOCH.get((row or {}).get("POSflag"), 2000.) if unmoved else 2000.


def pick_neighbourhood(rows, dst):
    """Pick the single carried Gaia ID from ESA's neighbourhood table (Torra et al. 2021, A&A 649, A10; ESA Gaia DR3/DR4 Archive dr2_neighbourhood / dr3_neighbourhood):
    reject rows with probable_match false or empty (DR4), prefer rows after ESA's proper_motion_propagation, and take the smallest angular_distance; every other row is ignored."""
    good = [r for r in rows if r.get(dst) and number(r.get("angular_distance")) is not None and ("probable_match" not in r or str(r["probable_match"]).strip().lower() in ("true", "t", "1"))]
    if not good:
        return None
    prop = [r for r in good if str(r.get("proper_motion_propagation") or "").lower() in ("true", "t", "1")]
    return str(min(prop or good, key=lambda r: number(r["angular_distance"]))[dst])


def _match_gaia(ref, rows, year, *, known_id=None, carried_id=None):
    """Match one Gaia source: (i) published ID decides alone (known_id, else carried_id from ESA's neighbourhood table; if missing, None = not in this release);
    (ii) only without any ID, the nearest source after carrying each source with its own PM to ref's epoch (RUWE never widens an error);
    (iii) apart from the choice and never changing it, a second source within GAIA_RES gives a close-pair note."""
    by_id = {str(r.get("source_id") or ""): r for r in rows if r.get("source_id")}
    if known_id or carried_id:
        chosen = by_id.get(str(known_id)) if known_id and str(known_id) in by_id else by_id.get(str(carried_id)) if carried_id else None
    else:
        y0, best, has_ref_pm = ref.get("year", 2000.), [], ref.get("pmra") is not None and ref.get("pmdec") is not None
        for r in rows:
            ra, dec = number(r.get("ra")), number(r.get("dec"))
            if ra is None or dec is None:
                continue
            pmr, pmd = number(r.get("pmra")), number(r.get("pmdec"))
            seps = ([between(ref["ra"], ref["dec"], *moved(dict(ra=ra, dec=dec, pmra=pmr, pmdec=pmd, year=year), y0))] if (pmr is not None and pmd is not None) else []) + ([between(*moved(ref, year), ra, dec)] if has_ref_pm or pmr is None or pmd is None else [])
            if (sep := min(seps)) < AGREE:
                best.append((sep, r))
        chosen = min(best, key=lambda t: t[0])[1] if best else None
    if not chosen:
        return None, ""
    cra, cdec = float(chosen["ra"]), float(chosen["dec"])
    close = [str(r["source_id"]) for r in rows if str(r.get("source_id")) != str(chosen["source_id"]) and number(r.get("ra")) is not None and number(r.get("dec")) is not None and between(cra, cdec, float(r["ra"]), float(r["dec"])) <= GAIA_RES]
    return chosen, f"close pair ({chosen['source_id']}, {', '.join(close)})" if close else ""


NAME_TABLES = ("I/239/hip_main", "I/259/tyc2", "IV/25/tyc2_hd", "V/133/kic", "IV/34/epic", "I/355/gaiadr3")
FIELD = 15.    # degrees. Measured on the lists of the NASA Exoplanet Archive (1 January 2027): the farthest of 9,564 KOIs is 7.95 degrees from the middle of Kepler's field, the farthest of 4,086 rows of K2 is 8.94 degrees from the ecliptic. A wider limit only costs a question


def light_tables(who, row):
    """The catalogues that can still give a number under which light of this star is filed: KIC for Kepler, EPIC for K2. Elsewhere in the sky neither saw it."""
    ra, dec, tilt = math.radians(who["ra"]), math.radians(who["dec"]), math.radians(23.4393)
    latitude = math.degrees(math.asin(math.sin(dec)*math.cos(tilt)-math.cos(dec)*math.sin(tilt)*math.sin(ra)))
    return [t for t, near in (("V/133/kic", not (row or {}).get("KIC") and between(who["ra"], who["dec"], 290.667, 44.5) < FIELD*3600), ("IV/34/epic", abs(latitude) < FIELD)) if near]


def names_at(net, who, tables=NAME_TABLES):
    """Names from catalogues at VizieR at the place of the star. At most one unambiguous positional match per table."""
    if not tables:
        return [], None
    c = "{:.6f}{:+.6f}".format(*moved(who, 2000))
    done, body = net.bring(dict(question(VIZIER+f"-source={','.join(tables)}&-c={{c}}&-c.rs={{r}}&-out.max=5&-out.all&-out.add=_RAJ,_DEJ", c=c, r=round(4+min(20, math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*.016), 1)), tables=list(tables)), "who_vizier")
    if body is None:
        return None, done["error"]
    by_table = {}
    for name, d in vizier_rows(body.decode(errors="replace")):
        ra, dec = (angle(d.get("RA_ICRS"), True), angle(d.get("DE_ICRS"))) if name == "I/355/gaiadr3" and d.get("RA_ICRS") else (angle(d.get("_RAJ2000") or d.get("RA_ICRS"), True), angle(d.get("_DEJ2000") or d.get("DE_ICRS")))
        sep = (between(*moved(who, 2016.), ra, dec) if name == "I/355/gaiadr3" and d.get("RA_ICRS") else apart(who, ra, dec)) if ra is not None and dec is not None else None
        if sep is not None and sep <= 1.5:
            by_table.setdefault(name, []).append((sep, ra, dec, d))
    out = []
    for name, rows in by_table.items():
        rows.sort(key=lambda x: x[0])
        if len(rows) > 1 and rows[1][0] < .5:
            continue
        sep, ra, dec, d = rows[0]
        mag = next((number(d.get(k)) for k in ("Gmag", "kp", "Kpmag", "VTmag", "Vmag", "Hpmag") if number(d.get(k)) is not None), None)
        got = {"I/239/hip_main": [("HIP", "HIP"), ("HD", "HD")], "V/133/kic": [("KIC", "KIC")], "IV/34/epic": [("EPIC", "ID"), ("EPIC", "EPIC"), ("HIP", "HIP")], "IV/25/tyc2_hd": [("HD", "HD")], "I/355/gaiadr3": [("Gaia DR3", "Source")]}.get(name, [])
        base_entry = dict(by=f"{name} at VizieR", table=name, ra=ra, dec=dec, mag=mag, arcsec=round(sep, 2))
        out += [dict(base_entry, name=f"{a} {d[b]}") for a, b in got if d.get(b)]
        if d.get("TYC1"):
            out.append(dict(base_entry, name=f"TYC {int(d['TYC1'])}-{int(d['TYC2'])}-{d['TYC3']}"))
    return out, None


def pretty(key, planet=""):
    kind, _, no = key.partition(" ")
    return (f"{kind}-{no}" if kind in ("TOI", "KOI", "K2", "WASP", "HAT-P", "HATS", "KELT", "NGTS", "TRAPPIST") else f"Kepler-{no}" if kind == "KEPLER" else f"2MASS J{no}" if kind == "2MASS" else f"Gaia DR3 {no}" if kind == "GAIA" else f"{kind}{no}" if kind in ("BD", "CD", "CPD") else key)+(f".{planet}" if planet[:1].isdigit() else f" {planet}" if planet else "")


def kept_names(tic, simbad):
    """The names that SIMBAD gave the star the last time, for a day on which it does not answer."""
    p = HOME/"names"/f"{tic}.json"
    if simbad.get("ra") is not None:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(dict(simbad, day=simbad.get("day") or now()[:10]), indent=1)+"\n")
    elif simbad.get("error") and p.is_file():
        old = json.loads(p.read_text())
        return dict(old, by=f"{old['by']}, answer of {old['day']}, because it does not answer today")
    return simbad


def ask_gaia(sql):
    """The direct question, and the same one as a job when the direct way is down. The bytes are the same (card 315: 200 of 200)."""
    job = question("https://gea.esac.esa.int/tap-server/tap/async", how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", q=sql)
    return dict(question("https://gea.esac.esa.int/tap-server/tap/sync"+TAP, q=sql), **{"or": [dict(url=job["url"], how="job", data=job["data"], timeout=900)]})


def at_its_place(release, c):
    """The question to Gaia for the stars at one place."""
    return ask_gaia(f"SELECT TOP 20 source_id, ra, dec, pmra, pmdec, phot_g_mean_mag FROM {release}.gaia_source WHERE 1=CONTAINS(POINT(ra, dec), CIRCLE({c[0]:.7f}, {c[1]:.7f}, {CIRCLE}))")


def gaia_neighbourhood(net, release, old_id):
    """Carry `old_id` to the next Gaia release via ESA's dr2_neighbourhood / dr3_neighbourhood table -> (carried_id, error)."""
    if not old_id or not str(old_id).isdigit():
        return None, None
    if release == "gaiadr3":
        tbl, src, dst, cols = "gaiadr3.dr2_neighbourhood", "dr2_source_id", "dr3_source_id", "dr2_source_id, dr3_source_id, angular_distance, magnitude_difference, proper_motion_propagation"
    else:
        tbl, src, dst, cols = "gaiadr4.dr3_neighbourhood", "dr3_source_id", "source_id", "dr3_source_id, source_id, angular_distance, magnitude_difference, proper_motion_propagation, probable_match"
    done, body = once_for_all(net, ask_gaia(f"SELECT {cols} FROM {tbl} WHERE {src}={old_id}"), "who_gaia")
    if body is None:
        return None, (done or {}).get("error") or "no answer"
    try:
        return pick_neighbourhood(table_of(body, src, dst, "angular_distance"), dst), None
    except ValueError as exc:
        return None, str(exc) or "no table"


def all_at_once(net, places, release, tag="", most=50):
    """The same question for many places in one, and each answer is kept as if it had been asked alone. (how many are here now, what went wrong). On 27 December 2026 one place took 23 seconds and 50 places took 7."""
    kept = lambda c: HOME/"gaia"/f"{hashlib.sha256(at_its_place(release, c)['url'].encode()).hexdigest()[:24]}.json"
    # Deduplicate at the same precision as the actual query. Do not re-submit shelf hits.
    places = {at_its_place(release, c)["url"]: c for c in places}.values()
    todo, here, wrong = [c for c in places if not kept(c).is_file()
                         and archives.gaia_answer(at_its_place(release, c)) is None], 0, []
    for i in range(0, len(todo), most):
        some = todo[i:i+most]
        sql = f"SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag FROM {release}.gaia_source WHERE "+" OR ".join(f"1=CONTAINS(POINT(ra, dec), CIRCLE({c[0]:.7f}, {c[1]:.7f}, {CIRCLE}))" for c in some)
        ask = dict(question("https://gea.esac.esa.int/tap-server/tap/async", how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", q=sql), timeout=900)    # as a job: on a busy day (28 December 2026) the direct way took 19 to 37 seconds for two places or gave HTTP 503, and the job took one
        done, body = net.bring(ask, tag)
        lines = body.decode().splitlines(keepends=True) if body else []
        if not lines or len(lines)-1 >= 50000 or not lines[0].startswith("source_id,ra,dec,") or not body.endswith(b"\n") or any(l.count(",") != lines[0].count(",") for l in lines):
            wrong.append(done["error"] or "the answer is no whole table")
            continue
        spots = [(l, float(l.split(",")[1]), float(l.split(",")[2])) for l in lines[1:]]
        for c in some:
            own = at_its_place(release, c)
            text = lines[0]+"".join(l for l, ra, dec in spots if between(*c, ra, dec) <= CIRCLE*3600)
            if text.count("\n")-1 >= 20:  # TOP 20 without an order cannot be reconstructed
                wrong.append("crowded Gaia cone needs its own TOP 20")
                continue
            told = dict({k: v for k, v in done.items() if k not in ("file", "form", "names")}, url=own["url"], form=own["form"], names=[], bytes=len(text), sha256=hashlib.sha256(text.encode()).hexdigest(), together_with=len(some)-1, sha256_of_the_whole_answer=done["sha256"])
            p = kept(c)
            p.parent.mkdir(parents=True, exist_ok=True)
            new = p.with_suffix(f".{os.getpid()}.{threading.get_ident()}")
            new.write_text(json.dumps(dict(done=told, body=text)))
            new.replace(p)
            here += 1
    return here+len(places)-len(todo), wrong


def once_for_all(net, ask, tag=""):
    """The answer to a question about a data release of Gaia, which never changes. It is asked once on this computer and kept with the time and address of that question. A failure is not kept."""
    p = HOME/"gaia"/f"{hashlib.sha256(ask['url'].encode()).hexdigest()[:24]}.json"
    if net.health and p.is_file():
        try:
            kept = json.loads(p.read_text())
            need(kept["done"]["sha256"] == hashlib.sha256(kept["body"].encode()).hexdigest(), "changed")
            return dict(kept["done"], kept_since=kept["done"]["at"]), kept["body"].encode()
        except (ValueError, KeyError):
            pass
    done, body = net.bring(ask, tag)
    if net.health and body is not None and b"source_id" in body[:200]:
        p.parent.mkdir(parents=True, exist_ok=True)
        new = p.with_suffix(f".{os.getpid()}.{threading.get_ident()}")
        new.write_text(json.dumps(dict(done={k: v for k, v in done.items() if k != "file"}, body=body.decode())))
        new.replace(p)
    return done, body


def its_signals(who, key, planet, periods, rows):
    """Which of its planets is asked about: periods, how far off they can be, depths, and the periods of the others."""
    linked = {x["tic"] for x in who.get("related", ())}
    known, deep, wrong = {}, {}, {q[0]: q[1] for q in periods if isinstance(q, tuple)}
    periods = [q[0] if isinstance(q, tuple) else q for q in periods]
    for i, r, seen in rows("exofop_toi", "nea_toi", "exofop_ctoi", "nea_koi", "nea_k2", "nea_ps"):
        data = r.get("data") or {}
        if linked and str(data.get("TIC ID") or data.get("tid") or data.get("tic_id")).removeprefix("TIC ") in linked:
            continue
        for k, x in seen.items():
            if x and r["period"] and k in who["keys"]:
                known.setdefault((k.split()[0], x), []).append(r["period"])
        d = r.get("data") or {}
        depth = next((v for v in (number(d.get(c)) for c in ("pl_trandep", "Depth (ppm)", "Transit Depth Value", "koi_depth")) if v), None)
        if depth and r["period"]:
            deep.setdefault(r["period"], []).append(depth)
        off = max((abs(v) for v in (number(d.get(c)) for c in ("pl_orbpererr1", "pl_orbpererr2", "Period (days) err", "Period Error", "koi_period_err1")) if v), default=None)
        if off and r["period"]:
            wrong[r["period"]] = min(off, wrong.get(r["period"], off))
    listed = [p for (kind, x), ps in known.items() for p in ps if planet and x == planet and (kind == key.split()[0] or not planet.isdigit())]
    who.update(planet=planet, periods=periods or sorted(set(listed))[:4], period_from="given" if periods else "the lists" if listed else None)
    all_listed = [p for ps in known.values() for p in ps]
    who["others"] = sorted({p for (kind, x), ps in known.items() for p in ps if x != planet and not any(ratio(p, q) == RATIOS[0][1] for q in who["periods"])
                            and not any(ratio(p, q) in (RATIOS[1][1], RATIOS[2][1]) and not any(ratio(r, q) == RATIOS[0][1] for r in all_listed) for q in who["periods"])}) if who["periods"] else []
    who["unsure"] = [unsure(p, next((wrong[x] for x in sorted(wrong, key=lambda x: abs(x-p)) if ratio(x, p) == RATIOS[0][1]), None)) for p in who["periods"]]
    who["depths"] = [d for p, some in deep.items() for d in some if any(ratio(p, q) == RATIOS[0][1] for q in who["periods"])]


def _local_star_tmag(star_json=None):
    """Extract TESS/Gaia brightness from local `star.json` (dict or path) when MAST TIC does not answer."""
    if not star_json:
        return None
    d = vd.read(star_json) if isinstance(star_json, (str, Path)) else star_json
    if not isinstance(d, dict):
        return None
    for k in ("tess_mag", "Tmag", "tmag", "gaia_g", "phot_g_mean_mag"):
        v = number(d.get(k))
        if v is not None:
            return v
    vals = d.get("values") or {}
    if isinstance(vals, dict):
        for k in ("tess_mag", "tmag", "Tmag", "star_tmag", "gaia_g", "phot_g_mean_mag"):
            entry = vals.get(k)
            v = number(entry.get("value") if isinstance(entry, dict) else entry)
            if v is not None:
                return v
    return None


class IdentityConflict(Unsure):
    """This submitted identifier cannot be used for a unique host. No planet verdict."""


def _comment_target(key, source, data):
    """A reverse-index hit on a remark does not assign its row's TIC to that name."""
    if source not in ("exofop_toi", "exofop_ctoi"):
        return
    tic = str(data.get("TIC ID") or "")
    if not tic.isdigit() or key == f"TIC {tic}":
        return
    if not key.startswith("TIC ") and not (key.startswith("TOI ") and source == "exofop_ctoi"):
        return
    text = " ".join(str(data.get(k) or "") for k in ("Notes", "Comments"))
    if any(n in keys_of([pretty(key)]) for n, *_ in names_in(text)):
        return tic


def _tic_place(row):
    return dict(ra=row["ra"], dec=row["dec"], pmra=row.get("pmRA"), pmdec=row.get("pmDEC"), year=_tic_epoch(row))


def _linked_star(net, row, dr3, other, labels, bare=False):
    """Check a second TIC independently. TIC 8.2 DRN, SPLIT stars and JOINs:
    duplicate_id also points from a distinct, unflagged component to its parent."""
    tic = str(row["ID"])
    second, error = input_catalogue(net, ID=other, include_flagged=True, allow_empty=bare)
    if bare and second is None and error is None:
        return None
    if not second or str(second["ID"]) != other:
        raise Unsure(f"TIC {other}: {error or 'no matching row'}")
    disposition = second.get("disposition")
    if disposition == "ARTIFACT":
        raise IdentityConflict(f"TIC {other} is an ARTIFACT, not a second host for {', '.join(labels)}")
    if disposition not in (None, "", "SPLIT", "DUPLICATE"):
        raise Unsure(f"TIC {other}: unknown disposition {disposition}")
    done, body = net.bring(question("https://exofop.ipac.caltech.edu/tess/target.php?id={id}&json", id=other), "who_exofop")
    info = (js(body).get("basic_info") or {}) if body else {}
    names = [n.strip() for n in (info.get("star_names") or "").split(",") if n.strip()]
    ids = {n.split()[-1] for n in names if re.fullmatch(r"Gaia DR3 \d+", n)}
    if str(info.get("tic_id")) != other or len(ids) != 1 or not second.get("GAIA"):
        raise Unsure(f"TIC {other}: no unique Gaia identification")
    sid, = ids
    position = _tic_place(second)
    done, body = once_for_all(net, at_its_place("gaiadr3", moved(position, 2016)), "who_gaia")
    stars = list(table_of(body, "source_id", "ra", "dec")) if body else []
    match = [r for r in stars if str(r["source_id"]) == sid]
    if len(match) != 1 or between(*moved(position, 2016), float(match[0]["ra"]), float(match[0]["dec"])) > AGREE:
        raise Unsure(f"TIC {other}: cannot verify Gaia DR3 {sid} at its place")
    parent = str(second.get("duplicate_id") or "")
    duplicate = disposition == "DUPLICATE" and parent == tic
    if duplicate:
        if dr3 != sid or str(row.get("GAIA")) != str(second["GAIA"]):
            raise Unsure(f"TIC {other}: the duplicate link disagrees with Gaia")
    elif dr3 == sid:
        raise Unsure(f"TIC {other}: unresolved Gaia cross-identification")
    elif str(second["GAIA"]) != sid:
        carried, error = gaia_neighbourhood(net, "gaiadr3", str(second["GAIA"]))
        if error or carried != sid:
            raise Unsure(f"TIC {other}: unverified DR2 to DR3 link")
    names = list(dict.fromkeys([f"TIC {other}", *sorted(labels), *names]))
    return dict(position, name=f"TIC {other}", tic=other, tmag=second.get("Tmag"), names=names,
                ask=names, gaia_dr3=sid, duplicate_of=parent if disposition == "DUPLICATE" else None, relation="duplicate" if duplicate else "neighbour")


def _separate(net, rows, who, names, row, dr3, related, tois, page, bare=()):
    """Only revisit an existing conflict. Never move the requested label, light or radius."""
    tic = who["tic"]
    if not row:
        raw, _ = input_catalogue(net, ID=tic, include_flagged=True)
        if raw and str(raw["ID"]) == tic and raw.get("disposition") in ("DUPLICATE", "ARTIFACT"):
            raise IdentityConflict(f"TIC {tic} is {raw['disposition']} (duplicate_id {raw.get('duplicate_id')}). Do not reuse its light or radius")
    info = page.get("basic_info") or {}
    if not row or str(row["ID"]) != tic or not row.get("GAIA") or not dr3 or str(info.get("tic_id")) != tic:
        raise Unsure(f"TIC {tic}: cannot verify the target in TIC, ExoFOP and Gaia DR3")
    if {n for n in names if n.startswith("Gaia DR3 ")} != {f"Gaia DR3 {dr3}"}:
        raise Unsure(f"TIC {tic}: conflicting Gaia DR3 names")
    page_names = [n.strip() for n in (info.get("star_names") or "").split(",")]
    if f"Gaia DR3 {dr3}" not in page_names or row.get("disposition") not in (None, "", "SPLIT"):
        raise Unsure(f"TIC {tic}: no agreement of the target page and Gaia")
    if str(row["GAIA"]) != dr3:
        carried, error = gaia_neighbourhood(net, "gaiadr3", str(row["GAIA"]))
        if error or carried != dr3:
            raise Unsure(f"TIC {tic}: unverified DR2 to DR3 link")
    for k in tois:
        ids = set()
        for _, r, _ in rows(dict(keys={k}), "exofop_toi", "nea_toi"):
            d = r.get("data") or {}
            if str(d.get("TOI") or d.get("toi") or "").split(".")[0] == k.split()[1]:
                ids.add(str(d.get("TIC ID") or d.get("tid") or ""))
        if len(ids) != 1 or not next(iter(ids)).isdigit():
            raise Unsure(f"No unique TIC for {pretty(k)}")
        other, = ids
        if other != tic:
            related.setdefault(other, set()).add(pretty(k))
    links = []
    for other, labels in sorted(related.items()):
        link = _linked_star(net, row, dr3, other, labels, bare=other in bare and not labels)
        if link is not None:
            links.append(link)
    for link in links:
        other = link["tic"]
        parent = link["duplicate_of"]
        if parent is not None and parent != tic and not any(x["tic"] == parent and not x["duplicate_of"] and
                                                            x["gaia_dr3"] == link["gaia_dr3"] for x in links):
            raise Unsure(f"TIC {other}: unverified duplicate of {parent}")
        foreign = {n for n in names if keys_of([n]) & keys_of(related[other])}
        # SIMBAD double-star designations such as "** TOI 123B" identify
        # the component. Keep the literal, never turn it into the bare host.
        components = {n for n in foreign if re.fullmatch(r"\*\* TOI \d+[A-Z]+", n)}
        if any(not re.fullmatch(r"\*\* TOI \d+B", n) for n in components):
            raise Unsure(f"TIC {other}: ambiguous component {sorted(components)}")
        if components:
            who.setdefault("components", []).extend(sorted(components))
            for n in components:
                del names[n]
            foreign -= components
        if link["relation"] == "neighbour":
            if (f"TIC {other}" in names or foreign.intersection(page_names)
                    or any(set(names[n])-{"ExoFOP", "NASA Exoplanet Archive"} for n in foreign)):
                raise Unsure(f"TIC {other}: a source gives the neighbour's name to the target")
        for n in foreign:
            if "asked for" in names[n]:
                raise Unsure(f"{n} is assigned to a different TIC")
            del names[n]
    if not links:
        raise Unsure(f"TIC {tic}: conflicting TOIs without a second verified entry")
    who["related"] = links
    who["keys"] = keys_of(names)


def identify(label, periods, net, shelf, say=lambda *a: None, early=None, star_json=None, for_light=False):
    """All names of a star from sources that do not depend on each other. Every one has to give the same place in the sky. `for_light`: the older catalogues are asked only for the numbers under which light is filed; the search for earlier work asks them for every name."""
    found = [n for n in names_in(label) if not n[0].startswith("# ")]
    need(found, f"{label!r} is no name of a star that is known here. Say for example TIC 123456, TOI-1234.01, KOI-7479.01, EPIC 249865296 or HD 8560")
    key, planet, _, _ = found[0]
    base, notes, missing, places = pretty(key), [], [], []
    asked = dict(keys=keys_of([base]), names=[base])
    lists = {x["id"]: x for x in LISTS}

    def rows(who, *which):
        for i in which:
            _, body = shelf.look(dict(list=lists[i], form=""), who)
            for r in (body or dict(rows=[]))["rows"]:
                yield i, r, {n[0]: n[1] for n in names_in(r["names"]+" "+r["text"]+" ; "+(r.get("planet_names") or "").replace(" ", "-"))}    # the number of a planet can stand in a column of its own, without the word TOI
    # 1. the number in the TESS Input Catalog, which every star here has
    numbers, related, mentioned, bare = {}, {}, set(), set()

    def comment(key, source, data):
        other = _comment_target(key, source, data)
        if not other:
            return False
        labels = related.setdefault(other, set())
        own = re.match(r"\d+", str(data.get("TOI") or data.get("toi") or ""))
        if own:
            labels.add(f"TOI-{own[0]}")
        text = " ".join(str(data.get(k) or "") for k in ("Comments", "Notes"))
        for k, *_ in names_in(text):
            if k.startswith(("TIC ", "# ")):
                (bare if k.startswith("# ") else mentioned).add(k.split()[1])
        return True

    resolved_tic = None
    if key.startswith("TIC "):
        numbers[key.split()[1]] = ["the name itself"]
    kic = key.split()[1] if key.startswith("KIC ") else None
    for i, r, names in rows(asked, "nea_toi", "exofop_toi", "exofop_ctoi", "nea_ps", "nea_k2", "nea_koi"):
        d = r["data"] or {}
        own = re.match(r"\d+", str(d.get("TOI") or d.get("toi") or ""))
        if key.startswith("TOI ") and own and own[0] != key.split()[1]:    # a remark on another star may name this one: "signal on 230017324.01 (TOI-1280.01)"
            continue
        if comment(key, i, d):
            continue
        for v in (d.get("tid"), d.get("TIC ID"), str(d.get("tic_id") or "").replace("TIC ", "")):
            if v and str(v).isdigit():
                numbers.setdefault(str(int(v)), []).append(lists[i]["archive"])
        kic = kic or d.get("kepid")
    if for_light and hasattr(shelf, "lot_rows"):
        net.lot_rows = shelf.lot_rows
        net.resolver_control = shelf.resolver_control
    pooled_early = kept_simbad_names([base, *(f"TIC {n}" for n in numbers)])
    side = ThreadPoolExecutor(2)
    first = None if pooled_early is not None else side.submit(sesame_known, net, base)
    done, body = net.bring(dict(question("https://exofop.ipac.caltech.edu/tess/gototicid.php?json&target={n}", n=base), timeout=45, tries=2), "who_exofop") if key.split()[0] not in ("HD", "HIP", "TYC") else (None, None)    # ExoFOP searches half a minute for these and finds nothing
    try:
        d = js(body) if body else {}
        if d.get("status") == "OK" and str(d.get("num")) == "1":
            resolved_tic = str(int(d["TIC"]))
            numbers.setdefault(resolved_tic, []).append("ExoFOP")
    except (ValueError, KeyError, TypeError):
        missing.append("ExoFOP gave no number")
    if not numbers and kic:
        row, wrong = input_catalogue(net, KIC=kic)
        if row:
            numbers[str(row["ID"])] = ["MAST"]
    simbad = (pooled_early if pooled_early is not None else first.result()) if not numbers else dict(error="not waited for")
    for n in simbad.get("names") or []:
        if n.startswith("TIC "):
            numbers.setdefault(n.split()[1], []).append("SIMBAD")
    if not numbers and key.split()[0] in ("HD", "HIP", "TYC", "2MASS"):    # the way that does not need SIMBAD
        kind, no = key.split()
        if kind == "HD":
            done, body = net.bring(question(VIZIER+"-source=IV/25/tyc2_hd&HD={n}&-out.all", n=no), "who_vizier")
            rows_ = [d for _, d in vizier_rows(body.decode(errors="replace"))] if body else []
            kind, no = ("TYC", f"{rows_[0]['TYC1']}-{rows_[0]['TYC2']}-{rows_[0]['TYC3']}") if len(rows_) == 1 else (None, None)
        if kind == "TYC":
            no = "{:04d}-{:05d}-{}".format(*(int(x) for x in no.split("-")))
        row, wrong = input_catalogue(net, **{"TWOMASS" if kind == "2MASS" else kind: no}) if kind else (None, None)
        if row:
            numbers[str(row["ID"])] = ["MAST"]
    if not numbers and simbad.get("ra") is not None:
        ask = json.dumps(dict(service="Mast.Catalogs.Tic.Cone", format="json", pagesize=20, page=1, params=dict(ra=simbad["ra"], dec=simbad["dec"], radius=.003)))
        done, body = net.bring(question("https://mast.stsci.edu/api/v0/invoke?request={q}", q=ask), "who_tic")
        near = sorted((between(simbad["ra"], simbad["dec"], r["ra"], r["dec"]), r["ID"]) for r in (js(body).get("data") or [] if body else []) if str(r.get("disposition") or "") not in ("DUPLICATE", "ARTIFACT", "SPLIT") and between(simbad["ra"], simbad["dec"], r["ra"], r["dec"]) < AGREE)
        if len(near) == 1:
            numbers[str(near[0][1])] = ["MAST, by its place"]
    if related and (not resolved_tic or set(related).intersection(numbers)):
        raise Unsure(f"{base}: no independent assignment distinct from the comment")
    if len(numbers) > 1:
        raise Unsure(f"{base} is "+" but ".join(f"TIC {n} for {' and '.join(sorted(set(b)))}" for n, b in numbers.items()))
    if not numbers:
        raise Unsure(f"no source gives a number in the TESS Input Catalog for {base}")
    tic, = numbers
    tic_key = f"TIC {tic}"
    if key != tic_key:
        # Reverse-index remarks can name just the TIC, including its bare number.
        for i, r, _ in rows(dict(keys=keys_of([tic_key])), "exofop_toi", "exofop_ctoi"):
            comment(tic_key, i, r["data"] or {})
    # 2. the same star in the other sources
    with ThreadPoolExecutor(4) as pool:
        a, b = pool.submit(input_catalogue, net, ID=tic), pool.submit(net.bring, question("https://exofop.ipac.caltech.edu/tess/target.php?id={id}&json", id=tic), "who_exofop")
        (row, wrong), (done, body) = a.result(), b.result()
    page = {}
    try:
        page = js(body) if body else {}
        c = page["coordinates"]
        exo_tmag = number((page.get("basic_info") or {}).get("tess_mag")) or next((number(m.get("value")) for m in (page.get("magnitudes") or ()) if str(m.get("band") or "").upper() == "TESS" and number(m.get("value")) is not None), None)
        places.append(dict(by="ExoFOP", ra=float(c["ra"]), dec=float(c["dec"]), pmra=number(c.get("pm_ra")), pmdec=number(c.get("pm_dec")), year=2015.5, tmag=exo_tmag, names=[x.strip() for x in page["basic_info"]["star_names"].split(",") if x.strip()]))
    except (ValueError, KeyError, TypeError):
        missing.append(f"ExoFOP ({done['error'] or 'no place'})")
    if row:
        places.insert(0, dict(by="the TESS Input Catalog at MAST", ra=row["ra"], dec=row["dec"], pmra=row.get("pmRA"), pmdec=row.get("pmDEC"), year=_tic_epoch(row), tmag=row.get("Tmag"), gmag=row.get("GAIAmag"),
                              names=[f"TIC {tic}"]+[f"{a} {row[b]}" for a, b in (("HIP", "HIP"), ("TYC", "TYC"), ("KIC", "KIC"), ("Gaia DR2", "GAIA")) if row.get(b)]+([f"2MASS J{row['TWOMASS']}"] if row.get("TWOMASS") else [])))
    else:
        missing.append(f"the TESS Input Catalog ({wrong})")
    if not places:
        raise Unsure(f"no source gives the place of {base}")
    fallback_tmag = _local_star_tmag(star_json)
    who = dict({k: places[0][k] for k in ("ra", "dec", "pmra", "pmdec", "year")}, tic=tic, tmag=next((p.get("tmag") for p in places if p.get("tmag") is not None), fallback_tmag))
    gaia_dr2 = str((row or {}).get("GAIA") or "").strip() or None
    if early:
        early(dict(who))
    # 3. SIMBAD, asked by the names that are known by now, and side by side with it Gaia and the older catalogues, asked by place
    c = moved(who, 2016)
    gaia = lambda release: once_for_all(net, at_its_place(release, c), "who_gaia")
    beside = ThreadPoolExecutor(3)
    jobs, older = {r: beside.submit(gaia, r) for r in ("gaiadr3", "gaiadr4")}, beside.submit(names_at, net, dict(who), light_tables(who, row) if for_light else NAME_TABLES)
    simbad = pooled_early if pooled_early is not None else first.result()
    if simbad.get("ra") is None:
        pooled = kept_simbad_names([base, f"TIC {tic}", *(x for p in places for x in p["names"])])
        if pooled is not None:
            simbad = pooled
    if simbad.get("ra") is None and not simbad.get("pooled") and not simbad.get("error"):
        more = [n for n in dict.fromkeys(x for p in places for x in p["names"] if x.split()[0] in ("TIC", "HD", "HIP", "TYC", "2MASS", "EPIC", "KIC") or x.startswith("Gaia DR3")) if n != base][:5]
        for n in more:
            got = sesame(net, n)
            if got.get("ra") is not None:
                simbad = got
                break
            if got.get("error"):
                simbad = got
                break
    if simbad.get("ra") is None and not simbad.get("pooled") and not simbad.get("error") and who.get("ra") is not None:
        coo = simbad_script_star(net, f"query coo {who['ra']:.6f} {who['dec']:+.6f} radius=5s")
        if coo.get("ra") is not None and apart(who, coo["ra"], coo["dec"]) <= AGREE:
            simbad = coo
    simbad = kept_names(tic, simbad)
    numbers_ = [n for n in dict.fromkeys(simbad.get("names") or []) if n.startswith("TIC ")]
    if numbers_ and f"TIC {tic}" not in numbers_:
        if not row:
            flagged, _ = input_catalogue(net, ID=tic, include_flagged=True)
            if flagged and str(flagged["ID"]) == tic and flagged.get("disposition") == "DUPLICATE":
                raise IdentityConflict(f"TIC {tic} duplicates {flagged.get('duplicate_id')}, SIMBAD gives {numbers_[0]}")
        raise Unsure(f"SIMBAD gives {base} the number {numbers_[0]}, and the others TIC {tic}")
    twice = [n for n in numbers_ if n != f"TIC {tic}"]    # a star can stand twice in the TESS Input Catalog (TIC 68035558): SIMBAD names both numbers, its place is compared below, and the lists are searched under both
    if simbad.get("ra") is not None:
        places.append(dict(by=f"SIMBAD ({simbad['by']})", ra=simbad["ra"], dec=simbad["dec"], pmra=simbad["pmra"], pmdec=simbad["pmdec"], year=2000, names=[simbad["main"], *simbad["names"]]))
        who["simbad"], who["simbad_papers"] = simbad["main"], simbad.get("papers")
    elif simbad.get("error"):
        missing.append(f"SIMBAD ({simbad['error']}), so names that only SIMBAD knows are missing")
        who["simbad"] = None
    elif simbad.get("refs"):
        who["simbad"] = None
        missing.append("SIMBAD has no host entry for this star, only planet references")
    else:
        who["simbad"] = False
        missing.append("SIMBAD does not know the star by any of its names")
    # 4. the answers of Gaia
    known_dr3 = next((n.split()[-1] for p in places for n in p["names"] if n.startswith("Gaia DR3 ")), None)
    dr3_ref, dr3_id, had_id, dr3_err = None, None, bool(known_dr3 or gaia_dr2), None
    dr3_rows, dr4_rows = [], []
    for release, year in (("gaiadr3", 2016.), ("gaiadr4", 2017.5)):
        done, body = jobs[release].result()
        tag = release[-3:].upper()
        try:
            rows_g = list(table_of(body, "source_id", "ra", "dec", "phot_g_mean_mag")) if body else []
            if body is not None:
                if release == "gaiadr4":
                    dr4_rows = rows_g
                else:
                    dr3_rows = rows_g
                by_id = {str(x.get("source_id") or "") for x in rows_g}
                ref_g = dr3_ref if release == "gaiadr4" and dr3_ref is not None else who
                known_id = (dr3_id or known_dr3) if release == "gaiadr4" else (known_dr3 or gaia_dr2)
                nb_src = known_id if release == "gaiadr4" else (None if known_dr3 else gaia_dr2)
                carried, nb_err = gaia_neighbourhood(net, release, nb_src) if nb_src and known_id not in by_id else (None, None)
                if nb_err:
                    missing.append(f"Gaia {tag} neighbourhood ({nb_err})")
                    dr3_err = nb_err if release == "gaiadr3" else dr3_err
                r, note = (None, "") if (had_id and not known_id) else _match_gaia(ref_g, rows_g, year, known_id=known_id, carried_id=carried)
                if had_id and not r and not nb_err and not (release == "gaiadr4" and not known_id and dr3_err):
                    if carried:
                        notes.append(f"Gaia {tag}: {carried} (from {known_id}) outside the search cone")
                    elif known_id:
                        notes.append(f"Gaia {tag}: {known_id} not in this release")
                    else:
                        notes.append(f"Gaia {tag}: no Gaia DR3 ID to ask (from Gaia DR2 {gaia_dr2})")
                if note:
                    notes.append(f"Gaia {tag}: {note}")
                if r:
                    near_count = sum(between(*moved(who, year), float(x["ra"]), float(x["dec"])) < AGREE for x in rows_g)
                    places.append(dict(by=f"Gaia {tag}", ra=float(r["ra"]), dec=float(r["dec"]), pmra=number(r["pmra"]), pmdec=number(r["pmdec"]), year=year, names=[f"Gaia {tag} {r['source_id']}"], beside=max(0, near_count-1)))
                    if release == "gaiadr3":
                        dr3_id, dr3_ref = str(r["source_id"]), dict(ra=float(r["ra"]), dec=float(r["dec"]), pmra=number(r["pmra"]), pmdec=number(r["pmdec"]), year=year)
        except ValueError:
            body = None
        if body is None:
            dr3_err = done["error"] or "no table" if release == "gaiadr3" else dr3_err
            missing.append(f"Gaia {tag} ({done['error'] or 'no table'})")
    older, wrong = older.result()
    if older is None:
        missing.append(f"the catalogues at VizieR ({wrong})")
    # 5. they all have to be the same star
    for p in places[1:]:
        p["arcsec"] = round(min(apart(who, *moved(p, y), y) for y in (2000, 2016)), 2)
        if (p["arcsec"] > AGREE and p["by"] == "Gaia DR4" and dr3_ref and
                (p["pmra"] is None or p["pmdec"] is None)):
            # A two-parameter DR4 solution is a position at its own epoch.
            # Both independent tracks must reach it there.
            if all(q[k] is not None for q in (who, dr3_ref) for k in ("pmra", "pmdec")):
                residual = max(between(*moved(q, p["year"]), p["ra"], p["dec"]) for q in (who, dr3_ref))
                if residual <= AGREE:
                    p.update(arcsec=round(residual, 2), compared_at=p["year"])
        if p["arcsec"] > AGREE:
            if p["by"].startswith("SIMBAD") and dr3_id and any(n.startswith("Gaia DR3 ") and n != f"Gaia DR3 {dr3_id}" for n in p["names"]):
                raise IdentityConflict(f"SIMBAD gives another Gaia DR3 source {p['arcsec']} arcsec away from TIC {tic}")
            if p["by"] == "ExoFOP" and row and not gaia_dr2 and dr3_id:
                at_page = {str(g["source_id"]) for g in dr3_rows
                           if between(*moved(p, 2016), float(g["ra"]), float(g["dec"])) <= AGREE}
                if at_page and dr3_id not in at_page and f"Gaia DR3 {dr3_id}" in (simbad.get("names") or []):
                    raise IdentityConflict(f"ExoFOP is at another Gaia source, SIMBAD identifies Gaia DR3 {dr3_id}")
            if p["by"] == "ExoFOP" and row and not gaia_dr2 and row.get("POSflag") == "2mass" and dr3_id:
                if sum(between(*moved(who, 2017.5), float(g["ra"]), float(g["dec"])) <= AGREE for g in dr4_rows) > 1:
                    raise IdentityConflict(f"TIC {tic}: multiple DR4 components at the moved 2MASS position, no unique stellar parameters")
            raise Unsure(f"{p['by']} has {base} {p['arcsec']:.1f} arcseconds away from its place in {places[0]['by']}, and {AGREE:g} is the limit. One of the two is another star")
    if len(places) < 2:
        raise Unsure(f"only {places[0]['by']} gives the place of {base}, and one source alone cannot be checked")
    # The TESS catalogue has the motions of the second release of Gaia, and some of those are wrong. TOI-1256 stood 4 arcsec beside its place of the year 2000.
    who["place_from"] = places[0]["by"]
    newest = next((p for p in reversed(places) if p["by"].startswith("Gaia") and p["pmra"] is not None and p["pmdec"] is not None), None)
    if newest and between(*moved(who, 2000), *moved(newest, 2000)) > 1:
        ra, dec = moved(newest, 2000)
        who.update(ra=ra, dec=dec, pmra=newest["pmra"], pmdec=newest["pmdec"], year=2000, place_from=f"{newest['by']}, whose motion of the star differs from that in {places[0]['by']}")
    names = {}
    for p in places:
        for n in p["names"]:
            names.setdefault(n, []).append(p["by"])
    names.setdefault(base, []).append("asked for")
    # Positional cone-search names from VizieR never override or add a second ID for a catalogue that an authoritative source already gave.
    _cat_of = lambda s: " ".join(s.split()[:2]) if s.startswith("Gaia DR") else s.split()[0]
    known_cats = {}
    for n in names:
        known_cats.setdefault(_cat_of(n), set()).add(next(iter(keys_of([n])), n))
    for n in older or []:
        cat = _cat_of(n["name"])
        nk = next(iter(keys_of([n["name"]])), n["name"])
        if cat in known_cats and nk not in known_cats[cat]:
            continue
        names.setdefault(n["name"], []).append(n["by"])
    who["keys"] = keys_of(names)
    for i, r, seen in rows(dict(who, keys=who["keys"]), "nea_toi", "exofop_toi", "nea_koi", "nea_k2", "nea_ps", "encyclopaedia"):
        at = apart(who, r["ra"], r["dec"]) if r["ra"] is not None else None
        for k in seen:
            if k.split()[0] in ("TOI", "KOI", "KEPLER", "K2", "EPIC", "KIC", "HD", "HIP", "WASP", "HAT-P", "GJ", "HATS", "KELT", "LHS", "LTT", "L", "LP") and (at is None or at <= AGREE) and (set(seen) & who["keys"]):
                if k.split()[0] == "TOI" and i == "nea_ps":
                    continue
                own = re.match(r"\d+", str((r["data"] or {}).get("TOI") or (r["data"] or {}).get("toi") or ""))
                if k.split()[0] == "TOI" and own and own[0] != k.split()[1]:    # "also alerted as TOI 659 on TIC 48476908" stands in the remarks and names the star beside it
                    continue
                names.setdefault(pretty(k), []).append(lists[i]["archive"])
    who["keys"] = keys_of(names)
    tois = sorted(k for k in who["keys"] if k.startswith("TOI "))
    # A CTOI note may mention only the host's TOI. Resolve that reverse
    # reference even when the question used the TIC or another catalogue.
    for toi in tois:
        if toi != key:
            for i, r, _ in rows(dict(keys={toi}), "exofop_ctoi"):
                d = r["data"] or {}
                if str(d.get("TIC ID")) != tic:
                    comment(toi, i, d)
    if related or len(tois) > 1:
        bare -= mentioned | set(related)
        for other in (mentioned | bare) - {tic}:
            related.setdefault(other, set())
        if resolved_tic != tic:
            raise Unsure(f"{base}: missing independent TIC assignment")
        _separate(net, rows, who, names, row, dr3_id, related, tois, page, bare)
    for kind in ("TIC", "KIC", "EPIC", "TOI", "KOI"):
        same = sorted(k for k in who["keys"] if k.split()[0] == kind)
        if kind == "TIC":
            same = [k for k in same if pretty(k) not in twice]
        if kind == "KOI" and len(same) > 1:
            hosts = {k: {str(r["data"]["kepid"]) for _, r, _ in rows(dict(keys={k}), "nea_koi")
                         if (r.get("data") or {}).get("kepid") and k in keys_of([r["data"].get("kepoi_name") or ""])} for k in same}
            # A list of planets can carry a neighbour's number by mistake (KOI-211.01 stands beside KOI-212 b at exoplanet.eu). NASA's table says
            # whose number it is: what it gives to another Kepler star than the one this star is known as, is no name of this star.
            kic = {k.split()[1] for k in who["keys"] if k.split()[0] == "KIC"}
            if all(len(v) == 1 for v in hosts.values()) and len(kic) == 1 and hosts.get(key, kic) == kic and kic in hosts.values():
                for k in [k for k in same if hosts[k] != kic]:
                    hosts.pop(k), same.remove(k)
                    names = {n: by for n, by in names.items() if k not in keys_of([n])}
                who["keys"] = keys_of(names)
            if all(len(v) == 1 for v in hosts.values()) and len(set.union(*hosts.values())) > 1:
                raise IdentityConflict(f"{base}: the KOIs belong to distinct Kepler stars " + ", ".join(sorted(set.union(*hosts.values()))))
        if len(same) > 1 and kind in ("TIC", "TOI", "KOI"):
            raise Unsure(f"the names {' and '.join(pretty(k) for k in same)} were both given to {base}")
    # 6. which of its planets
    its_signals(who, key, planet, periods, lambda *which: rows(who, *which))
    rank = ("TIC", "TOI", "KOI", "KEPLER", "K2", "KIC", "EPIC", "HD", "HIP", "GJ", "WASP", "HAT-P", "HATS", "KELT", "TYC", "BD", "CD", "LHS", "LTT", "2MASS", "GAIA")
    keys = sorted((k for k in who["keys"] if not k.startswith("# ")), key=lambda k: (rank.index(k.split()[0]) if k.split()[0] in rank else 18.5, k != f"TIC {tic}", k))
    ask = []
    for k in keys:
        ask += [pretty(k, planet)]*(planet[:1].isdigit() and k.split()[0] in ("TOI", "KOI", "EPIC", "TIC") and (k == key or k.split()[0] == "TOI" and key.startswith("TIC") is False)) + [pretty(k)]
    gaia = {n.split()[-1]: n for n in sorted(names, reverse=True) if re.fullmatch(r"Gaia DR\d \d+", n)} | {n.split()[-1]: n for n in names if re.fullmatch(r"Gaia DR3 \d+", n)}
    ask = [gaia.get(a.split()[-1], a) for a in ask]
    who.update(name=pretty(key, planet), names=[gaia.get(k.split()[-1], pretty(k)) for k in keys], ask=[a for a in ask if not a.startswith("PPM") and not a.startswith("SAO")], by_source={n: sorted(set(b)) for n, b in sorted(names.items())}, missing=missing,
               literal=[n for n in names if not names_in(n) and re.search(r"\d", n) and len(n) > 5], places=[{k: v for k, v in p.items() if k != "names"} for p in places], observed=page.get("basic_info", {}).get("k2_campaign"), **(dict(notes=notes) if notes else {}))
    for component in who.get("components", ()):
        who["literal"].append(component)
        who["ask"].append(component)
    return who


# ---- sanitizing gathered hits (no typing, no ranking, no period rules)
def _sanitize_hit(hit, source_id):
    """Strip personal/private ExoFOP CSV columns and e-mails; keep every gathered word, row and reference."""
    hit = dict(hit)
    d = hit.get("data") or {}
    if source_id in ("exofop_ctoi", "exofop_toi") and isinstance(d, dict):
        d_clean = {k: v for k, v in d.items() if k.strip().lower() in EXOFOP_CSV_ALLOW and v not in ("", None)}
        hit["data"] = d_clean
        hit["text"] = " ; ".join(f"{k}={v}" for k, v in d_clean.items())
        refs = citations_in(" ".join(str(d_clean.get(k) or "") for k in ("Paper", "Notes", "Comments")))
        if refs:
            hit["references"] = refs
        dt, precision, field = listing_dates.exofop_day(d_clean, source_id == "exofop_ctoi")
        hit.update(date=dt or None, precision=precision, date_source=field)
    elif source_id == "nea_toi" and isinstance(d, dict) and d.get("toi_created"):
        hit.setdefault("date", str(d["toi_created"])[:10])
    return scrub_obj(hit)


# ---- the papers behind the hits
# ---- what a hit says about this very signal
DOUBT = re.compile(r"""(?ix)(?<![A-Za-z])(?:(?:very\s)?(?:likely|probabl[ey]|possibl[ey]|potential(?:ly)?|perhaps|suspected|may\sbe|might\sbe|could\sbe)\s(?:an?\s)?(?:[\w-]+\s){0,3}?(?:N?EBs?|BEBs?|NFPs?|FPs?|false\spositives?|eclipsing\sbinar(?:y|ies)|blend)\b
    | (?:possible|some|weak|slight|clear|strong|significant|large)\s(?:slight\s|weak\s)?odd[-/ _]?even | odd[-/ _]?even(?:\s\w+){0,2}\s(?:mismatch|difference|discrepan\w+|variation) | odd_even_eb\w*
    | secondary(?:\seclipse)?(?:\sis|\swas)?\s(?:detected|seen|at\s0?\.\d) | (?:clear|potential|possible|significant)\ssecondary\b(?!\s(?:source|star)) | \bpSS\b
    | centroid\s(?:offset|shift|motion|scatter|variation) | centroids?\s(?:scattered|inconsistent) | 2\s+stars\s+in\s+pixel | two\s+stars\s+in\s+pixel | \bFSCP\b
    | v[-_ ]?shaped? | \bpVshape\b | \bpFP\b | period\s+could\s+be\s+half
    | (?:apc|cpc)/n?e?b?eb | n?beb/apc | retired\sas\s\w+ | due\sto\schromaticity | failed_eb | vetting\sfailed | not[_ ]detected:?\sBLS | cent_resolved_offset | (?:halo|stellar)_ghost | on\sa?\s?nearby\sstar)""")
CLEARED = re.compile(r"(?i)\b(?:no|not|without|never|nor|free of|rules? out|ruled out|exclud\w+|clear(?:ed|s) of|against an?)\b[^.;:,]{0,30}$"), re.compile(r"(?i)^[^.;:,]{0,25}\b(?:ruled out|excluded|cleared|unlikely|not (?:seen|detected|found|significant))\b")
PAPER_AGAINST = re.compile(r"(?i)(?:not\s+(?:able\s+to\s+(?:conclusively\s+)?)?validat\w*|cannot\s+(?:consider\b[^.;]{0,50})?validat\w*|could\s+not\s+be\s+validat\w*|not\s+sufficient\s+to\s+validat\w*|failed\s+to\s+validat\w*|conservatively\s+withheld|excluded\s+from\s+(?:the\s+)?validat\w*|straddles?\s+the\s+FPP|satisfy\s+the\s+FPP\s+threshold\s+only\s+marginally|ambiguous\s+result)")


# One table mapping each kind of published doubt -> (real key in planet_NN.json / fpp_NN.json / verdict.json, list of exact rule names in verdict.json, unanswered_reason if None)
DOUBT_CHECKS = {
    "fpp": ("fpp_NN.values.fpp", ["the chance of another cause is below 0.015"], None),
    "nfpp": ("fpp_NN.values.nfpp", ["the part of known neighbours is below 0.001"], None),
    "centroid": ("planet_NN.values.neighbours_not_excluded", ["no neighbour can be the source", "the lost light comes from the star"], None),
    "low_positional": ("planet_NN.values.neighbours_not_excluded", ["no neighbour can be the source", "the lost light comes from the star"], None),
    "odd_even": ("planet_NN.values.odd_even_sigma", ["odd and even transits are equally deep"], None),
    "secondary": ("planet_NN.values.eclipse_chance", ["no second eclipse"], None),
    "v_shape": ("planet_NN.values.impact_parameter", ["the chance of another cause is below 0.015"], None),
    "period_alias": ("planet_NN.values.period", ["no other period: settled, and the chance is below 0.01", "odd and even transits are equally deep", "the chance of another cause is below 0.015"], None),
    "low_snr": ("fpp_NN.values.signal_to_noise", ["the signal is at least 7 times the noise"], None),
    "data_gap": ("planet_NN.values.transits_used", ["at least three transits were seen, or two that are alike"], None),
    "companion_close": ("verdict.rules[a sharp image shows no companion]", ["a sharp image shows no companion"], None),
    "companion_wide": ("planet_NN.values.neighbours_not_excluded", ["no neighbour can be the source"], None),
    "eb_catalogue": ("fpp_NN.values.fpp", ["the chance of another cause is below 0.015"], None),
    "failed_validation": ("fpp_NN.values.fpp", ["the chance of another cause is below 0.015"], None),
    "failed_validation_alias": ("planet_NN.values.period", ["no other period: settled, and the chance is below 0.01", "odd and even transits are equally deep", "the chance of another cause is below 0.015"], None),
    "other": (None, [], "no automated check in the record answers this doubt"),
}


def _doubt_kind(words, cat=None):
    """Map a doubt category or text into a canonical key of DOUBT_CHECKS."""
    if cat in DOUBT_CHECKS:
        return cat
    w = str(words or "").lower()
    if any(k in w for k in ("nfpp", "likely nfp", "nearby false")):
        return "nfpp"
    if any(k in w for k in ("positional", "centroid", "nearby star", "2 stars in pixel", "two stars in pixel", "fscp", "cent_resolved_offset")):
        return "centroid"
    if any(k in w for k in ("odd-even", "odd/even", "odd_even", "odd even")):
        return "odd_even"
    if any(k in w for k in ("secondary", "pss")):
        return "secondary"
    if any(k in w for k in ("v-shape", "v_shape", "v shape", "pvshape")):
        return "v_shape"
    if any(k in w for k in ("period could be half", "twice the period", "half the period", "harmonic", "alias")):
        return "period_alias"
    if any(k in w for k in ("bls snr", "low s/n", "low snr", "not_detected", "not detected: bls")):
        return "low_snr"
    if "data gap" in w:
        return "data_gap"
    if "companion" in w:
        return "companion_close"
    if any(k in w for k in ("fpp", "validat", "pfp", "eb", "eclipsing", "blend", "withheld", "straddle", "ot (", "false positive")):
        return "fpp"
    return "other"


def _answered_by_words(words, cat=None):
    return DOUBT_CHECKS[_doubt_kind(words, cat)][0]


def _sentences_of(text):
    """Split text into sentences/table rows without breaking on decimal numbers or catalog names like TOI-6078.01 or et al."""
    t = re.sub(r"\bet\s+al\.", "et al", str(text or ""))
    parts = []
    for chunk in re.split(r"\n{2,}", t):
        lines = [ln for ln in chunk.splitlines() if ln.strip()]
        if len(lines) >= 2 and sum(bool(re.search(r"\t| {2,}|\|", ln)) for ln in lines) >= .6*len(lines):
            parts.extend(lines)
        else:
            flat = " ".join(lines)
            parts.extend(re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])", flat))
    return [p.strip() for p in parts if p.strip()]


def _names_ours(text, who):
    """Does this sentence/row name our star (and not exclusively another planet of the star)?"""
    found = [n for n in names_in(text) if not n[0].startswith("# ") and n[0] in who["keys"]]
    if not found:
        return False
    if who.get("planet"):
        return any(not n[1] or n[1] == who["planet"] for n in found)
    others = set(who.get("others") or ())
    return any(not n[1] or n[1] not in others for n in found)


def _sent_signal_label(sent, who):
    """If this sentence names a specific numbered/lettered signal of our star (e.g. TOI-6284.02), return that label, else None."""
    found = [(n[0], n[1]) for n in names_in(sent) if not n[0].startswith("# ") and n[0] in who["keys"] and n[1]]
    uniq = list(dict.fromkeys(found))
    if len(uniq) == 1:
        return pretty(uniq[0][0], uniq[0][1])
    return None


def _row_slice_for(text, who):
    """The slice of a passage starting at our star's name and ending before the next distinct star's name (at most 280 chars)."""
    hits = [n for n in names_in(text) if not n[0].startswith("# ")]
    mine = [n for n in hits if n[0] in who["keys"]]
    if not mine:
        return text[:280]
    start = mine[0][2]
    nxt = next((n[2] for n in hits if n[2] > mine[0][3] and n[0] not in who["keys"]), min(len(text), start+280))
    return text[start:min(nxt, start+280)]


def against_items(hit, source, who, signal="this", how=None):
    """Structured published words AGAINST this signal: list of dicts(category, value, words, answered_by, answered_rule, unanswered_reason)."""
    out, seen = [], set()
    d = hit.get("data") or {}
    sid = source.get("id", "")
    alias_note = f" at {how}" if how and any(x in str(how) for x in ("twice the period", "half the period")) else ""

    def add(cat, val, words, kind_override=None, for_signal=None):
        kind = kind_override or _doubt_kind(words, cat)
        ans_key, ans_rules, unans = DOUBT_CHECKS[kind]
        key = (cat, str(val), words[:80].lower(), for_signal or "")
        if key not in seen:
            seen.add(key)
            item = dict(category=cat, value=val, words=words, answered_by=ans_key, answered_rule=list(ans_rules))
            if for_signal:
                item["for_signal"] = for_signal
            if ans_key is None:
                item["unanswered_reason"] = unans
            out.append(item)

    # 1. Published FPP > 0.015 and NFPP > 0.001 in tables
    for k, v in d.items():
        kl = k.strip().lower()
        num = number(v)
        if num is None:
            continue
        if kl in ("fpp", "latest_fpp_mean", "fpp_mean") and num > .015:
            add("fpp", num, f"published FPP {num:g} > 0.015{alias_note} (false-positive probability above limit)", "period_alias" if alias_note else "fpp")
        elif kl in ("nfpp", "latest_nfpp_mean", "nfpp_mean") and num > .001:
            add("nfpp", num, f"published NFPP {num:g} > 0.001{alias_note} (nearby false-positive probability above limit)", "nfpp")
    # 2. RAVEN vet_table low positional probability or vetting caution notes
    if sid == "raven" and str(hit.get("part") or "").endswith("vet_table.csv"):
        p_pos = number(d.get("prob_positional"))
        if p_pos is not None and p_pos < .80:
            add("low_positional", p_pos, f"RAVEN low positional probability {p_pos:.3f} (possible nearby false positive / blend)", "low_positional")
        rnote = str(d.get("notes") or "").strip()
        if rnote and re.search(r"(?i)data gap|low s/n|correlated noise|harmonic|alias", rnote):
            k_ov = "data_gap" if "gap" in rnote.lower() else "low_snr" if "s/n" in rnote.lower() else "period_alias" if any(x in rnote.lower() for x in ("harmonic", "alias")) else "other"
            add("vetting_note", None, f"RAVEN vetting note: {rnote}", k_ov)
    # 3. ExoFOP stellar_companions
    if hit.get("section") == "stellar_companions":
        sep = number(re.search(r"sep\s+([0-9.]+)", str(hit.get("says") or ""))[1]) if re.search(r"sep\s+([0-9.]+)", str(hit.get("says") or "")) else None
        k_ov = "companion_close" if sep is None or sep < 1.5 else "companion_wide"
        add("companion", sep, f"ExoFOP companion star listed: {hit.get('says')} (possible blend)", k_ov)
    # 4. Paper passages: check FPP/NFPP and PAPER_AGAINST across EVERY sentence/row naming our star (including sibling signals like TOI-6284.02); check horizontal AND vertical OT/AR rows
    multi_cand = signal == "star" and not who.get("planet") and bool(hit.get("planets"))
    if hit.get("work") and (signal == "this" or multi_cand):
        text = str(hit.get("text") or "")
        sl = _row_slice_for(text, who)
        fpp_re = re.compile(r"(?i)\bFPP\s*(?:=|:|\bis\b|\bof\b|>)\s*([0-9]+(?:\.[0-9]+)?)(?:\s*(?:[eE]|(?:×|x|\\times)\s*10\^?)\s*([+−-]\d+|\d+))?(?:\s*(?:±|\+/-)\s*[0-9.eE+−-]+)?(\s*%)?")
        nfpp_re = re.compile(r"(?i)\bNFPP\s*(?:=|:|\bis\b|\bof\b|>)\s*([0-9]+(?:\.[0-9]+)?)(?:\s*(?:[eE]|(?:×|x|\\times)\s*10\^?)\s*([+−-]\d+|\d+))?(?:\s*(?:±|\+/-)\s*[0-9.eE+−-]+)?(\s*%)?")
        for sent in _sentences_of(text):
            if not _names_ours(sent, who):
                continue
            sig_lbl = _sent_signal_label(sent, who)
            pref = f"{sig_lbl}: " if sig_lbl and not who.get("planet") else ""
            for m in fpp_re.finditer(sent):
                val = number(m[1])
                if val is not None:
                    if m[2]:
                        val *= 10**int(m[2].replace("−", "-"))
                    if m[3]:
                        val /= 100.
                    if .015 < val <= 1.:
                        add("fpp", val, f"{pref}published FPP {val:g} > 0.015{alias_note} (false-positive probability above limit)", "period_alias" if alias_note else "fpp", for_signal=sig_lbl if pref else None)
            for m in nfpp_re.finditer(sent):
                val = number(m[1])
                if val is not None:
                    if m[2]:
                        val *= 10**int(m[2].replace("−", "-"))
                    if m[3]:
                        val /= 100.
                    if .001 < val <= 1.:
                        add("nfpp", val, f"{pref}published NFPP {val:g} > 0.001{alias_note} (nearby false-positive probability above limit)", "nfpp", for_signal=sig_lbl if pref else None)
            for pm in PAPER_AGAINST.finditer(sent):
                snip = " ".join(sent.split())[:220]
                cat = "failed_validation_alias" if alias_note else "failed_validation"
                add(cat, None, f"failed/excluded validation{alias_note}: {snip}", cat, for_signal=sig_lbl if pref else None)
                break
        # Check BOTH vertical cell-per-block AND horizontal table rows for OT / AR
        if signal == "this" and re.search(r"(?i)\bResult\b|\bVP\b|\bDisp\b", text):
            ot_v = re.search(r"(?m)^\s*(OT|AR)\s*$", sl)
            if ot_v:
                add("failed_validation", None, f"left out of validation ({ot_v[1]}, not validated; failed validation threshold)", "failed_validation")
            else:
                for ln in text.splitlines():
                    if _names_ours(ln, who):
                        ot_h = re.search(r"(?:^|[\s,|;\t])(OT|AR)(?:$|[\s,|;\t])", ln)
                        if ot_h:
                            add("failed_validation", None, f"left out of validation ({ot_h[1]}, not validated; failed validation threshold)", "failed_validation")
                            break
    # 5. Notes / comments / dispositions on tables & ExoFOP (existing DOUBT patterns, extended)
    if not hit.get("work"):
        said = [str(hit.get("says") or "")]+[f"{k}: {v}" for k, v in d.items() if isinstance(v, str) and v and re.search(r"(?i)comment|note|reason|flag|verdict|vetting|outcome|dispos|status|\b(?:com|rem|comm|disp|class)\b", k)]
        seen_parts = []
        for text in said:
            for part in re.split(r"(?<=[^.\d])[;\n]\s*|(?<=[a-z)])\.\s", text):
                if any(not CLEARED[0].search(part[:m.start()]) and not CLEARED[1].search(part[m.end():]) for m in DOUBT.finditer(part)):
                    part = " ".join(part.split())[:300]
                    if not any(re.sub(r"^\w+: ", "", part) in x or x in part for x in seen_parts):
                        seen_parts.append(part)
                        add("doubt", None, part)
    return out


def against(hit):
    """What a source says against a planet without settling it, in its own words."""
    said = [str(hit.get("says") or "")]+[f"{k}: {v}" for k, v in (hit.get("data") or {}).items() if isinstance(v, str) and v and re.search(r"(?i)comment|note|reason|flag|verdict|vetting|outcome|dispos|status|\b(?:com|rem|comm|disp|class)\b", k)]
    out = []
    for text in said:
        for part in re.split(r"(?<=[^.\d])[;\n]\s*|(?<=[a-z)])\.\s", text):
            if any(not CLEARED[0].search(part[:m.start()]) and not CLEARED[1].search(part[m.end():]) for m in DOUBT.finditer(part)):
                part = " ".join(part.split())[:300]
                if not any(re.sub(r"^\w+: ", "", part) in x or x in part for x in out):
                    out.append(part)
    return "; ".join(out)[:500] or None


def _norm_against_words(words):
    """Canonical core of a note so identical copies across ExoFOP / GitHub TOI mirrors / Zenodo / paper passages collapse into one finding, whichever signal they were filed under."""
    w = str(words or "")
    w = re.sub(r"(?i)^(?:TOI|CTOI|KOI)[-\s]+(?:TOI[-\s]+)?[\d.]+:\s*(?:no disposition,\s*)?(?:PC,\s*)?(?:note:\s*)?", "", w)
    w = re.sub(r"(?i)^(?:Comments?|Notes?|Com|Rem|Disp):\s*", "", w)
    return re.sub(r"[^a-z0-9]", "", w.lower())[:60]


def against_findings(results, who, papers=()):
    """Deduplicated list of AGAINST findings (kind='AGAINST', source, where, number/value, words, answered_by, answered_rule).
    One finding = one entry, whichever signal ('this' or 'star') it was filed under; `where` lists all places."""
    by_key, order = {}, []

    def merge(src_id, src_name, item_id, url, it, signal, how, period=None):
        norm = _norm_against_words(it.get("words"))
        val_k = round(it["value"], 6) if isinstance(it.get("value"), float) else str(it.get("value"))
        for_sig = it.get("for_signal") or ""
        # Deduplicate same note/FPP/NFPP/paper doubt across mirrors regardless of signal ('this' vs 'star')
        key = (it.get("category"), str(val_k), norm, for_sig)
        place = f"{src_name}" + (f" ({url})" if url else "")
        if key in by_key:
            rec = by_key[key]
            if place not in rec["where"]:
                rec["where"].append(place)
            if src_id not in rec["sources"]:
                rec["sources"].append(src_id)
            if signal == "this" and rec.get("signal") != "this":
                rec["signal"] = "this"
            if period is not None and rec.get("period") is None:
                rec["period"] = period
            return
        entry = dict(kind="AGAINST", category=it["category"], source=src_id, source_name=src_name, sources=[src_id], where=[place],
                     id=item_id, url=url, value=it.get("value"), words=it["words"], signal=signal, how=how, period=period,
                     answered_by=it.get("answered_by"), answered_rule=it.get("answered_rule") or [])
        if for_sig:
            entry["for_signal"] = for_sig
        if it.get("answered_by") is None and it.get("unanswered_reason"):
            entry["unanswered_reason"] = it["unanswered_reason"]
        by_key[key] = entry
        order.append(entry)

    results, papers = _own_filter(results, papers)
    for s in results:
        if s.get("id") == "code":
            continue
        for h in s.get("hits", []):
            if not h.get("against"):
                continue
            items = h.get("against_items") or [dict(category="doubt", value=None, words=h.get("against_words") or "", answered_by=h.get("answered_by") or _answered_by_words(h.get("against_words")), answered_rule=list(DOUBT_CHECKS[_doubt_kind(h.get("against_words"))][1]))]
            src_name = h.get("title") if h.get("work") and h.get("title") else s.get("name")
            for it in items:
                merge(s.get("id"), src_name, h.get("id"), h.get("url"), it, h.get("signal"), h.get("how"), h.get("period"))
    for w in papers:
        for it in w.get("against_items") or []:
            merge("paper", w.get("title") or w.get("id"), w.get("id"), w.get("url"), it, "this", w.get("signal"), None)
    return order


CLAIM_POSITIVE = re.compile(r"(?i)\b(?:statistically\s+validat(?:ed|ion)|statistical\s+validation|validat(?:ed|ion)\s+of\s+(?:[\w-]+\s+){0,4}?(?:exo)?planets?|validat(?:ed|ion)\s+of\s+(?:[\w-]+\s+){0,4}?candidates?|validated\s+(?:tess\s+)?(?:exo)?planets?|newly\s+validated|source-reported\s+validations?|(?<!known\sTOIs\sor\s)(?<!TOI,\sCTOI,\s)confirmed\s+(?:exo)?planets?|claim_type\s*:\s*validation)\b")
CLAIM_NEGATION = re.compile(r"(?i)\b(?:un-?validated|not\s+(?:yet\s+)?(?:statistically\s+)?(?:validated|confirmed)|not\s+already\s+a\b[^.;]{0,50}\b(?:validated|confirmed)|without\s+validation|cannot\s+(?:consider\b[^.;]{0,50}|be\s+)validat\w*|failed?\s+to\s+validat\w*|not\s+able\s+to\s+(?:conclusively\s+)?validat\w*|excluded\s+from\s+(?:the\s+)?(?:validat\w*|catalog)|did\s+not\s+validat\w*|no\s+validation|pending\s+validation|vetted,?\s*not\s+validated|vetted[- ]only|\b0\s+validated\s+entries|downgrade_candidate|kill_(?:artifact|active_scoop|eb|fp|blend)|not\s+a\s+planet|false\s+positive)\b")
CANDIDATE_STATUS_RE = re.compile(r"(?i)(?:^|\n)\s*status\s*:\s*candidate\b|(?:^|\n)\s*kind\s*:\s*[^\n]*candidate")
KIND_VALIDATION_RE = re.compile(r"(?i)(?:^|\n)\s*kind\s*:\s*(?![^\n]*candidate)[^\n]*(?:validat|confirm)")
FRONT_VALIDATION_RE = re.compile(r"(?i)(?:^|\n)\s*(?:name|title|short_description|subtitle)\s*:[^\n]*(?:statistically\s+validat|statistical\s+validation|validated\s+(?:tess\s+)?(?:exo)?planets?|source-reported\s+validations?|\b\d+\s+validated\b|validation\s+of\b)")
SETTLED_ARCHIVES = frozenset({"nea_ps", "nea_comp", "nea_toi", "nea_koi", "nea_koi25", "nea_k2", "exofop_toi", "exofop_ctoi", "encyclopaedia", "raven", "eblm", "t16", "small_lists", "wasp", "around", "auto_fpp", "mission_tce"})


def _explicit_bool(d, *keys):
    """Return False if any key (matched without regard to case) is explicitly false/0/no, True if any key is explicitly true/1/yes, else None.
    Never conflates a missing/None field with False, and never uses Python falsy-or on booleans."""
    if not isinstance(d, dict):
        return None
    wanted = {k.lower() for k in keys}
    saw_true = False
    for dk, v in d.items():
        if str(dk).strip().lower() not in wanted or v is None:
            continue
        if isinstance(v, bool):
            if v is False:
                return False
            saw_true = True
            continue
        if isinstance(v, (int, float)):
            if v == 0:
                return False
            if v == 1:
                saw_true = True
            continue
        s = str(v).strip().lower()
        if s in ("false", "no", "0", "f", "n"):
            return False
        if s in ("true", "yes", "1", "t", "y"):
            saw_true = True
    return True if saw_true else None


def _skydex_slug_of(part):
    """Extract the Skydex finding slug from findings/<slug>.md or findings/code/<slug>/..."""
    p = str(part or "")
    m = re.match(r"^findings/(?:code/)?([^/]+?)(?:\.md)?(?:/|$)", p)
    return m[1].lower() if m else (Path(p).stem.lower() if p.endswith(".md") else "")


def _skydex_frontmatter_texts(slugs, shelf):
    """Read the leading chunks of findings/<slug>.md from skydex_files/index.sqlite when shelf is on disk."""
    out = {}
    if not slugs or shelf is None:
        return out
    p = Path(shelf.home)/"skydex_files/index.sqlite"
    if not p.is_file():
        return out
    db = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    try:
        for slug in slugs:
            row_texts = [r[0] for r in db.execute("SELECT row.text FROM row JOIN part ON part.id=row.part WHERE lower(part.name)=? ORDER BY row.id LIMIT 3", (f"findings/{slug}.md",))]
            if row_texts:
                out[slug] = "\n".join(row_texts)
    finally:
        db.close()
    return out


def _classify_claims(results, who, papers=(), shelf=None):
    """Split validation/confirmation claims into (claimed, needs_read) after filtering own works in one place.
    `claimed`: deposits, repositories, Skydex pages, or papers that safely claim THIS VERY SIGNAL (at P, P/2, or 2P).
    `needs_read`: hits/papers that must go to 'a person reads' (neither CLAIMED nor free) — e.g. multi-planet titles that cannot be read safely, or 'the same number' validation claims without a repeated period in the text."""
    results, papers = _own_filter(results, papers)
    out, seen = [], set()
    needs_read, seen_read = [], set()

    def add_read(h, s, why):
        title = str(h.get("title") or h.get("part") or h.get("id") or s.get("name") or "")
        url = h.get("url")
        rk = (str(url or ""), re.sub(r"[^a-z0-9]", "", title.lower())[:50], str(h.get("id") or ""))
        if rk in seen_read:
            return
        seen_read.add(rk)
        snippet = " ".join(str(h.get("says") or h.get("text") or "").split())[:2*AROUND]
        needs_read.append(dict(rank=0, what="READ", title=title, year=str(h.get("year") or "")[:4] or None, url=url, id=h.get("id"),
                               why=why, passages=[snippet] if snippet else [], needs_read=True))

    # Collect frontmatter text per Skydex/.md slug from both hits in results and (when present) skydex_files/index.sqlite
    md_texts = {}
    all_skydex_slugs = set()
    for s in results:
        sid = s.get("id") or ""
        for h in s.get("hits", []):
            p = str(h.get("part") or "")
            slug = _skydex_slug_of(p)
            if p.endswith(".md") and slug:
                md_texts[slug] = (md_texts.get(slug, "") + "\n" + str(h.get("text") or "")).strip()
            if sid == "skydex_files" and slug:
                all_skydex_slugs.add(slug)
    for slug, ftxt in _skydex_frontmatter_texts(all_skydex_slugs, shelf).items():
        md_texts[slug] = (ftxt + "\n" + md_texts.get(slug, "")).strip()
    candidate_only_slugs, validated_slugs, disagree_slugs = set(), set(), {}
    for slug, ftxt in md_texts.items():
        has_cand = bool(CANDIDATE_STATUS_RE.search(ftxt))
        has_val = bool(KIND_VALIDATION_RE.search(ftxt) or FRONT_VALIDATION_RE.search(ftxt))
        if has_cand and has_val:
            disagree_slugs[slug] = "frontmatter says candidate while kind/title says statistical validation"
        elif has_cand:
            candidate_only_slugs.add(slug)
        elif has_val:
            validated_slugs.add(slug)
    # Signals explicitly marked statistically_validated=False / validated=False in a slug's structured table (e.g. catalog.csv) are NOT claimed by its companion .md either
    unvalidated_in_slug = set()
    for s in results:
        for h in s.get("hits", []):
            d0 = h.get("data")
            if h.get("signal") == "this" and d0 and _explicit_bool(d0, "statistically_validated", "validated") is False:
                slug0 = _skydex_slug_of(h.get("part"))
                p0 = h.get("period")
                if p0 is None and means_a_period(h):
                    pm0 = re.search(r"gives ([\d.]+) days", str(h.get("how") or ""))
                    p0 = float(pm0[1]) if pm0 else None
                if slug0 and p0 is not None:
                    unvalidated_in_slug.add((slug0, round(p0, 2)))

    for s in results:
        sid = s.get("id") or ""
        if sid in SETTLED_ARCHIVES or sid.startswith(("viz_", "vizier_", "koa_", "neid_", "eso", "dace", "tng", "cadc", "gemini", "sophie", "elodie", "exofop")):
            continue
        for h in s.get("hits", []):
            if h.get("signal") != "this" or h.get("against"):
                continue
            how = str(h.get("how") or "")
            p_val = h.get("period")
            if p_val is None:
                if means_a_period(h):
                    pm = re.search(r"gives ([\d.]+) days", how)
                    p_val = float(pm[1]) if pm else None
                elif how == "the same number":
                    sp = said_period(str(h.get("text") or ""), who)
                    p_val = float(sp.split()[0]) if sp else None
            same_number_no_period = (p_val is None and how == "the same number")
            if p_val is None and not same_number_no_period:
                continue
            d = h.get("data") or {}
            # Stellar-parameter verification rows (STAR.*), failed rubric rows, and rows explicitly marked validated=False/0 are NOT claims
            if str(d.get("target_id") or "").upper().startswith("STAR.") or str(d.get("outcome") or "").lower() == "fail":
                continue
            row_val = _explicit_bool(d, "statistically_validated", "validated")
            if row_val is False:
                continue
            slug = _skydex_slug_of(h.get("part"))
            if p_val is not None and slug and (slug, round(p_val, 2)) in unvalidated_in_slug:
                continue
            title = str(h.get("title") or "")
            text = str(h.get("text") or "")
            part = str(h.get("part") or "")
            part_low = part.lower()
            if any(x in part_low for x in ("vet_table", "nsfp", "rejected", "failed", "unvalidated")):
                continue
            if CLAIM_NEGATION.search(title):
                continue
            sents = [st for st in _sentences_of(text) if _names_ours(st, who)]
            if sents and any(CLAIM_NEGATION.search(st) for st in sents):
                continue
            if not sents and CLAIM_NEGATION.search(text):
                continue
            mp_title = _title_planet_verdict(title, who, h)
            if mp_title == ("AMBIGUOUS", None):
                add_read(h, s, "title names multiple planets of this star with a validation claim — a person must read it")
                continue
            slug = _skydex_slug_of(part)
            verdict_val = " ".join(str(d.get(k) or "") for k in ("redteam_verdict", "verdict", "status", "disposition", "claim_type", "class"))
            row_claims = (row_val is True) or bool(
                re.search(r"(?i)\b(?:validated|confirmed|keep_gold|keep_multi|vp)\b", verdict_val)
                and (slug in validated_slugs or slug in disagree_slugs or re.search(r"(?i)validat|confirm|keep_gold|keep_multi", f"{title} {text[:400]}"))
            )
            mixed_title = bool(re.search(r"(?i)\bvett(?:ed|ing)\b|\bcatalog(?:ue)?\b|\bsurvey\b|\bsearch\b|\bsample\b", title))
            named_or_counted = bool(any(n[0] in who["keys"] for n in names_in(title))) or bool(re.search(r"(?i)\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|\d{1,3})\b", title))
            sent_claims, ambig_sent = False, False
            for st in sents:
                mp_st = _title_planet_verdict(st, who, h)
                if mp_st == ("AMBIGUOUS", None):
                    ambig_sent = True
                elif mp_st is not None:
                    if mp_st[1] in ("VALIDATED", "CONFIRMED"):
                        sent_claims = True
                elif CLAIM_POSITIVE.search(st):
                    sent_claims = True
            if mp_title is not None:
                title_claims = mp_title[1] in ("VALIDATED", "CONFIRMED")
            else:
                title_claims = bool(CLAIM_POSITIVE.search(title)) and not mixed_title and named_or_counted
            text_val = bool(KIND_VALIDATION_RE.search(text) or FRONT_VALIDATION_RE.search(text))
            md_claims = bool(part.endswith(".md") and (text_val or slug in validated_slugs or slug in disagree_slugs))
            what_claims = h.get("what") in ("VALIDATED", "CONFIRMED") and not (mp_title is not None and mp_title[1] not in ("VALIDATED", "CONFIRMED"))
            is_claim = (
                what_claims
                or row_claims
                or sent_claims
                or title_claims
                or md_claims
            )
            row_says_cand = str(d.get("status") or "").strip().lower() == "candidate" or "candidate" in str(d.get("kind") or "").lower()
            text_says_cand = bool(CANDIDATE_STATUS_RE.search(text))
            disagree_note = ""
            if slug in candidate_only_slugs:
                if row_claims:
                    disagree_note = "page frontmatter says candidate while row says validated"
                else:
                    continue
            elif slug in disagree_slugs:
                disagree_note = disagree_slugs[slug]
            if row_says_cand or text_says_cand:
                if is_claim:
                    disagree_note = disagree_note or "signs disagree: candidate status alongside validation/confirmation claim"
                else:
                    continue
            if not is_claim:
                if ambig_sent:
                    add_read(h, s, "text names multiple planets of this star with a validation claim — a person must read it")
                continue
            if same_number_no_period:
                add_read(h, s, "names this signal number with a validation claim, without repeating the period — a person must read it")
                continue
            by, when = public_date(h, s, shelf)
            where = s.get("name") or sid
            zmatch = re.search(r"(?:zenodo\.|records/)(\d{5,})", str(h.get("url") or h.get("id") or part))
            if zmatch:
                where = f"Zenodo {zmatch[1]}"
            elif sid in ("skydex", "skydex_files"):
                where = f"Skydex ({part or h.get('id')})"
            dedup = (zmatch[1] if zmatch else re.sub(r"[^a-z0-9]", "", (title or part or str(h.get("id"))).lower())[:50], round(p_val, 2))
            if dedup in seen:
                continue
            seen.add(dedup)
            words = f"{title or part}: claimed validated/confirmed ({how})"
            if disagree_note:
                words += f"; signs disagree ({disagree_note} — a person should read it)"
            entry = dict(
                kind="CLAIMED", who=by or "unknown", where=where, when=str(when)[:10] if when else str(h.get("year") or ""),
                title=title or part or str(h.get("id")), url=h.get("url"), source=sid, id=h.get("id"),
                period=p_val, how=how, words=words[:300],
            )
            if disagree_note:
                entry["disagrees"] = disagree_note
            out.append(entry)
    for w in papers:
        if _title_planet_verdict(str(w.get("title") or ""), who) == ("AMBIGUOUS", None):
            add_read(w, dict(name="paper"), "title names multiple planets of this star with a validation claim — a person must read it")
    return out, needs_read


def claimed_findings(results, who, papers=(), shelf=None):
    """Deposits, repositories, Skydex pages, or papers that claim THIS VERY SIGNAL (at P, P/2, or 2P) is validated or confirmed.
    Comes strictly from what the page/row says (status, kind, validated yes/no), NEVER from a word in a file name.
    When frontmatter/row signs disagree (e.g. status: candidate alongside kind: exoplanet-statistical-validations or a validation title/row), keeps the claim and says so explicitly so a person reads it."""
    return _classify_claims(results, who, papers=papers, shelf=shelf)[0]


def _is_odds_row(hit, source):
    """True if this hit is from one of the refereed FPP/NFPP/vetting-score tables."""
    if (source or {}).get("id") == "viz_odds":
        return True
    part = str(hit.get("part") or hit.get("id") or "").removesuffix(".tsv")
    says = str(hit.get("says") or "")
    return any(t == part or t in says for t in ODDS_TABLES)


def _row_against(hit, source):
    """(speaks_against, note) from JUDGED_BY only (hard/weak against words or classifier score < 0.5)."""
    spec = judged_by(hit, source)
    if not spec:
        return False, None
    who, col, odds, bad, _, weak = spec
    d = hit.get("data") if isinstance(hit.get("data"), dict) else {}
    val = " ".join(str(d.get(col) or "").split()).lower() if col else ""
    if col == "role" and str(d.get("disposition")).startswith("binflag=1"):
        return True, hit["says"]    # retained candidate, with an explicit warning
    hit_bad = bool((not col and (bad or weak)) or (val and val in (*bad, *weak)))
    low = who in ("PROGRAM", "ODDS") and any(k.lower().startswith(("escore", "score")) and (v := number(d.get(k))) is not None and v < .5 for k in odds)
    if not (hit_bad or low):
        return False, None
    extra = f" ({weak[0]})" if not col and weak else ""
    return True, f"{'classifier note (not follow-up): ' if who in ('PROGRAM', 'ODDS') else ''}{hit.get('says')}{extra}"


def duplicate_names(who):
    """Only a verified duplicate can supply another name for this host."""
    related = who.get("related", ()) if isinstance(who, dict) else ()    # a public record gives the name of its star alone
    return {link["name"]: link["names"] for link in related if link.get("relation") == "duplicate"}


def _reading_target(hit, who):
    """Return the host for normal weighing, including verified aliases, or None for a neighbour."""
    target = hit.get("related_target")
    if not target:
        return who
    if names := duplicate_names(who).get(target):
        return dict(who, keys=who["keys"] | keys_of(names))


def weigh(hit, source, who):
    """The class of a hit: CONFIRMED, VALIDATED, FALSE POSITIVE, CANDIDATE, OTHER PLANET, OBSERVED or MENTION, and whether it is about this signal."""
    hit = dict(hit)
    if source["id"] == "around":    # compared by the period with its errors already
        return dict(hit, **(dict(against=True, against_words=hit["says"], answered_by=DOUBT_CHECKS["fpp"][0], against_items=[dict(category="fpp", value=None, words=hit["says"], answered_by=DOUBT_CHECKS["fpp"][0], answered_rule=list(DOUBT_CHECKS["fpp"][1]))]) if hit["what"] == "MENTION" else {}))
    who = _reading_target(hit, who)
    if who is None:
        return dict(hit, signal="star", what="MENTION", how=f"separate search for {hit['related_target']}, check the origin of the signal")
    if source.get("says") and "what" not in hit:
        try:
            hit["what"], hit["says"] = source["says"](hit.get("data") or {}, hit)
        except Exception as exc:    # a row that cannot be understood is still a hit
            hit["what"], hit["says"] = "MENTION", f"not understood ({type(exc).__name__})"
    hit.setdefault("what", "MENTION")
    if source["id"].startswith("vizier_"):
        hit["what"], hit["says"] = vizier_says(hit)
    d = hit.get("data") or {}
    if source["id"] in ("exofop_ctoi", "exofop_toi"):
        d_clean = {k: v for k, v in d.items() if k.strip().lower() in EXOFOP_CSV_ALLOW and v not in ("", None)}
        hit["data"] = d_clean
        hit["text"] = " ; ".join(f"{k}={v}" for k, v in d_clean.items())
        d = d_clean
        refs = citations_in(" ".join(str(d.get(k) or "") for k in ("Paper", "Notes", "Comments")))
        if refs:
            hit["references"] = refs
        dt, precision, field = listing_dates.exofop_day(d, source["id"] == "exofop_ctoi")
        hit.update(date=dt or None, precision=precision, date_source=field)
    elif source["id"] == "nea_toi" and d.get("toi_created"):
        hit.setdefault("date", str(d["toi_created"])[:10])
    if "table not read, look at the paper" in str(hit.get("text") or ""):
        hit["period"] = None
        hit["says"] = "table not read, look at the paper"
    signal, how = about(hit, who, single_ok=_is_odds_row(hit, source))
    if signal == "star" and hit["what"] != "OBSERVED" and not hit.get("period") and "table not read, look at the paper" not in str(hit.get("text") or ""):
        seen = said_of_it(hit.get("title") or "", str(hit.get("text") or ""), who)
        if seen:
            signal, how = "this", "its text gives "+seen
    row_bad, row_note = _row_against(hit, source)
    check_against = signal != "other" and hit["what"] not in ("FALSE POSITIVE", "OTHER PLANET") and (hit["what"] != "OBSERVED" or hit.get("section") == "stellar_companions") and (signal == "this" or source["id"].startswith("exofop") or bool(hit.get("work") and not who.get("planet") and hit.get("planets")))
    items = against_items(hit, source, who, signal, how) if check_against else []
    words = "; ".join(x["words"] for x in items)[:500] or None
    speaks_against = bool(row_bad or words)
    claim = title_says(hit.get("title") or "", who)
    if hit["what"] == "MENTION" and claim and not speaks_against:
        hit["what"], hit["says"] = claim, hit.get("says") or BY_TITLE
        label = about(dict(planets=sorted({n[1] for n in names_in(hit["title"]) if n[0] in who["keys"] and n[1]}), period=None), who)[0] == "this" or said_period(hit["title"], who)
        if signal == "this" and not label and (source.get("kind") == "list" or other_period(hit.get("text"), who)):
            signal, how = "star", f"{how}, but a reader has to say whether the title means this planet"
    elif hit["what"] == "MENTION" and signal == "this" and hit.get("period") and source["id"] != "code" and not source["id"].startswith("vizier_") and not speaks_against:
        hit["what"], hit["raised"] = "CANDIDATE", True    # nobody says that it is one. A row about the star has its period
    if hit["what"] == "FALSE POSITIVE" and hit.get("other_number") and hit.get("by") == "place":    # the same dip was once taken for one of the star beside it. That this was wrong says nothing against this star
        hit.update(what="MENTION", says=f"{hit.get('says') or 'a false positive'}, but for {hit['other_number']}, {hit.get('arcsec')} arcsec away, in whose light the same dip was found")
    if signal == "other" and hit["what"] in ("CONFIRMED", "VALIDATED", "CANDIDATE", "FALSE POSITIVE"):
        hit["was"], hit["what"] = hit["what"], "OTHER PLANET"
    if row_note and signal == "this" and hit["what"] not in ("CONFIRMED", "VALIDATED", "FALSE POSITIVE", "OBSERVED", "OTHER PLANET"):
        if not words:
            words = row_note
            items = [dict(category="doubt", value=None, words=row_note, answered_by=None, answered_rule=[])]
        elif row_note.startswith("classifier note") and not words.startswith("classifier note"):
            words = f"classifier note (not follow-up): {words}"
    title = f"{hit.get('title') or ''} {hit.get('says') or ''}"
    if not words and signal == "this" and hit["what"] in ("MENTION", "CANDIDATE") and re.search(r"(?i)eclipsing binar", title) and not re.search(r"(?i)planet", title):    # such a list holds planets too, whose transits look the same to a program. But a reader has to know that it stands there. TOI-1765
        words = f"it stands in a catalogue of eclipsing binaries: {hit.get('title') or hit.get('says')}"
        items = [dict(category="eb_catalogue", value=None, words=words, answered_by=DOUBT_CHECKS["eb_catalogue"][0], answered_rule=list(DOUBT_CHECKS["eb_catalogue"][1]))]
    ans = next((x["answered_by"] for x in items if x.get("answered_by")), None) if items else None
    return dict(hit, signal=signal, how=how, **(dict(against=True, against_words=words, against_items=items, answered_by=ans) if words else {}))


def other_period(text, who):
    """Does a text give periods of other planets as well?"""
    return any(all(abs(float(m[1])/q-1) > .01 for q in who["periods"]) for m in re.finditer(r"(?<![\d.])(\d{1,4}\.\d+)\s*-?\s*(?:d\b|days?\b)", text or "") if float(m[1]) > .2)


def said_period(text, who, allow_alias=False, in_table=False):
    """Does a text give the period of this candidate (at P, and with allow_alias also at P/2 and 2P)?"""
    ratios = ((1, ""), (.5, " (half the period)"), (2, " (twice the period)")) if allow_alias else ((1, ""),)
    for r, suffix in ratios:
        for m in re.finditer(r"(?<![\d.])(\d{1,4}\.\d+)(?!\d)(\s*-?\s*(?:d\b|days?\b))?", text or ""):
            val = float(m[1])
            digits = len(m[1].replace(".", "").lstrip("0"))
            for q in who.get("periods") or []:
                tol = (.001 if digits > 3 else .004) if r == 1 and not in_table else (.003 if digits > 3 else .005)
                if abs(val/q/r-1) < tol and (digits > 3 or digits > 2 and (m[2] or in_table)):
                    return f"{m[1]} days{suffix}"
    return None


ROW = re.compile(r"\]\s*,\s*\[|\}\s*,\s*\{|</tr>|\\\\\s*\n|\n\s*\n")    # where a row of a table or a paragraph ends
CELLS = re.compile(r"[,;|\t&]|\s{2,}")


def said_of_it(title, text, who):
    """Does a text give the period of this candidate (at P, P/2, or 2P), and mean this star? The number counts if the star is named in the same row of a table, sentence or paragraph, or if the title names this star and no other."""
    its = lambda some: [n for n in names_in(some) if n[0] in who["keys"]]
    alone = its(title) and not [n for n in names_in(title) if n[0] not in who["keys"] and not n[0].startswith("# ")]
    if said_period(title, who, allow_alias=True) and its(title):
        return said_period(title, who, allow_alias=True)
    at, pieces = 0, []
    for m in [*ROW.finditer(text), None]:
        pieces.append(text[at:m.start() if m else len(text)])
        at = m.end() if m else 0
    where = [i for i, piece in enumerate(pieces) if said_period(piece, who, allow_alias=True, in_table=True)]
    for i in where:
        is_tbl = sum(len(CELLS.findall(x)) > 1 for x in pieces[i].split("\n")) > 1 or "\n" not in pieces[i].strip() and len(CELLS.findall(pieces[i])) >= 2
        for line in pieces[i].split("\n") if sum(len(CELLS.findall(x)) > 1 for x in pieces[i].split("\n")) > 1 else [pieces[i]]:
            seen = said_period(line, who, allow_alias=True, in_table=is_tbl)
            if seen and (alone or any(said_period(line[max(0, a-AROUND):b+AROUND], who, allow_alias=True, in_table=is_tbl) for _, _, a, b in its(line))):
                return seen
    cell = lambda piece: "\n" not in piece.strip() and not re.search(r"[a-z]\s+[a-z]{2,}", piece)    # no sentence
    lone = [i for i in where if cell(pieces[i])]
    for i in lone:
        k = i
        while k > 0 and "\n" not in pieces[k-1].strip() and not re.search(r"[\[{]", pieces[k-1]) and sum(map(len, pieces[k-1:i])) < AROUND:
            k -= 1
            found = names_in(pieces[k])
            if any(not n[0].startswith("# ") for n in found):
                if its(pieces[k]) and cell(pieces[k]):
                    return said_period(pieces[i], who, allow_alias=True, in_table=True)
                break
    def body(piece):
        some = [x.strip() for x in piece.split("\n") if x.strip()]
        while some and (not re.search(r"\d", some[0]) or re.match(r"(?i)^table\s+\w+", some[0])):
            some = some[1:]
        return some
    for i in (i for i in where if i not in lone):
        lines = body(pieces[i])
        for n, x in enumerate(lines):
            if len(lines) > 2 and said_period(x, who, allow_alias=True, in_table=True):
                k = i
                while k > 0 and sum(map(len, pieces[k:i])) < 12000:
                    k -= 1
                    names = body(pieces[k])
                    if len(names) >= len(lines) and (its(names[n]) or its(names[len(names)-len(lines)+n])):
                        return said_period(x, who, allow_alias=True, in_table=True)
    return None


def _local_paper_text(arx, home=None, doi=None):
    """Find a locally cached PDF .txt by arXiv ID or DOI under `home/texts` or `home.parent/sources` (no network, no hand-fed paths)."""
    h, cands = (Path(home) if home else HOME), []
    if arx:
        u = re.sub(r"[^A-Za-z0-9]+", "_", str(arx).strip()).strip("_")
        cands += [h/"texts"/f"arXiv_{u}.txt", h/"texts"/f"10_48550_arxiv_{u}.txt", h.parent/"sources"/f"10_48550_arxiv_{u}.txt", h.parent/"sources"/f"arXiv_{u}.txt"]
    if doi:
        d = re.sub(r"[^A-Za-z0-9]+", "_", re.sub(r"(?i)^https?://(?:dx\.)?doi\.org/", "", str(doi).strip())).strip("_")
        if d:
            cands += [h/"texts"/f"{d}.txt", h.parent/"sources"/f"{d}.txt", h/"texts"/f"{d.lower()}.txt", h.parent/"sources"/f"{d.lower()}.txt"]
    return next((p for p in cands if p.is_file()), None)


def _paper_needs_open(w):
    """True if a paper's full text was capped, unfetched, failed to load, or is known only by DOI/title without read passages."""
    if not isinstance(w, dict):
        return False
    rd = str(w.get("read") or "").strip().lower()
    if rd == "full text":
        return False
    if any(tok in rd for tok in ("not fetched", "too many", "time was up", "did not come", "could not be read", "not cached")):
        return True
    if w.get("seen") is not False and not (w.get("passages") or ()) and (w.get("doi") or w.get("title") or w.get("id")):
        return True
    return False


def key_of(hit):
    doi = str(hit.get("doi") or "").lower()
    no = hit.get("arxiv") or arxiv_of(doi)
    return "arXiv:"+no if no else doi or re.sub(r"[^a-z0-9]+", " ", str(hit.get("title")).lower()).strip()


def gathered(results):
    """Every paper once, however many sources found it. The same number, the same DOI or the same long title is the same paper. Includes papers named in ExoFOP notes."""
    out, titles, dois = {}, {}, {}

    def put_work(h, sname):
        key, title = key_of(h), re.sub(r"[^a-z0-9]+", "", re.sub(r"<[^>]+>", "", str(h.get("title"))).lower())
        key = titles.setdefault(title, key) if len(title) > 25 else key
        key = dois.setdefault(str(h["doi"]).lower(), key) if h.get("doi") else key
        w = out.setdefault(key, dict(id=key, title=re.sub(r"<[^>]+>", "", h.get("title") or ""), year=h.get("year"), url=h.get("url"), doi=None, arxiv=None, found_by=[], text="", seen=False, subject=h.get("subject") or "", rows=[], bibcode=None))
        w["found_by"] = sorted(set(w["found_by"]) | {sname})
        w["arxiv"], w["doi"] = w["arxiv"] or h.get("arxiv") or arxiv_of(h.get("doi")), w["doi"] or h.get("doi")
        w["bibcode"] = w["bibcode"] or h.get("bibcode")
        if h.get("row_text"):
            if h["row_text"] not in [r["text"] for r in w["rows"]]:
                w["rows"].append(dict(**({"related_target": h["related_target"]} if h.get("related_target") else {}), text=h["row_text"], data=h.get("data"), kind=h.get("row_kind"), what=h.get("what"), signal=h.get("signal"), says=h.get("says")))
        else:
            w["text"] = max(w["text"], h.get("text") or "", key=len)
        w["seen"] = w["seen"] or h.get("by") in ("name", "a name") or bool(h.get("row_text")) or bool(h.get("from_exofop_note"))

    for s in results:
        for h in s["hits"]:
            if h.get("work"):
                put_work(h, s["name"])
            for ref in h.get("references") or ():
                put_work(dict(ref, text=h.get("says") or "", from_exofop_note=True, work=True), s["name"])
    return out


def full_text(work, net, shelf):
    """(the text, what it is). The text is kept, so that a paper is fetched once for all stars."""
    folder = HOME/"texts"
    folder.mkdir(parents=True, exist_ok=True)
    kept = folder/(re.sub(r"[^A-Za-z0-9]+", "_", work["id"])[:120]+".txt")
    if kept.is_file() and time.time()-kept.stat().st_mtime < 30*86400:
        return kept.read_text(errors="replace"), "full text"
    record = re.search(r"zenodo\.(\d+)", str(work["doi"]))
    if record:
        text = shelf_text(shelf, record[1])
        if text is None and net is not None:
            try:
                notes, parts = [], []
                for part in deposits(records=[record[1]])(net, lambda n, m: False, notes, {}):
                    parts.append(f"\n--- {part['name']} ---\n{flat(part['name'], part['raw'])}")
                text = "".join(parts)
            except (ValueError, OSError) as exc:
                return "", f"the files of the deposit did not come ({str(exc)[:80]})"
        if text is not None:
            kept.write_text(text)
            return text, "full text"
        return "", "not cached locally"
    local_p = _local_paper_text(work.get("arxiv"), shelf.home.parent if isinstance(shelf, Shelf) else HOME, doi=work.get("doi"))
    if local_p is not None:
        return local_p.read_text(errors="replace"), "full text"
    if not work["arxiv"]:
        return "", "no open text was looked for"
    text = shelf_text(shelf, "text/"+work["arxiv"].replace("/", "_"), "papers_arxiv")
    if text:
        return text, "full text"
    if net is None:
        return "", "not cached locally"
    done, body = net.bring(dict(question("https://arxiv.org/pdf/{n}", n=work["arxiv"]), unsaved=True, timeout=60, tries=2), "paper")
    if body is None or body[:5] != b"%PDF-":
        return "", f"the text did not come ({done['error'] or 'no PDF'})"
    text = with_names(cited.text_of(body).decode(errors="replace"), f"{work.get('title') or ''} {work.get('text') or ''}")
    if not any(n[0] in work["keys"] for n in names_in(text)):
        done, body = net.bring(dict(question("https://arxiv.org/e-print/{n}", n=work["arxiv"]), unsaved=True, timeout=60, tries=2), "paper")
        if body:
            text += "\n\n"+cited.TYPED+"\n"+with_names(flat("source.tar.gz", body), f"{work.get('title') or ''} {work.get('text') or ''}")
    kept.write_text(strip_emails(text))
    return strip_emails(text), "full text"


def flat(name, raw):
    """All text in a file, also in an archive, without a word of it being run."""
    end = name.lower().rsplit(".", 1)[-1]
    try:
        if raw[:5] == b"%PDF-":
            return cited.text_of(raw).decode(errors="replace")
        if raw[:4] == b"PK\x03\x04":
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                return "\n".join(flat(m.filename, z.read(m)) for m in z.infolist() if m.file_size < SMALL/2 and m.filename.lower().rsplit(".", 1)[-1] in TEXT | {"pdf"})
        if raw[:2] == b"\x1f\x8b":
            with gzip.open(io.BytesIO(raw)) as f:
                raw = f.read(LARGE)
            if raw[257:262] == b"ustar":
                with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as t:
                    return "\n".join(t.extractfile(m).read().decode(errors="replace") for m in t if m.isfile() and m.size < SMALL and m.name.lower().rsplit(".", 1)[-1] in TEXT)
    except (OSError, ValueError, EOFError, subprocess.SubprocessError, zipfile.BadZipFile, tarfile.TarError, zlib.error, RuntimeError, NotImplementedError):
        return ""
    return raw.decode(errors="replace") if end not in PACKED and b"\0" not in raw[:4000] else ""


def shelf_text(shelf, record, which="zenodo_files"):
    """All passages/rows from a deposit or paper kept on shelf (no LIMIT), including CSV header when present."""
    path = _shelf_lists_dir(shelf)/which/"index.sqlite"
    if not path.is_file():
        return None
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = db.execute("SELECT row.place, head, text FROM row JOIN part ON part.id=row.part WHERE part.name GLOB ? ORDER BY row.id", (record+("/*" if which == "zenodo_files" else ".txt"),)).fetchall()
    finally:
        db.close()
    return "\n".join((f"{p} [{h[1:]}]: {t}" if h and h != "json" and not str(h).startswith("table:") else f"{p}: {t}") for p, h, t in rows) or None


def quotes(text, who, most=None, name="text"):
    """Whole pages (plus the page before, whole) for PDF text; whole table environments or whole paragraphs for LaTeX/HTML/plain text;
    searches BOTH PDF and cited.TYPED LaTeX fallback. Returns ONE hit per paper (split into <=12,000-word parts only if needed; never cuts)."""
    keys = set(who.get("keys") or ())
    if not text or not keys:
        return [], 0
    pdf_part, has_tex, tex_part = text.partition(cited.TYPED)
    chunks = []
    if "\x0c" in pdf_part:
        raw_pages = pdf_part.split("\x0c")
        tag_pages = with_names(pdf_part, pdf_part[:3000]).split("\x0c")
        if len(tag_pages) != len(raw_pages):
            tag_pages = [with_names(p, pdf_part[:3000]) for p in raw_pages]
        matched = {i for i, tp in enumerate(tag_pages) if _has_star(tp, keys) or _has_star(raw_pages[i], keys)}
        keep = sorted({j for i in matched for j in ((i-1, i) if i > 0 else (i,))})
        for j in keep:
            if raw_pages[j].strip():
                chunks.append(f"[Page {j+1}]\n{raw_pages[j].strip()}")
    elif pdf_part.strip():
        chunks.extend(_extract_nonpdf(pdf_part, with_names(pdf_part, pdf_part[:3000]), keys))
    if has_tex and tex_part.strip():
        tex_chunks = _extract_nonpdf(tex_part, with_names(tex_part, pdf_part[:3000] + "\n" + tex_part[:3000]), keys)
        chunks.extend(f"[LaTeX]\n{c}" for c in tex_chunks)
    parts = _pack_parts(chunks)
    made = [dict(text=p, kind="pages", place=name) for p in parts]
    return (made[:most] if most is not None else made), len(made)


def _linked_quotes(text, who, place, passages):
    """Use the same per-star search and attribution in both reading paths."""
    count = 0
    for star in _other_searches(who):
        extra, n = quotes(text, star, name=place)
        count += n
        for q in extra:
            if q not in passages:
                passages.append(dict(q, related_target=star["name"]))
    return count


def read_papers(results, who, net, shelf, most=None):
    """Fetch full text of EVERY arXiv and Zenodo paper naming the star, with no silent count or wall-clock cap.
    If an explicit `most` cap is passed or a fetch fails, the paper's `read` state records why so `build_bundle` puts it into `needs_open`."""
    papers = list(gathered(results).values())
    fetch = [w for w in papers if w["arxiv"] or "zenodo." in str(w["doi"])]
    if most is not None:
        fetch = fetch[:most]

    def one(w):
        try:
            local_p = _local_paper_text(w.get("arxiv"), shelf.home.parent if isinstance(shelf, Shelf) else HOME, doi=w.get("doi"))
            shelved = local_p.read_text(errors="replace") if local_p else (w["arxiv"] and shelf_text(shelf, "text/"+w["arxiv"].replace("/", "_"), "papers_arxiv"))
            text, state = (shelved, "full text") if shelved else full_text(dict(w, keys=who["keys"]), net, shelf) if w in fetch else ("", "not fetched, because there are too many" if w["arxiv"] or "zenodo." in str(w["doi"]) else "no open text was looked for")
        except Exception as exc:
            text, state = "", f"the text could not be read ({type(exc).__name__})"
        text = strip_emails(text)
        found, count = quotes(text or w["title"]+"\n"+w["text"], who, name=f"text/{w['id']}")
        head, _ = quotes(w["title"]+"\n"+w["text"], who, name=f"abs/{w['id']}")
        all_p = list(found or head)
        count += _linked_quotes(text or w["title"]+"\n"+w["text"], who, f"text/{w['id']}", all_p)
        if w["rows"]:
            all_p = [dict(text=r["text"], kind="table", data=r.get("data"), **({"related_target": r["related_target"]} if r.get("related_target") else {})) for r in w["rows"]] + (all_p if who.get("related") else found or [])
        w.update(read=state, passages=scrub_obj(all_p), times=count, state="the name is in the text" if found else "the name is in the abstract" if head else "the star is in a table of it" if w["rows"] else "name not found in the text" if state == "full text" else "the text could not be searched")
        for q in w["passages"]:
            target = _reading_target(q, who)
            if target is None:
                q.update(period=None, planets=[])
                continue
            q["period"] = said_period(q["text"], target, allow_alias=True)
            q["planets"] = sorted({n[1] for n in names_in(q["text"]) if n[0] in target["keys"] and n[1]})
        w["claim"] = title_says(w["title"], who)
        w["signal"] = next((q["period"] for q in w["passages"] if q["period"]), None)
        p_against = []
        for q in w["passages"]:
            if q.get("period") or (who.get("planet") and who["planet"] in (q.get("planets") or [])) or (not who.get("planet") and q.get("planets")):
                sig = "this" if q.get("period") or (who.get("planet") and who["planet"] in (q.get("planets") or [])) else "star"
                p_against += against_items(dict(work=True, text=q["text"], title=w["title"], planets=q.get("planets")), dict(id="paper"), who, sig, q.get("period"))
        if p_against:
            w["against_items"] = p_against
        w.pop("text", None)
        return w
    with ThreadPoolExecutor(8) as pool:
        return list(pool.map(one, papers))


# ---- our own publications (known by record numbers and URLs from a list, NEVER by a name)
REGISTRY = (Path(os.environ["AUTOLAB_FROZEN"])/"registry.db" if os.environ.get("AUTOLAB_FROZEN")
            else Path.home()/"Projects/exoplanet.md/data/exoplanet_registry.db")


def _default_findings_dir():
    """Resolve the public findings repository folder from findings_folder or AUTOLAB_FINDINGS_FOLDER."""
    mine = own.settings()
    for cand in (mine.get("findings_folder"), os.environ.get("AUTOLAB_FINDINGS_FOLDER")):
        if cand and Path(cand).is_dir():
            return Path(cand)
    return None


def own_works(registry=None, findings_dir=None):
    """Record numbers (Zenodo IDs + concept IDs) and URLs (incl. Skydex batch pages) of our own publications,
    derived from the findings log and registry — never from a hardcoded list or author/creator names."""
    ids, urls, registry = set(), set(), registry or REGISTRY
    p = HOME/"own_works.json"
    if p.is_file():
        d = json.loads(p.read_text())
        ids, urls = set(map(str, d.get("zenodo", []))), set(map(str, d.get("urls", [])))
    mine = own.settings()
    if mine.get("findings"):
        urls.add(mine["findings"].rstrip("/"))
    fdir = Path(findings_dir) if findings_dir else _default_findings_dir()
    if fdir and fdir.is_dir():
        book = fdir/"log.jsonl"
        for line in book.read_text().splitlines() if book.is_file() else ():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("what") in ("batch", "published"):
                for fld in (ev.get("batch"), ev.get("star")):
                    m = re.fullmatch(r"batch-(\d+)", str(fld or "").strip())
                    if m:
                        urls.add(f"https://skydex.org/validated-planets-batch-{int(m[1]):03d}")
            for k in ("doi", "concept_doi", "concept", "doi_of_all_versions", "record", "conceptrecid", "url", "skydex"):
                val = str(ev.get(k) or "").strip()
                if not val:
                    continue
                if val.isdigit() and len(val) >= 5:
                    ids.add(val)
                else:
                    ids |= set(re.findall(r"(?:zenodo\.|records?/)(\d{5,})", val))
                    if val.lower().startswith("http") and ("skydex.org" in val.lower() or "github.com" in val.lower()):
                        urls.add(val.rstrip("/"))
        for zf in [*(fdir.glob("zenodo*.json")), *(fdir.glob("batches/*/zenodo*.json"))]:
            if zf.is_file():
                try:
                    zd = json.loads(zf.read_text())
                except ValueError:
                    continue
                if isinstance(zd, dict):
                    for k in ("record", "conceptrecid", "doi", "conceptdoi", "doi_of_all_versions"):
                        val = str(zd.get(k) or "").strip()
                        if val.isdigit() and len(val) >= 5:
                            ids.add(val)
                        else:
                            ids |= set(re.findall(r"(?:zenodo\.|records?/)(\d{5,})", val))
    if Path(registry).is_file():
        db = sqlite3.connect(f"file:{registry}?mode=ro", uri=True)
        try:
            for row in db.execute("select record_id, release_doi, concept_doi from zenodo_releases"):
                ids |= {m for x in row for m in re.findall(r"(\d{5,})$", str(x or ""))}
            for row in db.execute("select pr_url, live_url, zenodo_dois_json from skydex_submissions"):
                urls |= {str(x).rstrip("/") for x in row[:2] if x}
                ids |= set(re.findall(r"zenodo\.(\d{5,})", str(row[2] or "")))
        finally:
            db.close()
    # Link ONLY the record's own concept DOI (`all versions 10.5281/zenodo.XXXX`) from local zenodo shelf metadata
    zdb = HOME/"lists/zenodo_files.sqlite"
    if ids and zdb.is_file():
        try:
            db = sqlite3.connect(f"file:{zdb}?mode=ro", uri=True)
            try:
                for zid in list(ids):
                    for (txt,) in db.execute("SELECT text FROM row WHERE id LIKE ? LIMIT 5", (f"{zid}/%",)):
                        ids |= set(re.findall(r"all versions\s+10\.5281/zenodo\.(\d{5,})", str(txt or "")))
            finally:
                db.close()
        except sqlite3.Error:
            pass
    return ids, urls


def one_address(text):
    """GitHub renamed the owner of Skydex (macrogrants, now WoshuaJolk): both addresses are one place."""
    return re.sub(r"(?i)\b(?:macrogrants|woshuajolk)/skydex\b", "macrogrants/skydex", str(text or ""))


@lru_cache(1)
def _own_places(urls):
    """The addresses of our own publications, our repositories among them and the names of our pages on Skydex: the same for every entry that is compared."""
    urls = {one_address(u) for u in urls}
    homes = [u.lower() for u in urls if re.fullmatch(r"https://github\.com/[^/]+/[^/]+", u)]
    slugs = {u.lower().removeprefix("https://skydex.org/").strip("/") for u in urls if u.lower().startswith("https://skydex.org/")}
    return urls, homes, slugs and re.compile(rf"(?:^|/|skydex\.org/|findings/(?:code/)?)(?:{'|'.join(map(re.escape, slugs))})(?:-part-\d+)?(?:\.md|/|$|\s)")


def is_own(h, works):
    """Is this entry one of our own publications? Matched STRICTLY by the hit's own address/URL/record/concept ID or Skydex slug from the findings log — NEVER because its text/excerpt cites us."""
    ids, (urls, homes, pages) = works[0], _own_places(frozenset(works[1]))
    here = {one_address(h.get(k)).rstrip("/") for k in ("url", "id", "doi", "concept", "part")}
    for a in (h.get("addresses") or ()):
        if isinstance(a, dict):
            for k in ("url", "id", "part"):
                v = one_address(a.get(k)).rstrip("/")
                if v:
                    here.add(v)
    here.discard("")
    if here & urls:
        return True
    if any(m in ids for x in here for m in re.findall(r"(?:zenodo\.|records?/)(\d{5,})", x)):
        return True
    if any((m := re.match(r"(\d{5,})(?:/|$)", x)) and m[1] in ids for x in here):
        return True
    if any(x.lower().startswith(u+"/") for x in here for u in homes) or str(h.get("repository") or "").lower() in {u.removeprefix("https://github.com/") for u in homes}:
        return True
    # A Skydex submission can name its own deposit in the title. A citation in the body is not ownership.
    if any(re.fullmatch(r"https://github\.com/macrogrants/skydex/pull/\d+", x) for x in here):
        submitted = re.fullmatch(r"Add .+ \(Zenodo 10\.5281/zenodo\.(\d+)\)", h.get("title") or "")
        if submitted and submitted[1] in ids:
            return True
    return bool(pages) and any(pages.search(x.lower()) for x in here)


def _own_filter(results, papers=(), works=None):
    """Remove our own works (by record number / URL only) from results and papers."""
    works = own_works() if works is None else works
    f_res = [dict(s, hits=[h for h in s.get("hits", []) if not h.get("own_work") and not is_own(h, works)]) for s in results]
    f_pap = [w for w in (papers or ()) if not w.get("own_work") and not is_own(w, works)]
    return f_res, f_pap


# ---- one bundle per star, and one reader answer per star
ANSWER_STATUSES = ("claimed", "refuted", "doubted", "none")


def star_slug(name):
    """Canonical filename slug for a star (e.g. 'TOI-6276' -> 'toi6276', 'TIC 440769121' -> 'tic440769121')."""
    if isinstance(name, dict):
        name = name.get("name") or name.get("slug") or (f"TIC {name['tic']}" if name.get("tic") else "")
    base = re.sub(r"\.\d+$", "", str(name or "").strip())
    return re.sub(r"[^a-z0-9]+", "", base.lower()) or "star"


def signal_num(s):
    """Canonical two-digit signal number (e.g. '01', '91') from '1', '01', 'signal 01', or 'TOI-9.01'."""
    raw = str(s or "").strip()
    if not raw:
        return ""
    raw = re.sub(r"(?i)^signal\s+", "", raw).strip()
    if "." in raw:
        raw = raw.rsplit(".", 1)[-1].strip()
    return raw.zfill(2) if raw.isdigit() and len(raw) < 2 else raw


def _is_cut_exofop_note(text, says=""):
    """True when an ExoFOP observing note appears truncated (legacy csv.DictReader HTML-quote cut or 300/900-char slice)."""
    s = str(text or "").strip()
    if not s:
        return False
    if re.search(r"<(?:span|div|p|a|br|font)\b[^>]*$", s, re.I):
        return True
    if re.fullmatch(r"T0\d{7,10}", s):
        return True
    if s.endswith(("...", "…")):
        return True
    if len(s) in (300, 900) and not s.endswith((".", "!", "?", '"', ")")):
        return True
    if len(s) < 60 and ("<span" in s or "<div" in s) and ">" not in s:
        return True
    return False


def _cached_exofop_notes(rec, p_json, links=()):
    """Re-read full ExoFOP observing notes from cached raw response(s) under `rec/prior/` when available, else None."""
    files = []
    for q in (p_json or {}).get("queries") or ():
        if q.get("source") == "exofop_notes" and q.get("file") and not q.get("error"):
            for base in (rec/"prior", rec):
                cand = base/str(q["file"])
                if cand.is_file():
                    files.append(cand)
                    break
    if not files and (rec/"prior/raw").is_dir():
        files = sorted((rec/"prior/raw").glob("*_exofop_notes_star"))
    if not files:
        return None
    seen, out = set(), []
    for f in files:
        try:
            got = read_notes(f.read_bytes(), dict(url=str(f)))
        except Exception:
            continue
        for r in got.get("rows") or ():
            # read_notes builds the URL from the row's own TIC ID.
            key = (r.get("id"), r.get("text"))
            if links:
                tic = r["url"].rsplit("=", 1)[-1]
                key = (tic, *key)
                for link in links:
                    if link["tic"] == tic:
                        r["related_target"] = link["name"]
                        break
            if key not in seen:
                seen.add(key)
                out.append(scrub_obj(dict(r, source="exofop_notes", source_name="the observing notes of ExoFOP")))
    return out if out else None


@lru_cache(4)
def _digest(text):
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:16]


def hit_hash(text):
    """16-hex-char SHA-256 content hash of normalized excerpt text. A long text is worked out once and not for every finding about it."""
    return _digest(str(text or ""))


def format_hit_excerpt(hit, source_name=""):
    """Format one gathered hit as readable text: tables keep caption, header row and whole row; prose keeps words around the star name."""
    d = hit.get("data")
    tbl_h = str(hit.get("table_heading") or "").strip()
    title = str(hit.get("title") or "").strip()
    part = str(hit.get("part") or "").strip()
    text = str(hit.get("text") or "").strip()
    says = str(hit.get("says") or "").strip()
    if tbl_h and "\n" in text and not d:
        return text if tbl_h in text else tbl_h + "\n" + text
    if isinstance(d, dict) and d:
        cols = [(str(k).strip(), str(v).strip()) for k, v in d.items() if str(k).strip()]
        if cols:
            cap = " — ".join(x for x in dict.fromkeys(x for x in (tbl_h, title, part) if x)) or source_name
            hdr = " | ".join(k for k, _ in cols)
            row = " | ".join(v for _, v in cols)
            return f"Table: {cap}\n{hdr}\n{row}" if cap else f"{hdr}\n{row}"
    parts = []
    if tbl_h and tbl_h not in text:
        parts.append(tbl_h)
    if title and title not in text and title != source_name:
        parts.append(title)
    body = text or says or str(hit.get("id") or "")
    if says and says not in body and len(says) > 12:
        parts.append(says)
    if body and (not says or body not in says):
        parts.append(body)
    return "\n".join(parts).strip()


def _hit_address(hit, source_id):
    return {k: v for k, v in dict(
        source=source_id,
        id=str(hit.get("id") or ""),
        part=str(hit.get("part") or ""),
        url=str(hit.get("url") or ""),
        version=str(hit.get("sha256") or hit.get("version") or ""),
    ).items() if v}


def build_bundle(who, results, papers=(), signals=(), works=None, made_utc=None):
    """Build ONE reading bundle for a star from all gathered sources and paper passages.
    Nothing is typed, ranked away, cut off at six or dropped for its period. Exact copies share one hash with all addresses.
    Any unfetched/capped paper or truncated file goes by name into `needs_open` so the star stops until a reader opens it."""
    works, by_hash, order, own_hits, must_open = own_works() if works is None else works, {}, [], [], {}

    aliases = duplicate_names(who)

    def labelled(hit, text):
        target = hit.get("related_target")
        if not target or not who.get("related"):
            return text
        relation = "same star" if target in aliases else "check which star this concerns"
        label = f"Search for {target} — {relation}."
        if text.startswith("Table: "):
            # Keep the header and row in their original positions.
            return f"Table: {label} {text[7:]}"
        return f"{label}\n{text}"

    def add_entry(src_id, hit, excerpt, kind="prose"):
        excerpt = strip_emails(str(excerpt or "").strip())
        if not excerpt:
            return None
        if hit.get("own_work") or is_own(hit, works):
            own_hits.append(dict(source=src_id, id=hit.get("id"), url=hit.get("url"), title=hit.get("title")))
            return None
        h, addr = hit_hash(excerpt), _hit_address(hit, src_id)
        if h in by_hash:
            rec = by_hash[h]
            if src_id not in rec["sources"]: rec["sources"].append(src_id)
            if addr and addr not in rec["addresses"]: rec["addresses"].append(addr)
            rec["title"] = rec["title"] or str(hit.get("title") or "")
            rec["year"] = rec["year"] or str(hit.get("year") or "")
            return h
        rec = dict(hash=h, sources=[src_id], title=str(hit.get("title") or ""), year=str(hit.get("year") or ""), kind=kind, addresses=[addr] if addr else [], excerpt=excerpt)
        by_hash[h] = rec
        if kind == "table":
            # Keep the header and final cells together even for an unusually wide row.
            rec["shown"] = excerpt
        order.append(rec)
        return h

    for s in results or ():
        sid, sname = s.get("id") or "unknown", s.get("name") or s.get("id") or ""
        for hit in s.get("hits") or ():
            h_kind = "table" if (isinstance(hit.get("data"), dict) and hit.get("data")) or hit.get("table_heading") else "prose"
            eh = add_entry(sid, hit, labelled(hit, format_hit_excerpt(hit, sname)), h_kind)
            if eh and sid == "exofop_notes" and _is_cut_exofop_note(hit.get("text"), hit.get("says")):
                must_open[eh] = dict(hash=eh, name=f"exofop_notes:{hit.get('id') or eh}", url=str(hit.get("url") or ""), reason="ExoFOP observing note is cut off and full raw note is not in cache")
        for tr in s.get("truncated") or ():
            label = f"{sid}:{tr.get('file') or 'table'}"
            if th := add_entry(sid, dict(id=label, part=tr.get("file") or ""), f"{label} [truncated: kept {tr.get('kept')} of {tr.get('total')} rows]", "table"):
                must_open[th] = dict(hash=th, name=label, reason=f"truncated ({tr.get('kept')}/{tr.get('total')} rows)")
    for w in papers or ():
        if w.get("own_work") or is_own(w, works):
            own_hits.append(dict(source="paper", id=w.get("id"), url=w.get("url"), title=w.get("title")))
            continue
        label, ps, unfetched = str(w.get("title") or w.get("id") or w.get("url") or "unnamed paper").strip(), w.get("passages") or [], _paper_needs_open(w)
        if not ps or unfetched:
            sh = add_entry("paper", w, f"{label} ({w.get('year') or '-'}) [{w.get('read') or w.get('state') or 'no text'}]")
            if unfetched and sh:
                must_open[sh] = dict(hash=sh, name=label, url=str(w.get("url") or ""), reason=str(w.get("read") or "full text not read"))
        for q in ps:
            qtxt, qkind, qplace = (q.get("text"), q.get("kind", "prose"), q.get("place", "")) if isinstance(q, dict) else (str(q), "prose", "")
            w_hit = dict(w, part=qplace or w.get("id") or "")
            if qkind == "table" and isinstance(q, dict) and isinstance(q.get("data"), dict):
                qtxt = format_hit_excerpt(dict(w_hit, data=q["data"], text=qtxt), w.get("title") or "")
            elif w.get("title") and w["title"] not in str(qtxt):
                qtxt = f"{w['title']} ({w.get('year') or '-'})\n{qtxt}"
            add_entry("paper", w_hit, labelled(q, qtxt) if isinstance(q, dict) else qtxt, qkind)

    silent = [dict(id=s.get("id"), name=s.get("name"), archive=s.get("archive"), must=bool(s.get("must", True)), state=s.get("state"), reason=s.get("reason") or "") for s in vd.silent_sources(results or ())]
    star_name = who.get("name") or (f"TIC {who['tic']}" if who.get("tic") else "unknown")
    star = dict(name=star_name, tic=who.get("tic"), ra=star_pos(who)[0], dec=star_pos(who)[1], names=list(who.get("names") or []), keys=sorted(who.get("keys") or ()))
    if aliases:
        for names in aliases.values():
            star["names"].extend(n for n in names if n not in star["names"])
        star["keys"] = sorted(set(star["keys"]) | keys_of(star["names"]))
        star["duplicate_tics"] = [link["tic"] for link in who["related"] if link["name"] in aliases]
    return scrub_obj(dict(
        format="one-reading-v1", slug=star_slug(star_name), made_utc=made_utc or now(),
        star=star,
        signals=list(signals) if signals else [dict(number="", period=p) for p in (who.get("periods") or ())],
        sources_total=len(results or ()), sources_answered=len(vd.searched_sources(results or ())),
        not_reached=silent, needs_open=list(must_open.values()), hit_count=len(order), own_hit_count=len(own_hits), hits=order,
    ))


def older_readings(search):
    """The hits of a search as earlier bundles printed them: a row without its header, or without its blank cells.
    An answer names what it read by the hash of the text, so only that very text is ever found here."""
    search = search or {}
    full = lambda v: str(v).strip() not in ("", "None", "null", "nan", "NaN")
    for change in (lambda data: None, lambda data: {k: v for k, v in data.items() if full(v)}):
        as_then = lambda x: dict(x, data=change(x["data"])) if isinstance(x, dict) and isinstance(x.get("data"), dict) else x
        results = {}
        for h in search.get("hits") or ():
            results.setdefault(h.get("source") or "unknown", []).append(as_then(h))
        papers = [dict(w, passages=[as_then(q) for q in w.get("passages") or ()]) for w in search.get("papers") or ()]
        yield from build_bundle(search.get("star") or {}, [dict(id=k, hits=v) for k, v in results.items()], papers, works=((), ()))["hits"]


def _load_record_signals(record_dir):
    rec, out = Path(record_dir), []
    for pf in sorted(rec.glob("planet_*.json")):
        if m := re.fullmatch(r"planet_(\d+)\.json", pf.name):
            pl, fp = vd.read(pf) or {}, vd.read(rec/f"fpp_{m[1]}.json") or {}
            out.append(dict(number=m[1], period=vd.number(pl, "period"), radius_earth=vd.number(pl, "planet_radius"), depth_ppm=vd.number(pl, "depth"), fpp=vd.number(fp, "fpp"), nfpp=vd.number(fp, "nfpp")))
    return out or [dict(number=str(s.get("number") or ""), period=s.get("period"), depth_ppm=s.get("depth_ppm")) for s in ((vd.read(rec/"signals.json") or {}).get("signals") or [])]


def _record_who(record_dir, p_json=None):
    rec, idi, p_star = Path(record_dir), vd.read(Path(record_dir)/"identity.json") or {}, (p_json or {}).get("star") or {}
    names = list(dict.fromkeys([*(p_star.get("names") or ()), *([idi["name"]] if idi.get("name") else []), *([f"TIC {idi['tic']}"] if idi.get("tic") else []), *(x["name"] for x in (idi.get("names") or ()) if isinstance(x, dict) and x.get("name"))]))
    ra, dec = star_pos(idi)
    if ra is None: ra, dec = star_pos(p_star)
    links = {x["tic"]: x for x in p_star.get("related", ())}
    for link in idi.get("related", ()):
        links.setdefault(link["tic"], link)
    return dict(name=p_star.get("name") or idi.get("name") or (f"TIC {idi['tic']}" if idi.get("tic") else rec.name), tic=str(p_star.get("tic") or idi.get("tic") or "") or None, ra=ra, dec=dec, pmra=idi.get("pmra_mas_yr") or p_star.get("pmra"), pmdec=idi.get("pmdec_mas_yr") or p_star.get("pmdec"), names=names, keys=set(p_star.get("keys") or ()) | keys_of(names), periods=list(p_star.get("periods") or ()), literal=list(p_star.get("literal") or ()), related=list(links.values()))


def _merge_hits(saved, fresh, source):
    """Keep the weighed version of each row and append genuinely new evidence."""
    def key(hit):
        return (hit.get("related_target"), hit.get("id"), hit.get("part"), hit.get("url"),
                format_hit_excerpt(dict(hit, says="")))
    seen = {key(h) for h in saved}
    extra = []
    for raw in fresh:
        if key(raw) not in seen:
            clean = _sanitize_hit(raw, source)
            if key(clean) not in seen:
                extra.append(clean)
    return saved + extra


def bundle_from_record(record_dir, shelf=None, extra_texts=None, works=None):
    """Build ONE reading bundle from a star record folder, today's local shelf, and local cached PDF texts (`shelf=False` disables local shelf)."""
    rec = Path(record_dir)
    p_json = vd.read(rec/"prior.json") or {}
    who, signals, sources, hits_by_src = _record_who(rec, p_json), _load_record_signals(rec), list(p_json.get("sources") or []), {}
    for h in p_json.get("hits") or []:
        hits_by_src.setdefault(h.get("source") or "unknown", []).append(h)
    if (cached_notes := _cached_exofop_notes(rec, p_json, who["related"])) is not None:
        sid = "exofop_notes"
        if not who["related"]:
            hits_by_src[sid] = cached_notes
        else:
            saved = hits_by_src.get(sid, [])
            recovered = {(h.get("related_target"), h.get("id")) for h in cached_notes}
            keep = [h for h in saved if (h.get("related_target"), h.get("id")) not in recovered
                    or not _is_cut_exofop_note(h.get("text"), h.get("says"))]
            hits_by_src[sid] = _merge_hits(keep, cached_notes, sid)
    results = [dict(s, hits=hits_by_src.get(s.get("id"), [])) for s in sources]
    known_ids = {s.get("id") for s in sources}
    for sid, hlist in hits_by_src.items():
        if sid not in known_ids:
            results.append(dict(id=sid, name=hlist[0].get("source_name") or sid, archive=sid, kind="list", must=True, state="FOUND", hits=hlist))
    use_shelf = None if shelf is False else (shelf if shelf is not None else (Shelf(HOME) if (HOME/"lists").is_dir() else None))
    if use_shelf is not None:
        shelf_res = {r["id"]: r for r in search_shelf(who, use_shelf)}
        if not results:
            results = list(shelf_res.values())
        else:
            for r in results:
                if r["id"] in shelf_res and shelf_res[r["id"]]["hits"]:
                    fresh = shelf_res[r["id"]]["hits"]
                    r["hits"] = _merge_hits(r["hits"], fresh, r["id"]) if who["related"] else list(fresh)
                    if shelf_res[r["id"]].get("truncated"): r["truncated"] = shelf_res[r["id"]]["truncated"]
            results.extend(sr for sid, sr in shelf_res.items() if sid not in known_ids)
    papers, text_map, shelf_home, doc_meta = list(p_json.get("papers") or []), {str(k): Path(v) for k, v in (extra_texts or {}).items()}, (use_shelf.home.parent if isinstance(use_shelf, Shelf) else HOME), {}
    for w in papers:
        arx, doi = str(w.get("arxiv") or arxiv_of(w.get("id"), w.get("url")) or ""), str(w.get("doi") or "")
        k = f"arXiv:{arx}" if arx else doi
        if k:
            doc_meta.setdefault(k, dict(arx=arx, doi=doi, title=w.get("title") or k, year=w.get("year") or "", url=w.get("url") or (f"https://arxiv.org/abs/{arx}" if arx else f"https://doi.org/{doi}"), in_papers=True))
    for r in results:
        for h in r.get("hits") or ():
            arx = arxiv_of(h.get("arxiv"), h.get("id"), h.get("part"), h.get("url"), h.get("doi")) or (m[1] if (m := re.search(r"text/(\d{4}\.\d{4,5})\.txt", str(h.get("part") or h.get("id") or ""))) else "")
            doi = str(h.get("doi") or "")
            k = f"arXiv:{arx}" if arx else doi
            if k:
                doc_meta.setdefault(k, dict(arx=arx, doi=doi, title=h.get("title") or k, year=h.get("year") or "", url=h.get("url") or (f"https://arxiv.org/abs/{arx}" if arx else f"https://doi.org/{doi}"), in_papers=False))
    for k, meta in doc_meta.items():
        cand = text_map.get(meta["arx"]) or text_map.get(k) or _local_paper_text(meta["arx"], shelf_home, doi=meta["doi"])
        if cand and Path(cand).is_file():
            if not who["related"]:
                found, _ = quotes(Path(cand).read_text(errors="replace"), who, name=f"text/{meta['arx'] or k}.txt")
            else:
                paper = next((w for w in papers if (meta["arx"] and str(w.get("arxiv") or arxiv_of(w.get("id"), w.get("url")) or "") == meta["arx"]) or (meta["doi"] and w.get("doi") == meta["doi"])), {})
                place = f"text/{paper['id']}" if paper.get("id") else f"text/{meta['arx'] or k}.txt"
                text = strip_emails(Path(cand).read_text(errors="replace"))
                found, _ = quotes(text, who, name=place)
                _linked_quotes(text, who, place, found)
                if found:
                    found = [q for q in paper.get("passages", ()) if q.get("kind") == "table"] + found
            if found:
                if meta["in_papers"]:
                    papers = [dict(x, passages=found, read="full text") if (meta["arx"] and str(x.get("arxiv") or arxiv_of(x.get("id"), x.get("url")) or "") == meta["arx"]) or (meta["doi"] and str(x.get("doi") or "") == meta["doi"]) else x for x in papers]
                else:
                    papers.append(dict(id=k, arxiv=meta["arx"], doi=meta["doi"], title=meta["title"], year=meta["year"], url=meta["url"], read="full text", passages=found))
    return build_bundle(who, results, papers=papers, signals=signals, works=works, made_utc=p_json.get("made_utc"))


def bundle_markdown(bundle):
    """Render ONE star reading bundle as clean Markdown (`reading/STAR.md`) for a reader."""
    st = bundle["star"]
    out = [f"# Earlier-work reading bundle: {st['name']}", "", f"- **Slug:** `{bundle['slug']}` · **TIC:** {st.get('tic') or '-'} · **Made:** {bundle.get('made_utc') or '-'}", f"- **Names searched:** {', '.join(st.get('names') or []) or st['name']}", f"- **Sources:** {bundle.get('sources_answered', 0)}/{bundle.get('sources_total', 0)} answered; **unique foreign hits:** {bundle.get('hit_count', 0)} (own works excluded by ID: {bundle.get('own_hit_count', 0)})", ""]
    if bundle.get("signals"):
        fnum = lambda v, fmt="{:.5g}": fmt.format(v) if isinstance(v, (int, float)) else "-"
        out += ["## Signals of this star", "", "| Signal | Period (d) | Radius (R_E) | FPP | NFPP |", "|---|---|---|---|---|", *(f"| {s.get('number') or '-'} | {fnum(s.get('period'), '{:.6f}')} | {fnum(s.get('radius_earth'), '{:.2f}')} | {fnum(s.get('fpp'), '{:.3g}')} | {fnum(s.get('nfpp'), '{:.3g}')} |" for s in bundle["signals"]), ""]
    if bundle.get("not_reached"):
        out += ["## Sources that did not answer in full", "", *(f"- **{s.get('name') or s.get('id')}** ({'required' if s.get('must', True) else 'optional'}, {s.get('state')}): {s.get('reason') or ''}" for s in bundle["not_reached"]), ""]
    if bundle.get("needs_open"):
        out += ["## Files/papers that must be opened", "", *(f"- `{x['hash']}` **{x.get('name') or x['hash']}**: {x.get('reason') or ''}" for x in bundle["needs_open"]), ""]
    out += [f"## Gathered hits ({len(bundle.get('hits') or [])})", ""]
    if not bundle.get("hits"): out.append("No foreign hits gathered.")
    for i, h in enumerate(bundle.get("hits") or [], 1):
        out.append(f"### [{i}] `{h['hash']}` · {', '.join(h.get('sources') or [])}{' — '+h['title'] if h.get('title') else ''}{' ('+h['year']+')' if h.get('year') else ''}")
        out.extend(f"- {' · '.join(x for x in (a.get('source'), a.get('part') or a.get('id'), a.get('url')) if x)}" for a in h.get("addresses") or [])
        out += ["", "```text", h.get("excerpt") or "", "```", ""]
    return "\n".join(out)


def write_bundle(bundle, out_dir):
    rdir = Path(out_dir)/"reading"
    rdir.mkdir(parents=True, exist_ok=True)
    jp, mp = rdir/f"{bundle['slug']}.json", rdir/f"{bundle['slug']}.md"
    jp.write_text(json.dumps(bundle, indent=1, ensure_ascii=False, default=str)+"\n")
    mp.write_text(bundle_markdown(bundle))
    return jp, mp


def load_answers(folder, star_slug_=None, extra_dirs=(), aliases=()):
    """Load reader answer objects for a star. When `star_slug_` is given, every answer MUST name the star and match `star_slug_` or one of `aliases`."""
    allowed = {star_slug(star_slug_)} | {star_slug(a) for a in (aliases or ()) if a and str(a).strip()} if star_slug_ else set()
    paths = []
    if folder:
        f = Path(folder)
        for sl in sorted(allowed):
            paths += [f/"reading"/f"{sl}.answer.json", f/f"{sl}.answer.json"]
        if (f/"reading").is_dir(): paths += sorted((f/"reading").glob("*.answer.json"))
        paths.append(f/"prior_answer.json")
    for ed in extra_dirs or ():
        for sl in sorted(allowed):
            paths += [Path(ed)/f"{sl}.answer.json", Path(ed)/"reading"/f"{sl}.answer.json"]
        if (Path(ed)/"reading").is_dir(): paths += sorted((Path(ed)/"reading").glob("*.answer.json"))
        if Path(ed).is_dir(): paths += sorted(Path(ed).glob("*.answer.json"))
    out, seen = [], set()
    for p in paths:
        rp = str(p.resolve())
        if rp in seen or not p.is_file(): continue
        seen.add(rp)
        try: obj = json.loads(p.read_text())
        except (OSError, ValueError): continue
        for it in (obj if isinstance(obj, list) else [obj] if isinstance(obj, dict) else []):
            if not isinstance(it, dict): continue
            if allowed:
                if not (it.get("star") and str(it["star"]).strip()) or star_slug(it["star"]) not in allowed:
                    continue
            out.append(it)
    return sorted(out, key=lambda a: str(a.get("made_utc") or ""))


# Policy for doubts of others' automated programs (auto_fpp, RAVEN, ExoMiner, ...): status "doubted" with `kind` in PROGRAM_DOUBT_KINDS
# and `rule` an EXACT key of DOUBT_RULES whose deciding rule HOLDS in our record. A claim by a person or paper is NEVER answered this way.
PROGRAM_DOUBT_KINDS = ("program", "automated", "pipeline")
DOUBT_RULES = {"odd_even": "odd and even transits are equally deep", "odd_even_time": "the times of odd and even transits fit one period", "v_shape": "the length of the transit fits this star", "secondary": "no second eclipse", "fpp": f"the chance of another cause is below {vd.FPP}", "fpp_upper": "that is sure, also at the upper end of its range", "nfpp": f"the part of known neighbours is below {vd.NFPP}", "centroid": "the lost light comes from the star", "neighbour": "no neighbour can be the source", "snr": f"the signal is at least {vd.SNR:.0f} times the noise", "all_light": "our answer explains all the light"}
_EARLIER_RULE_PREFIXES = ("nobody has shown", "others' refereed odds", "the search for earlier work", "every archive that was asked")


def record_answer(folder, star, by, hits_read, signals, needs_open=(), opened=(), retractions=(), made_utc=None, *, asked=None, other=(), editions=None, cited=(), again=()):
    """Write or append a validated reader answer (`folder/reading/<slug>.answer.json`). Answers add up; taking one back requires hash, signal, and reason."""
    if isinstance(star, dict): star = star.get("name") or (f"TIC {star['tic']}" if star.get("tic") else star.get("slug") or "")
    need(star and str(star).strip(), "star name is required")
    need(by and str(by).strip(), "reader `by` is required")
    norm_signals = {}
    for n, sig in (signals or {}).items():
        need((sig or {}).get("status") in ANSWER_STATUSES, f"signal {n} has invalid status {(sig or {}).get('status')!r}; expected one of {ANSWER_STATUSES}")
        norm_signals[signal_num(n) or str(n)] = sig
    norm_opened = []
    for x in (opened or ()):
        need(isinstance(x, dict) and str(x.get("hash") or "").strip() and str(x.get("reason") or "").strip(), "each `opened` entry needs both `hash` and non-empty `reason`")
        norm_opened.append(dict(hash=str(x["hash"]).strip(), reason=str(x["reason"]).strip()))
    for x in again:
        need(x.get("hash") and x.get("reason") and x.get("sha256"), "each `again` entry names a hit, why its piece goes back to the reader, and the text it has now")
    norm_ret = []
    for x in (retractions or ()):
        need(isinstance(x, dict) and str(x.get("hash") or "").strip() and str(x.get("reason") or "").strip(), "each `retractions` entry needs both `hash` and non-empty `reason`")
        rsig = signal_num(x.get("signal"))
        need(bool(rsig), "each `retractions` entry needs a non-empty `signal`")
        norm_ret.append(dict(hash=str(x["hash"]).strip(), reason=str(x["reason"]).strip(), signal=rsig))
    slug, rdir = star_slug(star), Path(folder)/"reading"
    rdir.mkdir(parents=True, exist_ok=True)
    p = rdir/f"{slug}.answer.json"
    cur = json.loads(p.read_text()) if p.is_file() else []
    existing = cur if isinstance(cur, list) else [cur] if isinstance(cur, dict) else []
    entry = dict(format="one-reading-answer-v1", star=str(star).strip(), slug=slug, made_utc=made_utc or now(), by=str(by), hits_read=list(dict.fromkeys(str(h) for h in (hits_read or ()) if str(h).strip())), needs_open=[dict(hash=str(x["hash"]), reason=str(x.get("reason") or ""), **{k:x[k] for k in ("pointer","protocol","quote") if k in x}, **({"hit": x["hit"]} if isinstance(x.get("hit"), dict) else {})) if isinstance(x, dict) else dict(hash=str(x), reason="needs full file") for x in (needs_open or ())], **({"opened": norm_opened} if norm_opened else {}), **({"retractions": norm_ret} if norm_ret else {}), signals=norm_signals)
    if editions is not None:
        need(set(editions) == set(entry["hits_read"]), "every read hit must have an edition")
        entry["editions"] = editions
    if asked is not None:
        entry["asked"] = sorted({signal_num(n) for n in asked})
        need(set(entry["asked"]) == set(norm_signals), "one answer required per asked signal")
    if other:
        entry["other"] = list(other)
    if cited:
        entry["cited"] = list(cited)
    if again:
        entry["again"] = [{k: str(x[k]) for k in ("hash", "reason", "sha256")} for x in again]
    existing.append(entry)
    p.write_text(json.dumps(existing if len(existing) > 1 else entry, indent=1, ensure_ascii=False)+"\n")
    return p


def _went_back(answers):
    """[(when, piece)] of the pieces that went back to the reader because they were cut and are whole now. The same text goes back once (reread.py):
    TOI-7717, 2 January 2027, had one short row sent back three times, and its reader gave the same answer each time."""
    out, seen = [], set()
    for a in sorted(answers or (), key=lambda a: str(a.get("made_utc") or "")):
        for x in a.get("again") or ():
            if isinstance(x, dict) and (text := (str(x["hash"]), str(x.get("sha256") or id(x)))) not in seen:
                seen.add(text)
                out.append((str(a.get("made_utc") or ""), x))
    return out


def _pending(answers, bundle):
    """Hashes still needing the full file opened (both bundle-level and reader-flagged). Cleared ONLY by `opened=[{hash, reason}]`, whoever put it there,
    and by `again`, which makes the hit unread: its piece was cut, is whole now and goes back to the reader (reread.py)."""
    open_map = {str(x["hash"]): f"{x.get('name') or x['hash']}: {x.get('reason') or 'full text not read'}" for x in ((bundle or {}).get("needs_open") or ()) if isinstance(x, dict) and x.get("hash")}
    back = {id(x) for _, x in _went_back(answers)}
    for a in sorted(answers or (), key=lambda x: str(x.get("made_utc") or "")):
        for x in (*(a.get("opened") or ()), *(x for x in a.get("again") or () if id(x) in back)):
            if isinstance(x, dict) and str(x.get("hash") or "").strip() and str(x.get("reason") or "").strip():
                open_map.pop(str(x["hash"]).strip(), None)
        for x in a.get("needs_open") or ():
            h = str(x["hash"] if isinstance(x, dict) else x).strip()
            if h:
                open_map[h] = str(x.get("reason") or "needs full file") if isinstance(x, dict) else "needs full file"
    return open_map


def reading_history(answers, bundle, shelf_home=None):
    """Restore missing questions in memory and identify their read successors. What a finding points to stays as well: an archive changes its
    row (ExoFOP edits its list every day), and nobody could check or judge the finding without the text it was made from."""
    bundle, moved = questions.reconcile(bundle, answers or (), _pending(answers, bundle), shelves(shelf_home), hit_hash)
    cited = {h["hash"]: h for a in answers or () for h in a.get("cited") or () if hit_hash(h["excerpt"]) == h["hash"]}
    today = {h["hash"]: h for h in bundle.get("hits") or ()}
    if any(k not in today or pointers.edition(today[k]) != pointers.edition(h) for k, h in cited.items()):
        today.update(cited)
        bundle = dict(bundle, hits=list(today.values()), hit_count=len(today))
    return passage_files.restore(answers, bundle, hit_hash), moved


def still_needs_open(answers, bundle=None, *, shelf_home=None):
    pending = _pending(answers, bundle)
    if bundle and pending:
        _, moved = questions.reconcile(bundle, answers or (), pending, shelves(shelf_home), hit_hash)
        for old in moved:
            del pending[old]  # Any question on the replacement stays open.
    return pending


def answer_signals(answer):
    """Before scoped readings, the signal keys were the request."""
    return {signal_num(n) for n in answer.get("asked", answer.get("signals") or {})}


def sent_back(answers):
    """{hash: when} of the pieces that went back to the reader because they were cut and are whole now. What was read before that is to be read again."""
    return {str(x["hash"]): when for when, x in _went_back(answers)}


def _hits_read(answer, today, back=()):
    """What this answer has read, as it stands today: a hit whose text has changed since then is to be read again."""
    if back:
        answer = dict(answer, hits_read=[h for h in answer.get("hits_read") or () if str(h) not in back or str(answer.get("made_utc") or "") > back[str(h)]])
    read_as = answer.get("editions")
    read_as = read_as if isinstance(read_as, dict) else {}
    return {str(h) for h in answer.get("hits_read") or () if read_as.get(h) is None or h not in today or pointers.edition(today[h]) == read_as[h]}


def read_hashes(answers, sig_num, bundle=None):
    n, today = signal_num(sig_num), {h.get("hash"): h for h in (bundle or {}).get("hits") or ()}
    back = sent_back(answers)
    return {h for a in answers or () if n in answer_signals(a) for h in _hits_read(a, today, back)}


def covered_hashes(answers, bundle=None, sig_num=None):
    """Without a number, require coverage for every signal in the bundle."""
    nums = {signal_num(sig_num)} if sig_num else {
        signal_num(v["number"]) for v in (bundle or {}).get("signals") or ()}
    if not nums and any("asked" in a for a in answers or ()):
        nums = {n for a in answers for n in answer_signals(a)}
    if nums:
        read = set.intersection(*(read_hashes(answers, n, bundle) for n in nums))
    else:
        today = {h.get("hash"): h for h in (bundle or {}).get("hits") or ()}
        back = sent_back(answers)
        read = {h for a in answers or () for h in _hits_read(a, today, back)}
    return read - set(still_needs_open(answers, bundle))


def uncovered_hits(bundle, answers, sig_num=None):
    cov = covered_hashes(answers, bundle, sig_num)
    return [h for h in (bundle or {}).get("hits") or () if h.get("hash") not in cov]


def new_hits_bundle(bundle, answers, sig_num=None):
    new = uncovered_hits(bundle, answers, sig_num)
    return dict(bundle, hit_count=len(new), hits=new, delta=True)


def _item_hashes(item):
    return list(dict.fromkeys(str(h).strip() for h in [*(item.get("hashes") or ()), item.get("hash")] if h and str(h).strip()))


def signal_findings(answers, sig_num):
    """Cumulative reader findings for `sig_num`. Later answers NEVER erase earlier claimed/refuted/doubted unless explicitly retracted by hash + signal + reason."""
    key_norm, findings, has_answer, last_by, last_utc = signal_num(sig_num), [], False, None, None
    for a in sorted(answers or (), key=lambda x: str(x.get("made_utc") or "")):
        if "asked" in a and key_norm not in answer_signals(a):
            continue
        for ret in a.get("retractions") or ():
            if not isinstance(ret, dict): continue
            rh, rsn, rsig = str(ret.get("hash") or "").strip(), str(ret.get("reason") or "").strip(), signal_num(ret.get("signal"))
            if not (rh and rsn and rsig) or rsig != key_norm: continue
            for f in findings:
                if f["active"] and rh in f["hashes"]:
                    f["retracted"].add(rh)
                    if f["hashes"] <= f["retracted"]: f["active"] = False
        for k, v in (a.get("signals") or {}).items():
            if signal_num(k) != key_norm: continue
            has_answer, last_by, last_utc = True, a.get("by"), a.get("made_utc")
            if not isinstance(v, dict):
                findings.append(dict(status="unknown", item=dict(status=v, by=last_by, made_utc=last_utc), hashes=set(), retracted=set(), active=True))
                continue
            st = v.get("status")
            if st == "none": continue
            if st == "doubted":
                for d in (v["doubts"] if isinstance(v.get("doubts"), list) and v["doubts"] else [v]):
                    d_obj = dict(d, by=last_by, made_utc=last_utc) if isinstance(d, dict) else dict(note=str(d), by=last_by, made_utc=last_utc)
                    findings.append(dict(status="doubted", item=d_obj, hashes=set(_item_hashes(d_obj) or _item_hashes(v)), retracted=set(), active=True))
            elif st in ("claimed", "refuted"):
                has_lists = isinstance(v.get("claims"), list) or isinstance(v.get("refutations"), list)
                if has_lists:
                    for c in (v.get("claims") or ()):
                        c_obj = dict(c, by=last_by, made_utc=last_utc) if isinstance(c, dict) else dict(note=str(c), by=last_by, made_utc=last_utc)
                        findings.append(dict(status="claimed", item=c_obj, hashes=set(_item_hashes(c_obj)), retracted=set(), active=True))
                    for rf in (v.get("refutations") or ()):
                        r_obj = dict(rf, by=last_by, made_utc=last_utc) if isinstance(rf, dict) else dict(note=str(rf), by=last_by, made_utc=last_utc)
                        findings.append(dict(status="refuted", item=r_obj, hashes=set(_item_hashes(r_obj)), retracted=set(), active=True))
                else:
                    item = dict({ik: iv for ik, iv in v.items() if ik not in ("doubts", "claims", "refutations")}, by=last_by, made_utc=last_utc)
                    findings.append(dict(status=st, item=item, hashes=set(_item_hashes(item)), retracted=set(), active=True))
                for d in (v.get("doubts") if isinstance(v.get("doubts"), list) else ()):
                    d_obj = dict(d, by=last_by, made_utc=last_utc) if isinstance(d, dict) else dict(note=str(d), by=last_by, made_utc=last_utc)
                    findings.append(dict(status="doubted", item=d_obj, hashes=set(_item_hashes(d_obj)), retracted=set(), active=True))
            else:
                findings.append(dict(status="unknown", item=dict(status=st, by=last_by, made_utc=last_utc), hashes=set(), retracted=set(), active=True))
    active = [f for f in findings if f["active"]]
    return dict(has_answer=has_answer, by=last_by, made_utc=last_utc, unknown=[f["item"] for f in active if f["status"] == "unknown"], claimed=[f["item"] for f in active if f["status"] == "claimed"], refuted=[f["item"] for f in active if f["status"] == "refuted"], doubts=[f["item"] for f in active if f["status"] == "doubted"])


def signal_verdict(answers, sig_num):
    sf = signal_findings(answers, sig_num)
    if not sf["has_answer"]: return None
    if sf["unknown"]: return dict(status=sf["unknown"][0].get("status"), by=sf["by"], made_utc=sf["made_utc"])
    if sf["claimed"]: return dict(sf["claimed"][-1], status="claimed")
    if sf["refuted"]: return dict(sf["refuted"][-1], status="refuted")
    if sf["doubts"]: return dict(sf["doubts"][-1], status="doubted", doubts=sf["doubts"])
    return dict(status="none", by=sf["by"], made_utc=sf["made_utc"])


def _verdict_rules_map(record, from_, sig_num, judged=None):
    """Map deciding-eligible rule name -> (state, decides_flag_or_None). Missing `decides` is kept as None (never defaulted True)."""
    v, key_norm = judged, signal_num(sig_num)
    if v is None:
        for folder in (from_, record):
            if folder and (Path(folder)/"verdict.json").is_file():
                sigs = (vd.read(Path(folder)/"verdict.json") or {}).get("signals") or {}
                v = sigs.get(key_norm) or next((val for k, val in sigs.items() if signal_num(k) == key_norm), None)
                if v: break
    if v is None and from_ and (Path(from_)/f"planet_{key_norm}.json").is_file():
        try: v = vd.judge(**vd.inputs(from_, key_norm))
        except Exception: v = None
    return {str(r["rule"]): (str(r.get("state") or ""), r.get("decides")) for r in ((v or {}).get("rules") or []) if r.get("rule") and not str(r["rule"]).startswith(_EARLIER_RULE_PREFIXES)}


def _has_verdict_file(record, from_, sig_num, judged=None):
    if judged is not None:
        return True
    key_norm = signal_num(sig_num)
    for folder in (from_, record):
        if folder and (Path(folder)/"verdict.json").is_file():
            sigs = (vd.read(Path(folder)/"verdict.json") or {}).get("signals") or {}
            if key_norm in sigs or any(signal_num(k) == key_norm for k in sigs):
                return True
    return False


def _signal_measurements(record, from_, sig_num, judged=None):
    """Load our measured FPP, NFPP, and pixel word for `sig_num` from `from_` or `record`."""
    key_norm = signal_num(sig_num)
    pl, fp, sv = None, None, judged
    for folder in (from_, record):
        if not folder:
            continue
        fld = Path(folder)
        if pl is None and (fld/f"planet_{key_norm}.json").is_file():
            pl = vd.read(fld/f"planet_{key_norm}.json")
        if fp is None and (fld/f"fpp_{key_norm}.json").is_file():
            fp = vd.read(fld/f"fpp_{key_norm}.json")
        if sv is None and (fld/"verdict.json").is_file():
            sigs = (vd.read(fld/"verdict.json") or {}).get("signals") or {}
            sv = sigs.get(key_norm) or next((val for k, val in sigs.items() if signal_num(k) == key_norm), None)
    odds = (sv or {}).get("odds") or {}
    fpp_used = odds.get("used") if odds.get("used") is not None else (vd.number(fp, "fpp") if fp else None)
    fpp_up = odds.get("upper") if odds.get("upper") is not None else (vd.number(fp, "fpp_upper_95") if fp else None)
    nfpp = vd.number(fp, "nfpp") if fp else None
    pw = None
    if pl:
        w, why = vd.check(pl, r"^which star loses the light$")
        cw, cwhy = vd.check(pl, r"the lost light comes from the star")
        if w == "DIFFERS":
            pw = f"DIFFERS: {why[:80]}" if why else "DIFFERS"
        elif cw == "DIFFERS" and not str(why or "").startswith("ON TARGET"):    # as verdict.py: when all pixels together say ON TARGET, the older centre-of-light test is told and does not decide
            pw = f"DIFFERS: {cwhy[:80]}" if cwhy else "DIFFERS"
        elif why:
            pw = why.split(":")[0].strip()
        elif cw:
            pw = f"{cw}: {cwhy[:80]}" if cwhy else cw
        if pw == "NOT DONE":
            pw = "NOT DECIDED"
    return dict(fpp=fpp_used, fpp_upper=fpp_up, nfpp=nfpp, pixels=pw, planet=pl, fpp_doc=fp, verdict_sig=sv)


# ---- Round 6 simplified numbered-finding & 4-word judge gate (ONE place, no repeat cycles, no hash-only masking)
JUDGE_WORD_NOT_THIS = "no obstacle: not this signal"
JUDGE_WORD_LESS_INFO = "no obstacle: less information than ours"
JUDGE_WORD_ANSWERED = "no obstacle: answered by our measurement"
JUDGE_WORD_OBSTACLE = "obstacle"
JUDGE_WORD_SUPPLY = "SUPPLY"
JUDGE_WORDS = (
    JUDGE_WORD_NOT_THIS,
    JUDGE_WORD_LESS_INFO,
    JUDGE_WORD_ANSWERED,
    JUDGE_WORD_OBSTACLE,
)
JUDGE_WORDS_OUR_SIDE = frozenset({JUDGE_WORD_LESS_INFO, JUDGE_WORD_ANSWERED})


def _norm_quote(s):
    return re.sub(r"[^a-z0-9.+-]+", " ", str(s or "").lower()).strip()


def finding_key(sig, hsh, says, quote=""):
    """Deterministic key uniquely identifying ONE finding by `(signal, hash, says, normalized quote)`."""
    raw = f"{'*' if sig == '*' else signal_num(sig)}|{str(hsh or '').strip()}|{str(says or '').strip().lower()}|{_norm_quote(quote)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def source_row(hit, shelf_home=None, blank_end=False, among=False):
    """Recover one complete row, never a sibling, a new revision or the first rows of a file.
    blank_end: also a row that ends with an empty cell, which the search prints without its last bar. Asked for by file, since a row that
    opens now would count as new evidence under votes that stand.
    among: also a row of VizieR whose longest number stands in other rows too, or is short: the one row that says the same from its first to its last cell.
    Asked for by paper_parts, for the same reason."""
    home = Path(shelf_home or HOME)
    excerpt = (hit or {}).get("excerpt", "").strip()
    if not excerpt:
        return None
    for a in hit.get("addresses", []):
        sid, part, place, sha = (a.get(k, "") for k in ("source", "part", "id", "version"))
        if not (re.fullmatch(r"[\w-]+", sid) and part and sha and place):
            continue
        tail = excerpt.splitlines()[-1].strip()
        # VizieR sometimes names the table instead of the physical row.
        # Require a unique long token, then verify the whole row even then.
        by_table = sid == "papers_vizier" and place+".tsv" == part
        token = max(re.findall(r"[0-9.]+", tail), key=len, default="")
        if (by_table and len(token) < (4 if among else 7)) or (not by_table and not re.search(r":\d+$", place)):
            continue
        lists = Path(os.environ["AUTOLAB_PRIOR_SHELF"]) if os.environ.get("AUTOLAB_FROZEN") else home/"lists"
        path = lists / sid / "index.sqlite"
        if not path.is_file():
            continue
        try:
            with contextlib.closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
                sql = """SELECT r.place, r.head, r.text FROM part p JOIN row r ON r.part=p.id
                         WHERE p.name=? AND p.sha=? AND """
                condition = "instr(r.text,?)>0" if by_table else "r.place=?"
                rows = db.execute(sql+condition+(" LIMIT 20000" if among else " LIMIT 2"), (part, sha, token if by_table else place)).fetchall()
            if among and by_table:
                rows = [r for r in rows if " ".join((r[2] or "").split()) == " ".join(tail.split())]
            if len(rows) != 1:
                continue
            place, head, text = rows[0]
            if not head or head[0] not in ",;\t|" or not text:
                continue
            cols, values = ([v.strip() for v in next(csv.reader([line], delimiter=head[0], strict=True))]
                            for line in (head[1:], text))
            if len(cols) != len(values) or len(cols) < 2 or len(set(cols)) != len(cols) or not all(cols):
                continue
            if not any(re.search("[a-zA-Z]", k) for k in cols):
                continue
            # Older bundles contain a raw row (sometimes clipped), newer ones a compact projection.
            projected = format_hit_excerpt(dict(data=dict(zip(cols, values)))).splitlines()[-2:]
            if blank_end:
                projected[-1] = projected[-1].rstrip()
            tail = " ".join(tail.split())
            body = " ".join(text.split())
            if excerpt.splitlines()[-2:] != projected and not (
                    tail == body or (not by_table and len(tail) >= 48 and body.startswith(tail))):
                continue
            if strip_emails(text) != text:
                continue
            return dict(source=sid, part=part, place=place, version=sha, columns=cols, values=values)
        except (sqlite3.Error, csv.Error, StopIteration, OSError):
            continue
    return None


def complete_fit(hit, shelf_home):
    """Only a pinned local Git object, byte-checked against the bundle's version."""
    for a in (hit or {}).get("addresses", []):
        part = a.get("part", "")
        if a.get("source") != "git_eumemic" or not part.endswith("/transit_fit.json"):
            continue
        match = re.fullmatch(r"https://github.com/eumemic/exoplanets/blob/([0-9a-f]{12,40})/"+re.escape(part), a.get("url", ""))
        if not match or a.get("id") != part:
            continue
        repo = Path(shelf_home)/"git/eumemic_exoplanets"
        if not repo.is_dir():
            continue
        path = match[1]+":"+part

        def cat(kind):
            return subprocess.check_output(["git", "--git-dir="+str(repo), "cat-file", kind, path],
                                           env={**os.environ, "GIT_NO_LAZY_FETCH":"1", "GIT_ALLOW_PROTOCOL":""},
                                           stderr=subprocess.DEVNULL, timeout=5)
        try:
            if int(cat("-s")) > 24000:
                continue
            raw = cat("blob")
            if hashlib.sha256(raw).hexdigest() != a.get("version"):
                continue
            doc = json.loads(raw)
            prefix = " ".join(hit["excerpt"].split())
            if isinstance(doc, dict) and len(prefix) >= 48 and " ".join(raw.decode().split()).startswith(prefix):
                return dict(source=a["source"], part=part, place=part, version=a["version"], fit=doc)
        except (OSError, subprocess.SubprocessError, ValueError):
            continue


def score_only(row):
    """Only generic clean scores, no offset/missing class, vetting fields, or free text."""
    if not row or row.get("source") != "git_eumemic" or row["part"] not in (
            "validation/false_alarm_classifier_scores.csv.gz", "validation/false_alarm_classifier_scores_star.csv.gz"):
        return False
    if row.get("columns") != "tic rank label inv_set band cls score score_h".split() or len(row.get("values", [])) != 8:
        return False
    tic, rank, label, inv, band, cls, a, b = row["values"]
    return (tic.isdigit() and rank.isdigit() and label == "real" and not inv and band in ("hi", "low")
            and cls == "clean" and all(re.fullmatch(r"0(?:\.\d+)?|1(?:\.0+)?", s) for s in (a,b)))


def kept_passage(hit, shelf_home):
    """The whole passage of a source that tools/passages put on the shelf for exactly this hit: text, header and legend, each with its file, digest and place."""
    path = Path(shelf_home)/"passages/index.sqlite"
    if not (hit or {}).get("hash") or not path.is_file():
        return None
    try:
        with contextlib.closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
            got = db.execute("SELECT entry FROM passage WHERE hit=?", (hit["hash"],)).fetchone()
        return json.loads(got[0]) if got else None
    except (sqlite3.Error, ValueError, OSError):
        return None


def code_entry(hit, home, *, star=None):
    """Prefer an existing byte-stable entry, then try all rows of the star."""
    addresses = (hit or {}).get("addresses") or []
    if len(addresses) != 1 or not (key := code_files.pin(addresses[0], hit.get("sources", []))):
        return None
    keys = set((star or {}).get("keys") or ())

    def targets(fragment):
        if keys:
            for name, _, start, end in names_in(fragment):
                if name in keys:
                    yield start, end

    try:
        text, digest = code_files.verified(home, key, addresses[0])
        span = code_files.locate(text, hit, targets)
        try:
            entry = span and code_files.extract(text, key.path, span)
        except (ValueError, StopIteration, RecursionError, csv.Error, code_files.expat.ExpatError):
            entry = None
        if not entry and keys:
            entry = code_rows.collect(text, key.path, hit, keys, names_in, EMAIL_RE)
        if entry:
            line, data = entry
            if EMAIL_RE.search(json.dumps(data, ensure_ascii=False)):
                return None
            return dict(source="code", part=key.path, place=f"{key.path}:{line}", url=key.url,
                        sha256=digest, version=digest, **data)
    except (OSError, ValueError, StopIteration, RecursionError, csv.Error, code_files.expat.ExpatError):
        return None


def shelves(shelf_home=None):
    """Every folder of lists this program can read. One of them may hold only what a single run fetched for itself (31 Dec 2026: such a folder hid all indexes)."""
    if shelf_home:
        return [Path(shelf_home).resolve()]
    if os.environ.get("AUTOLAB_FROZEN"):
        return [HOME]
    return list(dict.fromkeys([HOME.resolve(), *((p/".local/prior").resolve() for p in HERE.parents    # a fixed copy of the program links to the shelf, and code_files opens no link
                                     if (p/".local/prior/lists").is_dir() or (p/".local/prior/code_files").is_dir())]))


def is_deposit(hit):
    return ("zenodo_files" in (hit or {}).get("sources", []) or
            any(a.get("source") == "zenodo_files" for a in (hit or {}).get("addresses", [])))


def old_deposit(hit, homes, star):
    found = None
    for home in homes:
        with zenodo_files.index(home) as db:
            if db is not None and (got := zenodo_files.old_address(db, star, hit["hash"], hit_hash, format_hit_excerpt)):
                if found and found != got:
                    return None
                found = got
    return found


def deposit_entry(hit, homes, star=None):
    keys = set((star or {}).get("keys") or ())

    def targets(text):
        if keys:
            for key, _, start, end in names_in(text):
                if key in keys:
                    yield start, end

    try:
        result = zenodo_files.lookup(hit, homes, targets, format_hit_excerpt)
        if result and not EMAIL_RE.search(json.dumps(result, ensure_ascii=False)):
            return result
    except zenodo_files.ERRORS:
        return None


def paper_table(hit, homes):
    """Reverse the two bundle spellings of VizieR rows. Require the paper DOI,
    the complete projection (including its caption) and exactly one shelf row.
    """
    addresses = hit.get("addresses", [])
    if len(addresses) != 1 or addresses[0].get("source") != "paper":
        return None
    address = addresses[0]
    doi = address.get("id", "")
    excerpt = hit.get("excerpt", "").strip()
    if not doi.startswith("10.") or address.get("part") != doi or hit_hash(excerpt) != hit.get("hash"):
        return None
    labelled = excerpt.startswith("Table: ")
    title = hit.get("title", "")
    prefix = f"{title} ({hit.get('year') or '-'})\n"
    body = excerpt.removeprefix(prefix)
    named_table = re.match(r"(J/[\w./+-]+)(?: |:)", body)
    if not labelled and not named_table:
        return None
    token = max(re.findall(r"[0-9.]+", body.splitlines()[-1]), key=len, default="")
    if len(token) < 7:
        return None
    result = None
    for home in homes:
        with zenodo_files.index(home, "papers_vizier") as db:
            if db is None:
                continue
            sql = "SELECT id,name,title,sha FROM part WHERE "
            parts = (db.execute(sql+"name=?", (named_table[1]+".tsv",)) if named_table else
                     db.execute(sql+"name LIKE 'J/%.tsv' AND instr(title,?)", (doi,)))
            found = None
            for pid, name, meta, sha in parts:
                info = json.loads(meta)
                if info.get("doi") != doi or not re.fullmatch("[a-f0-9]{64}", sha):
                    continue
                if any(address.get(k, sha) != sha for k in ("version", "sha256")):
                    continue
                for place, head, text in db.execute("SELECT place,head,text FROM row WHERE part=? AND instr(text,?)", (pid, token)):
                    if not head or head[0] != "\t":
                        continue
                    row = zenodo_files.row(head[1:], text, head[0])
                    if not row:
                        continue
                    data = dict(zip(row["columns"], (v.strip() for v in row["values"])))
                    if labelled:
                        # Validate the entire source caption after the generated search label.
                        original = re.sub(r"^Table: Search for TIC [0-9]+ — (?:same star|check which star this concerns)\. ", "Table: ", excerpt)
                        if format_hit_excerpt(dict(title=title, part=doi, data=data)).strip() != original:
                            continue
                    else:
                        caption = name[:-4]+(f" ({info['table']})" if info.get("table") else "")+": "
                        if body not in (caption+cells(data), caption+cells(data, 600)):
                            continue
                    if found or EMAIL_RE.search(text):
                        return None
                    found = dict(source="papers_vizier", part=name, place=place, version=sha, **row)
            if found:
                if result and found != result:
                    return None
                result = found
    return result


def open_evidence(hit, shelf_home=None, *, star=None):
    homes = shelves(shelf_home)
    tic = (star or {}).get("tic")
    if tic and (extra := questions.supplement(hit, homes, hit_hash, str(tic))):
        return extra
    for home in homes:
        if got := source_row(hit, home) or complete_fit(hit, home) or kept_passage(hit, home):
            return got
    if is_deposit(hit):
        return deposit_entry(hit, homes, star)
    if hit and "paper" in hit.get("sources", []):
        try:
            return paper_table(hit, homes)
        except zenodo_files.ERRORS:
            return None
    if hit and set(hit) == {"hash"} and star:
        try:
            if old := old_deposit(hit, homes, star):
                return deposit_entry(old, homes, star)
        except zenodo_files.ERRORS:
            return None
    entry = None
    for home in homes:
        if got := code_entry(hit, home, star=star):
            if entry and entry != got:
                return None
            entry = got
    return entry


def source_changed(hit, had, shelf_home=None):
    """True where the shelf keeps the place a judge has read (`had`), but with other content: a newer version in place, or damage.
    A source that is gone, or that only this program can no longer cut, has not changed."""
    for home in shelves(shelf_home):
        lists = Path(os.environ["AUTOLAB_PRIOR_SHELF"]) if os.environ.get("AUTOLAB_FROZEN") else home/"lists"
        for a in (hit or {}).get("addresses", []):
            sid, part, sha = (str(a.get(k) or "") for k in ("source", "part", "version"))
            path = lists/sid/"index.sqlite"
            if part and sha and re.fullmatch(r"[\w-]+", sid) and path.is_file():
                with contextlib.closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
                    if any(x != sha for x, in db.execute("SELECT sha FROM part WHERE name=?", (part,))):
                        return True
            files = [(("zenodo", sha), sha)] if re.fullmatch("[a-f0-9]{64}", sha) else []
            if key := code_files.pin(a, hit.get("sources", [])):
                files.append((key.parts, str(had.get("version") or "")))
            for name, digest in files:
                try:
                    raw = code_files.read(home, name)
                except FileNotFoundError:
                    continue
                except (OSError, ValueError):
                    return True
                if hashlib.sha256(raw).hexdigest() != digest:
                    return True
    return False


# Scope this code to the specific tables and column, never to other SB2 flags.
SB2_LEGENDS = {
    "J/AJ/163/179/table1.tsv": "Petigura et al. 2022, CKS X, J/AJ/163/179/table1, DOI 10.3847/1538-3881/ac51e3",
    "10.3847/1538-3881/ac51e3": "Petigura et al. 2022, CKS X, J/AJ/163/179/table1",
    "J/AJ/155/21/table2.tsv": "Petigura et al. 2018, J/AJ/155/21/table2",
}


# The index's own words (https://vsx.aavso.org/index.php?view=about.vartypes, read 31 Dec 2026), only for the two types that describe spots on one star.
# Types of binaries (RS, ELL, E...) get no legend here: they stay a question about the signal.
VSX_TYPES = {
    "ROT": "Spotted stars that weren't classified into a particular class.",
    "BY": "BY Draconis-type variables ... The light variability is caused by axial rotation of a star with a variable degree of non-uniformity of the surface brightness (spots) and chromospheric activity.",
}


def source_legend(hit, row, shelf_home=None):
    if extra := questions.supplement(hit, shelves(shelf_home), hit_hash):
        return extra
    for a in (hit or {}).get("addresses", []):
        if a.get("id") == "B/vsx/vsx":
            kind = re.search(r"(?:^|; )Type=([^;]*?) *(?:;|$)", hit.get("excerpt", ""), re.M)
            if kind and kind[1] in VSX_TYPES:
                return f"The variable star index's own definition of type {kind[1]}: \"{VSX_TYPES[kind[1]]}\""
        paper = SB2_LEGENDS.get(a.get("part"))
        if paper and ("SB2" in hit.get("excerpt", "") or "SB2" in (row or {}).get("columns", [])):
            if "163/179" in paper:
                return (paper + ' [arXiv:2201.10020, ckscool-mstar-flux.tex:406]: '
                        '"1---No detection of SB2 with $\\Delta m_V \\lesssim 5$~mag and $\\Delta RV \\gtrsim 12$~\\kms; '
                        '2---\\teff < 3500~K, star unfit for ReaMatch; 3---\\vsini > 10~\\kms, star unfit for ReaMatch; '
                        '4---Ambiguous detection; 5---Obvious detection." (1 = no secondary lines detected; does not exclude an unseen companion.)')
            return (paper + ' [arXiv:1711.06377, c4ed5598d4ac-19.tex:609]: '
                    '"1---No detection, 2---Star is unfit for \\ReaMatch: Teff below 3500 K or above 6500K, '
                    '3---Star is unfit for \\ReaMatch: \\vsini above 10~\\kms; 4---Ambiguous detection; 5---Obvious detection." '
                    '(1 = no secondary lines detected; does not exclude an unseen companion.)')
    return ""


def supplies_context(hit, row, shelf_home=None):
    """Replaying an already labelled table supplies no missing legend."""
    if not row:
        return False
    if row.get("source") == "code":
        if "entries" in row:
            entries = row["entries"]
            return (isinstance(entries, list) and bool(entries) and row.get("count") == len(entries)
                    and all(isinstance(e, dict) and e.get("line") for e in entries))
        return True
    if "fit" in row or "passages" in row or source_legend(hit, row, shelf_home):
        return True
    if row.get("source") == "zenodo_files":
        if "excerpt" not in hit:
            return True
        if "text" in row:
            return zenodo_files.folded(row["text"]) not in zenodo_files.folded(hit["excerpt"])
    lines = hit["excerpt"].strip().splitlines()
    return len(lines) < 2 or " | " not in lines[-2] or len(row["columns"]) > len(lines[-2].split(" | "))


def valid_close(cl, hsh, hit=None, star=None, shelf_home=None):
    """An old close-v1 may have re-read only the same excerpt, or an unrelated row."""
    if isinstance(cl, dict) and not pointers.verify(cl, star, hit):
        return False
    pinned = "code" in (hit or {}).get("sources", []) or any(
        a.get("source") == "code" for a in (hit or {}).get("addresses", []))
    verified_sources = ("verified code ", "verified zenodo_files ", "verified papers_vizier ")
    if isinstance(cl, dict) and (pinned or str(cl.get("source")).startswith(verified_sources)):
        hit = hit or dict(hash=hsh)
        import source_context
        opened = source_context.for_close(hit, star, shelf_home)
        if not opened:
            return False
        data = json.dumps(opened, ensure_ascii=False, separators=(",", ":"))
        if cl.get("source_digest") != hashlib.sha256(data.encode()).hexdigest():
            return False
    return bool(isinstance(cl, dict) and cl.get("hash") == hsh and cl.get("quote_stands") is True
                and _norm_quote(cl.get("quote")) and isinstance(cl.get("source"), str) and cl["source"]
                and not cl.get("note")
                and not cl["source"].startswith(("bundle excerpt", "unavailable"))
                and cl.get("opened") == "source-v2" and re.fullmatch("[a-f0-9]{64}", str(cl.get("source_digest"))))


def _parameter_row(hit):
    """Decode only a single ExoFOP parameter row, including the old key=value edition."""
    addresses = hit.get("addresses") or []
    if hit.get("sources") != ["exofop"] or len(addresses) != 1:
        return
    addr = addresses[0]
    if not isinstance(addr, dict) or addr.get("source") != "exofop" or not re.fullmatch(r"planet_parameters \d+", addr.get("id") or ""):
        return
    lines = hit["excerpt"].splitlines()
    if len(lines) == 3 and lines[0] == "Table: the ExoFOP page of the star":
        keys, values = (line.split(" | ") for line in lines[1:])
    elif len(lines) == 2 and lines[1].startswith("name="):
        cells = [cell.partition("=") for cell in lines[1].split(" ; ")]
        keys, values = [c[0] for c in cells], [c[2] for c in cells]
        if any(not c[1] for c in cells):
            return
    else:
        return
    row = dict(zip(keys, values))
    if len(row) != len(keys) or len(keys) != len(values):
        return
    if len(lines) == 2:
        caption = f"parameters of {row['name']} on {row.get('pdate', '')[:10] or '-'}: {row.get('pnotes', '')}"
        if lines[0] != caption.rstrip():
            return
    # Require a bare listing. A disposition, reference or more detailed note may itself be a claim.
    if row.get("pnotes", "") not in ("", "Matches existing TOI", "Matches existing CTOI"):
        return
    if set(row) - {"name", "toi", "pnotes", "pdate", "per", "per_e", "epoch", "dur", "dep_p", "rad", "snr"}:
        return
    if re.search(r"confirm|validat", hit["excerpt"], re.I):
        return
    return row


def _named_planet(name):
    """Use the selected local PS shelf, never the network. Keep alternative published fits as vetoes."""
    path = archives.lists_dir()/"nea_ps/index.sqlite"
    rows = []
    try:
        with contextlib.closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
            for head, text in db.execute("SELECT head,text FROM row WHERE instr(text,?)>0", (name,)):
                parsed = zenodo_files.row(head[1:], text, head[0]) if head else None
                if not parsed:
                    return
                d = dict(zip(parsed["columns"], parsed["values"]))
                if d.get("pl_name") == name:
                    rows.append(d)
    except (OSError, sqlite3.Error):
        return
    default = [d for d in rows if d.get("default_flag") == "1"]
    if len(default) != 1:
        return
    d = default[0]
    if any(r.get("tic_id") != d.get("tic_id") or r.get("hostname") != d.get("hostname") for r in rows):
        return
    return d, [number(r.get("pl_orbper")) for r in rows]


def _different_host(star, d, tic):
    names = [star.get("name") or "", *(star.get("names") or ())]
    keys = set(star.get("keys") or ()) | keys_of(names)
    host = d.get("hostname") or ""
    if (tic == str(star.get("tic")) or tic in map(str, star.get("duplicate_tics") or ())
            or f"TIC {tic}" in keys or host in names or keys_of([host]) & keys):
        return False
    # Compare source numbers only within the same Gaia release.
    gaia = re.fullmatch(r"Gaia (DR[23]) (\d+)", d.get("gaia_id", ""))
    if gaia:
        if f"GAIA {gaia[2]}" in keys:
            return False
        ids = {m[1] for n in names if (m := re.fullmatch(rf"Gaia {gaia[1]} (\d+)", n))}
        if ids:
            return gaia[2] not in ids and len(ids) == 1
    ra, dec, other_ra, other_dec = map(number, (star.get("ra"), star.get("dec"), d.get("ra"), d.get("dec")))
    if None in (ra, dec, other_ra, other_dec):
        return False
    if not (0 <= ra < 360 and 0 <= other_ra < 360 and abs(dec) <= 90 and abs(other_dec) <= 90):
        return False
    return apart(dict(star, ra=ra, dec=dec), other_ra, other_dec) > AGREE


def _foreign_parameter_name(f, hit, bundle):
    """Only the glued-on name is displaced. The listing and all other evidence stand."""
    star = bundle.get("star") or {}
    if not hit or not hit.get("excerpt") or hit_hash(hit["excerpt"]) != f["hash"] or not pointers.verify(f, star, hit):
        return
    row = _parameter_row(hit)
    if not row:
        return
    label = re.fullmatch(r"TIC (\d+)\.(\d{2})(\S.+)", row.get("name", ""))
    if not label or label[1] != str(star.get("tic")) or label[3] not in f["quote"] or f["quote"] not in hit["excerpt"]:
        return
    if f["where"] and not re.match(r"exofop\b", f["where"], re.I):
        return
    periods = [number(s.get("period")) for s in bundle.get("signals") or () if signal_num(s.get("number")) == f["signal"]]
    p = number(row.get("per"))
    if len(periods) != 1 or not ratio(p, periods[0]):
        return
    found = _named_planet(label[3])
    if not found:
        return
    d, fits = found
    tic = re.fullmatch(r"TIC (\d+)", d.get("tic_id", ""))
    q = number(d.get("pl_orbper"))
    if not tic or not q or q <= 0 or any(ratio(t, p) or ratio(t, periods[0]) for t in fits):
        return
    if _different_host(star, d, tic[1]):
        return f"no claim: the row names {label[3]}, which NASA has at TIC {tic[1]} with {q:.3f} d"


def numbered_findings(answers, bundle, *, raw_doc=None, works=None, no_claims=None):
    """Number every distinct finding across all signals and `needs_open` of `bundle`.
    Joins ONLY findings with the same `(signal, hash, says, normalized quote)`.
    Excludes hits belonging to our own publications (by address/record ID only)."""
    own_w = own_works() if works is None else works
    by_hash = {h["hash"]: h for h in ((bundle or {}).get("hits") or ())}
    own_hashes = {h["hash"] for h in ((bundle or {}).get("hits") or ()) if is_own(h, own_w)}
    raw_why = {}
    if isinstance(raw_doc, dict):
        for part in raw_doc.get("parts") or ():
            for f in part.get("found") or ():
                if f.get("hash") and f.get("why"):
                    raw_why[(signal_num(f.get("signal")), f.get("says"), f["hash"])] = f["why"]
    sig_nums = []
    for s in ((bundle or {}).get("signals") or ()):
        n = signal_num(s.get("number"))
        if n and n not in sig_nums:
            sig_nums.append(n)
    for a in answers or ():
        for k in (a.get("signals") or {}):
            n = signal_num(k)
            if n and n not in sig_nums:
                sig_nums.append(n)
    out, seen, multiple = [], set(), set()
    for n in sig_nums:
        sf = signal_findings(answers, n)
        for st_key, says in (("claimed", "claimed"), ("refuted", "refuted"), ("doubts", "doubted")):
            for it in sf[st_key]:
                hsh = (_item_hashes(it) or [""])[0]
                if not hsh or hsh in own_hashes:
                    continue
                quote = str(it.get("quote") or "")
                if "pointer" not in it:
                    quote = quote.strip()
                fk = finding_key(n, hsh, says, quote)
                if len(_item_hashes(it)) > 1:
                    multiple.add(fk)
                if fk in seen:
                    continue
                seen.add(fk)
                kind = str(it.get("kind") or ("paper" if says in ("claimed", "refuted") else "program")).strip().lower()
                out.append(dict(
                    id=f"F{len(out) + 1}",
                    key=fk,
                    signal=n,
                    hash=hsh,
                    says=says,
                    kind=kind,
                    by_whom=str(it.get("by_whom") or "").strip(),
                    where=str(it.get("where") or "").strip(),
                    quote=quote,
                    **{k:it[k] for k in ("pointer","protocol") if k in it},
                    rule=str(it.get("rule") or "").strip(),
                    why=str(it.get("why") or raw_why.get((n, says, hsh)) or it.get("note") or "").strip(),
                ))
    open_map = still_needs_open(answers, bundle)
    for hsh, reason in sorted(open_map.items()):
        if hsh in own_hashes:
            continue
        fk = finding_key("*", hsh, "open", "")
        if fk in seen:
            continue
        seen.add(fk)
        out.append(dict(
            id=f"F{len(out) + 1}",
            key=fk,
            signal="*",
            hash=hsh,
            says="open",
            kind="open",
            by_whom="",
            where=", ".join((by_hash.get(hsh) or {}).get("sources") or ()),
            quote="",
            rule=reason if reason in ("truncated","undecoded") else "",
            why=str(reason or "").strip(),
        ))
    # Filter after numbering so all unrelated judge prompts, IDs and keys stay identical.
    active = []
    for f in out:
        if (f["says"] == "claimed" and f["key"] not in multiple
                and (reason := _foreign_parameter_name(f, by_hash.get(f["hash"]), bundle))):
            if no_claims is not None:
                no_claims.append(dict(f, reason=reason))
        else:
            active.append(f)
    return active


def _load_sidecar(folder, suffix, star_slug_=None, extra_dirs=(), aliases=()):
    allowed = {star_slug(star_slug_)} | {star_slug(a) for a in (aliases or ()) if a and str(a).strip()} if star_slug_ else set()
    sub = suffix.lstrip(".").split(".")[0]    # "judge" or "close"
    paths = []
    for base in [*([Path(folder)] if folder else []), *(Path(d) for d in (extra_dirs or ()) if d)]:
        for sl in sorted(allowed):
            paths += [base/f"{sl}{suffix}", base/sub/f"{sl}{suffix}", base/"reading"/f"{sl}{suffix}"]
        if not allowed and base.is_dir():
            paths += sorted(base.glob(f"*{suffix}"))
    seen = set()
    for p in paths:
        rp = str(p.resolve())
        if rp in seen or not p.is_file():
            continue
        seen.add(rp)
        try:
            doc = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(doc, dict) or doc.get("complete") is False:
            continue
        if allowed:
            sl_doc = star_slug(doc.get("slug") or doc.get("star") or p.name.removesuffix(suffix))
            if sl_doc not in allowed:
                continue
        return doc
    return None


def load_judge(folder, star_slug_=None, extra_dirs=(), aliases=()):
    """Load `<slug>.judge.json` beside reading answers (answers/ is never mutated)."""
    return _load_sidecar(folder, ".judge.json", star_slug_=star_slug_, extra_dirs=extra_dirs, aliases=aliases)


def load_close(folder, star_slug_=None, extra_dirs=(), aliases=()):
    """Load `<slug>.close.json` written by `tools/readers close`."""
    return _load_sidecar(folder, ".close.json", star_slug_=star_slug_, extra_dirs=extra_dirs, aliases=aliases)


def _our_final_record_ok(rec, src, sig_norm, judged=None):
    """Program-only check of our final record for `no obstacle: less information than ours` and `no obstacle: answered by our measurement`:
    1. Final `verdict.json` exists AND `verdict == VALIDATED`.
    2. EVERY deciding rule (excluding earlier-work rules) in `verdict.json` has `decides=True` and `state == HOLDS` (one place for limits: `verdict.py`).
    3. Pixel word is NOT `DIFFERS` (`NOT DECIDED` is allowed when `verdict.py`'s own `no neighbour can be the source` + `NFPP < 0.001` HOLD).
    Returns `(ok: bool, why: str, summary_str: str)`."""
    meas = _signal_measurements(rec, src, sig_norm, judged=judged)
    sv = meas.get("verdict_sig")
    if not isinstance(sv, dict):
        return False, "no final verdict.json for this signal", ""
    vword = str(sv.get("verdict") or "")
    if vword != "VALIDATED":
        return False, f"final verdict is {vword or 'missing'}, not VALIDATED", ""
    rules = [r for r in (sv.get("rules") or ()) if r.get("rule") and not str(r["rule"]).startswith(_EARLIER_RULE_PREFIXES)]
    deciding = [r for r in rules if r.get("decides") is True]
    if not deciding:
        return False, "final verdict.json has no deciding rules", ""
    missing_dec = [r["rule"] for r in rules if r.get("decides") is None]
    if missing_dec:
        return False, f"final verdict rule {missing_dec[0]!r} does not state decides", ""
    bad_dec = [f"{r['rule']}={r.get('state')}" for r in deciding if r.get("state") != vd.YES]
    if bad_dec:
        return False, f"deciding rule does not hold ({bad_dec[0]})", ""
    pw = meas.get("pixels")
    if pw is not None and str(pw).startswith("DIFFERS"):
        return False, f"pixel check is {pw}", ""
    bits = []
    if meas.get("fpp") is not None:
        bits.append(f"FPP={meas['fpp']:.3g}")
    if meas.get("nfpp") is not None:
        bits.append(f"NFPP={meas['nfpp']:.3g}")
    if pw:
        bits.append(f"pixels={pw}")
    return True, "", ", ".join(bits) or "VALIDATED"


_LEFT_OUT = re.compile(r"(?m)^\[(?:\.\.\. \d+ .*?left out: checked .*?\.\.\.|Shown once: .*?)\]$")    # the labels readers.shown_text writes


def _quote_stands_in_hit(quote, hit_obj):
    """True when `quote` is non-empty and appears word for word in `hit_obj` title/excerpt/shown."""
    q = _norm_quote(quote)
    if not q:
        return False
    if not isinstance(hit_obj, dict):
        return False
    hay = _norm_quote(" ".join(str(x or "") for x in (hit_obj.get("title"), hit_obj.get("excerpt"), hit_obj.get("shown"))))
    if q in hay:
        return True
    # A judge can point to all it was shown of a very long text. The program's own notes of what it left out stand in no source:
    # each piece between them must, and in the same order.
    pieces, at = [n for p in _LEFT_OUT.split(str(quote)) if (n := _norm_quote(p))], 0
    if len(pieces) < 2:
        return False
    for piece in pieces:
        at = hay.find(piece, at)
        if at < 0:
            return False
        at += len(piece)
    return True


def _quote_stands(quote, hit_obj, evidence=None, *, extra_shown=()):
    """True when `quote` appears word for word in anything the judge was shown for this hit:
    the hit itself (title/excerpt/shown), opened source_data (JSON, columns/values, passages,
    fit, entries, text), source_legend, column meanings / table_words decoded text, or extra_shown."""
    q = _norm_quote(quote)
    if not q:
        return False
    if _quote_stands_in_hit(quote, hit_obj):
        return True
    told = []
    if isinstance(evidence, str) and evidence:
        told.append(evidence)
    elif isinstance(evidence, dict):
        # Exact compact and standard JSON shown under `Source data:`
        told.append(json.dumps(evidence, separators=(",", ":"), ensure_ascii=False))
        told.append(json.dumps(evidence, ensure_ascii=False))
        row = evidence.get("row") if isinstance(evidence.get("row"), dict) else evidence
        for x in (row or {}).get("passages") or ():
            if isinstance(x, dict):
                told.extend(str(v) for v in x.values() if v)
            elif x:
                told.append(str(x))
        for k in ("legend", "text"):
            if isinstance(evidence.get(k), str) and evidence[k]:
                told.append(evidence[k])
            if isinstance(row, dict) and isinstance(row.get(k), str) and row[k]:
                told.append(row[k])
        if isinstance(row, dict):
            cols = row.get("columns") or ()
            vals = row.get("values") or ()
            if vals:
                svals = [str(v) for v in vals]
                told.extend([" | ".join(svals), ",".join(svals), " ".join(svals)])
            if cols and vals and len(cols) == len(vals):
                told.append(" ".join(f"{c}={v}" for c, v in zip(cols, vals)))
                told.append(" ".join(f"{c}: {v}" for c, v in zip(cols, vals)))
            if isinstance(row.get("fit"), dict):
                told.append(json.dumps(row["fit"], separators=(",", ":"), ensure_ascii=False))
                told.append(json.dumps(row["fit"], ensure_ascii=False))
            if row.get("entries"):
                told.append(json.dumps(row["entries"], separators=(",", ":"), ensure_ascii=False))
                told.append(json.dumps(row["entries"], ensure_ascii=False))
                told.append(json.dumps(row.get("columns") or [], ensure_ascii=False))
                for e in row["entries"]:
                    if isinstance(e, dict):
                        ev = e.get("values") or e.get("filled") or ([e.get("text")] if e.get("text") else [])
                        se = [str(v) for v in ev]
                        told.extend([" ".join(se), ",".join(se), " | ".join(se)])
                        ecols = e.get("columns") or cols
                        if ecols and ev and len(ecols) == len(ev):
                            told.append(" ".join(f"{c}={v}" for c, v in zip(ecols, ev)))
    if isinstance(hit_obj, dict):
        leg = source_legend(hit_obj, evidence if isinstance(evidence, dict) else None)
        if leg:
            told.append(leg)
        cm = columns.format_column_meanings(hit_obj, evidence if isinstance(evidence, dict) else None)
        if cm:
            told.append(cm)
        tw = table_words.format_decoded_row(hit_obj, evidence if isinstance(evidence, dict) else None)
        if tw:
            told.append(tw)
    if isinstance(extra_shown, str):
        extra_shown = (extra_shown,) if extra_shown else ()
    for x in extra_shown or ():
        if isinstance(x, str) and x:
            told.append(x)
    return any(q in _norm_quote(t) for t in told if t)


# A finding of a person or a paper needs two agreeing helpers, or the word of the one who publishes, given after reading the hit itself.
JUDGE_IN_PERSON = "publisher, read in person"


def _shown_context(saved, hit, star, page, by_hash=None):
    """Only accept additional text reproduced from the same source, verbatim."""
    if saved.get("returned") and not (hit or {}).get("excerpt"):    # the cited hit is gone, and its row was shown from the newest search
        import source_context
        back = [(by_hash or {}).get(x) for x in saved["returned"]]
        shown = source_context.returned_text(back) if all(back) else None
        return shown if shown == saved.get("source_context") else ""
    if saved.get("edition") and not (hit or {}).get("excerpt"):    # the cited row left the list, and the history of the list showed it
        import git_editions
        old = git_editions.cited(saved, saved["edition"], star)
        return old[1] if old and old[1] == saved.get("source_context") else ""
    if not passage_files.enabled() or not hit or not saved.get("source_context") or saved.get("hash") != hit.get("hash"):
        return ""
    import source_context
    row = open_evidence(hit, star=star) or source_context.expanded(hit, star)
    legend = source_legend(hit, row)
    data = dict(row=row, legend=legend) if legend else row
    if data != saved.get("source_data"):
        return ""
    extra = source_context.additional(hit, star, data)
    shown = "\n".join(filter(None, (extra, page)))
    if shown != saved["source_context"]:    # with what the paper says around it. What was found there since the vote takes the vote not back
        then = [x for x in source_context.papers(hit, star, data) if x in saved["source_context"]]
        shown = "\n".join(filter(None, (extra, *then, page)))
    return shown if shown == saved["source_context"] else ""


def _lookup_finding_judgment(judge_doc, finding):
    """Match a numbered finding in `judge_doc` strictly by `finding['key']` (never by hash alone!).
    Returns `(judgment_dict_or_None, second_check_dict_or_None, is_old_format: bool)`."""
    if not isinstance(judge_doc, dict):
        return None, None, False
    # New Round 6 format: `format == "judge-v2"` with `findings` list + `judgments` keyed by finding `key` (or `id`)
    if judge_doc.get("format") == "judge-v2":
        jmap = judge_doc.get("judgments") or {}
        smap = judge_doc.get("second_checks") or {}
        fk = finding["key"]
        if fk in jmap:
            return jmap[fk], smap.get(fk), False
        # Also match via findings list if keyed by id
        for jf in judge_doc.get("findings") or ():
            if jf.get("key") == fk:
                fid = jf.get("id")
                return jmap.get(fk) or jmap.get(fid), smap.get(fk) or smap.get(fid), False
        return None, None, False
    # Old R4/R5 format -> signal old format so gate WAITS and triggers re-judging
    return None, None, True


def obstacle_signals(vote, bundle):
    """An absent, empty or unrecognised scope means the entire star."""
    scope = vote.get("signals")
    known = {signal_num(s["number"]) for s in bundle.get("signals") or ()}
    if (vote.get("verdict") == JUDGE_WORD_OBSTACLE and isinstance(scope, list) and scope
            and all(isinstance(n, str) and n.isdigit() and n in known for n in scope)):
        return set(scope)
    return set()


def _both_exclude(f, n, vote, checks, bundle, hit, evidence):
    """Only explicit, sourced votes can narrow an obstacle. Never parse a reason."""
    if not isinstance(checks, dict) or n not in {signal_num(s["number"]) for s in bundle.get("signals") or ()}:
        return False
    for v in (vote, checks.get("first"), checks.get("second")):
        if not isinstance(v, dict) or v.get("key") != f["key"] or v.get("by") or v.get("same_as"):
            return False
        scope = obstacle_signals(v, bundle)
        if (not scope or n in scope or not isinstance(v.get("signals_seen"), list)
                or n not in v["signals_seen"] or v.get("quote_stands") is False
                or not _quote_stands(v.get("quote"), hit, evidence)):
            return False
        for part in v.get("parts", ()):
            if part.get("verdict") == JUDGE_WORD_OBSTACLE:
                named = obstacle_signals(part, bundle)
                if not named or not named <= scope:
                    return False
    return True


def _star_aliases(rec, src, bundle):
    names = list((bundle.get("star") or {}).get("names") or ())
    if (bundle.get("star") or {}).get("name"):
        names.append(bundle["star"]["name"])
    if (bundle.get("star") or {}).get("tic"):
        names.append(f"TIC {bundle['star']['tic']}")
    for folder in (src, rec):
        idi = vd.read(Path(folder)/"identity.json") or {}
        if idi.get("name"): names.append(idi["name"])
        if idi.get("tic"): names.append(f"TIC {idi['tic']}")
        names.extend(x["name"] for x in (idi.get("names") or ()) if isinstance(x, dict) and x.get("name"))
    return list(dict.fromkeys(str(n) for n in names if n))


def _prior_completeness_wait(rec, src):
    """Return WAITS reason if prior.json is missing or a required source other than ESO was not answered in full, else None."""
    p_src = vd.read(src/"prior.json")
    p_rec = vd.read(rec/"prior.json") if src.resolve() != rec.resolve() else p_src
    p_main = p_src or p_rec
    if not p_main:
        return "prior.json is missing"
    expected = (vd.read(rec/"identity.json") or {}).get("related", [])
    searched = (p_main.get("star") or {}).get("related", [])
    for link in expected:
        if not any(x.get("tic") == link["tic"] and set(link["names"]) <= set(x.get("names", [])) for x in searched):
            return f"incomplete prior search for {link['name']}"
    _is_eso = lambda s: str(s.get("id") or "").strip().lower() == "eso" or str(s.get("archive") or "").strip().upper() == "ESO"
    missing_req = [
        str(s.get("name") or s.get("archive") or s.get("id") or "required source")
        for s in vd.silent_sources(p_main)
        if s.get("must", True) and not _is_eso(s)
    ]
    if missing_req:
        return f"incomplete prior search: missing {', '.join(dict.fromkeys(missing_req))}"[:240]
    if not p_main.get("sources") or (p_main.get("code") == 2 and not vd.searched_sources(p_main)):
        return "incomplete prior search: no required sources answered"
    return None


# Empirical 99.9th percentile (nearest rank) of the largest absolute
# leave-one-out residual per planted planet, saved d1 curves at the
# injected orbit, using measure.noise and the depth fit in measure.alone.
# Exam 2 (1,439 TESS) + exam 3 (2,164 TESS, 2,544 Kepler), >=2 kept.
# Rank 6141 of 6147. Six above it. No K2-specific tail was measured.
DIP_LIMIT = 25.62610624681159
DIP_RATIO_REASON = "one dip does not belong to the others (Kunimoto et al. 2025, section 3.6)"


def check_dips(planet):
    """Publication only. Compare kept single depths within each telescope.

    Each depth and the inverse-variance mean without it have independent
    errors under the common-depth model. A disagreement calls for a new
    fit, never automatic removal of the discrepant transit.
    """
    groups = {}
    problems = []
    for row in (planet or {}).get("transits") or ():
        if row.get("state") != "kept":
            continue
        telescope = (row.get("sector") or "").split()
        depth, error = row.get("depth_ppm"), row.get("depth_err_ppm")
        if not telescope or not all(type(x) in (int, float) and math.isfinite(x)
                                    for x in (depth, error)) or error <= 0:
            problems.append("missing or invalid kept depth, error or telescope")
            continue
        groups.setdefault(telescope[0], []).append(row)

    reasons = []
    ratio = worst = None
    for telescope, rows in groups.items():
        if len(rows) < 2:
            continue
        depths = [r["depth_ppm"] for r in rows]
        if telescope == "TESS":
            middle = statistics.median(depths)
            if middle > 0:
                ratio = statistics.fmean(depths) / middle
                if ratio > 1.5:
                    reasons.append(DIP_RATIO_REASON)
            else:
                problems.append("no positive median kept TESS depth")
        weights = [1 / r["depth_err_ppm"]**2 for r in rows]
        total = math.fsum(weights)
        weighted = math.fsum(w*d for w, d in zip(weights, depths))
        for i, (row, w, d) in enumerate(zip(rows, weights, depths)):
            rest, numerator = total-w, weighted-w*d
            if w > total / 2:  # avoid cancellation for a dominant measurement
                rest = math.fsum(v for j, v in enumerate(weights) if j != i)
                numerator = math.fsum(v*x for j, (v, x) in enumerate(zip(weights, depths)) if j != i)
            other = numerator / rest
            z = (d-other) / math.hypot(row["depth_err_ppm"], 1/math.sqrt(rest))
            if worst is None or abs(z) > abs(worst["sigma"]):
                worst = dict(sector=row["sector"], n=row.get("n"), depth_ppm=d,
                             other_ppm=other, sigma=z)
    if worst is None:
        problems.append("fewer than two kept depths from one telescope")
    elif abs(worst["sigma"]) > DIP_LIMIT:
        reasons.append(f"one dip far off ({worst['sector']} #{worst['n']}, {worst['sigma']:+.3f} sigma). "
                       "Inspect that light and fit again")
    if problems:
        reasons.append("dip check unavailable ("+", ".join(dict.fromkeys(problems))+")")
    return dict(tess_ratio=ratio, worst=worst, reason="; ".join(reasons))


def dip_review(record, sig_num):
    """Read the measured signal in the record being screened, never a sibling or prior search."""
    try:
        return check_dips(vd.read(Path(record)/f"planet_{signal_num(sig_num)}.json"))
    except (OSError, ValueError, ArithmeticError, AttributeError, TypeError):
        return dict(reason="dip check unavailable (cannot read kept depths)")


def gate_for_reading(record, sig_num, *, slug, prior_path, works, answers_dir=None, judge_dir=None,
                     hand_bundle_dir=None, bundle_dirs=(), close_dirs=()):
    """Use the same reading in flow, screening and publication. The search path is the original,
    before staging (copying changes its timestamp). A nominated judge may never fall back to raw answers.
    Hand and split readings each have sibling answers, judge and bundle(s) directories.
    """
    if not prior_path or not Path(prior_path).is_file():
        return "WAITS", "no prior search (prior.json)", {}
    search = Path(prior_path)
    if search.name != "prior.json":
        return "WAITS", "expected the original prior.json", {}

    def directories(paths):
        return list(dict.fromkeys(Path(p).resolve() for p in paths if p and Path(p).is_dir()))

    answers = directories((Path(answers_dir)/slug, answers_dir)) if answers_dir else []
    judge = None
    if judge_dir:
        path = Path(judge_dir)/f"{slug}.judge.json"
        if not path.is_file():
            return "WAITS", f"missing judge file {path.name}", {}
        try:
            judge = vd.read(path)
        except (ValueError, OSError):
            judge = None
        if (not isinstance(judge, dict) or not judge or judge.get("complete") is False
                or star_slug(judge.get("slug") or judge.get("star") or slug) != star_slug(slug)):
            return "WAITS", f"invalid or incomplete judge file {path.name}", {}

    hand = Path(hand_bundle_dir)/f"{slug}.json" if hand_bundle_dir else None
    roots = list(dict.fromkeys(Path(d).resolve() for d in bundle_dirs if d))
    lane = Path(judge_dir or answers_dir).resolve().parent if judge_dir or answers_dir else None
    hand_root = Path(hand_bundle_dir).resolve().parent if hand else None
    split = lane and lane != hand_root and any(d.parent == lane for d in roots)
    closes = directories(close_dirs)
    if split:
        # A split judgment must not inherit an old hand closure of the same paper.
        closes = [d for d in closes if d.parent != hand_root]
    stale = "the bundle that was read belongs to an older search"
    bundle = None
    stale_hand = False
    try:
        if hand and hand.is_file() and not split:
            doc = vd.read(hand)
            if not isinstance(doc, dict) or not doc.get("prior_sha256") or not isinstance(doc.get("bundle"), dict):
                return "WAITS", f"invalid hand bundle {hand.name}", {}
            if doc["prior_sha256"] == hashlib.sha256(search.read_bytes()).hexdigest():
                bundle = doc["bundle"]
            elif lane == hand_root:
                return "WAITS", stale, {}
            else:
                # Unpinned input may still have a current, independently made flow bundle.
                stale_hand = True
        if bundle is None:
            candidates = [d/f"{slug}.json" for d in roots]
            current = [p for p in candidates if p.is_file() and p.stat().st_mtime_ns >= search.stat().st_mtime_ns]
            if current:
                doc = vd.read(max(current, key=lambda p: p.stat().st_mtime_ns))
                if not isinstance(doc, dict):
                    return "WAITS", "invalid reading bundle", {}
                if "prior_sha256" in doc and doc["prior_sha256"] != hashlib.sha256(search.read_bytes()).hexdigest():
                    return "WAITS", stale, {}
                bundle = doc.get("bundle", doc)
                if not isinstance(bundle, dict):
                    return "WAITS", "invalid reading bundle", {}
            elif stale_hand:
                return "WAITS", stale, {}
    except (ValueError, OSError):
        return "WAITS", "cannot read the search or reading bundle", {}
    if bundle is not None:
        allowed = {star_slug(slug), *(star_slug(a) for a in _star_aliases(record, search.parent, {}))}
        if (not bundle.get("slug") or star_slug(bundle["slug"]) not in allowed
                or not isinstance(bundle.get("hits"), list)
                or any(not isinstance(h, dict) or not h.get("hash") for h in bundle["hits"])
                or bundle.get("hit_count", len(bundle["hits"])) != len(bundle["hits"])):
            return "WAITS", "invalid or unrelated reading bundle", {}
    state, why, info = earlier_gate(record, sig_num, from_=search.parent, shelf=False, works=works, bundle=bundle,
                                    extra_answer_dirs=answers, judge=judge, extra_close_dirs=closes)
    if state == "OK":
        dips = dip_review(record, sig_num)
        if dips["reason"]:
            return "WAITS", dips["reason"], dict(info, dips=dips)
    return state, why, info


def earlier_gate(record, sig_num, from_=None, judged=None, shelf=None, works=None, extra_answer_dirs=(), bundle=None, extra_judge_dirs=(), judge=None, extra_close_dirs=(), close=None):
    """THE ONE WHITELIST GATE for stage `earlier` (called by `ready.py`, `bulk.py`, `short.py`). Returns `(state, why, info)` in `("OK", "WAITS", "STOPPED")`.
    Combines raw reader answers (`answers/`, never mutated), `judge/<slug>.judge.json` (`judge-v2`, 4 words, keyed by finding key),
    `close/<slug>.close.json`, and our final record (`verdict.json` VALIDATED + all deciding rules HOLDS + pixels not DIFFERS)."""
    rec, src = Path(record), Path(from_) if from_ else Path(record)
    sig_norm = signal_num(sig_num) or str(sig_num)
    if bundle is None:
        bundle = bundle_from_record(src, shelf=shelf, works=works)
        if src.resolve() != rec.resolve() and (rec/"prior.json").is_file():
            b2 = bundle_from_record(rec, shelf=shelf, works=works)
            seen, oseen = {h["hash"] for h in bundle["hits"]}, {x["hash"] for x in bundle.get("needs_open") or ()}
            bundle["hits"].extend(h for h in b2["hits"] if h["hash"] not in seen)
            bundle.setdefault("needs_open", []).extend(x for x in b2.get("needs_open") or () if x["hash"] not in oseen)
            bundle["hit_count"] = len(bundle["hits"])
    aliases = _star_aliases(rec, src, bundle)
    answers = load_answers(src, bundle["slug"], extra_dirs=extra_answer_dirs, aliases=aliases)
    if src.resolve() != rec.resolve():
        answers = load_answers(rec, bundle["slug"], extra_dirs=extra_answer_dirs, aliases=aliases) + answers
    # Never use a different signal's coverage, including a replacement
    # for a missing hit or the clearance of a previous open question.
    answers = [a for a in answers if "asked" not in a or sig_norm in answer_signals(a)]
    bundle, _ = reading_history(answers, bundle)
    jdoc = judge if isinstance(judge, dict) else load_judge(src, bundle["slug"], extra_dirs=extra_judge_dirs, aliases=aliases)
    if jdoc is None and src.resolve() != rec.resolve():
        jdoc = load_judge(rec, bundle["slug"], extra_dirs=extra_judge_dirs, aliases=aliases)
    cdoc = close if isinstance(close, dict) else load_close(src, bundle["slug"], extra_dirs=extra_close_dirs, aliases=aliases)
    if cdoc is None and src.resolve() != rec.resolve():
        cdoc = load_close(rec, bundle["slug"], extra_dirs=extra_close_dirs, aliases=aliases)
    own_w = own_works() if works is None else works
    by_hash = {h["hash"]: h for h in (bundle.get("hits") or ())}
    own_hashes = {h["hash"] for h in (bundle.get("hits") or ()) if is_own(h, own_w)}
    sf = signal_findings(answers, sig_norm)
    open_map = {k: v for k, v in still_needs_open(answers, bundle).items() if k not in own_hashes}
    uncovered = [h for h in uncovered_hits(bundle, answers, sig_norm) if h.get("hash") not in own_hashes]
    if own_hashes:
        sf = dict(
            sf,
            claimed=[x for x in sf["claimed"] if not (set(_item_hashes(x)) & own_hashes)],
            refuted=[x for x in sf["refuted"] if not (set(_item_hashes(x)) & own_hashes)],
            doubts=[x for x in sf["doubts"] if not (set(_item_hashes(x)) & own_hashes)],
        )
    no_claims = []
    all_numbered = numbered_findings(answers, bundle, works=own_w, no_claims=no_claims)
    no_claims = [f for f in no_claims if f["signal"] == sig_norm]
    dismissed = {f["key"] for f in no_claims}
    if dismissed:
        sf["claimed"] = [c for c in sf["claimed"] if finding_key(
            sig_norm, (_item_hashes(c) or [""])[0], "claimed", c.get("quote")) not in dismissed]
    explanation = "".join(f"; {reason}" for reason in dict.fromkeys(f["reason"] for f in no_claims))
    sig_findings = [f for f in all_numbered if f["signal"] in (sig_norm, "*")]
    accepted_doubts = []
    info = dict(
        bundle=bundle, answers=answers, judge=jdoc, close=cdoc,
        findings=sf, numbered=sig_findings, uncovered=uncovered, no_claims=no_claims,
        open_map=open_map, accepted_doubts=accepted_doubts, answered_doubts=accepted_doubts,
    )
    for entry in answers:
        if "editions" in entry:
            pins = entry["editions"]
            if not isinstance(pins,dict) or set(pins) != set(entry.get("hits_read") or ()):
                return "WAITS", "invalid reader editions", info
        for item in entry.get("needs_open") or ():
            if isinstance(item,dict) and item.get("hash") in open_map:
                if not pointers.verify(item, bundle["star"], by_hash.get(item["hash"])):
                    return "WAITS", "changed open pointer", info
    # Check even early exits such as "not this signal". Historical unpointed
    # records still pass through their original gate below.
    for f in sig_findings:
        hit = by_hash.get(f["hash"])
        if not pointers.verify(f, bundle["star"], hit):
            return "WAITS", "reader pointer changed", info
        if not jdoc:
            continue
        vote, checks, _ = _lookup_finding_judgment(jdoc, f)
        pending_votes = [vote]
        if isinstance(checks, dict):
            pending_votes.extend(checks.get(k) for k in ("first","second","third","dissent"))
            pending_votes.extend(checks.get("votes") or [])
        while pending_votes:
            item = pending_votes.pop()
            if not isinstance(item, dict):
                continue
            # The newest search may not have the hit any more: the judge then saw what the finding keeps of it, as here.
            if item.get("unresolved") or not (pointers.verify(item, bundle["star"], hit or dict(hash=f["hash"])) or hit is None and pointers.whole_text(item, bundle["star"], f["hash"])):
                return "WAITS", f"judge pointer {f['hash']}: not judged yet: its place is open or has changed", info
            pending_votes.extend(item.get("parts") or [])
    if sf["unknown"]:
        return "STOPPED", f"unknown reader status {sf['unknown'][0].get('status')!r} (allowed: {', '.join(ANSWER_STATUSES)})", info

    # When NO judge file is present, keep the strict raw-answer whitelist (backward-compatible with raw-only callers/tests)
    if jdoc is None:
        if any("pointer" in f for f in sig_findings):
            return "WAITS", "pointed finding awaits judges", info
        if sf["claimed"]:
            c = sf["claimed"][0]
            return "STOPPED", f"claimed by {c.get('by_whom') or 'others'} ({c.get('where') or '-'}): {c.get('quote') or c.get('note') or ''}"[:240], info
        if sf["refuted"]:
            rf = sf["refuted"][0]
            return "STOPPED", f"refuted by {rf.get('by_whom') or 'others'} ({rf.get('where') or '-'}): {rf.get('quote') or rf.get('note') or ''}"[:240], info
        if (prior_wait := _prior_completeness_wait(rec, src)):
            return "WAITS", prior_wait, info
        # Open hashes may still be closed by `close/<slug>.close.json`
        still_open = _remaining_open_after_close(open_map, cdoc, rec, src, sig_norm, by_hash, bundle.get("star"), judged=judged)
        if still_open:
            fk, fv = next(iter(still_open.items()))
            return "WAITS", f"to be read: needs full file opened ({len(still_open)}): {fk} ({fv})"[:240], info
        uncovered = [h for h in uncovered if h["hash"] not in open_map]
        if uncovered:
            return "WAITS", f"to be read: unread hits ({len(uncovered)} of {len(bundle['hits'])}): {uncovered[0]['hash']} ({', '.join(uncovered[0].get('sources') or [])})"[:240], info
        if not sf["has_answer"]:
            return "WAITS", f"to be read: no reader answer for signal {sig_norm}", info
        if sf["doubts"]:
            rules_map, answered = _verdict_rules_map(rec, src, sig_norm, judged=judged), []
            for d in sf["doubts"]:
                where = d.get("where") or d.get("by_whom") or "-"
                dkind = str(d.get("kind") or "").strip().lower()
                if dkind not in PROGRAM_DOUBT_KINDS:
                    return "STOPPED", f"doubted ({where}): kind {dkind!r} is not in allowed program-doubt kinds {PROGRAM_DOUBT_KINDS}", info
                rkey = str(d.get("rule") or "").strip()
                if rkey not in DOUBT_RULES:
                    return "STOPPED", f"doubted ({where}): rule key {rkey!r} is not an exact key of DOUBT_RULES", info
                rname = DOUBT_RULES[rkey]
                if rname not in rules_map:
                    return "STOPPED", f"doubted ({where}): deciding rule {rname!r} is not in our verdict", info
                rstate, rdec = rules_map[rname]
                if rdec is None:
                    return "WAITS", f"doubted ({where}): rule {rname!r} does not state decides", info
                if rdec is not True:
                    return "STOPPED", f"doubted ({where}): rule {rname!r} does not decide", info
                if rstate != vd.YES:
                    return "STOPPED", f"doubted ({where}): our rule {rname!r} is {rstate}", info
                answered.append(rkey)
                accepted_doubts.append(dict(d, gate_verdict=JUDGE_WORD_ANSWERED, our_value=f"rule {rkey}"))
            return "OK", f"read and free ({len(bundle['hits'])} hits; {len(sf['doubts'])} doubt(s) answered by {', '.join(dict.fromkeys(answered))})"[:240] + explanation, info
        return "OK", f"read and free ({len(bundle['hits'])} hits read by {sf['by'] or 'reader'})" + explanation, info

    # ---- Judge file present: evaluate EVERY numbered finding via the 4-word judge-v2 table
    if judge_doc_is_old := (jdoc.get("format") != "judge-v2" and not jdoc.get("skipped")):
        if sf["claimed"] or sf["refuted"] or sf["doubts"] or open_map:
            return "WAITS", "judge file uses old format; needs re-judging into 4-word judge-v2", info

    if jdoc.get("complete") is False:
        return "WAITS", "incomplete judge file", info
    # A deferred vote is never evidence of clearance, even if its blocker is
    # later settled in person. Report active obstacles first. Once lifted,
    # the existing flow recognizes ": not judged yet" and schedules the judge.
    deferred = jdoc.get("deferred") or {}
    if not isinstance(deferred, dict):
        return "WAITS", "invalid deferred judge checks", info
    keys = {f["key"] for f in sig_findings}
    # What was not asked, for its signal was not in question then, counts while a reading still says it. TIC 206711980.91, EPIC 247562358.01 (2 January 2027): the piece
    # had been read again, or was there in a new edition, and the gate waited for a question that nobody had any more.
    deferred = {**deferred, **{k: n for k, n in (jdoc.get("not_asked") or {}).items() if k in keys}}
    pending = [key for key, signal in deferred.items() if key not in dismissed and (signal in (sig_norm, "*") or key in keys)]
    opened = {f["hash"] for f in sig_findings if f["says"] == "open"}    # also the put-off ones: a reader has seen them
    if pending:
        sig_findings = [f for f in sig_findings if f["key"] not in pending]
        def ends(f):
            """An obstacle of this signal, or of its star where the judges do not free it: the rule by which the round put the rest off."""
            vote = _lookup_finding_judgment(jdoc, f)[0] or {}
            return vote.get("verdict") == JUDGE_WORD_OBSTACLE and (f["signal"] == sig_norm or sig_norm in (obstacle_signals(vote, bundle) or {sig_norm}))
        blocked = any(ends(f) for f in sig_findings)
        back = [h for h in uncovered if h["hash"] in sent_back(answers) and h["hash"] not in read_hashes(answers, sig_norm, bundle)]    # read again and still open: for the judge
        if not blocked and back:    # the whole pieces are read first, and the judges get what is left then
            return "WAITS", f"to be read: unread hits ({len(back)} of {len(bundle['hits'])}): {back[0]['hash']} ({', '.join(back[0].get('sources') or [])})"[:240], info
        if not blocked:
            return "WAITS", f"deferred ({pending[0]}): not judged yet", info

    final_ok, final_why, our_summary = _our_final_record_ok(rec, src, sig_norm, judged=judged)
    waits, stands = [], []    # what is still to be done, and the obstacles that judges left standing: one of these has ended the signal, whatever else is open
    saved = {item["key"]: item for item in (jdoc or {}).get("findings") or () if isinstance(item, dict) and item.get("key")}
    pages, changed = {}, set()
    for f in sig_findings:
        page = passage_files.unseen(passage_files.page(bundle["star"], by_hash.get(f["hash"]), hit_hash), by_hash.get(f["hash"]),
                                    saved.get(f["key"]), _lookup_finding_judgment(jdoc, f)[0])
        pages[f["key"]] = page
        page_id = passage_files.digest(page.encode()) if page else None
        was = saved.get(f["key"], {})
        gone = was.get("edition") and not (by_hash.get(f["hash"]) or {}).get("excerpt")
        if was.get("passage_id") != page_id or gone and not _shown_context(was, None, bundle["star"], page, by_hash):
            waits.append(f"changed source passage ({f['hash']}): not judged yet")
            changed.add(f["key"])
    # 1. Check claimed/refuted first so genuine STOPPED takes precedence over WAITS
    for f in sig_findings:
        if f["says"] not in ("claimed", "refuted"):
            continue
        jdg, sc, is_old = _lookup_finding_judgment(jdoc, f)
        if is_old:
            waits.append("judge file uses old format; needs re-judging")
            continue
        if not jdg:
            return "STOPPED", f"{f['says']} by {f['by_whom'] or 'others'} ({f['where'] or '-'}): {f['quote']}"[:240], info
        if jdg.get("verdict") == JUDGE_WORD_SUPPLY:
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): SUPPLY ({jdg.get('reason') or 'source unavailable'})")
            continue
        v1 = (sc or {}).get("first", {}).get("verdict") if isinstance(sc, dict) else jdg.get("verdict")
        v2 = (sc or {}).get("second", {}).get("verdict") if isinstance(sc, dict) else None
        if jdg.get("by") == JUDGE_IN_PERSON: v1 = v2 = jdg.get("verdict")
        if v1 == JUDGE_WORD_OBSTACLE and (v2 in (None, JUDGE_WORD_OBSTACLE)):
            return "STOPPED", f"{f['says']} by {f['by_whom'] or 'others'} ({f['where'] or '-'}): {f['quote']}"[:240], info
        if not (v1 in JUDGE_WORDS and v2 in JUDGE_WORDS and v1 == v2):
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): needs two agreeing judges (got {v1!r} / {v2!r})")
            continue
        if v1 == JUDGE_WORD_NOT_THIS:
            continue
        if v1 in JUDGE_WORDS_OUR_SIDE:
            q_used = jdg.get("quote") or f["quote"]
            if by_hash.get(f["hash"]) and not _quote_stands(q_used, by_hash[f["hash"]], jdg.get("opened")):
                waits.append(f"{f['says']} ({f['hash']}): judge quote does not stand in source")
            elif not final_ok:
                waits.append(f"{f['says']} ({f['where'] or f['hash']}): {final_why}")
            continue
        return "STOPPED", f"{f['says']} ({f['where'] or '-'}): {f['quote']}"[:240], info

    # 2. Prior completeness (N1/N2)
    if (prior_wait := _prior_completeness_wait(rec, src)):
        return "WAITS", prior_wait, info

    # 3. Unread hits & missing reader answer. A hit that a reader saw and left open is no unread hit: it stands as an open finding of its own and is weighed in 4
    uncovered = [h for h in uncovered if h.get("hash") not in opened]
    if uncovered:
        return "WAITS", f"to be read: unread hits ({len(uncovered)} of {len(bundle['hits'])}): {uncovered[0]['hash']} ({', '.join(uncovered[0].get('sources') or [])})"[:240], info
    if not sf["has_answer"]:
        return "WAITS", f"to be read: no reader answer for signal {sig_norm}", info

    # Machine answers are valid only while independently reproducible here.
    import companion_numbers
    numeric = None
    # 4. Evaluate doubts and open findings (each numbered finding evaluated independently)
    for f in sig_findings:
        if f["says"] in ("claimed", "refuted"):
            continue
        jdg, sc, is_old = _lookup_finding_judgment(jdoc, f)
        stand = (waits if f["key"] in changed else stands).append    # an obstacle whose source has changed since is asked about once more
        hit = evidence = None
        if f["says"] == "open" and jdg and jdoc.get("evidence_tag"):
            hit = by_hash.get(f["hash"]) or dict(hash=f["hash"])    # the text of an older search can be gone from the bundle, while its whole passage is on the shelf
            evidence = open_evidence(hit, star=bundle.get("star"))
            now = evidence if supplies_context(hit, evidence) else None
            if now is None and jdg.get("opened") and not source_changed(hit, jdg["opened"]):    # A source the shelf has lost since takes nothing back from judges who had it before them.
                evidence = jdg["opened"]
            elif now != jdg.get("opened"):    # for a clearance and for an obstacle alike
                waits.append(f"open ({f['hash']}): not judged yet with the source that is on the shelf now")
                continue
        if f["says"] == "open" and jdg and jdg.get("verdict") == JUDGE_WORD_OBSTACLE:
            if f["signal"] == "*" and jdg.get("signals"):
                if _both_exclude(f, sig_norm, jdg, sc, bundle, by_hash.get(f["hash"]), evidence):
                    # A separate full-source obstacle still counts against a passage-only reading.
                    closed = (cdoc or {}).get("closed") or {}
                    cl = closed.get(f["hash"]) or closed.get(f["key"])
                    if not jdg.get("opened") and isinstance(cl, dict) and cl.get("verdict") == JUDGE_WORD_OBSTACLE:
                        stand(f"open ({f['hash']}): obstacle after closing")
                    continue
                if sig_norm not in obstacle_signals(jdg, bundle) and not (isinstance(sc, dict) and sc.get("second")):
                    waits.append(f"open ({f['hash']}): not judged yet by a second judge for signal {sig_norm}")
                else:
                    stand(f"open ({f['hash']}): obstacle for signal {sig_norm}" + ("" if sig_norm in obstacle_signals(jdg, bundle) else ", the judges do not agree to leave it out"))
                continue
            if jdg.get("opened"):
                stand(f"open ({f['hash']}): obstacle in the opened source")
                continue
        # If an open finding was closed by `tools/readers close`, check its close record first. That was one reading for a judge who had no source.
        # Two judges who had the whole source, as it is on the shelf now, stand above it (for obstacles see the lines before).
        if f["says"] == "open" and isinstance(cdoc, dict) and not (jdg and jdg.get("opened") and sc):
            cl = (cdoc.get("closed") or {}).get(f["hash"]) or (cdoc.get("closed") or {}).get(f["key"])
            if isinstance(cl, dict) and cl.get("verdict") == JUDGE_WORD_OBSTACLE:
                stand(f"open ({f['hash']}): obstacle after closing")
                continue
            if valid_close(cl, f["hash"], by_hash.get(f["hash"]), bundle.get("star")) and cl.get("verdict") in JUDGE_WORDS:
                cv = cl["verdict"]
                if cv == JUDGE_WORD_NOT_THIS:
                    continue
                if cv in JUDGE_WORDS_OUR_SIDE:
                    if not cl.get("quote_stands"):
                        waits.append(f"open ({f['hash']}): close quote does not stand in source")
                    elif not final_ok:
                        waits.append(f"open ({f['hash']}): {final_why}")
                    else:
                        accepted_doubts.append(dict(f, gate_verdict=cv, our_value=our_summary, judge_why=""))
                    continue
                stand(f"open ({f['where'] or f['hash']}): obstacle after closing")
                continue
        if is_old:
            waits.append("judge file uses old format; needs re-judging")
            continue
        if not jdg:
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): not judged yet")
            continue
        verdict_word = jdg.get("verdict")
        if verdict_word == JUDGE_WORD_SUPPLY:
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): SUPPLY ({jdg.get('reason') or 'source unavailable'})")
            continue
        if verdict_word not in JUDGE_WORDS:
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): invalid/missing judge word {verdict_word!r}")
            continue
        # Only a judge that was given opened sources (evidence_tag) can be asked for them. Older complete judgments keep the rule they were made under.
        if f["says"] == "open" and verdict_word != JUDGE_WORD_OBSTACLE and jdoc.get("evidence_tag"):
            extra = _shown_context(saved.get(f["key"], {}), hit, bundle["star"], pages[f["key"]], by_hash)
            if not _quote_stands(jdg.get("quote"), hit, evidence, extra_shown=extra):
                waits.append(f"open ({f['hash']}): the quote does not stand in the source")
                continue
            # Where the whole row or passage could not be opened, the passage itself is judged, always by two readings.
            if not (evidence and score_only(evidence) and verdict_word == JUDGE_WORD_LESS_INFO):
                if not isinstance(sc, dict) or not all(
                        isinstance(sc.get(k), dict) and sc[k].get("verdict") == verdict_word
                        and _quote_stands(sc[k].get("quote"), hit, evidence, extra_shown=extra) for k in ("first", "second")):
                    waits.append(f"open ({f['hash']}): needs two agreeing readings of the source")
                    continue
        automated = jdg.get("by") == companion_numbers.BY
        if automated:
            if numeric is None:
                numeric = companion_numbers.measure(rec)
            rules = (_signal_measurements(rec, src, sig_norm, judged=judged).get("verdict_sig") or {}).get("rules", [])
            if not companion_numbers.current(f, jdg, numeric, rules):
                waits.append(f"doubted ({f['hash']}): companion measurements or certain-companion verdict need updating")
                continue
        # Human / paper doubts require TWO agreeing judges for any `no obstacle:` clearance
        needs_two = (f["says"] == "doubted" and ("pointer" in f or f["kind"] not in PROGRAM_DOUBT_KINDS))
        if needs_two and not automated and verdict_word != JUDGE_WORD_OBSTACLE:
            v1 = (sc or {}).get("first", {}).get("verdict") if isinstance(sc, dict) else None
            v2 = (sc or {}).get("second", {}).get("verdict") if isinstance(sc, dict) else None
            if jdg.get("by") != JUDGE_IN_PERSON and not (v1 == verdict_word and v2 == verdict_word):
                waits.append(f"doubted ({f['where'] or f['hash']}): human/paper finding needs two agreeing judges (got {v1!r} / {v2!r})")
                continue
        if verdict_word == JUDGE_WORD_OBSTACLE:
            stand(f"{f['says']} ({f['where'] or f['hash']}): {f['quote'] or 'obstacle'}")
            continue
        if verdict_word == JUDGE_WORD_NOT_THIS:
            continue
        # `no obstacle: less information than ours` OR `no obstacle: answered by our measurement`
        q_used = jdg.get("quote") or f["quote"]
        ev_for_quote = jdg.get("opened") or (open_evidence(by_hash[f["hash"]], star=bundle.get("star")) if by_hash.get(f["hash"]) else None)
        extra = _shown_context(saved.get(f["key"], {}), by_hash.get(f["hash"]), bundle["star"], pages[f["key"]], by_hash)
        if by_hash.get(f["hash"]) and not _quote_stands(q_used, by_hash[f["hash"]], ev_for_quote, extra_shown=extra):
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): judge quote does not stand in source")
            continue
        if not final_ok:
            waits.append(f"{f['says']} ({f['where'] or f['hash']}): {final_why}")
            continue
        accepted_doubts.append(dict(f, gate_verdict=verdict_word, our_value=our_summary, judge_why=""))

    if stands or waits:
        # A doubt first, since an open place may still be opened and freed. What only one of two judges holds against this signal comes last.
        stands.sort(key=lambda w: (w.startswith("open ("), w.endswith("leave it out")))
        return "WAITS", (stands or waits)[0][:240], info
    if pending:
        return "WAITS", f"deferred ({pending[0]}): not judged yet", info
    if accepted_doubts:
        return "OK", f"read and free ({len(bundle['hits'])} hits; {len(accepted_doubts)} finding(s) cleared against {our_summary})"[:240] + explanation, info
    return "OK", f"read and free ({len(bundle['hits'])} hits read by {sf['by'] or 'reader'})" + explanation, info


def _remaining_open_after_close(open_map, cdoc, rec, src, sig_norm, by_hash, star, judged=None):
    if not open_map or not isinstance(cdoc, dict):
        return open_map
    closed = cdoc.get("closed") or {}
    final_ok, _, _ = _our_final_record_ok(rec, src, sig_norm, judged=judged)
    rem = {}
    for hsh, reason in open_map.items():
        cl = closed.get(hsh)
        if valid_close(cl, hsh, by_hash.get(hsh), star) and cl.get("verdict") in JUDGE_WORDS:
            if cl["verdict"] == JUDGE_WORD_NOT_THIS:
                continue
            if cl["verdict"] in JUDGE_WORDS_OUR_SIDE and cl.get("quote_stands") and final_ok:
                continue
        rem[hsh] = reason
    return rem


MOST = 6    # a list that nobody reads to the end helps nobody. What is left over stands together in one entry
COPY = re.compile(r"(?i)exofop|\bnea[_-]|toi[_-]?(?:used|upload|list|table|catalog|cat|hosts_list)|(?:^|/)c?tois?\.(?:csv|json)|cumulative|pscomp|(?:^|/)ps[_.-]|input_list|target_(?:list|queue)|prior.?(?:art|ch)")    # files that repeat the public lists


FATE = re.compile(r"(?i)validat|false.positive|\bFPs?\b|refut|eclipsing|blend|\bNEB\b|\bn?fpp|astrophysical|stellar companion|binary|\bSB[12]\b|dispos|centroid|confirm")
PUBLIC = ("nea_toi", "nea_koi", "nea_koi25", "nea_k2", "nea_ps", "exofop_toi", "exofop_ctoi")


def sorted_out(results, papers, who, claimed=(), shelf=None):
    """(what only a reader can decide, what only names the star). CLAIMED stands first, then items that a person must read, then papers that say something of their own about the signal, then grouped repeats."""
    results, papers = _own_filter(results, papers)
    works = own_works()
    _, needs_read = _classify_claims(results, who, papers=papers, shelf=shelf)
    single, rest = [], []
    for c in claimed or ():
        if is_own(c, works):
            continue
        single.append(dict(rank=-1, what="CLAIMED", title=c.get("title") or c.get("id"), year=str(c.get("when") or "")[:4] or None, url=c.get("url"), id=c.get("id"),
                           who=c.get("who"), where=c.get("where"), when=c.get("when"), why=f"CLAIMED validated/confirmed by {c.get('who')} at {c.get('where')} ({c.get('when') or 'undated'})", passages=[c.get("words") or ""]))
    read_ids = set()
    for nr in needs_read:
        single.append(nr)
        if nr.get("id"):
            read_ids.add(str(nr["id"]))
        if nr.get("url"):
            read_ids.add(str(nr["url"]))
    groups = dict(signal=("{n} papers that list the signal in a table or give its period", 2), follow=("{n} papers with observations of the star or a companion", 3), text=("{n} papers that name the star in their text", 4), lists=("{n} deposits, repositories and pages with the signal in a list", 4), more=("{n} more of the kinds above", 5))
    many = {k: [] for k in groups}
    known = any(h.get("signal") == "this" and h["what"] != "OTHER PLANET" for s in results if s["id"] in PUBLIC for h in s["hits"])    # then a copy of the public list says nothing new
    seen = {m[1] for w in papers for m in [re.search(r"zenodo\.(\d+)", f"{w['id']} {w['url']}")] if m}
    plain = lambda t: re.sub(r"[^a-z0-9]+", "", str(t).lower())
    titles = {plain(w["title"]) for w in papers}
    for w in papers:
        quotes_, rows = w["passages"], w.get("rows") or []
        entry = dict(what=w["claim"] or "paper", title=w["title"], year=w["year"], url=w["url"], id=w["id"], passages=[q["text"] for q in quotes_], why="")
        if w["state"] == "name not found in the text" or not quotes_ and w["subject"] and not re.search(r"(?i)astro|space|physics", w["subject"]):
            continue
        words, named_ = " ".join(q["text"] for q in quotes_), {n[0] for n in names_in(w["title"])} & who["keys"]
        fate = next((r for r in rows if r["signal"] == "this" and (r["what"] in ("VALIDATED", "CONFIRMED", "FALSE POSITIVE") or re.search(r"(?i)\bn?fpp\w? ", r["text"]))), None)
        ours = w["signal"] or any(r["signal"] == "this" for r in rows)
        planet = who["planet"] and any(who["planet"] in q["planets"] for q in quotes_)
        deposit = "zenodo." in f"{w['id']} {w['doi']}"
        near = " ".join(q["text"] for q in quotes_ if q["period"] or who["planet"] in q["planets"] or len(quotes_) == 1)
        if w["claim"] and (ours or not who["periods"]):
            single.append(dict(entry, rank=0, why=f"its title makes a claim about the star, and it gives the period{', '+w['signal'] if w['signal'] else ''}" if ours else "its title makes a claim about the star"))
        elif w.get("against_items"):
            single.append(dict(entry, rank=1, what="AGAINST", why="; ".join(x["words"] for x in w["against_items"])[:250], answered_by=next((x["answered_by"] for x in w["against_items"] if x.get("answered_by")), None)))
        elif fate:
            single.append(dict(entry, rank=1, what=fate["what"] if fate["what"] != "MENTION" else "paper", why="its table judges this signal: "+str(fate["says"])))
        elif named_ and not (deposit and known and not w["claim"]):
            single.append(dict(entry, rank=1 if ours or planet else 2, why="its title names the star"+(", and it has this signal" if ours or planet else "")))
        elif deposit and known:
            many["lists"].append(dict(entry, why="a deposit that has the star"))
        elif ours or planet:
            if not known or FATE.search(near) and not rows:
                single.append(dict(entry, rank=1 if not known else 2, why=f"gives the period, {w['signal']}" if w["signal"] else "has this signal"))
            else:
                many["signal"].append(dict(entry, why="gives the period" if w["signal"] else "has this signal"))
        elif any(r["kind"] == "follow-up" for r in rows) or quotes_ and not rows and FATE.search(words):
            many["follow"].append(dict(entry, why="observed the star or speaks of a companion, a blend or a validation"))
        elif any(r["kind"] == "planet" for r in rows) or quotes_ and not rows:
            many["text"].append(dict(entry, why=w["state"]))
        else:
            rest.append(dict(entry, why="only the star's own data are in its table" if rows else f"a full-text search found it, but {w['read']}"))
    found = {}
    for s in results:
        for h in s["hits"]:
            url = str(h.get("url"))
            if str(h.get("id") or "") in read_ids or (url and url in read_ids):
                continue
            if h.get("work") or h["what"] == "OBSERVED" or h.get("signal") == "other" or url.rsplit("/", 1)[-1] in seen or s["id"].startswith(("nea_", "exofop_toi", "viz_", "vizier_", "encyclopaedia", "exofop_ctoi", "speeds")) or s["id"] == "auto_fpp" and h["what"] in ("CANDIDATE", "MENTION"):
                if h.get("against"):
                    single.append(dict(rank=1, what="AGAINST", title=s["name"], year=None, url=url, id=h.get("id"), why="speaks against a planet without settling it", passages=[h["against_words"]]))
                continue
            if s["id"] == "surveys" and "binary" not in h["says"] and not re.search(r"type E", h["says"]) or h.get("section") in ("files", "tois", "ctois") or h.get("section") and h["section"] not in ("notes", "planet_parameters") or h.get("section") == "planet_parameters" and re.search(r"by (?:None|TESS project|\w*project|tfopwg\w*) on", h.get("says") or ""):
                continue
            if s["id"] == "code" and any(h["repository"].lower() == r[0].lower() for r in (*WATCHED, ("macrogrants/skydex",), ("WoshuaJolk/skydex",))):
                continue    # read as a list already
            top = re.sub(r"(https://github.com/[^/]+/[^/]+).*", r"\1", url)
            title = h.get("title") or s["name"]
            copied = COPY.search(str(h.get("id"))) or s["id"] == "code" and not {n[0] for n in names_in(str(h.get("title")).replace("/", " "))} & who["keys"]
            strong = h["signal"] == "this" and h["what"] in ("VALIDATED", "FALSE POSITIVE", "CONFIRMED") and not copied
            rank = 1 if strong else 9 if copied else 2 if h["signal"] == "this" else 3 if s["id"] in ("exofop_notes", "surveys") or h.get("section") else 8
            g = found.setdefault(top if s["id"] == "code" or plain(title) == plain(s["name"]) or len(plain(title)) < 25 else plain(title), dict(rank=rank, what=h["what"], title=title, year=h.get("year"), url=top, id=h.get("id"), why="", passages=[], n=0, named=bool({n[0] for n in names_in(str(h.get("title")))} & who["keys"])))
            g["n"] += 1
            if rank < g["rank"] or rank == g["rank"] and len(g["passages"]) < 2:
                g["passages"] = (g["passages"] if rank == g["rank"] else [])+[" ".join(str(h.get("says") or h.get("text")).split())[:2*AROUND]]
                g.update(rank=rank, what=h["what"], id=h.get("id"), why=f"has this signal ({h['how']})" if h["signal"] == "this" else "speaks of the star")
    for key, g in found.items():
        g["why"] += f", {g.pop('n')} entries"
        star_named = g.pop("named")
        if g["rank"] > 7 or key in titles:
            rest.append(g)
        elif g["rank"] == 1 or g["rank"] == 2 and (not known or star_named):
            single.append(g)
        else:
            many["lists" if g["rank"] == 2 else "follow" if FATE.search(" ".join(g["passages"])) else "text"].append(g)
    year = lambda x: -int(x["year"]) if str(x.get("year") or "").isdigit() else 0
    single.sort(key=lambda x: (x["rank"], year(x)))
    many["more"] = [x for i, x in enumerate(single) if i >= MOST and x["rank"] > 0]
    out = [x for i, x in enumerate(single) if i < MOST or x["rank"] <= 0]
    for k, (title, rank) in groups.items():
        some = sorted(many[k], key=year)
        if len(some) == 1:
            out.append(dict(some[0], rank=rank))
        elif some:
            out.append(dict(rank=rank, what="MENTION", title=title.format(n=len(some)), year=None, id="", url=some[0]["url"], why=listing(f"{str(x['title'])[:70]} ({x['year'] or '-'})" for x in some[:5])+(" ..." if len(some) > 5 else ""), passages=[], members=[{f: x[f] for f in ("title", "year", "url", "id", "why")} | dict(passage=(x["passages"] or [""])[0]) for x in some]))
    out.sort(key=lambda x: x["rank"])
    return out, [{f: x.get(f) for f in ("title", "year", "url", "id", "why")} for x in rest]


# ---- what a paper may say, made from the states and nothing else
def listing(words):
    words = list(dict.fromkeys(words))
    comma = "; " if any(", " in re.sub(r"\([^)]*\)", "", w) or " and " in re.sub(r"\([^)]*\)", "", w) for w in words) and len(words) > 2 else ", "
    return words[0] if len(words) == 1 else comma.join(words[:-1])+(comma if comma == "; " else " ")+"and "+words[-1] if words else ""


def day(text):
    d = datetime.datetime.strptime(text[:10], "%Y-%m-%d")
    return f"{d.day} {d:%B %Y}"


def called(some):
    """The names of sources as a sentence would say them. Tables of one archive stand together."""
    groups, out = {}, []
    for s in some:
        if s.get("group"):
            groups.setdefault(s["group"], []).append(s["part"])
            if len(groups[s["group"]]) == 1:
                out.append(s["group"])
        else:
            out.append(s["name"])
    return listing(f"the {x} ({listing(groups[x])})" if x in groups else x for x in out)


def sentences(who, results, made_utc=None):
    """Plain sentences. Each is made from verdict.searched_sources / verdict.silent_optional so none can say that something was searched that did not answer."""
    done = vd.searched_sources(results)
    silent_all = vd.silent_sources(results)
    lists, live = [s for s in done if s["kind"] == "list"], [s for s in done if s["kind"] != "list"]
    empty = [s for s in done if s["state"] == "NOTHING"]
    partly = [s for s in silent_all if s.get("must", True) and s["state"] == "NOT ANSWERED IN FULL"]
    out = dict(searched="", found="", not_reached="", cannot_hold="", control="")
    days = lambda some, k: listing(sorted({day(s[k]) for s in some if s[k]}, key=lambda d: datetime.datetime.strptime(d, "%d %B %Y")))
    if live:
        out["searched"] += f"On {days(live, 'asked_utc')} I asked {called(live)} for {who['name']} by its names or by its place in the sky, with {sum(s['queries_on_the_star'] for s in live)} questions about this star. "
    if lists:
        out["searched"] += f"I also searched copies of {called(lists)} by name and by place. The copies were made on {days(lists, 'as_of')}."
    if partly:
        words = called(partly)
        out["searched"] += f" {words[:1].upper()}{words[1:]} had more entries than were read."
    classes, titles = {}, {}
    for s in done:
        for h in s["hits"]:
            if h.get("signal") == "this" and h.get("says") == BY_TITLE:    # what a title claims is said as no more than that
                titles.setdefault(h.get("what"), {}).setdefault(re.sub(r"[^a-z0-9]", "", h["title"].lower()), (str(h.get("id")), s["name"]))
            elif h.get("signal") == "this" and h.get("what") in ("CONFIRMED", "VALIDATED", "FALSE POSITIVE", "CANDIDATE") and s["id"] != "code":
                classes.setdefault(h.get("what"), {}).setdefault(s["name"], s)
    words = {"CONFIRMED": "as a confirmed planet", "VALIDATED": "as a validated planet", "FALSE POSITIVE": "as a false positive", "CANDIDATE": "as a candidate"}
    if classes or titles:
        out["found"] = " ".join([f"The signal is listed {words[c]} in {called(classes[c].values())}." for c in words if c in classes]+[f"By {'its title' if len(titles[c]) == 1 else 'their titles'}, {listing(i for i, _ in titles[c].values())} {'reports' if len(titles[c]) == 1 else 'report'} it {words[c]}." for c in words if c in titles])
    elif done:
        out["found"] = "None of the sources that answered lists the signal."
    seen = {}
    for s in done:
        for h in s["hits"]:
            if h.get("what") == "OBSERVED" and h.get("instrument"):
                seen.setdefault(s["archive"], {}).setdefault(h["instrument"], set()).add(h.get("id"))
    if seen:
        out["found"] += " Observations of the star are in "+listing(f"{'the ' if 'Archive' in a else ''}{a} ({listing(f'{len(v)} with {i}' for i, v in some.items())})" for a, some in seen.items())+"."
    doubts = {}
    for s in done:
        for h in s["hits"]:
            if h.get("against") and s["id"] != "code":
                key = re.sub(r"[^a-z0-9]", "", h["against_words"].split("note: ")[-1].lower())
                doubts.setdefault(key, (h["against_words"], []))[1].append(s)
    if doubts:
        out["against"] = " ".join(f"{(words := called({x['id']: x for x in some}.values()))[:1].upper()}{words[1:]} {'speak' if len({x['id'] for x in some}) > 1 or called(some[:1]).count('(') and 'tables' in called(some[:1]) else 'speaks'} against a planet without settling it: \"{said}\"." for said, some in list(doubts.values())[:5])
    told = {n for some in classes.values() for n in some} | {s["name"] for s in done if any(h.get("says") == BY_TITLE and h.get("signal") == "this" for h in s["hits"])} | {s["name"] for s in done if any(h.get("what") == "OBSERVED" for h in s["hits"])}
    named = [s for s in done if s["hits"] and s["name"] not in told]
    if named:
        out["found"] += f" The star also comes up, without a clear statement on this signal, in {called(named)}."
    if empty:
        out["found"] += f" {'The other source' if len(empty) == 1 else f'The other {len(empty)} sources'} that answered {'has' if len(empty) == 1 else 'have'} no entry on the star."
    gone = {}
    for s in silent_all:
        if s.get("must", True) and s["state"] == "NOT REACHED":
            r = s["reason"]
            gone.setdefault("no answer in time" if "timeout" in r else (re.search(r"HTTP \d+", r) or ["no answer that can be trusted"])[0], []).append(s)
    parts = []
    if gone:
        parts.append(f"I could not search {listing(f'{called(some)} ({why})' for why, some in gone.items())}, so nothing is said here about what is in there.")
    _, _, _, opt_sent = vd.silent_optional(results, made_utc=made_utc)
    if opt_sent:
        parts.append(opt_sent)
    if parts:
        out["not_reached"] = " ".join(parts)
    never = {}
    for s in results:
        if s["state"] == "CANNOT HOLD IT":
            never.setdefault(s["reason"], []).append(s)
    for why, some in never.items():
        words = called(some)
        out["cannot_hold"] += f"{words[:1].upper()}{words[1:]} cannot hold this star, because {why}. "
    if empty:
        out["control"] = f"Each source without an entry was asked in the same way for another star that it must have, and gave the entry known to be there ({listing(sorted({s['control']['star'] for s in empty}))}). These questions are not counted above."
    return {k: " ".join(v.split()) for k, v in out.items()}


def is_complete(results):
    """True only when every required source (must=True, or key 'must' absent) answered in full.
    Uses verdict.unheard() as the single source of truth; optional sources (must=False) never hold up completeness, also on 429 or 403."""
    return not vd.unheard(results)


_UNREFEREED_CLAIM_SOURCES = frozenset({"zenodo", "zenodo_files", "datacite", "skydex", "skydex_files", "code"})


def verdict(results, who):
    """0 the search is complete, 2 a required source is missing, 3 somebody has already validated, confirmed or rejected this signal. Un-refereed deposits/repos/Skydex validation claims stay CLAIMED (code != 3)."""
    foreign, _ = _own_filter(results)
    def same_signal(h):
        how = str(h.get("how") or "")
        if h.get("how") in (RATIOS[0][1], "the same number", None):
            return True
        return how.startswith("its text") and "(half the period)" not in how and "(twice the period)" not in how
    if any(
        h.get("signal") == "this"
        and h.get("what") in ("CONFIRMED", "VALIDATED", "FALSE POSITIVE")
        and same_signal(h)
        and not (h.get("what") in ("CONFIRMED", "VALIDATED") and (s.get("id") in _UNREFEREED_CLAIM_SOURCES or str(s.get("id") or "").startswith("git_")))
        for s in foreign
        for h in s["hits"]
    ):
        return 3
    if any(s.get("id") == "around" and h.get("what") == "FALSE POSITIVE" for s in foreign for h in s["hits"]):    # compared with the errors of both clocks: half and twice the period count too
        return 3
    return 0 if is_complete(results) else 2


# ---- the whole search
def all_sources(shelf=None):
    return [as_source(x) for x in LISTS]+LIVE


def renew(net, shelf, hours, say=print, only=None, patient=False):
    """All lists, side by side."""
    net.patient = patient

    def one(x):
        begin = time.monotonic()
        before = shelf.meta("small_lists").get("at") if x["id"] == "small_lists" else None
        meta = shelf.refresh(x, net, hours, patient=patient)
        if say and x["id"] == "small_lists" and meta.get("at") != before and not meta.get("failed"):
            say("  list small_lists: "+(", ".join(meta["changed"]) or "no changes"))
        if say and (time.monotonic()-begin > 1 or meta.get("failed") and patient):
            say(f"  list {x['id']}: {meta.get('rows', 0)} rows of {str(meta.get('at'))[:10]}, {time.monotonic()-begin:.0f} s"+(f" · NOT RENEWED: {meta['failed']}" if meta.get("failed") else "")+(" · "+x.get("rest", "the attached files of {} deposits are still to be fetched").format(len(meta["waiting"])) if meta.get("waiting") else ""))
        return meta
    days = shelf.meta("zenodo_files").get("at")
    with ThreadPoolExecutor(8) as pool:
        metas = list(pool.map(one, [x for x in LISTS if not only or x["id"] in only]))
    if (shelf.home/"zenodo_files/index.sqlite").is_file() and (patient or shelf.meta("zenodo_files").get("at") != days):
        zenodo_history(shelf.home/"zenodo_files", patient, say)
    return metas


def zenodo_history(folder, patient=False, say=None):
    """The earlier versions of the records on the shelf, asked with the list itself: a row of a later version has the day of the first version in which it stands.
    This was a step of its own after the renewal, and one other list that failed left every new version without a day. A patient call also reads the older files.
    A silent Zenodo leaves the day uncertain and does not make the list a failed one."""
    import zenodo_days
    try:
        with contextlib.redirect_stdout(io.StringIO()) as lines:
            zenodo_days.update(folder, folder/"days.sqlite")
            if patient:
                zenodo_days.collect(folder, folder/"days.sqlite")
    except (OSError, ValueError, sqlite3.Error) as exc:
        say and say(f"  history of the Zenodo records: NOT RENEWED: {type(exc).__name__}: {str(exc)[:100]}")
    else:
        silent = lines.getvalue().count("\nunresolved ")-1    # its last line counts them itself
        silent > 0 and say and say(f"  history of the Zenodo records: {silent} files not read")


def batch_ask_many(source_id, whos, net, group_size=10):
    """Query a rate-limited OR-capable source ('scholar' or 'openalex') for many stars in one HTTP request per group."""
    source = next(s for s in LIVE if s["id"] == source_id)
    ctrl_star = source["control"]
    ctrl_name, ctrl_known = ctrl_star["name"], source["known"]
    out = {}
    joiner = " | " if source_id == "scholar" else " OR "
    for i in range(0, len(whos), group_size):
        chunk = whos[i:i+group_size]
        names = list(dict.fromkeys([ctrl_name, *(n for w in chunk for n in spelled(w, 3))]))
        if source_id == "scholar":
            ask = question("https://api.semanticscholar.org/graph/v1/paper/search/bulk?fields=title,abstract,year,externalIds&query={names}", names=names, each=OR, join=joiner)
        else:
            ask = dict(question("https://api.openalex.org/works?per-page=200&select=id,doi,title,publication_year,locations,primary_topic,abstract_inverted_index&filter=fulltext.search:{names}", names=names, each=OR, join=joiner), fragile=True)
        answers, rows, err, truncated = [], [], None, False
        cur_ask = ask
        for _page in range(5):
            done, body = net.bring(cur_ask, source_id)
            answers.append(done)
            if body is None:
                err = done.get("error") or "no answer"
                break
            try:
                got = source["read"](body, cur_ask)
                page_rows = scrub_obj(got.get("rows") or [])
                rows.extend(page_rows)
                total = got.get("total", len(rows))
                raw_d = js(body) if source_id == "scholar" else {}
                token = raw_d.get("token") if isinstance(raw_d, dict) else None
                if token and len(rows) < total:
                    cur_ask = dict(ask, url=ask["url"] + "&token=" + urllib.parse.quote(str(token), safe=""))
                    continue
                if total > len(rows):
                    truncated = True
                break
            except Exception as exc:
                err = f"{type(exc).__name__}: {str(exc)[:120]}"
                break
        else:
            truncated = True
        came_back = (not err) and bool(re.search(ctrl_known, json.dumps(rows, ensure_ascii=False), re.I))
        ctrl_info = dict(star=ctrl_name, expected=ctrl_known, came_back=came_back)
        last_done = answers[-1]
        for w in chunk:
            if err:
                out[w["name"]] = dict(id=source["id"], name=source["name"], archive=source["archive"], kind="live", must=source.get("must", True), state="NOT REACHED", reason=err, hits=[], answers=answers, control_answers=[], control=None, queries_on_the_star=len(answers), asked_utc=last_done.get("at"), as_of=None, seconds=round(sum(a.get("seconds") or 0. for a in answers), 1), near=0)
            else:
                mine = [m for r in rows if (m := match(r, w, source))]
                if mine and not truncated:
                    out[w["name"]] = dict(id=source["id"], name=source["name"], archive=source["archive"], kind="live", must=source.get("must", True), state="FOUND", reason="", hits=mine, answers=answers, control_answers=answers, control=ctrl_info, queries_on_the_star=len(answers), asked_utc=last_done.get("at"), as_of=None, seconds=round(sum(a.get("seconds") or 0. for a in answers), 1), near=0)
                elif truncated:
                    out[w["name"]] = dict(id=source["id"], name=source["name"], archive=source["archive"], kind="live", must=source.get("must", True), state="NOT ANSWERED IN FULL", reason=f"batch truncated after {len(rows)} entries", hits=mine, answers=answers, control_answers=answers, control=ctrl_info, queries_on_the_star=len(answers), asked_utc=last_done.get("at"), as_of=None, seconds=round(sum(a.get("seconds") or 0. for a in answers), 1), near=0)
                elif came_back:
                    out[w["name"]] = dict(id=source["id"], name=source["name"], archive=source["archive"], kind="live", must=source.get("must", True), state="NOTHING", reason="", hits=[], answers=answers, control_answers=answers, control=ctrl_info, queries_on_the_star=len(answers), asked_utc=last_done.get("at"), as_of=None, seconds=round(sum(a.get("seconds") or 0. for a in answers), 1), near=0)
                else:
                    out[w["name"]] = dict(id=source["id"], name=source["name"], archive=source["archive"], kind="live", must=source.get("must", True), state="NOT REACHED", reason=f"control star {ctrl_name} did not come back in batch", hits=[], answers=answers, control_answers=answers, control=ctrl_info, queries_on_the_star=len(answers), asked_utc=last_done.get("at"), as_of=None, seconds=round(sum(a.get("seconds") or 0. for a in answers), 1), near=0)
    return out


def look_up(label, periods=(), out=None, hours=24, net=None, shelf=None, controls=None, slow=True, say=print, sources=None, most=None, depth=None, ready=None, stop=None, who_ready=None):
    """Gather every hit of every source under all names of the star into ONE bundle (`reading/STAR.md` and `.json`) plus `prior.json`."""
    begin, shelf = time.monotonic(), shelf or Shelf()
    net = net or Net(out)
    net.shelf = shelf
    if hours is not None:
        renew(net, shelf, hours, say)
    use = [s for s in sources or all_sources() if slow or not s.get("slow")]
    if who_ready is not None:
        who = dict(who_ready)
        who["keys"] = set(who.get("keys") or keys_of(who.get("names") or [label]))
    else:
        star_json = None
        if out:
            for cand in (Path(out)/"star.json", Path(out).parent/"star.json", Path(out)/"identity.json", Path(out).parent/"identity.json"):
                if cand.is_file():
                    star_json = cand
                    break
        who = identify(label, list(periods), net, shelf, early=lambda who: net.begin([s for s in use if s.get("by_place")], who), star_json=star_json)
    if depth:
        who["depths"] = [depth]
    named, ready = time.monotonic(), ready or {}
    if stop:
        results, enough = until(use, who, net, controls, ready, stop)
        if enough:
            return dict(stopped=enough, results=results, star=who)
    else:
        with ThreadPoolExecutor(40) as pool:
            results = list(pool.map(lambda s: dict(ready[s["id"]]) if s["id"] in ready else search(s, who, net, controls), use))
    audit(results)
    for s, source in zip(results, use):
        s["hits"] = [weigh(_sanitize_hit(h, source["id"]), source, who) for h in s["hits"]]
    works = own_works()
    for h in (h for s in results for h in s["hits"]):
        if is_own(h, works):
            h["own_work"] = True
    foreign, _ = _own_filter(results)    # only these can settle anything
    asked = time.monotonic()
    papers = read_papers(foreign, who, net, shelf, most)
    claimed = claimed_findings(foreign, who, papers, shelf)
    read, rest = sorted_out(foreign, papers, who, claimed=claimed, shelf=shelf)
    for s in results:
        s["hits"].sort(key=lambda h: (h["signal"] != "this", h["what"] in ("MENTION", "OBSERVED"), str(h.get("id"))))
    mine = {}    # our own deposits on this star, each once, with the signal periods they name
    for h in (h for s in results for h in s["hits"] if h.get("own_work")):
        m = re.search(r"(?:zenodo\.|records/)(\d{5,})", " ".join(str(h.get(k) or "") for k in ("doi", "url", "id", "title")))
        if m:
            entry = mine.setdefault(m[1], dict(id=m[1], doi=f"10.5281/zenodo.{m[1]}", title=str(h.get("title") or ""), year=h.get("year"), periods=[]))
            ps = [float(h["period"])] if isinstance(h.get("period"), (int, float)) and h["period"] > 0 else []
            ps += [float(x) for x in re.findall(r"gives ([\d.]+) days", str(h.get("how") or "")) if float(x) > 0]
            for q in ps:
                if not any(abs(q/old-1) < 1e-4 for old in entry["periods"]):
                    entry["periods"].append(q)
            entry["periods"].sort()
    by_title = {}
    for x in sorted(mine.values(), key=lambda x: int(x["id"])):    # a deposit has one number for each version and one for all. The latest version is named
        key = " ".join(x["title"].lower().split())
        prev = by_title.get(key)
        merged = sorted(dict.fromkeys([*(prev["periods"] if prev else ()), *x["periods"]]))
        by_title[key] = dict(x, periods=merged)
    mine = list(by_title.values())
    made = now()
    not_r = [dict(id=s["id"], name=s["name"], must=bool(s.get("must", True)), state=s["state"], reason=s.get("reason") or "") for s in vd.silent_sources(foreign)]
    bundle = build_bundle(who, results, papers=papers, works=works, made_utc=made)
    record = dict(
        program="prior", version=2,
        star=dict({k: v for k, v in who.items() if k != "keys"}, keys=sorted(who["keys"])),
        made_utc=made, code=verdict(foreign, who), complete=is_complete(foreign),
        not_reached=not_r, sentences=sentences(who, foreign, made_utc=made),
        own_earlier=mine, claimed=claimed, against=against_findings(foreign, who, papers),
        to_read=read, only_named=rest,
        first_listed=(listings(foreign, who, "new", shelf)[0][:1] or [None])[0] if who.get("periods") else None,
        sources=[{k: v for k, v in s.items() if k not in ("hits", "answers", "control_answers")} | dict(hits=len(s["hits"])) for s in results],
        hits=[{k: v for k, v in dict(h, source=s["id"], source_name=s["name"]).items() if k not in ("names", "mine", "work", "row_text", "known") and v not in (None, "", [])} for s in results for h in s["hits"]],
        papers=papers,
        bundle=bundle,
        queries=[dict(a, source=s["id"]) for s in results for a in s["answers"]],
        controls=[dict(a, source=s["id"]) for s in results for a in s["control_answers"]],
        seconds=dict(identity=round(named-begin, 1), sources=round(asked-named, 1), papers=round(time.monotonic()-asked, 1), all=round(time.monotonic()-begin, 1)),
    )
    record = scrub_obj(record)
    if out:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        (out/"prior.json").write_text(json.dumps(record, indent=1, ensure_ascii=False, default=str)+"\n")
        (out/"prior.md").write_text(page(record))
        write_bundle(bundle, out)
    return record


# ---- screening: the cheapest first, and an end as soon as something settles it
ORDER = HERE/"prior_order.json"    # how often each source settles a signal and how long it takes, learned from finished records: tools/prior --learn FOLDER ...
QUESTIONS = {"new": "Has anybody listed or explained this signal before?", "planet": "Is it already settled what this signal is?"}
LISTED = "LISTED, NOT VALIDATED"
SILENT = "NOT REACHED", "NOT ANSWERED IN FULL"
NOT_A_SEARCH = "This is an early end and NOT a complete search. It cannot carry the sentence that nobody has reported the signal: that needs tools/prior without --screen, with an answer of every source."


def statement(hit, who, question):
    """What a hit says about this very signal, or None: ("NOT A PLANET", "NOT NEW" or LISTED, the words). A mention, an entry without the period or a doubt says nothing. That it is listed as a candidate answers only the question whether it is new."""
    if hit.get("own_work") or hit.get("signal") != "this" or hit.get("raised"):
        return None
    how, p = str(hit.get("how")), hit.get("period")
    if hit.get("source") != "around":
        if p and how != RATIOS[0][1] and not (hit["what"] == "FALSE POSITIVE" and how in (RATIOS[1][1], RATIOS[2][1]) and any(same_clock(p, unsure(p, digits=str(p)), q, dq)[1] < 3 for q, dq in zip(who.get("periods") or [], who.get("unsure") or []))):
            return None    # half and twice the period only for a false alarm, and within three times the errors of both
        if not p and (not how.startswith("its text") and how not in ("the same number", "None") or "(half the period)" in how or "(twice the period)" in how):
            return None
    words = " ".join(str(hit.get("says") or hit.get("title") or "").split())[:300]
    if hit["what"] == "FALSE POSITIVE":
        return "NOT A PLANET", words
    if hit["what"] in ("CONFIRMED", "VALIDATED"):
        return "NOT NEW", f"{hit['what'].lower()} by others: {words}"
    if hit["what"] == "CANDIDATE" and question == "new":
        return LISTED, words
    return None


def _date_key(when):
    """Chronological sort key for YYYY-MM-DD, YYYY-MM, or YYYY dates; unknown/'seen on' dates sort last."""
    s = str(when or "").strip()
    m = re.fullmatch(r"(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?", s)
    return (0, int(m[1]), int(m[2] or 12), int(m[3] or 31)) if m else (1, 9999, 12, 31)


def public_date(hit, source, shelf):
    """(who put it there, when) as far as the source says it. Observer/uploader usernames are never returned; papers cited in ExoFOP notes get credit."""
    if source["id"] == "small_lists":
        d = hit["data"]
        return d["who"], d["day"] if d["precision"] == "exact" else None
    text, record = str(hit.get("text") or ""), re.match(r"(\d{6,})/", str(hit.get("part") or ""))
    if source["id"] in ("zenodo_files", "raven") and record and hasattr(shelf, "home") and (shelf.home/"zenodo_files/index.sqlite").is_file():
        with contextlib.closing(sqlite3.connect(f"file:{shelf.home}/zenodo_files/index.sqlite?mode=ro", uri=True)) as db:
            about = "\n".join(t for t, in db.execute("SELECT row.text FROM row JOIN part ON part.id=row.part WHERE part.name=? ORDER BY row.id", (f"{record[1]}/record.md",)))
        got = re.search(r"([^\n]*)\s+published (\d{4}-\d\d-\d\d) doi", about)
        day_file = shelf.home/"zenodo_files/days.sqlite"
        when, precision, ref = "", "upper limit", "missing Zenodo history"
        if day_file.is_file():
            pairs = {(k.lower(),v) for k,v in re.findall(r"\b(TIC|KIC|EPIC)[ _-]*(\d+)",text,re.I)}
            with contextlib.closing(sqlite3.connect(f"file:{day_file}?mode=ro",uri=True)) as db:
                when, precision, ref = listing_dates.zenodo_day(db,hit["part"],pairs,hit.get("period"))
        hit.update(precision=precision,date_source=ref,date=when or None)
        return (got[1].split(" ; ")[-1].strip() if got else None) or None, when if precision=="exact" else None
    if source["id"] in ("zenodo", "zenodo_files", "raven"):
        hit.update(precision="upper limit",date_source="unverified Zenodo metadata",date=None)
        return "; ".join(map(str, hit.get("creators") or [])) or None, None
    if source["id"] in ("exofop_ctoi","exofop_toi") or hit.get("section")=="ctois":
        when, precision, field = listing_dates.exofop_day(hit.get("data") or {}, source["id"]!="exofop_toi")
        hit.update(precision=precision,date_source=field,date=when or hit.get("date"))    # a stored row without its fields keeps its day as the latest possible one
        return None, when if precision=="exact" else None
    if source["id"]=="exofop_notes" or hit.get("section")=="notes":
        day = re.match(r"observing note(?: of \S+)?(?: last changed)? on (\d{4}-\d\d-\d\d)", str(hit.get("says") or ""))
        hit.update(precision="upper limit",date_source="lastmod",date=hit.get("date") or (day[1] if day else None))
        return "ExoFOP observing note", None
    if (source["id"].startswith("git_") or source["id"] in ("code","skydex_files","skydex")
            or "github.com/" in str(hit.get("url"))):
        hit.update(precision="upper limit",date_source="repository snapshot")
        place = re.match(r"https://github\.com/([^/]+/[^/]+)", str(hit.get("url") or ""))
        return place[1] if place else None, None
    refs = hit.get("references") or []
    ref_who = refs[0].get("title") or refs[0].get("id") if refs else None
    ref_dates = [r.get("date") or r.get("year") for r in refs if r.get("date") or r.get("year")]
    fday = re.search(r"\bfdate=(\d{4}-\d\d-\d\d)", text)
    note = re.match(r"observing note(?: of \S+)? on (\d{4}-\d\d-\d\d)", str(hit.get("says") or ""))
    if fday or note or source["id"] in ("exofop", "exofop_notes"):
        when = min([x for x in (hit.get("date"), fday[1] if fday else None, note[1] if note else None, *ref_dates) if x], key=_date_key, default=None)
        who = ref_who or ("ExoFOP observing note" if source["id"] == "exofop_notes" or note else "ExoFOP upload")
        return who, when
    if source["id"] == "mission_tce":
        return "SPOC", None
    place = re.match(r"https://github\.com/([^/]+/[^/]+)", str(hit.get("url") or ""))
    who = ref_who or (place[1] if place else "; ".join(map(str, hit.get("creators") or [])) or None)
    arx = hit.get("arxiv") or arxiv_of(hit.get("id"), hit.get("url"))
    arx_date = f"20{arx[:2]}-{arx[2:4]}" if arx and re.match(r"\d{4}\.", arx) else None
    candidates = [x for x in (hit.get("published"), hit.get("date"), arx_date, *ref_dates, hit.get("year")) if x]
    return who, min(candidates, key=_date_key, default=None)


def sort_of(hit, source):
    """What sort of a list has it."""
    i, place = source["id"], f"{hit.get('id')} {hit.get('part')}".lower()
    if i in ("exofop_toi", "exofop_ctoi", "nea_toi", "nea_koi", "nea_k2"):
        return "official list of candidates"
    if i == "mission_tce":
        return "the mission's own search"
    if i.startswith("exofop"):
        return "upload to ExoFOP"
    if hit["what"] == "CANDIDATE" and not hit.get("raised"):
        return "list of candidates"
    if i.startswith("git_") or i in ("code", "skydex_files", "zenodo_files"):
        return ("list of candidates in a " if "candidate" in place else "text in a " if str(hit.get("how")).startswith("its text") else "raw table in a ")+("deposit" if i == "zenodo_files" else "repository")
    return "deposit or paper"


def means_a_period(hit):
    """Is the number in the text of this hit a period, or only as large as one? It has five digits, or the text says so. A table of flares has 54.79 in the row of a star whose signal comes every 54.784 days."""
    n = re.match(r"its text gives ([\d.]+)", str(hit.get("how")))
    text = f"{hit.get('title')} {hit.get('text')} {hit.get('says')}"
    return bool(n) and (len(n[1].replace(".", "").lstrip("0")) > 4 or bool(re.search(rf"(?i)(period|\bP\b|\bP_?\w*\s*=)\W[^.;|]{{0,30}}{re.escape(n[1])}|(?<![\d.]){re.escape(n[1])}\d*\s*-?\s*(d\b|days?\b)", text)))


def _words_give_period_or_dips(hit, who):
    """For a periodless non-ExoFOP list entry on a periodic signal, True only if its own words give the matching period or explicitly name the days of >=2 dips (not a single-transit epoch= field)."""
    says = str(hit.get("says") or "")
    text = str(hit.get("text") or "")
    if said_period(says, who, allow_alias=False) or said_period(text, who, allow_alias=False):
        return True
    d = hit.get("data") or {}
    prose = " ".join(x for x in (says, *(str(d.get(k) or "") for k in ("pnotes", "cnotes", "Notes", "Comments", "notes", "comments"))) if x)
    if not prose:
        prose = re.sub(r"(?i)\bepoch\s*=\s*\d+(?:\.\d+)?", "", text)
    if re.search(r"(?i)\b(?:BTJD|BJD|TBJD|T0|dips?|transits?)\b", prose):
        days = {m[0] for m in re.finditer(r"\b(?:24[56]\d{4}|\d{4})\.\d{1,6}\b", prose)}
        if len(days) >= 2:
            return True
    return False


def listings(results, who, question, shelf=None):
    """(everybody who has this very signal in a list, a table, a note or a text without having validated it: one row for each of them, the earliest date first; those who have it with half, twice, a third or three times the period, or only a number that may mean something else).
    An entry on ExoFOP without a period (single-transit CTOI/candidate of this same numbered signal, e.g. TIC 266376971, 2025-03-24) still counts as the first."""
    rows, other = {}, []
    for s in results:
        for h in s["hits"]:
            if h.get("own_work") or h.get("signal") != "this" or h["what"] not in ("CANDIDATE", "MENTION") or s["id"] == "around" or (h["what"] == "MENTION" and h.get("row_kind") == "star"):
                continue
            if s["id"] == "small_lists":
                if h["data"]["role"] == "against" or any(
                    small_lists.duplicate(h["part"], h["data"], other["id"],
                                          f'{w.get("part")} {w.get("url")}', small_lists.montalto(w.get("data") or {}))
                    for other in results for w in other["hits"]
                    if w.get("signal") == "this" and w.get("what") == "CANDIDATE" and w.get("how") == h.get("how") and not w.get("own_work")
                ):
                    continue
            how, said = str(h.get("how")), statement(dict(h, source=s["id"]), who, question)
            if not said and not (h.get("period") and how in [n for _, n in RATIOS]) and not how.startswith("its text gives"):
                continue
            exofop_numbered = s["id"] in ("exofop", "exofop_ctoi", "exofop_toi") and h["what"] == "CANDIDATE" and how == "the same number"
            if who.get("periods") and h.get("period") is None and not exofop_numbered and not how.startswith("its text gives") and not _words_give_period_or_dips(h, who):
                continue
            by, when = public_date(h, s, shelf)
            title = "" if "github.com/" in str(h.get("url")) or s["id"] == "mission_tce" else " ".join(str(h.get("title") or "").split())
            row = dict(result=LISTED, what=h["what"], kind=sort_of(h, s), who=by or (f"“{title[:80]}”" if title else s["name"]), when=str(when)[:10] if when else f"seen on {str(s.get('as_of') or s.get('asked_utc'))[:10]}" if s.get("as_of") or s.get("asked_utc") else None, how=how, says=" ".join(str(h.get("says") or h.get("title") or h.get("text") or "").split())[:300],
                       source=s["id"], source_name=s["name"], url=h.get("url"), period=h.get("period"))
            if h.get("precision"):
                row.update(precision=h["precision"],date_source=h.get("date_source"))
                if h["precision"]=="upper limit":
                    row["bound"] = h.get("date") or listing_dates.iso(s.get("as_of") or s.get("asked_utc"))
                    row["when"] = None
            if not said and (h.get("period") and how != RATIOS[0][1] or how.startswith("its text") and (not means_a_period(h) or "(half the period)" in how or "(twice the period)" in how)):
                other.append(row)
                continue
            key = title.lower() or row["who"]    # one deposit comes from Zenodo, DataCite and OpenAlex
            order = ("official", "list of candidates", "the mission", "upload", "deposit", "raw", "text")
            rank = (_date_key(when), next(i for i, x in enumerate(order) if row["kind"].startswith(x)), not by)
            if key not in rows or rank < rows[key][0]:
                rows[key] = rank, row
    return [r for _, r in sorted(rows.values(), key=lambda x: x[0])], other


def settled(results, who, question, shelf=None):
    """What all that has come so far says together: (result, reasons) or None. If one source calls it a planet and another one a false alarm, nothing is settled, and a person has to read both. Three results answer the question whether it is new: a planet of others
    (NOT NEW), something else (NOT A PLANET), and in somebody's list without a validation (LISTED), which leaves the validation to be done and the credit to be given."""
    results, _ = _own_filter(results)
    said = [dict(result=x[0], what=h["what"], says=x[1], source=s["id"], source_name=s["name"], url=h.get("url"), period=h.get("period")) for s in results for h in s["hits"] for x in [statement(dict(h, source=s["id"]), who, question)] if x]
    no, yes = [x for x in said if x["result"] == "NOT A PLANET"], [x for x in said if x["what"] in ("CONFIRMED", "VALIDATED")]
    if no and yes:
        return "SOURCES DISAGREE", no+yes
    if no or yes:
        return ("NOT A PLANET", no) if no else ("NOT NEW", yes)
    some = listings(results, who, question, shelf)[0] if question == "new" else []
    return (LISTED, some) if some else None


def weighed(source, who, net, controls):
    """One source, asked and read, as the screening needs it."""
    got = search(source, who, net, controls)
    works = own_works()
    return dict(got, hits=[dict(h, own_work=True) if is_own(h, works) else h for h in (weigh(x, source, who) for x in got["hits"])])


def live_code(row, net=None, source=None):
    """What the code search of GitHub finds on one planet of a repository of findings (findings.found)."""
    names = list(dict.fromkeys([f"TIC {row['tic']}", *str(row["star"]).split("; ")]))
    who = dict(name=names[0], names=names, ra=float(row["ra_deg"]), dec=float(row["dec_deg"]), pmra=0., pmdec=0., planet=str(row["planet"])[-2:], periods=[float(row["period_days"])], unsure=[float(row.get("period_plus") or 1e-4)], depths=[float(row["depth_ppm"])], keys=keys_of(names))
    source = source or next(s for s in LIVE if s["id"] == "code")
    got = weighed(source, who, net or Net(None), None)
    need(got["state"] in ("FOUND", "NOTHING"), f"{source['name']} did not answer: {got['reason']}")
    return got["hits"]


def until(use, who, net, controls, ready, stop):
    """All sources side by side, until what has come is enough. What was not asked by then is not asked any more. (the results as they came from search(), or the weighed ones and what ended it)"""
    pool, plain, seen = ThreadPoolExecutor(40), {}, []
    jobs = {pool.submit(lambda s=s: ready.get(s["id"]) or search(s, who, net, controls)): s for s in use}
    works = own_works()
    for job in as_completed(jobs):
        s, got = jobs[job], job.result()
        plain[s["id"]] = got
        seen.append(dict(got, hits=[dict(h, own_work=True) if is_own(h, works) else h for h in (weigh(x, s, who) for x in got["hits"])]))
        enough = stop(seen, who)
        if enough:
            pool.shutdown(wait=False, cancel_futures=True)
            return seen, enough
    pool.shutdown()
    return [plain[s["id"]] for s in use], None


def at_once(label, periods, net, shelf, depth=None):
    """What can be known of a star before all of its names are: its number in the TESS catalogue, the names that the public tables give it under this number, and its row there with the place. Each source has to say the same number.
    A star that stands under two of them is not asked for under either: then only the full search can tell."""
    found = [n for n in names_in(label) if not n[0].startswith("# ")]
    need(found, f"{label!r} is no name of a star that is known here")
    key, planet, _, _ = found[0]
    base, lists, numbers = pretty(key), {x["id"]: x for x in LISTS}, {key.split()[1]} if key.startswith("TIC ") else set()

    def rows(who, *which):
        for i in which:
            _, body = shelf.look(dict(list=lists[i], form=""), who)
            for r in (body or dict(rows=[]))["rows"]:
                yield i, r, {n[0]: n[1] for n in names_in(r["names"]+" "+r["text"][:3000]+" ; "+(r.get("planet_names") or "").replace(" ", "-"))}    # the number of a planet can stand in a column of its own, without the word TOI
    own = lambda d: re.match(r"\d+", str(d.get("TOI") or d.get("toi") or ""))
    for _, r, _ in rows(dict(keys=keys_of([base])), "nea_toi", "exofop_toi", "exofop_ctoi") if not numbers else ():
        d = r["data"] or {}
        if key.startswith("TOI ") and own(d) and own(d)[0] != key.split()[1]:
            continue
        numbers |= {str(int(v)) for v in (d.get("tid"), d.get("TIC ID")) if v and str(v).isdigit()}
    kic = {key.split()[1]} if key.startswith("KIC ") else {str((r["data"] or {}).get("kepid")) for _, r, seen in rows(dict(keys=keys_of([base])), "nea_koi") if key in seen} if key.startswith("KOI ") else set()
    if not numbers and len(kic) == 1:
        row, wrong = input_catalogue(net, KIC=kic.pop())
        numbers = {str(row["ID"])} if row else set()
    if len(numbers) != 1:
        raise Unsure(f"the stored tables give {base} {len(numbers)} numbers of the TESS catalogue")
    tic, = numbers
    names = {base, f"TIC {tic}"} | {f"TOI-{own(d)[0]}" for _, r, _ in rows(dict(keys=keys_of([f"TIC {tic}"])), "nea_toi", "exofop_toi") for d in [r["data"] or {}] if own(d) and str(d.get("tid") or d.get("TIC ID")) == tic}
    keys = keys_of(names)
    for source, r, _ in rows(dict(keys=keys), "exofop_toi", "exofop_ctoi"):
        if any(_comment_target(k, source, r["data"] or {}) for k in keys):
            raise Unsure(f"{base}: check the cross-reference in the full search")
    who = dict(name=pretty(key, planet), names=sorted(names), ask=sorted(names), keys=keys, literal=[], tic=tic, tmag=None, simbad=None)
    its_signals(who, key, planet, list(periods), lambda *which: rows(who, *which))
    if depth:
        who["depths"] = [depth]

    def place():
        """The row of the TESS catalogue: one question."""
        row, wrong = input_catalogue(net, ID=tic)
        need(row, f"the TESS Input Catalog at MAST: {wrong}")
        names.update(f"{a} {row[b]}" for a, b in (("HIP", "HIP"), ("TYC", "TYC"), ("KIC", "KIC"), ("Gaia DR2", "GAIA")) if row.get(b))
        if row.get("TWOMASS"):
            names.add(f"2MASS J{row['TWOMASS']}")
        who.update(ra=row["ra"], dec=row["dec"], pmra=row.get("pmRA"), pmdec=row.get("pmDEC"), year=2000, tmag=row.get("Tmag"), names=sorted(names), ask=sorted(names), keys=keys_of(names))
        return who
    return who, place


def learned(question, path=ORDER):
    """The live sources that are worth asking alone before all others, the best first."""
    return json.loads(Path(path).read_text())[question]["ahead"] if Path(path).is_file() else ["around"]


def of_record(record):
    """The sources of a finished record with their hits, as they were when they came."""
    return [dict(s, answers=[q for q in record.get("queries", []) if q.get("source") == s["id"]], hits=[h for h in record.get("hits", []) if h["source"] == s["id"]]) for s in record.get("sources", [])]


def headline(result, reasons, silent):
    """The result in one line."""
    if result == LISTED:
        names = [f"{x['who']} ({x['kind']}{', '+x['when'] if x['when'] else ''})" for x in reasons]
        return f"{result}: by {'; '.join(names[:3])}"+(f" and {len(names)-3} more" if len(names) > 3 else "")
    if result == "INCOMPLETE":
        return f"INCOMPLETE: {len(silent)} source{'s' if len(silent) > 1 else ''} silent. None of the others has the signal"
    return result


def screen(label, question, periods=(), out=None, net=None, shelf=None, controls=None, depth=None, say=print, slow=True, full=look_up):
    """The question of the caller, answered as cheaply as possible. The stages: 0 the stored lists, without the net; 1 the sources that are worth asking alone; 2 all others, side by side; 3 the papers behind the hits. After each of them, and
    within 1 and 2 after each source, it is looked whether the signal is settled. What is still open after stage 3 has had the full search, and its record is that of the full search."""
    need(question in QUESTIONS, f"the question has to be one of {', '.join(QUESTIONS)}")
    begin, shelf, net, keep = time.monotonic(), shelf or Shelf(), net or Net(out), controls if controls is not None else ({}, threading.Lock())
    net.shelf = shelf
    ran, count, who, stage, notes = [], 0, None, 0, []
    live, lists = {s["id"]: s for s in LIVE}, [as_source(x) for x in LISTS]

    def finish(result, reasons, star, record=None):
        rest = [s["id"] for s in all_sources() if s["id"] not in {r["id"] for r in ran}] if not record else []
        made = now()
        silent = [r["name"] for r in vd.silent_sources(ran) if r.get("must", True)]
        _, _, _, opt_sent = vd.silent_optional(ran, made)
        result = "INCOMPLETE" if result == "OPEN" and silent else result
        if opt_sent and opt_sent not in notes:
            notes.append(opt_sent)
        notes.extend(f"to be looked at, {x['how']}: {x['who']} ({x['kind']}{', '+x['when'] if x['when'] else ''})" for x in {(y["who"], y["how"]): y for y in listings(ran, star, question, shelf)[1]}.values()) if star and star.get("periods") else None
        end = dict(program="prior", version=1, mode="screening", question=QUESTIONS[question], result=result, headline=headline(result, reasons, silent), reasons=reasons[:12], silent=silent, stage=stage, complete=result == "OPEN" and record is not None,
                   what_this_is=NOT_A_SEARCH if not record else "The full search was made, and prior.json holds it."+(" It brought what is said here." if result not in ("OPEN", "INCOMPLETE") else " No source has the signal." if result == "OPEN" else " No source that answered has the signal. The silent ones have to be asked again before anybody says that it is new."),
                   star={k: star.get(k) for k in ("name", "tic", "ra", "dec", "periods", "depths")} if star else dict(name=label), made_utc=made, ran=[{k: r.get(k) for k in ("id", "name", "state", "reason", "seconds")} | dict(mirror=sorted({urllib.parse.urlsplit(a["url"]).hostname for a in r["answers"] if a.get("url") and not a["error"]})) for r in ran],
                   not_asked=rest, notes=notes, questions=sum(len([a for a in r["answers"] if r["kind"] == "live"]) for r in ran)+count, seconds=round(time.monotonic()-begin, 1))
        if out:
            Path(out).mkdir(parents=True, exist_ok=True)
            (Path(out)/"screening.json").write_text(json.dumps(end, indent=1, ensure_ascii=False, default=str)+"\n")
        return end

    def look():
        return [weighed(s, who, net, keep) for s in lists]
    try:
        who, place = at_once(label, periods, net, shelf, depth)
        need(who["periods"] or who["planet"], "no period is known for the signal and no number of a planet, and without them nothing speaks of it")
        ran = look()    # stage 0
        got = settled(ran, who, question, shelf)
        if got and (got[0] == "NOT A PLANET" or any(x["what"] in ("CONFIRMED", "VALIDATED") for x in got[1])) and got[0] != "SOURCES DISAGREE":
            return finish(*got, who)
        stage, count = 1, 1
        place()
        ran = look()    # with the names that the TESS catalogue adds, and the place
        for i in learned(question) if (got or [""])[0] != "SOURCES DISAGREE" else ():    # also if it is listed already: whether it is a planet is the other question, and the two are never mixed
            got = settled(ran, who, question, shelf)
            if got and (got[0] == "NOT A PLANET" or any(x["what"] in ("CONFIRMED", "VALIDATED") for x in got[1])):
                break
            if i in live:
                ran.append(weighed(live[i], who, net, keep))
        got = settled(ran, who, question, shelf)
        if got and got[0] != "SOURCES DISAGREE":
            return finish(*got, who)
    except (Unsure, ValueError) as exc:    # then only all names together can say who it is
        notes.append(f"the early stages were left out: {exc}")
        ran = [r for r in ran if r["kind"] == "live"]
    stage = 2
    record = full(label, periods, out, None, net, shelf, keep, slow, say, depth=depth, ready={r["id"]: dict(r, hits=[]) for r in ()}, stop=lambda some, star: (lambda g: g if g and g[0] != "SOURCES DISAGREE" else None)(settled(some, star, question, shelf)))
    if record.get("stopped"):
        ran = record["results"]
        return finish(*record["stopped"], record["star"])
    stage, count = 3, count+sum(len([a for a in r["answers"] if r["kind"] == "live"]) for r in ran)
    ran = of_record(record) or ran
    got = settled(ran, record["star"], question, shelf) if record.get("sources") else None    # the papers were read last, and they can settle it too
    return finish(*(got or ("OPEN", [])), record["star"], record)


def learn(folders, say=print):
    """Which source is worth asking first? From finished records, the newest of each star: in how many of those that the stored lists leave open, or list as a candidate only, does a source bring the result that all sources together
    have in the end, and how long did it take. One goes ahead of the others alone if that spares more than it costs: that chance, times what the whole rest takes, is more than its own time."""
    middle, newest = lambda some: sorted(some)[len(some)//2], {}
    for p in (p for f in folders for p in (Path(f).rglob("prior.json") if Path(f).is_dir() else [Path(f)])):
        r = json.loads(p.read_text())
        star_ = r.get("star") or {}
        key = star_.get("tic") or star_.get("name"), tuple(round(x, 2) for x in star_.get("periods") or [])
        if key[1] and r.get("sources") and str(r.get("made_utc")) > str(newest.get(key, {}).get("made_utc", "")):
            newest[key] = r
    records = list(newest.values())
    need(records, "no finished record with a period below these folders")
    kept, times = {x["id"] for x in LISTS}, [r["seconds"] for r in records if r.get("seconds")]
    out = dict(what_this_is=" ".join(learn.__doc__.split()), made_utc=now(), records=len(records), rest_seconds=round(middle([x["identity"]+x["sources"]+x["papers"] for x in times]), 1))
    for r in records:
        r["star"].setdefault("unsure", [unsure(p) for p in r["star"]["periods"]])
        r["time"] = {s["id"]: s["seconds"] for s in r["sources"] if s["state"] != "CANNOT HOLD IT"}
    for q in QUESTIONS:
        for r in records:
            said = {}
            for h in r["hits"]:
                x = statement(h if "raised" in h or h["what"] != "CANDIDATE" or h.get("says") else dict(h, raised=True), r["star"], q)
                if x:
                    said.setdefault(h["source"], set()).add("no" if x[0] == "NOT A PLANET" else "yes" if h["what"] in ("CONFIRMED", "VALIDATED") else "listed")
            r["end"] = lambda ids, said=said: (lambda w: "disagree" if {"no", "yes"} <= w else "no" if "no" in w else "yes" if "yes" in w else "listed" if w else None)(set().union(*(said[i] for i in ids if i in said)) if said else set())
            r["ids"] = set(kept)
        open_ = [r for r in records if r["end"](kept) in (None, "listed")]
        ahead, table, todo = [], [], {s["id"] for s in LIVE}
        while todo:
            rows = []
            for i in todo:
                asked = [r for r in open_ if i in r["time"]]
                if asked:
                    n, t = sum(r["end"](r["ids"] | {i}) == r["end"](set(r["time"])) != r["end"](r["ids"]) for r in asked), middle([r["time"][i] for r in asked])
                    rows.append((n/len(asked)/max(t, .1), i, n, len(asked), t))
            if not rows or not max(rows)[2]:
                break
            _, i, n, of, t = max(rows)
            table.append(dict(id=i, settles=n, of=of, seconds=t, ahead=n/of*out["rest_seconds"] > t))
            ahead += [i] if table[-1]["ahead"] else []
            todo.discard(i)
            for r in open_:
                r["ids"].add(i)
            open_ = [r for r in open_ if r["end"](r["ids"] & set(r["time"])) in (None, "listed")]
        out[q] = dict(settled_by_the_lists=sum(r["end"](kept) not in (None, "listed") for r in records), only_listed=sum(r["end"](kept) == "listed" for r in records), of=len(records), ahead=ahead, table=table)
        say(f"{q}: the stored lists settle {out[q]['settled_by_the_lists']} of {len(records)}, and {out[q]['only_listed']} more are listed. Then, best first: "+(", ".join(f"{x['id']} {x['settles']} of {x['of']} in {x['seconds']:.0f} s{' (alone, first)' if x['ahead'] else ''}" for x in table) or "no live source settled one"))
    return out


def page(r):
    """Human summary of a gathered prior search."""
    who, lines = r["star"], []
    p = lines.append
    p(f"# Earlier work on {who['name']}\n")
    p({0: "The search is complete. All gathered hits are in reading/ for a reader.", 3: "A source has already confirmed, validated or rejected the signal.", 2: "THE SEARCH IS NOT COMPLETE. At least one required source did not answer."}.get(r["code"], "Gathered for a reader.")+"\n")
    _, _, _, opt_sent = vd.silent_optional(r.get("sources") or [], made_utc=r.get("made_utc"))
    if opt_sent:
        p(opt_sent+"\n")
    p(f"Names: {', '.join(who.get('names') or [])}  \nPeriod: {', '.join(f'{x:g} d' for x in who.get('periods') or []) or 'not known'}  \nMade {r['made_utc']} in {r.get('seconds', {}).get('all', 0):.0f} s\n")
    if who.get("missing"):
        p("Missing for the names: "+"; ".join(who["missing"])+"\n")
    b = r.get("bundle") or {}
    p(f"Unique foreign hits in bundle: {b.get('hit_count', len(r.get('hits') or []))} (`reading/{b.get('slug') or star_slug(who['name'])}.md`)\n")
    p("## Sources\n\n| source | state | entries | control | asked |\n|---|---|---|---|---|")
    for s in r["sources"]:
        c = s.get("control")
        via = f" [{s['answered_by']}{', up to '+s['reaches'] if s.get('reaches') else ''}]" if s.get("answered_by") else (f" [up to {s['reaches']}]" if s.get("reaches") else "")
        p(f"| {s['name']}{via} | {s['state']}{': '+s['reason'].replace('|', '/') if s.get('reason') else ''} | {s.get('hits', 0)}{' + %d near' % s['near'] if s.get('near') else ''} | {c['star']+(' came back' if c.get('came_back') else ' did not come back') if c else '-'} | {(s.get('as_of') or s.get('asked_utc') or '-')[:16]} |")
    p("\n## Sentences for the paper\n")
    lines.extend(f"{v}\n" for v in (r.get("sentences") or {}).values() if v)
    return "\n".join(lines)+"\n"


def screen_page(r):
    """The end of a screening in a few lines."""
    out = [f"{r['star']['name']} · {r['question']} · {r['headline']}"+(f", in stage {r['stage']}" if not r["complete"] else "")]
    out += [f"  {x['who']+', '+x['kind']+(', '+x['when'] if x['when'] else '')+': ' if x.get('who') else ''}{x['says']} [{x['source_name']}] {x['url'] if x.get('who') and x.get('url') else ''}".rstrip() for x in r["reasons"][:6 if r["result"] == LISTED else 4]]
    out += [f"  not reached: {x['name']} ({x['reason']})" for x in r["ran"] if x["state"] in ("NOT REACHED", "NOT ANSWERED IN FULL")][:6]
    return "\n".join([*out, *(f"  {n}" for n in r["notes"]), f"{r['questions']} questions, {r['seconds']:.0f} s, {len(r['ran'])} sources looked at, {len(r['not_asked'])} not. {r['what_this_is']}"])


def exam(net_folder, hours=24, slow=True, say=print, only=None, side=4):
    """Does the search gather what is known to exist in prior_known.json?"""
    shelf, controls = Shelf(), ({}, threading.Lock())
    cases = [c for c in json.loads((HERE/"prior_known.json").read_text())["cases"] if not only or c["star"] in only]
    renew(Net(), shelf, hours, say)

    def one(c):
        try:
            folder = Path(net_folder)/re.sub(r"[^A-Za-z0-9]+", "_", f"{c['group']} {c['star']}")
            r = look_up(c["star"], [c["period"]] if c["period"] else [], folder, None, net=Net(folder, keep=HOME/"answers"), shelf=shelf, controls=controls, slow=slow, say=None, most=None if c["group"] == "late" else 4)
        except Exception as exc:
            return dict(c, error=f"{type(exc).__name__}: {exc}", missed=[m["find"] for m in c["must"]])
        found, missed = [], []
        b_hits = (r.get("bundle") or {}).get("hits") or []
        for m in c["must"]:
            by = sorted({src for h in b_hits if re.search(m["find"], json.dumps(h, ensure_ascii=False)) for src in h.get("sources") or []})
            (found if by else missed).append(dict(m, found_by=by))
        short = {s["id"]: s["state"] for s in r["sources"] if s["state"] in ("NOT REACHED", "NOT ANSWERED IN FULL")}
        return dict(c, code=r["code"], found=found, missed=[f"{m['find']} (by {', '.join(m['by'])}: {', '.join(short.get(b, 'answered') for b in m['by'])})" for m in missed], hits=len(b_hits), seconds=r["seconds"]["all"], short=short)
    with ThreadPoolExecutor(side) as pool:
        rows = list(pool.map(one, cases))
    for r in rows:
        say(f"{'MISSED' if r['missed'] or r.get('error') else 'ok'} · {r['group']} · {r['star']} · " + (r.get("error") or "; ".join([f"{m['find']} by {', '.join(m['found_by'])}" for m in r["found"]]+[f"NOT FOUND {m}" for m in r["missed"]])+f" · code {r['code']}, {r['hits']} hits, {r['seconds']:.0f} s"))
    return rows, all(not r["missed"] and not r.get("error") for r in rows)


# ---- per-archive queue integration (Card 130: no star ever waits for an archive)
_LIT_BATCH_SPEC = {
    "zenodo": ("https://zenodo.org/api/records?size=25&all_versions=true&page=1&q={names}", '"{}"', " OR "),
    "openalex": ("https://api.openalex.org/works?per-page=100&select=id,doi,title,publication_year,locations,primary_topic,abstract_inverted_index&filter=fulltext.search:{names}", '"{}"', " OR "),
    "hal": ("https://api.archives-ouvertes.fr/search/?wt=json&rows=100&fl=title_s,doiId_s,arxivId_s,producedDateY_i,uri_s,abstract_s&q=fulltext_t:({names})", '"{}"', " OR "),
    "ntrs": ("https://ntrs.nasa.gov/api/citations/search?page.size=100&q={names}", '"{}"', "|"),
    "europe": ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=100&query={names}", '"{}"', " OR "),
    "scholar": ("https://api.semanticscholar.org/graph/v1/paper/search/bulk?fields=title,abstract,year,externalIds&query={names}", '"{}"', " | "),
    "arxiv": ("https://export.arxiv.org/api/query?max_results=100&search_query={names}", 'all:"{}"', " OR "),
}


def _batch_tag(source, ask, who):
    """Return (batch_kind, ask_with_batch_meta) so per-host askers can combine many stars into one HTTP request."""
    sid = source["id"]
    a = dict(ask)
    ra, dec = who.get("ra"), who.get("dec")
    pm = math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)
    if sid.startswith("koa_") and ra is not None:
        a["batch_meta"] = dict(ra=ra, dec=dec, radius_arcsec=round(60 + pm * 30 / 1000 + 5, 1), col_ra="ra", col_dec="dec", scale=1.0)
        return "tap_or", a
    if sid.startswith("neid_") and ra is not None:
        a["batch_meta"] = dict(ra=ra, dec=dec, radius_arcsec=round(60 + pm * 30 / 1000 + 5, 1), col_ra="qrad", col_dec="qdecd", scale=1.0)
        return "tap_or", a
    if sid == "tng" and ra is not None:
        a["batch_meta"] = dict(ra=ra, dec=dec, radius_arcsec=round(60 + pm * 30 / 1000 + 5, 1), col_ra="ra_rad", col_dec="dec_rad", scale=math.pi / 180.0)
        return "tng_or", a
    if sid == "eso" and a.get("eso_cone"):
        ra_m, dec_m, r_as = a["eso_cone"]
        a["batch_meta"] = dict(ra=ra_m, dec=dec_m, radius_arcsec=round(r_as + 5, 1), col_ra="ra", col_dec="dec", scale=1.0)
        return "tap_or", a
    if sid == "cadc" and ra is not None:
        ra_m, dec_m = moved(who, 2010)
        a["batch_meta"] = dict(ra=ra_m, dec=dec_m, radius_arcsec=round(60 + pm * 16 / 1000 + 5, 1), col_ra="s_ra", col_dec="s_dec", scale=1.0)
        return "cadc_or", a
    if sid == "surveys" and ra is not None:
        ra_m, dec_m = moved(who, 2000)
        wide = round(3 + min(20, pm * 0.016) + 2, 1)
        a["batch_meta"] = dict(ra=ra_m, dec=dec_m, radius_arcsec=wide)
        return "vizier_mp", a
    if sid in _LIT_BATCH_SPEC and a.get("names"):
        tpl, each, join = _LIT_BATCH_SPEC[sid]
        a["batch_meta"] = dict(lit_form=tpl, each=each, join=join)
        return "lit_or", a
    return None, a


class ReplayNet(Net):
    """Zero-network Net backed strictly by asks.sqlite + blobs: assembles prior.json in <0.2s without ever touching the web."""

    def __init__(self, folder, db, star_slug, shelf=None):
        super().__init__(folder=folder, send=self._never_send, sleep=lambda s: None)
        self.db = db
        self.star_slug = star_slug
        self.shelf = shelf or Shelf()
        self.health = None
        self.invalid = []
        self.missing = []    # (source, star or control, question): no answer is kept, or none that is young enough

    def _never_send(self, *args, **kwargs):
        raise OSError("not answered in asks queue")

    def _lookup_row(self, ask):
        import asks as _asks
        rk = _asks.req_key(ask)
        # 1. Exact star row in asks table (answered or failed)
        row = self.db.conn().execute(
            "SELECT state, done_json, body_path, error, answered_host FROM asks WHERE star_slug=? AND req_key=? ORDER BY id DESC LIMIT 1",
            (self.star_slug, rk),
        ).fetchone()
        if row and row["state"] == "done" and row["body_path"]:
            try:
                body = self.db.read_blob(row["body_path"])
                done = json.loads(row["done_json"])
                return done, body
            except OSError:
                pass
        if row and row["state"] == "spent":
            return dict(url=ask["url"], form=ask.get("form", ""), at=now(), status=None,
                        tries=0, seconds=0., error=row["error"] or "no answer"), None
        # 2. Shared cache (control stars, deduplicated URLs, immutable releases)
        cached = self.db.cache_get(rk)
        if cached is not None:
            done, body, _ = cached
            return done, body
        # 3. The kept answer about the control star, however old: decide() holds its time against the star's own answers, not against now
        kept = self.db.conn().execute("SELECT done_json, body_path FROM asks WHERE phase='control' AND req_key=? AND state='done' AND body_path IS NOT NULL ORDER BY answered_at DESC LIMIT 1", (rk,)).fetchone()
        if kept:
            with contextlib.suppress(OSError):
                return json.loads(kept["done_json"]), self.db.read_blob(kept["body_path"])
        if row is not None:
            why = row["error"] or (f"queued ({row['state']})" if row["state"] in ("pending", "claimed") else "not answered")
            h = _asks.host_of(ask)
            can, hwhy, _ = self.db.host_can_ask(h)
            if not can and hwhy:
                why = hwhy
            return dict(url=ask.get("url", ""), form=ask.get("form", ""), names=ask.get("names", []), at=now(), status=None, tries=0, seconds=0.0, error=why), None
        h = _asks.host_of(ask)
        can, hwhy, _ = self.db.host_can_ask(h)
        why = hwhy if (not can and hwhy) else "not answered in asks queue"
        return dict(url=ask.get("url", ""), form=ask.get("form", ""), names=ask.get("names", []), at=now(), status=None, tries=0, seconds=0.0, error=why), None

    def bring(self, ask, tag=""):
        done, body = self._lookup_row(ask)
        archives.routes.qualify(done)
        source, _, side = tag.rpartition("_")
        if side in ("star", "control"):
            self.missing += [(source, side, ask)] if body is None else []
            self.asked = getattr(self, "asked", []) + [(source, side, ask, done)]
        if body is not None:
            done = dict(done, form=done.get("form") or ask.get("form", ""), names=ask.get("names", []))
            if not ask.get("unsaved"):
                self.saved(done, body, tag)
            return done, body
        return done, None


def prepare_queued_stars(db, shelf=None, sources=None, send=None, rows=None):
    """Turn 'queued' stars into 'asking' by resolving/loading who and enqueuing all (star, source) rows + shared control rows."""
    import asks as _asks
    shelf = shelf or Shelf()
    if rows is None:
        rows = db.conn().execute("SELECT * FROM stars WHERE status='queued' ORDER BY priority ASC, created_at ASC").fetchall()
    prepared = 0
    for r in rows:
        slug, label, rec_dir = r["slug"], r["label"], Path(r["record_dir"])
        periods = [tuple(p) if isinstance(p, list) else p for p in json.loads(r["periods_json"] or "[]")]    # JSON knows no tuples
        depth, quick, priority = r["depth"], bool(r["quick"]), float(r["priority"])
        try:
            who = json.loads(r["who_json"]) if r["who_json"] else None
            if who is None:
                # Try fast local identify from existing prior.json / identity.json if present, else identify() via db-cached Net
                id_net = Net(send=send, asks_db=db) if send is None else Net(send=send)
                id_net.shelf = shelf
                local = next((rec_dir/name for name in ("star.json", "identity.json") if (rec_dir/name).is_file()), None)
                who = identify(label, list(periods), id_net, shelf, star_json=local)
                if depth:
                    who["depths"] = [depth]
                who_store = dict({k: v for k, v in who.items() if k != "keys"}, keys=sorted(who["keys"]))
                with db._tx() as c:
                    c.execute("UPDATE stars SET who_json=?, updated_at=? WHERE slug=?", (json.dumps(who_store, default=str), time.time(), slug))
            else:
                who["keys"] = set(who.get("keys") or keys_of(who.get("names") or [label]))
                if depth:
                    who["depths"] = [depth]

            use = [s for s in (sources or all_sources()) if (not quick) or not s.get("slow")]
            for src in use:
                if src.get("kind") != "live":
                    continue
                must = bool(src.get("must", True))
                todo = []
                for target in (who, *_other_searches(who, src)):
                    if not cannot(src, target):
                        try:
                            todo.extend((target, ask) for ask in src["ask"](target))
                        except Exception:
                            continue
                for target, ask in todo:
                    if ask.get("how") in ("arxiv_oai", "simbad_pool"):
                        continue    # answered locally in milliseconds during assemble_star() with zero network calls
                    ask = hurried(src, ask)
                    bkind, tagged = _batch_tag(src, ask, target)
                    db.enqueue_ask(slug, src["id"], tagged, must=must, phase="source", priority=priority, batch_kind=bkind)
                # Shared control star row (1 per source per SAMEDAY/2 across all stars!)
                ctrl = src.get("control")
                if ctrl and ctrl.get("name") != who.get("name"):
                    try:
                        c_asks = list(src["ask"](ctrl))
                    except Exception:
                        c_asks = []
                    for cask in c_asks:
                        if cask.get("how") in ("arxiv_oai", "simbad_pool"):
                            continue
                        cask = hurried(src, cask)
                        db.enqueue_ask(f"__control__:{src['id']}", src["id"], cask, must=must, phase="control", priority=0.0, batch_kind=None)
            with db._tx() as c:
                c.execute("UPDATE stars SET status='asking', error=NULL, updated_at=? WHERE slug=?", (time.time(), slug))
            prepared += 1
        except Exception as exc:
            with db._tx() as c:
                c.execute("UPDATE stars SET status='error', error=?, updated_at=? WHERE slug=?", (f"{type(exc).__name__}: {str(exc)[:200]}", time.time(), slug))
    return prepared


def serve_stars(db, stop, workers=8, again=600.):
    """Threads beside the askers: `workers` of them find out who the queued stars are and write down their questions, one puts finished searches together. A star that failed on the way, and a question
    that every source must answer and did not, is taken up again after `again` seconds. None of this holds up the askers."""
    import threading
    with db._tx() as c:    # what a service that was killed had in its hands
        c.execute("UPDATE stars SET status='queued' WHERE status='identifying'")

    def take():
        with db._tx() as c:
            r = c.execute("SELECT * FROM stars WHERE status='queued' OR status='error' AND updated_at<? ORDER BY status='error', priority, created_at LIMIT 1", (time.time()-again,)).fetchone()
            if r is not None:
                c.execute("UPDATE stars SET status='identifying', updated_at=? WHERE slug=?", (time.time(), r["slug"]))
            return r

    def prepare():
        while not stop():
            try:
                r = take()
                if r is not None:
                    prepare_queued_stars(db, rows=[r])
                    continue
            except Exception as exc:
                print("a star was not prepared:", type(exc).__name__, str(exc)[:200], flush=True)
            time.sleep(2)

    def assemble():
        while not stop():
            try:
                with db._tx() as c:
                    c.execute("UPDATE asks SET state='pending', tries=0, next_try_at=0, updated_at=? WHERE must=1 AND state='failed' AND updated_at<?", (time.time(), time.time()-again))
                got = assemble_ready(db)
                recheck_late_answers(db)
                if got:
                    print("put together:", " ".join(got), flush=True)
            except Exception as exc:
                print("not put together:", type(exc).__name__, str(exc)[:200], flush=True)
            time.sleep(2)
    for work in [prepare]*workers+[assemble]:
        threading.Thread(target=work, daemon=True).start()


def ask_what_is_missing(db, slug, net, rec):
    """Until 31 Dec 2026 a search was put together with holes when the control star's answer had grown old (3 h), or when an archive had a second page nobody had asked for: 107 stars waited for ever.
    What a required source still owes is asked now, and the star is put together when it is there. Returns how many questions went out."""
    holes = {x["id"]: x.get("reason") or "" for x in rec.get("not_reached", []) if x.get("must", True)}
    todo = [(s, side, ask) for s, side, ask in net.missing if s in holes]
    todo += [(s, side, ask) for s, side, ask, done in getattr(net, "asked", ()) if "was asked at another time" in holes.get(s, "") and time.time()-stamp(done["at"]) > SAMEDAY/2]
    if not holes:
        return 0
    if db.tracking_prior(slug):
        # A late optional reply cannot shorten the wait or reopen a stop.
        active = db.retry_sources(slug)
        # A page can be present yet unusable (parse error, count gap or
        # cap). Never reissue the other names or successful sources.
        import asks
        unique = {}
        for s, side, ask in todo + net.invalid:
            if s in active and s in holes and (side == "star" or "control star" in holes[s]):
                unique[s, asks.req_key(ask)] = ask
        return sum(db.retry_missing(slug, s, ask) for (s, _), ask in unique.items())
    for source, side, ask in todo:
        db.ask_again(slug if side == "star" else f"__control__:{source}", source, ask, phase="source" if side == "star" else "control")
    return len(todo)


def new_hits(old, rec):
    known = {(h.get("source"), h.get("id")) for h in (old.get("hits") or []) if not h.get("own_work")}
    return [h for h in (rec.get("hits") or []) if not h.get("own_work") and (h.get("source"), h.get("id")) not in known]


def paired_answers(path, who, active, sources):
    """Keep an already proved NOTHING with its contemporaneous control.
    A newer shared control paired with the original answer can invalidate
    a good search. Never reuse a proof for changed inputs or a new control."""
    if who.get("related") or not active or not path.is_file():
        return {}
    prev = json.loads(path.read_bytes())
    star = prev.get("star", {})
    fields = ("name", "names", "ra", "dec", "year", "pmra", "pmdec", "periods",
              "unsure", "depths", "tmag", "planet", "literal", "tic")
    if (star.get("related") or any(star.get(k) != who.get(k) for k in fields)
            or set(star.get("keys", ())) != set(who.get("keys", ()))):
        return {}
    live = {s["id"]: s for s in sources if s.get("kind") == "live"}
    ready = {}
    for row in prev.get("sources", ()):
        sid = row["id"]
        if sid in active or sid not in live or row["state"] != "NOTHING" or row["hits"] != 0:
            continue
        src, ctrl = live[sid], row.get("control") or {}
        if (not ctrl.get("came_back") or ctrl.get("star") != (src.get("control") or {}).get("name")
                or ctrl.get("must_have") != src.get("known") or src.get("must", True) != row["must"]
                or src["archive"] != row["archive"]):
            continue
        answers = [q for q in prev.get("queries", ()) if q["source"] == sid]
        controls = [q for q in prev.get("controls", ()) if q["source"] == sid]
        if not controls or not answers or len(answers) != row["queries_on_the_star"]:
            continue
        times = [stamp(q.get("looked") or q["at"]) for q in answers+controls]
        if max(times)-min(times) <= SAMEDAY:
            ready[sid] = dict(row, hits=[], answers=answers, control_answers=controls)
    return ready


def assemble_star(db, slug, shelf=None, sources=None, most_papers=0, old=None):
    """Assemble prior.json + prior.md + prior/raw/* for one star purely from asks.sqlite + local shelf (0 network waits)."""
    row = db.conn().execute("SELECT * FROM stars WHERE slug=?", (slug,)).fetchone()
    if row is None or not row["who_json"]:
        return None
    who = json.loads(row["who_json"])
    who["keys"] = set(who.get("keys") or keys_of(who.get("names") or [row["label"]]))
    rec_dir = Path(row["record_dir"])
    out_dir = rec_dir / "prior"
    out_dir.mkdir(parents=True, exist_ok=True)
    rnet = ReplayNet(out_dir, db, slug, shelf=shelf or Shelf())
    paired = paired_answers(rec_dir / "prior.json", who, db.retry_sources(slug), sources or LIVE)
    periods = [tuple(p) if isinstance(p, list) else p for p in json.loads(row["periods_json"] or "[]")]    # JSON knows no tuples
    rec = look_up(
        row["label"], periods=periods, out=out_dir, hours=None, net=rnet, shelf=rnet.shelf,
        slow=not bool(row["quick"]), say=None, sources=sources, most=most_papers,
        depth=row["depth"], who_ready=who, ready=paired,
    )
    owed = lambda x: any(h.get("must") for h in x.get("not_reached", []))
    if old and owed(rec) and not owed(old) and rec.get("code") != 3 and not new_hits(old, rec):
        return rec    # a late answer that brings nothing new does not undo a search that was complete
    if ask_what_is_missing(db, slug, rnet, rec):
        with db._tx() as c:
            c.execute("UPDATE stars SET status='asking', updated_at=? WHERE slug=?", (time.time(), slug))
        return None
    # Atomic write to record_dir/prior.json as well (same layout as pipe.after)
    raw_bytes = (out_dir / "prior.json").read_bytes()
    tmp = rec_dir / f".prior.json.{os.getpid()}.tmp"
    tmp.write_bytes(raw_bytes)
    os.replace(tmp, rec_dir / "prior.json")
    sha = hashlib.sha256(raw_bytes).hexdigest()
    now_ts = time.time()
    with db._tx() as c:
        c.execute(
            "UPDATE stars SET status='assembled', assembled_at=?, prior_sha256=?, updated_at=? WHERE slug=?",
            (now_ts, sha, now_ts, slug),
        )
    return rec


def assemble_ready(db, shelf=None, sources=None):
    """Assemble every 'asking' star whose required rows (and required control rows) are all done."""
    c = db.conn()
    ready = c.execute(
        "SELECT s.slug FROM stars s "
        "WHERE s.status='asking' AND NOT EXISTS ("
        "  SELECT 1 FROM asks a WHERE a.star_slug=s.slug AND a.must=1 AND a.state IN ('pending','claimed','failed')"
        ") ORDER BY s.priority ASC, s.created_at ASC"
    ).fetchall()
    # Check required control rows are done before assembling (so NOTHING proofs always succeed)
    pending_ctrl = {r[0] for r in c.execute(
        "SELECT DISTINCT source_id FROM asks WHERE phase='control' AND must=1 AND state IN ('pending','claimed','failed')"
    ).fetchall()}
    assembled = []
    for (slug,) in ready:
        star_req_sources = {r[0] for r in c.execute(
            "SELECT DISTINCT source_id FROM asks WHERE star_slug=? AND must=1", (slug,)
        ).fetchall()}
        if star_req_sources & pending_ctrl:
            continue
        rec = assemble_star(db, slug, shelf=shelf, sources=sources)
        if rec is not None:
            assembled.append(slug)
    return assembled


def recheck_late_answers(db, shelf=None, sources=None):
    """Re-read optional answers that arrived AFTER a star was already assembled; log any new claim/FP to late_corrections.jsonl."""
    c = db.conn()
    late = c.execute(
        "SELECT a.id, a.star_slug, a.source_id, s.record_dir FROM asks a "
        "JOIN stars s ON s.slug=a.star_slug "
        "WHERE a.must=0 AND a.state='done' AND a.late_checked=0 "
        "AND s.status='assembled' AND s.assembled_at IS NOT NULL AND a.answered_at > s.assembled_at"
    ).fetchall()
    if not late:
        return 0
    by_star = {}
    for r in late:
        by_star.setdefault(r["star_slug"], []).append(dict(r))
    count = 0
    for slug, items in by_star.items():
        rec_p = Path(items[0]["record_dir"]) / "prior.json"
        old = json.loads(rec_p.read_text()) if rec_p.is_file() else {}
        old_code = old.get("code")
        new_rec = assemble_star(db, slug, shelf=shelf, sources=sources, old=old)
        if new_rec is not None:
            fresh = new_hits(old, new_rec)
            if new_rec.get("code") == 3 or fresh:
                db.record_late_correction(
                    slug,
                    ",".join(sorted({x["source_id"] for x in items})),
                    dict(old_code=old_code, new_code=new_rec.get("code"), new_hits=len(fresh),
                         sample=[dict(source=h.get("source"), what=h.get("what"), id=h.get("id"), says=str(h.get("says") or "")[:160]) for h in fresh[:5]]),
                )
                count += 1
        with db._tx() as tx:
            for x in items:
                tx.execute("UPDATE asks SET late_checked=1 WHERE id=?", (x["id"],))
    return count


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("star", nargs="?", help="TOI-4315.01, TIC 123, KOI-7479.01, EPIC 249865296.01, CTOI-311276853.01, HD 8560 ...")
    ap.add_argument("--period", type=lambda x: (float(x.partition(":")[0]), float(x.partition(":")[2])) if ":" in x else float(x), action="append", default=[], metavar="DAYS[:ERROR]", help="period in days. If it is not given, the lists are asked for it")
    ap.add_argument("--out", type=Path, help="folder for prior.json, prior.md and the raw answers")
    ap.add_argument("--fresh", type=float, default=24, metavar="HOURS", help="renew lists older than this")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quick", action="store_true", help="do not ask VizieR for every catalogue at the place of the star, which takes up to a minute")
    ap.add_argument("--exam", action="store_true", help="look for work that is known to exist, and say what was found and missed")
    ap.add_argument("--refresh", action="store_true", help="only bring the lists up to date")
    ap.add_argument("--depth", type=float, metavar="PPM", help="how deep the dip is. A star nearby that varies is looked for as far away as it can still make it")
    ap.add_argument("--screen", choices=sorted(QUESTIONS), help="only this question, the cheapest sources first, and an end as soon as it is settled. No complete search: `new`, has anybody listed or explained it; `planet`, is it settled what it is")
    ap.add_argument("--learn", nargs="+", metavar="FOLDER", help="learn from finished records which sources to ask first (src/astronomy/prior_order.json)")
    ap.add_argument("--bundle", type=Path, metavar="RECORD", help="build reading/STAR.md and .json from an existing record folder without network")
    ap.add_argument("--enqueue", action="store_true", help="enqueue star into shared asks.sqlite without waiting")
    ap.add_argument("--assemble", metavar="SLUG", help="assemble prior.json for SLUG from answered rows in asks.sqlite")
    ap.add_argument("--priority", type=float, default=1.0, help="queue priority (lower runs first, e.g. FPP)")
    args = ap.parse_args()
    say = lambda *a: print(*a, file=sys.stderr, flush=True)
    try:
        if args.bundle:
            b = bundle_from_record(args.bundle, shelf=Shelf())
            jp, mp = write_bundle(b, args.out or args.bundle)
            print(f"{b['slug']}: {b['hit_count']} unique hits -> {mp}")
            return 0
        if args.enqueue:
            import asks as _asks
            need(args.star and args.out, "say STAR and --out RECORD_DIR")
            slug = args.out.name
            _asks.submit_star(slug, args.star, args.out, periods=args.period, depth=args.depth, priority=args.priority, quick=args.quick)
            print(f"queued {slug} ({args.star})")
            return 0
        if args.assemble:
            import asks as _asks
            db = _asks.AsksDB()
            rec = assemble_star(db, args.assemble)
            need(rec is not None, f"{args.assemble} is not ready in asks.sqlite")
            print(json.dumps(rec, indent=1, ensure_ascii=False, default=str) if args.json else page(rec))
            return rec["code"]
        if args.refresh:
            metas, rests = renew(Net(), Shelf(), args.fresh, say, patient=True), [60, 300]
            open_ = lambda m: math.inf if m.get("failed") else len(m.get("waiting") or [])
            while left := {m["id"]: open_(m) for m in metas if open_(m)}:    # goes on until every list is whole. When nothing gets further, the archives get a minute, then five, and then it ends
                again = renew(Net(), Shelf(), args.fresh or 24, say, only=left, patient=True)
                metas = [m for m in metas if m["id"] not in left]+again
                if all(open_(m) >= left[m["id"]] for m in again):
                    if not rests:
                        break
                    time.sleep(rests.pop(0))
            print(f"{sum(not m.get('failed') for m in metas)} of {len(metas)} lists are up to date, {sum(m.get('rows', 0) for m in metas)} rows, {sum(m.get('bytes', 0) for m in metas)/1e6:.0f} MB")
            return 2 if any(m.get("failed") or m.get("waiting") for m in metas) else 0
        if args.exam:
            rows, good = exam(args.out or HOME/"exam", args.fresh, slow=not args.quick, say=lambda *a: print(*a, flush=True), only=[args.star] if args.star else None)
            return 0 if good else 2
        if args.learn:
            ORDER.write_text(json.dumps(learn(args.learn), indent=1)+"\n")
            return 0
        need(args.star, "say which star")
        if args.screen:
            r = screen(args.star, args.screen, args.period, args.out, depth=args.depth, slow=not args.quick, say=say)
            print(json.dumps(r, indent=1, ensure_ascii=False, default=str) if args.json else screen_page(r), flush=True)
            os._exit(3 if r["result"] in ("NOT A PLANET", "NOT NEW", LISTED) else 2)    # what is still being asked somewhere is not waited for
        r = look_up(args.star, args.period, args.out, args.fresh, slow=not args.quick, say=say, depth=args.depth)
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2
    print(json.dumps(r, indent=1, ensure_ascii=False, default=str) if args.json else page(r))
    return r["code"]


if __name__ == "__main__":
    raise SystemExit(main())
