"""The chance that a signal is no planet, with TRICERATOPS (Giacalone et al. 2021). One fixed program for every planet.

  tools/fpp RECORD NN [--quick | --lean]

It reads the record (RECORD.md): star.json, planet_NN.json with its chain, the light curves in data/, the stars of the field in
catalogues.json and the files with neighbours beside it, the images in followup.json. It writes fpp_NN.json and fpp_NN_trials.csv. No number is typed.

What it does and why
- The light curve is folded here, from the measured planet: the same transits, the same polynomial under each, the noise factor of each sector.
- The number of trials is settled from the scatter of a few first trials. These are kept, but are not part of the mean, and their mean is not looked at.
- Whatever the result depends on is run, never reweighted or multiplied: a changed prior changes every scenario, not one.
- All runs use the same seeds. The difference between two runs then comes from what was changed, not from chance.
- A trial draws a million systems for each scenario, as the authors do, and scores them with their own transit model. The scoring is faster here, for one
  reason: a system that misses a few points of the light curve by more than 80 in ln L is not scored at the others. It could add nothing.
  Everything else is the original code, and a saved run of the original comes out the same.
- No graphics card is used. The result does not depend on the computer.

Two things are not as in the original. Both are said in the output, and one run has them as the original does.
- Colours: the original gives a companion the brightness it has for TESS, also in the light of Kepler and in images at 562 nm. Red stars are fainter there.
- The likelihood of a neighbour: see correction().
"""
import os
for _name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "NUMBA"):
    os.environ[_name+"_NUM_THREADS"] = "1"    # the program itself runs several processes
import argparse
import collections
import contextlib
import copy
import csv
import ctypes
import gc
import gzip
import hashlib
import importlib
import importlib.machinery
import inspect
import io
import json
import math
import multiprocessing
import os
from pathlib import Path
import pickle
import random
import re
import select
import signal
import socket
import statistics
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import types
import warnings

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import afar
import complete
import verdict
import image_rights
from verdict import FPP, NFPP, SNR

DRAWS = 1000000        # systems per scenario and trial, as in the original
FIRST = 8              # trials whose scatter settles how many are needed
SURE, SURE_EACH = .1, .2    # wanted error of the mean, as a share of it: main run, every other run. The rule reads the upper end of the range. With four times the trials none of the rules changed for 11 signals
MAIN, EACH = (20, 60), (8, 16)    # fewest and most trials: main run, every other run
FAR = 4    # trials of every other run where the first ones say that no limit is near
QUICK = (4, 8, 4)      # the same for a first look: first trials, main run, every other run
LEAN = .1    # below this chance the verdict follows the main run alone (verdict.py asks the other runs only before it calls something a false positive, above one half)
BINS, WIDTH = 60, 1.2  # points of the folded light curve, and how far it reaches to both sides, in durations
CLEAR = 80.            # a system this much worse in ln L than the best one adds less than 1e-34 to the evidence
SPOT_CHECK = 200       # one in this many fast trials is also scored by plain TRICERATOPS; any mismatch is reported loudly and falls back to plain
BLIND = 2.2            # arcsec: how far TRICERATOPS looks for unseen stars when it has no image
WIDE = 4.              # an image that reaches farther than this counts many background stars, see rules.py wide_images
KNOWN = "1.1.0"        # the version whose code was read for this program
OWN = "TP EB EBx2P PTP PEB PEBx2P STP SEB SEBx2P DTP DEB DEBx2P BTP BEB BEBx2P".split()
SINGLE = ("TP", "EB", "EBx2P")
BOUND = ("PTP", "PEB", "PEBx2P", "STP", "SEB", "SEBx2P")
PLANET = ("TP", "PTP", "DTP")
HEAD = ["run", "seed", "fpp", "nfpp", "fpp_plain", "nfpp_plain", "ln_evidence", *OWN, "neighbours", "companion_chance_planet", "companion_chance_pair"]


# ---------------------------------------------------------------- the right Python

def python():
    """The Python that has TRICERATOPS. This one, or the best one below the home folder."""
    try:
        import triceratops  # noqa
        return None
    except ImportError:
        pass
    import kit
    e = kit.fits({"triceratops", "pandas", "astropy", "numpy"}, kit.pythons(Path.home()), dict(triceratops=KNOWN, numpy="1.26.4", scipy="1.13.1", pandas="2.3.3"))    # those of the saved runs that it was compared with
    need(e, "no Python on this computer has TRICERATOPS")
    return e[0]


# ---------------------------------------------------------------- reading the record

def value(o, name, what="value"):
    v = ((o or {}).get("values") or {}).get(name)
    v = v.get(what) if isinstance(v, dict) else None
    return float(v) if isinstance(v, (int, float)) and math.isfinite(v) else None


def error(o, name):
    e = [abs(x) for x in (value(o, name, "err_plus"), value(o, name, "err_minus")) if x]
    return statistics.fmean(e) if e else None


def read(path):
    return json.loads(path.read_text()) if path.is_file() else None


def tables(o):
    """Every list of rows in a file of the record, wherever it stands."""
    if isinstance(o, dict):
        for v in o.values():
            yield from tables(v)
    elif isinstance(o, list):
        if o and all(isinstance(r, dict) for r in o):
            yield o
        for v in o:
            yield from tables(v)


TIC = dict(ID=("ID", "TIC"), Tmag=("Tmag",), Vmag=("Vmag",), GAIAmag=("GAIAmag", "Gmag"), gaiabp=("gaiabp", "BPmag"), gaiarp=("gaiarp", "RPmag"), Jmag=("Jmag",), Hmag=("Hmag",), Kmag=("Kmag",),
           ebv=("ebv", "E(B-V)"), ra=("ra", "RAJ2000", "_RA"), dec=("dec", "DEJ2000", "_DE"), mass=("mass", "Mass"), rad=("rad", "Rad"), Teff=("Teff",), logg=("logg",),
           plx=("plx", "Plx"), plx_err=("e_plx", "parallax_error"), pmra=("pmRA", "pmra"), pmra_err=("e_pmRA", "pmra_error"), pmdec=("pmDEC", "pmDE", "pmdec"), pmdec_err=("e_pmDEC", "pmdec_error"))


