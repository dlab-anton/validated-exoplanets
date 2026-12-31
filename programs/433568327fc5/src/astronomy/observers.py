"""Everything that others observed of one star: transits tried from the ground, sharp images, spectra.

A paper once named two transits seen from the ground with their depths and a third without one. The observer had
written a depth nearly twice that of TESS and that no neighbour was cleared, the archive had its date wrong by a day,
and four attempts that came late or unclear were not mentioned at all. So this program takes all of them, reads what
the observers wrote, and works out against the ephemeris of today whether a transit was due and what does not fit.

A number is read only where the text states it in a clear form. Everything else stays text, with its line, for a reader.
"""
import argparse
import csv
import datetime
import hashlib
import html
import io
import json
import math
from pathlib import Path
import re
import sys
import time
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior
import speeds
import verdict

VERSION = 2
SITE = "https://exofop.ipac.caltech.edu/tess/"
PAGE, REMARKS, FILE = SITE+"target.php?id={id}&json", SITE+"download_obsnotes.php?tid={id}", SITE+"get_file.php?id={fid}"
SECTIONS = ("time_series", "imaging", "spectroscopy", "files", "stellar_companions", "planet_parameters", "tois")
MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
MONTHS = "January February March April May June July August September October November December".split()
LATE_ENOUGH = 10.    # minutes. Ground-based mid-times of shallow transits wander by some minutes, however good the white noise looks
STATES = ("on target", "on a neighbour", "not seen", "unclear", "not covered")
ELSEWHERE = re.compile(r"(?i)(?:~?\s*(?P<deep>[\d.]+)\s*ppt[^.;]{0,40}?)?\b(?:NEB|V.?shaped?|deep|EB-like|eclips\w+|transit)?\s*(?:event|eclipse|dip)\s+on\s+T(?!1\b)\d+(?P<rest>.*)")    # T1 is the target, T2 and so on are other stars


# ---- days and times
def jd(day):
    """Julian date of 0 h of a day written 2021-02-08 or 20210208, or None."""
    m = re.fullmatch(r"(20\d\d)[-./]?(\d\d)[-./]?(\d\d)", str(day or "").strip()[:10])
    try:
        return datetime.date(*map(int, m.groups())).toordinal()+1721424.5 if m else None
    except ValueError:
        return None


def from_utc(t, ra, dec):
    """BJD in TDB of a JD in UTC, right to some seconds: the way of the light to the Sun and the seconds between the two clocks."""
    d = t-2451545
    g, q = math.radians(357.529+.98560028*d), 280.459+.98564736*d
    lon, tilt = math.radians(q+1.915*math.sin(g)+.02*math.sin(2*g)), math.radians(23.439)
    r = 1.00014-.01671*math.cos(g)-.00014*math.cos(2*g)
    sun = r*math.cos(lon), r*math.sin(lon)*math.cos(tilt), r*math.sin(lon)*math.sin(tilt)
    a, b = math.radians(ra), math.radians(dec)
    return t-(sun[0]*math.cos(b)*math.cos(a)+sun[1]*math.cos(b)*math.sin(a)+sun[2]*math.sin(b))*499.00478/86400+69.184/86400


def day_of(t):
    return datetime.date.fromordinal(math.floor(t-1721424.5)).isoformat()


def clock(t):
    minutes = round((t-.5) % 1*1440)
    return f"{day_of(t if minutes < 1440 else t+.01)} {minutes % 1440//60:02d}:{minutes % 60:02d}"


def full(text, days):
    """Observers drop the leading digits of a Julian date in many ways (9253.6561, 10376.5610, 0738.7247). They are put back only when exactly one
    completion falls on the day of the observation."""
    x = float(text)
    if x > 2.4e6:
        return x
    whole = text.split(".")[0]
    if len(whole) < 3 or not days:
        return None
    step = 10**len(whole) if len(whole) < 5 else 1e5
    fits = {round(x+k*step, 8) for d in days for k in [round((d+.5-x)/step)] if abs(x+k*step-d-.5) < 2}
    if len(whole) == 5:
        fits |= {x+2450000 for d in days if abs(x+2450000-d-.5) < 2}
    return fits.pop() if len(fits) == 1 else None


# ---- the text of an observer
HISTORY = re.compile(r"(?i)^\W*(?:\d+[.)]\s*)?(?:previous ttf comments?|(?:the )?comments? in (?:the )?ttf|ttf (?:comments?|description|notes?)|ttf\s*:|notes from (?:the )?(?:ttf|exo-?fop|spoc)|notes in the tess transit finder|the transit finder notes say|tess comment|from (?:the )?ttf|(?:spoc|qlp) s\d+|(?:[VCP]?PC|VP|PPC|CPC|KP|FA|FP)\??\+?\s+\S*\s*(?:qlp|spoc|tica|glp)-)")
HEAD = re.compile(r"^\s*(?:\d+[.)]\s*|[-•*]\s+)?(?P<name>[A-Z(][A-Za-z²*/() .\-µ]{2,60}?)\s*(?P<unit>\((?:ppt|min\.?|arc-?sec\w*|px|pixels?)\))?\s*[:=]\s*(?P<rest>.*)$")
GOAL = re.compile(r"(?i)^\W*(?:\d+[.)]\s*)?(?:goals?\b|goal\(s\)|aims?\b|objectives?|observation objectives?|background\b|the next observation|(?:this|the) (?:goal|aim|purpose) |purpose)")
STARTS = re.compile(r"^\s*(?:\d+[.)]\s|\(\d+\)|[a-z][.)]\s|[-•*]\s|--)")