def number(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return math.nan
    return v if math.isfinite(v) and abs(v) < 1e30 else math.nan


def field(catalogues):
    """The stars of the TESS catalogue, and those of Gaia, once each."""
    tic, gaia = {}, {}
    for rows in tables(catalogues):
        for r in rows:
            low = {str(k): v for k, v in r.items()}
            who = next((low[k] for k in ("source_id", "Source", "SOURCE_ID") if low.get(k)), None)
            if "Tmag" in low and any(low.get(k) for k in TIC["ID"]):
                row = {k: next((number(low[n]) for n in names if n in low), math.nan) for k, names in TIC.items() if k != "ID"}
                for band_ in ("Jmag", "Hmag", "Kmag"):    # 2MASS gives an upper limit where it saw nothing, and only the missing error tells. One in four neighbours has one, and as a colour it makes a wrong star
                    if "e_"+band_ in low and math.isnan(number(low["e_"+band_])):
                        row[band_] = math.nan
                row.update(ID=str(next(low[k] for k in TIC["ID"] if low.get(k))).split(".")[0], gaia=str(low.get("GAIA") or ""), what=str(low.get("disposition") or "").upper(),
                           pmra_raw=row["pmra"], pmdec_raw=row["pmdec"])
                tic.setdefault(row["ID"], row)
            elif who and "phot_g_mean_mag" in low:
                get = lambda k: number(low.get(k))
                epoch = get("ref_epoch")
                pmra_raw, pmdec_raw = get("pmra"), get("pmdec")
                gaia.setdefault(str(who), dict(who=str(who), ra=get("ra"), dec=get("dec"), pmra=0. if math.isnan(pmra_raw) else pmra_raw, pmdec=0. if math.isnan(pmdec_raw) else pmdec_raw,
                                               pmra_raw=pmra_raw, pmdec_raw=pmdec_raw, pmra_err=get("pmra_error"), pmdec_err=get("pmdec_error"),
                                               epoch=2016. if math.isnan(epoch) else epoch, ruwe=get("ruwe"), g=get("phot_g_mean_mag"), bp=get("phot_bp_mean_mag"), rp=get("phot_rp_mean_mag"),
                                               plx=get("parallax"), plx_err=get("parallax_error")))
    return tic, gaia


def _nss_pairs(catalogues):
    """Gaia source IDs linked to the host in Gaia DR4 nss_resolved_pair.source_id_secondary."""
    dr4 = (catalogues or {}).get("gaia_dr4") if isinstance(catalogues, dict) else None
    block = dr4.get("nss_resolved_pair") if isinstance(dr4, dict) else None
    resolved = set()
    for item in (block if isinstance(block, list) else [block] if isinstance(block, dict) else ()):
        if isinstance(item, dict) and item.get("source_id_secondary"):
            resolved.update(re.findall(r"\d{15,19}", str(item["source_id_secondary"])))
    return resolved


def is_bound(host, star, nss_ids=()):
    """Does parallax, proper motion, or a Gaia DR4 resolved-pair entry say this neighbour is bound to the host?
    Parallax contradiction uses |plx1 - plx0| / sqrt(e0^2 + e1^2) > 5 for every star that has a parallax, however weak or negative.
    Proper-motion escape ceiling is El-Badry et al. (2021, MNRAS 506, 2269, Eq. 4-5)."""
    resolved_ids = set(nss_ids or ())
    plx0, e0 = number(host.get("plx")), number(host.get("plx_err"))
    plx1, e1 = number(star.get("plx")), number(star.get("plx_err"))
    plx_ok = plx_bad = False
    if math.isfinite(plx0) and math.isfinite(plx1):
        sig = math.hypot(0. if math.isnan(e0) else e0, 0. if math.isnan(e1) else e1)
        if sig > 0 and abs(plx1-plx0)/sig > 5:
            plx_bad = True
        elif plx0 > 0 and plx1 > 0 and (math.isnan(e1) or plx1/max(e1, 1e-6) >= 3) and abs(plx1-plx0) <= 3*(sig if sig > 0 else .05*plx0):
            plx_ok = True
    pm0 = (number(host.get("pmra_raw", host.get("pmra"))), number(host.get("pmdec_raw", host.get("pmdec"))))
    pm1 = (number(star.get("pmra_raw", star.get("pmra"))), number(star.get("pmdec_raw", star.get("pmdec"))))
    pm_ok = pm_bad = False
    if all(math.isfinite(x) for x in (*pm0, *pm1)):
        mu0 = math.hypot(*pm0)
        dmu = math.hypot(pm1[0]-pm0[0], pm1[1]-pm0[1])
        de = math.hypot(*(0. if math.isnan(x) else x for x in (number(host.get("pmra_err")), number(host.get("pmdec_err")), number(star.get("pmra_err")), number(star.get("pmdec_err")))))
        hm = number(host.get("mass"))
        m_tot = max(2.5, 2.*(hm if math.isfinite(hm) and hm > 0 else 1.))
        dorb = .2810*math.sqrt(m_tot)*(max(plx0, .1)**1.5)/math.sqrt(max(number(star.get("sep")) if math.isfinite(number(star.get("sep"))) else 1., .5)) if math.isfinite(plx0) and plx0 > 0 else 2.
        if mu0 >= 5. and dmu <= max(3.*de, dorb) and dmu < .25*mu0:
            pm_ok = True
        elif dmu > max(5.*de, 3.*dorb, 5.):
            pm_bad = True
    if plx_bad or pm_bad:
        return False, ""
    if star.get("gaia") in resolved_ids or star.get("ID") in resolved_ids:
        return True, "Gaia DR4 resolved pair"
    if plx_ok:
        return True, "parallax and proper motion" if pm_ok else "parallax"
    if pm_ok:
        return True, "proper motion"
    return False, ""


def moved(s, year, epoch=2000.):
    d, still = (year-s.get("epoch", epoch))/3.6e6, lambda v: 0. if math.isnan(v) else v
    return (s["ra"]+still(s["pmra"])*d/math.cos(math.radians(s["dec"]))) % 360, s["dec"]+still(s["pmdec"])*d


def apart(a, b):
    return math.hypot(((a[0]-b[0]+180) % 360-180)*math.cos(math.radians(a[1])), a[1]-b[1])*3600


SAME_PLACE, LIKE = .3, .5    # arcsec and magnitudes: two entries of two catalogues that agree this well are one star, whatever their numbers say
BROKEN = 10.    # RUWE. No single star comes near it, and hardly a pair
SEEN = 18.    # Gaia is complete to magnitude 20 and more, also for the reddest star of this brightness for TESS


def should_be_seen(sep, faintest, reached):
    return faintest < SEEN and 3 < sep < reached-5


def scene(record, sky, reach):
    """The stars around the target, the target first. Catalogue entries that are no star of their own are left out, stars that only Gaia has come in."""
    cat = [read(record/"catalogues.json")]
    for names in (("tic_neighbours.csv",), ("gaia_dr4_neighbours.csv", "gaia_dr3_neighbours.csv")):    # one Gaia only: the same star can have another number in the other
        path = next((record/n for n in names if (record/n).is_file()), None)
        if path:
            with path.open(newline="", errors="replace") as f:
                cat.append(list(csv.DictReader(line for line in f if not line.startswith("#"))))
    tic, gaia = field(cat)
    need(tic, "the record has no rows of the TESS catalogue (catalogues.json, tic_neighbours.csv): the stars of the field are not known")
    named = re.findall(r"(?i)\bTIC[\s\"':_-]*([0-9]{3,})", (record/"identity.json").read_text() if (record/"identity.json").is_file() else "")
    host = next((tic[n] for n in named if n in tic), None) or min(tic.values(), key=lambda s: apart(sky, (s["ra"], s["dec"])))
    need(apart(sky, (host["ra"], host["dec"])) < 5 or host["ID"] in named, "the star of the light curves is not among the rows of the TESS catalogue")
    out, no, new, home = [], [], [], moved(host, 2000.)
    for s in tic.values():
        s["sep"] = apart(home, moved(s, 2000.))
        if s["sep"] > reach or s is host:
            continue
        if math.isnan(s["Tmag"]) or re.search("DUPLICATE|ARTIFACT", s["what"]):
            no.append(s["ID"])
        else:
            out.append(s)
    # Which entry of Gaia is which of the TESS catalogue? Each may be the partner of one only: a second star close by is a star of its own. Without proper motions
    # the same star can be some arcsec away from itself, then its brightness has to fit too.
    # Place and brightness come before the number, because a number can move to another star from one release of Gaia to the next. TIC 64599527: the companion at 1.64 arcsec has a new number in DR4, and its old one
    # belongs to a broken solution at 1.06 arcsec (RUWE 162). By number that one was the companion, and the companion itself came in a second time, as a star that only Gaia has.
    pairs, taken, named = [], {}, {s["gaia"]: s for s in [host, *out] if s["gaia"]}
    for g in gaia.values():
        at = moved(g, 2000.)
        for s in [host, *out]:
            far = apart(at, moved(s, 2000.))
            if s["gaia"] == g["who"] or far < 1.5 or far < 5 and abs(g["g"]-s["GAIAmag"]) < .5:
                same = math.isnan(g["g"]) or math.isnan(s["GAIAmag"]) or abs(g["g"]-s["GAIAmag"]) < 1
                pairs.append((not (far < SAME_PLACE and abs(g["g"]-s["GAIAmag"]) < LIKE), s["gaia"] != g["who"], not same, far, s["ID"], g["who"], s))
    for *_, who, g, s in sorted(pairs, key=lambda t: t[:6]):
        if who not in taken and g not in taken.values():
            taken[who], s["gaia"] = g, g
    from field_geometry import red_light
    reached = max((apart(home, moved(g, 2000.)) for g in gaia.values()), default=0)
    for s in [s for s in out if s["ID"] not in taken and math.isnan(s["GAIAmag"]) and should_be_seen(s["sep"], s["Tmag"], reached)]:
        no.append(s["ID"])    # only 2MASS or an old plate has it. Gaia sees stars a hundred times fainter there and has none: the glare of a bright star, or a galaxy
        out.remove(s)
    for s in [host, *out]:
        if s["ID"] in taken:
            g = gaia[taken[s["ID"]]]
            if s is not host:
                s["Tmag"] = red_light(g["g"], s["Tmag"])
            for k in ("plx", "plx_err", "pmra_raw", "pmdec_raw", "pmra_err", "pmdec_err"):
                if math.isfinite(g[k]):
                    s[k] = g[k]
    for g in gaia.values():
        at = moved(g, 2000.)
        if g["who"] in taken.values() or apart(home, at) > reach or math.isnan(g["g"]):
            continue
        s = named.get(g["who"])
        if s and s["ID"] in taken and g["ruwe"] > BROKEN and apart(at, moved(s, 2000.)) < 1.5:    # what is left of a star that has been found under its new number
            no.append(g["who"])
            continue
        x = g["bp"]-g["rp"]    # Stassun et al. (2019), equation 1; without a colour their mean offset
        t = g["g"]-.00522555*x**3+.0891337*x**2-.633923*x+.0324473 if not math.isnan(x) else g["g"]-.43
        t = red_light(g["g"], t)
        new.append(g["who"])
        out.append({**{k: math.nan for k in TIC}, "ID": g["who"], "Tmag": t, "GAIAmag": g["g"], "gaiabp": g["bp"], "gaiarp": g["rp"], "ra": at[0], "dec": at[1], "pmra": g["pmra"], "pmdec": g["pmdec"],
                    "pmra_raw": g["pmra_raw"], "pmdec_raw": g["pmdec_raw"], "pmra_err": g["pmra_err"], "pmdec_err": g["pmdec_err"], "plx": g["plx"], "plx_err": g["plx_err"], "gaia": g["who"], "what": "", "sep": apart(home, at)})
    nss_ids = _nss_pairs(cat[0])
    host["sep"], host["bound"], host["bound_why"] = 0., False, ""
    for s in out:
        s["bound"], s["bound_why"] = is_bound(host, s, nss_ids)
    return [host, *sorted(out, key=lambda s: (s["sep"], s["ID"]))], gaia, no, new


def lines(planet, stars, gaia):
    """{star: what the images of the mission say about it}. By its number first, whichever catalogue gave it. By its place only if neither the star nor the line has another partner: two stars can stand one arcsec apart."""
    rows, out = {str(n["who"]): n for n in (planet or {}).get("neighbours") or []}, {}
    for s in stars[1:]:
        n = rows.get(s["gaia"]) or rows.get(s["ID"])
        if n:
            out[s["ID"]] = n
    owned = {x for s in stars for x in (s["ID"], s["gaia"])}
    for s in stars[1:]:
        near = [(d, who) for who in rows if s["ID"] not in out and who in gaia and who not in owned and (d := apart(moved(gaia[who], 2000.), moved(s, 2000.))) < 1.5]
        if near:
            out[s["ID"]] = rows[min(near)[1]]
    return out


# What the pixels say of all stars together (where.py): how much better or worse a loss of light at the place of a neighbour fits them than one at the target. That is the evidence of the pixels for each star, without how common such eclipses are, for that is the part of
# the odds. It is only as good as its misses: of signals whose source is known to be a neighbour the pixels spoke against every neighbour in some. That share is a floor (pixels.json; .local/experiments/where/mends/floors.py).
PIXELS = json.loads(Path(__file__).with_name("pixels.json").read_text())


def by_pixels(planet, stars, gaia):
    """{star: how much more or less often it is the source than the odds alone would have it}. Giacalone et al. (2021) leave out the neighbours that the pixels clear and count the others in full. Here each counts by what the pixels say."""
    if not verdict.pixel_evidence(planet=planet)["usable"]:
        return {}
    rows = (planet or {}).get("sources") or []
    own = next((number(r.get("ln_like")) for r in rows if r.get("target")), None)
    why = next((c.get("why", "") for c in (planet or {}).get("checks") or [] if c.get("what") == "which star loses the light"), "")
    if own is None or not math.isfinite(own) or not why:
        return {}
    floor = PIXELS["place of Kepler" if "the Kepler project" in why else "pixels of K2" if "campaigns of K2" in why else "pixels of TESS"]["floor"]
    out = {}
    for who, n in lines(dict(neighbours=[r for r in rows if not r.get("target")]), stars, gaia).items():
        ln = number(n.get("ln_like"))
        if ln is not None and math.isfinite(ln):
            out[who] = math.exp(min(ln-own, 50.)) if ln > own else min(1., math.exp(ln-own)+floor)
    return out


def excluded(planet, follow, stars, gaia):
    """Which neighbours cannot make the signal, and who says so. The names are those of Gaia in one file and of the TESS catalogue in the other, so the place counts too.
    A neighbour is excluded by mission pixels only if verdict.pixel_evidence() allows it and all stars asked together do not name it before the target."""
    together = by_pixels(planet, stars, gaia)
    said, out, seen, owned = {}, {}, lines(planet, stars, gaia), {x for s in stars for x in (s["ID"], s["gaia"])}
    for o in (follow or {}).get("observations", []):
        for who in o.get("neighbours_cleared") or []:
            said[str(who)] = f"{o.get('telescope', 'a telescope on the ground')} on {o.get('date', 'an unknown date')}"
        if verdict.clears(o):
            said["*"] = f"{o.get('telescope', 'a telescope on the ground')} on {o.get('date', 'an unknown date')} saw the transit in an aperture without a neighbour"
    for s in stars[1:]:
        n = seen.get(s["ID"]) or {}
        ev = verdict.pixel_evidence(planet=planet, neighbour=n)
        if ev["can_exclude"] and (ev.get("arithmetic") or together.get(s["ID"], 0.) <= 1):
            out[s["ID"]] = ("flux budget: " if ev.get("arithmetic") else "the images of the mission: ")+n.get("why", "excluded")
            continue
        for who, why in said.items():
            if who in ("*", s["ID"], s["gaia"]) or who in gaia and who not in owned and apart(moved(gaia[who], 2000.), moved(s, 2000.)) < 1.5:
                out[s["ID"]] = why
                break
    return out


def band(name):
    """In which light an image was taken, as one of the few that the relations know. None if the name says nothing."""
    x = str(name or "").lower().replace("µ", "u")
    m = re.search(r"(?<![0-9.])([4-9][0-9]{2})(?![0-9])", x)
    if m:
        n = int(m[1])
        return "V" if n < 600 else "G" if n < 720 else "T"
    m = re.search(r"(?<![0-9])([12]\.[0-9]+)", x)
    if m:
        n = float(m[1])
        return "J" if n < 1.4 else "H" if n < 1.9 else "K"
    for pattern, b in ((r"brg|br-?gamma|kcont|\bk[sp']*\b|\bks|^k", "K"), (r"hcont|fe ?ii|\bh\b|^h", "H"), (r"jcont|\bj\b|^j", "J"), (r"tess|\bi[c']*\b|\bz[s']*\b|^i|^z", "T"), (r"\br[c']*\b|gaia|kepler|^r", "G"), (r"\bv\b|\bg'?\b|^v|vis", "V")):
        if re.search(pattern, x):
            return b
    return None


def _header_wavelength(text):
    """Explicit single-channel wavelength stated inside a contrast-curve header (e.g. dual-camera speckle)."""
    for line in text.splitlines()[:25]:
        m = re.search(r"(?i)wavelength\s*[=:]\s*([4-9][0-9]{2})\s*nm", line)
        if m:
            return f"{m[1]}nm"
    return None


def contrast(path, cut=None, *, text=None):
    """A contrast curve as TRICERATOPS needs it: to each difference in brightness one distance, from which on such a star would have been seen at every place.
    Handles standard 2-column files, multi-column AO tables (Arcsec + d_mag), 4-column annulus-center speckle tables, and hyphenated DSSI 5-sigma tables.
    A start at no distance with no contrast is no measurement and goes: a line drawn from there would claim stars inside of the image of the star itself."""
    if text is None:
        text = path.read_text(errors="replace")
    lines = text.splitlines()
    raw, col_sep, col_dm, four_col_center = [], None, None, False
    for line in lines:
        s = line.strip()
        if not s:
            continue
        low = s.lower()
        if "annulus" in low and ("center" in low or "centre" in low):
            four_col_center = True
        if col_sep is None and ("arcsec" in low) and ("d_mag" in low or "dmag" in low or "deltamag" in low):
            toks = [t.lower().strip("#,;") for t in re.split(r"[,;\s]+", s.lstrip("#")) if t.strip("#,;")]
            for idx, tok in enumerate(toks):
                if "arcsec" in tok and col_sep is None:
                    col_sep = idx
                elif tok in ("d_mag", "dmag", "deltamag", "delta_mag") and col_dm is None:
                    col_dm = idx
            continue
        if s.startswith(("#", "\\", "|", ";")):
            continue
        parts = [p for p in re.split(r"[,;\s]+", s) if p]
        # 1. Hyphenated annulus-range DSSI table: "0.05-0.30  3sig  4sig  5sig"
        m_rng = re.fullmatch(r"([0-9.]+)-([0-9.]+)", parts[0]) if len(parts) >= 4 else None
        if m_rng:
            a, b, d5 = number(m_rng[1]), number(m_rng[2]), number(parts[3])
            if not any(map(math.isnan, (a, b, d5))):
                raw.append((0.5*(a+b), d5))
            continue
        # 2. Multi-column AO table with explicit Arcsec and d_mag columns
        if col_sep is not None and col_dm is not None and len(parts) > max(col_sep, col_dm):
            sv, dv = number(parts[col_sep]), number(parts[col_dm])
            if not any(map(math.isnan, (sv, dv))):
                raw.append((sv, dv))
            continue
        nums = [number(x) for x in parts]
        if any(map(math.isnan, nums)):
            continue
        # 3. 4-column speckle table (r_in, r_out, r_center, dmag)
        if len(nums) == 4 and (four_col_center or (0 <= nums[0] < nums[2] < nums[1] and nums[3] > nums[1])):
            raw.append((nums[2], nums[3]))
        elif len(nums) >= 2:
            raw.append((nums[0], nums[1]))
    # If every finite dmag is negative (flux-ratio convention), flip the whole table once.
    if raw and all(c <= 0 for _, c in raw) and any(c < 0 for _, c in raw):
        raw = [(s, -c) for s, c in raw]
    raw = sorted(dict(raw).items())
    need(len(raw) > 2, f"{path.name} is no contrast curve")
    # Core clipping: start strictly AFTER the last non-positive point inside the core (s < 0.5"),
    # preventing unclipped AO core spikes (e.g. sep=0.0125" dmag=6.3 before negative core rows) from surviving.
    core_nonpos = [i for i, (s, c) in enumerate(raw) if s < 0.5 and c <= 0]
    start = core_nonpos[-1] + 1 if core_nonpos else 0
    rows = [(s, c) for s, c in raw[start:] if s > 0 and c > 0]
    # Keep at most one (s, 0.0) anchor just inside the first positive point if that core row had s > 0 and c == 0
    if core_nonpos and raw[core_nonpos[-1]][0] > 0 and raw[core_nonpos[-1]][1] == 0 and rows and raw[core_nonpos[-1]][0] < rows[0][0]:
        rows.insert(0, (raw[core_nonpos[-1]][0], 0.0))
    need(len(rows) > 2, f"{path.name} is no contrast curve")
    need(rows[-1][0] <= 30.0, f"{path.name} has unphysical separation {rows[-1][0]:.2f} arcsec (likely pixels, not arcsec)")
    top = max(range(len(rows)), key=lambda i: rows[i][1])
    if rows[-1][1] < rows[top][1]-.3:
        rows = rows[:top+1]    # at the edge of the image the curve falls. What lies there is not used
    if cut and rows[-1][0] > cut:
        i = next(i for i, r in enumerate(rows) if r[0] > cut)
        if i:
            (a, p), (b, q) = rows[i-1], rows[i]
            rows = rows[:i]+[(cut, p+(q-p)*(cut-a)/(b-a))]
    least, out = math.inf, []
    for s, c in reversed(rows):
        least = min(least, c)
        out.append((s, least))
    return [(s, c+1e-9*i) for i, (s, c) in enumerate(reversed(out))]


LIGHTS = dict(T="light of TESS", G="red light, by Gaia G", V="visual light", J="J", H="H", K="K")


def images(record, follow, stars=None, discover=False, *, require_accounted=False):
    """The images with a contrast curve that can be used, and a word on those that cannot."""
    out, no = [], []
    for n, i in enumerate((follow or {}).get("images") or []):
        name = " ".join(str(i[k]) for k in ("telescope", "instrument", "filter", "date") if i.get(k)) or f"image {n+1}"
        if not i.get("contrast_curve"):
            no.append(f"{name}: no contrast curve")
    allowed, refused = image_rights.accepted(record, follow, stars, discover, require_accounted=require_accounted)
    no.extend(refused)
    for i, path, text, proof in allowed:
        name = " ".join(i[k] for k in ("telescope", "instrument", "filter", "date") if i[k])
        try:
            hdr_w = _header_wavelength(text)
            b = band(hdr_w) if hdr_w else band(i.get("filter"))
            need(b or not i.get("filter"), f"the filter {i.get('filter')!r} is not known")
            may = None
            if not b:
                # Only the verified camera, never a follow-up hint, may narrow an unnamed filter.
                from observers import CAMERAS
                filters = CAMERAS.get(i["instrument"].strip().lower()) or CAMERAS.get(i["telescope"].strip().lower(), ())
                may = list(dict.fromkeys(filter(None, map(band, filters)))) or list(LIGHTS)
            prov = image_rights.citation(i)
            out.append(dict(name=name, band=b, may=may, curve=contrast(path, text=text), path=path, text=text,
                            companion=None, provenance=prov, proof=proof))
        except ValueError as exc:
            no.append(f"{name}: {exc}")
    return out, no


def places(imgs, light_):
    """The images that TRICERATOPS has a place for, what each of them may be, and a word on the others. It takes three kinds of light beside that of the mission.
    Where nobody names the filter, the odds are worked out with every one that it can be, so only one such image is used: the one that sees the faintest star."""
    known, open_ = [i for i in imgs if i["band"]], [i for i in imgs if not i["band"]]
    kinds = list(dict.fromkeys(i["band"] for i in sorted(known, key=lambda i: -i["curve"][-1][1]) if i["band"] != light_))[:len(SLOTS)]
    no = [f"{i['name']}: TRICERATOPS has no place for a fourth kind of light, and the other images see fainter stars" for i in known if i["band"] not in (light_, *kinds)]
    best = one_image(open_) if open_ else None
    if best and len(kinds) == len(SLOTS) and not set(best["may"]) <= {light_, *kinds}:
        best = None
    no += [f"{i['name']}: nobody names its filter, and "+("another such image sees fainter stars" if best else "the other images take every place that TRICERATOPS has") for i in open_ if i is not best]
    return [i for i in imgs if i is best or i["band"] in (light_, *kinds)], best["may"] if best else [None], no


# ---------------------------------------------------------------- companions that Gaia would have shown
# Without an image TRICERATOPS counts every bound star within 2.2 arcsec as possible. Gaia has looked at each of these stars for years. A companion that it cannot see apart moves the place of the light, and one star then fits badly
# (RUWE); a wider one stands in its catalogue. Wood, Mann & Kraus (2021, AJ 162, 128; MOLUSC) take companions out of a draw with the chance that they would have been noticed so. The same is done here
# with the companions that TRICERATOPS draws: its own law says how many there are at each distance (Moe & Di Stefano 2017), and each distance counts with the chance that Gaia would have shown nothing.
# But their table of RUWE claims too much: of 174 pairs that images have seen between .05 and .7 arcsec, up to 3.5 mag fainter, 20 stand in Gaia as faultless single stars, and the table excludes nearly all of them "with 95 to 100 per cent" (TOI-612: .17
# arcsec, 1.5 mag, RUWE .94). So the chance is measured here, on pairs of published surveys that two telescopes or two nights saw (a third was seen once, and some of those do not exist: a deeper image refutes 9): how often does a pair of this distance and contrast look like one star, against how often a single star does (unseen.json, `pairs`)? The numbers of that law are uncertain, and the
# chance is averaged over what they may be. It holds for DR3. DR4 has more years and more transits, so its RUWE is not used here.
ORBITS = True    # used where the record has the file
# The pictures (pictures.py) are told and not counted. On 63 false signals and 41 planets the path alone let 3 and 40 through, path and pictures 3 and 39 (.local/experiments/orbits, PLAN.md): a use for the odds could not be shown.
FARTHEST = 99.    # arcsec: no limit from this side
TURNS = 4000    # orbits seen from everywhere, for the distance on the sky of a companion on an orbit of a given size


def gaia_limits(record, way="pairs"):
    """(what the odds are told, the words for it) or (None, why not). way: "pairs", the law measured on pairs, or "molusc", the tables of Wood et al., only for comparison."""
    star = ((read(Path(record)/"catalogues.json") or {}).get("gaia_dr3") or {}).get("star") or {}
    ruwe, g, plx = (number(star.get(k)) for k in ("ruwe", "phot_g_mean_mag", "parallax"))
    if not (ruwe and ruwe == ruwe and g == g and plx == plx and plx > 0):
        return None, "Gaia DR3 gives no RUWE, brightness or parallax of the star"
    if number(star.get("astrometric_params_solved")) != 31 or not 3.6 <= g <= 21.:    # as MOLUSC asks it
        return None, "Gaia DR3 did not solve place, motion and parallax of the star with a known colour, or it is too bright, and the calibration of its RUWE does not hold then"
    limit = json.loads(Path(__file__).with_name("unseen.json").read_text())["pairs"]
    if way == "pairs":
        if ruwe > limit["ruwe_up_to"]:
            return None, f"RUWE {ruwe:.2f} in Gaia DR3: the star does not look like a single one"
        return dict(way="pairs"), f"in Gaia DR3 it looks like a single star (five parameters solved, RUWE {ruwe:.2f}). Of {limit['pairs']+limit.get('close_pairs', 0)} pairs that images have seen twice, {limit['hidden']} look like that too, most of them wide and faint. Each bound companion that is drawn counts with the chance that a pair of its distance and contrast does (principle: Wood et al. 2021; numbers measured on published surveys)"
    return dict(way="molusc", ruwe=ruwe, g=g), f"RUWE {ruwe:.2f} in Gaia DR3 and the stars that Gaia lists apart, after Wood et al. (2021): each distance of a bound companion counts with the chance that Gaia would have shown nothing"


def from_pictures(record):
    """(how much each companion counts, the words for it) out of the pictures of Gaia DR4 (pictures.py), or (None, why not)."""
    import pictures
    files = sorted(Path(record).glob("**/gaia_dr4_epoch_image*.fits"))
    if not files:
        return None, "the pictures of Gaia DR4 are not in the record"
    try:
        got = pictures.look(files[0])
    except (ValueError, OSError, KeyError, IndexError) as exc:    # IndexError: too few windows are left of every kind
        return None, f"the pictures of Gaia DR4 cannot be used: {exc}"
    ok, words = pictures.quiet(got)
    if not ok:
        return None, f"in the pictures of Gaia DR4 {words}"
    return pictures.table(got), f"in {got['windows']} windows of {got['passages']} passages of Gaia DR4 {words}"


def from_orbits(record, mass, parallax):
    """(how much each companion closer than .06 arcsec counts, the words for it) out of the path of the star in Gaia DR4 (orbits.py), or (None, why not)."""
    import orbits
    files = sorted(Path(record).glob("**/gaia_dr4_epoch_astrometry*.fits*"))
    if not files:
        return None, "the path of the star in Gaia DR4 is not in the record"
    try:
        t = orbits.table(orbits.read(files[0]), mass, parallax)
    except (ValueError, OSError, KeyError) as exc:
        return None, f"the path of the star in Gaia DR4 cannot be used: {exc}"
    (P, fainter), times = orbits.best(t)
    return t, f"{t['passages']} passages of Gaia DR4 follow the "+(f"path of a pair: a companion of about {P/365.25:.0f} years, {fainter:.1f} mag fainter, fits {times:.3g} times better than none" if times > 100 else "path of a single star")+"; each bound companion closer than .06 arcsec counts by how well that path fits it"


def by_orbits(t, sizes, fainter):
    """(share of the orbits of each size that stand closer than .06 arcsec, how much a companion there counts, whether the table reaches there), for sizes in arcsec.
    The law of TRICERATOPS is one of periods. It ties the size to them by the mass of the star alone, and by 1 sun for every lighter star (priors.py): so it is undone here. How large the orbit really is, with both masses, stands in the table."""
    import numpy as np
    from scipy.interpolate import RegularGridInterpolator
    days, fainter = np.sqrt((sizes*1000/t["parallax"])**3/max(t["mass"], 1.))*365.25, np.asarray(fainter, float)
    reaches = ((days >= t["period"][0]*(1-1e-9)) & (days <= t["period"][-1]*(1+1e-9)))[:, None] & (fainter <= t["fainter"][-1]+1e-9)[None, :]
    x, m = np.meshgrid(np.log(np.clip(days, t["period"][0], t["period"][-1])), np.clip(fainter, t["fainter"][0], t["fainter"][-1]), indexing="ij")
    read_ = lambda v: RegularGridInterpolator((np.log(t["period"]), t["fainter"]), v)(np.stack([x, m], -1))
    c = np.maximum(np.array(t["counts"], float), 1e-12)
    if "floor_up_to" in t and "floor_value" in t:
        up, val = np.asarray(t["floor_up_to"], float), np.asarray(t["floor_value"], float)
        fl_at = lambda p: np.where((k := np.searchsorted(up, p, side="left")) < len(val), val[np.minimum(k, len(val)-1)], 1.)[:, None]
        fl_grid, fl_days = fl_at(t["period"]), fl_at(days)
    else:
        fl_grid = fl_days = t["floor"]
    c = np.where(c < 1, np.minimum(1., c+fl_grid), c)    # known companions that the path speaks against, although they are there: that share is never taken out
    got = np.maximum(np.exp(read_(np.log(c))), fl_days)
    return read_(np.array(t["share"], float)), np.where(reaches, got, 1.), reaches


def beyond_orbits(t, sizes, fainter, fine, c):
    """Mean survival probability (1 - shown) outside t['near'] (.06 arcsec) using ONE consistent projection: orbits.places (Moe & Di Stefano eccentricities and both masses M1 + m2)."""
    import numpy as np
    import orbits
    days = np.sqrt((sizes*1000/t["parallax"])**3/max(t["mass"], 1.))*365.25
    in_p = (days >= t["period"][0]*(1-1e-9)) & (days <= t["period"][-1]*(1+1e-9))
    in_f = fainter <= t["fainter"][-1]+1e-9
    beyond = np.ones((len(sizes), len(fainter)))
    if not (in_p.any() and in_f.any()):
        return beyond
    f_use = fainter[in_f]
    m2 = np.array([orbits.companion(t["mass"], float(f))[0] for f in f_use])
    wmask = fine >= t["near"]
    fine_w = fine[wmask]
    surv_grid = 1.-c[wmask][:, in_f]
    log_edges = np.r_[np.log(fine_w)-1e-9, np.log(fine_w[-1])+1]
    cols = np.arange(len(f_use))[None, :]
    rng = np.random.default_rng(20261228)
    for i in np.nonzero(in_p)[0]:
        _, _, far = orbits.places(float(days[i]), TURNS, rng, np.empty(0))
        whole = ((t["mass"]+m2)*(days[i]/365.25)**2)**(1/3)*t["parallax"]/1000.
        sep = np.outer(far, whole)
        wide = sep >= t["near"]
        idx = np.clip(np.searchsorted(log_edges, np.log(np.clip(sep, fine_w[0], fine_w[-1])), side="right")-1, 0, len(fine_w)-1)
        n_wide = wide.sum(0)
        beyond[i, in_f] = np.where(n_wide > 0, (surv_grid[idx, cols]*wide).sum(0)/np.maximum(n_wide, 1), 1.)
    return beyond


def by_pictures(t, far, fainter):
    """The number of the table for every pair of a distance and a contrast; 1 where the pictures say nothing."""
    import numpy as np
    from scipy.interpolate import RegularGridInterpolator
    x, m = np.meshgrid(np.log(np.maximum(far, 1e-9)), np.clip(np.asarray(fainter, float), t["fainter"][0], t["fainter"][-1]), indexing="ij")
    got = np.exp(RegularGridInterpolator((np.log(t["arcsec"]), t["fainter"]), np.log(np.maximum(np.array(t["counts"]), 1e-12)), bounds_error=False, fill_value=0.)(np.stack([x, m], -1)))
    return np.where(np.asarray(fainter, float)[None, :] > t["fainter"][-1], 1., got)


def on_the_sky():
    """Distance on the sky over the size of the orbit: orbits seen from any side at any time, with every eccentricity equally often, as Wood et al. draw those of more than 1000 days. The same numbers each time."""
    import numpy as np
    rng = np.random.default_rng(20210616)
    e, m, w, c = (rng.random(TURNS) for _ in range(4))
    m, w, E = 2*np.pi*m, 2*np.pi*w, 2*np.pi*m
    E = m+e*np.sin(m)
    for _ in range(200):
        E = E-(E-e*np.sin(E)-m)/(1-e*np.cos(E))*.7
    f = 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
    return (1-e*np.cos(E))*np.sqrt(np.sin(f+w)**2+np.cos(f+w)**2*c**2)


def looks_single(far, fainter):
    """The chance that a pair looks like one star in Gaia DR3, over the same chance for a star that images saw single: `far` arcsec, `fainter` magnitudes fainter in red light (arrays, every pair of them). Up to 1.
    One smooth logistic law (posterior mean over its uncertain parameters) holds across the whole measured range from_arcsec to to_arcsec, with no separate close constant."""
    import numpy as np
    from scipy.special import expit
    t = json.loads(Path(__file__).with_name("unseen.json").read_text())["pairs"]
    v, C, (at, w) = np.array(t["numbers"]), np.array(t["covariance"]), np.polynomial.hermite_e.hermegauss(40)
    x, m = np.meshgrid(np.log(np.clip(far, t["from_arcsec"], None)/.5), np.asarray(fainter, float), indexing="ij")
    X = np.stack([np.ones_like(x), x, x*x, m, x*m], -1)
    middle, wide = X@v, np.sqrt(np.einsum("...i,ij,...j", X, C, X))
    share = (expit(middle[..., None]+wide[..., None]*at)@w)/w.sum()
    return np.where((far[:, None] < t["from_arcsec"]) | (far[:, None] > t["to_arcsec"]), 1., np.minimum(share/t["single"], 1.))


def shown(told, far, fainter):
    """The chance that Gaia would have shown a companion at `far` arcsec on the sky that is `fainter` magnitudes fainter (arrays, every pair of them): in red light for the law of the pairs, in G for the tables of MOLUSC."""
    import numpy as np
    if told["way"] == "pairs":
        plain = np.ones((len(far), len(fainter))) if told.get("only_pictures") else looks_single(far, fainter)
        if not told.get("pictures"):
            return 1-plain
        # Of the pairs that images have seen the pictures miss a share, and those look like one star in the astrometry too: it is a floor for both facts together
        return 1-np.minimum(plain, plain*by_pictures(told["pictures"], far, fainter)+told["pictures"]["floor"])
    from scipy.interpolate import RegularGridInterpolator
    from scipy.stats import halfnorm
    t = json.loads(Path(__file__).with_name("unseen.json").read_text())
    r, x, g = t["ruwe"], np.log10(np.maximum(far, 1e-9)*1000), np.asarray(fainter, float)
    at = np.stack(np.meshgrid(x, g, indexing="ij"), -1)
    read_ = lambda k: RegularGridInterpolator((r["delta_g"], r["log10_mas"]), np.array(r[k]), bounds_error=False, fill_value=np.nan)(at[..., ::-1])
    like, wide = 10**read_("log10_ruwe"), 10**read_("sigma")
    moved_ = np.where(np.isfinite(like) & (like > told["ruwe"]), halfnorm.cdf(like, loc=told["ruwe"], scale=wide), 0.)    # as the code of MOLUSC has it. Outside of the calibration nothing is taken out
    i, faintest = t["images"], t["complete_to_g"]-told["g"]
    apart_ = np.zeros_like(moved_)
    for k, share in enumerate(i["shares"]):
        limit = np.interp(far*1000, i["mas"], [min(row[k], max(faintest, 0.)) for row in i["delta_g"]], left=0.)
        apart_ = np.maximum(apart_, np.where((limit[:, None] > 0) & (g[None, :] <= limit[:, None]), share, 0.))
    apart_ = np.where((far[:, None]*1000 >= t["complete_from_mas"]) & (g[None, :] <= faintest), 1., apart_)
    return 1-(1-moved_)*(1-apart_)


_UNSEEN_BASE = None


def _unseen_base():
    """Constant Unseen geometry & Gaia DR3 pairs-law grid, computed once (and shared via CoW from forkserver)."""
    global _UNSEEN_BASE
    if _UNSEEN_BASE is None:
        import numpy as np
        sky = on_the_sky()
        edges = np.r_[1e-4, np.geomspace(.003, FARTHEST, 320)]
        fainter = np.arange(0., 25.01, .1)
        middle = np.sqrt(edges[1:]*edges[:-1])
        fine = np.geomspace(1e-5, 4*FARTHEST, 900)
        share = np.stack([np.histogram(np.log(np.clip(m*sky, fine[0], fine[-1])), np.r_[np.log(fine)-1e-9, np.log(fine[-1])+1])[0]/len(sky) for m in middle])
        pairs_c = 1.-looks_single(fine, fainter)
        pairs_hidden = 1.-share@pairs_c
        _UNSEEN_BASE = (sky, edges, fainter, middle, fine, share, pairs_c, pairs_hidden)
    return _UNSEEN_BASE


class Unseen:
    """The law of TRICERATOPS for bound companions, without those that Gaia would have shown. It is put into the place of the original for one run and taken out after it."""

    def __init__(self, told, pre=None):
        import numpy as np
        sky, edges, fainter, middle, fine, share, pairs_c, pairs_hidden = _unseen_base()
        self.told, self.sky, self.drawn, self.tables = told, sky, None, {}
        self.edges, self.fainter = edges, fainter
        if pre is not None:
            self.hidden, self.scale = pre
            return
        if told["way"] == "pairs" and not told.get("pictures") and not told.get("only_pictures"):
            c, self.hidden = pairs_c, pairs_hidden
        else:
            c = shown(told, fine, self.fainter)
            self.hidden = 1-share@c
        if told.get("orbits"):    # closer than .06 arcsec the path of the star decides, and only it. Both sides of .06 arcsec use the same orbits.places projection (Moe & Di Stefano eccentricities and M1 + m2)
            near, counts, reaches = by_orbits(told["orbits"], middle, self.fainter)
            beyond = beyond_orbits(told["orbits"], middle, self.fainter, fine, c)
            self.hidden = np.where(reaches, near*counts+(1-near)*beyond, self.hidden)    # where the path was not tested all stays as without it
        self.scale = max(1., float(np.nanmax(self.hidden))) if self.hidden.size else 1.    # TRICERATOPS clips lnprior_bound <= 0; law() divides by scale and shares() applies the exact likelihood ratio across all causes

    def export(self):
        return (self.hidden, self.scale)

    def limits(self, old):
        def limiting_separation(delta_mags, files):
            self.drawn = delta_mags[-1]    # the last one is the curve that says nothing: how much fainter each drawn companion is
            return old(delta_mags, files)
        return limiting_separation

    def law(self, old):
        import numpy as np

        def bound(M_s, plx, seps):
            key = (id(old), float(M_s), float(plx))
            if key not in self.tables:
                whole = np.clip(np.nan_to_num(np.exp(old(M_s, plx, self.edges.copy()))), 0., 1.)
                self.tables[key] = np.vstack([np.zeros(len(self.fainter)), np.cumsum(np.maximum(np.diff(whole), 0.)[:, None]*(self.hidden/self.scale), 0)])
            table = self.tables[key]
            j = np.clip(np.rint(self.drawn/(self.fainter[1]-self.fainter[0])).astype(int), 0, len(self.fainter)-1)
            x = np.interp(np.log(np.clip(seps, self.edges[0], self.edges[-1])), np.log(self.edges), np.arange(len(self.edges)))
            k = np.minimum(x.astype(int), len(self.edges)-2)
            with np.errstate(divide="ignore"):
                return np.log((1-(x-k))*table[k, j]+(x-k)*table[k+1, j])
        return bound

    def __enter__(self):
        _, self.ml, _ = loaded()
        self.kept = {k: getattr(self.ml, k) for k in ("limiting_separation", "lnprior_bound_TP", "lnprior_bound_EB")}
        self.ml.limiting_separation = self.limits(self.kept["limiting_separation"])
        for k in ("lnprior_bound_TP", "lnprior_bound_EB"):
            setattr(self.ml, k, self.law(self.kept[k]))

    def __exit__(self, *a):
        for k, v in self.kept.items():
            setattr(self.ml, k, v)


def with_gaia(job):
    """The curves of a run, and one behind them that says nothing by itself: it only makes TRICERATOPS work out how much fainter each drawn companion is, in the light of the mission or in G. Its distance is the 2.2 arcsec that TRICERATOPS takes without an image, and none beside an image."""
    if not job.get("unseen"):
        return job
    edge = FARTHEST if job["curves"] else BLIND
    return {**job, "curves": [*job["curves"], dict(band=job["light"] if job["unseen"]["way"] == "pairs" else "G", curve=[(edge, .001), (edge+1e-6, 40.)])]}


# ---------------------------------------------------------------- the folded light curve

def orbit(planet, chain):
    """The measured planet in the words of measure.py."""
    o = dict(period=value(planet, "period"), epoch=value(planet, "epoch"), hours=value(planet, "duration"), k=value(planet, "radius_ratio"), b=value(planet, "impact_parameter"), a=value(planet, "orbit_over_star"))
    lacks = [k for k, v in o.items() if v is None]
    need(not lacks, f"the measured planet has no {', '.join(lacks)}")
    why = complete.no_fit_table(planet, chain)
    need(not why, f"{chain.name}: {why}")
    o.update(u1=.35, u2=.25)    # a signal too weak for a fit
    if chain.is_file():
        with chain.open(newline="") as f:
            rows = list(csv.DictReader(f))
        for u in ("u1", "u2"):
            if rows and u in rows[0]:
                o[u] = statistics.median(float(r[u]) for r in rows)
    return o


def bins(x, y, w, count=BINS, weighted=False):
    """Points of equal weight. TRICERATOPS takes one error for all points, so each point has to be equally good. Few points stay as they are."""
    import numpy as np
    i = np.argsort(x, kind="stable")
    x, y, w = x[i], y[i], w[i]
    if weighted:
        # A near-zero weight must never become a point with the same
        # uncertainty as a whole bin, even in a sparse light curve.
        count = min(count, int(w.sum()/w.max()))
        need(count >= 2, "too little effective coverage to fold the weighted transits")
    elif len(x) <= 1.5*count:
        return x, y, math.sqrt(float(np.mean(1/w))), 0.
    at = np.minimum(((np.cumsum(w)-w/2)/w.sum()*count).astype(int), count-1)
    s = np.bincount(at, w, count)
    full = s > 0
    mean = lambda v: np.bincount(at, w*v, count)[full]/s[full]
    return mean(x), mean(y), math.sqrt(float(np.mean(1/s[full]))), float(np.median(np.diff(mean(x))))


def worse(sectors):
    """By how much the error of the whole curve grows if every trend had been drawn one step simpler or finer than it was, where that is noisier.
    A trend that the measurement found much too stiff is no reasonable choice: one restless sector of TOI-1063 had 5.5 times the noise that way, and all others would have had to bear it."""
    now = then = 0.
    for s, weight in sectors:
        used, by, order = s.get("noise_factor") or 1., {int(k): v for k, v in (s.get("noise_factor_by_polynomial") or {}).items() if v}, int(s.get("polynomial") or 2)
        now, then = now+weight, then+weight*(used/max([used]+[by[k] for k in (order-1, order+1) if k in by]))**2
    return math.sqrt(now/then) if then else 1.


def present(x, y, w, days, deep, m, due):
    """Is the transit in the light curve that the odds are worked out for? The middle of it has to be there, and as deep as it was measured. Whatever took it away, no odds are given then."""
    import numpy as np
    inside = np.abs(x) < .3*days
    need(inside.sum() >= .4*due, f"only {inside.sum()} of {due:.0f} measurements in the middle of the transits are left in the light curve, so it does not show the signal that was measured")
    seen, sure = float(np.sum(w[inside]*(1-y[inside])*m[inside])/np.sum(w[inside]*m[inside]**2)), float(np.sum(w[inside]*m[inside]**2))**-.5
    need(-max(.35*deep, 4*sure) < seen-deep < max(deep, 4*sure), f"the light curve for the odds shows a dip of {1e6*seen:.0f} ppm, and {1e6*deep:.0f} were measured")


def other_periods(sectors, planet, o, deep, beside=0.):
    """The periods that two or three transits leave (measure.other_periods), from the times that the record has."""
    import measure
    planet = verdict.measured_times(planet)
    seen = {t["n"]: t["expected_bjd"]+(t.get("late_min") or 0)/1440 for t in planet.get("transits", []) if t.get("state") == "kept"}
    return measure.other_periods([s for s in sectors if s.white and len(s.t)], seen.values(), o, deep, beside)    # fold has given them their noise


def weighed(periods):
    """How much each of the left periods counts: as the power -8/3 of the period, for a long one is rarely seen twice and rarely crosses the star (Kipping 2018, used by Osborn et al. 2022 for planets with two
    transits). That the length of the dip speaks against long ones too is not counted. Gives the period up to which 95 per cent lie, and their exact share."""
    total, so_far = sum(p**(-8/3) for p in periods), 0.
    for p in sorted(periods):
        so_far += p**(-8/3)/total
        if so_far >= .95:
            return p, so_far


def fold(sectors, planet, o):
    """All used transits on top of each other. The polynomial under each is fitted beside the measured transit, so it takes nothing of it away."""
    import measure
    import numpy as np
    known = {s["name"]: s for s in planet.get("sectors", [])}
    days, deep, xs, ys, ws, cads = o["hours"]/24, measure.middle(o), [], [], [], []
    mixture = planet.get("dip_mixture")
    if mixture:
        need(mixture["depth_mean_ppm"] > 0, "no positive common depth")
        deep = 1e-6*mixture["depth_mean_ppm"]
    here = {}
    for sec in sectors:
        k = known.get(sec.name)
        if k and k.get("white_ppm"):
            sec.white, sec.beta, sec.order = k["white_ppm"]*1e-6, k.get("noise_factor") or 1., int(k.get("polynomial") or 2)
            here[sec.name] = sec
    used = [t for t in planet.get("transits", []) if t.get("state") in ("kept", "half") and t.get("sector") in here]    # as in the joint fit
    lost = len([t for t in planet.get("transits", []) if t.get("state") in ("kept", "half")])-len(used)
    need(used, "no transit of the measured planet is in the light curves of the record")
    for t in used:
        sec = here[t["sector"]]
        i, x, q = measure.cut(sec, t["expected_bjd"], days, sec.order)
        y = sec.y[i]/np.median(sec.y[i])
        m = measure.shape(x, sec.cad, o)[0]
        under = q@(q.T@(y+deep*m))
        flat, near = y/under, np.abs(x) <= WIDTH*days
        xs.append(x[near]), ys.append(flat[near])
        weight = (sec.white*sec.beta)**-2
        if mixture:
            # Half events have no single depth. Leave them in with their
            # original noise and expose their count in the sensitivity run.
            weight *= t.get("dip_weight", 1.)
        ws.append(np.full(int(near.sum()), weight)), cads.append(np.full(int(near.sum()), sec.cad**2))
    x, y, w, c = map(np.concatenate, (xs, ys, ws, cads))
    if mixture:
        need(np.isfinite(w).all() and (w >= 0).all() and w[np.abs(x) < .3*days].sum() > 0,
             "no reliable light at transit centre for the odds")
    present(x, y, w, days, deep, measure.shape(x, float(np.median([here[t["sector"]].cad for t in used])), o)[0], sum(.6*days/here[t["sector"]].cad for t in used))
    if mixture:
        t, f, err, wide = bins(x[w > 0], y[w > 0], w[w > 0], weighted=True)
    else:
        t, f, err, wide = bins(x, y, w)
    exposure = math.sqrt(float(np.average(c, weights=w))+wide**2)
    away = np.abs(t) > .6*days
    found = float(np.sqrt(np.mean((f[away]-f[away].mean())**2)*away.sum()/max(away.sum()-1, 1)))/err if away.sum() > 5 else 1.
    more = found if found > 1+2/math.sqrt(2*max(away.sum(), 1)) else 1.
    names = sorted({t["sector"] for t in used}, key=list(here).index)
    return dict(time=t, flux=f, err=err*more, exposure=exposure, nsamples=min(20, max(5, math.ceil(60*exposure/days))), transits=len(used), lost=lost, sectors=names, scatter=found, enlarged=more, depth=deep,
                factor=worse([(known[n], sum(float(w_.sum()) for w_, t_ in zip(ws, used) if t_["sector"] == n)) for n in names]))


def area(said, x, y):
    """Which pixels QLP has summed, by the words of the file: a circle, '2.5:4.0:3.0' with its radius first, or since 2025 a square, '3x3 square'. x and y are the distances from the star in pixels."""
    import numpy as np
    m = re.fullmatch(r"\s*(\d+)x(\d+) square\s*", said)
    if m:
        return (np.abs(x) <= int(m[1])/2) & (np.abs(y) <= int(m[2])/2)
    m = re.match(r"\s*(\d+(?:\.\d+)?)(?::|\s*$)", said)
    need(m, f"the file calls its aperture {said!r}, and nobody has told this program what that is")
    return np.hypot(x, y) <= float(m[1])


def apertures(sectors, record, stars):
    """The pixels that each used light curve was summed over, and where every star stood in that image, with its proper motion."""
    import numpy as np
    from astropy.io import fits
    from astropy.wcs import WCS
    pixels = {}
    if any(s.kind in ("EVEREST", "K2SFF") for s in sectors):
        for p in sorted((record/"data").rglob("*targ.fits*")):
            with fits.open(p) as h:
                pixels[h[0].header.get("CAMPAIGN")] = p
    out = []
    for sec in sectors:
        year = 2000+(float(np.median(sec.t))-2451545)/365.25
        if sec.kind == "QLP":    # a circle or a square around the star, in the full image. How the image was turned is not in the file. For a circle that matters little
            with fits.open(sec.file) as h:
                said = str(h[1].header.get("BESTAP", "3.0"))
            (ra, dec), middle = moved(stars[0], year), 9.
            at = np.array([(middle-((a-ra+180) % 360-180)*math.cos(math.radians(dec))*3600/20.25, middle+(b-dec)*3600/20.25) for a, b in (moved(s, year) for s in stars)], float)
            i, j = np.meshgrid(np.arange(19), np.arange(19))
            inside = area(said, i-middle, j-middle)
            out.append((np.column_stack([i[inside], j[inside]]), at))
            continue
        path = sec.file if sec.kind in ("SPOC", "Kepler") else pixels.get(sec.no)
        need(path, f"no pixel file for {sec.name}: which pixels were summed and where the neighbours stood is not known")
        with fits.open(path) as h, warnings.catch_warnings():
            warnings.simplefilter("ignore")
            inside, wcs = (np.asarray(h[2].data).astype(int) & 2) > 0, WCS(h[2].header)
        if sec.kind == "EVEREST":    # this light curve has an aperture of its own, on the same pixels
            with fits.open(sec.file) as h:
                own = next((np.asarray(x.data) for x in h if x.data is not None and "APERTURE" in x.name.upper() and np.shape(x.data) == inside.shape), None)
            inside = own > 0 if own is not None else inside
        need(inside.any(), f"the aperture of {sec.name} is empty")
        at = np.array([wcs.all_world2pix(*moved(s, year), 0) for s in stars], float)
        rows, columns = np.nonzero(inside)
        out.append((np.column_stack([columns, rows]), at))
    return out


# ---------------------------------------------------------------- TRICERATOPS

class _LazyAttr:
    """Transparent lazy proxy for unused top-level TRICERATOPS imports (plotting, archive clients, etc.)."""
    def __init__(self, mod_name, attr_name):
        self._m, self._a = mod_name, attr_name

    def _real(self):
        return getattr(importlib.import_module(self._m), self._a)

    def __call__(self, *a, **k):
        return self._real()(*a, **k)

    def __getattr__(self, name):
        if name.startswith("__") and name.endswith("__"):
            raise AttributeError(name)
        return getattr(self._real(), name)


class _LazyQuadraticModel:
    """Defers importing PyTransit/Numba until plain TRICERATOPS scoring or a spot-check actually uses it."""
    def __init__(self, *a, **k):
        self._args, self._kwargs, self._obj = a, k, None

    def _ensure(self):
        if self._obj is None:
            from pytransit import QuadraticModel
            self._obj = QuadraticModel(*self._args, **self._kwargs)
        return self._obj

    def __getattr__(self, name):
        if name.startswith("__") and name.endswith("__"):
            raise AttributeError(name)
        return getattr(self._ensure(), name)


class _LazyMod(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__") and name.endswith("__"):
            raise AttributeError(name)
        if self.__name__ == "pytransit" and name == "QuadraticModel":
            return _LazyQuadraticModel
        return _LazyAttr(self.__name__, name)


_UNUSED_TRICERATOPS_DEPS = (
    "lightkurve",
    "astroquery", "astroquery.mast", "astroquery.vizier",
    "matplotlib", "matplotlib.pyplot", "matplotlib.font_manager",
    "mpl_toolkits", "mpl_toolkits.axes_grid1", "mpl_toolkits.axes_grid1.anchored_artists",
    "mechanicalsoup", "bs4", "pytransit",
    "astropy.coordinates", "astropy.wcs", "astropy.wcs.utils",
)


@contextlib.contextmanager
def _lazy_triceratops_imports():
    """Skip importing heavy packages TRICERATOPS imports at module load time that workers never use."""
    if "triceratops.triceratops" in sys.modules:
        yield
        return
    added = []
    for name in _UNUSED_TRICERATOPS_DEPS:
        if name not in sys.modules:
            mod = _LazyMod(name)
            mod.__path__ = []
            mod.__spec__ = importlib.machinery.ModuleSpec(name, None, is_package=True)
            sys.modules[name] = mod
            added.append(name)
    try:
        yield
    finally:
        for name in added:
            if isinstance(sys.modules.get(name), _LazyMod):
                del sys.modules[name]


def loaded():
    """TRICERATOPS with a faster way to score, and nothing else changed. A place in its code that is not found as expected is left as it is."""
    import numpy as np
    for name, kind in (("int", int), ("float", float), ("bool", bool)):    # its transit model asks an old NumPy for these
        name in np.__dict__ or setattr(np, name, kind)
    warnings.simplefilter("ignore")
    with _lazy_triceratops_imports():
        import triceratops.likelihoods as tl
        import triceratops.marginal_likelihoods as ml
        import triceratops.triceratops as tr
    if not hasattr(ml, "_changed"):
        # The limb darkening of a million companions was looked up one by one, in a table of a hundred rows.
        slow = re.compile(r"( +)for i, \(comp_Teff, comp_logg\) in enumerate\(\n\s+zip\(rounded_Teffs_comp, rounded_loggs_comp\)\n\s+\):\n.*\n.*u1s_at_Z\[mask\]\.item\(\), u2s_at_Z\[mask\]\.item\(\)\n")
        text, n = slow.subn(r"\1u1s_comp, u2s_comp = _table(rounded_Teffs_comp, rounded_loggs_comp, Teffs_at_Z, loggs_at_Z, u1s_at_Z, u2s_at_Z)\n", inspect.getsource(ml))
        ml._table = table
        exec(compile(text, ml.__file__, "exec"), ml.__dict__)
        ml.lnL_TP_p, ml.lnL_EB_p = planets, binaries
        ml.lnL_EB_twin_p = lambda *a, **k: binaries(*a, twin=True, **k)
        ml._changed, ml._flux, ml._ecc = n, ml.flux_relation, ml.sample_ecc
        ml._fast, ml._fast_why, ml._fast_tried, ml._fast_disabled = None, "", False, False
        for name in dir(ml):
            if name.startswith("lnZ_"):
                setattr(tr, name, getattr(ml, name))
    if not _plain_requested() and not getattr(ml, "_fast_tried", False):
        _ensure_fast(tr, ml)
    return tr, ml, tl


_WARNED = set()


class SpotMismatch(Exception):
    """Raised when a spot-check mismatch or kernel fault/load failure triggers a full plain rerun of one signal."""


def _split_scorer(scorer):
    """Return (tag, reason) for a scorer string like 'plain_mismatch: ...', stripping any repeated tag prefix."""
    if not scorer:
        return "", ""
    s = str(scorer).strip()
    tag, sep, rest = s.partition(":")
    tag, rest = tag.strip(), rest.strip()
    while sep and rest.startswith(f"{tag}:"):
        rest = rest[len(tag)+1:].strip()
    return tag, rest


def _scorer_kind(scorer):
    """Canonical scorer family ('fast' or 'plain'), or None if unrecorded (legacy table)."""
    tag, _ = _split_scorer(scorer)
    if not tag:
        return None
    if tag.startswith("fast"):
        return "fast"
    if tag.startswith("plain"):
        return "plain"
    return tag


def _is_plain_restart(scorer):
    """True when a trial row's scorer means fast scoring differed or failed and this signal must run in plain."""
    return _split_scorer(scorer)[0] in ("plain_mismatch", "plain_fallback")


def _want_scorer(plain_reason=None):
    """Which scorer ('plain' or 'fast') this process intends to run for a signal."""
    return "plain" if (_plain_requested() or plain_reason) else "fast"


def trials_scorer(source, where=None, keys=None, old=None, want=None):
    """Single source of truth for which scorer ('fast', 'plain', or None) a file or set of trials belongs to.

    `source` is either a Path to a trials/ahead CSV (reads its rows + evidence sidecar, restricted to `keys`
    when given, or checking each key independently when `keys is None`) or an iterable of scorer strings.
    Returns (kind, restart_reason), refusing with ValueError if trials mix 'fast' and 'plain' or belong to
    the other scorer than `want` (unless `restart_reason` already moved the signal to plain).
    """
    def check(scorers, label):
        kinds, why = set(), None
        for sc in scorers:
            if not sc:
                continue
            k = _scorer_kind(sc)
            if k:
                kinds.add(k)
            if _is_plain_restart(sc) and not why:
                why = sc
        need(len(kinds) <= 1, f"{label} mixes trials from two scorers ({', '.join(sorted(kinds))}); remove it and re-run")
        kind = next(iter(kinds), None)
        if want and kind and kind != want and not (why and kind == "plain"):
            need(False, f"refusing to mix {kind} trials with {want} TRICERATOPS in {label}: remove stale trials or run with one scorer")
        return kind, why

    if not isinstance(source, (str, os.PathLike)):
        return check(source, where or "trials")
    path = Path(source)
    label = where or path.name
    if not path.is_file():
        return None, None
    key_set = {keys} if isinstance(keys, str) else set(keys) if keys is not None else None
    ev = _evidence_path(path)
    has_ev = ev.is_file()
    ev_keys = _read_evidence_keys(ev) if has_ev else {}
    ev_sc = _read_scorers(ev, old)
    by_key = collections.defaultdict(list)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if not whole(r):
                continue
            seed = int(r["seed"])
            k = r.get("key") or (ev_keys.get((r.get("run"), seed)) if has_ev else (old.get(r.get("run")) if old else None))
            if not k or (key_set is not None and k not in key_set):
                continue
            sc = (r.get("scorer") or ev_sc.get((k, seed)) or "").strip()
            if sc:
                by_key[k].append(sc)
    if key_set is None:
        for k, scs in by_key.items():
            check(scs, f"{label} (key {k})")
        return None, None
    return check([sc for scs in by_key.values() for sc in scs], label)


def _set_plain_env():
    """Pool initializer used when restarting a signal in plain TRICERATOPS mode across all workers."""
    os.environ["AUTOLAB_PLAIN"] = "1"


def _plain_requested():
    v = os.environ.get("AUTOLAB_PLAIN", "")
    return bool(v and v != "0")


def _warn_once(msg):
    if msg not in _WARNED:
        _WARNED.add(msg)
        print(f"WARNING: {msg}", file=sys.stderr, flush=True)


def _ensure_fast(tr, ml):
    """Load fpp_fast + fpp_kernels.c once per process. Never falls back silently: stores exact reason in ml._fast_why."""
    if getattr(ml, "_fast_disabled", False):
        return None, None, ml._fast_why
    if getattr(ml, "_fast", None) is not None:
        import fpp_fast
        return fpp_fast, ml._fast, ""
    if getattr(ml, "_fast_tried", False):
        return None, None, ml._fast_why
    ml._fast_tried = True
    try:
        import fpp_fast
        import triceratops.funcs as funcs
        lib = fpp_fast.load_lib()
        if lib is None:
            ml._fast, ml._fast_why, ml._fast_disabled = None, fpp_fast.LAST_ERROR or "fpp_kernels.c could not be loaded", True
            return fpp_fast, None, ml._fast_why
        ml._fast = (lib, fpp_fast.make_fast_scenarios(lib, tr, ml, funcs))
        ml._fast_why, fpp_fast.STATS = "", _draw_stats
        return fpp_fast, ml._fast, ""
    except Exception as exc:
        ml._fast, ml._fast_why, ml._fast_disabled = None, f"{type(exc).__name__}: {exc}"[:200], True
        return None, None, ml._fast_why


def _compare_targets(fast_t, plain_t):
    if fast_t.FPP_degenerate and plain_t.FPP_degenerate:
        return 0.0
    if fast_t.FPP_degenerate != plain_t.FPP_degenerate:
        return "one degenerate, the other not"
    return afar.alike(dict(run="spot", seed=0, **shares(fast_t)), dict(run="spot", seed=0, **shares(plain_t)))


def _target_class(tr, ml):
    """Thin subclass of tr.target whose calc_probs uses fast scoring (leaving tr.target.calc_probs untouched for correction())."""
    cls = getattr(tr, "_fast_target_cls", None)
    if cls is None:
        class _FastTarget(tr.target):
            def calc_probs(self, **options):
                import numpy as np
                if not options.get("parallel", True):
                    tr.target.calc_probs(self, **options)
                    self._scored = ("plain", "parallel=False")
                    return
                if getattr(self, "_force_plain", False) or _plain_requested():
                    fm = sys.modules.get("fpp_fast")
                    with fm.plain_mode() if fm is not None else contextlib.nullcontext():
                        tr.target.calc_probs(self, **options)
                    sc = getattr(self, "_plain_why", "") or ""
                    if ":" in sc:
                        tag, why = _split_scorer(sc)
                    elif getattr(self, "_plain_mismatch", False):
                        tag, why = "plain_mismatch", sc
                    else:
                        tag, why = "plain", sc
                    self._scored = (tag or "plain", why or ("fast differed from plain" if tag == "plain_mismatch" else "AUTOLAB_PLAIN=1"))
                    return
                fast_mod, fast_pair, fast_why = _ensure_fast(tr, ml)
                if fast_pair is None or fast_mod is None or fast_mod.plain():
                    if fast_mod is not None and fast_mod.plain():
                        tr.target.calc_probs(self, **options)
                        self._scored = ("plain", "AUTOLAB_PLAIN=1")
                        return
                    _warn_once(f"fpp.py: fast kernel unavailable ({fast_why}); scoring with plain TRICERATOPS")
                    tr.target.calc_probs(self, **options)
                    self._scored = ("plain_fallback", fast_why)
                    return
                _, fns = fast_pair
                spot = SPOT_CHECK > 0 and random.Random().randrange(SPOT_CHECK) == 0
                rng_state = np.random.get_state()
                if spot:
                    snap = copy.deepcopy(self)
                try:
                    fast_mod.run_calc_probs_fast(self, options, fns)
                except Exception as exc:
                    why = f"fast kernel fault ({type(exc).__name__}: {exc})"[:200]
                    _warn_once(f"fpp.py: {why}; scoring with plain TRICERATOPS")
                    ml._fast, ml._fast_why, ml._fast_disabled = None, why, True
                    np.random.set_state(rng_state)
                    with fast_mod.plain_mode():
                        tr.target.calc_probs(self, **options)
                    self._scored = ("plain_fallback", why)
                    return
                if not spot:
                    self._scored = ("fast", "fpp_kernels.c")
                    return
                np.random.set_state(rng_state)
                with fast_mod.plain_mode():
                    tr.target.calc_probs(snap, **options)
                d = _compare_targets(self, snap)
                if isinstance(d, float) and d <= afar.ALIKE:
                    self._scored = ("fast", f"fpp_kernels.c (spot-checked, diff {d:.1e})")
                    return
                why = f"fast differed from plain by {d} (limit {afar.ALIKE:.0e}); fell back to plain TRICERATOPS"
                print(f"WARNING: fpp.py: {why}", file=sys.stderr, flush=True)
                self.probs, self.lnZ = snap.probs, snap.lnZ
                self.FPP, self.NFPP, self.FPP_degenerate = snap.FPP, snap.NFPP, snap.FPP_degenerate
                self._scored = ("plain_mismatch", why)
        tr._fast_target_cls = cls = _FastTarget
    return cls


def table(teffs, loggs, at_teff, at_logg, u1, u2):
    """The rows of the limb darkening table for many stars at once."""
    import numpy as np
    key = lambda t, g: np.rint(t).astype(np.int64)*100+np.rint(np.asarray(g)*10).astype(np.int64)
    keys = key(at_teff, at_logg)
    order = np.argsort(keys)
    want = key(teffs, loggs)
    i = order[np.minimum(np.searchsorted(keys[order], want), len(keys)-1)]
    if (keys[i] != want).any() or len(set(keys)) != len(keys):
        raise ValueError("a star is not in the table of limb darkening")
    return u1[i], u2[i]


def score(tl, time_, flux, sigma, pvp, ldc, dim, exptime, nsamples, most=12000):
    """Half the chi-square of many systems. First at a few points, which is never more than at all of them. What is hopeless there is not worked out further."""
    import numpy as np
    n, points = len(pvp), len(time_)
    out = np.full(n, np.inf)
    if not n:
        return out

    def run(which, at):
        got = np.empty(len(which))
        tl.tm.set_data(time_[at], exptimes=exptime, nsamples=nsamples)
        step = max(1, most*100//len(at))
        for a in range(0, len(which), step):
            i = which[a:a+step]
            m = tl.tm.evaluate_pv(pvp=pvp[i], ldc=ldc[i]).reshape(len(i), len(at))
            got[a:a+step] = .5*np.sum((flux[at]-dim(m, i))**2/sigma**2, axis=1)
        return got
    everything, all_ = np.arange(points), np.arange(n)
    few = np.unique(np.linspace(0, points-1, 11).round().astype(int))
    if n < 400 or points < 25:
        return run(all_, everything)
    part = run(all_, few)
    part[~np.isfinite(part)] = np.inf
    best = np.argsort(part, kind="stable")[:200]
    out[best] = run(best, everything)
    left = part <= np.nanmin(out[best])+CLEAR
    left[best] = False
    left = np.flatnonzero(left)
    if len(left):
        out[left] = run(left, everything)
    return out


def planets(time_, flux, sigma, R_p, P_orb, inc, a, R_s, u1, u2, ecc, argp, companion_fluxratio=0., companion_is_host=False, exptime=.00139, nsamples=20):
    """lnL_TP of the original for many systems at once."""
    import numpy as np
    import triceratops.likelihoods as tl
    k = R_p*tl.Rearth/(R_s*tl.Rsun)
    ratio = companion_fluxratio/(1-companion_fluxratio)*np.ones(len(k))
    other = 1/ratio if companion_is_host else ratio
    pvp = np.array([k, np.zeros(len(k)), P_orb*np.ones(len(k)), a/(R_s*tl.Rsun), inc*(np.pi/180.), ecc, (90-argp)*(np.pi/180.)]).T
    return score(tl, time_, flux, sigma, pvp, np.array([u1, u2]).T, lambda m, i: (m+other[i, None])/(1+other[i, None]), exptime, nsamples)


def binaries(time_, flux, sigma, R_EB, EB_fluxratio, P_orb, inc, a, R_s, u1, u2, ecc, argp, companion_fluxratio=0., companion_is_host=False, exptime=.00139, nsamples=20, twin=False):
    """lnL_EB and lnL_EB_twin of the original for many systems at once. The second eclipse is looked at first: where it would have been seen, the first does not count."""
    import numpy as np
    import triceratops.likelihoods as tl
    n = len(R_EB)
    out = np.full(n, np.inf)
    if not n:
        return out
    comp, eb = companion_fluxratio/(1-companion_fluxratio)*np.ones(n), EB_fluxratio/(1-EB_fluxratio)*np.ones(n)
    host, other = (comp, 1.) if companion_is_host else (np.ones(n), comp)
    dilute, dim = other/(host+eb), lambda m, r: (m+r)/(1+r)
    k = R_EB/R_s
    k = np.where(np.abs(k-1) < 1e-6, k*.999, k)
    axis, i_, ldc, zero, period = a/(R_s*tl.Rsun), inc*(np.pi/180.), np.array([u1, u2]).T, np.zeros(n), P_orb*np.ones(n)
    if twin:    # the original leaves a pair out when it would always eclipse at half the period
        keep = (R_EB*tl.Rsun+R_s*tl.Rsun)/(a/2**(2/3))*((1+ecc*np.sin(argp*np.pi/180))/(1-ecc**2)) <= 1
    else:
        keep = np.empty(n, bool)
        tl.tm_sec.set_data(np.linspace(-.05, .05, 25))
        for s in range(0, n, 50000):
            j = slice(s, s+50000)
            m = tl.tm_sec.evaluate_pv(pvp=np.array([1/k[j], zero[j], period[j], axis[j], i_[j], ecc[j], (90-argp[j]+180)*(np.pi/180.)]).T, ldc=ldc[j]).reshape(-1, 25).min(1)
            keep[j] = 1-dim(dim(m, host[j]/eb[j]), dilute[j]) < 1.5*sigma
    j = np.flatnonzero(keep)
    pvp = np.array([k, zero, period, axis, i_, ecc, (90-argp)*(np.pi/180.)]).T[j]
    first, second = (eb/host)[j], dilute[j]
    out[j] = score(tl, time_, flux, sigma, pvp, ldc[j], lambda m, i: dim(dim(m, first[i, None]), second[i, None]), exptime, nsamples)
    return out


def correction(tr, ml):
    """Is the correction for the light of a neighbour right for the TRICERATOPS that is installed? Its own code says so.

    TRICERATOPS divides the light curve by the share of the light that a neighbour has. Curve and error are stretched alike, so the fit is as
    good as before. But its likelihood also has one factor 1/error, and that one now has the stretched error. So a neighbour with a tenth of the
    target's light gets a tenth of the probability, though the data are the same. A likelihood of the same data must not change with the unit
    they are written in. The correction gives the factor back: times the light of the target over that of the neighbour."""
    text, one = inspect.getsource(tr.target.calc_probs), []
    for f in (ml.lnZ_TTP, ml.lnZ_TEB):
        s = inspect.getsource(f)
        one += [len(re.findall(r"lnsigma = np\.log\(sigma\)", s)) == 1, len(re.findall(r"= -0\.5\*ln2pi - lnsigma - lnL_", s)) >= 2, not re.search(r"\*\s*lnsigma|lnsigma\s*\*", s)]
    return bool(re.search(r"flux_err = flux_err_0 \* fluxratio_target/fluxratio_i", text) and re.search(r"flux = 1\.0 \+ \(fluxratio_target/fluxratio_i\)\*\(flux_0 - 1\.0\)", text) and all(one))


SLOTS = ("J", "H", "K")


def bright(b, teffs, t, own, funcs):
    """The brightness of field stars in another light. J, H, K and that of TESS are in the file, G and V follow from the temperature (Pecaut and Mamajek 2013, Stassun et al. 2019)."""
    import numpy as np
    if b == "T":
        return t
    if b in SLOTS:
        return own[b]
    x, c, v = (funcs.mamajek_column(n) for n in ("Teff", "BpRp", "GV"))
    ok = np.isfinite(x) & np.isfinite(c) & np.isfinite(v)
    i = np.argsort(x[ok])
    c, v = (np.interp(teffs, x[ok][i], q[ok][i]) for q in (c, v))
    g = t+.00522555*c**3-.0891337*c**2+.633923*c-.0324473
    return g if b == "G" else g-v


def light(b, funcs, stock):
    """How bright is a star of this mass in this light? For TESS, J, H and K as in the original, for G and V from the table that comes with it."""
    import numpy as np
    if b in ("T", *SLOTS):
        return lambda m: stock(m, "TESS" if b == "T" else b)
    m, v = funcs.mamajek_column("Msun"), funcs.mamajek_column("M_G" if b == "G" else "Mv")
    ok = np.isfinite(m) & np.isfinite(v)
    m, v = m[ok], v[ok]
    i = np.argsort(m, kind="stable")
    m, v = m[i], v[i]
    one = np.r_[True, np.diff(m) > 0]
    return lambda x: 10**(-.4*np.interp(x, m[one], v[one]))


def bound_params(stars, host_plx, ebv, funcs):
    """Estimate missing mass, radius, and Teff for bound neighbours using the host's distance and TRICERATOPS's own main-sequence brightness-to-mass relation (Pecaut & Mamajek 2013)."""
    import numpy as np
    if not (isinstance(host_plx, (int, float)) and math.isfinite(host_plx) and host_plx > 0) or "bound" not in stars.columns:
        return
    m, mg, rad, teff, c = (funcs.mamajek_column(n) for n in ("Msun", "M_G", "R_Rsun", "Teff", "BpRp"))
    ok = np.isfinite(m) & np.isfinite(mg) & np.isfinite(rad) & np.isfinite(teff)
    m, mg, rad, teff, c = m[ok], mg[ok], rad[ok], teff[ok], c[ok]
    idx = np.argsort(mg, kind="stable")
    m_g, mg_s, rad_g, teff_g = m[idx], mg[idx], rad[idx], teff[idx]
    ok_c = np.isfinite(c)
    mt = mg[ok_c]-.00522555*c[ok_c]**3+.0891337*c[ok_c]**2-.633923*c[ok_c]+.0324473
    it = np.argsort(mt, kind="stable")
    m_t, mt_s, rad_t, teff_t = m[ok_c][it], mt[it], rad[ok_c][it], teff[ok_c][it]
    dm = 10.-5.*math.log10(host_plx)
    ebv_ = float(ebv) if isinstance(ebv, (int, float)) and math.isfinite(ebv) and ebv > 0 else 0.
    for i in range(1, len(stars)):
        if not bool(stars.at[i, "bound"]):
            continue
        if all(math.isfinite(number(stars.at[i, k])) for k in ("mass", "rad", "Teff")):
            continue
        gmag = number(stars.at[i, "GAIAmag"]) if "GAIAmag" in stars.columns else math.nan
        tmag = number(stars.at[i, "Tmag"]) if "Tmag" in stars.columns else math.nan
        if math.isfinite(gmag):
            abs_m = gmag-dm-2.74*ebv_
            est = dict(mass=max(.08, float(np.interp(abs_m, mg_s, m_g))), rad=max(.1, float(np.interp(abs_m, mg_s, rad_g))), Teff=max(2800., float(np.interp(abs_m, mg_s, teff_g))))
        elif math.isfinite(tmag):
            abs_m = tmag-dm-2.06*ebv_
            est = dict(mass=max(.08, float(np.interp(abs_m, mt_s, m_t))), rad=max(.1, float(np.interp(abs_m, mt_s, rad_t))), Teff=max(2800., float(np.interp(abs_m, mt_s, teff_t))))
        else:
            continue
        filled = []
        for k, v in est.items():
            if not math.isfinite(number(stars.at[i, k])):
                stars.at[i, k] = v
                filled.append(k)
        if filled and "params_estimated" in stars.columns:
            prev = str(stars.at[i, "params_estimated"] or "")
            note = ",".join(filled)+" (bound, host distance)"
            stars.at[i, "params_estimated"] = f"{prev}; {note}" if prev else note


def prepare(job, folder):
    """The stars, the field and the curves of one run, in the form that TRICERATOPS reads."""
    import numpy as np
    import pandas as pd
    import triceratops.funcs as funcs
    tr, ml, _ = loaded()
    job = with_gaia(job)
    main, slots, free = job["light"], {}, list(SLOTS)
    bands = [c["band"] for c in job["curves"]]
    for b in dict.fromkeys(bands):    # three places are there for the light of images. Their own names first, then whatever is free
        if b != main and b in free:
            slots[b] = b
            free.remove(b)
    for b in dict.fromkeys(bands):
        if b != main and b not in slots:
            need(free, "images in more kinds of light than the program can take at once")
            slots[b] = free.pop()
    inside = {**{s: b for b, s in slots.items()}, "TESS": main}
    relations = {s: light(b, funcs, ml._flux) for s, b in inside.items()}
    ml.flux_relation = lambda m, filt="TESS": relations[filt](m)
    stars, columns = pd.DataFrame(job["stars"]), dict(T="Tmag", J="Jmag", H="Hmag", K="Kmag", G="GAIAmag", V="Vmag")
    was = {b: stars[c].to_numpy(float) for b, c in columns.items()}
    for b in ("G", "V"):    # a neighbour without this brightness gets it from the other one
        was[b] = np.where(np.isfinite(was[b]), was[b], was["T"]+(.43 if b == "G" else .6))
    for s, b in inside.items():
        need(np.isfinite(was[b][0]), f"the target has no brightness in {b}")
    pop = pd.read_csv(io.StringIO(job["population"]))
    pop = pop[pd.to_numeric(pop["Mact"], errors="coerce").notna() & pd.to_numeric(pop["logg"], errors="coerce").notna()]
    own = {b: pd.to_numeric(pop[c]).to_numpy(float) for b, c in (("J", "J"), ("H", "H"), ("K", "Ks"))}
    t, teffs = pd.to_numeric(pop["TESS"]).to_numpy(float), 10**pd.to_numeric(pop["logTe"]).to_numpy(float)
    new = {s: bright(b, teffs, t, own, funcs) for s, b in inside.items()}
    pop = pop.assign(TESS=new["TESS"], J=new.get("J", own["J"]), H=new.get("H", own["H"]), Ks=new.get("K", own["K"]))
    if job["field"] != 1:    # more or fewer stars of the same kind: every one several times, or every second one in the order of brightness
        pop = pop.sort_values("TESS", kind="stable")
        pop = pd.concat([pop]*int(job["field"])) if job["field"] > 1 else pop.iloc[::int(round(1/job["field"]))]
    pop.to_csv(folder/"field.csv", index=False)
    cls = _target_class(tr, ml)
    target = cls.__new__(cls)
    target.ID, target.mission, target.stars, target.pix_coords, target.trilegal_fname, target.trilegal_url = int(stars["ID"][0]), job["mission"], stars, [np.array(a[1]) for a in job["apertures"]], str(folder/"field.csv"), None
    with contextlib.redirect_stdout(io.StringIO()):
        if job.get("estimate", True):
            target.estimate_stellar_params(verbose=0)
        if not job.get("bound_as_sun"):
            bound_params(target.stars, job["host"].get("plx"), number(target.stars.at[0, "ebv"]) if "ebv" in target.stars.columns else 0., funcs)
        for k, v in (job.get("unknown") or {}).items():    # a neighbour of which nobody knows mass, size or temperature. The original takes the Sun
            holes = target.stars[k].isna().to_numpy()
            holes[0] = False
            target.stars.loc[holes, k] = float(v)
        for k, v in job["host"].items():
            target.stars.loc[0, k] = float(v)
        # Map V/G/filter-band magnitudes into TRICERATOPS's TESS/J/H/K slots only AFTER stellar parameters are estimated from the true magnitudes (Card 55/69).
        for s, b in inside.items():
            target.stars["Tmag" if s == "TESS" else s+"mag"] = was[b]
        target.calc_depths(job["depth"], [np.array(a[0]) for a in job["apertures"]], job["corrected"])
    out = target.stars["ID"].astype(str).isin(job["out"]).to_numpy()
    out[0] = False
    target.stars.loc[out, "tdepth"] = 0.    # its light still counts, but it is no source any more
    files, filters = [], []
    for n, c in enumerate(job["curves"]):
        (folder/f"curve{n}.csv").write_text("".join(f"{s!r},{q!r}\n" for s, q in c["curve"]))
        files.append(str(folder/f"curve{n}.csv")), filters.append("TESS" if c["band"] == main else slots[c["band"]])
    options = dict(time=np.array(job["time"]), flux_0=np.array(job["flux"]), flux_err_0=float(job["err"]), P_orb=float(job["period"]), contrast_curve_file=files or None, filt=filters or "TESS", N=job["draws"], parallel=True, verbose=0,
                   flatpriors=False, exptime=job["exposure"], nsamples=job["nsamples"], dilution_corrected=job["corrected"])
    ml.sample_ecc = (lambda x, planet, P_orb: ml._ecc(x, planet, P_orb)*0.) if job["circular"] else ml._ecc
    return target, options


def sources(main):
    """The neighbours that the odds count as possible sources: {star: the share of its light that it has to lose, whether mass/size/temperature are still blank, and whether bound-distance estimation filled it}.
    For an unbound blank neighbour TRICERATOPS takes the Sun without a word; bound blank neighbours use the host's distance and brightness-to-mass relation."""
    with tempfile.TemporaryDirectory() as folder, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = prepare(main, Path(folder))[0].stars
    lost = s[["mass", "rad", "Teff"]].isna().any(axis=1)
    est = s["params_estimated"].astype(str) if "params_estimated" in s.columns else [""]*len(s)
    return {str(who): dict(needs=float(needs), blank=bool(b), bound_est="bound, host distance" in str(e)) for who, needs, b, e in list(zip(s["ID"], s["tdepth"], lost, est))[1:] if needs > 0}


def path_adjust(scale, f0, f_scaled):
    """(ln factor for bound scenarios, ln factor for background and neighbour scenarios) when Unseen scaled its table by `scale` > 1 so that TRICERATOPS never clips lnprior_bound > 0.
    Single-target scenarios (TP, EB) stay at 0 (likelihood ratio 1). Bound scenarios already carry B/scale inside Unseen.law(), so +ln(scale) restores B.
    Background and neighbour scenarios marginalize over whether the target star has a companion: (1 - f0)*1 + scale*f_scaled, floored at 1 so a quiet star never lowers them."""
    if scale <= 1.:
        return 0., 0.
    ln_s = math.log(scale)
    a = math.log(max(1.-f0, 0.)) if f0 < 1. else -math.inf
    b = math.log(f_scaled)+ln_s if f_scaled > 0. else -math.inf
    m = max(a, b)
    ln_other = max(0., m+math.log(math.exp(a-m)+math.exp(b-m))) if m > -math.inf else 0.
    return ln_s, ln_other


def bound_means(target, options, ml, unseen=None, draws=100000):
    """Mean bound-companion prior over TRICERATOPS's companion mass draws: ([TP, EB], unguided TP prior or None)."""
    import numpy as np
    mass, plx = float(target.stars["mass"][0]), float(target.stars["plx"][0])
    rng = np.random.default_rng(20261228)
    masses, whole = ml.sample_q_companion(rng.random(draws), mass)*mass, []
    with unseen if unseen else contextlib.nullcontext():
        files, light_ = ml.parse_contrast_curves(options["contrast_curve_file"], options["filt"]) if options["contrast_curve_file"] else (None, ["TESS"])
        fainter = [2.5*np.log10(ml.flux_relation(masses, f)/ml.flux_relation(np.array([mass]), f)) for f in light_]
        far = ml.limiting_separation([np.abs(m) for m in fainter], files) if files else np.full(draws, BLIND)
        ok = ~np.any(np.array(fainter) > 0, axis=0)
        for law in (ml.lnprior_bound_TP, ml.lnprior_bound_EB):
            with np.errstate(divide="ignore"):
                p = np.exp(np.minimum(np.nan_to_num(law(mass, plx, far), nan=-np.inf), 0.))
            whole.append(float(np.where(ok, p, 0.).mean()))
        f0 = None
        if unseen and unseen.scale > 1.:
            with np.errstate(divide="ignore"):
                p0 = np.exp(np.minimum(np.nan_to_num(unseen.kept["lnprior_bound_TP"](mass, plx, far), nan=-np.inf), 0.))
            f0 = float(np.where(ok, p0, 0.).mean())
    return whole, f0


def bound(main, draws=100000):
    """How large the chance of an unseen companion is that the odds of this run count with: (for the scenarios with a planet, for those with a pair of stars). TRICERATOPS draws a companion and gives it the chance that a star like this has one that no image and nothing of Gaia would have shown.
    This is the mean of that number over the same draws. verdict.surely_double divides by it for a star that has a companion for certain."""
    tr, ml, _ = loaded()
    with tempfile.TemporaryDirectory() as folder, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        target, options = prepare(main, Path(folder))
        unseen = Unseen(main["unseen"]) if main.get("unseen") else None
        whole, f0 = bound_means(target, options, ml, unseen, draws)
        if unseen and unseen.scale > 1.:
            ln_b, ln_o = path_adjust(unseen.scale, f0, whole[0])
            whole = [min(1., v*math.exp(ln_b-ln_o)) for v in whole]
    return tuple(whole)


def _fin(v):
    v = float(v)
    return float(f"{v:.8g}") if math.isfinite(v) else None


def _lse(vals):
    fin = [float(v) for v in vals if math.isfinite(float(v))]
    if not fin:
        return -math.inf
    top = max(fin)
    return top+math.log(sum(math.exp(v-top) for v in fin))


def _draw_stats(v):
    """Effective number of draws (Kish ESS = 1 / sum(r^2)), largest single-draw share (max r), and how many draws count at all."""
    import numpy as np
    a = np.asarray(v, float)
    f = a[np.isfinite(a)]
    if not len(f):
        return dict(ess=0., largest=0., finite=0)
    top = float(f.max())
    w = np.exp(f-top)
    s = float(w.sum())
    if not (s > 0 and math.isfinite(s)):
        return dict(ess=0., largest=0., finite=int(len(f)))
    r = w/s
    return dict(ess=float(1./np.dot(r, r)), largest=float(r.max()), finite=int((r > 2.**-53).sum()))    # 2^-53: a smaller weight does not change the sum at all, and the fast program may leave such a draw out


class _DrawLog:
    """Captures per-scenario draw statistics (ESS, largest-draw share, finite count) from ml._log_mean_exp without altering any return value or RNG state."""
    def __init__(self, ml):
        self.ml, self.log, self.old = ml, [], getattr(ml, "_log_mean_exp", None)

    def __enter__(self):
        if self.old is not None:
            old, log = self.old, self.log

            def wrap(v, *a, **k):
                log.append(_draw_stats(v))
                return old(v, *a, **k)
            self.ml._log_mean_exp = wrap
        return self

    def __exit__(self, *a):
        if self.old is not None:
            self.ml._log_mean_exp = self.old


def shares(target, right=True, adjust=None, pixels=None, draws=None):
    """What one trial says: the share of each scenario, with and without the correction for the light of the neighbours. adjust: of path_adjust(). pixels: how much each neighbour counts by what the pixels say. draws: per-scenario ESS/largest-draw dicts from _DrawLog."""
    import numpy as np
    lnz_raw = np.asarray(target.lnZ, float)
    names, who = target.probs["scenario"].to_numpy(), target.probs["ID"].astype(str).to_numpy()
    need(list(names[:15]) == OWN, "the target itself was not looked at: it has no light in the apertures, or no mass, radius, temperature or parallax")
    need(not target.FPP_degenerate, "no drawn system fits the light curve")
    lnz = lnz_raw.copy()
    if adjust and any(adjust):
        ln_b, ln_o = adjust
        lnz = lnz+np.array([0. if s in SINGLE else ln_b if s in BOUND else ln_o for s in names])
    f = dict(zip(target.stars["ID"].astype(str), target.stars["fluxratio"].to_numpy(float)))
    more = np.array([math.log(f[w0]/f[w]) if s.startswith("N") else 0. for w0, w, s in zip([who[0]]*len(who), who, names)])
    if pixels:
        with np.errstate(divide="ignore"):
            lnz = lnz+np.log([pixels.get(w, 1.) if s.startswith("N") else 1. for w, s in zip(who, names)])
    lnz_plain = lnz
    lnz_corr = lnz+(more if right else 0)
    out, probs_by, ev_by = {}, {}, {}
    for tail, z in (("_plain", lnz_plain), ("", lnz_corr)):
        top = z.max()
        p = np.exp(z-top)
        whole = p.sum()
        p = p/whole
        near = p[15:].sum()
        probs_by[tail], ev_by[tail] = p, float(top+math.log(whole))
        out["fpp"+tail], out["nfpp"+tail] = p[[i for i, s in enumerate(names[:15]) if s not in PLANET]].sum()+near, near
        if not tail:
            out.update({s: p[i] for i, s in enumerate(names[:15])}, neighbours=near, ln_evidence=top+math.log(whole))
    flat = {k: float(f"{float(v):.8g}") for k, v in out.items()}
    # Per-scenario and per-rival raw & used log-evidences, plus ESS / largest-draw share (never exp(ln_w - lnz_tp), never non-finite)
    lnz_tp_corr = float(lnz_corr[0])
    own_detail = {}
    for i, s in enumerate(names[:15]):
        entry = dict(ln_z=_fin(lnz_raw[i]), ln_z_used=_fin(lnz_corr[i]))
        if draws is not None and i < len(draws):
            entry.update(ess=_fin(draws[i]["ess"]), largest=_fin(draws[i]["largest"]), finite=int(draws[i]["finite"]))
        own_detail[str(s)] = entry
    rivals_acc = {}
    p_corr, p_plain = probs_by[""], probs_by["_plain"]
    for i in range(15, len(names)):
        w, sc = str(who[i]), str(names[i])
        r = rivals_acc.setdefault(w, dict(share=_fin(f[w]), pixel=_fin(pixels[w]) if pixels and w in pixels else None,
                                          nfpp=0., nfpp_plain=0., _z_raw=[], _z_plain=[], _z_corr=[], scenarios={}))
        r["nfpp"] += float(p_corr[i])
        r["nfpp_plain"] += float(p_plain[i])
        r["_z_raw"].append(float(lnz_raw[i]))
        r["_z_plain"].append(float(lnz_plain[i]))
        r["_z_corr"].append(float(lnz_corr[i]))
        sc_entry = dict(ln_z=_fin(lnz_raw[i]), ln_z_used=_fin(lnz_corr[i]))
        if draws is not None and i < len(draws):
            sc_entry.update(ess=_fin(draws[i]["ess"]), largest=_fin(draws[i]["largest"]), finite=int(draws[i]["finite"]))
        r["scenarios"][sc] = sc_entry
    rivals_out = {}
    for w, r in rivals_acc.items():
        ln_w_raw, ln_w_plain, ln_w_corr = _lse(r["_z_raw"]), _lse(r["_z_plain"]), _lse(r["_z_corr"])
        rivals_out[w] = dict(
            share=r["share"],
            **({"pixel": r["pixel"]} if r["pixel"] is not None else {}),
            nfpp=_fin(r["nfpp"]),
            nfpp_plain=_fin(r["nfpp_plain"]),
            ln_w=_fin(ln_w_corr),
            ln_w_plain=_fin(ln_w_plain),
            ln_w_raw=_fin(ln_w_raw),
            ln_odds_vs_tp=_fin(ln_w_corr-lnz_tp_corr) if math.isfinite(ln_w_corr) and math.isfinite(lnz_tp_corr) else None,
            scenarios=r["scenarios"],
        )
    flat["_detail"] = dict(ln_evidence=_fin(ev_by[""]), ln_evidence_plain=_fin(ev_by["_plain"]), scenarios=own_detail, rivals=rivals_out)
    return flat


NOW = {}


def _release_memory():
    """Return freed Python/glibc memory to the OS when a long-lived worker moves to another star."""
    gc.collect()
    if sys.platform == "linux":
        with contextlib.suppress(OSError, AttributeError):
            ctypes.CDLL("libc.so.6").malloc_trim(0)


def _set_pdeathsig(expected_ppid=None):
    """Ask Linux to SIGKILL this child immediately if its parent dies, leaving no orphan workers behind."""
    if sys.platform != "linux":
        return
    with contextlib.suppress(OSError, AttributeError):
        libc = ctypes.CDLL("libc.so.6", use_errno=True)
        libc.prctl(1, signal.SIGKILL, 0, 0, 0)    # PR_SET_PDEATHSIG = 1
        if expected_ppid is not None and os.getppid() != expected_ppid:
            os._exit(1)


def _sock_send(sock, obj):
    data = pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)
    sock.sendall(struct.pack("!I", len(data)) + data)


def _sock_recv(sock):
    hdr = bytearray()
    while len(hdr) < 4:
        chunk = sock.recv(4 - len(hdr))
        if not chunk:
            raise EOFError("worker closed connection")
        hdr.extend(chunk)
    size = struct.unpack("!I", hdr)[0]
    buf = bytearray()
    while len(buf) < size:
        chunk = sock.recv(size - len(buf))
        if not chunk:
            raise EOFError("worker closed connection mid-message")
        buf.extend(chunk)
    return pickle.loads(buf)


def _resolve_callable(spec):
    if spec is None:
        return None
    kind, val = spec
    return globals()[val] if kind == "name" else val


def _encode_callable(fn):
    if fn is None:
        return None
    name = getattr(fn, "__name__", None)
    mod = getattr(fn, "__module__", None)
    if name and mod in ("fpp", "__main__") and globals().get(name) is fn:
        return ("name", name)
    return ("obj", fn)


def _forkserver_worker(addr, fs_pid):
    """Worker forked from the preloaded forkserver: strict startup handshake before entering task loop."""
    _set_pdeathsig(fs_pid)
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        sock.connect(addr)
        tag, fn_spec, init_spec = _sock_recv(sock)
        if tag != "INIT":
            raise RuntimeError(f"unexpected handshake tag: {tag!r}")
        fn = _resolve_callable(fn_spec)
        initializer = _resolve_callable(init_spec)
        if initializer is not None:
            initializer()
        _sock_send(sock, ("HELLO", os.getpid()))
    except BaseException:
        with contextlib.suppress(OSError):
            _sock_send(sock, ("INIT_ERR", traceback.format_exc()))
        with contextlib.suppress(OSError):
            sock.close()
        os._exit(1)

    job_cache = {}
    try:
        while True:
            try:
                msg = _sock_recv(sock)
            except EOFError:
                break
            if msg is None:
                break
            task_id, item = msg
            if isinstance(item, tuple) and len(item) == 3 and item[0] == "_cached":
                _, (ckey, name), seed = item
                if ckey in job_cache:
                    item = ({**job_cache[ckey], "name": name}, seed)
            elif isinstance(item, tuple) and len(item) == 2:
                j, seed = item
                if isinstance(j, dict) and "key" in j:
                    ckey = (j["key"], bool(j.get("plain")), j.get("plain_why"), bool(j.get("plain_mismatch")))
                    job_cache = {ckey: j}
            try:
                res = fn(item)
            except Exception as exc:
                tb = traceback.format_exc()
                try:
                    _sock_send(sock, (task_id, "ERR", exc, tb))
                except (pickle.PickleError, TypeError):
                    _sock_send(sock, (task_id, "ERR", RuntimeError(f"{type(exc).__name__}: {exc}"), tb))
            else:
                _sock_send(sock, (task_id, "OK", res, None))
    finally:
        with contextlib.suppress(OSError):
            sock.close()
    os._exit(0)


def _forkserver_main(parent_pid, addr_hex):
    """Single-threaded preloaded forkserver launched explicitly via `fpp.py --forkserver`, immune to `-I`."""
    _set_pdeathsig(parent_pid)
    addr = bytes.fromhex(addr_hex)
    loaded()
    _unseen_base()
    n_threads = len(os.listdir("/proc/self/task")) if Path("/proc/self/task").is_dir() else 1
    sys.stdout.write(f"READY {os.getpid()} {n_threads}\n")
    sys.stdout.flush()
    children = set()

    def reap():
        while True:
            try:
                pid, _ = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                break
            if pid <= 0:
                break
            children.discard(pid)

    for line in sys.stdin:
        reap()
        parts = line.strip().split()
        if not parts or parts[0] == "QUIT":
            break
        if parts[0] == "SPAWN":
            wid = parts[1]
            fs_pid = os.getpid()
            pid = os.fork()
            if pid == 0:
                devnull = os.open(os.devnull, os.O_RDWR)
                try:
                    os.dup2(devnull, 0)
                    os.dup2(devnull, 1)
                finally:
                    if devnull > 2:
                        os.close(devnull)
                _forkserver_worker(addr, fs_pid)
            children.add(pid)
            sys.stdout.write(f"SPAWNED {wid} {pid}\n")
            sys.stdout.flush()
    for pid in list(children):
        with contextlib.suppress(OSError):
            os.kill(pid, signal.SIGTERM)
    for pid in list(children):
        with contextlib.suppress(ChildProcessError, OSError):
            os.waitpid(pid, 0)
        children.discard(pid)
    return 0


class _Pool:
    """Dedicated preloaded forkserver pool: works under `-IB` and `__main__`, fails fast on worker startup error,
    recovers from mid-run killed workers, returns memory between stars, and leaves zero orphans on parent death."""
    def __init__(self, processes, initializer=None, preload=True):
        self.processes = max(1, int(processes))
        self.initializer = initializer
        self.preload = preload
        self._workers = []
        self._fn = None
        self._closed = False
        self._fs_proc = None
        self._fs_pid = None
        self._fs_threads = None
        self._stderr_file = None
        self._listener = None
        self._addr = None
        self._sock_file = None
        self._next_wid = 0
        self._call = 0

    def _drop_busy(self):
        """A worker still at the trial of a run that nobody reads any more would hand its answer to the next star. It goes, and the next call starts a new one."""
        for w in [w for w in self._workers if w["busy"] is not None]:
            self._close_worker(w, kill=True)
            self._workers.remove(w)

    def _read_stderr_nonblock(self):
        f = self._stderr_file
        if f is None:
            return ""
        try:
            f.flush()
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 16384))
            return f.read().decode("utf-8", errors="replace").strip()
        except OSError:
            return ""

    def _ensure_server(self):
        if self._fs_proc is not None and self._fs_proc.poll() is None:
            return
        self._stop_server()
        if sys.platform == "linux":
            self._addr = f"\0autolab-fpp-{os.getpid()}-{os.urandom(8).hex()}".encode()
            self._sock_file = None
        else:
            p = f"/tmp/afpp-{os.getpid()}-{os.urandom(4).hex()}.sock"
            self._addr = p.encode()
            self._sock_file = p
        lst = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        lst.bind(self._addr)
        lst.listen(max(16, self.processes * 2))
        self._listener = lst
        stderr_file = tempfile.TemporaryFile(mode="w+b")
        self._stderr_file = stderr_file
        cmd = [sys.executable, "-IB", str(Path(__file__).resolve()), "--forkserver", str(os.getpid()), self._addr.hex()]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr_file, close_fds=True)
        self._fs_proc = proc
        if not select.select([proc.stdout], [], [], 30.0)[0]:
            err = self._read_stderr_nonblock()
            self._stop_server()
            raise RuntimeError(f"worker server timed out starting: {err or 'no output'}")
        line = proc.stdout.readline().decode("utf-8", errors="replace").strip()
        if not line.startswith("READY "):
            rc = proc.wait(timeout=2.0) if proc.poll() is None else proc.returncode
            err = self._read_stderr_nonblock()
            self._stop_server()
            raise RuntimeError(f"worker server failed to start (rc={rc}): {err or line or 'no output'}")
        parts = line.split()
        self._fs_pid = int(parts[1])
        self._fs_threads = int(parts[2]) if len(parts) > 2 else 1

    def _stop_server(self):
        proc, self._fs_proc = self._fs_proc, None
        self._fs_pid = None
        if proc is not None:
            with contextlib.suppress(OSError):
                if proc.stdin:
                    proc.stdin.write(b"QUIT\n")
                    proc.stdin.flush()
                    proc.stdin.close()
            with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                proc.wait(timeout=1.5)
            if proc.poll() is None:
                with contextlib.suppress(OSError):
                    proc.kill()
                with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                    proc.wait(timeout=2.0)
            if proc.stdout:
                with contextlib.suppress(OSError):
                    proc.stdout.close()
        sf, self._stderr_file = self._stderr_file, None
        if sf is not None:
            with contextlib.suppress(OSError):
                sf.close()
        lst, self._listener = self._listener, None
        if lst is not None:
            with contextlib.suppress(OSError):
                lst.close()
        if self._sock_file:
            with contextlib.suppress(OSError):
                os.unlink(self._sock_file)
            self._sock_file = None

    def _spawn_one(self, fn):
        self._ensure_server()
        self._next_wid += 1
        wid = self._next_wid
        proc = self._fs_proc
        try:
            proc.stdin.write(f"SPAWN {wid}\n".encode())
            proc.stdin.flush()
        except OSError as exc:
            err = self._read_stderr_nonblock()
            raise RuntimeError(f"worker server died before spawning worker {wid}: {err or exc}") from exc
        if not select.select([proc.stdout], [], [], 10.0)[0]:
            err = self._read_stderr_nonblock()
            raise RuntimeError(f"worker server timed out spawning worker {wid}: {err or 'no response'}")
        line = proc.stdout.readline().decode("utf-8", errors="replace").strip()
        if not line.startswith(f"SPAWNED {wid} "):
            err = self._read_stderr_nonblock()
            raise RuntimeError(f"worker server failed spawning worker {wid}: {err or line or 'EOF'}")
        child_pid = int(line.split()[2])
        self._listener.settimeout(10.0)
        try:
            conn, _ = self._listener.accept()
        except OSError as exc:
            err = self._read_stderr_nonblock()
            raise RuntimeError(f"worker {child_pid} failed to connect at startup: {err or exc}") from exc
        conn.settimeout(10.0)
        try:
            _sock_send(conn, ("INIT", _encode_callable(fn), _encode_callable(self.initializer)))
            reply = _sock_recv(conn)
        except (EOFError, OSError, pickle.PickleError) as exc:
            conn.close()
            err = self._read_stderr_nonblock()
            raise RuntimeError(f"worker {child_pid} died during startup: {err or exc}") from exc
        if not (isinstance(reply, tuple) and len(reply) == 2 and reply[0] == "HELLO"):
            conn.close()
            if isinstance(reply, tuple) and len(reply) == 2 and reply[0] == "INIT_ERR":
                raise RuntimeError(f"worker {child_pid} failed to start:\n{reply[1]}")
            err = self._read_stderr_nonblock()
            raise RuntimeError(f"worker {child_pid} bad startup handshake {reply!r}: {err}")
        conn.settimeout(None)
        return dict(pid=child_pid, sock=conn, busy=None, cached_key=None)

    def _ensure_workers(self, fn):
        if self._fn is not fn:
            for w in list(self._workers):
                self._close_worker(w, kill=True)
            self._workers.clear()
            self._closed = False
            self._fn = fn
        while len(self._workers) < self.processes:
            self._workers.append(self._spawn_one(fn))

    def _close_worker(self, w, kill=False):
        with contextlib.suppress(OSError):
            w["sock"].close()
        if kill:
            with contextlib.suppress(OSError):
                os.kill(w["pid"], signal.SIGKILL)

    def imap(self, fn, iterable):
        """The answers of fn in the order of the items. One call at a time: a new one ends the one before it. Every answer names its call and its place, and is taken only from the worker that was asked for it."""
        items = list(iterable)
        if not items:
            return
        self._drop_busy()    # of a call that was left early and is not yet closed
        self._call += 1
        call = self._call
        try:
            yield from self._imap(fn, items, call)
        finally:
            if self._call == call:
                self._drop_busy()

    def _imap(self, fn, items, call):
        self._ensure_workers(fn)
        pending = collections.deque(((call, i), it, 0) for i, it in enumerate(items))
        results = {}
        next_out = 0
        n_total = len(items)
        restarts = 0
        max_restarts = max(4, 2 * self.processes)

        def item_key(it):
            if isinstance(it, tuple) and len(it) == 2 and isinstance(it[0], dict) and "key" in it[0]:
                j = it[0]
                return (j["key"], bool(j.get("plain")), j.get("plain_why"), bool(j.get("plain_mismatch")))
            return None

        def replace_worker(w):
            nonlocal restarts
            restarts += 1
            self._close_worker(w, kill=True)
            if w in self._workers:
                self._workers.remove(w)
            if restarts > max_restarts:
                err = self._read_stderr_nonblock()
                raise RuntimeError(f"workers died repeatedly ({restarts} restarts): {err or 'see stderr'}")
            nw = self._spawn_one(fn)    # strict HELLO handshake: startup failure raises immediately with 0 retries
            self._workers.append(nw)
            return nw

        def requeue_or_fail(busy):
            tid, item, tries = busy
            if tries < 2:
                pending.appendleft((tid, item, tries + 1))
            elif isinstance(item, tuple) and len(item) == 2 and isinstance(item[0], dict):
                results[tid] = dict(run=item[0].get("name", ""), seed=item[1], failed="worker died repeatedly")
            else:
                raise RuntimeError(f"worker died repeatedly on task {tid}")

        def dispatch():
            idle = [w for w in self._workers if w["busy"] is None]
            while idle and pending:
                chosen_w = None
                chosen_pos = None
                for idx_p, (_, it_p, _) in enumerate(pending):
                    kp = item_key(it_p)
                    if kp is not None:
                        for w in idle:
                            if w["cached_key"] == kp:
                                chosen_w, chosen_pos = w, idx_p
                                break
                        if chosen_w is not None:
                            break
                    if idx_p >= 32:
                        break
                if chosen_w is not None:
                    w = chosen_w
                    idle.remove(w)
                    pending.rotate(-chosen_pos)
                    task_id, item, tries = pending.popleft()
                    pending.rotate(chosen_pos)
                else:
                    w = idle.pop(0)
                    task_id, item, tries = pending.popleft()
                k = item_key(item)
                payload = ("_cached", (k, item[0].get("name")), item[1]) if (k is not None and w["cached_key"] == k) else item
                try:
                    _sock_send(w["sock"], (task_id, payload))
                    w["busy"] = (task_id, item, tries)
                    if k is not None:
                        w["cached_key"] = k
                except OSError:
                    nw = replace_worker(w)
                    idle.append(nw)
                    requeue_or_fail((task_id, item, tries))

        dispatch()
        while next_out < n_total:
            if self._call != call:
                raise RuntimeError("this run of the workers was ended by a newer one")
            busy_workers = [w for w in self._workers if w["busy"] is not None]
            if not busy_workers:
                while (call, next_out) in results:
                    yield results.pop((call, next_out))
                    next_out += 1
                if not pending:
                    break
                dispatch()
                continue
            sock_map = {w["sock"]: w for w in busy_workers}
            ready, _, _ = select.select(list(sock_map), [], [])
            for s in ready:
                w = sock_map[s]
                try:
                    tid, status, res, tb = _sock_recv(s)
                    if tid != w["busy"][0]:
                        raise EOFError(f"an answer to {tid} came from the worker asked for {w['busy'][0]}")
                    w["busy"] = None
                except (EOFError, OSError):
                    busy = w["busy"]
                    replace_worker(w)
                    if busy is not None:
                        requeue_or_fail(busy)
                    continue
                if status == "ERR":
                    # Drain any other in-flight workers so the pool remains clean without restarting idle workers
                    for bw in list(self._workers):
                        if bw["busy"] is not None:
                            try:
                                bw["sock"].settimeout(2.0)
                                _sock_recv(bw["sock"])
                                bw["sock"].settimeout(None)
                                bw["busy"] = None
                            except (EOFError, OSError):
                                self._close_worker(bw, kill=True)
                                if bw in self._workers:
                                    self._workers.remove(bw)
                    if tb and hasattr(res, "add_note"):
                        res.add_note(tb.rstrip())
                    raise res
                results[tid] = res
            dispatch()
            while (call, next_out) in results:
                yield results.pop((call, next_out))
                next_out += 1

    def close(self):
        if self._closed:
            return
        self._closed = True
        for w in self._workers:
            with contextlib.suppress(OSError):
                _sock_send(w["sock"], None)
            with contextlib.suppress(OSError):
                w["sock"].close()

    def terminate(self):
        self._closed = True
        for w in list(self._workers):
            self._close_worker(w, kill=True)
        self._workers.clear()
        self._stop_server()

    def join(self):
        for w in list(self._workers):
            self._close_worker(w, kill=False)
        self._workers.clear()
        self._stop_server()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.terminate()
        self.join()