def blocks(text):
    """The text in pieces that belong together, each with its first line: a heading with what follows, a bullet, a paragraph.
    What an observer copied about earlier observations is marked, because it is not about this one."""
    out, now, history = [], None, False
    for n, line in enumerate(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"), 1):
        bare = line.strip()
        if not bare:
            now = None
            continue
        if HISTORY.match(line):
            history, now = True, None
        elif history and (re.match(r"^\s*\d+[.)]\s*[A-Z]", line) or re.match(r"^\s*[A-Z][A-Z ()/-]{5,}:", line)):
            history, now = False, None
        heads = not history and HEAD.match(line)
        if now is None or not history and (heads or STARTS.match(line) or now["short"]):
            now = dict(line=n, parts=[], history=history, goal=bool(GOAL.match(line)), short=False)
            out.append(now)
        now["parts"].append((n, bare))
        now["short"] = bool(heads) and len(heads["rest"]) < 60 and not now["goal"] and "INTERPRETATION" not in bare.upper()    # a line of a table: name and value
    return out


def sentences_in(block):
    """(first line, words) of each sentence of a block."""
    flat, where = "", []
    for n, part in block["parts"]:
        where.append((len(flat), n))
        flat += part+" "
    cut = [0]+[m.end() for m in re.finditer(r"(?:(?<=[a-z0-9)\]%\"”'][.!?;])|(?<=[A-Z]{2}[.])|(?<=[.];)|(?<=\]))\s+(?=[A-Z(\[~])", flat) if not re.search(r"(?:\b[A-Z]|\b(?:min|hrs?|vs|approx|ca|Fig|dr|etc))\.\s*$", flat[:m.end()])]+[len(flat)]
    out = []
    for a, b in zip(cut, cut[1:]):
        words = flat[a:b].strip()
        if words:
            out.append((max(n for at, n in where if at <= a), words))
    return out


NUM = r"(\d{7}(?:\.\d+)?|\d{3,5}\.\d{2,})"
CENTRE = r"(?:transit\s*)?(?:center|centre|mid-?\s?(?:point|time|transit)?|T_?c|T0)(?:\s*time)?(?:\s*\((?:BJD|TDB|_)+\))?"
FIELDS = {    # name: the ways in which observers write it. The first group is the number
    "predicted_mid": (rf"(?i)\b(?:predicted|expected)\s+{CENTRE}\s*[:=]?\s*{NUM}", rf"\bTc predicted\s*[:=]\s*{NUM}", rf"(?i)predicted transit mid-?point\s*[:=]\s*{NUM}"),
    "measured_mid": (rf"(?i)\b(?:measured|observed|fitted|calculated|best[- ]fit)\s+{CENTRE}\s*[:=]?\s*{NUM}", rf"\bTc measured\s*[:=]\s*{NUM}"),
    "predicted_ingress": (rf"(?i)\bpredicted\s+ingr(?:ess)?\.?(?:\s*time)?\s*[:=]?\s*(\d*\.\d{{3,}})", ),
    "predicted_egress": (rf"(?i)\bpredicted\s+egr(?:ess)?\.?(?:\s*time)?\s*[:=]?\s*(\d*\.\d{{3,}})", ),
    "measured_ingress": (rf"(?i)\b(?:measured|observed)\s+ingr(?:ess)?\.?(?:\s*time)?\s*[:=]?\s*(\d*\.\d{{3,}})", ),
    "measured_egress": (rf"(?i)\b(?:measured|observed)\s+egr(?:ess)?\.?(?:\s*time)?\s*[:=]?\s*(\d*\.\d{{3,}})", ),
}
LONG = r"(?:(\d+):(\d\d)(?!\d)|(\d+(?:\.\d+)?)\s*(min|h(?:ou)?rs?\b|h\b)?)"
UNIT = r"\s*[\"”″]?\s*-?\s*(ppt|ppm|mmag|%)(?![a-z])"
ARC = r"(?:\"|”|″|''|’’|\s*arc-?\s?sec\w*)"
AWAY = re.compile(r"(?P<about>~|≈|about |approximately |approx\.? )?\s*(?<![\d.:-])(?P<n>\d+(?:\.\d+)?)\s*-?\s*(?P<unit>min(?:ute)?s?|h(?:ou)?rs?)\b\.?\s*(?:[\[(][^\])]{0,30}[\])]\s*|~?\d+(?:\.\d+)?\s*(?:σ|sig(?:ma)?)\s*)?,?\s*(?P<way>late|early|later|earlier)\b", re.I)
EDGE = re.compile(r"(?i)\b(in|e)gr(?:ess(?:es)?)?\b")
ON_TIME = re.compile(r"(?i)\bon[- ]time\b")
LONGER = re.compile(r"(?i)(?<![\d.])(\d+(?:\.\d+)?)\s*min\w*\.?\s*(?:[\[(][^\])]{0,30}[\])]\s*)?(longer|shorter)")
THING = r"(?:transits?|events?|ingress(?:es)?|egress(?:es)?|signal|dip|full)"
OTHERS = re.compile(r"(?i)\bNEBs?\b|\bneighbou?r|\bnearby\b|\bT\d+\b|\bfield stars?\b")
NOT_SEEN = (re.compile(rf"(?i)\b(?:did not|could not|didn[’']t|couldn[’']t|unable to|cannot|can not|failed to|not)\s+(?:\w+\s+){{0,3}}?(?:detect\w*|see|seen|observe|find|found)\b(?:[^.;]|[.](?=\d)){{0,70}}?\b{THING}\b"),
            re.compile(rf"(?i)\bno\s+(?:[\w.~-]+\s+){{0,6}}?{THING}\b(?:[^.;]|[.](?=\d)){{0,40}}?\b(?:detected|seen|observed|found|visible|present|in the window|on target)"),
            re.compile(rf"(?i)\b{THING}\b(?:[^.;]|[.](?=\d)){{0,60}}?\b(?:was|were|is|could)\s+not\s+(?:be\s+)?(?:detected|seen|observed|found|visible)"),
            re.compile(rf"(?i)\bruled?\s+out\s+(?:the|a|an|any)\b(?:[^.;]|[.](?=\d)){{0,60}}?\b{THING}\b"), re.compile(r"(?i)\bflat\s+light\s?-?curve"), re.compile(r"(?i)\bnon-?detection\b"))
SEEN = (re.compile(rf"(?i)\b{THING}\s+(?:is|was|arrived|occurred)\s+(?:~|about )?\d+(?:\.\d+)?\s*min\w*\s+(?:\([^)]*\)\s*)?(?:late|early)"), re.compile(rf"(?i)(?<!to )(?<!not )\bdetect(?:ed|ing|s)?\b(?:[^.;]|[.](?=\d)){{0,190}}?(?:\b{THING}\b|ppt\b)"), re.compile(rf"(?i)\b{THING}\b(?:[^.;]|[.](?=\d)){{0,60}}?\b(?:was|were|been)\s+(?:\w+\s+)?(?:detected|observed|seen|confirmed)\b"),
        re.compile(rf"(?i)\b(?:observation|fit)\s+produced\b(?:[^.;]|[.](?=\d)){{0,80}}?\b{THING}\b"), re.compile(rf"(?i)\bobserved\s+(?:a|an)\s+(?:[^.;]|[.](?=\d)){{0,60}}?ppt\b"))
MAYBE = re.compile(r"(?i)\b(?:possibl[ey]|maybe|tent?atively|tentative|t[ea]tatively|likely|probabl[ye]|perhaps|marginal\w*|suspect|suspicious|questionable|hints?|unclear|inconclusive|may have|might|may be|not (?:clear|convincing|certain|real)|no convincing|not? be real|apparent)\b")
POOR = re.compile(r"(?i)\btoo shallow to be (?:detected|seen)|\btoo (?:much scatter|noisy|poor)\b|^\W*inconclusive\b|\b(?:result|observation|data)\w*\s+(?:is|are|was|were)\s+(?:\w+\s+)?(?:inconclusive|unusable|too noisy)|\bcloud\w*\b[^.;]{0,40}\bprevented\b")
DOUBT = re.compile(rf"(?i)\b(?:event|transit|detection|ingress|egress|result)\w*\b(?:[^.;]|[.](?=\d)){{0,50}}?\b(?:is|are|was|be)\s+(?:\w+\s+)?(?:suspect|questionable|unclear|inconclusive|not clear|not convincing|doubtful|likely not real|not real)|\bno convincing\b(?:[^.;]|[.](?=\d)){{0,30}}\b(?:event|transit)")
COVER = ((re.compile(r"(?i)\be\s*[-–]\s*(\d+(?:\.\d+)?|NA)\s*(?:min\s*)?/\s*i\s*\+?\s*(\d+(?:\.\d+)?|NA)"), "egress and ingress"),
         (re.compile(r"(?i)\bTc\s*[-–]\s*(\d+(?:\.\d+)?)\s*/\s*\+?\s*(\d+(?:\.\d+)?)\s*(min|h(?:ou)?rs?|h\b)"), "centre"), (re.compile(r"(?i)[(\s][-–](\d+(?:\.\d+)?)\s*/\s*\+(\d+(?:\.\d+)?)\s*(min)"), "centre"),
         (re.compile(r"(?i)(?<![\d.])(\d{4,7}\.\d{3,})\s*(?:to|until|-|–)\s*(\d{4,7}\.\d{3,})"), "times"))
CLEARED = (re.compile(r"(?i)\bcleared\s+(?:NEBs?\s+in\s+)?(?:the\s+)?(?:only\s+)?(\d+)\s*(?:/|out\s+of|of)\s*(?:the\s+)?(\d+)"), re.compile(r"(?i)\bclears?\s+(\d+)\s*(?:/|out\s+of|of)\s*(?:the\s+)?(\d+)"), re.compile(r"(?i)(?<![\d.])(\d+)\s*(?:/|out\s+of|of)\s*(?:the\s+)?(\d+)\s+(?:of the |potential |gaia |field |nearby )*(?:stars?|neighbou?rs?|NEBs?|sources?)?\s*(?:were |was |are )?(?:likely |formally )?cleared"),
           re.compile(r"(?i)(?<![\d.])(\d+)\s*(?:/|out\s+of|of)\s*(?:the\s+)?(\d+)\s+(?:of\s+)?(?:the\s+)?(?:\w+\s+)?stars\b[^;]{0,24}?\bwere\s+(?:cleared|likely)"), re.compile(r"(?i)showed that\s+(\d+)\s*/\s*(\d+)\s+of the stars were cleared"))
NONE_CLEARED = re.compile(r"(?i)\b(?:did not|didn[’']t|could not|not)\s+clear\s+any\b|\bcleared\s+no\s+(?:stars|neighbou?rs)|\bnone of the\b[^.;]{0,40}\b(?:are|were|was)\b[^.;]{0,16}\bcleared\b|\bno (?:nearby |field |neighbou?r\w* )?(?:stars?|neighbou?rs?|NEBs?)\s+(?:were |was )?cleared\b")
ALL_CLEARED = re.compile(r"(?i)\bfield\b(?:[^.;]|[.](?=\d)){0,40}?\b(?:was|is|has been|may be considered)\s+(?:also\s+)?(?:fully\s+)?(?:considered\s+)?cleared|\bclears?\s+all\s+(?:the\s+)?(?:stars|neighbou?rs)|\ball\b(?:[^.;]|[.](?=\d)){0,40}?\b(?:stars|neighbou?rs)\b(?:[^.;]|[.](?=\d)){0,20}?\bcleared\b(?!\s+(?:except|with exception))|\bcleared (?:all|the) (?:neighbou?rs|field)|\bfully cleared\b")
WAVERS = re.compile(r"(?i)\bT\d+\b(?:[^.;]|[.](?=\d)){0,100}?\b(?:suspicious|events?|eclips\w+|transit-like|possible (?:be )?a?\s*NEB|dip)\b|\b(?:events?|eclips\w+|dip)\b(?:[^.;]|[.](?=\d)){0,40}?\b(?:in|on)\s+T(?!1\b)\d+\b|\bpossibl[ey]\s+(?:be\s+)?an?\s+NEB\b|\bcontaminated by\b|\bNEB (?:was )?(?:detected|found|identified)\b")


def quote(found, words, line, name, **more):
    return dict(more, words=words[:600], file=name, line=line)


def number_of(text):
    """'~1' says no more than between one half and one and a half. (value, half of the last digit)"""
    digits = len(text.split(".")[1]) if "." in text else 0
    return float(text), .5*10**-digits


def depth_in(words):
    """Depths in parts per thousand that a sentence gives for what was seen. Not the scatter, not a prediction, not the squared ratio of the radii, not a range."""
    out = []
    for m in re.finditer(r"(?<![\d.])(\d*\.?\d+)"+UNIT, words):
        before = words[max(0, m.start()-46):m.start()]
        if re.search(r"(?i)(?:rms|scatter|\+/-|±|<~?\s*|R[*s]\)?\s*\)?\s*[²2^]*\s*[:=]?\s*[-~]?\s*)[^,;)]{0,22}$", before) or re.search(r"(?i)\b(?:predicted|expected|ephemeris value|TESS|required|than)\b[^,;)]{0,34}$", before) or re.search(r"[\d.]\s*[-–]\s*$", before) or re.match(r"\s*/\s*(?:\d+\s*)?min", words[m.end():]) or re.match(r"[^,;.]{0,12}(?:predicted|expected)", words[m.end():]):
            continue
        if m[2] == "%" and not re.match(r"\s*(?:deep|depth|transit|event|dip)", words[m.end():]):    # 80% of a transit is no depth
            continue
        scale = dict(ppt=1., ppm=1e-3, mmag=.921034)
        x, half = number_of(m[1].lstrip(".") and (("0"+m[1]) if m[1].startswith(".") else m[1]))
        f = scale.get(m[2].lower(), 10.)
        out.append((x*f, half*f))
    return out


def minutes(m, first=1):
    """A length written as 3:42, 222 min or 2.1 h."""
    h, mm, x, unit = m.group(first), m.group(first+1), m.group(first+2), m.group(first+3)
    return int(h)*60+int(mm) if h else float(x)*(60 if unit and unit[0].lower() == "h" else 1)


def edge_of(words, m):
    """What came late: "ingress" or "egress" if the words say so, None if it is the whole transit. The nearest words before the number count, else those right behind it."""
    for part in (re.split(r"(?i)\bdetect\w*", words[max(0, m.start()-45):m.start()])[-1], re.split(r"[,;]|[.]\s", words[m.end():m.end()+60])[0]):
        named = [x[1].lower()+"gress" for x in EDGE.finditer(part)]
        if named:
            return named[-1] if len(set(named)) == 1 or "respectively" in words else None
    return None


def verdict_of(lines):
    """What the observer says about the target: seen, possible, none, mixed or silent, with the sentences that say it.
    A sentence that wants something, or that is only about the neighbours, says nothing about the target."""
    yes, no, maybe = [], [], []
    for n, words in lines:
        clean = re.sub(r"(?i)\b(min|mins|hrs?)\.(?=[\s,])", r"\1", words)
        clean = re.sub(r"(?i)\bprevented\b[^.;]{0,30}\bdetecting\b", " ", clean)
        clean = re.sub(r"(?i)\b(?:in an? )?attempt(?:ing|ed)?\s+to\s+(?:\w+\s+)?(?:detect|clear|confirm)|\b(?:to|too shallow to(?: be)?)\s+(?:re-?|firmly |possibly )?detect(?:ed|ion)?\b", " ", clean)
        for p in NOT_SEEN:
            for m in p.finditer(clean):
                about = clean[m.start():m.end()]
                other = OTHERS.search(about) or OTHERS.match(clean[m.end():m.end()+25].strip(" .,;in")) and not re.search(r"(?i)target", about)
                if not other and not re.search(r"(?i)outside|other than|significant change", about):
                    (maybe if re.search(r"(?i)no convincing", about) else no).append((n, words))
        denied = [m.span() for p in NOT_SEEN for m in p.finditer(clean)]
        for p in SEEN:
            for m in p.finditer(clean):
                if any(a <= m.start() < b for a, b in denied) or re.search(r"(?i)\b(?:not|no)\s+(?:\w+\s+){0,2}$", clean[:m.start()]):
                    continue
                about = m[0]
                if OTHERS.search(about) and not re.search(r"(?i)target", about) or re.search(r"(?i)\bon\s+T(?!1\b)\d+", about):
                    continue
                (maybe if MAYBE.search(clean[max(0, m.start()-45):m.end()]) or DOUBT.search(clean) else yes).append((n, words))
        if DOUBT.search(clean) and not OTHERS.search(clean):
            maybe.append((n, words))
    said = list(dict.fromkeys(no+yes+maybe))
    if not said and (poor := [(n, w) for n, w in lines if POOR.search(w)]):
        return "too poor", poor
    state = "mixed" if no and (yes or maybe) else "none" if no else "possible" if maybe else "seen" if yes else "silent"
    return state, sorted(said)


def read_note(text, name, days=()):
    """What one file of an observer says. Every value comes with the words it was read from."""
    out = dict(file=name, said={}, fields={}, history=[], to_read=[])
    parts = blocks(text)
    own = [b for b in parts if not b["history"]]
    lines = [s for b in own if not b["goal"] for s in sentences_in(b)]
    days = list(days)
    top = "\n".join(text.split("\n")[:12])
    named = list(dict.fromkeys(re.findall(r"(?i)(?:\bUTC?\s?|\bon\s+|_)(20[12]\d[.-]?[01]\d[.-]?[0-3]\d)(?!\d)", top)))
    out["days"] = [x for x in dict.fromkeys(day_of(jd(d)) for d in named if jd(d))]
    days += [jd(d) for d in out["days"]]
    m = re.search(r"(?i)\b(?:TIC\s?\d{5,}|TOI-?\s?\d+)\s?[.-](\d\d)\b", top)
    out["candidate"] = m[1] if m else None
    flat = [(n, l) for b in own if not b["goal"] for n, l in b["parts"]]

    def put(name_, value, n, words, **more):
        out["fields"].setdefault(name_, dict(more, value=value, words=words[:300], line=n))
    for key, forms in FIELDS.items():
        for n, line in flat:
            m = next((m for p in forms for m in [re.search(p, line)] if m), None)
            if m:
                if float(m[1]) < 1:    # a table of the neighbours gives only the part of the day
                    put(key+"_part", float(m[1]), n, line)
                elif (x := full(m[1], days)) is not None:
                    put(key, x, n, line, whole=len(m[1].split(".")[0]) == 7, step=.5*10**-len(m[1].split(".")[1]) if "." in m[1] else .5)
                else:
                    out["to_read"].append(quote(0, line, n, name, why="this time fits no day of the observation"))
                break
    near = out["fields"].get("predicted_mid")
    for key in ("predicted_ingress", "predicted_egress", "measured_ingress", "measured_egress"):
        part = out["fields"].pop(key+"_part", None)
        if part and near and key not in out["fields"]:
            whole = round(near["value"]-part["value"])
            out["fields"][key] = dict(part, value=whole+part["value"])
    for n, line in flat:
        for key, form in (("predicted_duration", r"(?i)\bpredicted\s+(?:transit\s+)?duration\s*(?:\(min\.?\))?\s*[:=]?\s*"+LONG), ("measured_duration", r"(?i)\b(?:measured|observed|fitted)\s+(?:transit\s+)?duration\s*(?:\(min\.?\))?\s*[:=]?\s*"+LONG), ("images", r"(?i)\b(?:number of images|nexp)\s*[:=]?\s*(\d+)"), ("length", r"(?i)\bduration of (?:the )?observation\s*(?:\(min\.?\))?\s*[:=]\s*(\d+(?:\.\d+)?)")):
            m = re.search(form, line)
            if m and (key in ("images", "length") or m[1] or m[4] or "(min" in line):
                put(key, minutes(m) if "duration" in key else float(m[1]), n, line, unit="" if key == "images" else "min")
        for key, form in (("predicted_depth", r"(?i)\b(?:predicted|target predicted)\s+(?:transit\s+)?depth\s*(\(ppt\))?\s*[:=]?\s*~?(\d*\.?\d+)(?:"+UNIT+")?"), ("measured_depth", r"(?i)\b(?:measured|observed|modell?ed)\s+(?:transit\s+)?depth\s*(\(ppt\))?\s*(?:is|was|of|[:=])?\s*~?(\d*\.?\d+)(?:"+UNIT+")?")):
            m = re.search(form, line)
            if m and (m[1] or m[3] or "target predicted" in line.lower()):
                x, half = number_of("0"+m[2] if m[2].startswith(".") else m[2])
                f = dict(ppt=1., ppm=1e-3, mmag=.921034).get((m[3] or "ppt").lower(), 10.)
                bands = re.findall(r"(?<![\d.])(\d*\.?\d+)\s*ppt\s*\((\w+)\)", line)
                put(key, x*f, n, line, unit="ppt", half=half*f, **(dict(bands={b: float(v) for v, b in bands}) if len(bands) > 1 else {}))
    for n, words in [(n, l) for n, l in flat]+lines:
        m = re.search(r"(?i)\brms\b(?P<mid>[^.;:=\d]{0,34}[:=]?\s*(?:\+/-|±)?\s*)(?P<x>\d*\.\d+|\d+)\s*(?P<u>ppt|ppm|mmag)?\s*(?P<bin>/\s*(\d+)\s*-?min\w*(?P<u2>\s*ppt)?)?", words)
        if m and (m["u"] or m["u2"] or "(ppt)" in m["mid"]) and "/10" not in m["mid"] and "bin" not in m["mid"].lower():
            f = dict(ppt=1., ppm=1e-3, mmag=.921034)[(m["u"] or "ppt").lower()]
            bin_ = re.search(r"\d+", m["bin"] or "")
            put("scatter", float(m["x"])*f, n, words, unit="ppt", per_minutes=float(bin_[0]) if bin_ else None)
    # the aperture
    radii = []
    for n, words in [(n, l) for n, l in flat]+lines:
        for m in re.finditer(r"(?i)\baperture\s*(?:radius)?\s*(?:\(arc-?seconds?\))?[^.\d]{0,48}?[:=]?\s*(?:\d+(?:\.\d+)?\s*(?:px|pix\w*\.?)\s*[(=;,]+\s*)?(\d+(?:\.\d+)?)"+ARC, words):
            radii.append((float(m[1]), n, words))
        for m in re.finditer(r"(?<![\d.'])(\d+(?:\.\d+)?)"+ARC+r"(?:\s+(?:radius|uncontaminated|target|fixed|photometric|optimi[sz]ed))*\s+apertures?\b", words):
            radii.append((float(m[1]), n, words))
        for m in re.finditer(r"(?i)(?<![\d.])\d+(?:\.\d+)?\s*(?:px|pix\w*)\s*\((\d+(?:\.\d+)?)"+ARC+r"\)(?:[^.;]|[.](?=\d)){0,20}aperture|aperture(?:[^.;]|[.](?=\d)){0,40}?\bof\s+\d+(?:\.\d+)?\s*(?:px|pix\w*)\s*\((\d+(?:\.\d+)?)"+ARC, words):
            radii.append((float(m[1] or m[2]), n, words))
    radii = [r for r in radii if .5 <= r[0] <= 60]
    if radii:
        r = next((x for x in radii if re.search(r"(?i)aperture\s*radius", x[2])), radii[0])    # the line with that name, else the first
        put("aperture_arcsec", r[0], r[1], r[2], all=sorted({x[0] for x in radii}))
    for n, words in lines:
        if re.search(r"(?i)\buncontaminated\b", words):
            put("uncontaminated", True, n, words)
        if m := re.search(r"(?i)(?<!un)\bcontaminated\b", words):
            put("contaminated", True, n, words)
    # when the telescope looked
    for n, words in lines+flat:
        for form, what in COVER:
            m = form.search(words)
            if not m or "coverage" in out["fields"]:
                continue
            if what == "times":
                a, b = full(m[1], days), full(m[2], days)
                if a and b and 0 < b-a < 1:
                    put("coverage", [a, b], n, words, relative_to="times")
            else:
                f = 60. if what == "centre" and m[3].lower().startswith("h") else 1.
                put("coverage", [None if x.upper() == "NA" else float(x)*f for x in m.groups()[:2]], n, words, relative_to=what)
    # what was seen
    state, said = verdict_of(lines)
    out["outcome"] = state
    out["said"] = [quote(0, w, n, name) for n, w in said]
    # observers put how late in the sentence of the detection; the number is about the whole transit, ingress and egress move with it
    for n, words in said+[x for x in lines if x not in said]:
        if OTHERS.search(words) and (n, words) not in said:
            continue
        text_ = re.sub(r"(?i)\brelative to[^.;)]*", "", words)
        if state != "none" and (m := AWAY.search(text_)) and not re.match(r"(?i)\s*(?:than|event|~?\d+\s*ppt event)?\s*in T\d", words[m.end():]):
            x = float(m["n"])*(60 if m["unit"][0].lower() == "h" else 1)*(1 if m["way"].lower().startswith("late") else -1)
            put("late", x, n, words, unit="min", half=number_of(m["n"])[1]*(60 if m["unit"][0].lower() == "h" else 1), **(dict(of=e) if (e := edge_of(text_, m)) else {}))
        elif state != "none" and (m := ON_TIME.search(words)) and (n, words) in said:
            put("late", 0., n, words, unit="min", half=5., **(dict(of=e) if (e := edge_of(words, m)) else {}))
        if (n, words) in said and (m := LONGER.search(words)):
            put("longer", float(m[1])*(1 if m[2].lower() == "longer" else -1), n, words, unit="min")
    if "measured_depth" not in out["fields"] and state != "none":
        for n, words in said:
            if found := depth_in(words):
                put("measured_depth", found[0][0], n, words, unit="ppt", half=found[0][1])
                break
    if state == "none" and "measured_depth" in out["fields"]:
        out["fields"].pop("measured_depth")
    # the neighbours
    near = []
    for n, words in lines:
        if not re.search(r"(?i)clear", words):
            continue
        m = max((m for p in CLEARED for m in p.finditer(words) if int(m[1]) <= int(m[2])), key=lambda m: (int(m[2]), int(m[1])), default=None)
        if m and int(m[2]) > (out["fields"].get("cleared") or {}).get("of", 0):
            out["fields"].pop("cleared", None)
            put("cleared", int(m[1]), n, words, of=int(m[2]))
        if NONE_CLEARED.search(words):
            put("none_cleared", True, n, words)
        elif ALL_CLEARED.search(words) and not re.search(r"(?i)\bon previous|earlier observation|\bgoal|\btwice\b", words):
            put("field_cleared", True, n, words)
        if (m := re.search(r"(?i)not cleared[^:]{0,12}:\s*(.*)", words)) and (stars := re.findall(r"\bT(\d+)\b", m[1])):    # "NA" does not mean "none"
            put("not_cleared", sorted({int(x) for x in stars}), n, words)
        if re.search(r"(?i)\bclear(?:s|ed)?\b", words) and not re.search(r"(?i)not clear in|clear in the un", words):
            near.append(quote(0, words, n, name))
    out["neighbours_said"] = near[:8]
    counts = [(n, m) for n, l in flat for m in [re.match(r"\s*(\d+)\s+\**\s*(likely cleared|cleared|not cleared)\b", l, re.I)] if m]
    if len(counts) > 2 and "cleared" not in out["fields"]:    # the summary of AstroImageJ: one line for each verdict
        put("cleared", sum(int(m[1]) for _, m in counts if "not" not in m[2].lower()), counts[0][0], "; ".join(m.string.strip() for _, m in counts), of=sum(int(m[1]) for _, m in counts))
    for n, words in lines:
        if WAVERS.search(words) and not re.search(r"(?i)unlikely|no pattern|did not detect|\bno (?:obvious )?NEB|likely not|\bis (?:probably |likely )?clear", words):
            out["to_read"].append(quote(0, words, n, name, why="a neighbour may be involved"))
    if state in ("mixed", "silent"):
        out["to_read"].append(quote(0, " ".join(w for _, w in said[:3]) or " ".join(l for _, l in flat[:3]), said[0][0] if said else 1, name, why="it is not clear from the words whether the transit was seen"))
    out["history"] = told(parts, name)
    return out


def told(parts, name):
    """What is written in a note about earlier observations of the same candidate: by day."""
    out = []
    for b in (b for b in parts if b["history"]):
        for n, words in sentences_in(b):
            days = [day_of(jd(d)) for d in re.findall(r"(?<!\d)(20[12]\d[.-]?[01]\d[.-]?[0-3]\d)(?!\d)", words) if jd(d)]
            if days and re.search(r"(?i)analy[sz]ed|observed|detect", words):
                out.append(dict(day=days[0], days=days[:1], parts=[(n, words)]))
            elif out and not re.search(r"(?i)no more observations|next observation|confirm event|check field|needed|^\[?(?:P|T0)=|update to|\bdisposition", words):
                out[-1]["parts"].append((n, words))
    for t in out:
        t["outcome"], said = verdict_of(t["parts"])
        t["words"], t["line"], t["file"] = " ".join(w for _, w in t.pop("parts"))[:700], said[0][0] if said else 0, name
        m = AWAY.search(t["words"])
        t["late"] = float(m["n"])*(60 if m["unit"][0].lower() == "h" else 1)*(1 if m["way"].lower().startswith("late") else -1) if m else None
        t["depth"] = next((d[0] for d in depth_in(t["words"])), None)
    return out


def neighbour_table(text):
    """The table of AstroImageJ with one line for each star near the target, or None."""
    rows = []
    for line in text.splitlines():
        m = re.match(r"\s*T(\d+)\s+(?:(\d+)['’]\s*(\d+)[\"”]|(\d+(?:\.\d+)?))\s+(.*)$", line)
        if m:
            tail = re.search(r"(?i)(\**\s*(?:not cleared|likely cleared|cleared)[^\t]*?)\**\s*$", m[5])
            numbers = [float(x) for x in re.findall(r"(?<![\w.])-?\d+\.\d+", m[5])]
            if tail:
                rows.append(dict(star=int(m[1]), separation=int(m[2])*60.+int(m[3]) if m[2] else float(m[4]), fainter=numbers[-4] if len(numbers) >= 4 else None, state=tail[1].strip("* ").strip()))
    if not rows:
        return None
    m = re.search(r"Average Aperture Radius:\s*[\d.]+\s*\(pixels\);\s*([\d.]+)", text)
    not_ = [r for r in rows if "not" in r["state"].lower()]
    return dict(stars=len(rows), cleared=len(rows)-len(not_), not_cleared=not_, aperture_arcsec=float(m[1]) if m else None)


def times_in(body):
    """(times, True when they are JD of UTC) of a light curve of AstroImageJ or of a plain table."""
    text = body.decode("latin-1")
    lines = [l for l in text.replace("\r", "\n").split("\n") if l.strip()]
    if not lines:
        return [], False
    heads = re.split(r"[\t,]", lines[0].lstrip("#"))
    names = [h.strip().upper() for h in heads]
    columns = [names.index(n) for n in ("BJD_TDB", "BJD", "BJD_TDB_MOBS", "BJD(TDB)", "TIME", "BJDTDB", "JD_UTC") if n in names]
    for at in columns or ([None] if len(names) <= 6 else []):    # a table can hold the column and nothing in it
        if good := column_of(lines, names, at):
            return good, at is not None and names[at] == "JD_UTC"
    return [], False


def light_in(body):
    """[(time, brightness), ...] of the target in a table of AstroImageJ or a plain table with a head, and whether the times are JD of UTC."""
    lines = [l for l in body.decode("latin-1").replace("\r", "\n").split("\n") if l.strip()]
    names = [h.strip().strip('"').upper() for h in re.split(r"[\t,]", lines[0].lstrip("#"))] if lines else []
    at = next((names.index(n) for n in ("BJD_TDB", "BJD", "BJD_TDB_MOBS", "BJD(TDB)", "TIME", "BJDTDB", "JD_UTC") if n in names), None)
    flux = next((names.index(n) for n in ("REL_FLUX_T1", "REL_FLUX_T1_N", "REL_FLUX_T1_DN", "FLUX", "REL_FLUX", "RELATIVE FLUX") if n in names), None)
    if at is None or flux is None:
        return [], False
    rows = []
    for l in lines[1:]:
        cells = re.split(r"[\t,]", l)
        try:
            t, y = float(cells[at]), float(cells[flux])
        except (ValueError, IndexError):
            continue
        t += 0 if t > 2e6 else 2450000 if 5000 < t < 25000 else 2400000 if 50000 < t < 80000 else 0
        if 2450000 < t < 2480000 and y > 0 and math.isfinite(y):
            rows.append((t, y))
    return sorted(rows), names[at] == "JD_UTC"


def dip_at(rows, mid, hours, bend=1):
    """How deep is the light at this time, in parts per thousand, above a line or a curve through the night? (depth, error), or None. Slow noise widens the error: the scatter of ten-minute means over that which single points give."""
    t0, days = mid, hours/24
    rows = [(t, y) for t, y in rows if abs(t-mid) < 4*days]
    mean = sorted(y for _, y in rows)[len(rows)//2] if rows else 0
    model = lambda x: min(1., max(0., (days/2-abs(x))/(.12*days)))
    for _ in range(3):    # points far off are left out
        if len(rows) < 20:
            return None
        a = [[1., *(((t-t0)/days)**k for k in range(1, bend+1)), -model(t-t0)] for t, _ in rows]
        y = [q/mean-1 for _, q in rows]
        n = len(a[0])
        m = [[sum(r[i]*r[j] for r in a) for j in range(n)]+[sum(r[i]*v for r, v in zip(a, y))]+[float(i == n-1)] for i in range(n)]
        for i in range(n):    # Gauss with the largest pivot
            k = max(range(i, n), key=lambda k: abs(m[k][i]))
            m[i], m[k] = m[k], m[i]
            if abs(m[i][i]) < 1e-12:
                return None
            m[i] = [v/m[i][i] for v in m[i]]
            for k in range(n):
                if k != i:
                    m[k] = [u-m[k][i]*v for u, v in zip(m[k], m[i])]
        best, spread = [r[n] for r in m], m[n-1][n+1]
        left = [v-sum(p*q for p, q in zip(r, best)) for r, v in zip(a, y)]
        rms = math.sqrt(sum(v*v for v in left)/max(len(left)-n, 1))
        keep = [abs(v) < 4*rms for v in left]
        if all(keep):
            break
        rows = [r for r, k in zip(rows, keep) if k]
    bins = {}
    for (t, _), v in zip(rows, left):
        bins.setdefault(math.floor((t-t0)*144), []).append(v)
    means = [(sum(b)/len(b))*math.sqrt(len(b)) for b in bins.values() if len(b) > 2]
    red = max(1., math.sqrt(sum(v*v for v in means)/len(means))/rms) if len(means) > 4 and rms else 1.
    return 1000*best[-1], 1000*rms*red*math.sqrt(spread)


def measured(net, record, page, o, eph, again=False):
    """The dip of one night from its own table: (depth, error) in parts per thousand, or None. Of a line and a curve as the trend of the night, the one that leaves the most room for a dip."""
    if not o.get("due") or o["due"]["covered"] != "WHOLE" or not eph:
        return None
    tables = sorted((f for f in o.get("_files") or [] if f.get("fext", "").lower() in ("tbl", "csv", "dat", "txt", "xls") and re.search(r"(?i)measurement|light.?curve|photometry|bjd", f["fname"]+f["fdesc"]) and not re.search(r"(?i)neb", f["fname"])), key=lambda f: "easurement" not in f["fname"])
    for f in tables[:3]:
        r, _ = bring(net, record, FILE, "table of the photometry, only the light of the target is kept", f["fname"], again, keep=False, digest=light_in, other=" light", fid=f["fid"])
        rows, utc = r.get("digest") or ([], False)
        if len(rows) > 19:
            at = page["coordinates"]
            rows = [(from_utc(t, float(at["ra"]), float(at["dec"])) if utc else t, y) for t, y in rows]
            line, curve = (dip_at(rows, o["due"]["mid"], eph["hours"], k) for k in (1, 2))
            if line:
                return dict(line=line, most=max((x for x in (line, curve) if x), key=lambda x: x[0]+3*x[1]))
    return None


def together(some):
    """The mean depth of several nights. If they scatter more than their errors say, the error of the mean grows with it."""
    w = [1/e**2 for _, e in some]
    mean = sum(a*d for a, (d, _) in zip(w, some))/sum(w)
    wide = math.sqrt(sum(((d-mean)/e)**2 for d, e in some)/(len(some)-1)) if len(some) > 1 else 1.
    return mean, max(1., wide)/math.sqrt(sum(w))


def look_again(net, record, page, obs, ephs, contradictions, checks, again=False):
    """A sentence in a note can be read wrongly, and one night can be a bad one. So a night without a transit stands against the planet only if its own measurements bear it out, and if all nights together do not
    show the dip. LHS 3844 b: "the downward trend before the ingress time is not seen in other stars" was read as "ingress not seen"; the table of that night has the dip. TOI-5526 b: one empty night, and five
    nights together have 1.2 +- 0.2 parts per thousand, where 1.1 should be."""
    for c in contradictions:
        o = next((o for o in obs if o["id"] == c["observation"]), None)
        eph = o and ephs.get(o["candidate"])
        if not o or c["kind"] != "not seen" or not c["serious"] or not eph or not eph.get("depth"):
            continue
        said, due_ = c["sentence"], eph["depth"]
        got = measured(net, record, page, o, eph, again)
        if got is None:
            c["sentence"] = f"{said} The measurements of that night could not be read, so this rests on the words of the observer."
        else:
            deep, err = got["most"]
            shown = f"{deep:.1f} +- {err:.1f} parts per thousand, and {due_:.1f} should be there"
            if not (deep < .5*due_ and due_-deep > 3*err):
                c.update(serious=False, sentence=f"By its note, {said.rstrip('.')}. But the measurements of that night {'show the dip' if deep > .5*due_ and deep > 3*err else 'cannot tell'}: {shown}.")
                o["seen"], o["why"] = "unclear", f"the note and the measurements of that night do not say the same: {shown}"
            else:
                c["sentence"] = f"{said} The measurements of that night say so too: {shown}."
        place = lambda q: (q["day"], q["telescope"].split(" (")[0].split("-1m0")[0])    # the same night of the same place once
        nights, where = {}, place(o)
        for q in obs:
            if q["candidate"] == o["candidate"] and len(nights) < 12 and (m := got if q is o else measured(net, record, page, q, eph, again)):
                nights.setdefault(place(q), m["line"])
        if len(nights) > 2:
            mean, err = together(list(nights.values()))
            c["sentence"] += f" All {len(nights)} nights with a whole transit and a table, measured here, give {mean:.2f} +- {err:.2f} together."
            rest = [m for key, m in nights.items() if key != where]
            if len(rest) > 2 and (r_ := together(rest))[0] > 5*r_[1] and .5 < r_[0]/due_ < 2:    # three others or more show it without doubt: this one was a bad night, and it is told
                c["serious"] = False
        for k in checks:
            if k["why"] == said:
                k.update(serious=c["serious"], why=c["sentence"])


def column_of(lines, names, at):
    out = []
    for l in lines:
        cells = re.split(r"[\t,]", l) if at is not None and at < 400 and len(names) > 1 else l.replace(",", " ").split()
        try:
            x = float(cells[at or 0])
        except (ValueError, IndexError):
            continue
        out.append(x)
    good = [x for x in out if 2450000 < x < 2480000]
    if len(good) < len(out)*.9:    # the table leaves out leading digits
        good = [x+2450000 for x in out if 5000 < x < 25000] or [x+2400000 for x in out if 50000 < x < 80000]
    return sorted(good) if len(good) > 10 else []


# ---- images
def limits_in(text):
    """(curve, measured points, head, what was left out) of a table of limits, as Gemini, WIYN, Palomar, Keck and Lick write them.
    Gemini and WIYN give the limits of rings first and then a smooth curve through them, which is the one to use."""
    rows, rings, head, noisy, named = [], [], {}, 0, None
    for line in text.replace("\r", "\n").split("\n"):
        # Three tables of the years of Kepler. Palomar and ARIES name their columns, WIYN writes the rings as 0.05-0.30 and gives three limits, the last at 5 sigma.
        words = line.split()
        columns = next(([words.index(a), words.index(b)] for a, b in (("Arcsec", "d_mag"), ("Annulus-mid_arcsec", "Delta-mag")) if a in words and b in words), None)
        if columns:
            named = (*columns, len(words))
        elif named and len(words) == named[2]:
            try:
                rows.append((float(words[named[0]]), float(words[named[1]])))
            except ValueError:
                pass
            continue
        elif ring := re.fullmatch(r"\s*(\d*\.\d+)-(\d*\.\d+)\s+[\d.]+\s+[\d.]+\s+([\d.]+)\s*", line):
            rows.append(((float(ring[1])+float(ring[2]))/2, float(ring[3])))
            continue
        if "filter" not in head and (found := re.search(r"Filter\s*[:=]\s*([\w-]+)", line)):
            head["filter"] = found[1]
        m = re.match(r"\s*#?\s*([A-Za-z][\w &.\[\]/ -]*?)\s*[:=]\s*(.+?)\s*$", line)
        if m:
            head[m[1].strip().lower()] = m[2].strip()
            continue
        cells = [c for c in re.split(r"[,\s]+", line.strip()) if c]
        try:
            v = [float(c) for c in cells]
        except ValueError:
            continue
        if len(v) == 4:    # inner edge, outer edge, middle, limit
            rings.append((v[2], v[3]))
        elif len(v) == 3 and v[2] > 1:    # the scatter of the limit itself: at the edge of the field it means nothing any more
            noisy += 1
        elif len(v) in (2, 3) and (v[0], v[1]) not in rows[-1:]:
            rows.append((v[0], v[1]))
    return (rows, rings, head, noisy) if rows else (rings, [], head, noisy)


def limits_drawn(body):
    """SOAR gives its curve only as a picture. It is drawn with lines, so the numbers are in the file: the axes have ticks with labels, and the curve is a path."""
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", body, re.S):
        try:
            s = zlib.decompress(m[1]).decode("latin-1")
        except zlib.error:
            continue
        if "/M0 Do" not in s and "Tj" not in s:
            continue
        s = re.sub(r"\s+", " ", s)
        N = r"(-?\d+(?:\.\d+)?)"
        ticks = [tuple(map(float, t)) for t in re.findall(rf"{N} {N} m {N} {N} l (?:B|S)(?: [^()]{{0,130}}?)/F\d 1[2-8](?:\.\d+)? Tf [^()]{{0,40}}?\[? ?\(([\d.]+)\) ?\]? ?T[jJ] ET", s)]
        xs, ys = [(a, v) for a, b, c, d, v in ticks if a == c], [(b, v) for a, b, c, d, v in ticks if b == d]
        if len(xs) < 2 or len(ys) < 2:
            continue

        def line(points):
            (a, u), (b, v) = points[0], points[-1]
            k = (v-u)/(b-a)
            if any(abs(u+k*(p-a)-w) > .02*abs(v-u) for p, w in points):
                raise ValueError("the ticks of the picture are not evenly spaced")
            return lambda p: u+k*(p-a)
        x, y = line(xs), line(ys)
        low, high = min(a for a, _ in xs)-1, s.find("/A1 gs", s.find("/M0 Do"))
        path = []
        for piece in re.finditer(rf"(?:(?:1\.5|2(?:\.0)?) w [^mS]*?|(?<!\S)2 J 1 w 0 G ){N} {N} m ((?:{N} {N} l )+)S", s):
            path += [(float(piece[1]), float(piece[2]))]+[tuple(map(float, q)) for q in re.findall(rf"{N} {N} l", piece[3])]
        dots, at = [], None
        chain = re.search(rf"(?:q|w 0 G) ((?:1 0 0 1 {N} {N} cm /[MP]\d Do ?)+)", s)
        for dx, dy in re.findall(rf"1 0 0 1 {N} {N} cm", chain[1]) if chain else ():
            at = (float(dx), float(dy)) if at is None else (at[0]+float(dx), at[1]+float(dy))
            dots.append((round(x(at[0]), 4), round(y(at[1]), 3)))
        curve = sorted({(round(x(a), 4), round(y(b), 3)) for a, b in path})
        return curve, sorted(dots)
    return [], []


def look_at(curve):
    """What is wrong with a curve of limits, or nothing."""
    if len(curve) < 3:
        return "fewer than three points"
    seps, mags = [c[0] for c in curve], [c[1] for c in curve]
    if any(b <= a for a, b in zip(seps, seps[1:])):
        return "the separations do not rise"
    if seps[0] < 0 or seps[-1] > 60:
        return f"separations from {seps[0]} to {seps[-1]} arcsec"
    if min(mags) < -.5 or max(mags) > 16:
        return f"limits from {min(mags)} to {max(mags)} mag"
    worst = max(((abs(b-a), s) for s, a, b, d in zip(seps, mags, mags[1:], (q-p for p, q in zip(seps, seps[1:]))) if d < .12 and s > .15), default=(0, 0))
    if worst[0] > 3.5:
        return f"a jump of {worst[0]:.1f} mag at {worst[1]} arcsec"
    if mags[-1] < max(mags)-2.5:
        return f"the limit gets worse by {max(mags)-mags[-1]:.1f} mag towards the edge"
    return ""


def at(curve, x):
    """The curve at a separation, or None outside."""
    for (a, u), (b, v) in zip(curve, curve[1:]):
        if a <= x <= b:
            return u+(v-u)*(x-a)/(b-a)
    return None


def no_more_than_measured(curve, dots):
    """SOAR draws a line through its measured limits. Between two of them the line can lie above both, so at each separation the poorer of the two counts: the line, or the straight way from
    one measured limit to the next. TOI-714: 4.8 magnitudes at half an arcsecond by the line, 4.4 by the measurements."""
    dots = sorted({x: min(m for y, m in dots if y == x) for x, _ in dots if x > 0}.items())    # two at one place: the poorer
    if len(dots) < 2 or any(b[0] <= a[0] for a, b in zip(dots, dots[1:])):
        return curve
    out = []
    for x in sorted({c[0] for c in curve} | {d[0] for d in dots if curve[0][0] <= d[0] <= curve[-1][0]} | {x/100 for x in range(5, 100, 5) if curve[0][0] < x/100 < curve[-1][0]}):
        both = [v for v in (at(curve, x), at(dots, x)) if v is not None]
        out.append((round(x, 4), round(min(both), 4)))
    return out


# ---- the star and its planets
def bring(net, record, form, what, name, again=False, keep=True, digest=None, other="", **values):
    """One answer, asked for only once. (note of the request, body or None). Addresses of e-mail do not go into the record, which is public."""
    folder, book = record/"followup", record/"followup/requests.json"
    folder.mkdir(parents=True, exist_ok=True)
    known = json.loads(book.read_text()) if book.is_file() else {}
    url = prior.question(form, **values)["url"]
    old = known.get(url+other)    # `other` marks a second question about the same file
    if old and not again and not old["error"]:
        if not old["file"]:
            return old, b""
        path = record/old["file"]
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == old["sha256_here"]:
            return old, path.read_bytes()
    done, body = net.bring(prior.question(form, **values), "")
    entry = dict(what=what, url=url, at=done["at"], status=done["status"], tries=done["tries"], bytes=done.get("bytes"), sha256=done.get("sha256"), error=done["error"], file=None)
    if body is not None and digest:
        entry["digest"] = digest(body)
    if body is not None and keep:
        text = body
        if b"\0" not in body[:4000] and not name.endswith(".pdf"):
            plain, count = MAIL.subn("[e-mail address left out]", body.decode("utf-8", "surrogateescape"))
            if count:
                text, entry["addresses_left_out"] = plain.encode("utf-8", "surrogateescape"), count
        path = folder/re.sub(r"[^\w.+-]", "_", name)
        path.write_bytes(text)
        entry.update(file=str(path.relative_to(record)), sha256_here=hashlib.sha256(text).hexdigest())
        body = text
    if old and old.get("file") and entry["error"]:
        return entry, None    # a failed repetition does not wipe out what is there
    known[url+other] = entry
    book.write_text(json.dumps(dict(sorted(known.items())), indent=1, ensure_ascii=False)+"\n")
    return entry, body


def tic_of(record, given=None):
    """The number of the star in the TESS Input Catalog."""
    if given:
        return str(int(re.sub(r"\D", "", str(given))))
    for name in ("identity.json", "star.txt"):
        path = record/name
        if not path.is_file():
            continue
        text = path.read_text()
        if name.endswith("json"):
            d = json.loads(text)
            for key in ("tic", "tic_id", "TIC"):
                if re.fullmatch(r"(?:TIC\s*)?\d{4,}", str(d.get(key) or "")):
                    return re.sub(r"\D", "", str(d[key]))
        found = {str(int(x)) for x in re.findall(r"\bTIC[ -]?0*(\d{4,})", text)}
        if len(found) == 1:
            return found.pop()
    raise ValueError("the record does not say which number the star has in the TESS Input Catalog: use --tic")


def ephemerides(record, page, chosen=()):
    """{number of the candidate: its ephemeris}: from the measured planets, else from signals.json, else from ExoFOP. Each says where it is from."""
    out = {}
    for x in page["planet_parameters"]:    # the last one that is complete
        m = re.search(r"\.(\d\d)$", str(x.get("toi") or x.get("name") or ""))
        v = {k: prior.number(x.get(k)) for k in ("per", "epoch", "dur", "dep_p", "per_e", "epoch_e")}
        if m and v["per"] and v["epoch"] and v["dur"] and v["epoch"] > 2.4e6:
            out.setdefault(m[1], dict(period=v["per"], epoch=v["epoch"], hours=v["dur"], depth=v["dep_p"]/1000 if v["dep_p"] else None, period_err=v["per_e"], epoch_err=v["epoch_e"], covariance=0., source=f"ExoFOP, {x.get('puser')}, {str(x.get('pdate'))[:10]}"))
    path = record/"signals.json"
    if path.is_file():
        d = json.loads(path.read_text())
        rows = d if isinstance(d, list) else d.get("signals") or d.get("candidates") or []
        for x in rows if isinstance(rows, list) else [dict(v, name=k) for k, v in rows.items()]:
            m = re.search(r"\.(\d\d)$", str(x.get("name") or ""))
            v = {k: next((prior.number(x[a]["value"] if isinstance(x[a], dict) else x[a]) for a in names if x.get(a) is not None), None) for k, names in dict(period=("period", "period_days"), epoch=("epoch", "epoch_bjd", "t0"), hours=("duration_hours", "duration", "duration_h"), depth=("depth_ppm", "depth")).items()}
            if m and v["period"] and v["epoch"] and v["epoch"] > 2.4e6 and v["hours"]:
                err = lambda k: max((((x.get("values") or {}).get(k) or {}).get(e) or 0. for e in ("err_plus", "err_minus"))) or None
                out[m[1]] = dict(period=v["period"], epoch=v["epoch"], hours=v["hours"], depth=v["depth"]/1000 if v["depth"] else None, period_err=err("period"), epoch_err=err("epoch"), covariance=0., source="signals.json")
    for path in sorted(record.glob("planet_[0-9][0-9].json")):
        if chosen and path.name not in {Path(c).name for c in chosen}:
            continue
        v = json.loads(path.read_text()).get("values", {})
        get = lambda k, part="value": (v.get(k) or {}).get(part)
        if get("period") and get("epoch") and get("duration") and get("epoch") > 2.4e6:
            err = lambda k: max(get(k, "err_plus") or 0., get(k, "err_minus") or 0.) or None
            hours = get("duration")*(24 if get("duration", "unit") == "d" else 1/60 if get("duration", "unit") == "min" else 1)
            out[path.stem[-2:]] = dict(period=get("period"), epoch=get("epoch"), hours=hours, depth=(get("depth") or 0)/1000 or None, period_err=err("period"), epoch_err=err("epoch"), covariance=get("period_epoch_covariance") or 0., source=path.name)
    return out


def due(eph, start, end, times=()):
    """Was there a transit while the telescope looked? The one with the largest part inside, else the nearest."""
    half = eph["hours"]/48
    best = None
    first = math.floor((start-eph["epoch"])/eph["period"]-1)
    for n in range(first, first+int((end-start)/eph["period"])+4):
        mid = eph["epoch"]+n*eph["period"]
        inside = max(0., min(end, mid+half)-max(start, mid-half))
        key = (inside, -max(start-mid-half, mid-half-end))
        if best is None or key > best[0]:
            best = (key, n, mid, inside)
    _, n, mid, inside = best
    if times and len(times) > 20:    # a gap inside the transit is no coverage
        step = sorted(b-a for a, b in zip(times, times[1:]))[len(times)//2]
        gaps = [(a, b) for a, b in zip(times, times[1:]) if b-a > max(4*step, 6/1440)]
        inside -= sum(max(0., min(b, mid+half)-max(a, mid-half)) for a, b in gaps)
    err = None if None in (eph["epoch_err"], eph["period_err"]) else math.sqrt(max(0., eph["epoch_err"]**2+(n*eph["period_err"])**2+2*n*eph["covariance"]))
    share = inside/(2*half)
    slack = 1/1440
    whole = start <= mid-half+slack and end >= mid+half-slack and share > .9
    return dict(cycle=n, mid=mid, mid_err=err, begins=mid-half, ends=mid+half, covered="WHOLE" if whole else "PARTLY" if inside > slack else "NOT AT ALL", share=round(share, 3), minutes_inside=round(inside*1440, 1), before=round((mid-half-start)*1440, 1), after=round((end-mid-half)*1440, 1))


def stars_of(record, page):
    """(the star itself, its neighbours) of Gaia from the catalogues in the record, in any of the shapes a table can have there."""
    found = []

    def rows(o, name):
        if isinstance(o, list) and o and all(isinstance(r, dict) for r in o) and {"source_id", "ra", "dec"} <= {k.lower() for k in o[0]}:
            found.append((name, [{k.lower(): v for k, v in r.items()} for r in o]))
        elif isinstance(o, dict):
            heads = o.get("columns") or o.get("fields") or o.get("metadata")
            body = o.get("rows") or o.get("data")
            if isinstance(heads, list) and isinstance(body, list) and body and isinstance(body[0], list):
                rows([dict(zip([h["name"] if isinstance(h, dict) else h for h in heads], r)) for r in body], name)
            for k, v in o.items():
                rows(v, f"{name}/{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                rows(v, f"{name}/{i}")
        elif isinstance(o, str) and "source_id" in o[:4000] and "\n" in o:
            rows(list(csv.DictReader(io.StringIO(o))), name)
    if (record/"catalogues.json").is_file():
        rows(json.loads((record/"catalogues.json").read_text()), "catalogues.json")
    for path in sorted([*record.glob("gaia*neighbours*.csv"), *record.glob("catalogues/*.csv")]):
        rows(path.read_text(), str(path.relative_to(record)))
    if not found:
        return None, [], "no table of Gaia in the record"
    name, table = max(found, key=lambda f: (len(f[1]), "dr4" in f[0].lower()))
    names = re.findall(r"Gaia DR[34] (\d+)", page["basic_info"].get("star_names") or "")
    if (record/"identity.json").is_file():
        names += [str(v) for k, v in json.loads((record/"identity.json").read_text()).items() if k.startswith("gaia_") and k.endswith("source_id")]
    stars = [dict(id=str(r["source_id"]), ra=prior.number(r["ra"]), dec=prior.number(r["dec"]), pmra=prior.number(r.get("pmra")) or 0., pmdec=prior.number(r.get("pmdec")) or 0., g=prior.number(r.get("phot_g_mean_mag")), epoch=prior.number(r.get("ref_epoch")) or (2017.5 if "dr4" in name.lower() else 2016.)) for r in table]
    own = next((s for s in stars if s["id"] in names), None)
    if own is None:
        c = page["coordinates"]
        near = sorted((apart(dict(ra=float(c["ra"]), dec=float(c["dec"]), pmra=0., pmdec=0., epoch=2016.), s, 2016.), s["id"]) for s in stars)
        own = next((s for s in stars if near and near[0][0] < 2 and s["id"] == near[0][1]), None)
    if own is None or len(stars) < 2 and "neigh" not in name.lower():
        return own, [], f"{name} does not hold the star with its neighbours"
    return own, [s for s in stars if s["id"] != own["id"] and s["ra"] is not None], name


def apart(a, b, year):
    """Arcseconds between two stars in a year."""
    def place(s):
        t = year-s["epoch"]
        return (s["ra"]+s["pmra"]*t/3.6e6/math.cos(math.radians(s["dec"]))) % 360, s["dec"]+s["pmdec"]*t/3.6e6
    (x, y), (u, v) = place(a), place(b)
    return math.hypot(((x-u+180) % 360-180)*math.cos(math.radians(a["dec"])), y-v)*3600


# ---- one observation
def noise_of(f, row, d):
    """How well the depth is known if the noise were white: from the scatter that the observer states. None when it is not stated or not for how long."""
    s = f.get("scatter")
    if not s or not d:
        return None
    bin_ = s.get("per_minutes")
    if not bin_:
        count, length = (f.get("images") or {}).get("value") or prior.number(row.get("tsnum")), (f.get("length") or {}).get("value") or prior.number(row.get("tsdur"))
        if not count or not length or count < 10 or length < 20:
            return None
        bin_ = length/count
    outside = max(0., d["before"])+max(0., d["after"])
    if d["minutes_inside"] < bin_ or outside < bin_:
        return None
    return s["value"]*math.sqrt(bin_/d["minutes_inside"]+bin_/outside)


def words_for(x, digits=0):
    return f"{abs(x):.{digits}f} minute{'' if round(abs(x), digits) == 1 else 's'} {'late' if x > 0 else 'early'}" if round(abs(x), digits) else "on time"


def tel(row):
    return re.sub(r"\s*\((.*?)\)$", r" (\1)", row.get("tstel") or "an unnamed telescope")


def judge(o, eph):
    """Holds one observation against an ephemeris. Fills in due, late_now, seen and what does not fit."""
    f, row, bad = o["fields"], o["archive"], []
    depth, when = f.get("measured_depth"), o["day"]
    place = f"{tel(row)} on {when}"
    name = o["candidate_name"]

    def misfit(kind, sentence, numbers=(), serious=False, demand=True, days=()):
        bad.append(dict(id=f"{o['id']}_{kind.replace(' ', '_')}", kind=kind, observation=o["id"], serious=serious, demand=demand, must=dict(days=list(days or [when]), numbers=list(numbers)), sentence=sentence))
    out = dict(due=None, late_now=None, seen="unclear", why="")
    said = o["outcome"]
    if eph and o["start"] and o["end"]:
        d = out["due"] = due(eph, o["start"], o["end"], o.get("_times") or ())
        f_err = noise_of(f, row, d)
        wide = None if d["mid_err"] is None else 3*d["mid_err"]*1440
        gap = max(o["start"]-d["ends"], d["begins"]-o["end"])*1440
        sure = wide is not None and gap > wide
        blur = "the uncertainty of the ephemeris is not given" if wide is None else f"the ephemeris is uncertain by {d['mid_err']*1440:.0f} minutes"
        out["depth_err_white"] = round(f_err, 4) if f_err else None
        safe = wide is not None and d["before"] >= wide and d["after"] >= wide
        if f.get("measured_mid") and o["start"]-.1 < f["measured_mid"]["value"] < o["end"]+.1 and said not in ("none", "silent", "too poor"):
            x = f["measured_mid"]["value"]
            n = round((x-eph["epoch"])/eph["period"])
            now = (x-eph["epoch"]-n*eph["period"])*1440
            own = f_err/depth["value"]*math.sqrt(eph["hours"]*60*eph["hours"]*6/2) if f_err and depth and depth["value"] else None    # Carter and others (2008), with an ingress of a tenth of the transit
            err = math.hypot((wide or 0.)/3, own or 0., f["measured_mid"].get("step", 0.)*1440)
            out["late_now"] = dict(minutes=round(now, 1), err=round(err, 1), complete=own is not None and wide is not None, how="the observer's mid-time against "+eph["source"])
        elif "late" in f and "predicted_mid" in f and o["start"]-.1 < f["predicted_mid"]["value"]+f["late"]["value"]/1440 < o["end"]+.1 and said not in ("none", "silent", "too poor"):
            x = f["predicted_mid"]["value"]+f["late"]["value"]/1440
            n = round((x-eph["epoch"])/eph["period"])
            out["late_now"] = dict(minutes=round((x-eph["epoch"]-n*eph["period"])*1440, 1), err=round(math.hypot((wide or 0.)/3, f["late"]["half"]), 1), complete=False, how="the observer's prediction and how late he saw it, against "+eph["source"])
        l = out["late_now"]
        off = l and wide is not None and abs(l["minutes"]) > max(LATE_ENOUGH, 3*l["err"])
        if said in ("seen", "possible") and d["covered"] == "NOT AT ALL" and sure:
            misfit("seen when none was due", f"{place} reports a transit of {name}, but by the ephemeris of today none was due: the nearest one had its middle at {clock(d['mid'])} UT and the telescope looked from {clock(o['start'])} to {clock(o['end'])}.")
        elif off:
            misfit("time", f"The transit of {name} that {place} {'reports' if said == 'seen' else 'possibly saw'} is {words_for(l['minutes'])} against the ephemeris of today.", [f"{abs(l['minutes']):.0f}"])
        if depth and eph["depth"] and said in ("seen", "possible", "mixed"):
            bands = depth.get("bands")
            ratio, half = depth["value"]/eph["depth"], depth.get("half") or 0.
            err = math.hypot(f_err or 0., half)
            by = abs(depth["value"]-eph["depth"])
            strange = abs(ratio-1) > .25 and by > 3*err if f_err else abs(ratio-1) > .4 and by > max(half*1.001, .3)    # without a stated scatter, some tenths of a part per thousand are what a small telescope does
            out["depth_ratio"] = round(ratio, 3)
            sigma = f" ({abs(depth['value']-eph['depth'])/err:.0f} times the error that follows from the stated scatter, in which slow drifts are not counted)" if f_err else " (no usable scatter is stated)"
            if strange:
                misfit("depth", f"{place} gives a depth of {depth['value']:g} parts per thousand for {name}, {ratio:.1f} times the {eph['depth']:.2f} in TESS{sigma}.", [f"{depth['value']:g}"], serious=bool(f_err) and said == "seen" and not off and d["covered"] != "NOT AT ALL" and abs(depth["value"]-eph["depth"]) > 5*err and not 1/3 < ratio < 3)
            if bands and max(bands.values()) > 1.5*min(bands.values()):
                misfit("colour", f"{place} gives depths for {name} that change with the filter: "+", ".join(f"{v:g} in {k}" for k, v in bands.items())+" parts per thousand.", [f"{v:g}" for v in bands.values()])
        length = f.get("measured_duration")
        if length and said in ("seen", "possible") and not .7 < length["value"]/(eph["hours"]*60) < 1.4:
            misfit("duration", f"{place} gives a duration of {length['value']:g} minutes for {name}; in TESS it is {eph['hours']*60:.0f} minutes.", [f"{length['value']:g}"])
        if said == "none":
            if d["covered"] == "WHOLE" and safe:
                good = f_err and eph["depth"] and eph["depth"] > 5*f_err
                out["seen"], out["why"] = "not seen", "the whole transit was covered and the observer saw none"
                tell = f"with the stated scatter it would have been seen at {eph['depth']/f_err:.0f} times the error" if good else f"but with the stated scatter it would have stood out only at {eph['depth']/f_err:.1f} times the error" if f_err and eph["depth"] else "no usable scatter is stated, so nobody can say whether it could have been seen"
                misfit("not seen", f"{place} covered a whole transit of {name} and saw none; {tell}.", serious=bool(good))
            elif d["covered"] == "WHOLE":
                out["why"] = f"{blur}, so the transit may have lain outside"
            elif d["covered"] == "NOT AT ALL" and not sure:
                out["why"] = f"{blur}, so nobody knows whether a transit was due"
            else:
                out["seen"] = "not covered"
                part = d["share"]
                if part < .02 and d["covered"] == "NOT AT ALL":
                    out["why"] = f"no transit was due: the observation {'began' if o['start'] > d['ends'] else 'ended'} {gap:.0f} minutes {'after one had ended' if o['start'] > d['ends'] else 'before one began'}"
                elif part < .3 and o["end"] < d["mid"]:
                    out["why"] = f"the observation ended when the transit began: {d['minutes_inside']:.0f} of its {eph['hours']*60:.0f} minutes were covered"
                elif part < .3 and o["start"] > d["mid"]:
                    out["why"] = f"the observation began when the transit ended: {d['minutes_inside']:.0f} of its {eph['hours']*60:.0f} minutes were covered"
                else:
                    out["why"] = f"only {part:.0%} of the transit was covered"
        elif said == "seen":
            if d["covered"] == "NOT AT ALL" and not sure:
                out["why"] = f"the observer saw a transit, but {blur}: it cannot be told whether it is this one"
            elif d["covered"] == "NOT AT ALL" or off:
                out["why"] = "the observer saw a transit, but not at the time of the ephemeris of today"
            else:
                out["seen"], out["why"] = "on target", "the observer saw it and it was due"+("" if l else "; a mid-time is not stated")
                if out.get("depth_ratio") and not .2 < out["depth_ratio"] < 5:    # that is another star's eclipse, in whatever words it is told
                    out["seen"], out["why"] = "unclear", f"the dip is {out['depth_ratio']:.2g} times as deep as from space, so it is hardly that of this star"
        elif said == "possible":
            out["why"] = "the observer calls it possible, not certain"
        elif d["covered"] == "NOT AT ALL" and sure:
            out["seen"], out["why"] = "not covered", "no transit was due"
        elif said == "too poor":
            out["why"] = "the observer calls the data too poor to tell"
        else:
            out["why"] = "the words do not say clearly whether it was seen" if o["notes"] or o["told"] else "nobody wrote down a result"
    else:
        out["why"] = "it is not known when the telescope looked" if eph else "no ephemeris for this candidate"
        if said in ("seen", "possible") and eph:
            out["why"] += f"; the observer {'saw it' if said == 'seen' else 'calls it possible'}"
    if o["state_told"] == "none" and said in ("seen", "possible") or said == "none" and o["state_told"] in ("seen", "possible"):
        t = next(t for t in o["told"] if t["outcome"] == o["state_told"])
        misfit("accounts differ", f"Two accounts of {place} disagree on {name}: the observer's note says {'that no transit was seen' if said == 'none' else 'that it was seen' if said == 'seen' else 'that it was possibly seen'}, a later note says \"{short(t['words'], 230)}\".")
        if out["seen"] in ("on target", "not seen"):
            out["seen"], out["why"] = "unclear", "two accounts of it disagree"
    elif said == "seen" and o["state_told"] in ("possible", "mixed") and out["seen"] == "on target":
        out["seen"], out["why"] = "unclear", "the observer says it was seen, a later note calls it only possible"
    twin = o.get("_twin")
    if twin and o["same_night_as"] == twin["id"] and {said, twin["outcome"]} in ({"seen", "none"}, {"possible", "none"}):
        misfit("reductions differ", f"The same night of {place} was analysed twice for {name}: once the transit was {'not seen' if said == 'none' else 'seen' if said == 'seen' else 'possibly seen'}, once {'not seen' if twin['outcome'] == 'none' else 'seen' if twin['outcome'] == 'seen' else 'possibly seen'}.")

    if twin and out["seen"] in ("on target", "not seen") and {said, twin["outcome"]} in ({"seen", "none"}, {"possible", "none"}):
        out["seen"], out["why"] = "unclear", "two analyses of the same night disagree"
    for x in [*(o.get("said") or []), *(o.get("told") or [])]:
        m = ELSEWHERE.search(x["words"])
        if m and not re.search(r"(?i)\b(?:no|not|without|rules? out|cleared)\b[^.;]{0,40}$", x["words"][:m.start()]):
            away = re.search(r"([\d.]+)\s*(?:\"|''|\u2033|arcsec)", m["rest"])
            out["seen"], out["why"] = "on a neighbour", "the observer saw the event on another star"+(f", {away[1]} arcsec away" if away else "")
            misfit("neighbour", f"{place} saw {m['deep']+' parts per thousand of the light' if m['deep'] else 'light'} of another star{f' {away[1]} arcseconds away' if away else ''} go out in a night of {name}.", [m["deep"]] if m["deep"] else [], serious=True)
            bad[-1].update(star=re.search(r"\bT\d+", m[0])[0], note=x.get("file"), **(dict(away=float(away[1])) if away else {}))
            break
    if out["seen"] != "on a neighbour" and (found := next(((m, x) for x in [*(o.get("said") or []), *(o.get("told") or []), *(v for v in o["fields"].values() if v.get("words"))] if (m := BLAMED.search(x["words"]))), None)):
        m, x = found
        misfit("neighbour", f"The observer of {place} takes a star {m['away']} arcseconds away for the source of the dip that TESS sees at {name}.", serious=True)
        bad[-1].update(away=float(m["away"]), star=re.search(r"\bT\d+", m[0])[0], note=x.get("file"))
    if said == "silent" and o.get("archive_note"):
        out["why"] += f"; the archive has only the words \"{short(o['archive_note'], 160)}\""
    # what does not depend on the ephemeris
    if o["start"] and o["day_archive"]:
        seen_days = {day_of(o["start"]), day_of(o["end"] or o["start"])}
        if o["day_archive"] not in seen_days and not o["many_days"]:
            by = round(jd(o["day_archive"])-jd(min(seen_days, key=lambda d: abs(jd(d)-jd(o["day_archive"])))))
            misfit("date", f"The archive gives {o['day_archive']} for the observation of {name} with {tel(row)}, but the telescope looked from {clock(o['start'])} to {clock(o['end'])} UT: the archive is {abs(by)} day{'s' if abs(by) != 1 else ''} too {'early' if by < 0 else 'late'}.", days=[when])
    elif o["day_archive"] and o["days_said"] and o["day_archive"] not in o["days_said"] and not o["many_days"]:
        misfit("date", f"The archive gives {o['day_archive']} for the observation of {name} with {tel(row)}, the observer's files {' and '.join(o['days_said'])}.", days=o["days_said"])
    # What is late in a note is not always the middle: "26 min early" stood beside the egress of TOI-1692.01, whose times say the same, and was held against its middle, 33 minutes early. So each is held against its own times
    apart_ = {k: (f[f"measured_{k}"]["value"]-f[f"predicted_{k}"]["value"])*1440 for k in ("mid", "ingress", "egress") if f.get(f"measured_{k}") and f.get(f"predicted_{k}")}
    slip = lambda by: abs(by-f["late"]["value"]) > max(5., .2*abs(by), 1.5*f["late"]["half"])
    by = apart_.get(f["late"].get("of", "mid")) if "late" in f else None
    if by is not None:
        if slip(by) and not any(k != "mid" and not slip(x) for k, x in apart_.items()):
            far = abs(by) > 600
            what_ = f"{f['late']['of']} of the transit" if f["late"].get("of") else "transit"
            misfit("note against itself", f"The note on {place} gives a predicted and a measured time {abs(by)/1440:.0f} days apart, and calls the {what_} of {name} {words_for(f['late']['value'])}: one of the times is a slip." if far else f"The note on {place} calls the {what_} of {name} {words_for(f['late']['value'])}, but its own times make it {words_for(by)}.", demand=not far and abs(by-f["late"]["value"]) > 15)
    if f.get("none_cleared") and not f.get("field_cleared") and not (f.get("cleared") or {}).get("value"):
        misfit("no neighbour cleared", f"The observer of {place} says that no neighbour of {name} was cleared.")
    if f.get("uncontaminated") and any(s["bright_enough"] for s in o["neighbours"] or ()):
        s = next(s for s in o["neighbours"] if s["bright_enough"])
        misfit("aperture", f"The aperture of {place} is called uncontaminated, but Gaia has a star {s['separation']:.1f} arcsec away in it, bright enough to make the transit of {name}.", [f"{s['separation']:.1f}"])
    if o["named_candidate"] and o["named_candidate"] != o["candidate"]:
        misfit("other candidate", f"The observation {place} is listed for {name}, but the observer's note is about candidate .{o['named_candidate']}.", demand=False)
    out["misfits"] = bad
    return out


def short(words, most):
    words = " ".join(words.split())
    return words if len(words) <= most else words[:most].rsplit(" ", 1)[0]+" ..."


def strays(page, groups, tags):
    """Observers sometimes upload the files under another tag than the row, or without any row. {row: tags of its files}; a tag that belongs to no row
    becomes an observation of its own, so that a note is never lost."""
    loose, out = {}, {}
    for f in page["files"]:
        if f.get("ftype") == "Light_Curve" and f.get("ftag") not in tags:
            loose.setdefault(f["ftag"], []).append(f)
    have = {f.get("ftag") for f in page["files"]}
    for tag, files in sorted(loose.items()):
        first = next((f for f in files if re.search(r"(?i)note", f["fname"])), files[0])
        m, c = re.search(r"(?<!\d)(20[12]\d[01]\d[0-3]\d)(?!\d)_?([^_]*)_?([^_.]*)", first["fname"]), re.search(r"\.(\d\d)$", first.get("fplname") or "")
        if not m or not jd(m[1]):
            continue
        fits = [k for k in groups if k[0] not in have and jd(k[2]) and abs(jd(k[2])-jd(m[1])) <= 1 and (not c or k[1] == c[1]) and groups[k][0].get("tsuser") == first.get("fuser")]
        if fits:
            out.setdefault(fits[0], []).append(tag)
        else:
            key = (tag, c[1] if c else "", day_of(jd(m[1])))
            groups[key] = [dict(tstag=tag, tsplname=first.get("fplname"), tstoi=first.get("ftoi"), tstel=m[2] if re.match(r"\w", m[2]) else None, tsfilt=m[3], tsdate=key[2], tsuser=first.get("fuser"), tsnotes="only files, no row in the list of observations")]
            tags[tag] = [key]
    return out


SEPARATE = re.compile(r"(?<!\d)([0-3]\d)(?:\s*\([^)]*\))?/([01]\d)(?:\s*\([^)]*\))?/((?:20)?\d\d)(?!\d)")


def observations(record, page, ephs, net, again, checks):
    """All rows of the archive about transits from the ground, one entry for each night and candidate, with all files that belong to it."""
    groups = {}
    for i, row in enumerate(page["time_series"]):
        m = re.search(r"\.(\d\d)$", row.get("tsplname") or row.get("tstoi") or "")
        key = (row.get("tstag") or f"row {i}", m[1] if m else "", (row.get("tsdate") or "").strip()[:10])
        groups.setdefault(key, []).append(row)
    tags = {}
    for key in groups:
        tags.setdefault(key[0], []).append(key)
    adopted = strays(page, groups, tags)
    out = []
    for key in sorted(groups, key=lambda k: (k[2], k[1], k[0])):
        rows, (tag, cand, day) = groups[key], key
        files = [f for f in page["files"] if f.get("ftag") in (tag, *adopted.get(key, ()))]
        if len(tags[tag]) > 1:    # one tag for several nights
            def fits(f):
                m = re.search(r"(?<!\d)(20[12]\d[01]\d[0-3]\d)(?!\d)", f["fname"])
                c = re.search(r"\.(\d\d)$", f.get("fplname") or "")
                return (not m or not jd(day) or abs(jd(m[1])-jd(day)) <= 1) and (not c or not cand or c[1] == cand)
            files = [f for f in files if fits(f)]
        row = dict(rows[0], tsfilt=", ".join(dict.fromkeys(r.get("tsfilt") or "" for r in rows)))
        named = {}
        for f in files:
            for d in re.findall(r"(?<!\d)(20[12]\d[01]\d[0-3]\d)(?!\d)", f["fname"]):
                if jd(d):
                    named[day_of(jd(d))] = named.get(day_of(jd(d)), 0)+1
        days_file = sorted(d for d, n in named.items() if n > len(files)/3)
        o = dict(id="", candidate=cand, candidate_name=(row.get("tstoi") or row.get("tsplname") or "a candidate without a name").replace("TOI ", "TOI-"), telescope=tel(row), camera=row.get("tscam"), filter=row["tsfilt"], day_archive=day or None, day=day, days_said=[], notes=[], fields={}, outcome="silent", said=[], told=[], state_told=None, to_read=[], neighbours_said=[], neighbour_tables=[], archive=row, archive_note=row.get("tsnotes") or None, start=None, end=None, files_failed=[], _files=files)
        near = [jd(d) for d in [day, *days_file] if jd(d)]
        good = lambda f, *ext: f.get("fext", "").lower() in ext
        notes = [f for f in files if good(f, "txt", "md", "text") and "_readme" not in f["fname"].lower() and not re.search(r"(?i)neb[ _-]?(?:check|table)|table", f["fname"]+f["fdesc"]) and re.search(r"(?i)note|result|report|readme|summary|analysis|observ", f["fname"]+" "+f["fdesc"])]
        tables = [f for f in files if good(f, "txt") and f not in notes and re.search(r"(?i)neb", f["fname"]+f["fdesc"])]
        light = [f for f in files if good(f, "dat", "csv", "txt") and f not in notes and f not in tables and re.search(r"(?i)bjd|flux|subset|joint|photometry|light.?curve", f["fname"]+f["fdesc"])]
        big = [f for f in files if good(f, "tbl", "xls", "txt") and f not in notes and f not in tables and f not in light and re.search(r"(?i)measurement", f["fname"]+f["fdesc"])]
        times = []
        for f in light[:3]:
            r, body = bring(net, record, FILE, "light curve", f"{f['fid']}_{f['fname']}", again, fid=f["fid"])
            if body is None:
                o["files_failed"].append(f"{f['fname']}: {r['error']}")
            elif (t := times_in(body))[0]:
                times.append((r["file"], *t))
        if not times:
            for f in big[:1]:    # five megabytes for two numbers: only the times are kept
                r, body = bring(net, record, FILE, "table of the photometry, only its times are kept", f["fname"], again, keep=False, digest=lambda b: times_in(b), fid=f["fid"])
                if body is None:
                    o["files_failed"].append(f"{f['fname']}: {r['error']}")
                elif (r.get("digest") or [None])[0]:
                    times.append((f["fname"], *r["digest"]))
        near += [math.floor(t-.5)+.5 for _, some, _ in times for t in (some[0], some[-1])]
        readings = []
        for f in notes:
            r, body = bring(net, record, FILE, "note of an observer", f"{f['fid']}_{f['fname']}", again, fid=f["fid"])
            if body is None:
                o["files_failed"].append(f"{f['fname']}: {r['error']}")
                continue
            text = body.decode("utf-8", "replace") if "�" not in body.decode("utf-8", "replace") else body.decode("cp1252", "replace")
            readings.append(read_note(text, r["file"], near))
        for f in tables[:4]:
            r, body = bring(net, record, FILE, "table of the neighbours", f"{f['fid']}_{f['fname']}", again, fid=f["fid"])
            if body is None:
                o["files_failed"].append(f"{f['fname']}: {r['error']}")
            elif t := neighbour_table(body.decode("latin-1")):
                o["neighbour_tables"].append(dict(t, file=r["file"]))
        readings.sort(key=lambda r: ("silent", "too poor", "mixed", "possible", "none", "seen").index(r["outcome"]), reverse=True)
        for r in readings:
            o["notes"].append(r["file"])
            o["said"] += r["said"]
            o["to_read"] += r["to_read"]
            o["neighbours_said"] += r["neighbours_said"]
            for k, v in r["fields"].items():
                o["fields"].setdefault(k, dict(v, file=r["file"]))
        states = {r["outcome"] for r in readings}-{"silent"}
        o["outcome"] = states.pop() if len(states) == 1 else "mixed" if "none" in states or "mixed" in states else "possible" if states else "silent"
        o["_history"] = [t for r in readings for t in r["history"]]
        o["days_said"] = sorted({d for r in readings for d in r["days"]} | set(days_file))
        o["named_candidate"] = next((r["candidate"] for r in readings if r["candidate"]), None)
        if not o["candidate"]:
            said_ = [m[1] for f in files for m in [re.search(r"\.(\d\d)$", f.get("fplname") or "") or re.search(r"TIC\d+[-.](\d\d)_", f["fname"])] if m]
            o["candidate"] = o["named_candidate"] or (max(set(said_), key=said_.count) if said_ else "")
        # one row can stand for several nights
        many = [f"20{y[-2:]}-{m}-{d}" for d, m, y in SEPARATE.findall(row.get("tsnotes") or "")]
        o["many_days"] = [d for d in dict.fromkeys(many) if jd(d)] if day in many else []
        # when: the light curve knows best, then the words of the note
        if times:
            best = max(times, key=lambda t: (not t[2], len(t[1])))
            c = page["coordinates"]
            o["_times"] = [round(from_utc(t, float(c["ra"]), float(c["dec"])), 6) for t in best[1]] if best[2] else best[1]
            o["start"], o["end"], o["times_from"] = o["_times"][0], o["_times"][-1], best[0]
        else:
            o["start"], o["end"], o["times_from"] = spoken_times(o["fields"], prior.number(row.get("tsdur")), (ephs.get(o["candidate"]) or {}).get("hours"))
        if o["start"] and o["end"] and not 0 < o["end"]-o["start"] < 1.2:
            checks.append(dict(what=f"{o['telescope']} on {day}: times of the observation", state="DIFFERS", why=f"from {o['start']:.4f} to {o['end']:.4f} is no single night", serious=False))
            o["start"] = o["end"] = None
        if o["start"]:
            told_day = [d for d in o["days_said"] if d in (day_of(o["start"]), day_of(o["end"] or o["start"]))]
            o["day"] = told_day[0] if told_day else day if day in (day_of(o["start"]), day_of(o["end"] or o["start"])) else day_of(((o["end"] or o["start"])+o["start"])/2)
        elif o["days_said"] and day not in o["days_said"]:
            o["day"] = o["days_said"][0]
        scale, px = prior.number(row.get("tspix")), prior.number(row.get("tspar"))
        r = o["fields"].get("aperture_arcsec")
        o["aperture_arcsec"] = r["value"] if r else round(px*scale, 2) if px and scale and px > 3 else None
        o["aperture_from"] = r["file"] if r else "pixels times scale of the archive" if o["aperture_arcsec"] else None
        if r and px and scale and px > 3 and not any(abs(px*scale/x-1) < .15 for x in r["all"]):
            checks.append(dict(what=f"{o['telescope']} on {o['day']}: aperture", state="DIFFERS", why=f"the note says {r['value']:g} arcsec, the archive {px:g} pixels of {scale:g} arcsec, {px*scale:.1f} arcsec", serious=False))
        out.append(o)
    names = {x["candidate"]: x["candidate_name"] for x in out if "without a name" not in x["candidate_name"]}
    for o in out:
        if "without a name" in o["candidate_name"] and o["candidate"] in names:
            o["candidate_name"] = names[o["candidate"]]
    count = {}
    for o in sorted(out, key=lambda o: (o["day"], o["candidate"])):
        base = f"ground_{(o['day'] or 'undated').replace('-', '')}_{o['candidate'] or 'xx'}"
        count[base] = count.get(base, 0)+1
        o["id"] = base+("" if count[base] == 1 else "abcdefgh"[min(count[base], 8)-1])
    for i, o in enumerate(out):    # one night that two people analysed is one night
        twin = next((p for p in out[:i] if p["candidate"] == o["candidate"] and o["start"] and p["start"] and abs(o["start"]-p["start"]) < .02 and re.sub(r"[^A-Z]", "", o["telescope"].upper())[:6] == re.sub(r"[^A-Z]", "", p["telescope"].upper())[:6]), None)
        o["same_night_as"] = (twin.get("same_night_as") or twin["id"]) if twin else None
    only = {}
    for o in out:    # what later notes say about this night
        for t in o.pop("_history"):
            mine = [p for p in out if p["candidate"] == o["candidate"] and any(d == p["day"] or jd(p["day"]) and abs(jd(d)-jd(p["day"])) <= 1 for d in t["days"])]
            if o in mine:
                continue
            for p in mine:
                if all(short(x["words"], 80) != short(t["words"], 80) or x["outcome"] != t["outcome"] for x in p["told"]):
                    p["told"].append({k: v for k, v in t.items() if k != "days"})
            if not mine:
                old = only.setdefault((t["day"], o["candidate"]), dict({k: v for k, v in t.items() if k != "days"}, candidate=o["candidate"], candidate_name=o["candidate_name"]))
                if len(t["words"]) > len(old["words"]) and t["outcome"] != "silent":
                    old.update({k: v for k, v in t.items() if k != "days"})
    for o in out:
        o["told"].sort(key=lambda t: (t["file"], t["line"], t["words"]))
        states = [t["outcome"] for t in o["told"] if t["outcome"] != "silent"]
        o["state_told"] = max(set(states), key=lambda s: (states.count(s), s)) if states else None
        if o["outcome"] == "silent" and o["state_told"]:
            t = next(t for t in o["told"] if t["outcome"] == o["state_told"])
            o["outcome"], o["said"] = o["state_told"] if o["state_told"] != "seen" else "seen", [dict(words=t["words"], file=t["file"], line=t["line"])]
            for k, v, u in (("late", t["late"], "min"), ("measured_depth", t["depth"], "ppt")):
                if v is not None and k not in o["fields"] and o["state_told"] != "none":
                    o["fields"][k] = dict(value=v, words=t["words"][:300], line=t["line"], file=t["file"], unit=u, half=.5 if k == "late" else .05)
            o["to_read"] = [q for q in o["to_read"] if "not clear from the words" not in q["why"]]
    return out, [only[k] for k in sorted(only)]


def spoken_times(f, length=None, hours=None):
    """(start, end, from where) out of what a note says about the coverage. It is given against ingress and egress of its own prediction."""
    c = f.get("coverage")
    if not c:
        return None, None, None
    a, b = c["value"]
    if c["relative_to"] == "times":
        return a, b, c["file"]
    mid = f.get("predicted_mid")
    if not mid:
        return None, None, None
    if c["relative_to"] == "centre":
        return mid["value"]-a/1440, mid["value"]+b/1440, c["file"]
    length = f["length"]["value"] if "length" in f else length
    half = f["predicted_duration"]["value"]/2880 if "predicted_duration" in f else None
    if half is None and length and a and b and 20 < a+b-length < 900:    # what both counts share is the transit
        half = (a+b-length)/2880
    if half is None and hours:
        half = hours/48
    ingress = f["predicted_ingress"]["value"] if "predicted_ingress" in f else mid["value"]-half if half else None
    egress = f["predicted_egress"]["value"] if "predicted_egress" in f else mid["value"]+half if half else None
    start = egress-a/1440 if a is not None and egress else None
    end = ingress+b/1440 if b is not None and ingress else None
    if start and not end and length:
        end = start+length/1440
    if end and not start and length:
        start = end-length/1440
    return (start, end, c["file"]) if start and end else (None, None, None)


# ---- images and spectra
def band(text):
    """562: 562 (44) nm -> 562; Kcont -> kcont; I: 879 (289) nm -> i."""
    m = re.match(r"\s*([A-Za-z]+\w*|\d+)", str(text or ""))
    return m[1].lower().removesuffix("nm") if m else ""


FOUND = re.compile(r"(?i)\bcomp\.\s*(?=\d)|\bseparation\s*=|\b(?:companions?|secondary|secondaries|binary|double|close pair|second (?:star|source))\b")
NONE_THERE = re.compile(r"(?i)\bno\b(?:[^.;]|[.](?=\d)){0,50}\b(?:companions?|secondar\w+|sources?|stars?)|\bnot\b(?:[^.;]|[.](?=\d)){0,30}\bdetect|\bsingle\b")


CAMERAS = {"robo-ao": ("r'", "i'", "z'", "LP600")}    # the filters under which ExoFOP lists this camera, in the rows of 14 images of other stars


def light(text):
    """The kind of light that a filter lets through, one letter for all that are about the same: Kp, Ks, Kcont and Br-gamma are K. None if the text says nothing."""
    import fpp    # it holds the list, and the odds have to read a filter as it is read here
    return fpp.band(html.unescape(str(text or "")).replace("_", "-"))


def same_maker(t, row):
    """Was the table made at the telescope of this image? By its own words: "Keck NIRC2-AO" is "KeckII (10 m)", and "GemN-8m" is "GeminiN (8 m)", so the first three letters have to do."""
    begin = lambda text: {w[:3].lower() for w in re.findall(r"[A-Za-z]{3,}", html.unescape(text)) if w.lower() not in ("speckle", "telescope")}
    return t["tag"] == row.get("itag") or bool(begin(f"{t['telescope'] or ''} {t['instrument'] or ''} {t['said']}") & begin(f"{row.get('itel') or ''} {row.get('iinst') or ''}"))


def one_night(a, b):
    return bool(jd(a) and jd(b)) and abs(jd(a)-jd(b)) <= 1


def owners(rows, tables):
    """{number of an image: its table}. First the tables with the night and the filter of the image, or its tag and no filter. Then those whose filter is only written in another way: K for K_short, 692 for DSSI-692.
    TOI-4411, TOI-4579, TOI-4628, TOI-5137, TOI-6004 and TOI-7513 had curves that nothing used, for that alone."""
    out, free = {}, list(tables)
    for fits in (lambda t, row: t["band"] == band(row.get("ifilt")) or t["tag"] == row.get("itag") and not t["band"], lambda t, row: t["light"] and t["light"] == light(row.get("ifilt")) and same_maker(t, row)):
        for k, row in enumerate(rows):
            t = next((t for t in free if k not in out and one_night(t["day"], row.get("idate")) and fits(t, row)), None)
            if t:
                out[k] = t
                free.remove(t)
    return out, free


def from_the_file(record, page, net, again, t, checks):
    """The image behind a curve that no row of the archive speaks of: an image exists if its curve exists. TIC 230091879 has two files of Robo-AO on ExoFOP and an empty table of images, and its odds failed for want of a sharp image.
    None, with the reason, if it is not known whether that image shows a companion: then the odds may not take the star for single."""
    day, said, tried = t["day"] if t["day"] != t["put_there"] else "", None, None    # a name can hold the day on which the file was put there, which is no night
    for f in page["files"]:
        if f["ftag"] == t["tag"] and f["fext"].lower() == "pdf" and re.search(r"(?i)summary", f["fname"]+f["fdesc"]):
            r, body = bring(net, record, FILE, "summary of an image", f"{f['fid']}_{f['fname']}", again, fid=f["fid"])
            try:
                if body is None:
                    raise ValueError(f"the archive gave no summary beside it: {r['error']}")
                import drawn as picture
                day, star, nobody = picture.summary(body)
                if star not in re.findall(r"\d+", page["basic_info"].get("star_names") or ""):
                    raise ValueError(f"the summary beside it is for Gaia DR2 {star}, and the star has no such number")
                if not nobody:
                    raise ValueError("the summary beside it does not say \"No companions detected\"")
                said = f"No companions detected ({r['file']})"
            except (ValueError, KeyError, IndexError) as exc:
                tried = str(exc) if isinstance(exc, ValueError) else "the summary beside it cannot be read"
    if tried:
        checks.append(dict(what=f"limits {t['name']}", state="NOT DONE", why=f"the curve is in {t['file']} and cannot be used: {tried}", serious=False))
        return None
    maker = str(t["telescope"] or re.split(r"(?i)\s+(?:[a-z]+-band|sensitivity|speckle|contrast|AO|background|limit)\b", t["said"])[0]).strip()
    filters = next((v for k, v in CAMERAS.items() if k in t["said"].lower()), None)
    o = dict(id=f"image_{(day or 'unknown').replace('-', '')}_{re.sub(r'[^a-z0-9]', '', (t['instrument'] or maker).lower())}_{band(t['filter'])}".rstrip("_"), telescope=maker, instrument=t["instrument"], filter=t["filter"] or None, kind=None, day=day or None, stated_limit=None, note=None,
             contrast_curve=None, contrast_from=None, companion=None, companion_said=said, why="")
    if not t["light"]:
        o["filter_may_be"] = list(filters or ())
    checks.append(dict(what=f"image {t['name']}", state="OK", why="the archive has its curve and no row for it in the list of images, so telescope, night and filter are those of the file"+(" and of the summary beside it" if said else "")+("" if t["light"] else ". No filter is named"+(f"; the camera has {', '.join(filters)}" if filters else "")), serious=False))
    return o


def images(record, page, remarks, net, again, checks):
    out, tables = [], []
    for f in sorted(page["files"], key=lambda f: int(f["fid"])):
        said = f["fname"]+" "+f["fdesc"]
        if f["ftype"] not in ("Image", "Photometry"):
            continue
        table = f["fext"].lower() in ("dat", "tbl", "csv", "txt") and re.search(r"(?i)sensitiv|limit|contrast|_plot\.tbl", said)
        drawn = f["fext"].lower() == "pdf" and re.search(r"(?i)SOAR", said) and re.search(r"(?i)sensitiv|contrast", said)
        dotted = f["fext"].lower() == "png" and re.search(r"(?i)SAI.*speckle.*sensitiv", said)
        if not table and not drawn and not dotted:
            continue
        r, body = bring(net, record, FILE, "limits of an image", f"{f['fid']}_{f['fname']}", again, fid=f["fid"])
        if body is None:
            checks.append(dict(what=f"limits {f['fname']}", state="NOT DONE", why=r["error"], serious=False))
            continue
        dots, noisy = [], 0
        try:
            if table:
                curve, dots, head, noisy = limits_in(body.decode("latin-1"))
            elif dotted:
                sai = [i for i in page["imaging"] if re.search(r"(?i)SAI", i.get("itel") or "")]
                night = (re.search(r"-[a-z]{2}(\d{8})", f["fname"]) or [0, ""])[1]
                row = next((i for i in sai if i.get("itag") == f["ftag"]), None) or next((i for i in sai if one_night(night, i.get("idate"))), None)    # TOI-4166: two pictures of one night and one row
                m = re.search(r"(?i)delta\s*([\d.]+)\s*mag\s*@\s*([\d.]+)", (row or {}).get("icont") or "")
                if not m or prior.number(row.get("ipix")) is None:
                    raise ValueError("the archive does not state the size of a pixel and a limit in words, so the picture cannot be checked")
                import drawn as picture    # only here: no other step needs it
                curve, head = picture.limits(body, prior.number(row["ipix"]), (float(m[1]), float(m[2]))), {"filter": row.get("ifilt")}
            else:
                (curve, dots), head = limits_drawn(body), {}
        except (ValueError, ZeroDivisionError) as exc:
            curve, head = [], {}
            checks.append(dict(what=f"limits {f['fname']}", state="NOT DONE", why=str(exc), serious=False))
        m = re.search(r"-[A-Za-z]{2}(\d{8})", f["fname"])
        head_day = next((v for k, v in head.items() if k.startswith("date")), None)
        filter_ = head.get("filter") or head.get("wavelength") or (re.search(r"(?i)at (\d{3})\s?nm", f["fdesc"]) or [0, ""])[1] or (re.search(r"(?i)limits vs. distance in (\w+)", f["fdesc"]) or [0, ""])[1] or ("i" if drawn else "")
        day = day_of(jd(m[1])) if m and jd(m[1]) else str(head_day or "")[:10]
        if head_day and m and jd(head_day) and abs(jd(head_day)-jd(m[1])) > 1:
            checks.append(dict(what=f"limits {f['fname']}", state="DIFFERS", why=f"the name says {day}, the head {head_day}", serious=False))
        tables.append(dict(day=day, band=band(filter_), curve=curve, dots=dots, file=r["file"], name=f["fname"], drawn=bool(drawn or dotted), noisy=noisy, tag=f["ftag"], telescope=head.get("telescope"), instrument=head.get("instrument"), said=f["fdesc"].split(";")[0], filter=filter_ or (re.search(r"\b([A-Z][a-z]?)-band", f["fdesc"]) or re.search(r"\d{8}(Ks|[JHK])(?=[_.])", f["fname"]) or [0, ""])[1]))
        tables[-1]["light"] = light(tables[-1]["filter"])
        tables[-1]["put_there"] = "" if head_day else str(f.get("fdate") or "")[:10]
    companions = page["stellar_companions"]
    said_by_tag = {}
    for r in remarks:
        said_by_tag.setdefault(r["tag"], []).append(r)
    rows = sorted(page["imaging"], key=lambda r: (r.get("idate") or "", r.get("imid") or ""))
    hers_, free = owners(rows, tables)

    def keep(o, t, curve):
        path = record/"followup"/f"curve_{o['id'][6:]}.csv"
        path.write_text("".join(f"{s:.4f},{c:.4f}\n" for s, c in curve))
        o.update(contrast_curve=str(path.relative_to(record)), contrast_from=t["file"], at_half=at(curve, .5), at_one=at(curve, 1.), reaches=curve[-1][0])
        return f"{len(curve)} points from {curve[0][0]:g} to {curve[-1][0]:g} arcsec, rising separations, no jump"+("; read from the lines of the picture, and nowhere better than its measured points" if t["drawn"] and t["dots"] else "; read from the lines of the picture" if t["drawn"] else "")+(f"; {t['noisy']} points at the edge left out, their own scatter is over 1 mag" if t["noisy"] else "")
    for number, row in enumerate(rows):
        day = (row.get("idate") or "")[:10]
        mine = hers_.get(number)
        o = dict(id=f"image_{day.replace('-', '')}_{re.sub(r'[^a-z0-9]', '', (row.get('iinst') or 'x').lower())}_{band(row.get('ifilt'))}", telescope=row.get("itel"), instrument=row.get("iinst"), filter=row.get("ifilt"), kind=row.get("itype"), day=day, stated_limit=row.get("icont") or None, note=row.get("inotes") or None, contrast_curve=None, contrast_from=None, companion=None, companion_said=None, why="")
        while o["id"] in {x["id"] for x in out}:
            o["id"] += "b"
        if mine:
            t = mine
            curve = t["curve"]
            if t["drawn"] and curve and curve[0][0] < 0:
                curve = [c for c in curve if c[0] >= 0]
            wrong = look_at(curve)
            if not wrong and t["dots"]:
                curve = no_more_than_measured(curve, t["dots"])
            what = f"{row.get('iinst')} on {day} in {row.get('ifilt')}: curve of limits"
            if wrong:
                o["why"] = f"{t['name']}: {wrong}"
                checks.append(dict(what=what, state="DIFFERS", why=o["why"], serious=False))
            else:
                told_ = keep(o, t, curve)
                if t["dots"]:
                    o["measured_points"] = t["dots"]
                checks.append(dict(what=what, state="OK", why=told_, serious=False))
                m = re.search(r"(?i)delta\s*([\d.]+)\s*mag\s*@\s*([\d.]+)", row.get("icont") or "")
                there = at(curve, float(m[2])) if m else None
                if there is not None and abs(there-float(m[1])) > .7:
                    checks.append(dict(what=what+" against the archive", state="DIFFERS", why=f"the archive says {m[1]} mag at {m[2]} arcsec, the curve {there:.1f}", serious=False, contradiction=dict(id=o["id"]+"_limit", kind="limit", observation=o["id"], serious=False, demand=False, must=dict(days=[day], numbers=[f"{there:.1f}"]), sentence=f"The archive states a limit of {m[1]} magnitudes at {m[2]} arcsec for the {row.get('iinst')} image of {day}; its own curve gives {there:.1f} there"+(f" and reaches {curve[-1][1]:.1f} only at {curve[-1][0]:.1f} arcsec" if abs(curve[-1][1]-float(m[1])) < .3 else "")+".")))
        else:
            o["why"] = "the archive has no table of its limits"+(", only a picture" if any(abs((jd(m[1]) or 0)-(jd(day) or 1e9)) <= 1 for f in page["files"] if f["ftype"] in ("Image", "Photometry") and (m := re.search(r"-[a-z]{2}(\d{8})", f["fname"]))) else "")
            checks.append(dict(what=f"{row.get('iinst')} on {day} in {row.get('ifilt')}: curve of limits", state="NOT DONE", why=o["why"], serious=False))
        hers = [c for c in companions if c.get("sctag") and c["sctag"] == row.get("itag") and (band(c.get("filt")) == band(row.get("ifilt")) or not c.get("filt"))]
        words = html.unescape(" ".join(filter(None, [row.get("inotes")]+[r["text"] for r in said_by_tag.get(row.get("itag"), ()) if re.search(r"(?i)imag|speckle|companion|secondar", r["text"])])))
        listed_ = [c for c in companions if c.get("sctag") and c["sctag"] == row.get("itag")]
        if hers:
            o["companion"] = "; ".join(companion(c) for c in hers)
        elif listed_:
            o["companion_said"] = "nothing for this filter; in the other one "+"; ".join(companion(c) for c in listed_)
        for s in () if listed_ else re.split(r"(?<=[.;])\s+|(?<=[a-z)\]][.;])(?=[A-Z])", words):
            if FOUND.search(s) or re.search(r"(?i)\bno\b(?:[^.;]|[.](?=\d))*\b(?:detected|found|seen)", s):
                if NONE_THERE.search(s):
                    o["companion_said"] = o["companion_said"] or s.strip()
                elif re.search(r"(?i)detect|found|seen|resolved|\bat\b|arcsec|\"", s):
                    o["companion"] = o["companion"] or s.strip()
        out.append(o)
    # What is left belongs to no row: a second curve of an image that has one, or an image that the archive forgot to list.
    for t in free:
        wrong = look_at(t["curve"]) if t["curve"] else ""
        if not t["curve"]:
            if any(c["what"] == f"limits {t['name']}" and c["state"] == "NOT DONE" for c in checks):
                continue    # that it cannot be read has been said
            wrong = "no curve is found in it"
        if wrong:
            checks.append(dict(what=f"limits {t['name']}", state="DIFFERS", why=f"the curve is in {t['file']} and cannot be used: {wrong}", serious=False))
            continue
        curve = no_more_than_measured(t["curve"], t["dots"]) if t["dots"] else t["curve"]
        k = next((k for k, row in enumerate(rows) if out[k]["contrast_curve"] and t["light"] and light(row.get("ifilt")) == t["light"] and one_night(t["day"], row.get("idate")) and same_maker(t, row)), None)
        if k is not None:
            o = out[k]
            was = limits_in((record/o["contrast_curve"]).read_text())[0]
            other = [(x, a, b) for x in sorted({c[0] for c in was} | {c[0] for c in curve}) for a, b in [(at(was, x), at(curve, x))] if a is not None and b is not None]
            apart_ = max((abs(a-b) for _, a, b in other), default=0)
            if apart_ > .02:
                was = no_more_than_measured(was, curve)
                keep(o, dict(t, file=o["contrast_from"]), was)
            o["contrast_also_from"] = [*o.get("contrast_also_from", []), t["file"]]
            checks.append(dict(what=f"limits {t['name']}", state="OK", why=f"a second curve of the image {o['id']}, "+("which says the same" if apart_ <= .02 else f"up to {apart_:.1f} mag apart from the first. At each separation the poorer of the two counts"), serious=False))
            continue
        o = from_the_file(record, page, net, again, t, checks)
        if o:
            while o["id"] in {x["id"] for x in out}:
                o["id"] += "b"
            checks.append(dict(what=f"{o['id']}: curve of limits", state="OK", why=keep(o, t, curve), serious=False))
            out.append(o)
    return out


def companion(c):
    number = lambda k: f"{float(c[k]):g}" if prior.number(c.get(k)) is not None else "?"
    return f"a star {number('sep')} arcsec away, {number('dmag')} mag fainter in {c.get('filt')}"+(f" ({short(re.sub('<[^>]+>', '', c['scnotes']), 90)})" if c.get("scnotes") else "")


TRES = re.compile(r"(?P<day>20\d\d-\d\d-\d\d)\s+(?P<by>TRES|CHIRON|[A-Z][\w-]{2,12}),\s*pha=\s*(?P<phase>-?[\d.]+),\s*RV=\s*(?P<rv>-?[\d.]+)(?P<rest>[^\n]{0,260})")


def spectra(page, remarks, checks):
    out, stated = [], []
    for r in remarks:
        for m in TRES.finditer(r["text"]):
            v = dict(day=m["day"], instrument=m["by"], rv_km_s=float(m["rv"]), phase=float(m["phase"]), source=f"remark of {r['user']} on {r['day']}")
            for key, form in (("teff", r"Teff=\s*([\d.]+)"), ("logg", r"log\(g\)=\s*(-?[\d.]+)"), ("vrot_km_s", r"Vrot=\s*([\d.]+)"), ("metals", r"\[m/H\]=\s*([-+]?[\d.]+)"), ("snr", r"SNRe=\s*([\d.]+)")):
                if x := re.search(form, m["rest"]):
                    v[key] = float(x[1])
            if v not in stated and not any(s["day"] == v["day"] and s["rv_km_s"] == v["rv_km_s"] for s in stated):
                stated.append(v)
    for row in sorted(page["spectroscopy"], key=lambda r: (r.get("sdate") or "", r.get("spid") or "")):
        day = (row.get("sdate") or "").strip()[:10]
        inst = row.get("sinst") or ""
        o = dict(id=f"spectrum_{day.replace('-', '')}_{re.sub(r'[^a-z0-9]', '', inst.lower())}", telescope=row.get("stel"), instrument=inst, resolution=prior.number(row.get("ssres")), range=row.get("swave") or None, day=day, note=row.get("snotes") or None, stated=[s for s in stated if s["instrument"].lower() == inst.lower() and jd(s["day"]) and jd(day) and abs(jd(s["day"])-jd(day)) <= 1])
        while o["id"] in {x["id"] for x in out}:
            o["id"] += "b"
        out.append(o)
    used = [s for o in out for s in o["stated"]]
    for s in stated:
        if s not in used:
            out.append(dict(id=f"spectrum_{s['day'].replace('-', '')}_{s['instrument'].lower()}_remark", telescope=None, instrument=s["instrument"], resolution=None, range=None, day=s["day"], note="only in a remark, not in the list of spectra", stated=[s]))
    speeds = {}
    for s in stated:
        speeds.setdefault((s["instrument"], s.get("teff") == 0), []).append(s)    # those of many orders together come without a temperature, and have another zero point: half a km/s apart for the same spectrum of TOI-5987
    for (inst, orders), some in speeds.items():
        inst += " (many orders)" if orders else ""
        if len(some) > 1:
            by = max(s["rv_km_s"] for s in some)-min(s["rv_km_s"] for s in some)
            wide = max(1., .2*max(s.get("vrot_km_s", 0) for s in some))
            c = dict(what=f"speeds of {inst} agree", state="OK" if by <= wide else "DIFFERS", why=f"{len(some)} values within {by:.2f} km/s", serious=by > wide)
            if by > wide:
                c["contradiction"] = dict(id=f"spectra_{re.sub(r'[^a-z0-9]+', '_', inst.lower()).strip('_')}_speeds", kind="speeds", observation=None, serious=True, demand=True, must=dict(days=[], numbers=[]), sentence=f"The {inst} speeds of the star differ by {by:.1f} km/s between {some[0]['day']} and {some[-1]['day']}, more than a planet can move it.")
            checks.append(c)
    return sorted(out, key=lambda o: (o["day"], o["id"]))


def remark_rows(text):
    """The rows of the remarks. The archive puts HTML with quotation marks into a quoted field without doubling them, so a usual reader ends each remark at the first one.
    A row begins with two numbers, and its remark reaches from the first quotation mark to the last one."""
    lines = text.split("\n")
    if len(lines) < 2:
        return []
    names = [n.strip().strip('"') for n in lines[0].split(",")]
    rows = [r for r in re.split(r"(?m)^(?=\d+,\d+,)", "\n".join(lines[1:])) if r.strip()]
    out = []
    for r in rows:
        a, b = r.find('"'), r.rfind('"')
        if a >= 0 and b > a and r[:a].count(",") == len(names)-1:
            cells = r[:a].rstrip(",").split(",")+[r[a+1:b].replace('""', '"')]
        else:
            cells = next(csv.reader(io.StringIO(r)), [])
        out.append(dict(zip(names, cells)))
    return out


def remarks_in(body):
    """The remarks on the page of the star, without their HTML."""
    out = []
    for r in remark_rows(body.decode("utf-8", "replace")):
        text = re.sub(r"(?i)<br[^>]*>|</p>|</div>", "\n", r.get("notes") or "")
        text = re.sub(r"(?<=[a-z.])(?=(?:No|The|See|Note|Speckle|Two|One)\b)", " ", text.replace("nmNo", "nm. No"))
        text = re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", text).replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        text = re.sub(r"(?<=\S)(?=T0\d{9},)", "\n", text)
        if text.strip():
            out.append(dict(user=r.get("Username"), tag=r.get("TAG ID"), day=(r.get("Lastmod") or "")[:10], text="\n".join(l.strip() for l in text.split("\n") if l.strip())))
    return sorted(out, key=lambda r: (r["day"], r["tag"] or "", r["text"]))


# ---- in words
def plural(n, one, many=None):
    return f"{n} {one if n == 1 else many or one+'s'}"


def listed(some):
    some = list(some)
    return some[0] if len(some) == 1 else ", ".join(some[:-1])+" and "+some[-1] if some else ""


def one_line(o):
    """One observation in half a sentence: when, where, what came out."""
    f, bits = o["fields"], []
    if "measured_depth" in f and o["outcome"] not in ("none",):
        bits.append(f"{f['measured_depth']['value']:g} ppt deep")
    if o.get("late_now"):
        bits.append(words_for(o["late_now"]["minutes"])+(" by the ephemeris of today" if round(o["late_now"]["minutes"]) else ""))
    elif "late" in f and o["outcome"] != "none":
        bits.append(words_for(f["late"]["value"])+" by the observer's prediction")
    return f"{o['day']} ({o['telescope']}, {o['filter'] or 'filter not given'}"+(f"; {', '.join(bits)}" if bits else "")+")"


def sentences(data):
    """Plain sentences made from the entries and nothing else. A failed attempt stands beside a good one."""
    out = []
    add = lambda kind, text, ids, cand=None: out.append(dict(kind=kind, candidate=cand, text=text, entries=list(ids)))
    for cand in sorted({o["candidate"] for o in data["observations"]}):
        mine = [o for o in data["observations"] if o["candidate"] == cand]
        name = mine[0]["candidate_name"]
        by = {s: [o for o in mine if o["seen"] == s] for s in STATES}
        twice = sum(1 for o in mine if o.get("same_night_as"))
        add("ground", f"The archive lists {plural(len(mine), 'observation')} of {name} from the ground"+(f" ({twice} of them the same night analysed again)" if twice else "")+f", from {mine[0]['day']} to {mine[-1]['day']}: {len(by['on target'])} saw the transit on the target, {len(by['unclear'])} {'is' if len(by['unclear']) == 1 else 'are'} unclear, {len(by['not seen'])} covered a whole transit and saw none, and {len(by['not covered'])} did not cover it.", [o["id"] for o in mine], cand)
        if by["on target"]:
            add("ground, seen", f"The transit of {name} was seen on the target on "+listed(one_line(o) for o in by["on target"])+".", [o["id"] for o in by["on target"]], cand)
        if by["unclear"]:
            add("ground, unclear", f"Unclear for {name} are "+"; ".join(f"{one_line(o)}: {o['why']}" for o in by["unclear"])+".", [o["id"] for o in by["unclear"]], cand)
        if by["not seen"]:
            add("ground, not seen", f"No transit of {name} was seen on "+listed(one_line(o) for o in by["not seen"])+", although a whole one was covered.", [o["id"] for o in by["not seen"]], cand)
        if by["not covered"]:
            add("ground, not covered", f"No whole transit of {name} was covered on "+"; ".join(f"{one_line(o)}: {o['why']}" for o in by["not covered"])+".", [o["id"] for o in by["not covered"]], cand)
        near = [(o, o["fields"].get("cleared"), o["neighbour_tables"]) for o in mine]
        bits = [f"{o['day']}: {c['value']} of {c['of']} neighbours cleared" if c else f"{o['day']}: {max(t, key=lambda x: x['cleared'])['cleared']} of {t[0]['stars']} neighbours cleared in the table of the observer" for o, c, t in near if c or t]
        bits += [f"{o['day']}: the observer says that the field was cleared" for o, c, t in near if not c and not t and "field_cleared" in o["fields"]]
        bits += [f"{o['day']}: no neighbour was cleared" for o, c, t in near if not c and not t and "none_cleared" in o["fields"]]
        add("neighbours", f"Neighbours of {name} checked for eclipses: "+"; ".join(sorted(bits))+"." if bits else f"No observer states for {name} which neighbours were cleared.", [o["id"] for o in mine], cand)
    for t in data["only_told"]:
        add("ground, only in a note", f"A note mentions an observation of {t['candidate_name']} on {t['day']} that the archive does not list: \"{short(t['words'], 260)}\"", [], t["candidate"])
    some = data["images"]
    if some:
        text = "Sharp images: "+"; ".join(f"{' '.join(filter(None, (i['telescope'], i['instrument'])))} in {i['filter'] or 'a filter that is not named'} on {i['day'] or 'an unknown night'}"+(f", {i['at_one']:.1f} mag at 1 arcsec" if i.get("at_one") else f", stated limit {i['stated_limit']}" if i["stated_limit"] else ", no limit stated")+(f", with {i['companion']}" if i["companion"] else ", no companion seen" if i["companion_said"] else "") for i in some)+"."
        add("images", text, [i["id"] for i in some])
        without = [i for i in some if not i["contrast_curve"]]
        if without:
            add("images, no curve", f"{plural(len(without), 'image has', 'images have')} no curve of limits in the archive: "+", ".join(f"{i['instrument'] or i['telescope']} on {i['day']}" for i in without)+".", [i["id"] for i in without])
    else:
        add("images", "The archive lists no sharp image of the star.", [])
    if data["companions"]:
        add("companions", "Companions listed for the star: "+"; ".join(data["companions"])+".", [])
    some = data["spectra"]
    if some:
        text = "Spectra: "+"; ".join(f"{s['telescope'] or ''} {s['instrument']} on {s['day']}".strip()+(f" (resolution {s['resolution']:.0f})" if s["resolution"] else "")+("".join(f", speed {v['rv_km_s']:g} km/s"+(f", {v['teff']:.0f} K" if "teff" in v else "") for v in s["stated"])) for s in some)+"."
        add("spectra", text, [s["id"] for s in some])
    else:
        add("spectra", "The archive lists no spectrum of the star.", [])
    for c in data["contradictions"]:
        add("contradiction", c["sentence"], [c["observation"]] if c["observation"] else [])
    return out


def spellings(day):
    """The ways in which a paper can write a day."""
    y, m, d = day.split("-")
    month, d1 = MONTHS[int(m)-1], str(int(d))
    out = {day, y+m+d, f"{y}/{m}/{d}", f"{y}.{m}.{d}"}
    for name in (month, month[:3], month[:3]+"."):
        out |= {f"{d1} {name} {y}", f"{y} {name} {d1}", f"{name} {d1}, {y}", f"{name} {d1} {y}", f"{y} {name} {d}", f"{d} {name} {y}"}
    return out


def missing(data, text):
    """What a paper leaves out: observations whose day it does not name, and contradictions whose day or number is not there. For the build of the paper."""
    flat = re.sub(r"[\s~]+|\\[,;: ]", " ", text.replace("--", "-").replace("{", "").replace("}", "").replace("$", ""))
    has = lambda day: any(re.search(rf"(?<!\d){re.escape(s)}(?!\d)", flat) for s in spellings(day))
    out = [f"the observation of {o['candidate_name']} with {o['telescope']} on {o['day']} ({o['seen']})" for o in data["observations"] if o["day"] and not has(o["day"])]
    for c in data["contradictions"]:
        lost = [d for d in c["must"]["days"] if not has(d)]+[n for n in c["must"]["numbers"] if not re.search(rf"(?<![\d.]){re.escape(n)}(?:\.?0+)?(?![\d]|\.\d)", flat)]
        if c["demand"] and lost:
            out.append(f"{c['sentence']} Not in the paper: {', '.join(lost)}")
    return out


# ---- all of it
def collect(record, tic=None, chosen=(), again=False, net=None, say=print):
    record = Path(record)
    net = net or prior.Net()
    checks, tic = [], tic_of(record, tic)
    r, body = bring(net, record, PAGE, "page of the star on ExoFOP", f"exofop_{tic}.json", again, id=tic)
    if body is None:
        raise OSError(f"ExoFOP gave no page of TIC {tic}: {r['error']}")
    page = json.loads(body)
    if str(page["basic_info"]["tic_id"]) != tic or not all(isinstance(page.get(k), list) for k in SECTIONS):
        raise ValueError(f"the page is not that of TIC {tic}, or a section is missing")
    r, body = bring(net, record, REMARKS, "remarks on the star", f"exofop_{tic}_remarks.csv", again, id=tic)
    remarks = remarks_in(body) if body is not None else []
    checks.append(dict(what="remarks on the star", state="OK" if body is not None else "NOT DONE", why=f"{len(remarks)} read" if body is not None else r["error"], serious=False))
    ephs = ephemerides(record, page, chosen)
    obs, only = observations(record, page, ephs, net, again, checks)
    own, near, where = stars_of(record, page)
    contradictions, to_read, values = [], [], {}
    for o in obs:
        eph = ephs.get(o["candidate"])
        o["neighbours"] = None
        if near and o["aperture_arcsec"] and jd(o["day"]):
            year = 2000+(jd(o["day"])-2451544.5)/365.25
            some = [(apart(own, s, year), s) for s in near]
            share = lambda s: 10**(-.4*(s["g"]-own["g"])) if s["g"] is not None and own["g"] is not None else None
            o["neighbours"] = [dict(gaia=s["id"], separation=round(d, 2), fainter=round(s["g"]-own["g"], 2) if share(s) else None, bright_enough=share(s) is None or eph is None or not eph["depth"] or share(s) > eph["depth"]/1000) for d, s in sorted(some, key=lambda x: x[0]) if d <= o["aperture_arcsec"]]
        o["neighbours_in_aperture"] = len(o["neighbours"]) if o["neighbours"] is not None else None
        o["_twin"] = next((p for p in obs if p is not o and (p["id"] == o["same_night_as"] or p["same_night_as"] == o["id"])), None)
        what = judge(o, eph)
        contradictions += what.pop("misfits")
        o.update(what)
        to_read += [dict(q, observation=o["id"]) for q in o["to_read"]]
        o["ephemeris"] = eph["source"] if eph else None
        for n, day in enumerate(o["many_days"]):    # a row that stands for several nights: was one due at all?
            if eph:
                d = due(eph, jd(day)-.5, jd(day)+1.5)
                o.setdefault("other_nights", []).append(dict(day=day, transit_due=clock(d["mid"]) if d["covered"] != "NOT AT ALL" else None))
        for name, v, unit, how, half in (("start", o["start"], "BJD", o["times_from"], None), ("end", o["end"], "BJD", o["times_from"], None), ("depth", (o["fields"].get("measured_depth") or {}).get("value"), "ppt", "stated by the observer", o.get("depth_err_white")), ("scatter", (o["fields"].get("scatter") or {}).get("value"), "ppt", "stated by the observer", None), ("late_now", (o["late_now"] or {}).get("minutes"), "min", (o["late_now"] or {}).get("how"), (o["late_now"] or {}).get("err")), ("aperture", o["aperture_arcsec"], "arcsec", o["aperture_from"], None), ("share_covered", (o["due"] or {}).get("share"), "", f"part of the transit inside the observation, by {o['ephemeris']}", None)):
            if v is not None:
                values[f"{o['id']}_{name}"] = dict(value=v, err_plus=half, err_minus=half, unit=unit, how=how, source=next((q["file"] for k, q in o["fields"].items() if k == {"depth": "measured_depth", "scatter": "scatter"}.get(name)), o["ephemeris"] if name == "share_covered" else o["notes"][0] if o["notes"] else "ExoFOP"))
        for c in o["files_failed"]:
            checks.append(dict(what=f"{o['id']}: file", state="NOT DONE", why=c, serious=False))
        mine = [c for c in contradictions if c["observation"] == o["id"]]
        for c in mine:
            checks.append(dict(what=f"{o['id']}: {c['kind']}", state="DIFFERS", why=c["sentence"], serious=c["serious"]))
        if not mine:
            checks.append(dict(what=f"{o['id']}: fits", state="OK" if o["seen"] == "on target" else "NOT DONE", why=o["why"], serious=False))
    taken_back(obs, contradictions, checks)
    look_again(net, record, page, obs, ephs, contradictions, checks, again)
    outvoted(obs, contradictions, checks)
    too_deep(obs, contradictions, checks, light_around(own, near) if near else None)
    for cand, one_sided in sorted(all_one_way(obs).items()):
        checks.append(dict(what=f"{one_sided['first']}: all depths of .{cand} from the ground", state="DIFFERS", why=one_sided["sentence"], serious=one_sided["serious"]))
        contradictions.append(dict(id=f"ground_{cand}_all_depths", kind="all depths", observation=one_sided["first"], serious=one_sided["serious"], demand=True, must=dict(days=[], numbers=[]), sentence=one_sided["sentence"]))
    checks.append(dict(what="neighbours of Gaia in the apertures", state="OK" if near else "NOT DONE", why=where, serious=False))
    pictures = images(record, page, remarks, net, again, checks)
    light = spectra(page, remarks, checks)
    contradictions += [c.pop("contradiction") for c in checks if "contradiction" in c]
    for t in only:
        checks.append(dict(what=f"observation of {t['candidate_name']} on {t['day']}", state="DIFFERS", why=f"only in a note, not in the list of the archive: {short(t['words'], 200)}", serious=False))
    for r in remarks:
        for s in re.split(r"(?<=[.!?])\s+|\n", r["text"]):
            if re.search(r"(?i)\bSB[12]\b|binar|composite|double.lined|\bNEB\b|\bEB\b|false positive|not detected|companion|blend|in phase|offset of|variation|retire", s) and not NONE_THERE.search(s):
                to_read.append(dict(words=short(s, 500), file=f"followup/exofop_{tic}_remarks.csv", line=None, why=f"a remark of {r['user']} on {r['day']}", observation=None))
    counts = {s: sum(o["seen"] == s for o in obs) for s in STATES}
    for s, n in counts.items():
        values[f"ground_{s.replace(' ', '_')}"] = dict(value=n, err_plus=None, err_minus=None, unit="", how=f"observations from the ground that are \"{s}\"", source="ExoFOP and the notes of the observers")
    values["contradictions"] = dict(value=len(contradictions), err_plus=None, err_minus=None, unit="", how="things that do not fit", source="this file")
    keep = "id candidate candidate_name telescope camera filter day day_archive days_said seen why neighbours_in_aperture neighbours outcome start end times_from due late_now depth_ratio depth_err_white aperture_arcsec aperture_from fields said told same_night_as neighbours_said neighbour_tables notes archive_note other_nights ephemeris archive".split()
    for o in obs:
        o["archive"] = {k: v for k, v in o["archive"].items() if v not in ("", None)}
    data = dict(what_this_is=f"What others observed of TIC {tic}, collected from ExoFOP by tools/followup, version {VERSION}. Words in quotation marks and under \"words\" are those of the observers.", tic=tic, ephemerides=ephs, values=values, checks=checks,
                observations=[{k: o[k] for k in keep if k in o} for o in obs], only_told=only, images=pictures, companions=[companion(c) for c in page["stellar_companions"]], spectra=light, contradictions=contradictions, to_read=to_read)
    data["sentences"] = sentences(data)
    return data


def clears_star(words, star, away):
    """Does this sentence of an observer clear that star? 2 by its name, 1 together with all others, 0 not at all."""
    flat = re.sub(r"(?i)\bnot\s+(?:be\s+)?cleared", "NOT", words)
    m = re.search(rf"\b{star}\b(?P<about>[^;]{{0,140}}?)\b(?:was|is|were|are|has been)\s+(?:\w+\s+)?cleared\b", flat)
    far = re.search(r"\br\s*=\s*([\d.]+)", m["about"]) if m else None
    if m and not (far and away and abs(float(far[1])-away) > 1):    # another observer may give another star the same number
        return 2
    return int((away or 0) <= 150 and bool(any(int(m[1]) == int(m[2]) > 0 for p in CLEARED for m in p.finditer(flat)) or ALL_CLEARED.search(flat)))    # they look at the stars within 2.5 arcminutes


def taken_back(obs, contradictions, checks):
    """The notes of one night belong together, whoever wrote them, and the one that was sent to the archive last has the last word. TOI-1692.01: in Texas the end of the transit was seen, and a star 7.42 arcseconds away was
    taken for its source. Six days later the same observer sent the note from Teide about the beginning of that transit, and cleared the star: what had risen was light of the target in worse air."""
    number_ = lambda file: int(m[1]) if (m := re.match(r"(?:.*/)?(\d+)_", str(file or ""))) else None    # the archive counts its files as they come
    for c in contradictions:
        o = next((o for o in obs if o["id"] == c["observation"]), None)
        first = number_(c.get("note"))
        if not o or c["kind"] != "neighbour" or not c["serious"] or first is None:
            continue
        def one_night(q):
            a, b = o.get("due"), q.get("due")
            return q["candidate"] == o["candidate"] and jd(q["day"]) and jd(o["day"]) and abs(jd(q["day"])-jd(o["day"])) <= 1 and not (a and b and a["cycle"] != b["cycle"])
        later = [((number_(x["file"]), how), q, x) for q in obs if one_night(q) for x in q["neighbours_said"] if (number_(x["file"]) or 0) > first and (how := clears_star(x["words"], c["star"], c.get("away")))]
        blamed = [d for d in contradictions if d is not c and d["kind"] == "neighbour" and any(q["id"] == d["observation"] and one_night(q) for q in obs)]
        if not later or max(number_(d.get("note")) or 0 for d in [c, *blamed]) > max(n for (n, _), _, _ in later):
            continue
        _, q, x = max(later, key=lambda y: y[0])
        said = c["sentence"]
        c.update(serious=False, demand=False, cleared_by=x["file"], sentence=f"{said} A later note on the same night, of {tel(q['archive'])}, clears that star: \"{short(x['words'], 200)}\"")
        if o["seen"] == "on a neighbour":
            o["seen"], o["why"] = "unclear", "one note blames another star, and a later one on the same night clears it"
        for k in checks:
            if k["why"] == said:
                k.update(serious=False, why=c["sentence"])


def outvoted(obs, contradictions, checks):
    """One night with a wrong depth stands against the planet, unless three other nights or more saw it on the star and as deep as from space. TOI-5519.01: 5.4 times too deep once, for half a transit under a rough
    sky, and 0.9 to 1.2 times in seven other nights. It is told all the same."""
    for c in contradictions:
        mine = next((o for o in obs if o["id"] == c["observation"]), None)
        if not mine or c["kind"] != "depth" or not c["serious"]:
            continue
        good = [o["depth_ratio"] for o in obs if o is not mine and o["candidate"] == mine["candidate"] and o["seen"] == "on target" and .6 < (o.get("depth_ratio") or 0) < 1.6]
        if len(good) > 2:
            said = c["sentence"]
            c.update(serious=False, sentence=f"{said} {len(good)} other observations saw it on the star, {min(good):.1f} to {max(good):.1f} times as deep as TESS.")
            for k in checks:
                if k["why"] == said:
                    k.update(serious=False, why=c["sentence"])


def light_around(own, near, wide=63.):
    """The light of all other stars of Gaia within three pixels of TESS, in units of that of the star. None if a brightness is missing."""
    if own is None or own["g"] is None:
        return None
    return sum(10**(-.4*(s["g"]-own["g"])) for s in near if s["g"] is not None and apart(own, s, 2016.) <= wide)


def too_deep(obs, contradictions, checks, light):
    """Foreign light makes a dip look shallower from space than it is (Ciardi et al. 2015, equation 1), and nothing makes it look shallower than that. So a depth from the ground that is larger than all stars around could
    explain is a fault of that night. TOI-5493.01: 12.3 parts per thousand where TESS has 2.6, from a third of a transit under a drift, and the other stars have a hundredth of the light. It is told all the same."""
    for c in contradictions:
        mine = next((o for o in obs if o["id"] == c["observation"]), None)
        if not mine or c["kind"] != "depth" or not c["serious"] or light is None or (mine.get("depth_ratio") or 0) <= 1.5*(1+light):
            continue
        said = c["sentence"]
        c.update(serious=False, sentence=f"{said} All other stars within 63 arcseconds together have {light:.2g} times the light of this one, so its dip cannot look more than {1+light:.2f} times as deep from the ground: this is a fault of the night.")
        for k in checks:
            if k["why"] == said:
                k.update(serious=False, why=c["sentence"])


BLAMED = re.compile(r"(?is)\bStar\s+T\d+\s*\([^)]*?\br\s*=\s*(?P<away>[\d.]+)[^)]*\)\s*(?:that\s+)?(?:is|appeared to be)\s+(?:the\s+)?(?:likely\s+)?FP\s+source")    # TOI-1692.01: one of two telescopes in the same night


def all_one_way(obs, sure=False):
    """Depths from the ground scatter around the true one. If those of three nights or more all lie on one side, and half of them by a third, the depth from space is not that of this star, or something else is wrong.
    Of the confirmed planets of the exam none does so. TOI-1754: 1.25 to 2.75 times in six of six. It is told, but it stands against the planet only if it holds for the nights alone of
    which the observer is sure: what may have been no transit contradicts nothing, and of a dip near the noise only the deep nights are called possible (TOI-4643.01: 0.6 parts per thousand)."""
    nights, out = {}, {}
    for o in obs:
        if o.get("depth_ratio") and o["seen"] in (("on target",) if sure else ("on target", "unclear")) and .2 < o["depth_ratio"] < 5:
            nights.setdefault(o["candidate"], {}).setdefault((o["day"], o["telescope"]), []).append(o)
    for cand, some in nights.items():
        v = sorted(min((o["depth_ratio"] for o in night), key=lambda x: abs(math.log(x))) for night in some.values())
        mid = v[len(v)//2] if len(v) % 2 else math.sqrt(v[len(v)//2-1]*v[len(v)//2])
        if len(v) >= 3 and (v[0] > 1.2 and mid > 1.33 or v[-1] < 1/1.2 and mid < .75):
            first = next(iter(some.values()))[0]
            out[cand] = dict(first=first["id"], serious=sure or cand in all_one_way(obs, True), sentence=f"All {len(v)} depths of {first['candidate_name']} from the ground are {'larger' if mid > 1 else 'smaller'} than that from space, {v[0]:.2g} to {v[-1]:.2g} times.")
    return out


def split(data, cand):
    """The same for one planet, for the program that decides about it."""
    ids = {o["id"] for o in data["observations"] if o["candidate"] == cand}
    other = {o["id"] for o in data["observations"]}-ids
    out = dict(data, observations=[o for o in data["observations"] if o["id"] in ids], contradictions=[c for c in data["contradictions"] if c["observation"] not in other], to_read=[t for t in data["to_read"] if t["observation"] not in other], only_told=[t for t in data["only_told"] if t["candidate"] == cand])
    out["checks"] = [c for c in data["checks"] if c["what"].split(":")[0] not in other]
    out["values"] = {k: v for k, v in data["values"].items() if not any(k.startswith(o+"_") for o in other) and not k.startswith("ground_") or any(k.startswith(o+"_") for o in ids)}
    for s in STATES:
        out["values"][f"ground_{s.replace(' ', '_')}"] = dict(data["values"][f"ground_{s.replace(' ', '_')}"], value=sum(o["seen"] == s for o in out["observations"]))
    out["values"]["contradictions"] = dict(data["values"]["contradictions"], value=len(out["contradictions"]))
    out["ephemerides"] = {k: v for k, v in data["ephemerides"].items() if k == cand}
    out["sentences"] = sentences(out)
    return out


def write(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False)+"\n")


def main(argv=None):
    p = argparse.ArgumentParser(prog="followup", description=__doc__.split("\n")[0])
    p.add_argument("record", type=Path, help="folder of the star")
    p.add_argument("--ephemeris", action="append", default=[], metavar="planet_NN.json", help="use only these measured planets")
    p.add_argument("--tic", help="number in the TESS Input Catalog, when the record does not say it")
    p.add_argument("--again", action="store_true", help="ask the archive again for everything")
    p.add_argument("--missing", type=Path, metavar="PAPER", help="say what this paper leaves out of the followup.json that is there, and stop")
    a = p.parse_args(argv)
    if a.missing:
        lost = missing(json.loads((a.record/"followup.json").read_text()), a.missing.read_text())
        print("\n".join(lost) or "nothing is left out")
        return 1 if lost else 0
    begin, at_ = time.monotonic(), prior.now()
    a.record.mkdir(parents=True, exist_ok=True)
    try:
        data = collect(a.record, a.tic, a.ephemeris, a.again)
    except (OSError, ValueError, KeyError) as exc:
        result, code = f"NOT DONE: {type(exc).__name__}: {exc}", 2
    else:
        if verdict.scatters(a.record) or any((verdict.number(verdict.read(q), "planet_radius") or 0) >= verdict.RADIUS for q in a.record.glob("planet_[0-9][0-9].json")):    # as large as a brown dwarf: only the speeds of the star tell them apart. Or Gaia's summary says that they vary
            why = speeds.bring(a.record)
            data["checks"].append(dict(what="single speeds of Gaia DR4", state="NOT DONE" if why else "OK", why=why or "they are in the record", serious=False))
        write(a.record/"followup.json", data)
        planets = sorted(a.record.glob("planet_[0-9][0-9].json"))
        for path in planets if len(planets) > 1 else ():
            write(a.record/f"followup_{path.stem[-2:]}.json", split(data, path.stem[-2:]))
        failed = sum(c["state"] == "NOT DONE" and ": file" in c["what"] for c in data["checks"])
        result, code = f"{len(data['observations'])} observations from the ground, {len(data['images'])} images, {len(data['spectra'])} spectra, {len(data['contradictions'])} things that do not fit, {len(data['to_read'])} for a reader"+(f", {failed} files not reached" if failed else ""), 2 if failed else 0
        for s in data["sentences"]:
            print(f"[{s['kind']}] {s['text']}")
    print(result)
    with (a.record/"log.txt").open("a") as f:
        f.write(f"{at_} followup {VERSION} {time.monotonic()-begin:.0f} s: {result}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