def _pool(processes, initializer=None, preload=True):
    return _Pool(processes, initializer=initializer, preload=preload)


def _attach_unseen_pre(todo):
    """Precompute heavy DR4 Unseen tables once in parent so N workers do not recompute them N times."""
    cache = {}
    out = []
    for job, seed in todo:
        u = job.get("unseen")
        if u and u.get("orbits") and "_unseen_pre" not in job:
            k = job["key"]
            if k not in cache:
                cache[k] = Unseen(u).export()
            job = {**job, "_unseen_pre": cache[k]}
        out.append((job, seed))
    return out


def trial(task):
    """One trial in a process of its own. The random numbers are those of the original for this seed."""
    job, seed = task
    import numpy as np
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if NOW.get("key") != job["key"]:
                old_key = NOW.get("key")
                old_folder = NOW.pop("folder", None)
                NOW.pop("ready", None)
                NOW["adjust"] = None
                if old_folder is not None:
                    with contextlib.suppress(OSError):
                        old_folder.cleanup()
                if old_key is not None:
                    fm = sys.modules.get("fpp_fast")
                    if fm is not None and hasattr(fm, "clear_star_caches"):
                        fm.clear_star_caches()
                    if not job.get("unseen") or NOW.get("told") != job.get("unseen"):
                        NOW.pop("told", None)
                        NOW.pop("law", None)
                    _release_memory()
                NOW["folder"] = tempfile.TemporaryDirectory()
                NOW["ready"], NOW["key"], NOW["adjust"] = prepare(job, Path(NOW["folder"].name)), job["key"], None
            target, options = NOW["ready"]
            _, ml, _ = loaded()
            if job.get("unseen") and NOW.get("told") != job["unseen"]:
                NOW["told"], NOW["law"], NOW["adjust"] = job["unseen"], Unseen(job["unseen"], pre=job.get("_unseen_pre")), None
            if job.get("unseen") and NOW["adjust"] is None:
                if NOW["law"].scale > 1.:
                    whole, f0 = bound_means(target, options, ml, NOW["law"])
                    NOW["adjust"] = path_adjust(NOW["law"].scale, f0, whole[0])
                else:
                    NOW["adjust"] = (0., 0.)
            target = copy.deepcopy(target)
            if job.get("plain"):
                target._force_plain = True
                target._plain_why = job.get("plain_why") or "AUTOLAB_PLAIN=1"
                target._plain_mismatch = bool(job.get("plain_mismatch"))
            np.random.seed(seed)
            with contextlib.redirect_stdout(io.StringIO()), NOW["law"] if job.get("unseen") else contextlib.nullcontext(), _DrawLog(ml) as dlog:
                target.calc_probs(**options)
            fast = (getattr(target, "_scored", None) or ("",))[0] == "fast"
            draws = target._draws if fast else dlog.log if len(dlog.log) == len(target.probs) else None
            out = dict(run=job["name"], seed=seed, **shares(target, job.get("right", True), NOW["adjust"] if job.get("unseen") else None, job.get("pixels"), draws=draws))
            if getattr(target, "_scored", None):
                out["scorer"] = f"{target._scored[0]}: {target._scored[1]}"
            return out
    except Exception as exc:    # noqa: a run that fails is told, and the others go on
        return dict(run=job["name"], seed=seed, failed=f"{type(exc).__name__}: {exc}"[:300])


def signature(job):
    """One number that changes with anything the result of a run depends on, also with this program and the version of TRICERATOPS."""
    import numpy as np
    plain = lambda v: v.tolist() if isinstance(v, np.ndarray) else v.item() if isinstance(v, np.generic) else str(v)
    code = "".join(inspect.getsource(f) for f in (prepare, bound_params, shares, trial, score, planets, binaries, table, loaded, light, bright, _fin, _lse, _draw_stats, _DrawLog, *((Unseen, shown, on_the_sky, looks_single, by_pictures, by_orbits, beyond_orbits, path_adjust, bound_means) if job.get("unseen") else ())))
    code += Path(__file__).with_name("unseen.json").read_text() if job.get("unseen") else ""    # the numbers of the law
    for name in ("fpp_fast.py", "fpp_kernels.c"):
        p = Path(__file__).with_name(name)
        if p.is_file():
            code += p.read_text()
    from importlib.metadata import version
    code += " ".join(version(p) for p in ("triceratops", "numpy", "scipy", "pytransit"))
    return hashlib.sha256((code+json.dumps({k: v for k, v in job.items() if k not in ("name", "key", "plain", "plain_why", "plain_mismatch", "_unseen_pre")}, sort_keys=True, default=plain)).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- the runs

def mean_range(v):
    """The mean of the trials and how far it would move with other trials."""
    import kit
    return kit.mean_range(v)


def enough(first, wanted, limits):
    """How many trials bring the error of the mean down to the wanted share of it, from the scatter of the first ones."""
    m = statistics.fmean(first)
    scatter = statistics.stdev(first)/m if m > 0 and len(first) > 1 else 0.
    return max(limits[0], min(limits[1], math.ceil((scatter/wanted)**2-1e-9))), scatter


def clear(first):
    """Is the answer so far from every limit that a rougher mean decides as well? All of the first trials have to lie below a tenth of both limits, or all above one half."""
    return all(r["fpp"] < FPP/10 and r["nfpp"] < NFPP/10 for r in first) or all(r["fpp"] > .5 for r in first)


def low_enough(first):
    """The first trials scatter, but will the mean of the fewest trials that are allowed lie three of its errors below a third of both limits? Then more of them decide nothing. TOI-1692.02 took 244 trials
    for a chance of 0.0009, because the first eight scattered by 260 per cent of their mean."""
    top = lambda name: statistics.fmean(v := [r[name] for r in first])+3*statistics.stdev(v)/math.sqrt(MAIN[0])
    return top("fpp") < FPP/3 and top("nfpp") < NFPP/3


STOPPED = "odds stopped after the first trials"


def beyond(firsts, partners):
    """Does the mean of the first trials miss a limit that no further trial can bring back? The 95 per cent range of the mean has to lie above it. A signal beside others may still be helped by the factor for stars with
    several (54 at most, verdict.py), so its limit is the chance that this factor brings down to the usual one. The words for the reason, or nothing."""
    limit = FPP*verdict.SMALL_FAMILY/(1-FPP+FPP*verdict.SMALL_FAMILY) if partners else FPP
    if all(mean_range([r["fpp"] for r in some])[1] > limit for some in firsts):
        return f"{limit:.3g} for the chance of another cause"
    return f"{NFPP} for the known neighbours" if any(all(mean_range([r[k] for r in some])[1] > NFPP for some in firsts) for k in ("nfpp", "nfpp_plain") if all(k in r for some in firsts for r in some)) else ""


def hopeless(first):
    """Is another cause so likely that nothing brings it back? Of the first signals with more than nine tenths no changed assumption came below 0.98."""
    return all(r["fpp"] > .9 for r in first)


def pooled(rows):
    """The chance from the evidence of all trials together, as one long trial would have it. A mean of ratios is not quite the ratio of means."""
    top = max(r["ln_evidence"] for r in rows)
    w = [math.exp(r["ln_evidence"]-top) for r in rows]
    return sum(a*r["fpp"] for a, r in zip(w, rows))/sum(w)


def without(row, gone):
    """A trial in which other evidence leaves of some scenarios only a share: gone = {scenario: the share that is left}. The others share what falls away, as with `drop_scenario` of TRICERATOPS, where nothing is left. If hardly anything else fits the light curve it stays as it is."""
    x = sum(row[k]*(1-left) for k, left in gone.items()) if gone else 0.
    if not gone or max(x, x*(1-row["nfpp_plain"])/max(1-row["nfpp"], 1e-300)) > .9:
        return row
    plain_ = x*(1-row["nfpp_plain"])/(1-row["nfpp"]) if row["nfpp"] < 1 else 0.    # the same scenarios against the planet, before the light of the neighbours is mended
    out = dict(row, fpp=(row["fpp"]-x)/(1-x), nfpp=row["nfpp"]/(1-x), fpp_plain=(row["fpp_plain"]-plain_)/(1-plain_), nfpp_plain=row["nfpp_plain"]/(1-plain_), **{k: row[k]*gone.get(k, 1.)/(1-x) for k in OWN}, neighbours=row["neighbours"]/(1-x))
    out = dict(out, **{k: max(out[k], 0.) for k in ("fpp", "nfpp", "fpp_plain", "nfpp_plain")})
    if out.get("ln_evidence") is not None and math.isfinite(out["ln_evidence"]) and 1-x > 0:
        out["ln_evidence"] = float(out["ln_evidence"]+math.log(1-x))
    if isinstance(row.get("_detail"), dict):
        d = copy.deepcopy(row["_detail"])
        if d.get("ln_evidence") is not None and 1-x > 0:
            d["ln_evidence"] = _fin(d["ln_evidence"]+math.log(1-x))
        if d.get("ln_evidence_plain") is not None and 1-plain_ > 0:
            d["ln_evidence_plain"] = _fin(d["ln_evidence_plain"]+math.log(1-plain_))
        for k, left in gone.items():
            sc = (d.get("scenarios") or {}).get(k)
            if sc is not None:
                sc["ln_z_used"] = None if left <= 0 or sc.get("ln_z_used") is None else _fin(sc["ln_z_used"]+math.log(left))
        for r in (d.get("rivals") or {}).values():
            if r.get("nfpp") is not None and 1-x > 0:
                r["nfpp"] = _fin(max(r["nfpp"]/(1-x), 0.))
            if r.get("nfpp_plain") is not None and 1-plain_ > 0:
                r["nfpp_plain"] = _fin(max(r["nfpp_plain"]/(1-plain_), 0.))
        out["_detail"] = d
    return out


def _evidence_path(path):
    """Sidecar JSONL holding per-trial raw scenario/rival evidence beside a trials or ahead CSV."""
    name = path.name
    if name.endswith("_trials.csv"):
        return path.with_name(name[:-len("_trials.csv")]+"_evidence.jsonl")
    if name.endswith("_ahead.csv"):
        return path.with_name(name[:-len("_ahead.csv")]+"_ahead_evidence.jsonl")
    return path.with_name(path.stem+"_evidence.jsonl")


def _read_evidence_keys(path):
    """Reads (run, seed) -> key from an evidence JSONL sidecar, tolerating torn lines or missing files."""
    out = {}
    if not path.is_file():
        return out
    for line in path.read_text().splitlines():
        try:
            rec = json.loads(line)
            if isinstance(rec.get("run"), str) and isinstance(rec.get("seed"), int) and isinstance(rec.get("key"), str) and rec["key"]:
                out[rec["run"], rec["seed"]] = rec["key"]
        except ValueError:
            continue
    return out


def _read_evidence(path, old=None):
    """Reads (key, seed) -> detail from an evidence JSONL sidecar, tolerating torn lines or missing files."""
    out = {}
    if not path.is_file():
        return out
    for line in path.read_text().splitlines():
        try:
            rec = json.loads(line)
            key = rec.get("key") or (old.get(rec.get("run")) if old else None)
            if key and isinstance(rec.get("seed"), int) and isinstance(rec.get("detail"), dict):
                out[key, rec["seed"]] = rec["detail"]
        except ValueError:
            continue
    return out


def _read_scorers(path, old=None):
    """Reads (key, seed) -> scorer from an evidence JSONL sidecar, tolerating torn lines or missing files."""
    out = {}
    if not path.is_file():
        return out
    for line in path.read_text().splitlines():
        try:
            rec = json.loads(line)
            key = rec.get("key") or (old.get(rec.get("run")) if old else None)
            if key and isinstance(rec.get("seed"), int) and isinstance(rec.get("scorer"), str) and rec["scorer"]:
                out[key, rec["seed"]] = rec["scorer"]
        except ValueError:
            continue
    return out


def whole(row):
    """The numbers of one line of a table of trials, or None if the line is torn. The companion chances may be blank, or missing in a table from before they had a column: finish() works them out anew each time."""
    late = ("companion_chance_planet", "companion_chance_pair")
    try:
        if None in row or any(v is None for v in row.values()):    # longer or shorter than the head of its table
            return None
        return {k: float(row[k]) for k in HEAD if k not in ("run", "seed") and not (k in late and row.get(k) in (None, ""))} if int(row["seed"]) >= 0 else None
    except (KeyError, TypeError, ValueError):
        return None


class Runs:
    """Starts trials, keeps every one of them, and takes over those of an earlier start with the same inputs."""
    def __init__(self, path, workers, say, old=None, tell=None, force_plain=None, *, keys, pool=None):
        if keys is None:
            raise TypeError("Runs requires keys")
        self.path, self.workers, self.say, self.rows, self.keys, self.pool, self.own_pool, self.new, self.why = path, workers, say, collections.OrderedDict(), {}, pool, pool is None, 0, {}
        self.turn, self.place, self.gone, self.scorers = None, None, {}, []
        self.tell, self.before, self.force_plain, self.ahead_plain = tell, {}, force_plain, None
        if force_plain:
            return
        key_set = {keys} if isinstance(keys, str) else set(keys)
        want = _want_scorer()

        def load(src, old_map, filter_keys):
            got = {}
            if not src.is_file():
                return got
            ev = _evidence_path(src)
            has_ev = old_map is not None and ev.is_file()
            ev_keys = _read_evidence_keys(ev) if has_ev else {}
            with src.open(newline="") as f:
                for r in csv.DictReader(f):
                    if not (row := whole(r)):
                        continue
                    seed = int(r["seed"])
                    if old_map is not None:
                        k = ev_keys.get((r.get("run"), seed)) if has_ev else old_map.get(r.get("run"))
                    else:
                        k = r.get("key")
                    if k and (filter_keys is None or k in filter_keys):
                        if (sc := (r.get("scorer") or "").strip()):
                            row["scorer"] = sc
                        got[k, seed] = row
            for ks, det in _read_evidence(ev, old_map).items():
                if ks in got:
                    got[ks]["_detail"] = det
            for ks, sc in _read_scorers(ev, old_map).items():
                if ks in got and not got[ks].get("scorer"):
                    got[ks]["scorer"] = sc
            return got

        from_path = load(path, old or {}, None)
        k_path, w_path = trials_scorer((r.get("scorer") for r in from_path.values()), path.name, want=want)
        early = path.with_name(path.name.replace("_trials", "_ahead"))    # of ahead(), each with the key of its inputs
        from_early = load(early, None, key_set) if early != path else {}
        k_early, w_early = trials_scorer((r.get("scorer") for r in from_early.values()), early.name, want=_want_scorer(w_path))
        _, self.ahead_plain = trials_scorer([s for s in (w_path or k_path, w_early or k_early) if s], path.name, want=want)
        self.before = {**from_early, **from_path}

    @property
    def ahead_mismatch(self):
        return self.ahead_plain if self.ahead_plain and _split_scorer(self.ahead_plain)[0] == "plain_mismatch" else None

    def run(self, plan):
        """plan: [(job, seeds)]. Gives the rows of each."""
        todo = []
        for job, seeds in plan:
            job["key"] = self.keys[job["name"]] = signature(job)
            for s in seeds:
                was = self.before.get((job["key"], s))
                if was:
                    self.rows[job["name"], s] = dict(run=job["name"], seed=s, **was)
                else:
                    todo.append((job, s))
        _, loaded_why = trials_scorer((r.get("scorer") for r in self.rows.values()), self.path.name, want=_want_scorer(self.force_plain or self.ahead_plain))
        if loaded_why and not self.ahead_plain:
            self.ahead_plain = loaded_why
        if todo:
            plain_reason = self.force_plain or self.ahead_plain
            send = [({**j, "plain": True, "plain_why": plain_reason}, s) for j, s in todo] if plain_reason else todo
            for r in self.answers(send):
                if "failed" in r:
                    self.why.setdefault(r["run"], r["failed"])
                else:
                    sc = r.get("scorer") or ""
                    if _is_plain_restart(sc) and not plain_reason:
                        raise SpotMismatch(sc)
                    trials_scorer([*(x.get("scorer") for x in self.rows.values()), sc], self.path.name, want=_want_scorer(plain_reason))
                    if sc:
                        self.scorers.append((r["run"], r["seed"], sc))
                        if _is_plain_restart(sc):
                            self.say(f"WARNING: {r['run']} seed {r['seed']} scored by plain TRICERATOPS ({sc})")
                    self.rows[r["run"], r["seed"]] = r
                    saved = {k: v for k, v in r.items() if k in HEAD and k not in ("run", "seed")}
                    if isinstance(r.get("_detail"), dict):
                        saved["_detail"] = r["_detail"]
                    if sc:
                        saved["scorer"] = sc
                    self.before[self.keys[r["run"]], r["seed"]] = saved    # the same run under another name
                    self.new += 1
            self.write()
        return [[without(self.rows[job["name"], s], self.gone) for s in seeds if (job["name"], s) in self.rows] for job, seeds in plan]

    def answers(self, todo):
        """Twelve processes already fill a processor of twelve cores: two stars with fourteen each took a third longer than one after the other, and twice the memory. So one star at a time
        works out its odds on a computer. The system lets go of the place when this program ends, however it ends."""
        plain_restart = _want_scorer(self.force_plain or self.ahead_plain) == "plain"
        if not self.turn:
            self.turn, self.place = afar.turn(self.say, beside=not plain_restart)
        if self.place:
            left = {(job["name"], seed): (job, seed) for job, seed in todo}
            for r in afar.ask(self.place, todo):
                left.pop((r["run"], r["seed"]), None)
                yield r
            todo = list(left.values())
            if not todo:
                return
            self.say(f"{self.place['name']} broke off, {len(todo)} trials are worked out here")
            afar.rests(self.place["name"], f"{len(todo)} trials without an answer")
            self.turn.close()
            self.turn, self.place = afar.turn(self.say, beside=False)
        if not self.pool:
            init = _set_plain_env if plain_restart else None
            self.pool = _pool(self.workers or room(), initializer=init)
            self.own_pool = True
        yield from self.pool.imap(trial, _attach_unseen_pre(todo))    # in the order of the plan, so a process keeps its run as long as it can

    def forget(self, name):
        self.keys.pop(name, None)
        for k in [k for k in self.rows if k[0] == name]:
            del self.rows[k]

    def write(self):
        order = list(self.keys)
        items = sorted(self.rows.items(), key=lambda t: (order.index(t[0][0]), t[0][1]))
        part = self.path.with_suffix(f".{os.getpid()}.part")
        with part.open("w", newline="") as f:
            w = csv.DictWriter(f, HEAD, lineterminator="\n")
            w.writeheader()
            for (name, _), r in items:
                w.writerow({k: r.get(k, "") if k in ("run", "seed") else ("" if r.get(k) is None else f"{r[k]:.8g}") for k in HEAD})
        part.replace(self.path)
        if any(isinstance(r.get("_detail"), dict) or r.get("scorer") for _, r in items):
            ev = _evidence_path(self.path)
            epart = ev.with_suffix(f".{os.getpid()}.part")
            with epart.open("w") as f:
                for (name, seed), r in items:
                    rec = dict(run=name, seed=seed, key=self.keys[name])
                    if isinstance(r.get("_detail"), dict):
                        rec["detail"] = r["_detail"]
                    if r.get("scorer"):
                        rec["scorer"] = r["scorer"]
                    f.write(json.dumps(rec, allow_nan=False)+"\n")
            epart.replace(ev)

    def close(self):
        if self.pool and self.own_pool:
            self.pool.terminate()
            self.pool.join()
        if self.turn:
            self.turn.close()


def population(record, stars, gaia, say):
    """The background stars of a tenth of a square degree: a file of TRILEGAL or of Gaia in the record. If there is none, Gaia DR3 is asked, and the answer is kept in the record."""
    found = sorted(p for p in (*record.glob("*.csv"), *record.glob("*.csv.gz")) if re.search(r"(?i)trilegal|background", p.name))
    if found:
        path = found[0]
    else:
        import triceratops.funcs as funcs
        at, path = os.getcwd(), record/"background.csv"
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                name = funcs.query_gaia_background(stars[0]["ra"], stars[0]["dec"], int(stars[0]["ID"]), verbose=0)
                need(name, "Gaia DR3 did not answer, and the record has no file with background stars")
                part = record/f"background.{os.getpid()}.part"
                part.write_bytes(Path(name).read_bytes())
                part.replace(path)
            finally:
                os.chdir(at)
        say("background stars: Gaia DR3 was asked for a tenth of a square degree, kept as background.csv")
    text = gzip.open(path, "rt", encoding="utf-8", errors="replace").read() if path.suffix == ".gz" else path.read_text()
    rows = [r for r in csv.DictReader(io.StringIO(text)) if not math.isnan(number(r.get("Mact"))) and not math.isnan(number(r.get("TESS")))]
    need(len(rows) > 1, f"{path.name} has no background stars with a brightness for TESS")
    # As many as Gaia sees? A field in the wrong place of the sky had 40 times too few.
    reach = max((apart((stars[0]["ra"], stars[0]["dec"]), (g["ra"], g["dec"])) for g in gaia.values()), default=0)
    seen = sum(g["rp"] < 19 for g in gaia.values())
    ratio = sum(number(r["TESS"]) < 19 for r in rows)/(seen*.1/(math.pi*(reach/3600)**2)) if seen > 9 and reach > 60 else None
    return text, path.name, "TRILEGAL" if "Gc" in rows[0] else "Gaia", len(rows), ratio, seen


def one_image(imgs):
    """The one image that Collier et al. (2026) would take: red light first, then infrared, then blue, and among equals the one that sees the faintest star at 0.5 arcsec."""
    def deep(i, at=.5):
        c = i["curve"]
        k = next((k for k, (r, _) in enumerate(c) if r >= at), None)
        return c[-1][1] if k is None else c[k][1] if c[k][0] == at else 0 if not k else c[k-1][1]+(c[k][1]-c[k-1][1])*(at-c[k-1][0])/(c[k][0]-c[k-1][0])
    return min(imgs, key=lambda i: ({"T": 0, "J": 1, "H": 1, "K": 1}.get(i["band"], 2), -deep(i), i["name"]))


def ways(main, imgs, planet, star, gone, colours, unknown=()):
    """Every run beside the main one: its name, its kind, what is changed in the inputs, and how a sentence about it begins."""
    m, dm = main["host"]["mass"], error(star, "star_mass")
    curves = lambda some, cut=None: [dict(band=i["band"], curve=contrast(i["path"], cut, text=i["text"]) if cut else i["curve"]) for i in some]
    out = []
    if imgs:
        out.append(("without any image", "without evidence", dict(curves=[]), "Without any image"))
        # The main run takes every image, as the manual of TRICERATOPS has it: what one curve rules out is ruled out. Others take one image for each star.
        # Beside the main run stands that one, chosen as Collier et al. (2026, section 4.6.4) choose it. Of 62 signals with several images the rules said the same for 61.
        if len(imgs) > 1:
            i = one_image(imgs)
            out.append((f"only the image {i['name']}", "without evidence", dict(curves=curves([i])), f"With the image {i['name']} alone"))
        if max(i["curve"][-1][0] for i in imgs) > WIDE:
            out.append(("image cut where a run without one ends", "assumption", dict(curves=curves(imgs, BLIND)), f"With every image used only out to {BLIND} arcsec, so that no background star farther out counts as the host of a planet,"))
    if main.get("unseen"):
        out.append(("without what Gaia excludes", "without evidence", dict(unseen=None), "With every companion that TRICERATOPS draws, also where Gaia would have shown it"))
    if gone or main.get("pixels"):
        out.append(("all neighbours left in", "without evidence", dict(out=[], pixels=None), "With every neighbour left in as a possible source, and in full"))
    out.append(("larger errors", "assumption", dict(err=main["err"]*main["larger"]), f"With all errors of the light curve larger by another factor of {main['larger']:.2f}"))
    if dm:
        out += [(f"{w} star", "assumption", dict(host={**main["host"], "mass": m+s*dm}), f"With a star of {m+s*dm:.3g} solar masses, one error {w},") for w, s in (("heavier", 1), ("lighter", -1))]
    out += [("circular orbits", "assumption", dict(circular=True), "With circular orbits for all planets and pairs"),
            ("half the background stars", "assumption", dict(field=.5), "With half as many background stars"), ("twice the background stars", "assumption", dict(field=2), "With twice as many background stars")]
    if unknown:
        out.append(("unknown neighbours as small red stars", "assumption", dict(unknown=dict(mass=.3, rad=.3, Teff=3300)), f"With small red stars in place of the Sun for the {len(unknown)} neighbours of which nobody knows more than a brightness,"))
    if colours:
        out.append(("colours of the original", "assumption", colours, "With all companions as bright as they are for TESS, as the original program has it,"))
    return out


def two_worst(runs, base):
    """Of the changed assumptions the two that raise the chance most and can hold together. The colours of the original are no assumption about the star."""
    up = sorted((r for r in runs if r["kind"] == "assumption" and "light" not in r["change"] and r["fpp"] is not None and r["fpp"] > base), key=lambda r: (-r["fpp"], r["what"]))
    for i, a in enumerate(up):
        for b in up[i+1:]:
            if not set(a["change"]) & set(b["change"]):
                return a, b
    return None


AGAINST = 10.    # by so many powers of e the data have to fit worse before an assumption is no longer a possible one


def against(rows, main):
    """Do the data themselves speak against this assumption? By how many powers of e they fit worse than in the main run, all causes taken together. TOI-1694 b with a circular orbit: 35."""
    together = lambda some: (top := max(r["ln_evidence"] for r in some))+math.log(statistics.fmean(math.exp(r["ln_evidence"]-top) for r in some))
    return max(0., together(main)-together(rows))


def follow_of(record, nn):
    """The followup file for signal nn, or the shared followup.json filtered to exclude sibling observations."""
    return read(record/f"followup_{nn}.json") or verdict.of_this(read(record/"followup.json"), nn)


def record_fold(record, nn, planet, *, lights=None):
    """Prepare the actual input light curve without running odds trials."""
    import measure
    import numpy as np
    if lights is None:
        lights, _, _ = measure.survey(record/"data")
    need(lights, "no light curve of a known kind in data/")
    sectors = measure.curves(lights, lambda text: None)
    o = orbit(planet, record/f"planet_{nn}_chain.csv")
    measure.unflattened(sectors, o["hours"])    # the same light as tools/measure had
    others, beside = [], 0.
    p_own = {t["n"]: t["beside_the_beat_min"]/1440 for t in planet.get("transits", []) if t.get("beside_the_beat_min")}
    p_clock = dict(o, own=p_own)
    win = (min(float(s.t[0]) for s in sectors), max(float(s.t[-1]) for s in sectors)) if sectors else None
    for p in sorted(record.glob("planet_[0-9][0-9].json")):    # the transits of the other planets go
        if p.name != f"planet_{nn}.json":
            v = read(p)
            if any(value(v, k) is None for k in ("period", "epoch", "duration")):    # too weak to be measured, so it takes no light worth the name either
                continue
            if verdict.shared_clock(planet, v, window=win):    # may share a clock with this planet: take nothing out
                continue
            own = {t["n"]: t["beside_the_beat_min"]/1440 for t in v.get("transits", []) if t.get("beside_the_beat_min")}
            others.append(p.stem[7:])
            beside = max([beside, *map(abs, own.values())])
            protect = .6*max(o["hours"], value(v, "duration"))/24    # never erase a cadence inside P's own transits (longest of the two durations)
            v_clock = dict(period=value(v, "period"), epoch=value(v, "epoch"), hours=value(v, "duration"), own=own)
            for s in sectors:
                keep = (np.abs(measure.phase(s.t, v_clock)) >= .6*v_clock["hours"]/24) | (np.abs(measure.phase(s.t, p_clock)) < protect)
                s.t, s.y, s.sap = s.t[keep], s.y[keep], s.sap[keep]
    whole = planet    # every transit, also those that the odds do not use
    # TRICERATOPS takes one kind of light. Of a star that two missions saw, the one with the most certain depth is used.
    sure = collections.Counter()
    for t in planet.get("transits", []):
        if t.get("state") == "kept" and t.get("depth_err_ppm"):
            sure[t["sector"].split()[0]] += t["depth_err_ppm"]**-2
    if len(sure) > 1:
        best = sure.most_common(1)[0][0]
        planet = dict(planet, transits=[t for t in planet["transits"] if t["sector"].split()[0] == best])
    # TRICERATOPS could not validate with 30 minutes, says its paper. Where three transits and more were seen faster, the slow ones stay out of its light curve (also in state half)
    pace = {s["name"]: s["cadence_s"] for s in planet.get("sectors", []) if s.get("cadence_s")}
    n_fast, slow = verdict.fast_transits(planet)
    if slow and n_fast > 2:
        planet = dict(planet, transits=[t for t in planet["transits"] if verdict.fast(pace.get(t["sector"], 0), [t["sector"]])])
    else:
        slow = 0
    folded = fold(sectors, planet, o)
    folded["slow"] = slow
    return sectors, o, others, beside, whole, planet, folded


def look(record, nn, say):
    """Everything the runs need from the record, once."""
    planet, star, follow = read(record/f"planet_{nn}.json"), read(record/"star.json"), follow_of(record, nn)
    need(planet, f"the record has no planet_{nn}.json. tools/measure makes it")
    need(star, "the record has no star.json. tools/star makes it")
    host = dict(mass=value(star, "star_mass"), rad=value(star, "star_radius"), Teff=value(star, "star_temperature"), plx=value(star, "star_parallax"))
    lacks = [k for k, v in host.items() if v is None]
    need(not lacks, f"star.json has no {', '.join(lacks)}")
    sectors, o, others, beside, whole, planet, folded = record_fold(record, nn, planet)
    folded["periods"], folded["beside"] = other_periods(sectors, whole, o, folded["depth"], beside), beside
    folded["seen"] = len({t["n"] for t in whole.get("transits", []) if t.get("state") == "kept"})
    used = [s for s in sectors if s.name in folded["sectors"]]
    missions = {s.telescope for s in used}
    need(len(missions) == 1, "the used light curves are of several missions. TRICERATOPS takes one")
    mission = missions.pop()
    seconds, _ = verdict.odds_pace(planet, used=used)
    stars, gaia, no, new = scene(record, used[0].sky[:2], 10*(20.25 if mission == "TESS" else 4))
    return dict(planet=planet, star=star, follow=follow, host=host, o=o, others=others, folded=folded, used=used, mission=mission, seconds=seconds, stars=stars, gaia=gaia, no=no, new=new,
                apertures=apertures(used, record, stars), corrected=all(s.kind in ("SPOC", "Kepler", "QLP") for s in used))


def plain(v):
    """Numbers that are the same on every computer."""
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if isinstance(v, bool) or v is None or isinstance(v, (str, int)):
        return v
    return float(f"{float(v):.6g}")


def room():
    """How many processes fit: one for each core, which is half of what the system counts, and 0.8 GB of free memory for each."""
    try:
        free = int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1])/1e6
    except (OSError, TypeError):
        free = 8.
    return max(2, min(max(4, (os.cpu_count() or 4)//2), int(free/.8)))


def samples(record, nn="01"):
    """The main run of a star and one with a changed assumption: the packets with which another computer is tested."""
    main = work(record, nn, say=lambda text: None, only_main=True)
    jobs = [main, {**main, "name": "circular orbits", "circular": True}]
    return [{**j, "key": signature(j)} for j in jobs]


def work(record, nn, quick=False, workers=None, draws=DRAWS, say=lambda text: print(text, flush=True), only_main=False, lean=False, stop=False, gaia=True, pool=None, discover_images=False):
    record = Path(record)
    start = time.time()
    lost = complete.raw.gap(record)    # without the rows of the pixel files no other star can be excluded
    need(not lost, lost)
    d = look(record, nn, say)
    tr, ml, _ = loaded()
    from importlib.metadata import version
    release, right = version("triceratops"), correction(tr, ml)
    f, planet, star, checks, values = d["folded"], d["planet"], d["star"], [], collections.OrderedDict()
    imgs, no_image = images(record, d["follow"], d["stars"], discover_images, require_accounted=True)
    gone = excluded(planet, d["follow"], d["stars"], d["gaia"])
    pixels = {k: float(f"{v:.6g}") for k, v in by_pixels(planet, d["stars"], d["gaia"]).items() if k not in gone}
    text, name, kind, count, ratio, seen = population(record, d["stars"], d["gaia"], say)
    light_ = "T" if d["mission"] == "TESS" else "G"
    imgs, may, no_ = places(imgs, light_)
    no_image += no_
    if discover_images:
        need(imgs, "no eligible contrast curve: " + " | ".join(no_image))
    larger = max(f["factor"], 1.2)    # where the noise is as good as white, still a fifth
    main = dict(name="main", stars=d["stars"], host=d["host"], apertures=d["apertures"], time=f["time"], flux=f["flux"], err=f["err"], depth=f["depth"], period=d["o"]["period"], exposure=f["exposure"], nsamples=f["nsamples"], mission=d["mission"], light=light_,
                curves=[dict(band=i["band"] or may[0], curve=i["curve"]) for i in imgs], out=sorted(gone), field=1, circular=False, corrected=d["corrected"], population=text, draws=draws, larger=larger, right=right)
    told, said_ = gaia_limits(record, gaia if isinstance(gaia, str) else "pairs") if gaia else (None, "left out on demand")
    if any(Path(record).glob("**/gaia_dr4_epoch_image*.fits")):
        checks.append(dict(what="a companion in the pictures of Gaia DR4", state="OK", why=from_pictures(record)[1]+". This is told as something to look at, and the odds do not count it"))
    if gaia and gaia != "molusc" and ORBITS:
        path_, words = from_orbits(record, d["host"]["mass"], d["host"]["plx"])
        if path_:
            told = dict(told or dict(way="pairs", only_pictures=True), orbits=path_)
        said_ += ". Also, "+words
    if told and told["way"] == "molusc" and len(({i["band"] for i in imgs if i["band"]} | set(may if may != [None] else ()))-{light_, "G"}) >= len(SLOTS):
        told, said_ = None, "the images take every kind of light that TRICERATOPS has a place for, so nobody can say how bright a companion is in G"
    if told:
        main["unseen"] = told
    if pixels:
        main["pixels"] = pixels
        checks.append(dict(what="what the pixels say of each neighbour", state="OK", why="how much each counts as a source beside what the odds alone give it, from all stars asked together which of them loses the light (tools/measure): "+", ".join(f"{k} {v:.2g}" for k, v in sorted(pixels.items(), key=lambda q: -q[1])[:12])))
    checks.append(dict(what="companions that Gaia would have shown", state="OK" if told else "NOT DONE", why=said_))
    if only_main:
        return main
    say(f"{f['transits']} transits of {len(f['sectors'])} light curves folded to {len(f['time'])} points with an error of {f['err']*1e6:.1f} ppm, {len(d['stars'])-1} stars around, {len(gone)} excluded, {len(imgs)} images")
    old = read(record/f"fpp_{nn}.json") or {}
    own_keys = {signature({**main, "curves": [dict(c, band=i["band"] or b) for c, i in zip(main["curves"], imgs)]}) for b in may}
    runs = Runs(record/f"fpp_{nn}_trials.csv", workers, say, {r["what"]: r["inputs"] for r in old.get("runs", [])}, keys=own_keys, pool=pool)
    runs.old_scoring = next((c for c in old.get("checks", []) if c.get("what") == "fast scoring"), None)
    runs.gone, told_ = verdict.no_pair(read(record/"catalogues.json"), d["star"], d["o"]["period"], verdict.with_speeds(record, planet))
    if runs.gone:
        say(told_)
        checks.append(dict(what="a pair of stars ruled out by speeds", state="OK", why=f"{told_}. So these scenarios keep this share: {', '.join(f'{k} {left:.9g}' for k, left in runs.gone.items())}. The table of the trials has them whole"))
    base_checks = list(checks)
    try:
        return finish(record, nn, quick, d, main, imgs, may, no_image, gone, (name, kind, count, ratio, seen), runs, release, list(base_checks), collections.OrderedDict(), start, say, lean or stop, stop)
    except SpotMismatch as exc:
        why = str(exc)
        msg = f"{why}; restarting signal {nn} from the start with plain TRICERATOPS in all workers"
        say(f"WARNING: {msg}")
        print(f"WARNING: fpp.py: {msg}", file=sys.stderr, flush=True)
        runs.close()
        (record/f"fpp_{nn}_ahead.csv").unlink(missing_ok=True)
        _evidence_path(record/f"fpp_{nn}_ahead.csv").unlink(missing_ok=True)
        runs = Runs(record/f"fpp_{nn}_trials.csv", workers, say, old=None, force_plain=why, keys=own_keys)
        runs.gone = verdict.no_pair(read(record/"catalogues.json"), d["star"], d["o"]["period"])[0]
        return finish(record, nn, quick, d, main, imgs, may, no_image, gone, (name, kind, count, ratio, seen), runs, release, list(base_checks), collections.OrderedDict(), start, say, lean or stop, stop)
    finally:
        runs.close()


def several(record):
    """Has the star other signals that may vouch for this one? Also one that no list has and that two programs settle (verdict.to_measure). Which of them do is asked later, when all have their odds: until then nothing may be ended for want of a factor."""
    record = Path(record)
    listed = sum(bool(x.get("number")) for x in (read(record/"signals.json") or {}).get("signals") or [])
    return max(sum(1 for _ in record.glob("planet_[0-9][0-9].json")), listed+len(verdict.to_measure(record))) > 1


def make(one):
    """What a main run needs, or why it cannot be. In a process of its own, for the question for the stars behind changes the folder"""
    record, nn = Path(one[0]), one[1]
    try:
        return record, nn, work(record, nn, only_main=True, say=lambda text: None)
    except Exception as exc:    # noqa: the reason is told
        return record, nn, f"{type(exc).__name__}: {str(exc)[:150]}"


def made(some):
    """The main runs of many signals, four at a time: most of it is waiting for Gaia, half a minute for each star."""
    if not some:
        return
    with _pool(min(4, len(some)), preload=True) as pool:
        yield from pool.imap(make, [(str(record), nn) for record, nn in some])


def _append_ahead_row(f, s, r, key, scorer):
    """Append one trial to fpp_NN_ahead.csv with columns [*HEAD, 'key', 'scorer'], upgrading a legacy header if needed."""
    hdr = [*HEAD, "key", "scorer"]
    if not f.is_file():
        with f.open("a", newline="") as h:
            out = csv.writer(h, lineterminator="\n")
            out.writerow(hdr)
            out.writerow(["main", s, *("" if r.get(k) is None else f"{r[k]:.8g}" for k in HEAD if k not in ("run", "seed")), key, scorer])
        return
    with f.open(newline="") as h:
        first = h.readline().strip().split(",")
    if "scorer" not in first:
        rows_old = []
        with f.open(newline="") as h:
            for old_r in csv.DictReader(h):
                rows_old.append(old_r)
        part = f.with_suffix(f".{os.getpid()}.part")
        with part.open("w", newline="") as h:
            w = csv.DictWriter(h, hdr, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            for old_r in rows_old:
                w.writerow({k: old_r.get(k, "") for k in hdr})
            w.writerow({**{k: "" if r.get(k) is None else f"{r[k]:.8g}" for k in HEAD if k not in ("run", "seed")}, "run": "main", "seed": s, "key": key, "scorer": scorer})
        part.replace(f)
        return
    with f.open("a", newline="") as h:
        out = csv.writer(h, lineterminator="\n")
        out.writerow(["main", s, *("" if r.get(k) is None else f"{r[k]:.8g}" for k in HEAD if k not in ("run", "seed")), key, scorer])


def ahead(some, workers=None, say=lambda text: print(text, flush=True), pool=None):
    """The trials of many signals in one pool: some = [(record, nn)]. One signal alone cannot keep the cores of a large computer busy: its last trials wait for each other. First the eight first trials of each, then the main run of those that they do not end.
    Every trial goes to fpp_NN_ahead.csv in its record, with the key of its inputs and its scorer, and work() takes it over if it asks the very same. So nothing is decided here, and a trial that is not needed after all or that is lacking changes no result."""
    jobs, done, done_scorers, plain_reasons = {}, {}, {}, {}
    for record, nn, main in made(some):
        if isinstance(main, str):    # work() will say it for this signal, and the others go on
            say(f"{record.name} {nn}: {main}")
            continue
        if any(c["band"] is None for c in main["curves"]) or len(places(images(record, follow_of(record, nn) or {}, main["stars"])[0], main["light"])[1]) > 1:
            continue    # a filter that nobody names has one run for each that it can be: left to work()
        key = signature(main)
        jobs[record, nn], done[record, nn], done_scorers[record, nn] = {**main, "name": "main", "key": key}, {}, []
        f = record/f"fpp_{nn}_ahead.csv"
        if f.is_file():
            _, why = trials_scorer(f, keys=key, want=_want_scorer())
            if why:
                plain_reasons[record, nn] = why
                jobs[record, nn] = {**jobs[record, nn], "plain": True, "plain_why": why}
            ev_sc = _read_scorers(_evidence_path(f))
            with f.open(newline="") as h:
                for r in csv.DictReader(h):
                    if r.get("key") == key and (row := whole(r)):
                        sd = int(r["seed"])
                        sc = (r.get("scorer") or ev_sc.get((key, sd)) or "").strip()
                        if sc:
                            done_scorers[record, nn].append(sc)
                        done[record, nn][sd] = row
        if _plain_requested() and (record, nn) not in plain_reasons:
            jobs[record, nn] = {**jobs[record, nn], "plain": True}

    pool, mine = pool or _pool(workers or room()), pool is None

    def through(seeds, who, prev_seeds=()):
        todo = [(w, s) for w in who for s in seeds if s not in done[w]]
        say(f"{len(todo)} trials for {len(who)} signals")
        restarted = set()
        for (w, s), r in zip(todo, pool.imap(trial, _attach_unseen_pre([(jobs[w], s) for w, s in todo]))):
            if w in restarted:
                continue    # discard remaining in-flight fast trials of a signal that switched to plain
            if "failed" in r:
                say(f"{w[0].name} {w[1]}: {r['failed']}")
                continue
            sc = r.get("scorer") or ""
            if _is_plain_restart(sc) and w not in plain_reasons:
                plain_reasons[w] = sc
                restarted.add(w)
                msg = f"{w[0].name} {w[1]} seed {s}: {sc}; discarding fast ahead trials and re-running signal from the start in plain TRICERATOPS"
                say(f"WARNING: {msg}")
                print(f"WARNING: fpp.py: {msg}", file=sys.stderr, flush=True)
                f = w[0]/f"fpp_{w[1]}_ahead.csv"
                f.unlink(missing_ok=True)
                _evidence_path(f).unlink(missing_ok=True)
                done[w], done_scorers[w] = {}, []
                jobs[w] = {**jobs[w], "plain": True, "plain_why": sc}
                continue
            f = w[0]/f"fpp_{w[1]}_ahead.csv"
            trials_scorer([*done_scorers[w], sc], f.name, want=_want_scorer(plain_reasons.get(w)))
            if _is_plain_restart(sc):
                say(f"WARNING: {w[0].name} {w[1]} seed {s} scored by plain TRICERATOPS ({sc})")
            done[w][s] = {k: r.get(k) for k in HEAD if k not in ("run", "seed")}
            if sc:
                done_scorers[w].append(sc)
            if isinstance(r.get("_detail"), dict) or sc:
                rec = dict(key=jobs[w]["key"], seed=s)
                if isinstance(r.get("_detail"), dict):
                    rec["detail"] = r["_detail"]
                if sc:
                    rec["scorer"] = sc
                with _evidence_path(f).open("a") as eh:
                    eh.write(json.dumps(rec, allow_nan=False)+"\n")
            _append_ahead_row(f, s, r, jobs[w]["key"], sc)
        if restarted:
            all_seeds = [*prev_seeds, *seeds]
            through(all_seeds, [w for w in who if w in restarted])

    def goes_on(w):
        planet, catalogues = read(w[0]/f"planet_{w[1]}.json"), read(w[0]/"catalogues.json")
        gone = verdict.no_pair(catalogues, read(w[0]/"star.json"), value(planet, "period"), verdict.with_speeds(w[0], planet))[0]
        return all(s in done[w] for s in range(1, FIRST+1)) and not beyond([[without(done[w][s], gone) for s in range(1, FIRST+1)]], several(w[0]))
    try:
        through(range(1, FIRST+1), list(jobs))
        through(range(101, 101+MAIN[0]), [w for w in jobs if goes_on(w)], prev_seeds=range(1, FIRST+1))
    finally:
        if mine:
            pool.terminate()
            pool.join()


def summarize_evidence(rows, left_in=None):
    """Aggregate per-trial raw evidence, per-rival odds, and per-scenario ESS/largest-draw diagnostics for fpp_NN.json."""
    det = [(r["seed"], r["_detail"]) for r in rows if isinstance(r.get("_detail"), dict)]
    if not det:
        return None
    left_in = left_in or {}
    evs = [d["ln_evidence"] for _, d in det if d.get("ln_evidence") is not None]
    evs_p = [d["ln_evidence_plain"] for _, d in det if d.get("ln_evidence_plain") is not None]

    def _agg_sc(entries):
        lnz = [e["ln_z"] for e in entries if e.get("ln_z") is not None]
        lnz_u = [e["ln_z_used"] for e in entries if e.get("ln_z_used") is not None]
        ess = [e["ess"] for e in entries if e.get("ess") is not None and e.get("finite")]
        big = [e["largest"] for e in entries if e.get("largest") is not None and e.get("finite")]
        out = dict(ln_z_mean=statistics.fmean(lnz) if lnz else None, ln_z_used_mean=statistics.fmean(lnz_u) if lnz_u else None, n_finite=len(lnz))
        if ess:
            out.update(ess_median=statistics.median(ess), ess_min=min(ess), largest_draw_median=statistics.median(big), largest_draw_max=max(big))
        return out

    scenarios = {s: _agg_sc([d["scenarios"][s] for _, d in det if s in (d.get("scenarios") or {})]) for s in OWN}
    rival_ids = list(dict.fromkeys(w for _, d in det for w in (d.get("rivals") or ())))
    mean_nfpp = statistics.fmean(r["nfpp"] for r in rows) if rows else 0.
    rivals = []
    for w in rival_ids:
        rs = [d["rivals"][w] for _, d in det if w in (d.get("rivals") or {})]
        nfpps = [x["nfpp"] for x in rs if x.get("nfpp") is not None]
        nfpps_p = [x["nfpp_plain"] for x in rs if x.get("nfpp_plain") is not None]
        ln_w = [x["ln_w"] for x in rs if x.get("ln_w") is not None]
        ln_wp = [x["ln_w_plain"] for x in rs if x.get("ln_w_plain") is not None]
        ln_wr = [x["ln_w_raw"] for x in rs if x.get("ln_w_raw") is not None]
        ln_tp = [x["ln_odds_vs_tp"] for x in rs if x.get("ln_odds_vs_tp") is not None]
        nf = statistics.fmean(nfpps) if nfpps else 0.
        sc_names = list(dict.fromkeys(sc for x in rs for sc in (x.get("scenarios") or ())))
        info = left_in.get(w) or {}
        rivals.append(dict(
            id=w,
            share=rs[0].get("share"),
            **({"pixel": rs[0]["pixel"]} if rs[0].get("pixel") is not None else {}),
            **({"needs": info["needs"], "blank": info["blank"]} if info else {}),
            nfpp=nf,
            nfpp_plain=statistics.fmean(nfpps_p) if nfpps_p else 0.,
            share_of_nfpp=nf/mean_nfpp if mean_nfpp > 0 else 0.,
            ln_w_mean=statistics.fmean(ln_w) if ln_w else None,
            ln_w_plain_mean=statistics.fmean(ln_wp) if ln_wp else None,
            ln_w_raw_mean=statistics.fmean(ln_wr) if ln_wr else None,
            ln_odds_vs_tp_mean=statistics.fmean(ln_tp) if ln_tp else None,
            n_finite=len(ln_w),
            scenarios={sc: _agg_sc([x["scenarios"][sc] for x in rs if sc in (x.get("scenarios") or {})]) for sc in sc_names},
        ))
    rivals.sort(key=lambda r: (-r["nfpp"], r["id"]))
    trials = [dict(seed=seed, ln_evidence=d.get("ln_evidence"), ln_evidence_plain=d.get("ln_evidence_plain"),
                   scenarios=d.get("scenarios") or {}, rivals=d.get("rivals") or {}) for seed, d in det]
    return dict(ln_evidence=statistics.fmean(evs) if evs else None, ln_evidence_plain=statistics.fmean(evs_p) if evs_p else None,
                scenarios=scenarios, rivals=rivals, trials=trials)


def finish(record, nn, quick, d, main, imgs, may, no_image, gone, back, runs, release, checks, values, start, say, lean=False, stop=False):
    """The runs in their order, and the output."""
    f, planet, right = d["folded"], d["planet"], main["right"]
    first_n = QUICK[0] if quick else FIRST
    # The first trials. Only their scatter is used, and the number is written down before anything else is run.
    # With a filter that nobody names there is one main run for each that it can be, and the one with the highest chance stands.
    each_ = [{**main, "curves": [dict(c, band=i["band"] or b) for c, i in zip(main["curves"], imgs)]} for b in may]
    unnamed = next((i for i in imgs if not i["band"]), None)
    as_ = lambda b: f"the image {unnamed['name']} as {LIGHTS[b]}" if len(may) > 1 else "main"
    firsts = runs.run([({**m, "name": "first trials"+(f", {as_(b)}" if len(may) > 1 else "")}, range(1, first_n+1)) for b, m in zip(may, each_)])
    first = [r for some in firsts for r in some]
    need(all(len(some) == first_n for some in firsts), f"the main run failed: {next(iter(runs.why.values()), None)}")
    scatters = [enough([r["fpp"] for r in some], SURE, MAIN) for some in firsts]
    (n, scatter), each = max(scatters), max(enough([r["fpp"] for r in some], SURE_EACH, EACH)[0] for some in firsts)
    if quick:
        n, each = QUICK[1], QUICK[2]
    over = stop and beyond(firsts, several(record))
    if over:
        n = first_n
    far, low_, most = not quick and clear(first), not quick and not clear(first) and all(map(low_enough, firsts)), n
    if (far or low_) and not over:
        n, each = MAIN[0], FAR
    lost = not quick and not over and hopeless(first)
    if lost:
        n, each = QUICK[1], QUICK[2]
    settled = f"The first {first_n} trials scatter by {100*scatter:.0f} per cent of their mean. "+(f"All of them together lie above {over}, so the signal misses the limits whatever more trials say: none were run." if over else f"A first look: {n} trials, whatever the scatter." if quick else f"All of them lie above nine tenths, which nothing brings below the limits any more: {n} trials, and {each} for each changed assumption." if lost else f"All of them lie below a tenth of both limits, or all above one half, so a rougher mean decides as well: {n} trials, and {each} for each other run." if far else f"All the same, the mean of {n} trials lies far below both limits, so {n} are run, and {each} for each other run." if low_ else
              f"An error of the mean of {100*SURE:.0f} per cent needs {math.ceil((scatter/SURE)**2-1e-9)} trials, at least {MAIN[0]} and at most {MAIN[1]} are run: {n}. The other runs have {each}, for {100*SURE_EACH:.0f} per cent, at least {EACH[0]} and at most {EACH[1]}.")
    say(settled)

    def worst_of(n):
        """The main run, and which light the image without a filter has in it."""
        got = runs.run([({**m, "name": as_(b)}, range(101, 101+n)) for b, m in zip(may, each_)])
        need(all(len(some) == n for some in got), f"the main run failed: {next(iter(runs.why.values()), None)}")
        return max(zip(got, range(len(may))), key=lambda t: statistics.fmean(r["fpp"] for r in t[0]))
    rows, k = max(zip(firsts, range(len(may))), key=lambda t: statistics.fmean(r["fpp"] for r in t[0])) if over else worst_of(n)
    if low_ and not over and mean_range([r["fpp"] for r in rows])[2] > FPP/2 and most > n:    # it came nearer than the first trials said
        n = most
        settled += f" The range of the mean then reached over half of the limit, so {n} trials were run."
        rows, k = worst_of(n)
    main = each_[k] if unnamed else main
    if len(may) > 1 and not over:
        runs.forget(as_(may[k]))
        rows = runs.run([(main, range(101, 101+n))])[0]    # nothing new is drawn for it: these are the same inputs and seeds
        say(f"{unnamed['name']}: nobody names its filter, and the chance is highest as {LIGHTS[may[k]]}")
    imgs = [dict(i, band=i["band"] or may[k]) for i in imgs]
    colours = None
    if main["light"] != "T" or any(i["band"] in "GV" for i in imgs):
        colours = dict(light="T", curves=[dict(band="T" if i["band"] in ("G", "V") else i["band"], curve=i["curve"]) for i in imgs])
    mean, low, high = mean_range([r["fpp"] for r in rows])
    say(f"main run: {mean:.3g} ({low:.3g} to {high:.3g})")
    left_in = sources(main) if len(d["stars"]) > len(gone)+1 else {}
    unknown = [who for who, s in left_in.items() if s["blank"]]
    some_ways = ways(main, imgs, planet, d["star"], gone, colours, unknown)
    left = f.get("periods") or []
    if len(left) > 1:    # two transits or three, and more than one period between them. Is it a planet with each of them? The shortest and the longest say so, and the one up to which 95 per cent of the chance lie
        body = weighed(left)[0]
        some_ways += [(name, "another period", dict(period=float(p)), f"With {say_} that the {'two' if f.get('seen') == 2 else 'three'} transits leave, {p:.4f} days,") for name, say_, p in (
            ("the shortest period that fits", "the shortest period", min(left)), ("the period up to which 95 per cent lie", "the period up to which 95 per cent of the chance lie, among those", body), ("the longest period that fits", "the longest period", max(left)))
            if name.startswith(("the shortest", "the longest")) or min(left) < p < max(left)]
    if quick:
        some_ways = [w for w in some_ways if w[0] in ("without any image", "all neighbours left in", "larger errors")]
    lean = lean and mean < LEAN
    if lean:    # the rules ask the main run, and the others only where it says that a planet is less likely than anything else
        some_ways = [w for w in some_ways if w[1] == "another period"]
    if over:
        some_ways = []
    if lost:    # what a piece of evidence was worth matters for a planet only
        some_ways = [w for w in some_ways if w[1] == "assumption"]
    if len(may) > 1:
        some_ways = [(as_(b), "assumption", dict(curves=m["curves"]), f"With {as_(b)}, for nobody names its filter,") for b, m in zip(may, each_) if b != may[k]]+some_ways
    main_near = max(statistics.fmean(r["nfpp"] for r in rows), statistics.fmean(r["nfpp_plain"] for r in rows))
    # The runs with another filter were as long as the main run, to find the worst of them, and all of their trials count. TIC 230091879: four of twenty stood in the record, and tools/again, which takes all, found another number.
    long_ = lambda what: n if len(may) > 1 and what in {as_(b) for b in may} else each
    base_of = lambda many: statistics.fmean(r["fpp"] for r in rows[:many])    # compared with the same random numbers
    base = base_of(each)

    def tell(what, kind, change, begin, got):
        out = dict(what=what, kind=kind, fpp=None, range=None, nfpp=None, fpp_plain=None, nfpp_plain=None, trials=len(got), sentence="", change=change)
        many = long_(what)
        base = base_of(many)
        if len(got) < many:
            return {**out, "sentence": f"{begin.rstrip(',')} the run failed: {runs.why.get(what, 'no reason given')}."}
        m, a, b = mean_range([r["fpp"] for r in got])
        near, *as_printed = (statistics.fmean(r[k] for r in got) for k in ("nfpp", "fpp_plain", "nfpp_plain"))
        times = m/base if base else math.inf
        say_ = lambda x: f"{float(f'{x:.2g}'):g}"
        word = ("about that of the main run" if .8 < times < 1.25 else "not told apart from that of the main run by this many trials" if a <= base <= b
                else f"{say_(times)} times that of the main run" if times > 1 else f"{say_(1/times)} times less than in the main run" if times else "nothing at all")
        more = f" The part of known neighbours is then {max(near, as_printed[1]):.2g}, above the limit of {NFPP}." if max(near, as_printed[1]) >= NFPP > main_near else ""    # both corrected and printed NFPP must stay below the limit
        if kind == "assumption" and "err" not in change and (worse_by := against(got, rows[:many])) > AGAINST:    # with other errors the evidence has another scale
            out["kind"] = "against the data"
            more += f" But then the light curve fits e^{worse_by:.0f} times worse, so the data rule this assumption out."
        return {**out, "fpp": m, "range": [a, b], "nfpp": near, "fpp_plain": as_printed[0], "nfpp_plain": as_printed[1], "sentence": f"{begin} the chance of another cause is {m:.2g} ({a:.2g} to {b:.2g}), {word}.{more}"}
    got = runs.run([({**main, **change, "name": what}, range(101, 101+long_(what))) for what, _, change, _ in some_ways])
    got_by = {w[0]: g for w, g in zip(some_ways, got)}
    depends = [tell(*w, g) for w, g in zip(some_ways, got)]
    worst = None if quick or lean else two_worst(depends, base)
    if worst:
        a, b = worst
        w = (f"{a['what']} and {b['what']} together", "assumption", {**a["change"], **b["change"]}, f"With the two worst changes together, {a['what']} and {b['what']},")
        depends.append(tell(*w, runs.run([({**main, **w[2], "name": w[0]}, range(101, 101+each))])[0]))
    listed = None
    companion_path = record/"companions.json"
    if companion_path.is_file() and not over:
        import companion_odds
        raw = [runs.rows["main",r["seed"]] for r in rows]
        need(all("_detail" in r for r in raw), "listed stars require the trial evidence file")
        updated, listed = companion_odds.calculate(companion_path,main,d,raw,sys.modules[__name__])
        rows, baseline = companion_odds.install(runs,updated,listed,sys.modules[__name__])
        depends.append(baseline)
        mean, low, high = mean_range([r["fpp"] for r in rows])
        checks.append(dict(what="listed companions", state="NOT DONE" if listed["missing"] or listed["incomplete"] or listed.get("velocity_guard") else "OK",
                           why="See listed_companions for the host hypotheses, exclusions and missing measurements. First trials and other runs retain the original field. Solar defaults apply only to the odds."))
    bound_chances = bound(main)
    for (run_name, _), r in runs.rows.items():
        if run_name == "main":
            r["companion_chance_planet"], r["companion_chance_pair"] = bound_chances
    runs.write()    # without the trials of runs that are no longer there

    def add(name, v, unit, how, plus=None, minus=None, source="fpp.py"):
        values[name] = dict(value=v, err_plus=plus, err_minus=minus, unit=unit, how=how, source=source)

    def check(what, state, why, **more):
        checks.append(dict(what=what, state=state, why=why, **more))
    if listed:
        add("planet_radius_diluted", listed["radius_earth"], "Earth radii", "Ciardi et al. 2015 eq. 5, Furlan et al. 2017 eqs. 5–7, primary host with aperture dilution", source="companions.json")
    near, near_low, near_high = mean_range([r["nfpp"] for r in rows])
    what = f"mean of {n} trials with TRICERATOPS {release}"
    add("fpp", mean, None, f"{what}, range of the mean from drawing its trials again", high-mean, mean-low)
    add("fpp_upper_95", high, None, "upper end of the 95 per cent range of that mean")
    add("fpp_lower_95", low, None, "lower end of the 95 per cent range of that mean")
    add("fpp_median", statistics.median(r["fpp"] for r in rows), None, "median of the trials")
    add("fpp_smallest_trial", min(r["fpp"] for r in rows), None, "smallest of the trials")
    add("fpp_largest_trial", max(r["fpp"] for r in rows), None, "largest of the trials")
    add("fpp_trials_above_the_limit", sum(r["fpp"] >= FPP for r in rows), f"of {n} trials", f"trials with {FPP} or more")
    add("fpp_all_trials_as_one", pooled(rows), None, "evidence of all trials put together, as one long trial would give it")
    add("nfpp", near, None, f"{what}, share of the known neighbours"+(", corrected for their light" if right else ""), near_high-near, near-near_low)
    add("nfpp_upper_95", near_high, None, "upper end of the 95 per cent range of that mean")
    add("fpp_plain", statistics.fmean(r["fpp_plain"] for r in rows), None, "as TRICERATOPS prints it, without the correction for the light of neighbours")
    add("nfpp_plain", statistics.fmean(r["nfpp_plain"] for r in rows), None, "as TRICERATOPS prints it, without the correction for the light of neighbours")
    for s in [*OWN, "neighbours"]:
        add(f"share_{s}", statistics.fmean(r[s] for r in rows), None, f"mean share of {s}")
    for name, v, of in zip(("companion_chance_planet", "companion_chance_pair"), bound_chances, ("a planet", "a pair of stars that eclipse each other")):
        add(name, v, None, f"the chance of an unseen bound companion that the scenarios with {of} count with, mean of its draws")
    dtp = values["share_DTP"]["value"]
    if runs.gone:
        add("fpp_with_a_pair_of_stars", statistics.fmean(runs.rows[("first trials"+(f", {as_(may[k])}" if len(may) > 1 else "")) if over else "main", r["seed"]]["fpp"] for r in rows), None, f"with the scenarios {', '.join(runs.gone)} left in whole, as if Gaia had no speeds")
    add("fpp_if_no_background_star_is_blended", mean/(1-dtp) if dtp < 1 else None, None, "upper limit: planets of the target with a background star beside it counted as nothing")
    add("trials", n, None, settled)
    add("systems_per_trial", main["draws"], None, "systems drawn for each scenario")
    add("light_curve_points", len(f["time"]), None, "points of the folded light curve")
    add("light_curve_error", f["err"]*1e6, "ppm", "error of one point, with the noise factor of each sector")
    add("light_curve_exposure", f["exposure"]*1440, "min", "one measurement and one bin together")
    add("transits_folded", f["transits"], None, "transits in the folded light curve")
    add("cadence", d["seconds"], "s", "one measurement of the light curves")
    add("background_stars", back[2], "in a tenth of a square degree", f"{back[1]}, {back[0]}")
    all_in = next((r for r in depends if r["what"] == "all neighbours left in"), None)
    if all_in and all_in["fpp"] is not None:
        add("fpp_with_all_neighbours", all_in["fpp"], None, "the run in which no neighbour is excluded", all_in["range"][1]-all_in["fpp"], all_in["fpp"]-all_in["range"][0])
        add("nfpp_with_all_neighbours", all_in["nfpp"], None, "the run in which no neighbour is excluded")
    elif not gone and not main.get("pixels"):
        add("fpp_with_all_neighbours", mean, None, "the main run: no neighbour is excluded in it", high-mean, mean-low)
        add("nfpp_with_all_neighbours", near, None, "the main run: no neighbour is excluded in it")
    wide = next((r for r in depends if r["what"].startswith("image cut")), None)
    if wide and wide["fpp"] is not None:
        add("fpp_without_the_wide_image_effect", wide["fpp"], None, f"every image used only out to {BLIND} arcsec", wide["range"][1]-wide["fpp"], wide["fpp"]-wide["range"][0])

    # The limits of published validations, see verdict.py
    snr, formal, strong = verdict.strength(planet)
    if snr:
        add("signal_to_noise", snr, None, "depth over its error, with the measured noise")
    near_worse = max(near, values["nfpp_plain"]["value"])
    parts = [("high cadence", verdict.fast(d["seconds"], f["sectors"]), f"one measurement every {d['seconds']:.0f} s. The authors used 2 minutes; with 30 minutes they found no region where planets can be confidently validated"),
             (f"signal over noise of {SNR:.0f} or more", strong, "not measured" if snr is None else f"{snr:.1f}"+("" if formal is None else f", and {formal:.1f} with the formal error")), (f"NFPP below {NFPP}", near_worse < NFPP, f"{near_worse:.2g}"), (f"FPP below {FPP}", mean < FPP, f"{mean:.2g}, sure within {low:.2g} to {high:.2g}")]
    for what, ok, why in parts:
        check("limit of published validations: "+what, "NOT DONE" if ok is None else "OK" if ok else "DIFFERS", why)
    # What was done to the inputs
    check("number of trials settled before the result", "OK" if not quick else "DIFFERS", settled)
    if over:
        check(STOPPED, "NOT DONE", f"only the first {first_n} trials were made, because their mean lies above {over}. Enough to say that the signal is not validated, and not that it is a false alarm")
    sure = (high-low)/2/mean if mean else 0
    check("how sure the mean is", "OK" if (high < FPP) == (low < FPP) else "DIFFERS", f"{mean:.3g}, with other trials between {low:.3g} and {high:.3g}, that is {100*sure:.0f} per cent to both sides"+("" if (high < FPP) == (low < FPP) else f". The limit of {FPP} lies in this range"))
    one = values["fpp_all_trials_as_one"]["value"]
    check("mean of the trials against all trials as one", "OK" if low <= one <= high else "DIFFERS", f"{mean:.3g} and {one:.3g}. The two part when few of the drawn systems fit the light curve")
    check("correction for the light of neighbours", "OK" if right else "NOT DONE", " ".join(correction.__doc__.split("\n\n")[1].split())+f" NFPP {near:.3g} with it, {values['nfpp_plain']['value']:.3g} without." if right else
          f"the code of TRICERATOPS {release} is not the one that was read, so whether it needs the correction is not known. The plain values stand")
    check("runs beside the main one", "OK", f"each was run, none was worked out from another one. They have the first {each} random numbers of the main run and are compared with the same trials of it")
    check("priors", "OK", "those of TRICERATOPS for one planet. That a star has more planets makes each likelier, but is not counted")
    if f.get("periods") is not None:
        import measure
        weights = measure.shares(sorted(f["periods"])) if f["periods"] else []
        add("periods_left", len(f["periods"]), None, "periods that fit all transits and against which no data speak")
        if f["periods"]:
            add("period_shortest", min(f["periods"]), "d", "the shortest of these, which is the likeliest"), add("period_shortest_share", weights[0], None, "its share of the chance, each counted as the power -8/3 of its period (Kipping 2018)"), add("period_longest", max(f["periods"]), "d", "the longest of these")
            add("period_of_95", weighed(f["periods"])[0], "d", "up to this one lie 95 per cent of the chance, each counted as the power -8/3 of its period (Kipping 2018)"), add("periods_weight", weighed(f["periods"])[1], None, "the exact share up to there")
        period_listed = len(f["periods"]) == 1 and abs(f["periods"][0]/d["o"]["period"]-1) < .001
        some = list(zip(sorted(f["periods"]), weights))
        check("three transits fix the period" if f.get("seen") == 3 else "two transits fix the period", "OK" if period_listed else "DIFFERS", ("the data exclude every other one" if period_listed else f"{len(some)} fit: "+", ".join(f"{p:.4f} days with {100*q:.0f} per cent of the chance" for p, q in some[:4])+(f", then {', '.join(f'{p:.1f}' for p, _ in some[4:30])}" if len(some) > 4 else ""))
              +(f". Each dip was looked for up to {1440*f['beside']:.0f} min early and late, because another planet of the star comes that far beside its beat" if f.get("beside") else ""))
    check("light curve and apertures of the same sectors", "OK" if not f["lost"] else "DIFFERS", f"{len(f['sectors'])} light curves and as many apertures: {', '.join(f['sectors'])}"+(f". {f['lost']} transits of the measured planet are in light curves that the record does not have" if f["lost"] else "")+(f". The transits of planet {', '.join(d['others'])} were taken out" if d["others"] else ""))
    if f.get("slow"):
        check("light curves with 30 minutes", "OK", f"{f['slow']} transits were seen with 30 minutes only. They are measured, and left out of the light curve for the odds")
    check("scatter outside of the transit", "OK" if f["enlarged"] == 1 else "DIFFERS", f"{f['scatter']:.2f} times the error of a point"+("" if f["enlarged"] == 1 else ". The errors were enlarged by it"))
    check("light of neighbours in the light curve", "OK", "taken out by the mission, so the depth is that of the target" if d["corrected"] else "still in the light curves of K2, so it is taken out here with the share of the target in the aperture")
    check("mission and colours", "OK", f"{d['mission']}: its limb darkening, and all companions, neighbours and background stars as bright as in {'the light of TESS' if main['light'] == 'T' else 'the light of Gaia G, which is close to that of Kepler'}")
    for s in d["stars"][1:]:
        if s["ID"] in gone:
            check(f"neighbour {s['ID']} at {s['sep']:.1f} arcsec", "OK", f"left out, by {gone[s['ID']]}. The run with all neighbours has it in")
    has = lines(planet, d["stars"], d["gaia"])
    silent = [s for s in d["stars"][1:] if s["ID"] in left_in and has.get(s["ID"], dict(beyond=True)).get("beyond")]    # such a line is in none of the counts that the verdict reads
    if silent and (planet.get("neighbours") or []):    # where no pixels were measured at all, a rule of the verdict asks for the odds alone
        # TOI-7103.02: a star 74 arcsec away got 57 per cent of the chance. The images clear it, but tools/measure had left it out without a word, and silence was read as "not excluded".
        check("possible sources without a line of the pixels", "NOT DONE", f"{len(silent)} neighbours count as possible sources in the odds, and planet_{nn}.json has no line that tells whether their pixels lose light: "+", ".join(f"{s['ID']} at {s['sep']:.1f} arcsec, which has to lose {100*left_in[s['ID']]['needs']:.2g} per cent of its light" for s in silent[:12])+". tools/measure has to look at them")
    if unknown:
        check("neighbours of which nobody knows mass, size or temperature", "OK", f"{len(unknown)} could still make the dip: {', '.join(unknown[:12])}. The odds take the Sun for them, as the original does, and a run with small red stars instead shows whether it matters")
    bound_est = [who for who, s in left_in.items() if s.get("bound_est")]
    if bound_est:
        check("bound neighbours estimated from host distance", "OK", f"{len(bound_est)} bound neighbours lacked mass, size or temperature: {', '.join(bound_est[:12])}. Estimated from the host's distance and the brightness-to-mass relation instead of taking the Sun")
    old_, broken = [x for x in d["no"] if x not in d["gaia"]], [x for x in d["no"] if x in d["gaia"]]
    if old_:
        check("entries of the TESS catalogue that are no star of their own", "OK", f"{len(old_)} left out, marked so there, without a brightness, or seen by an old survey where Gaia has no star: {', '.join(old_[:20])}")
    if broken:
        check("entries of Gaia that are no star of their own", "OK", f"{len(broken)} left out: {', '.join(broken)}. The solution is broken, and the star that had this number stands in the same list under another one, at the same place and as bright as before")
    if d["new"]:
        check("stars that only Gaia has", "OK", f"{len(d['new'])} added: {', '.join(d['new'][:20])}")
    if not imgs:
        check("images", "NOT DONE", "no image with a contrast curve: unseen stars are counted out to "+f"{BLIND} arcsec")
    for i in imgs:
        reach = i["curve"][-1][0]
        check(f"image {i['name']}", "DIFFERS" if i["companion"] or reach > WIDE else "OK", f"used from {i['curve'][0][0]:.3g} to {reach:.3g} arcsec, as {LIGHTS[i['band']]}"
              +(f". It shows a companion ({i['companion']}). TRICERATOPS does not know that and still counts the star as single" if i["companion"] else "")
              +(f". Background stars too faint for it are counted over its whole width, and most of them count as a planet, so the chance comes out too small. Without that effect: {wide['fpp']:.2g}" if reach > WIDE and wide and wide["fpp"] is not None else ""))
    if len(may) > 1:
        check("filter of an image that nobody names", "DIFFERS", f"{unnamed['name']}: the odds were worked out as {', as '.join(LIGHTS[b] for b in may)}. As {LIGHTS[may[k]]} the chance is highest, and that one stands")
    for x in no_image:
        check("image not used", "NOT DONE", x)
    name, kind, count, ratio, seen = back
    check("number of background stars", "NOT DONE" if ratio is None else "OK" if .5 < ratio < 2 else "DIFFERS", f"{name} of {kind}: {count} stars in a tenth of a square degree"+(f", {ratio:.2f} times what Gaia has around the star, brighter than magnitude 19 ({seen} stars)" if ratio else f". Gaia has too few stars around ({seen}) to compare")+(". Gaia sees no star fainter than about 21, so faint ones are missing" if kind == "Gaia" else ""))
    for r in depends:
        if r["fpp"] is None:
            check(f"run {r['what']}", "NOT DONE", r["sentence"])
    if lean and not over:
        check("runs with other assumptions", "NOT DONE", "left out, because only the verdict was asked for, and it follows the main run. tools/fpp without --lean adds them, and a paper needs them")
    if quick:
        check("first look", "DIFFERS", "few trials and not all runs. Start it again without --quick before anything is said about the signal")
    ev_all = {}
    if ev_main := summarize_evidence(rows, left_in):
        ev_all["main"] = ev_main
        ess_terms = [(s, sc["ess_median"], sc["largest_draw_max"]) for s, sc in ev_main["scenarios"].items() if sc.get("ess_median") is not None]
        ess_terms += [(f"{r['id']}:{s}", sc["ess_median"], sc["largest_draw_max"]) for r in ev_main["rivals"] for s, sc in r["scenarios"].items() if sc.get("ess_median") is not None]
        if ess_terms:
            worst_ess = sorted(ess_terms, key=lambda t: t[1])[:4]
            check("effective number of draws per scenario", "OK", "smallest median effective draws across scenarios with finite support: "+", ".join(f"{name} {e:.3g} (largest draw up to {100*b:.2g}%)" for name, e, b in worst_ess)+". Told and does not decide")
    if "all neighbours left in" in got_by:
        left_in_all = sources(dict(main, out=[]))
        if ev_nbr := summarize_evidence(got_by["all neighbours left in"], left_in_all):
            ev_all["all_neighbours_left_in"] = ev_nbr
    all_sc = [(rn, sd, r.get("scorer") or "") for (rn, sd), r in runs.rows.items() if r.get("scorer")]
    fast_sc = [x for x in all_sc if x[2].startswith("fast:")]
    plain_sc = [x for x in all_sc if x[2].startswith("plain:")]
    fb_sc = [x for x in all_sc if x[2].startswith("plain_fallback:")]
    mm_sc = [x for x in all_sc if x[2].startswith("plain_mismatch:")]
    prev_sc = getattr(runs, "old_scoring", None)
    restart_sc = runs.force_plain or runs.ahead_plain
    restart_tag, restart_why = _split_scorer(restart_sc)
    mismatch_why = restart_why if restart_tag == "plain_mismatch" else (_split_scorer(mm_sc[0][2])[1] if mm_sc else None)
    fallback_why = restart_why if restart_tag == "plain_fallback" else None
    if mismatch_why:
        sc_state = "DIFFERS"
        sc_why = f"{mismatch_why}; signal worked out again from the start with plain TRICERATOPS in all workers ({len(runs.rows)} trials)"
        say(f"WARNING: fast scoring: {sc_why}")
    elif fallback_why or fb_sc:
        reasons = "; ".join(dict.fromkeys([*([fallback_why] if fallback_why else []), *(_split_scorer(x[2])[1] or x[2] for x in fb_sc)]))
        sc_state, sc_why = "DIFFERS", f"plain TRICERATOPS scored {len(runs.rows)} trials because fast kernel could not be used ({reasons})"
        say(f"WARNING: fast scoring: {sc_why}")
    elif not runs.scorers and prev_sc:
        sc_state, sc_why = prev_sc["state"], prev_sc["why"]
    elif prev_sc and prev_sc.get("state") == "DIFFERS":
        sc_state, sc_why = prev_sc["state"], prev_sc["why"]
    elif plain_sc and not fast_sc:
        sc_state, sc_why = "OK", f"plain TRICERATOPS (AUTOLAB_PLAIN=1) scored {len(plain_sc)} trials"
    elif fast_sc:
        sc_state, sc_why = "OK", f"fpp_fast (fpp_kernels.c) scored {len(fast_sc)} trials"
    else:
        sc_state, sc_why = "OK", "all trials reused from earlier run"
    check("fast scoring", sc_state, sc_why)
    keys = {**{name: first_n for name in runs.keys if name.startswith("first trials")}, **({} if over else {"main": n}), **{r["what"]: r["trials"] for r in depends}}
    _public = HERE.parents[1]/"PUBLIC"    # a public copy has no git, only the number of the commit that it was made from
    try:
        _got = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True)
        _sha = _got.stdout.strip() if _got.returncode == 0 else None
    except OSError:
        _sha = None
    _sha = _sha or (_public.read_text().strip()[:12] if _public.is_file() else None)
    _lc_names = sorted(x["name"] for x in (verdict.read(record/"data.json") or {}).get("files", []) if x.get("what") == "light curve" and not x.get("error") and x.get("name"))
    _lc_sum = hashlib.sha256("\n".join(_lc_names).encode()).hexdigest()[:16] if _lc_names else None
    out = dict(what_this_is=f"The chance that signal {nn} is no planet, by fpp.py with TRICERATOPS {release}. No number was typed.",
               **({"listed_companions":listed} if listed else {}),
               **(dict(image_sources=[i["provenance"] for i in imgs], image_companions=imgs[0]["proof"]) if imgs else {}),
               at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)), version=release, **({"commit": _sha} if _sha else {}), **({"light_sum": _lc_sum} if _lc_sum else {}),
               values=values, checks=checks,
               depends_on=[{k: r[k] for k in ("what", "kind", "fpp", "range", "nfpp", "fpp_plain", "nfpp_plain", "trials", "sentence")} for r in depends], runs=[dict(what=k, trials=v, inputs=runs.keys[k]) for k, v in keys.items()],
               **(dict(evidence=ev_all) if ev_all else {}),
               **(dict(periods=[dict(period_d=p, share=q) for p, q in some]) if f.get("periods") else {}), light_curve=dict(days=[float(x) for x in f["time"]], flux_minus_one_ppm=[(float(x)-1)*1e6 for x in f["flux"]]))
    path, out = record/f"fpp_{nn}.json", json.loads(json.dumps(plain(out), allow_nan=False))
    old = verdict.read(path) if path.exists() else None
    if isinstance(old, dict) and old.get("at") and {**old, "at": None} == {**out, "at": None}:    # asked again and nothing differs: the record stays as it was, with the time at which it was worked out
        out["at"] = old["at"]
    path.write_text(json.dumps(out, indent=1, allow_nan=False)+"\n")
    with (record/"log.txt").open("a") as log:
        log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(start))} fpp {nn}{' --quick' if quick else ''} TRICERATOPS {release} {time.time()-start:.0f} s, {runs.new} new trials: fpp {mean:.3g}, nfpp {near:.3g}; scoring {sc_state}: {sc_why}\n")
    say(f"fpp {mean:.3g} ({low:.3g} to {high:.3g}), nfpp {near:.3g}, {runs.new} new trials in {time.time()-start:.0f} s · {path}")
    return out


def _exit(rc):
    """Preserve POSIX signal exits as 128+sig instead of negative codes that SystemExit wraps to 256+rc."""
    return 128-rc if rc < 0 else rc


def main():
    if sys.argv[1:2] == ["--forkserver"]:    # dedicated single-threaded preloaded forkserver for _Pool (works under -IB)
        return _forkserver_main(int(sys.argv[2]), sys.argv[3])
    if sys.argv[1:2] == ["--answer"]:    # another computer asks for trials (tools/afar)
        other = python()
        if other:
            return _exit(subprocess.run([other, "-IB", str(Path(__file__).resolve()), *sys.argv[1:]]).returncode)
        with _pool(int(sys.argv[2]) if len(sys.argv) > 2 else room()) as pool:
            afar.answer(trial, pool)
        return 0
    if sys.argv[1:2] == ["--ahead"]:    # tools/fpp --ahead LIST [processes]: the trials of many signals in one pool. A line of the list is: record nn
        other = python()
        if other:
            return _exit(subprocess.run([other, "-IB", str(Path(__file__).resolve()), *sys.argv[1:]]).returncode)
        ahead([(Path(line.rsplit(None, 1)[0]), line.rsplit(None, 1)[1]) for line in Path(sys.argv[2]).read_text().splitlines() if line.strip()], int(sys.argv[3]) if len(sys.argv) > 3 else None)
        return 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("record", type=Path, help="the folder of the star")
    ap.add_argument("nn", help="the number of the candidate, 01")
    ap.add_argument("--quick", action="store_true", help="a first look in one or two minutes: few trials, and only the most important other runs")
    ap.add_argument("--discover-images", action="store_true", help="require a verified curve from AUTOLAB_IMAGE_RIGHTS")
    ap.add_argument("--without-gaia", action="store_true", help="count companions also where Gaia would have shown them, as before 28 December 2026")
    ap.add_argument("--stop", action="store_true", help="as --lean, and no more trials once the first eight miss a limit for certain. For many signals: enough to leave one out, and not to call it a false alarm")
    ap.add_argument("--lean", action="store_true", help="no runs with other assumptions, unless a planet looks unlikely. Enough for a verdict, and not for a paper")
    ap.add_argument("--workers", type=int, help="processes at the same time, if not as many as fit. The result does not depend on it")
    args = ap.parse_args()
    try:
        need(re.fullmatch(r"[0-9]{2}", args.nn), "the number of the candidate has two digits, like 01")
        need(args.record.is_dir(), f"{args.record} is no folder")
        other = python()
        if other:
            return _exit(subprocess.run([other, "-IB", str(Path(__file__).resolve()), *sys.argv[1:]]).returncode)
        import own
        workers = args.workers if args.workers is not None else (own.workers(4) if os.environ.get("AUTOLAB_WORKERS") else None)
        work(args.record.resolve(), args.nn, args.quick, workers, lean=args.lean, stop=args.stop, gaia=not args.without_gaia, discover_images=args.discover_images)
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
