"""Measures a transiting planet candidate again from its archived light curves and pixel files. One fixed program for every planet.

It reads the saved analysis for the place of the transits and for the star, and measures all else itself. Every number in its output is
written by it. What it cannot do stands in the output as NOT DONE with the reason, never as an empty result. It knows a few kinds of files
(LIGHT and PIXELS below), for which it was made and tested. It does not measure on any other kind.

How the errors are made. The scatter from one cadence to the next is the white noise. The same measurement at many times without a
transit scatters more, and the ratio of the two is the noise factor of that sector. It enlarges every error of that sector. Slow noise
harms a depth more than a time, so depth and time have a factor each, both measured.
"""
import os
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")    # the program itself runs several processes
import argparse
from concurrent.futures.process import BrokenProcessPool
import copy
import csv
import functools
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import traceback
import warnings
warnings.filterwarnings("ignore", module="astropy")    # headers of other people's images

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter, shift
from scipy.interpolate import interp1d
from scipy.signal import savgol_filter
from scipy.optimize import least_squares
from scipy.special import erf, ndtri
from scipy.stats import beta as beta_law, chi2 as chi2_law, norm, rankdata, t as student
from scipy.linalg import solve_triangular

HERE = Path(__file__).resolve().parent
if (HERE.parent/"autolab"/"core.py").is_file():
    sys.path.insert(0, str(HERE.parent/"autolab"))
    from core import need
else:    # the copy in the archive of a paper stands alone
    def need(condition, reason):
        if not condition:
            raise ValueError(reason)

G, MSUN, RSUN, MEARTH, REARTH, AU, MJUP = 6.6743e-11, 1.98841e30, 6.957e8, 5.9722e24, 6.3781e6, 1.495978707e11, 1.89813e27
TSUN, DAY = 5772., 86400.
WIDE = 3.         # half the width of the window around a transit, in durations
SCAN = 1.5        # mid-times are tried over this many durations to both sides
ZONE = 1.25       # the joint fit may put light loss up to this many durations from the expected middle
BOXES = (.5, .75, 1., 1.5)    # lengths of an eclipse that are searched, in durations
PROCESSES = 6
FULL = dict(Kepler=1.5e5, TESS=.9e5)    # e/s at which the brightest pixel is full: 1.1 million electrons in 6 s, 0.2 million in 2 s
MISFIT = .3       # an image whose pixels miss the model by more than this share of the brightest one is not understood


# ---------------------------------------------------------------- what the analysis saved

NAMES = dict(
    period=r"(?:orbital_)?(?:period|per|p)(?:_(?:d|days?|orb))*", epoch=r"(?:t0|tc|t_c|epoch)(?:_(?:mid|ref|pivot|s\d+))?(?:_(?:bjd|bkjd|btjd))?(?:_?tdb)?(?:_(?:mid|ref))?", hours=r"(?:median_)?(?:model_)?(?:t_?14|dur|duration|t14_total)_(?:h|hrs?|hours|d|days)",
    k=r"rp_?(?:over_?)?r_?s(?:tar)?|ror|k", a=r"a_?(?:over_?)?r_?s(?:tar)?", b=r"b|impact(?:_b|_parameter|_param)?", u1=r"u_?1", u2=r"u_?2", q1=r"q_?1", q2=r"q_?2",
    mass=r"m(?:ass)?_?s(?:tar)?(?:_adopted)?(?:_msun)?|mass(?:_msun)?", radius=r"r(?:adius)?_?s(?:tar)?(?:_adopted)?(?:_rsun)?|radius(?:_rsun)?", teff=r"teff(?:_k)?(?:_adopted)?", lum=r"(?:lum(?:inosity)?(?:_?star)?|l_?star)(?:_lsun)?|l_lsun", jmag=r"(?:koi_|tmass_)?j_?mag(?:_2mass|_used)?", kmag=r"(?:koi_|tmass_)?k_?s?_?mag(?:_2mass|_used)?")
ERROR = r"_?(?:err|error|sig|sigma|unc|formal|adopted|total|tot|stat|plus|minus|1sig)(?=_|$)"
FIT = (r"run_?a(?![a-z])(?!.*free)|arm_a(?!.*free)", r"adopted|canonical|primary|joint", r"^(?!.*(?:free|run_?b|unconstrained|ecc))")
UNIT = r"_(?:[rml]_?sun|k|solar|earth|d|days?|h|hrs?|hours|ppm)$"
STAR = (r"adopted|host_priors?|stellar_(?:priors?|parameters?)", r"^(?!.*(?:literature|compar|catalog|formal|floor|cross|berger|tic|gspphot|flame|spec))")
# Words that tell a comparison from the value it is compared with. They only count where two values differ, the first line before the second.
ASIDE = (r"(?i)(?<![a-z])tau|converg|compar|aligned|refit|(?<![a-z])tic|grid|table|nodes|audit|reference|sap_|recon(?!s)|spectr|catalog|literature|profile|best_theta", r"(?i)free|run_?b(?![a-z])|unconstr", r"(?i)floor|detail", r"(?i)gaia_?dr\d|dr\d_")
OTHER = r"(?i)rhat|_ess|\bess|acceptance|holdout|season|null|diff|chain|seed|receipt|raw|corr_|(?<!com)bin|neigh|detection|companion|sensitiv|crosscheck|alternative"


MIDDLE = ("median", "value", "med", "p50", "q50")


def bare(name):
    """The name of a value without its unit and without the words for an error, so that M_star_Msun, e_M_star_Msun and m_star_err are one."""
    return re.sub(UNIT, "", re.sub(ERROR, "", re.sub(r"^(?:e|err|sig|sigma)_", "", name.lower())))


def number(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def leaves(o, at=()):
    """Every saved number as (place, value, error down, error up). A number may stand alone, as [value, error], or as a summary with a median and
    its errors or the two ends of the 68 per cent range."""
    if isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, (dict, list)):
                yield from leaves(v, at+(str(i),))
    if not isinstance(o, dict):
        return
    for k, v in o.items():
        here = at+(str(k),)
        mid = next((number(v[q]) for q in MIDDLE if number(v.get(q)) is not None), None) if isinstance(v, dict) else None
        if mid is not None:
            down, up = (next((number(v[q]) for q in names if number(v.get(q)) is not None), None) for names in (("err_minus", "minus_1sig", "minus_1sigma", "err_lo", "minus", "lo", "std", "err", "adopted_err"), ("err_plus", "plus_1sig", "plus_1sigma", "err_hi", "plus", "hi", "std", "err", "adopted_err")))
            if "lo" in v and "hi" in v and down is not None and up is not None and number(v["lo"]) == down and number(v["hi"]) == up and down < mid < up and (up-mid < up/2 or down < 0):    # the ends of the range and not the errors
                down, up = mid-down, up-mid
            low, high = (next((number(v[q]) for q in names if number(v.get(q)) is not None), None) for names in (("p16", "q16"), ("p84", "q84")))
            if not down and not up and low is not None and high is not None:
                down, up = mid-low, high-mid
            yield here, mid, abs(down) if down else None, up
        elif number(v) is not None:
            beside = [number(w) for q, w in o.items() if q != k and re.search(r"(?i)err|sig|unc|^e_", q) and not re.search(r"(?i)err|sig|unc|^e_", k) and bare(q) == bare(k) and number(w)]
            yield here, number(v), max(beside, default=None), max(beside, default=None)
        elif isinstance(v, list) and len(v) == 2 and None not in map(number, v):
            yield here, number(v[0]), number(v[1]), number(v[1])
        else:
            yield from leaves(v, here)


def same(x, y):
    """Is one value the other one, rounded?"""
    step = max(10.**-len((f"{v:.12f}".rstrip("0")+".").split(".")[1]) for v in (x, y))
    return abs(x-y) <= max(.5001*step, 1e-9*abs(x))


def convert(what, place, v, reference):
    """Durations in hours and epochs as full BJD, whatever the file uses."""
    name = place[-1].lower()
    if what == "hours" and re.search(r"_(?:d|days)$", name):
        return 24*v
    if what == "epoch" and v < 2.4e6:
        return v+(2454833 if "bkjd" in name else 2457000 if "btjd" in name else reference)
    return v


def fitting(files, what, scopes, reference=0.):
    """All values with the right name in the first scope that has any: a list of (value, down, up, place)."""
    all_ = [(f"{name} "+".".join(p), p, *rest) for name, o in files.items() for p, *rest in leaves(o) if re.fullmatch(NAMES[what], p[-1].lower()) and not re.search(OTHER, ".".join(p[:-1]))]
    for scope in scopes:
        some = [(convert(what, p, v, reference), *((e*24 if e and what == "hours" and re.search(r"_(?:d|days)$", p[-1].lower()) else e) for e in (down, up)), place) for place, p, v, down, up in all_ if re.search(scope, ".".join(p[:-1]), re.I)]
        if some:
            return some
    return []


def pick(files, what, scopes, reference=0., must=True, period=None):
    """The one saved value, or a refusal: two different values that fit are a question for a person, not for a program. Epochs that lie whole
    periods apart are one value, and the best known of them serves."""
    some = fitting(files, what, scopes, reference)
    if period:
        turns = lambda s: round((s[0]-some[0][0])/period[0])
        if all(abs(s[0]-some[0][0]-turns(s)*period[0]) < .002+3*math.hypot(s[1] or 0, some[0][1] or 0, turns(s)*(period[1] or 0)) for s in some) and any(map(turns, some)):
            best = min(some, key=lambda s: s[1] or math.inf)
            some = [s for s in some if turns(s) == turns(best)]
    need(some or not must, f"no {what} in {', '.join(files) or 'any file'}")
    if not some:
        return None
    for words in ("(?!)", *ASIDE):
        some = [s for s in some if not re.search(words, s[3].split(" ", 1)[-1])] or some
        exact = max(some, key=lambda s: len(repr(s[0])))
        # Medians of two random draws of one value differ a little. Within a twentieth of their error they are the same value.
        other = next((s for s in some if not same(s[0], exact[0]) and abs(s[0]-exact[0]) > .05*max(s[1] or 0, exact[1] or 0)), None)
        if other is None:
            break
    need(other is None, f"two different values for {what}: {exact[0]:.10g} in {exact[3]} and {other[0] if other else 0:.10g} in {other[3] if other else ''}. Give the right one on the command line")
    return max((s for s in some if s[1]), key=lambda s: len(repr(s[0])), default=exact)


def companion_masks(folder, rows, nn):
    """Use the pipeline clocks, including distinct events with similar periods.
    A period match alone does not imply that the events overlap in time."""
    import beats
    other = beats.others(folder, rows, nn)
    said = beats.said(folder)
    for r in rows:
        k = r["number"]
        if k == nn or k in other or str(said.get(k, {}).get("end", "")).startswith("same as"):
            continue
        if r.get("period") and r.get("epoch") is not None and r.get("duration_hours"):
            other[k] = beats.beat(folder, r)
    for k, x in said.items():
        if k != nn and k not in other and x.get("end") in ("settled", "open") and not beats.rather_once(x):
            if x.get("period") and x.get("epoch") is not None and x.get("hours"):
                other[k] = (x["period"], x["epoch"], x["hours"])
    return other


def from_record(folder, nn):
    """A record of the new pipeline has the star in star.json and the signals in signals.json (RECORD.md). In the words of a saved analysis, so that everything else stays the same. Also the other planets of the star, whose transits are left out."""
    need((folder/"signals.json").is_file() and (folder/"star.json").is_file(), "signals.json and star.json are not both in this record")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import beats    # only for a record: a copy of this program that stands alone in a package gets the times by --mask
    rows, clock = beats.rows(folder), beats.explained(folder).get(nn)
    row = next((r for r in rows if r["number"] == nn), None)
    need(row, f"no signal {nn} in signals.json, only {', '.join(r['number'] for r in rows)}")
    lost_ = [k for k in ("period", "epoch", "duration_hours", "depth_ppm") if not row.get(k)]
    need(not lost_, f"signals.json has no {' and no '.join(lost_)} for signal {nn}")
    v = json.loads((folder/"star.json").read_text())["values"]
    star = {a: {k: v[b].get(k) for k in ("value", "err_minus", "err_plus")} for a, b in (("m_star_msun", "star_mass"), ("r_star_rsun", "star_radius"), ("teff_k", "star_temperature"), ("lum_lsun", "star_luminosity")) if b in v}
    others = companion_masks(folder, rows, nn)
    star["masked"] = beats.told(others)
    # What the other lists say about the same signal. TOI-2345.01: the first list was half a day off after six years, and two others had it right
    more = {(l["period"]["value"], l["epoch"]["value"]): l.get("by") or "another list" for l in row.get("listings") or [] if (l.get("period") or {}).get("value") and (l.get("epoch") or {}).get("value")}
    star["others_say"] = [(p, t, by) for (p, t), by in more.items() if (p, t) != (row["period"], row["epoch"])] if not clock else []    # the light has decided between them
    info = beats.period_of(folder, nn)
    star["clock"], star["light_says"] = clock, info["explained"] if info else None
    listed = (row.get("values") or {}).get("period") or {}
    star["period_err"] = listed.get("err_plus") or listed.get("err_minus")    # it only counts where a single transit was seen
    return {"step1_star.json": dict(adopted=star), "step3_signal.json": dict(adopted=dict(period_d=row["period"], t0_bjd=row["epoch"], duration_h=row["duration_hours"], rp_rs=math.sqrt(row["depth_ppm"]*1e-6)))}, others


def inputs(folder, args, reference):
    """What the program takes over from the saved analysis: where the transits are, their shape, and the star."""
    def read(pattern):
        out = {n: o for n, o in args.record.items() if n.startswith(pattern[:5])} if args.record else {}
        for p in sorted(folder.glob(pattern)):
            try:
                out[p.name] = json.loads(p.read_text())
            except ValueError:
                need(False, f"{p.name} is not valid JSON")
        return out
    fits_, star = read("step3*.json"), read("step1*.json")
    if args.within:
        fits_ = {n: within(o, args.within) for n, o in fits_.items()}
    o, saved = {}, {}
    for what in ("period", "epoch", "hours", "k", "a", "b"):
        given = {"period": args.period, "epoch": args.epoch, "hours": args.duration}.get(what)
        saved[what] = None if given else pick(fits_, what, FIT, reference, what in ("period", "epoch"), (o["period"], saved["period"] and saved["period"][1]) if what == "epoch" else None)
        o[what] = given or (saved[what][0] if saved[what] else None)
    if o["hours"] is None and None not in (o["k"], o["a"], o["b"]):    # the length of the transit follows from its shape
        o["hours"] = 24*float(lasts(o["period"], o["k"], o["b"], o["a"]))
    need(o["hours"], f"no duration in {', '.join(fits_) or 'any file'}, and not all of radius ratio, impact parameter and a/R* to work it out. Give --duration")
    o["epoch"] += reference if o["epoch"] < 2.4e6 else 0
    if args.depth:
        o["k"], o["a"], o["b"] = math.sqrt(args.depth*1e-6), None, None
    need(o["k"], "no radius ratio is saved. Give --depth")
    o["u1"], o["u2"], o["dark"] = .4, .25, "nowhere saved, a wide guess"
    if o["b"] is None or o["a"] is None:
        o["b"] = 0. if o["b"] is None else o["b"]
        o["a"] = scale(o["period"], o["hours"]/24, o["k"], o["b"])
    need(0 < o["hours"]/24 < .3*o["period"] and 0 < o["k"] < .6 and o["a"] > 1, f"the saved orbit makes no sense: {o}")
    host = {}
    for what in ("mass", "radius", "teff"):    # the star that was adopted, from the step of the star or from what the fit was told, before any other
        places = next((f for f in (star, fits_) if fitting(f, what, STAR[:1])), star if fitting(star, what, STAR) else fits_)
        host[what] = pick(places, what, STAR, must=False)
    host["lum"] = pick({**star, **(fits_ if not fitting(star, "lum", STAR[:1]) else {})}, "lum", STAR[:1], must=False)
    for what in ("jmag", "kmag"):
        host[what] = magnitude(folder, what)
    host = {k: v and (v[0], v[1]) for k, v in host.items()}
    return o, saved, host, fits_


def within(o, text):
    """Only the parts of a file whose place holds this text, for a file with several planets. Where the planets share one list, as P_01_d and
    P_02_d do, the number is taken out of the name and what belongs to no planet, as the limb darkening, stays."""
    mark = f"(?<=.)_{re.escape(text)}(?=_|$)"
    if isinstance(o, dict) and re.fullmatch(r"\d\d", text) and sum(bool(re.search(mark, str(k))) for k in o) > 1:
        return {re.sub(mark, "", str(k)): v for k, v in o.items() if re.search(mark, str(k)) or not re.search(r"_\d\d(?=_|$)", str(k))}
    if isinstance(o, dict):
        ours = lambda k, v: text == str(k) and isinstance(v, dict) and not set(MIDDLE) & set(v) if len(text) == 1 else text in str(k)    # planet b is neither every name with a b nor the impact parameter
        return {k: v if ours(k, v) else w for k, v in o.items() for w in [within(v, text)] if ours(k, v) or w}
    return {}


def darkening(files, tel):
    """Quadratic limb darkening with a prior width: the saved one, or a wide guess that says so. Where one is saved for each telescope, that of this one."""
    band = (r"tess" if tel == "TESS" else r"kepler|k2",)
    def one(w):
        try:
            return pick(files, w, FIT, must=False)
        except ValueError:
            return pick(files, w, band, must=False)
    u1, u2, q1, q2 = map(one, ("u1", "u2", "q1", "q2"))
    if u1 and u2:
        return u1[0], u2[0], u1[3]
    if q1 and q2:
        return 2*math.sqrt(q1[0])*q2[0], math.sqrt(q1[0])*(1-2*q2[0]), q1[3]
    pair = [(v, w, ".".join(p)) for o in files.values() for p, v, w, _ in leaves(o) if re.search(r"(?i)u1_?u2", p[-1]) and w]
    return pair[0] if pair else (.4, .25, "nowhere saved, a wide guess")


def edge(teff, logg, tel):
    """Quadratic limb darkening of a star from the tables of Claret, between the four nearest entries. Nothing outside of the tables."""
    table = json.loads((Path(__file__).resolve().parent/"limb.json").read_text())["TESS" if tel == "TESS" else "Kepler"]
    at = {(g, t): (a, b) for g, t, a, b in table}
    logs, temps = (sorted({k[i] for k in at}) for i in (0, 1))
    if not (logs[0] <= logg <= logs[-1]+.3 and temps[0]-100 <= teff <= temps[-1]):    # small stars have 5.1 to 5.2, where the tables end at 5.0
        return None
    logg, teff = min(logg, logs[-1]), max(teff, temps[0])
    near = lambda v, x: (lambda i: (v[i], v[i+1], (x-v[i])/(v[i+1]-v[i])))(min(max(sum(q <= x for q in v)-1, 0), len(v)-2))
    (g0, g1, g), (t0, t1, t) = near(logs, logg), near(temps, teff)
    return tuple((1-g)*((1-t)*at[g0, t0][i]+t*at[g0, t1][i])+g*((1-t)*at[g1, t0][i]+t*at[g1, t1][i]) for i in (0, 1))


def magnitude(folder, what):
    """J or K of the star: from the steps of the analysis, the header of a light curve, or the page of ExoFOP. Two that differ are refused."""
    for pattern in ("step1*.json", "step*.json"):
        found = fitting({p.name: json.loads(p.read_text()) for p in sorted(folder.glob(pattern))}, what, STAR)
        if found:
            break
    if not found:
        for p in sorted(folder.rglob("*.json")):
            if re.search(r"(?i)exofop.*\d{6}", p.name) and p.stat().st_size < 3e7:
                rows = json.loads(p.read_text())
                rows = rows.get("magnitudes", rows.get("json", {}).get("magnitudes", []) if isinstance(rows.get("json"), dict) else []) if isinstance(rows, dict) else []
                found += [(number(float(r["value"])), None, None, p.name) for r in rows if isinstance(r, dict) and str(r.get("band")).upper() == what[0].upper() and r.get("value")]
    if found:
        need(all(abs(f[0]-found[0][0]) < .05 for f in found), f"two different values for {what}: {found[0]} and {next(f for f in found if abs(f[0]-found[0][0]) >= .05) if any(abs(f[0]-found[0][0]) >= .05 for f in found) else ''}")
        return found[0]
    return None


# ---------------------------------------------------------------- the light of a star behind a planet

_J = 16
_ANGLE = (np.arange(_J)+.5)/_J*np.pi-np.pi/2
_SIN, _COS = np.sin(_ANGLE), np.cos(_ANGLE)*np.pi/_J


def lost(z, k, u1, u2):
    """Share of the light that a planet of k star radii hides at the distance z from the middle, with quadratic limb darkening. The star is
    cut into rings, and of each ring the arc behind the planet is known exactly."""
    z, k = np.broadcast_arrays(np.maximum(z, 1e-9), k)
    low, high = np.abs(z-k), np.minimum(z+k, 1)
    half = np.maximum(high-low, 0)/2
    r = ((low+high)/2)[..., None]+half[..., None]*_SIN
    arc = 2*r*np.arccos(np.clip((r*r+(z*z-k*k)[..., None])/(2*r*z[..., None]), -1, 1))
    dark = 1-np.sqrt(np.clip(1-r*r, 0, None))
    light = 1-np.asarray(u1)[..., None]*dark-np.asarray(u2)[..., None]*dark**2
    q = np.where(z < k, 1-np.sqrt(np.clip(1-low*low, 0, None)), 0)    # rings that are hidden as a whole
    whole = 2*np.pi*(q-(1+u1)*q**2/2+(u1-u2)*q**3/3+u2*q**4/4)
    return ((arc*light*_COS).sum(-1)*half+whole)/(np.pi*(1-np.asarray(u1)/3-np.asarray(u2)/6))


def scale(P, days, k, b):
    """a/R* of a circular orbit whose transit lasts this long."""
    s = np.sin(np.pi*days/P)
    return np.sqrt(b*b+np.maximum((1+k)**2-b*b, 0)/s**2)


def lasts(P, k, b, a):
    """Length of the transit in days, first to last contact."""
    return P/np.pi*np.arcsin(np.sqrt(np.clip(((1+k)**2-b*b)/np.maximum(a*a-b*b, 1e-9), 0, 1)))


@functools.lru_cache(64)
def _dip_curve_py(P, k, b, a, u1, u2, steps):
    half = max(float(lasts(P, k, b, a))/2, 1e-6)
    g = half*np.arange(steps+1)/steps
    turn = 2*np.pi*g/P
    y = lost(np.sqrt((a*np.sin(turn))**2+(b*np.cos(turn))**2), k, u1, u2)
    return half, np.concatenate([[0.], np.cumsum((y[1:]+y[:-1])/2)])


_K = None
_K_WHY = ""
_K_WARNED = set()
_NP_ROLL = np.roll
SPOT_CHECK = 16             # Joint draws of this star compared against plain NumPy at start and end; 0 turns it off
SPOT_BOXES = 8              # box centres of this star compared against plain NumPy at start and end
SPOT_TOL = 1e-9             # relative tolerance on spot-check quantities
SPOT_DEPTH_FLOOR = 1e-12    # 1e-6 ppm absolute floor for fractional depths
SPOT_FLOOR = 1e-12          # absolute floor for weights and log-posterior draws
FALLBACK_CODE = 75          # exit code when C kernels are missing or differ; caller restarts with AUTOLAB_PLAIN=1


class _FastFallback(Exception):
    """Raised when C kernels are missing or differ from plain NumPy on a spot check."""


def _warn_once(msg):
    if msg not in _K_WARNED:
        _K_WARNED.add(msg)
        print(f"WARNING: {msg}", file=sys.stderr, flush=True)


def _check_close(fast_a, plain_a, abs_floor, require_finite=False):
    """Compare arrays with relative tolerance SPOT_TOL and absolute floor abs_floor.
    When require_finite is True, an all-non-finite array does not count as checked."""
    fin_f, fin_p = np.isfinite(fast_a), np.isfinite(plain_a)
    fin_same = bool(np.array_equal(fin_f, fin_p))
    if not fin_same:
        return False, False, 0.0, 0.0
    if not fin_p.any():
        return (not require_finite), True, 0.0, 0.0
    fa, pa = fast_a[fin_p], plain_a[fin_p]
    diff = np.abs(fa - pa)
    tol = np.maximum(abs_floor, SPOT_TOL * np.abs(pa))
    max_abs = float(np.max(diff))
    max_rel = float(np.max(diff / np.maximum(np.abs(pa), abs_floor)))
    return not bool(np.any(diff > tol)), True, max_abs, max_rel


def _spot_centres(sec, o, count=SPOT_BOXES):
    days = o["hours"]/24
    free_t = sec.t[~sec.hide]
    if len(free_t) < 20:
        return np.empty(0, np.float64)
    ok = (free_t >= sec.t[0] + WIDE*days) & (free_t <= sec.t[-1] - WIDE*days) & (np.abs(phase(free_t, o)) >= 1.3*days)
    cand = free_t[ok] if int(ok.sum()) >= count else free_t
    if len(cand) <= count:
        return np.asarray(cand, np.float64)
    idx = np.linspace(0, len(cand) - 1, count, dtype=int)
    return np.asarray(cand[idx], np.float64)


def _spot_check_boxes(sec, o, count=SPOT_BOXES, tag="start"):
    """Spot-check boxes_c against plain NumPy on `count` centres of this star. Raises _FastFallback on mismatch."""
    global _K
    if _K is None or SPOT_CHECK <= 0 or count <= 0 or getattr(sec, "order", 99) >= 16 or len(sec.t) < 20:
        return
    centres = _spot_centres(sec, o, count)
    if not len(centres):
        return
    _dip_curve.cache_clear()
    fv, fw = boxes(sec, o, centres)
    saved = _K
    try:
        _K = None
        pv, pw = boxes(sec, o, centres)
    finally:
        _K = saved
    for label, fa, pa, floor_ in (("depths", fv, pv, SPOT_DEPTH_FLOOR), ("weights", fw, pw, SPOT_FLOOR)):
        ok, fin_same, max_abs, max_rel = _check_close(fa, pa, floor_)
        if not ok:
            raise _FastFallback(
                f"fast measuring differed from plain NumPy on {len(centres)} boxes ({label}) at {tag} "
                f"(finite_match={fin_same}, max_abs={max_abs:.3e}, max_rel={max_rel:.3e}, limit {SPOT_TOL:.0e})"
            )


def _spot_check_joint(model, where, count=None, seed=0, tag="start"):
    """Spot-check Joint.__call__ on `count` draws of this star without touching MCMC RNG. Raises _FastFallback on mismatch or if no finite draw is checked."""
    global _K
    n = SPOT_CHECK if count is None else count
    if _K is None or n <= 0:
        return
    rng = np.random.default_rng(seed)
    saved = _K
    fast_v = plain_v = None
    for widest in (.8, 1.1):
        p = model.begin(rng, n, where, widest=widest)
        _dip_curve.cache_clear()
        fast_v = model(p)
        try:
            _K = None
            _dip_curve.cache_clear()
            plain_v = model(p)
        finally:
            _K = saved
            _dip_curve.cache_clear()
        if not np.array_equal(np.isfinite(fast_v), np.isfinite(plain_v)) or np.isfinite(plain_v).any():
            break
    ok, fin_same, max_abs, max_rel = _check_close(fast_v, plain_v, SPOT_FLOOR, require_finite=True)
    if not ok:
        n_fin = int(np.isfinite(plain_v).sum())
        if fin_same and n_fin == 0:
            raise _FastFallback(
                f"fast measuring spot check had 0/{n} finite Joint draws at {tag}; "
                f"draw set without a finite value does not count as checked"
            )
        raise _FastFallback(
            f"fast measuring differed from plain NumPy on {n} Joint draws at {tag} "
            f"(finite_match={fin_same}, max_abs={max_abs:.3e}, max_rel={max_rel:.3e}, limit {SPOT_TOL:.0e})"
        )


def _spot_check_null(search, tag="eclipse"):
    """Spot-check null_strongest_c against plain NumPy on this star's Search object. Raises _FastFallback on mismatch."""
    global _K
    if _K is None or SPOT_CHECK <= 0:
        return
    draws = min(SPOT_CHECK, 4)
    fc = search.strongest()
    fn = null((search, 0, draws))
    saved = _K
    try:
        _K = None
        pc = search.strongest()
        pn = null((search, 0, draws))
    finally:
        _K = saved
    fa = np.array([fc[0], fc[3], *fn], np.float64)
    pa = np.array([pc[0], pc[3], *pn], np.float64)
    idx_ok = (fc[1] == pc[1] and fc[2] == pc[2])
    ok, fin_same, max_abs, max_rel = _check_close(fa, pa, SPOT_FLOOR, require_finite=True)
    if not (ok and idx_ok):
        raise _FastFallback(
            f"fast measuring differed from plain NumPy on null_strongest_c at {tag} "
            f"(idx_match={idx_ok}, finite_match={fin_same}, max_abs={max_abs:.3e}, max_rel={max_rel:.3e}, limit {SPOT_TOL:.0e})"
        )


def _spot_check_surface(images, ra, dec, fast_grid, tag="surface"):
    """Spot-check surface_grid_c against plain NumPy on up to 4x4 grid points of this star. Raises _FastFallback on mismatch."""
    global _K
    if _K is None or SPOT_CHECK <= 0 or not images or not len(ra) or not len(dec):
        return
    ri = np.linspace(0, len(ra) - 1, min(len(ra), 4), dtype=int)
    di = np.linspace(0, len(dec) - 1, min(len(dec), 4), dtype=int)
    fa = np.asarray(fast_grid[np.ix_(di, ri)], np.float64)
    saved = _K
    try:
        _K = None
        pa = np.asarray(surface(images, np.asarray(ra)[ri], np.asarray(dec)[di]), np.float64)
    finally:
        _K = saved
    ok, fin_same, max_abs, max_rel = _check_close(fa, pa, SPOT_FLOOR, require_finite=True)
    if not ok:
        raise _FastFallback(
            f"fast measuring differed from plain NumPy on surface_grid_c ({fa.size} points) at {tag} "
            f"(finite_match={fin_same}, max_abs={max_abs:.3e}, max_rel={max_rel:.3e}, limit {SPOT_TOL:.0e})"
        )


def _spot_check_star(sectors, o, host, tel, kept=None, fits_=None, seed=0, tag="start"):
    """Run the boxes (8 centres) and Joint (16 draws) spot checks on this star before forking and at the end."""
    global _K
    if _K is None or SPOT_CHECK <= 0 or not sectors:
        return
    _dip_curve.cache_clear()
    # 1. Boxes check on a sector of this star
    for s in sectors:
        sec_b = copy.copy(s)
        sec_b.order = min(getattr(sec_b, "order", 2), 15)
        if not hasattr(sec_b, "hide") or sec_b.hide is None or len(sec_b.hide) != len(sec_b.t):
            sec_b.hide = np.abs(phase(sec_b.t, o)) < .75*o["hours"]/24
        if len(_spot_centres(sec_b, o, SPOT_BOXES)):
            _spot_check_boxes(sec_b, o, SPOT_BOXES, tag=tag)
            break
    # 2. Joint check on 16 draws of this star (built with plain NumPy so construction cannot hide a C bug)
    model = None
    if fits_:
        model = (fits_.get(False) or fits_.get(True))[0]
    else:
        probe_secs = []
        for s in sectors:
            ps = copy.copy(s)
            if not getattr(ps, "white", None):
                ps.white = float(np.median(np.abs(np.diff(ps.y)))/math.sqrt(2)) or 1e-4
            if not getattr(ps, "beta", None):
                ps.beta = 1.
            if not getattr(ps, "beta_time", None):
                ps.beta_time = 1.
            if not hasattr(ps, "order") or ps.order is None:
                ps.order = 2
            probe_secs.append(ps)
        probe_kept = [dict(t, weight=1.) for t in transits(probe_secs, o) if t["state"] == "kept"]
        if probe_kept:
            saved = _K
            try:
                _K = None
                _dip_curve.cache_clear()
                model = Joint(probe_kept, o, host, free=True, tel=tel)
            except (ValueError, ZeroDivisionError):
                model = None
            finally:
                _K = saved
                _dip_curve.cache_clear()
    if model is not None:
        _spot_check_joint(model, (0., 0.), SPOT_CHECK, seed=seed, tag=tag)
    _dip_curve.cache_clear()


def _load_kernels(source=None, folder=None):
    """Build (once, atomically via fast.built) and load measure_kernels.c. Warns once loudly on failure unless AUTOLAB_PLAIN=1 or standalone."""
    global _K_WHY
    v = os.environ.get("AUTOLAB_PLAIN", "")
    if v and v != "0":
        _K_WHY = "AUTOLAB_PLAIN=1"
        return None
    src = Path(source) if source else HERE/"measure_kernels.c"
    if not src.is_file():
        if source is None and not (HERE/"fast.py").is_file():
            _K_WHY = "standalone (no measure_kernels.c)"
            return None
        _K_WHY = f"source file not found: {src}"
        _warn_once(f"measure_kernels.c not used ({_K_WHY}); falling back to plain NumPy")
        return None
    try:
        import ctypes
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import fast
    except ImportError as exc:
        _K_WHY = f"fast.py unavailable: {exc}"
        _warn_once(f"measure_kernels.c not used ({_K_WHY}); falling back to plain NumPy")
        return None
    whole, real, at = ctypes.c_int64, ctypes.c_double, ctypes.c_void_p
    calls = dict(
        dip_curve_c=(None, [real, real, real, real, real, real, whole, at, at]),
        dip_scalar_c=(None, [at, whole, at, whole, real, real, at, whole, real, at]),
        joint_eval_c=(None, [whole, whole, whole, whole, at, at, at, at, at, at, at, at, at, at, at, at, at, at, at, at, whole, whole, at, at, at]),
        point_eval_c=(None, [whole, whole, real, real, real, real, real, real, real, real, real, real, at, at, real, at]),
        where_grid_c=(None, [whole, whole, whole, at, real, real, real, real, real, real, real, real, real, real, real, real, at, at, real, at, at, whole, at, at, real, real, real, real, at]),
        surface_grid_c=(None, [whole, whole, whole, at, whole, at, real, real, real, real, real, real, real, real, real, real, real, real, at, at, real, real, at, at, at, at]),
        boxes_c=(None, [at, at, whole, real, real, real, whole, at, at, whole, at, whole, at, at]),
        null_strongest_c=(None, [whole, whole, whole, whole, at, at, at, at, at, at, whole, at, at, at, at, at]),
    )
    def right(lib):
        half, sums = np.empty(1), np.empty(161)
        lib.dip_curve_c(5., .05, .3, 15., .35, .25, 160, half.ctypes, sums.ctypes)
        h_py, s_py = _dip_curve_py(5., .05, .3, 15., .35, .25, 160)
        if not (abs(float(half[0])-h_py) < 1e-14 and np.allclose(sums, s_py, rtol=1e-13, atol=1e-14)):
            return False
        seen = np.ones((7, 7), np.float64)
        rest = np.linspace(-.01, .01, 49).reshape(7, 7)
        out = np.empty((7, 7), np.float64)
        p = (.6, .7, 1.3, 3.0, .2, .05)
        lib.point_eval_c(7, 7, 3.3, 2.7, *p, 3.0, 3.0, seen.ctypes, rest.ctypes, .05, out.ctypes)
        sp = spot((7, 7), 3.3, 2.7, p)
        known = shift(seen, (-.3, .3), order=1, mode="constant", cval=0.)
        yy, xx = np.mgrid[:7, :7]
        rr = np.maximum(np.hypot(xx-3.3, yy-2.7), 1.)
        ref = np.maximum(sp+shift(rest, (-.3, .3), order=1, mode="constant", cval=0.), np.where(known < .5, .05/rr**3*(rr > 1.8), 0.))
        return bool(np.allclose(out, ref, rtol=1e-13, atol=1e-14))
    lib = fast.built(folder=folder, source=src, calls=calls, right=right)
    if lib is None:
        _K_WHY = "gcc is not installed and no prebuilt kernel exists" if not shutil.which("gcc") else f"{src.name} failed to compile, load, or pass self-test"
        # With a cold cache and no compiler, period search has already
        # explained the same fallback. Keep independent failures visible.
        if not (source is None and fast.reason and not shutil.which("gcc")):
            _warn_once(f"measure_kernels.c not used ({_K_WHY}); falling back to plain NumPy")
        return None
    _K_WHY = ""
    return lib


@functools.lru_cache(64)
def _dip_curve(P, k, b, a, u1, u2, steps):
    if _K is not None:
        half, sums = np.empty(1, np.float64), np.empty(steps+1, np.float64)
        _K.dip_curve_c(P, k, b, a, u1, u2, steps, half.ctypes, sums.ctypes)
        return float(half[0]), sums
    return _dip_curve_py(P, k, b, a, u1, u2, steps)


def dip(x, exposure, P, k, b, a, u1, u2, steps=160):
    """Light lost at the times x from the middle of the transit, averaged over the exposure. The first axis of x runs over the walkers, and
    every other argument is one number per walker. The curve is summed up once, so that an average is one difference of two sums."""
    if np.ndim(P) == 0 and np.ndim(k) == 0 and np.ndim(b) == 0 and np.ndim(a) == 0 and np.ndim(u1) == 0 and np.ndim(u2) == 0:
        half, sums = _dip_curve(float(P), float(k), float(b), float(a), float(u1), float(u2), int(steps))
        x2 = np.ascontiguousarray(np.atleast_2d(x), np.float64)
        if _K is not None and not np.isnan(x2).any() and (np.ndim(exposure) == 0 and not np.isnan(exposure) or np.ndim(exposure) == 1 and len(exposure) == x2.shape[1] and not np.isnan(exposure).any()):
            out = np.empty_like(x2)
            if np.ndim(exposure) == 0:
                _K.dip_scalar_c(x2.ctypes, x2.size, None, 0, float(exposure), half, sums.ctypes, int(steps), 1., out.ctypes)
            else:
                ea = np.ascontiguousarray(exposure, np.float64)
                _K.dip_scalar_c(x2.ctypes, x2.size, ea.ctypes, len(ea), 0., half, sums.ctypes, int(steps), 1., out.ctypes)
            return out
        inv = steps/half
        def upto1(q):
            s = np.minimum(np.abs(q)*inv, steps-1e-9)
            i = s.astype(np.int32)
            low = sums[i]
            return np.copysign(low+(s-i)*(sums[i+1]-low), q)
        return (upto1(x2+exposure/2)-upto1(x2-exposure/2))*(half/steps)/exposure
    P, k, b, a, u1, u2 = (np.asarray(v, float).reshape(-1, 1) for v in (P, k, b, a, u1, u2))
    half = np.maximum(lasts(P, k, b, a)/2, 1e-6)
    g = half*np.arange(steps+1)/steps
    turn = 2*np.pi*g/P
    y = lost(np.sqrt((a*np.sin(turn))**2+(b*np.cos(turn))**2), k, u1, u2)
    sums = np.concatenate([np.zeros((len(y), 1)), np.cumsum((y[:, 1:]+y[:, :-1])/2, 1)], 1)
    flat, row = sums.ravel(), np.arange(len(y))[:, None]*(steps+1)
    def upto(q):
        s = np.minimum(np.abs(q)*(steps/half), steps-1e-9)
        i = s.astype(np.int32)
        low = flat[row+i]
        return np.copysign(low+(s-i)*(flat[row+i+1]-low), q)
    x = np.atleast_2d(x)
    return (upto(x+exposure/2)-upto(x-exposure/2))*(half/steps)/exposure


def shape(x, exposure, o):
    """The transit of the orbit o with a depth of 1 at its middle."""
    return dip(x, exposure, o["period"], o["k"], o["b"], o["a"], o["u1"], o["u2"])/middle(o)


@functools.lru_cache(128)
def _middle(b, k, u1, u2):
    return float(lost(np.array([b]), np.array([k]), np.array([u1]), np.array([u2]))[0])


def middle(o):
    return _middle(float(o["b"]), float(o["k"]), float(o["u1"]), float(o["u2"]))


NEAR = 65    # arcsec. TRICERATOPS lets a star this far away count, because the image of a bright star of TESS is that wide


# ---------------------------------------------------------------- light curves

class Sector:
    """One quarter or sector: good cadences only, flux as a share of its median, and what was learned about its noise."""
    def __init__(self, **k):
        self.order, self.white, self.beta, self.beta_time, self.sites, self.crowd, self.sap = 2, None, 1., 1., 0, 1., None
        self.__dict__.update(k)


LIGHT = (    # the light curves this program was made and tested for: name, mission, maker, columns
    ("Kepler", "Kepler", "NASA/Ames", {"TIME", "SAP_FLUX", "PDCSAP_FLUX", "SAP_QUALITY"}),
    ("SPOC", "TESS", "NASA/Ames", {"TIME", "SAP_FLUX", "PDCSAP_FLUX", "QUALITY"}),
    ("QLP", "TESS", "MIT/QLP", {"TIME", "SAP_FLUX", "QUALITY", "ORBITID"}),
    ("EVEREST", "K2", None, {"TIME", "CADN", "FRAW", "FLUX", "FCOR", "QUALITY"}),
    ("K2SFF", "K2", None, {"T", "FRAW", "FCOR", "MOVING", "CADENCENO"}))
PIXELS = (("Kepler", "Kepler", "NASA/Ames", {"TIME", "FLUX", "QUALITY", "POS_CORR1"}), ("SPOC", "TESS", "NASA/Ames", {"TIME", "FLUX", "QUALITY", "POS_CORR1"}))
REFUSED = (    # kinds that are known not to serve, and why
    ("raw light curves of K2", "K2", {"PDCSAP_FLUX", "SAP_FLUX"}, "they carry the motion of the telescope, which rolls every six hours"), ("pixel files of K2", "K2", {"RAW_CNTS", "FLUX"}, "the star moves over the pixels, so a difference of images shows the motion and not the transit"),
    ("light curves of K2SC", "K2", {"TRTIME", "TRPOSI"}, "the program was not made and tested for them"),
    ("light curves of TGLC", "TESS", {"CAL_PSF_FLUX"}, "the program was not made and tested for them"), ("cutouts of full frames", "TESS", {"FFI_FILE", "FLUX"}, "they have no aperture and no background of their own"))
ROLLING = 1 << 17 | 1 << 18    # Kepler and K2: a faint band of electronics may cross the aperture, or only its surroundings. A remark and no fault (Kepler Archive Manual, table 2.3): 4245 of 4308 measurements of EPIC 249236972 carry it
QUIET = {"LC_INIT", "MODEL_INIT"}    # the search of the mission itself, which no one would take for a light curve


def mission(p):
    if "TESS" in str(p.get("TELESCOP")).upper():
        return "TESS"
    if "KEPLER" in str(p.get("TELESCOP")).upper():
        return "K2" if str(p.get("MISSION")).upper() == "K2" or "CAMPAIGN" in p else "Kepler" if "QUARTER" in p else None
    return None


def kind(path):
    """What is this file? ("light" or "pixels", name of the kind), ("refused", name, reason), or None for something else."""
    try:
        with fits.open(path) as h:
            table = next((x for x in h[1:2] if isinstance(x, fits.BinTableHDU)), None)
            if table is None:
                return None
            p, names, form = h[0].header, {c.name.upper() for c in table.columns}, {c.name.upper(): c.format for c in table.columns}
            tel, maker, wide = mission(p), p.get("ORIGIN"), re.fullmatch(r"0*1?[A-Z]", form.get("FLUX", "E")) is None
            timed = "BJDREFI" in table.header
    except (OSError, IndexError, TypeError, ValueError) as exc:    # fetch.py read each file from end to end, so this one was broken since
        return "refused", "files that cannot be opened", f"{type(exc).__name__}: {str(exc)[:80]}"
    if names & QUIET:
        return None
    for role, kinds in (("light", LIGHT), ("pixels", PIXELS)):
        for name, of, by, columns in kinds:
            if tel == of and maker == by and columns <= names and timed and wide == (role == "pixels"):
                return role, name
    for name, of, columns, why in REFUSED:
        if tel == of and columns <= names and wide == ("RAW_CNTS" in columns or "FFI_FILE" in columns):
            return "refused", name, why
    if any(re.search(r"TIME|TMID|^T$|BJD", n) for n in names) and any(re.search(r"FLUX|FCOR|^IFL|MAG", n) for n in names):
        return "refused", "files of an unknown kind", f"of {maker or 'an unnamed maker'}, with the columns {', '.join(sorted(names)[:6])}"
    return None


def own_light(h):
    """How much of its own light EVEREST left in each cadence of K2: 1 where the motion of the telescope is known from other cadences, 0 where the cadence was explained by itself, and a dip there with it. At the deepest roll of campaign 15 three cadences of a
    transit of EPIC 249236972 b came out near zero.

    EVEREST 2 (Luger et al. 2018, section 2) says: raw light = star + motion + noise, the motion a sum over products of up to three pixels and over those of neighbouring stars, with variances (LAMB..), break points and a noise model (GPWHITE, GPRED,
    GPTAU, a Matern-3/2 kernel) that stand in its file, as the pixels do. C is the covariance of all three, K that of star and noise. All other cadences leave the light of cadence i open by 1/[C^-1]ii, and without a motion by 1/[K^-1]ii. What is returned is the
    second over the first. That part of a planted dip is left in the corrected light: measured with 194,000 planted dips in 60 stars, .97 times this number, with a spread of .02 to .05 (.local/experiments/k2roll). For a cadence that EVEREST marked and did not learn from, the same with it added. Products need no matrix of their own: the sum over
    all products of n pixels for two cadences follows from the power sums of x[j] y[j] (Newton's identities). NaN: the file does not tell."""
    q, d = h[1].header, h[1].data
    out, raw, t = np.full(len(d), np.nan), np.asarray(d["FRAW"], float), np.asarray(d["TIME"], float)
    if len(h) < 3 or "FPIX" not in (h[2].columns.names if hasattr(h[2], "columns") else ()) or q.get("PLDORDER") not in (1, 2, 3) or any(q.get(k) is None for k in ("GPWHITE", "GPRED", "GPTAU", "BPAD", "BRKPT01")):
        return out
    pixels, near = (np.asarray(h[2].data[k], float).reshape(len(d), -1) if k in h[2].columns.names else np.zeros((len(d), 0)) for k in ("FPIX", "X1N"))    # one pixel or one neighbour alone comes without its second axis
    good = np.isfinite(t) & np.isfinite(raw) & np.isfinite(pixels).all(1) & np.isfinite(near).all(1)
    marked = (np.asarray(d["QUALITY"], np.int64) & (1 << 22 | 1 << 23 | 1 << 24 | 1 << 26)) > 0    # everest/fits.py: a mark of the mission, no light, an outlier, a transit
    noise, x = np.asarray(d["FRAW_ERR"], float)**2+q["GPWHITE"]**2, pixels/raw[:, None]
    ends = [q[k] for k in sorted(k for k in q if k.startswith("BRKPT"))]
    for b, end in enumerate(ends):
        first, pad, at = ends[b-1]+1 if b else 0, q["BPAD"], np.arange(len(t))
        some = at[good & (at >= first-pad*(b > 0)) & (at <= end+pad*(b < len(ends)-1))]    # with the overlap from which EVEREST learns too
        m, o = some[~marked[some]], some[marked[some]]
        def motion(i, j):
            one, two, three = (x[i]**k@(x[j]**k).T for k in (1, 2, 3))
            sums = one, (one**2+two)/2, (one**3+3*one*two+2*three)/6
            return sum((lam*(sums[n]+near[i]**(n+1)@(near[j]**(n+1)).T) for n in range(q["PLDORDER"]) if (lam := q.get(f"LAMB{b+1:02}{n+1:02}")) is not None), np.zeros((len(i), len(j))))
        def star(i, j):
            r = math.sqrt(3)*np.abs(t[i][:, None]-t[j])/q["GPTAU"]
            return q["GPRED"]**2*(1+r)*np.exp(-r)
        if len(m) < 50:
            continue
        def opened(more):
            """For the cadences that were learned from: [C^-1]ii. For the marked ones: how far the others leave their light open. By Cholesky's factor, for the variances of star and motion are a million times that of the noise, and an inverse loses it."""
            factor = np.linalg.cholesky((motion(m, m) if more else 0.)+star(m, m)+np.diag(noise[m]))
            back = solve_triangular(factor, np.eye(len(m)), lower=True)
            to = (motion(m, o) if more else 0.)+star(m, o)
            mine = np.array([motion(np.array([i]), np.array([i]))[0, 0] for i in o]) if more else np.zeros(len(o))
            return (back**2).sum(0), np.maximum(mine+q["GPRED"]**2-(solve_triangular(factor, to, lower=True)**2).sum(0), 0)+noise[o]
        (sure, wide), (bare, narrow) = opened(True), opened(False)
        for i, e in ((m, sure/bare), (o, narrow/wide)):
            mine = (i >= first) & (i <= end)
            out[i[mine]] = e[mine]
    return out


def curve(path, name):
    """A light curve file of a known kind, or a word on why it cannot be used."""
    with fits.open(path) as h:
        p, q, d = h[0].header, h[1].header, h[1].data
        tel, reference = mission(p), q["BJDREFI"]+(q.get("BJDREFF") or 0)
        get = lambda c: np.asarray(d[c], float)
        t, crowd, s, cadence, plain, knots, marked = get("T" if name == "K2SFF" else "TIME")+reference, 1., None, None, None, None, None
        if name == "EVEREST":
            # EVEREST sets marks of its own beside those of the mission (everest/config.py, missions/k2/k2.py, fits.py): bit 23 for one of the mission's marks or for light more than 10 sigma from the rest, 25 for an outlier, 27 for a transit
            # that it masked. A deep transit carries all three, and with bit 23 the floor of each transit of TOI-7503 b was thrown away. What the mission has marked is in its own bits. The first days of campaign 2 are bad altogether.
            y, bad, cadence = np.where(np.isfinite(get("FLUX")), get("FCOR"), np.nan), np.asarray(d["QUALITY"], np.int64) & ~(1 << 22 | 1 << 24 | 1 << 26 | ROLLING), np.asarray(d["CADN"], int)
            if p.get("CAMPAIGN") == 2:
                bad |= t < 2454833+2061.5
            marked = (np.asarray(d["QUALITY"], np.int64) & 1 << 22) > 0    # curves() asks K2SFF about them
        elif name == "QLP":
            # Made from the full images, by the difference to a mean image and against the brightness that the catalogue gives this star, so the light of its neighbours is out of it. SYS_RM_FLUX is free of the
            # motion of the telescope and still has the star's own changes, which the polynomial under each transit takes. Older sectors have a spline taken out instead: unflattened().
            column = next(c for c in ("SYS_RM_FLUX", "KSPSAP_FLUX", "DET_FLUX", "SAP_FLUX") if c in d.names)
            y, bad = get(column), np.asarray(d["QUALITY"], int)
            if column in ("KSPSAP_FLUX", "DET_FLUX"):
                plain, knots = get("SAP_FLUX"), number(q.get("KSPBSMIN")) or .3
        elif name == "K2SFF":
            y, bad, cadence = get("FCOR"), np.asarray(d["MOVING"], int), np.asarray(d["CADENCENO"], int)
        else:
            y, s, bad, crowd = get("PDCSAP_FLUX"), get("SAP_FLUX"), np.asarray(d["SAP_QUALITY"], int) & ~ROLLING if name == "Kepler" else np.asarray(d["QUALITY"], int), number(q.get("CROWDSAP")) or 1.
        lost = own_light(h) < .5 if name == "EVEREST" else None
        no, who, sky, mags = p.get({"TESS": "SECTOR", "Kepler": "QUARTER", "K2": "CAMPAIGN"}[tel]), p.get("TICID") or p.get("KEPLERID") or p.get("OBJECT"), (p.get("RA_OBJ"), p.get("DEC_OBJ"), number(p.get("PMRA")) if tel == "TESS" else None, number(p.get("PMDEC")) if tel == "TESS" else None), {k: number(p.get(k.upper())) for k in ("jmag", "kmag")}
    known, rolled = np.isfinite(t), 0
    if lost is not None:
        # A cadence that has the part e of its own light adds D^2/s^2 (e-1/2) to the evidence for a dip of the depth D: below a half it speaks against a dip that is there. The mean of many equal cadences says the same: one more makes it better
        # only if the variance of that one, s^2/e, is below twice the usual one
        rolled = int((lost & (bad == 0) & np.isfinite(y)).sum())
        bad = bad | lost
    ok = known & np.isfinite(y) & (bad == 0)
    if ok.sum() < 50:
        return f"only {ok.sum()} good cadences of {known.sum()}"
    if np.median(y[ok]) <= 0:    # TOI-1231, sector 37: the mission's own light curve stands at -1,057,755 e/s. Divided by that, its transit points upwards, and a confirmed planet was called a pair of stars
        return f"its light is below zero ({np.median(y[ok]):.4g} in the middle), so the file is broken"
    out = Sector(telescope=tel, no=no, name=f"{tel} {dict(Kepler='Q', TESS='S', K2='C')[tel]}{no}", file=path, who=who, t=t[ok], y=y[ok]/np.median(y[ok]), cad=float(np.median(np.diff(t[known]))), span=(t[known][0], t[known][-1]), crowd=crowd,
                 sky=sky, mags=mags, hlsp="hlsp" in path.name.lower(), reference=reference, bad=int((bad[known] != 0).sum()), kind=name, pair=("SAP", "PDCSAP") if s is not None else None)
    out.level, out.rolled = float(np.median(y[ok])), rolled
    # The corrected flux is free of the light of neighbours, the raw flux is not.
    out.sap = 1+(s[ok]/np.nanmedian(s[ok])-1)/crowd if s is not None else np.full(int(ok.sum()), np.nan)
    keep = no_spikes(out.y)
    out.t, out.y, out.sap, out.cadence = out.t[keep], out.y[keep], out.sap[keep], cadence[ok][keep] if cadence is not None else None
    if marked is not None:
        out.marked = marked[ok][keep]
    if plain is not None and np.isfinite(plain[ok]).all() and np.median(plain[ok]) > 0:
        out.plain, out.knots = (plain[ok]/np.median(plain[ok]))[keep], knots
    return out


def unflattened(sectors, hours):
    """The older light curves of QLP have a spline taken out whose knots may stand 0.3 days apart (KSPBSMIN in the file). It follows whatever is longer than about half of that, so a longer dip goes with it:
    of the second transit of TIC 233056078.01, 15 hours long and 6000 ppm deep, 300 ppm are left in the flattened column. For such a transit the flux before the spline is taken. It is noisier, and that is measured.
    Called before anything is left out of the light curves."""
    for s in sectors:
        if getattr(s, "plain", None) is not None and hours/24 > s.knots/2:
            keep = no_spikes(s.plain)
            s.t, s.y, s.sap, s.plain, s.raised = s.t[keep], s.plain[keep], s.sap[keep], None, True


def no_spikes(y):
    """Single cadences far from both neighbours are cosmic rays or flares. Two low ones in a row may be an eclipse and stay."""
    d = np.diff(y)
    s = 1.4826*np.median(np.abs(d-np.median(d)))
    before, after = np.r_[0, d], np.r_[-d, 0]
    return ~((np.minimum(before, after) > 5*s) | (np.maximum(before, after) < -5*s))


def survey(folder):
    """Every FITS file below the folder and what it is: light curves of known kinds, pixel files of known kinds, and what was refused."""
    light, pixel, refused, told = [], [], {}, folder.parent/"data.json"
    whole = lambda f: (folder/f["name"]).is_file() and (folder/f["name"]).stat().st_size == (f.get("bytes") or (folder/f["name"]).stat().st_size)
    gone = [f for f in json.loads(told.read_text()).get("files") or [] if f.get("name") and (f.get("error") or f.get("sha256") and not whole(f))] if folder.name == "data" and told.is_file() else []
    if gone:    # TIC 160188602.02 was judged from the one light curve of six that a tidied record still had, and seemed to have a period that nobody could know (28 December 2026)
        raise ValueError(f"raw files are missing: {len(gone)} of the files that data.json names, {gone[0]['name']} first. tools/raw RECORD --back brings them, and on a part of the light nothing is judged")
    for p in sorted(folder.rglob("*.fits"))+sorted(folder.rglob("*.fits.gz")):
        k = None if "fast-lc" in p.name else kind(p)    # the same sector is there with two minutes too
        if k and k[0] == "refused":
            refused.setdefault(k[1:], []).append(p.name)
        elif k:
            (light if k[0] == "light" else pixel).append((p, k[1]))
    return light, pixel, refused


def curves(files, say, left=None):
    """Every quarter, sector or campaign once: the shortest cadence above one minute, of two equal ones the mission's own product. A light curve of QLP only where the mission has none that can be used, however
    fast it is: its aperture and its errors are not those of the pixel files. For K2 the light curve of EVEREST, with that of K2SFF beside it as the second correction."""
    rank = lambda c: (c.kind == "QLP", round(c.cad*DAY), c.hlsp)
    best, second = {}, {}
    for p, name in files:
        c = curve(p, name)
        if isinstance(c, str) or c.cad*DAY < 59:
            say(f"not used: {p.name}, {c if isinstance(c, str) else f'cadence {c.cad*DAY:.0f} s'}")
            if left is not None and isinstance(c, str):
                left.append(f"{p.name}, {c}")
            continue
        place = second if name == "K2SFF" else best
        old = place.get((c.telescope, c.no))
        if old is None or rank(c) < rank(old):
            place[c.telescope, c.no] = c
    for kind_ in {c.kind for c in best.values()}:    # the same star, the same telescope and the same maker: one that is many times brighter or fainter than all others is broken too
        same_ = {k: c for k, c in best.items() if c.kind == kind_ and c.kind in ("SPOC", "Kepler") and getattr(c, "level", None)}
        if len(same_) > 2:
            usual = float(np.median([c.level for c in same_.values()]))
            for k, c in same_.items():
                if not .2 < c.level/usual < 5:
                    say(f"not used: {c.file.name}, its light is {c.level/usual:.2g} times that of the other light curves of this star, so the file is broken")
                    if left is not None:
                        left.append(f"{c.name}, its light is {c.level/usual:.2g} times that of the other light curves of this star, so the file is broken")
                    del best[k]
    for key, c in second.items():
        if key not in best:
            best[key] = c
            continue
        main, at = best[key], dict(zip(c.cadence, c.y))
        main.sap, main.pair, main.beside = np.array([at.get(k, np.nan) for k in main.cadence]), ("K2SFF", "EVEREST"), c.file.name
        # A moment counts if both makers have light there. K2SFF leaves out what was taken while the telescope moved (Vanderburg & Johnson 2014), EVEREST tries to mend it: at the end of campaign 13 it has K2-136 fall to minus 36 per
        # cent of its light within five hours.
        both = np.isfinite(main.sap)
        if both.sum() >= 50:
            # What EVEREST calls far from the rest is a deep transit if K2SFF has at least half of it too, and else a fault of the correction
            away = lambda y: y/median_filter(y, 2*round(.5/main.cad)+1, mode="nearest")-1
            own, other = away(main.y[both]), away(main.sap[both])
            apart = np.abs(own-other)
            both[both] = ~(main.marked[both] & ((own > 0) | (apart > np.maximum(.5*np.abs(own), 5*1.4826*np.median(apart)))))    # five sigma as in no_spikes
            say(f"{main.name}: {(~both).sum()} cadences left out that only EVEREST has, or has otherwise than K2SFF")
            main.t, main.y, main.sap, main.cadence, main.bad = main.t[both], main.y[both], main.sap[both], main.cadence[both], main.bad+int((~both).sum())
    for tel in {c.telescope for c in best.values()}:
        stars = {str(c.who) for c in best.values() if c.telescope == tel}
        need(len(stars) == 1, f"light curves of {len(stars)} stars of {tel} below this folder: {', '.join(sorted(stars))}")
    for c in best.values():
        say(f"{c.name}: {c.file.name} ({c.kind}{', beside it '+c.beside if hasattr(c, 'beside') else ''}), {len(c.t)} good cadences of {c.cad*DAY:.0f} s, {c.bad} flagged ones left out"+(f", {c.rolled} of them because the correction of the telescope's motion took off more than half of their own light" if getattr(c, "rolled", 0) else ""))
    return sorted(best.values(), key=lambda c: c.t[0])


def share(t, low, high, cad):
    """How much of the stretch from low to high was observed."""
    if not len(t) or high <= low:
        return 0.
    n = int(np.searchsorted(t, high, side="left"))-int(np.searchsorted(t, low, side="right"))
    return max(n, 0)*cad/(high-low)


def state(sec, c, days):
    """Was the transit at c seen? It needs most of itself, and data within one duration to both sides. "half": at least half of it was watched, with data to both sides. It counts in the joint fit and in the light of the odds, where all transits speak together;
    a depth and a time of its own are not asked of it. K2-350 at 42.4 days: of three transits of K2 two lack single points, and the fit knew only the third."""
    seen, before, after = (share(sec.t, c+q*days, c+w*days, sec.cad) for q, w in ((-.5, .5), (-1.5, -.5), (.5, 1.5)))
    beside_ = min(before, after) >= .3
    kind = "gap" if seen < .1 else "kept" if seen >= .7 and beside_ else "half" if watched(sec, c, days) and beside_ else "dropped"
    return kind, min(seen, 1.)


def watched(sec, c, days):
    """Does the transit at c count as one that was seen? If at least half of it was watched, give or take half a point: the definition of our exam with planted planets (.local/experiments/exam_run/score.py). Thompson et al. (2018, appendix A.3.7.1, "rubble") ask for 75 per cent of
    the points that two lengths of the transit would have. state() asks for more, for what is measured in one transit alone, its time and its depth."""
    t = sec.t
    n = int(np.searchsorted(t, c+days/2, side="left"))-int(np.searchsorted(t, c-days/2, side="right"))
    return bool(n > 0 and n*sec.cad >= .5*days-sec.cad/2)


def cut(sec, c, days, order, hide=None):
    """The cadences around c and an orthonormal basis of the polynomial under them. Neighbouring transits are left out."""
    a, b = np.searchsorted(sec.t, (c-WIDE*days, c+WIDE*days))
    i = np.arange(a, b)
    if hide is not None:
        i = i[~hide[a:b]]
    x = sec.t[i]-c
    return i, x, np.linalg.qr(np.vander(x/(WIDE*days), order+1))[0]


def amplitude(y, m, q):
    """How deep is the shape m in y above a free polynomial? The depth, and the weight that turns white noise into its error."""
    free = m-q@(q.T@m)
    w = float(free@free)
    return -(free@y)/w, w


def beside(sec, i, x, m, q):
    """The same measurement in the second light curve. Where it lacks some cadences the rest must do, if it is most of them."""
    y = sec.sap[i]
    ok = np.isfinite(y)
    if ok.all():
        return amplitude(y/np.median(y), m, q)[0]
    if ok.mean() < .7 or share(x[ok], *(np.array([-.5, .5])*np.ptp(x[np.abs(m) > 0]) if (np.abs(m) > 0).any() else (-1, 1)), sec.cad) < .6:
        return np.nan
    return amplitude(y[ok]/np.median(y[ok]), m[ok], np.linalg.qr(np.vander(x[ok]/np.abs(x).max(), q.shape[1]))[0])[0]


def phase(t, o):
    """Days from the nearest transit. Where another planet pulls, each transit has a time of its own beside the even beat."""
    x = (t-o["epoch"]+o["period"]/2) % o["period"]-o["period"]/2
    if o.get("own"):
        n = np.rint((t-o["epoch"]-x)/o["period"]).astype(int)
        known = np.array(sorted(o["own"]))
        x = x-np.interp(n, known, [o["own"][k] for k in known])    # a transit in a gap comes about when its neighbours do
    return x


def halfway(sectors, o):
    """Is there a dip as deep as the first exactly between two of them? Then a planet comes round twice as often as the list says. (depth, error) there, or None. A pair of stars with two eclipses that
    are nearly alike looks the same, and is found afterwards by its odd and even dips. TOI-2285 b stood in the lists with 27.27 days, and goes round in 13.64 (Fukui et al. 2025)."""
    first = [t for t in (alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "kept")]
    half = dict(o, epoch=o["epoch"]+o["period"]/2)
    for s in sectors:    # the noise was measured with the places of the first dip left out. The same noise holds for the other one
        need(s.beta, "the noise is not measured")
    second = [alone(t, half, middle(half)) for t in transits(sectors, half) if t["state"] == "kept"]
    if len(first) < 2 or len(second) < 2:
        return None
    (a, ea, _), (b, eb, _) = mean(first), mean(second)
    return (b, eb) if b > 5*eb and b > .6*a and abs(a-b) < 3*math.hypot(ea, eb) else None


def every_third(kept):
    """Does only every third, fourth or fifth of these dips exist? Then the listed period is that part of the true one. (how many, which, depth, error, depth between, its error) or None.
    The test compares two groups of transits as Thompson et al. (2018), appendix A.4.1.4, do for the odd and the even ones: the difference over its error. They look for pairs of stars and so for every second one alone, and
    halfway and the rule about odd and even dips do that here. Ours is that groups of three to five are asked too, that 5 sigma have to lie between the groups, that nothing is seen between (below 3 sigma and below a
    quarter of the depth) and that the dips that remain are three at least. TIC 220555302.01 stood in a public list with 4.817 days: every third dip has 852 +- 81 ppm, those between 41 +- 69. It goes round in 14.451."""
    best = None
    for a in (3, 4, 5):
        for j in range(a):
            on, off = [t for t in kept if t["n"] % a == j], [t for t in kept if t["n"] % a != j]
            if len(on) < 3 or len(off) < a-1:
                continue
            (m, e, _), (n, g, _) = mean(on), mean(off)
            apart = (m-n)/math.hypot(e, g)
            if apart > 5 and m > 5*e and n < 3*g and n < .25*m and (best is None or apart > best[0]):
                best = apart, a, j, m, e, n, g
    return best and best[1:]


def at_its_own_time(tr, o):
    """Depth and error of one transit where its own chi-square is lowest."""
    own = dict(tr, expected=tr["expected"]+tr["late"])
    if state(tr["sector"], own["expected"], o["hours"]/24)[0] != "kept":    # at its own time it falls into a gap
        return 0., math.inf
    i, x, q, y = window(own, o)
    v, w = amplitude(y, shape(x, tr["sector"].cad, o)[0], q)
    return v, tr["sector"].white*tr["sector"].beta/math.sqrt(w)


def chance_to_wander(clear, o, line):
    """How often would transits that keep an even beat seem to wander as much as these, only because each is weak? The same dip is put into the same light curves at quiet places, and its own time is
    looked for in the same way. What a time of its own gains is how much its chi-square falls from the even beat to the lowest place. The range where chi-square rises by 1 is no error for a weak dip: noise
    beside an edge can take it many minutes away, so with that range alone 57 transits of 6.6 sigma each (TOI-220 b) seemed to wander, and laid on top of each other at those times they got edges far too steep."""
    rng, deep, days = np.random.default_rng(57), middle(o), o["hours"]/24
    gained = lambda tau, c, at: float(np.interp(at, tau, c)-c.min())
    real = min(sum(gained(*t["curve"], at) for t, at in zip(clear, line)), sum(gained(*t["curve"], 0.) for t in clear))
    here = {id(t["sector"]): t["sector"] for t in clear}
    pools = {}
    for k, sec in here.items():
        got = []
        for c in rng.permutation(getattr(sec, "free", np.array([])))[:max(12, min(60, 800//len(here)))]:
            i, x, q = cut(sec, c, days, sec.order, sec.hide)
            y = sec.y[i]/np.median(sec.y[i])-deep*shape(x, sec.cad, o)[0]
            v, w = amplitude(y, shape(x, sec.cad, o)[0], q)
            tau, chi = scan(dict(sector=sec, expected=c), o, deep, cut_=(i, x, q, y))
            if v > 5*sec.white*sec.beta/math.sqrt(w) and not valley(tau, chi)[4]:    # chosen like the real ones
                got.append(gained(tau, chi, 0.))
        pools[k] = got
    every = [g for v in pools.values() for g in v]
    if len(every) < 12:
        return None
    draws = np.array([sum(rng.choice(pools[id(t["sector"])] if len(pools[id(t["sector"])]) >= 12 else every) for t in clear) for _ in range(1000)])
    return dict(real=real/len(clear), by_chance=float(draws.mean())/len(clear), sigma=float((real-draws.mean())/max(draws.std(), 1e-9)), chance=float((draws >= real).mean()))


def wandering(kept, o, wide=False):
    """How far each transit comes from an even beat, if the times of the strong ones say clearly that there is none. Planets that pull on each other can be hours early or late,
    and laid on top of each other at even times such transits give one that is too long and too shallow. Weak transits have no time of their own, and moving them would make a dip out of noise.
    With `wide` a transit counts by its depth at its own time: that is asked only when places are empty where a dip should be. TOI-4185.01: the two of 2019 come 4.8 hours before the beat of the others."""
    clear = [t for t in kept if t["timed"] and (t["depth"] > 5*t["depth_err"] or wide and t["depth"] < 2*t["depth_err"] and (lambda v, e: v > 5*e)(*at_its_own_time(t, o)))]
    if o.get("own") or len(clear) < 5 or len(clear) < .6*len(kept):
        return None
    n, late, err = (np.array(v, float) for v in zip(*((t["n"], t["late"], max((t["late_high"]-t["late_low"])/2, 1/1440)) for t in clear)))
    slope, start_ = np.polyfit(n, late, 1, w=1/err)
    rest = late-slope*n-start_
    if ((rest/err)**2).sum() < 4*(len(n)-2) or np.abs(rest).max() < max(.04*o["hours"]/24, 5/1440):
        return None
    luck = chance_to_wander(clear, o, slope*n+start_)
    if luck and luck["sigma"] < 4:    # four, because the noise in a transit need not be quite that beside it, and moving the transits without need makes a wrong shape
        return None
    return dict(period=o["period"]+slope, epoch=o["epoch"]+start_, own={int(a): float(b) for a, b in zip(n, rest)}, worse=float(((rest/err)**2).sum()/(len(n)-2)))


TURNS = (.4, .5, .65, .8, 1., 1.3, 1.7, 2.2, 3.)    # the length of one swing against the whole time that was watched


def smooth_times(n, curves, days):
    """One smooth swing for the times of all transits, a straight line and a sine: the lowest sum of their chi-square curves. Returns (how much lower than the best straight line, the times). Many weak transits
    together can show what none of them shows alone."""
    n, span = np.asarray(n, float), max(np.ptp(n), 1.)
    mid, tau = (n.max()+n.min())/2, curves[0][0]
    grid = np.array([np.interp(tau, *c)-np.median(c[1]) for c in curves])    # all on the same steps
    step, rows = tau[1]-tau[0], np.arange(len(n))
    def total(t):
        """t: (many, transits). A time beyond the edge costs as much as no dip at all."""
        at = (t-tau[0])/step
        k = np.clip(at.astype(int), 0, len(tau)-2)
        f = at-k
        v = grid[rows, k]*(1-f)+grid[rows, k+1]*f
        return np.where((at < 0) | (at > len(tau)-1), 0., v).sum(1)
    x = (n-mid)/span*2
    def best(shapes, tries, rng):
        """The coefficients with the lowest sum: many random ones, and the best few refined by ever smaller random steps."""
        c = rng.uniform(-1, 1, (tries, len(shapes)))*days*SCAN*.8
        v = total(c@shapes)
        c = c[np.argsort(v)[:12]]
        for size in .3*days*SCAN*.6**np.arange(14):
            more = (c[:, None]+rng.normal(0, size, (len(c), 40, len(shapes)))).reshape(-1, len(shapes))
            c = np.concatenate([c, more])
            c = c[np.argsort(total(c@shapes))[:12]]
        return float(total(c[:1]@shapes)[0]), c[0]@shapes
    rng = np.random.default_rng(3)
    line = np.array([np.ones_like(x), x])
    flat, _ = best(line, 2000, rng)
    found = min((best(np.concatenate([line, [np.sin(2*np.pi*n/(span*t)), np.cos(2*np.pi*n/(span*t))]]), 4000, rng) for t in TURNS), key=lambda b: b[0])
    return flat-found[0], found[1]


def swinging(kept, o, sectors, null=14):
    """The transits of a planet that another one pulls on, when each is too weak to have a time of its own. Kepler-1972 b (KOI-3184.01): one sigma each, up to four hours early and late, and at even times there was
    nothing in four quarters. The same search is made where there is no transit, with the same dip put in at even times. Only a gain far above all of those counts."""
    if o.get("own") or len(kept) < 12:
        return None
    deep, days = middle(o), o["hours"]/24
    gain, late = smooth_times([t["n"] for t in kept], [t["curve"] for t in kept], days)
    if gain < 25:
        return None
    chance = []
    for k in range(null):
        shift_, curves, n = o["period"]*(.12+.76*(k+.5)/null), [], []
        for t in kept:
            c, sec = t["expected"]+shift_, t["sector"]
            if state(sec, c, days)[0] != "kept" or abs(phase(c, o)) < 2.2*SCAN*days:
                continue
            i, x, q = cut(sec, c, days, sec.order, sec.hide)
            if share(sec.t[i], c-days/2, c+days/2, sec.cad) < .7:
                continue
            y = sec.y[i]/np.median(sec.y[i])-deep*shape(x, sec.cad, o)[0]
            curves.append(scan(dict(sector=sec, expected=c), o, deep, cut_=(i, x, q, y))), n.append(t["n"])
        if len(n) > .5*len(kept):
            chance.append(smooth_times(n, curves, days)[0])
    if len(chance) < 5 or gain < 2*max(chance) or gain < np.mean(chance)+5*max(np.std(chance), 2.):
        return None
    n = np.array([t["n"] for t in kept], float)
    slope, first = np.polyfit(n, late, 1)
    there = [at_its_own_time(dict(t, late=x), o) for t, x in zip(kept, late)]
    w = np.array([1/e**2 for _, e in there])
    before, sure = mean(kept), float((w*[v for v, _ in there]).sum()/math.sqrt(w.sum()))
    if sure < 5 or sure**2-max(before[0]/before[1], 0)**2 < 25:    # a swing that does not make the signal stronger is none
        return None
    return dict(period=o["period"]+slope, epoch=o["epoch"]+first, own={int(a): float(b) for a, b in zip(n, late-slope*n-first)}, worse=gain, chance=max(chance))


def _swing_grid(t, y, e, freqs, C0, S0):
    """Exact weighted (linear + sinusoid) delta chi2 and best amplitude over freqs."""
    sw = 1./e
    x = (t-t.mean())/max(float(t.max()-t.min()), 1.)
    Q, _ = np.linalg.qr(np.column_stack([sw, sw*x]))
    yw = sw*y
    r0 = yw-Q@(Q.T@yw)
    chi2_0 = float(r0@r0)
    if chi2_0 <= 0:
        return 0., 0., 0, 0.
    C, S = sw[:, None]*C0, sw[:, None]*S0
    C, S = C-Q@(Q.T@C), S-Q@(Q.T@S)
    a11, a22, a12 = np.einsum("ij,ij->j", C, C), np.einsum("ij,ij->j", S, S), np.einsum("ij,ij->j", C, S)
    det = a11*a22-a12*a12
    good = det > 1e-9*np.maximum(a11*a22, 1e-30)
    b1, b2 = C.T@r0, S.T@r0
    dc = np.where(good, (a22*b1*b1-2.*a12*b1*b2+a11*b2*b2)/np.where(good, det, 1.), 0.)
    bi = int(np.argmax(dc))
    cc = (a22[bi]*b1[bi]-a12[bi]*b2[bi])/det[bi] if good[bi] else 0.
    ss = (-a12[bi]*b1[bi]+a11[bi]*b2[bi])/det[bi] if good[bi] else 0.
    return chi2_0, float(dc[bi]), bi, float(math.hypot(cc, ss))


def fast_swing(kept, o, label="", alpha=None, max_shuffles=20000, oversample=4):
    """Dense sinusoidal search on timed transits from max(4*P, 20 d) to 2*span with a sequential pair-permutation null.
    Emits word='WARN' (or 'OK') that decides nothing: catches multi-cycle TTVs missed by swinging()'s coarse TURNS (e.g. TOI-6708 at 219.65 d over 2,580 d).
    Single-transit timing glitches (> max(5*MAD, duration) or > 5 robust sigma) are clipped before searching; null permutes (y_det, err) pairs together.
    Seed is derived deterministically from the signal name (label). Shuffles grow sequentially until exact two-sided 99.73% (3-sigma) Clopper & Pearson (1934, Biometrika 26, 404)
    confidence intervals for the permutation p-values lie strictly on one side of alpha = verdict.RARE (0.0027), or max_shuffles is reached
    (sequential Monte Carlo stopping: Besag & Clifford 1991, Biometrika 78, 301; Fay & Follmann 2002, The American Statistician 56, 63). Expected false-warning rate <= alpha (<= 0.65 per 240 null planets)."""
    import verdict
    alpha = verdict.RARE if alpha is None else float(alpha)
    trs = [t for t in kept if t.get("timed") and t.get("late") is not None and t.get("expected") is not None]
    if o.get("own") or len(trs) < 12:
        return None
    t = np.array([float(x["expected"]) for x in trs])
    y = np.array([float(x["late"]) for x in trs])
    e = np.array([max((float(x["late_high"])-float(x["late_low"]))/2., 1/1440) for x in trs])
    dur_d = (o.get("hours") or 2.)/24.
    med = float(np.median(y))
    mad = 1.4826*float(np.median(np.abs(y-med)))
    keep = np.abs(y-med) <= max(5.*mad, dur_d)
    if keep.sum() >= 12:
        z = (y[keep]-np.median(y[keep]))/e[keep]
        zmad = max(1.4826*float(np.median(np.abs(z-np.median(z)))), 1.)
        keep2 = np.abs(z-np.median(z)) <= 5.*zmad
        idx = np.flatnonzero(keep)[keep2] if keep2.sum() >= 12 else np.flatnonzero(keep)
        t, y, e = t[idx], y[idx], e[idx]
    n, span = len(t), float(t.max()-t.min())
    p_min = max(4.*float(o["period"]), 20.)
    f_lo, f_hi = 1./(2.*span) if span > 0 else 1., 1./p_min
    if n < 12 or f_hi <= f_lo:
        return None
    n_f = min(int(math.ceil((f_hi-f_lo)/(1./(oversample*span))))+1, 2500)
    freqs = np.linspace(f_lo, f_hi, n_f)
    ang = 2.*np.pi*(t-t.min())[:, None]*freqs[None, :]
    C0, S0 = np.cos(ang), np.sin(ang)
    sw, x = 1./e, (t-t.mean())/max(span, 1.)
    beta = np.linalg.lstsq(np.column_stack([sw, sw*x]), sw*y, rcond=None)[0]
    y_det = y-(beta[0]+beta[1]*x)
    chi2_0, obs_dc, bi, amp_d = _swing_grid(t, y_det, e, freqs, C0, S0)
    if chi2_0 <= 0:
        return None
    obs_r2 = obs_dc/chi2_0
    tag = str(label or f"{float(o['period']):.8f}:{float(o.get('epoch', t[0])):.5f}")
    seed = int.from_bytes(hashlib.blake2b(tag.encode(), digest_size=8).digest(), "little")
    rng = np.random.default_rng(seed)
    m = h_dc = h_r2 = 0
    null_r2_max = 0.
    tail = 0.00135    # two-sided 99.73% (3-sigma) Clopper-Pearson stopping interval
    while m < max_shuffles:
        step = min(50 if m < 200 else 200 if m < 2000 else 1000, max_shuffles-m)
        for _ in range(step):
            perm = rng.permutation(n)
            c0_k, dc_k, _, _ = _swing_grid(t, y_det[perm], e[perm], freqs, C0, S0)
            r2_k = dc_k/max(c0_k, 1e-30)
            if r2_k > null_r2_max:
                null_r2_max = r2_k
            if dc_k >= obs_dc:
                h_dc += 1
            if r2_k >= obs_r2:
                h_r2 += 1
        m += step
        lo_dc = 0. if h_dc == 0 else float(beta_law.ppf(tail, h_dc, m-h_dc+1))
        hi_dc = 1. if h_dc == m else float(beta_law.ppf(1.-tail, h_dc+1, m-h_dc))
        lo_r2 = 0. if h_r2 == 0 else float(beta_law.ppf(tail, h_r2, m-h_r2+1))
        hi_r2 = 1. if h_r2 == m else float(beta_law.ppf(1.-tail, h_r2+1, m-h_r2))
        if lo_dc > alpha or lo_r2 > alpha or (hi_dc < alpha and hi_r2 < alpha):
            break
    p_dc, p_r2 = (1.+h_dc)/(1.+m), (1.+h_r2)/(1.+m)
    se_r2 = math.sqrt(p_r2*(1.-p_r2)/(1.+m))
    warn = p_r2 < alpha and p_dc < alpha
    return dict(word="WARN" if warn else "OK", transits=int(n), span_d=round(span, 2), period_d=round(1./float(freqs[bi]), 2),
                amp_min=round(amp_d*1440., 2), delta_chi2=round(obs_dc, 2), r2=round(obs_r2, 4),
                p_dc=round(p_dc, 6), p_r2=round(p_r2, 6), se_r2=round(se_r2, 6),
                null_r2_max=round(null_r2_max, 4), shuffles=int(m), expected_false_rate=alpha)


def companion_orbits(masks, reference):
    """A separate clock for each companion, including measured timing offsets."""
    for p, epoch, hours, *own in masks:
        e = float(epoch)
        orbit = dict(period=float(p), epoch=e+reference if e < 2.4e6 else e, hours=float(hours))
        if own and own[0]:
            orbit["own"] = {int(k): float(v) for k, v in own[0].items()}
        yield orbit


def mask_signals(sectors, masks, reference):
    for orbit in companion_orbits(masks, reference):
        for sec in sectors:
            without(sec, orbit)


def without(sec, o):
    """Takes the transits of another planet out of the data."""
    keep = np.abs(phase(sec.t, o)) >= .6*o["hours"]/24
    sec.t, sec.y, sec.sap = sec.t[keep], sec.y[keep], sec.sap[keep]
    if getattr(sec, "cadence", None) is not None and len(sec.cadence) == len(keep):
        sec.cadence = sec.cadence[keep]


def white_noise(y):
    """Scatter from one cadence to the next. Where the star itself changes fast, its slope goes into that: then the scatter against the two neighbours, which is free of it."""
    step, bend = (1.4826*float(np.median(np.abs(np.diff(y, n)-np.median(np.diff(y, n)))))/w for n, w in ((1, math.sqrt(2)), (2, math.sqrt(6))))
    return bend if bend < .9*step else step


def noise(sec, o):
    """Measures a transit at many times that have none, with polynomials of order 1 to 4. The lowest order whose scatter is within a twentieth
    of the smallest is taken, and its scatter over that of white noise is the noise factor."""
    days = o["hours"]/24
    sec.white = white_noise(sec.y)
    hide = np.abs(phase(sec.t, o)) < .6*days
    sec.hide = hide
    step = max(days/4, (sec.t[-1]-sec.t[0])/500)
    t_free = sec.t[~hide]
    places = [c for c in np.arange(sec.t[0]+days, sec.t[-1]-days, step) if abs(phase(c, o)) > 1.1*days and state(sec, c, days)[0] == "kept"]
    places = [c for c in places if share(t_free, c-days/2, c+days/2, sec.cad) >= .7]
    sec.sites = len(places)
    if len(places) < 12:
        return sec
    rows_by = {order: [] for order in range(1, 5)}
    shifts = np.array([[0.], [days/40], [-days/40]])
    for c in places:
        a, b = np.searchsorted(sec.t, (c-WIDE*days, c+WIDE*days))
        i = np.arange(a, b)
        i = i[~hide[a:b]]
        x = sec.t[i]-c
        m, early, late = shape(x+shifts, sec.cad, o)
        diff_m = late-early
        y = sec.y[i]/np.median(sec.y[i])
        q_full = np.linalg.qr(np.vander(x/(WIDE*days), 5, increasing=True))[0]
        y_sap = sec.sap[i]
        sap_ok = np.isfinite(y_sap)
        sap_all = bool(sap_ok.all())
        if sap_all:
            y_sap_norm = y_sap/np.median(y_sap)
        elif sap_ok.mean() >= .7 and share(x[sap_ok], *(np.array([-.5, .5])*np.ptp(x[np.abs(m) > 0]) if (np.abs(m) > 0).any() else (-1, 1)), sec.cad) >= .6:
            y_sap_norm = y_sap[sap_ok]/np.median(y_sap[sap_ok])
            q_sap_full = np.linalg.qr(np.vander(x[sap_ok]/np.abs(x).max(), 5, increasing=True))[0]
            m_sap = m[sap_ok]
        else:
            y_sap_norm = None
        for order in range(1, 5):
            q = q_full[:, :order+1]
            v, w = amplitude(y, m, q)
            slip, weight = amplitude(y, diff_m, q)    # what moves a mid-time
            raw_v = np.nan if y_sap_norm is None else amplitude(y_sap_norm, m, q)[0] if sap_all else amplitude(y_sap_norm, m_sap, q_sap_full[:, :order+1])[0]
            rows_by[order].append((v, w, raw_v, c, slip*math.sqrt(weight)))
    found = {order: np.array(rows_by[order]).reshape(-1, 5) for order in range(1, 5)}
    sec.factors = {q: scatter(f[:, 0]*np.sqrt(f[:, 1]))/sec.white for q, f in found.items()}
    sec.spreads = {q: scatter(f[:, 0]) for q, f in found.items()}
    sec.order = min(q for q in found if sec.spreads[q] <= 1.05*min(sec.spreads.values()))
    v, w, raw, c, slip = found[sec.order].T
    sec.beta, sec.beta_time = max(1., scatter(v*np.sqrt(w))/sec.white), max(1., scatter(slip)/sec.white)
    sec.raw = scatter((raw-v)[np.isfinite(raw)]*np.sqrt(w[np.isfinite(raw)])) if np.isfinite(raw).sum() > 11 else None
    sec.free = c
    sec.independent = min(len(places), (sec.t[-1]-sec.t[0])/days)
    return sec


def scatter(v):
    """Standard deviation, with nothing left out: a place where the data go wild is one where a transit may fall."""
    v = v[np.isfinite(v)]
    return float(np.std(v))


def transits(sectors, o):
    """Every predicted transit inside the data, with what became of it."""
    out, days = [], o["hours"]/24
    for sec in sectors:
        low, high = (math.ceil((sec.span[0]-o["epoch"])/o["period"]), math.floor((sec.span[1]-o["epoch"])/o["period"]))
        for n in range(low, high+1):
            c = o["epoch"]+n*o["period"]
            if o.get("own"):
                c += o["own"].get(n, 0.)
            kind, seen = state(sec, c, days)
            if o.get("own") and kind in ("kept", "half") and n not in o["own"]:
                kind = "dropped"    # too weak to say when it came, and the even beat does not say it either
            row = dict(n=n, sector=sec, expected=c, state=kind, seen=seen, watched=watched(sec, c, days))
            burst = getattr(sec, "burst_times", ())
            if kind in ("half", "dropped", "gap") and len(burst) and np.any(abs(np.asarray(burst)-c) <= days/2):
                row.update(state="spoiled", reason="whole-field background burst")
            out.append(row)
    return out


def window(tr, o, order=None):
    """The data around one transit."""
    sec = tr["sector"]
    i, x, q = cut(sec, tr["expected"], o["hours"]/24, order or sec.order)
    return i, x, q, sec.y[i]/np.median(sec.y[i])


def scan(tr, o, deep, order=None, tau=None, cut_=None, m_grid=None, m0=None):
    """Chi-square of the mid-time over the whole range, the polynomial fitted again at each trial time, the depth held at that of all transits."""
    sec, days = tr["sector"], o["hours"]/24
    i, x, q, y = cut_ or window(tr, o, order)
    tau = np.linspace(-SCAN*days, SCAN*days, 2*max(150, math.ceil(SCAN*days*1440))+1) if tau is None else tau
    r = y+deep*(shape(x-tau[:, None], sec.cad, o) if m_grid is None else m_grid)
    r -= (r@q)@q.T
    # The time of a deep transit hangs on its edges. That of a shallow one is as uncertain as its depth: slow noise can move it anywhere.
    m = shape(x, sec.cad, o)[0] if m0 is None else m0
    clear = deep*math.sqrt(amplitude(y, m, q)[1])/(sec.white*sec.beta) > 5
    return tau, (r*r).sum(1)/(sec.white*(sec.beta_time if clear else max(sec.beta, sec.beta_time)))**2


def lowest(tr, o, deep, order=None, cut_=None, tau0=None, m_coarse=None, m0=None):
    """The lowest place of the whole curve in steps of about a minute, then the same again in small steps over the range that is left: with minute steps a range of one minute is no measurement."""
    if cut_ is None and tau0 is None and m_coarse is None and m0 is None:
        tau, c = scan(tr, o, deep, order)
    else:
        tau, c = scan(tr, o, deep, order, tau=tau0, cut_=cut_, m_grid=m_coarse, m0=m0)
    at, low, high, parts, edge = valley(tau, c)
    if not edge:
        step = tau[1]-tau[0]
        fine = np.linspace(low-1.5*step, high+1.5*step, 801)
        if cut_ is None and m0 is None:
            at, low, high, parts, _ = valley(*scan(tr, o, deep, order, fine))
        else:
            at, low, high, parts, _ = valley(*scan(tr, o, deep, order, fine, cut_=cut_, m0=m0))
    return (tau, c), (at, low, high, parts, edge)


def alone(tr, o, deep):
    """One transit by itself: its depth at the expected time, and its own time from the lowest place of the whole chi-square curve."""
    sec, days = tr["sector"], o["hours"]/24
    a, b = np.searchsorted(sec.t, (tr["expected"]-WIDE*days, tr["expected"]+WIDE*days))
    i = np.arange(a, b)
    x = sec.t[i]-tr["expected"]
    y = sec.y[i]/np.median(sec.y[i])
    q_full = np.linalg.qr(np.vander(x/(WIDE*days), max(sec.order, 3)+1, increasing=True))[0]
    q = q_full[:, :sec.order+1]
    m0 = shape(x, sec.cad, o)[0]
    v, w = amplitude(y, m0, q)
    tr.update(depth=v, depth_err=sec.white*sec.beta/math.sqrt(w), weight=w)
    raw = beside(sec, i, x, m0, q)
    tr["raw"] = raw if np.isfinite(raw) else None
    tau0 = np.linspace(-SCAN*days, SCAN*days, 2*max(150, math.ceil(SCAN*days*1440))+1)
    m_coarse = shape(x-tau0[:, None], sec.cad, o)
    tr["curve"], (at, low, high, parts, edge) = lowest(tr, o, deep, cut_=(i, x, q, y), tau0=tau0, m_coarse=m_coarse, m0=m0)
    tr.update(late=at, late_low=low, late_high=high, parts=parts, timed=not edge)
    tr["late_other"] = [lowest(tr, o, deep, q_ord, cut_=(i, x, q_full[:, :q_ord+1], y), tau0=tau0, m_coarse=m_coarse, m0=m0)[1][0] for q_ord in (2, 3) if q_ord != sec.order]
    return tr


def usable(rows, o):
    """Screen single depths within each telescope. Timing alone is no veto.

    The leave-one-out test uses the same family error as verdict.astray.
    Require agreement against the median too so that one wild observation
    cannot condemn its peers. A poor local fit is additional evidence of
    structure in the window, even after fitting a free transit depth.
    """
    from verdict import RARE
    for telescope in {t["sector"].telescope for t in rows}:
        group = [t for t in rows if t["sector"].telescope == telescope and t["state"] == "kept"]
        if len(group) < 3:
            continue
        depths = np.array([t["depth"] for t in group])
        weights = np.array([t["depth_err"]**-2 for t in group])
        total, weighted = weights.sum(), weights @ depths
        for t, d, w in zip(group, depths, weights):
            if total <= w:
                continue
            peer = (weighted-w*d)/(total-w)
            err = math.sqrt(1/w + 1/(total-w))
            if len(group)*math.erfc(abs(d-peer)/err/math.sqrt(2)) >= RARE:
                continue
            if len(group)*math.erfc(abs(d-np.median(depths))/err/math.sqrt(2)) >= RARE:
                continue
            sec = t["sector"]
            _, x, q, y = window(t, o)
            dof = len(x)-q.shape[1]-1
            if dof <= 0:
                continue
            # Keep a displaced dip for the timing analysis only when its
            # shifted template actually explains this same window.
            if t.get("timed") and not t["late_low"] <= 0 <= t["late_high"]:
                shifted = shape(x-t["late"], sec.cad, o)[0]
                own, weight = amplitude(y, shifted, q)
                error = sec.white*sec.beta/math.sqrt(weight) if weight > 0 else math.inf
                rem = y+own*shifted
                rem -= q@(q.T@rem)
                if (own > 5*error and abs(own-peer) <= 3*math.hypot(error, (total-w)**-.5)
                        and chi2_law.sf(rem@rem/sec.white**2, dof) >= RARE):
                    continue
            template = shape(x, sec.cad, o)[0]
            fit = y+d*template
            residual = fit-q@(q.T@fit)
            # beta inflates the uncertainty of a *depth*. Here test for
            # departures from white cadence noise, including red structure.
            sigma = sec.white
            lack = chi2_law.sf(residual@residual/sigma**2, dof)
            # Check for coherent excursions too. Project each partial sum
            # off exactly the same nuisance columns as the fit.
            free = template-q@(q.T@template)
            design = np.column_stack((q, free/np.linalg.norm(free)))
            var = np.arange(1, len(x))-(design.cumsum(axis=0)[:-1]**2).sum(axis=1)
            valid = var > 0
            z = np.max(abs(residual.cumsum()[:-1][valid])/np.sqrt(var[valid])/sigma, initial=0.)
            structure = 2*min(lack, len(var)*math.erfc(z/math.sqrt(2)))
            missing = peer >= 4*t["depth_err"] and d < peer/2 and peer-d > 3*t["depth_err"]
            if structure < RARE:
                state_ = "spoiled"
            elif missing:
                state_ = "missing"
            else:
                continue
            t.update(state=state_, peer_depth_ppm=float(1e6*peer), structure_p=float(min(1., structure)))
    return [t for t in rows if t["state"] == "kept"]


def where_a_dip_is_missing(all_, o, deep):
    """Is there a dip wherever one should be? Every transit that the data cover counts, also one that has no time of its own and so takes no part in the fit. Neighbouring transits are put
    together, sector by sector, until a dip of the usual depth would be seen at four times its error. A part is without one if it lies three errors below and under half the depth.
    TOI-133.01: with the beat that suits the last years, the dips of 2018 come 3.6 hours later, and the places where they should be are empty."""
    parts, now, days = [], [], o["hours"]/24
    rows = []
    for t in sorted(all_, key=lambda t: t["expected"]):
        if t.get("state") == "spoiled":
            continue
        if state(t["sector"], t["expected"], days)[0] == "kept" and (not o.get("own") or t["n"] in o["own"]):    # beside an even beat nobody knows when the others came
            i, x, q, y = window(t, o)
            v, w = amplitude(y, shape(x, t["sector"].cad, o)[0], q)
            if w > 0:
                rows.append((t["sector"].name, v, t["sector"].white*t["sector"].beta/math.sqrt(w)))
    for k, (name, v, e) in enumerate(rows):
        now.append((name, v, e))
        weight = sum(1/x[2]**2 for x in now)
        last = k == len(rows)-1 or rows[k+1][0] != name
        if last and deep*math.sqrt(weight) >= 4:
            parts.append((list(dict.fromkeys(x[0] for x in now)), sum(x[1]/x[2]**2 for x in now)/weight, weight**-.5, len(now)))
            now = []
    return [dict(sectors=a, depth_ppm=1e6*v, err_ppm=1e6*e, transits=n, missing=bool(v < deep/2 and deep-v > 3*e)) for a, v, e, n in parts]


def settled_words(x):
    h = x.get("honest") or {}
    return f"every other explanation of these dips together has a chance of {h.get('by_the_equation', x['chance_of_error']):.1g}"+("" if not h else f". With what an equation cannot weigh, learned from planted planets, the chance that the period is wrong is {x['chance_of_error']:.2g}"+
        {None: "", True: ". A second program, which was told nothing, settles the same period", False: ". A second program, which was told nothing, does not settle it, and that counts against it"}[h.get("second_opinion")])


def reach(R, x):
    """The light may leave two periods that are the same planet: they have the same dips where it was seen, and part before it was seen again (explain.one_clock). Both count for the period that is told, so its error has to reach both."""
    v, some = R.values.get("period"), [x["period"], *(o["period"] for o in x.get("same_clock") or ())]
    if len(some) > 1 and v and v["err_plus"] is not None:
        v.update(err_minus=max(v["err_minus"], v["value"]-min(some)), err_plus=max(v["err_plus"], max(some)-v["value"]), how="joint fit; the error reaches every period of these dips")
        R.check("one period within its error", "DIFFERS", None, some, f"the same dips have {' or '.join(f'{p:.6g}' for p in some)} days: they are one where the planet was seen, and part before it was seen again. They count as one period, and its error reaches all of them")


def tell_clock(R, x, clock=True):
    """What tools/explain found out about the period, against the lists. clock: it gives one. Else the measurement begins with that of the list."""
    first = (x.get("listed") or [[x["period"], x["epoch"], x["hours"]]])[0]
    days = [d for d in (x["first"], x["last"]) if d]
    off = max((24*abs((d-first[1]+first[0]/2) % first[0]-first[0]/2) for d in days), default=0.)
    alike = lambda p: abs(first[0]/p-1) < .01
    if not clock:
        pass
    elif x["end"] == "one dip":    # its period is only a number that is longer than the light
        R.check("the listed period", "OK" if off < x["hours"]/2 else "DIFFERS", first[0], None, f"only one dip was seen, {'at a time of the list' if off < x['hours']/2 else f'{off:.1f} hours beside the times of the list'}. It cannot tell a period")
    elif x["end"] == "open" and not alike(x["period"]) and (its := next((o for o in x["others"] if alike(o["period"])), None)):
        R.check("the listed period", "OK", first[0], x["period"], f"the light leaves the period open. The listed one is among those that fit, with a chance of {its['chance']:.2g}; the likeliest is {x['period']:.6f} days with {x['chance']:.2g}")
    else:
        same = off < x["hours"]/2 and alike(x["period"])
        part = x.get("beside_the_list")
        R.check("the listed period", "OK" if same else "DIFFERS", first[0], x["period"], "the light has the same period and the same day" if same else
                f"the list has {first[0]:.6f} days, and that is {part['orbits']} orbits of {x['period']:.6f} days. {'At one more time' if part['new']['places'] == 1 else f'At {part['new']['places']} more times'}, where the list wants no dip, the star was watched, and there the dip is {part['new']['depth_ppm']:.0f} +- {part['new']['err_ppm']:.0f} parts per million deep, against {part['at_the_listed_times']['depth_ppm']:.0f} +- {part['at_the_listed_times']['err_ppm']:.0f} at the listed times. All dips together have {x['sigma']:.1f} sigma" if part and part["new"]["places"] and not (part.get("empty") or {}).get("places") else
                f"the list has {first[0]:.6f} days, {part['ratio']} of the {x['period']:.6f} days of the light. {'At one time' if part['empty']['places'] == 1 else f'At {part['empty']['places']} times'} where only the list wants a dip the star was watched, and the light has {part['empty']['depth_ppm']:.0f} +- {part['empty']['err_ppm']:.0f} parts per million there"+(f", against {part['at_the_listed_times']['depth_ppm']:.0f} +- {part['at_the_listed_times']['err_ppm']:.0f} at the times that both have" if part['at_the_listed_times']['places'] else "")+(f" and {part['new']['depth_ppm']:.0f} +- {part['new']['err_ppm']:.0f} where only the light has a dip" if part['new']['places'] else "")+f". All dips together have {x['sigma']:.1f} sigma" if part else
                f"the list has {first[0]:.6f} days. The {x['dips']} dips that are there come every {x['period']:.6f} days, with {x['sigma']:.1f} sigma together"+("" if x["end"] == "settled" else f" and a chance of {x['chance']:.2g}")+f". With the listed one a dip would come up to {off:.1f} hours beside")
    more, once = x["others"], max((p for _, p in x["came_once"]), default=0.)
    R.check("no other period fits", "OK" if x["end"] == "settled" else "DIFFERS", None, [o["period"] for o in more] or None,
            settled_words(x) if x["end"] == "settled" else "only one transit was seen" if x["end"] == "one dip" else
            f"the light does not settle it. {x['period']:.5g} days has a chance of {x['chance']:.2g}"+(f". Other periods for the same dips: {', '.join(f'{o["period"]:.5g} days ({o["chance"]:.2g})' for o in more[:6])}"+(f" and {len(more)-6} more" if len(more) > 6 else "") if more else ". No other period is named")+
            ("" if not once else f". {'Or' if clock else 'Most likely'} they came once, each by itself ({once:.2g})"+("" if clock else ". So the light names no period, and that of the list stays")))
    R.tables["explained"] = x


def still_that(R, x, o, s=None):
    """Does the fit end at the clock that explains the light? If not, one of the two is wrong, and nobody may choose the more pleasant one. s: the samples of the fit. What it does not know itself it cannot
    contradict: the clock of EPIC 201923289.01 comes from 80 days of K2, and seven years later, in the light of TESS that does not show the dip, it is unsure by 4 hours. 3 hours beside are no contradiction there."""
    days = [d for d in (x["first"], x["last"]) if d]

    def beside(d):
        """(by how many hours the fit misses this day, how many it does not know itself there: 3 sigma, from the middle 68 per cent of its samples, so that a stray tail of a chain hides nothing)"""
        n = round((d-o["epoch"])/o["period"])
        low, high = np.percentile(np.asarray(s["epoch"])+n*np.asarray(s["period"]), (15.865, 84.135)) if s is not None else (0., 0.)
        return 24*abs(d-o["epoch"]-n*o["period"]), 3*24*float(high-low)/2
    off, unsure_ = [max(a-b, 0.) for a, b in map(beside, days)] or [0.], max((b for _, b in map(beside, days)), default=0.)
    one = [x["period"], *(p["period"] for p in x.get("same_clock") or ())]
    off = 0. if o.get("own") else min(off) if len(one) > 1 and min(one) <= o["period"] <= max(one) else max(off)    # between two periods that count as one, a fit is with both where the planet was seen, and with neither years later
    bad = [f"in {a['sector']} there are {a['depth_ppm']:.0f} +- {a['err_ppm']:.0f} ppm, and {x['depth_ppm']:.0f} should be there" for a in x["against"]] if not o.get("own") else []
    if x["end"] == "not explained" and not x["against"]:    # decide.star: two planets do not share an orbit, and a pair of stars has two eclipses
        bad = ["more than two signals of this star have the same period, and no planet explains that"]
    R.check("the answer explains all the light", "DIFFERS" if off > o["hours"]/2 or bad else "OK", None, None, f"the fit ends {off:.1f} hours beside the dips from which it began" if off > o["hours"]/2 else
            "; ".join(bad) if bad else "period and day are those that explain the light of the whole star best"+(", and each transit has a time of its own" if o.get("own") else f", as far as the fit knows: between these dips it is unsure by up to {unsure_/3:.1f} hours" if unsure_ > 1.5*o["hours"] else ""))


def tell_missing(R, all_, o, deep):
    parts = where_a_dip_is_missing(all_, o, deep)
    gone = [p for p in parts if p["missing"]]
    R.tables["dips_where_they_should_be"] = parts
    R.add("parts_tested", len(parts), None, None, "", "groups of transits that would show the usual dip at 4 sigma")
    R.add("parts_without_a_dip", len(gone), None, None, "", "groups 3 sigma below the usual depth and under half of it")
    R.check("a dip wherever one should be", "NOT DONE" if len(parts) < 2 else "DIFFERS" if gone else "OK", None, None, "the dips are too weak to look at them in parts" if len(parts) < 2 else
            f"{len(gone)} of {len(parts)} parts have none: "+", ".join(f"{' and '.join(p['sectors'])} ({p['depth_ppm']:.0f} +- {p['err_ppm']:.0f} ppm, and {1e6*deep:.0f} should be there)" for p in gone[:2])+(f" and {len(gone)-2} more" if len(gone) > 2 else "") if gone else f"in all {len(parts)} parts")


def other_periods(sectors, seen, o, deep, beside=0.):
    """Two transits, or three, fix a period only if the data exclude every other one. The periods, as parts of the time from the first to the last, at which nothing speaks against a transit; None with fewer or more.
    A period is out if the data cover a time at which it asks for a dip, and there is none. `beside`: by how many days another planet of the star comes beside its beat. This one may do so too, so its dip is looked
    for that far to both sides, and where a part of that stretch is not covered, as at the end of a sector, nobody can say that it is not there. TOI-4185.02: planet 01 runs up to 111 minutes off, and 33.16 days, twice
    its period, had been thrown out for a dip that came 1.9 hours late, cut off by the end of sector 90."""
    seen = sorted(seen)
    if len(seen) not in (2, 3):
        return None
    days, left = o["hours"]/24, []
    a, b, slack = seen[0], seen[-1], max(beside, days/4)    # the one in the middle has to be on the beat too, as well as its time is known
    aside = np.linspace(-beside, beside, 2*math.ceil(4*beside/days)+1) if beside else (0.,)
    for part in range(1, int((b-a)/max(1., 4*days))+1):
        p, out = (b-a)/part, False
        if any(abs(c-a-round((c-a)/p)*p) > slack for c in seen[1:-1]):
            continue
        for s in sectors:
            for i in range(math.ceil((s.t[0]-a)/p), math.floor((s.t[-1]-a)/p)+1):
                c = a+i*p
                if min(abs(c-x) for x in seen) < days+beside or any(state(s, c+q, days)[0] != "kept" for q in aside):
                    continue
                for q in aside:
                    _, x, basis, y = window(dict(sector=s, expected=c+q), o)
                    v, w = amplitude(y, shape(x, s.cad, o)[0], basis)
                    if not (v < .5*deep and deep-v > 3*s.white*s.beta/math.sqrt(w)):
                        break
                else:
                    out = True
                    break
            if out:
                break
        if not out:
            left.append(p)
    return left


def shares(periods):
    """How much each of the left periods counts, all together 1: as the power -8/3 of the period, for a long one is rarely seen twice and rarely crosses the star (Kipping 2018)."""
    w = [p**(-8/3) for p in periods]
    return [x/sum(w) for x in w]


def tell_periods(R, everyone, sectors, o, deep, beside):
    """How many periods fit the two or three transits that were seen. While there are several, the likeliest is given with that number, and never one of them with a small error as if it were settled."""
    seen = {t["n"]: t["expected"]+(t["late"] if t["timed"] else 0.) for t in everyone}
    left = other_periods(sectors, seen.values(), o, deep, beside)
    if not left:
        return None
    R.tables["periods"] = [dict(period_d=p, share=q) for p, q in sorted(zip(left, shares(left)))]
    R.add("periods_left", len(left), None, None, "", "periods that fit all transits and against which no data speak")
    R.add("period_shortest", min(left), None, None, "d", "the shortest of these, which is the likeliest (Kipping 2018)"), R.add("period_longest", max(left), None, None, "d", "the longest of these")
    if len(left) > 1:
        top = R.tables["periods"][:3]
        R.check("the transits fix the period", "DIFFERS", None, len(left), f"{len(seen)} transits were seen, and {len(left)} periods fit them: "+", ".join(f"{x['period_d']:.3f} days with {100*x['share']:.0f} per cent of the chance" for x in top)+(f", and {len(left)-3} longer ones" if len(left) > 3 else "")
                +(f". Each dip was looked for up to {1440*beside:.0f} min early and late, because another planet of the star comes that far beside its beat" if beside else ""))
    return left


def valley(tau, c):
    """The lowest point, the whole span where chi-square is within 1 of it, of how many pieces that is, and whether it runs into the edge."""
    ok = c < c.min()+1
    k = np.flatnonzero(ok)
    return tau[c.argmin()], tau[k[0]], tau[k[-1]], int((np.diff(k) > 1).sum())+1, bool(ok[0] or ok[-1])


# ---------------------------------------------------------------- all transits together

def start(kept, o):
    """Period and epoch of the lowest chi-square of all transits together, on a grid that moves the first and the last one."""
    n = np.array([t["n"] for t in kept])
    days = o["hours"]/24
    move = np.linspace(-days, days, 81)
    if n.max() == n.min():
        total = sum(np.interp(move, *t["curve"]) for t in kept)
        return move[total.argmin()], 0.
    share_ = (n-n.min())/(n.max()-n.min())
    total = sum(np.interp(move[:, None]*(1-f)+move*f, *t["curve"]) for f, t in zip(share_, kept))
    near = np.where((np.abs(move[:, None]) < .3*days) & (np.abs(move) < .3*days), total, np.inf)
    i, j = np.unravel_index((near if near.min() < total.min()+9 else total).argmin(), total.shape)    # far away only for a good reason
    slope = (move[j]-move[i])/(n.max()-n.min())
    return move[i]-slope*n.min(), slope


MANY, PILES = 80, 60    # so many transits the joint fit takes one by one. Of more it makes so many piles. TOI-714.01 (121 transits) and TOI-859.01 (176) gave the same radius within a tenth of its error, six times faster


def stacked(kept, o, most=None):
    """The data around each transit without its trend. Of a planet that goes round in hours there are thousands, and their cadences would make the fit take an hour. Then neighbours
    in the same sector are laid on top of each other first, cadence on cadence: within a few days no error of the period can smear them."""
    group, whole = 1 if len(kept) <= (most or MANY) else math.ceil(len(kept)/min(PILES, most or MANY)), []
    for t in kept:
        _, dx, basis, f = window(t, o)
        if group == 1:
            yield t, 1, dx, basis, f
        else:
            whole.append((t, dx, basis, f-basis@(basis.T@f)))
    full = np.median([len(w[1]) for w in whole]) if whole else 0
    whole.sort(key=lambda w: (w[0]["sector"].name, len(w[1]) < .9*full, w[0]["n"]))
    while whole:
        t, dx, basis, f = whole[0]
        size = 1
        while size < group and size < len(whole) and len(dx) >= .9*full and whole[size][0]["sector"] is t["sector"] and len(whole[size][1]) >= .9*full:
            size += 1
        some, whole = whole[:size], whole[size:]
        if size == 1:
            yield t, 1, dx, basis, f
            continue
        x, y = np.concatenate([w[1] for w in some]), np.concatenate([w[3] for w in some])
        at = np.floor((x-x.min())/t["sector"].cad).astype(int)
        n = np.bincount(at)
        good = n >= .6*size
        x, y = (np.bincount(at, v)[good]/n[good] for v in (x, y))
        basis = np.linalg.qr(np.vander(x/np.abs(x).max(), basis.shape[1]))[0]
        yield dict(t, n=float(np.mean([w[0]["n"] for w in some]))), float(np.mean(n[good])), x, basis, y


class Joint:
    """The likelihood of all transits. The polynomials are taken out exactly, once and for all, so only cadences near the transits count."""
    def __init__(self, kept, o, host, free, tel=None):
        # Another telescope sees another colour and another share of foreign light. It helps with the times only: its depth is free.
        self.o, self.free, self.days = o, free, o["hours"]/24
        self.mid = int(round(np.average([t["n"] for t in kept], weights=[t["weight"]/(t["sector"].white*t["sector"].beta)**2 for t in kept])))
        x, n, e, y, w, q, row, sign = [], [], [], [], [], [], [], []
        widest = max(t["sector"].order for t in kept)+1
        piles = list(stacked(kept, o))
        for t, count, dx, basis, f in piles:
            sec = t["sector"]
            s = sec.white*sec.beta_time/math.sqrt(count)
            f = (f-basis@(basis.T@f))/s
            # The noise is larger along the shape of the transit itself, by which a depth is measured, than across it, by which a time is.
            u = shape(dx, sec.cad, o)[0]
            u -= basis@(basis.T@u)
            u /= math.sqrt(u@u)
            less = 1-(sec.beta_time/sec.beta)**2
            f = f-less*(u@f)*u
            z = np.abs(dx) < ZONE*self.days+sec.cad
            columns = np.column_stack([f[z]/s, np.full(z.sum(), 1/s**2), np.pad(basis[z], ((0, 0), (0, widest-basis.shape[1])))/s, math.sqrt(abs(less))*u[z]/s])
            row.append(len(columns))
            # A mean over one cadence of points that are means over one cadence themselves is as wide as this.
            x.append(dx[z]), n.append(np.full(row[-1], float(t["n"]-self.mid))), e.append(np.full(row[-1], sec.cad*(1 if count == 1 else math.sqrt(2)))), y.append(columns[:, 0]), w.append(columns[:, 1]), q.append(columns[:, 2:])
            sign.append(np.full(row[-1], math.copysign(1, less)))
        self.loose = [np.array([p[0]["sector"].telescope == other for p in piles]) for other in sorted({t["sector"].telescope for t in kept}-{tel})] if tel else []
        self.main = ~np.any(self.loose, axis=0) if self.loose else None
        self.x, self.n, self.e, self.y, self.w, self.q = (np.ascontiguousarray(v, np.float64) for v in map(np.concatenate, (x, n, e, y, w, q)))
        self.first = np.r_[0, np.cumsum(row)[:-1]]
        self.sign = np.ascontiguousarray(np.concatenate(sign)[self.first], np.float64)
        self._first_end = np.ascontiguousarray(np.r_[self.first, len(self.x)], np.int64)
        self._main_u8 = np.ascontiguousarray(self.main, np.uint8) if self.loose else None
        self._loose_u8 = np.ascontiguousarray(np.vstack(self.loose), np.uint8) if self.loose else None
        self._ptrs = None
        self.reach = max(abs(t["n"]-self.mid) for t in kept)
        self.host = host
        self.names = ["shift", "stretch", "k", "b"]+(["log_days"] if free else ["mass", "radius"])+["u1", "u2"]
        self.edge = o.get("edge_known") or (o["u1"], o["u2"])    # what was known before any fit. A second fit that began from the result of the first would count the same data twice
        self.dark = .2 if "guess" in o.get("dark", "") else .1

    def __getstate__(self):
        state = self.__dict__.copy()
        state["_ptrs"] = None
        return state

    @staticmethod
    def rim(p):
        """How much larger a planet must be for the same depth where the star is dimmer, at the distance b from its middle. The walkers carry
        k without this factor: else k and b form a bent valley with a long narrow end, in which they hardly move."""
        far = 1-np.sqrt(np.clip(1-p[:, 3]**2, .01, 1))
        return np.sqrt((1-p[:, -2]/3-p[:, -1]/6)/np.clip(1-p[:, -2]*far-p[:, -1]*far**2, .05, None))

    def orbit(self, p):
        """Period, k, b, a/R*, limb darkening of each walker."""
        P, k, b = self.o["period"]+p[:, 1], p[:, 2]*self.rim(p), p[:, 3]
        a = scale(P, np.exp(p[:, 4]), k, b) if self.free else np.cbrt(G*np.abs(p[:, 4])*MSUN*(P*DAY)**2/(4*np.pi**2))/(np.abs(p[:, 5])*RSUN)
        return P, k, b, a, p[:, -2], p[:, -1]

    def __call__(self, p):
        """Logarithm of the probability of each walker."""
        P, k, b, a, u1, u2 = self.orbit(p)
        good = (k > 0) & (k < .5) & (b >= 0) & (b < 1+k) & (u1 >= 0) & (u1+u2 <= 1) & (u1+2*u2 >= 0) & (a > 1.02+k)
        # Without the star, orbits that only graze it fit with a planet of any size. They would make a tail without an end.
        good &= b < 1 if self.free else (p[:, 4] > 0) & (p[:, 5] > 0)
        good &= np.abs(p[:, 0])+self.reach*np.abs(p[:, 1])+lasts(P, k, b, np.maximum(a, 1.5))/2 < ZONE*self.days
        out = np.full(len(p), -np.inf)
        if not good.any():
            return out
        q = p[good]
        if _K is not None:
            ptrs = self._ptrs
            if ptrs is None:
                ptrs = self._ptrs = (len(self.x), len(self.first), self.q.shape[1],
                                     self.x.ctypes.data, self.n.ctypes.data, self.e.ctypes.data,
                                     self.y.ctypes.data, self.w.ctypes.data, self.q.ctypes.data,
                                     self._first_end.ctypes.data, self.sign.ctypes.data, len(self.loose),
                                     self._main_u8.ctypes.data if self.loose else 0,
                                     self._loose_u8.ctypes.data if self.loose else 0)
            sh = np.ascontiguousarray(q[:, 0], np.float64)
            st = np.ascontiguousarray(q[:, 1], np.float64)
            Pg, kg, bg, ag, u1g, u2g = (np.ascontiguousarray(v[good], np.float64) for v in (P, k, b, a, u1, u2))
            c = np.empty(len(q), np.float64)
            _K.joint_eval_c(len(q), ptrs[0], ptrs[1], ptrs[2],
                            ptrs[3], ptrs[4], ptrs[5], ptrs[6], ptrs[7], ptrs[8],
                            ptrs[9], ptrs[10], sh.ctypes.data, st.ctypes.data,
                            Pg.ctypes.data, kg.ctypes.data, bg.ctypes.data, ag.ctypes.data, u1g.ctypes.data, u2g.ctypes.data,
                            160, ptrs[11], ptrs[12], ptrs[13], c.ctypes.data)
        else:
            m = dip(self.x-q[:, :1]-self.n*q[:, 1:2], self.e, *(v[good] for v in (P, k, b, a, u1, u2)))
            if not self.loose:
                c = 2*m@self.y+(m*m)@self.w
                for j in range(self.q.shape[1]):
                    c -= (np.add.reduceat(m*self.q[:, j], self.first, axis=1)**2*(self.sign if j == self.q.shape[1]-1 else 1)).sum(1)
            else:
                each = lambda v: np.add.reduceat(v, self.first, axis=1)
                line, square = each(m*self.y), each(m*m*self.w)-sum(each(m*self.q[:, j])**2*(self.sign if j == self.q.shape[1]-1 else 1) for j in range(self.q.shape[1]))
                c = (2*line+square)[:, self.main].sum(1)
                for one in self.loose:    # with the best depth of that telescope, which may not be negative
                    a, b = line[:, one].sum(1), square[:, one].sum(1)
                    c -= np.where((a < 0) & (b > 0), a*a/np.where(b > 0, b, 1), 0)
        prior = ((q[:, -2]-self.edge[0])/self.dark)**2+((q[:, -1]-self.edge[1])/self.dark)**2
        if not self.free:
            prior += ((q[:, 4]-self.host["mass"][0])/self.host["mass"][1])**2+((q[:, 5]-self.host["radius"][0])/self.host["radius"][1])**2
        out[good] = np.log(self.rim(q))-.5*(c+prior)    # with this factor all k are equally likely before the measurement
        return out

    def begin(self, rng, count, where, widest=.8):
        """Walkers spread widely around the best place of the grid."""
        o, days = self.o, self.days
        columns = [where[0]+self.mid*where[1]+rng.normal(0, days/40, count), where[1]+rng.normal(0, days/40, count)/max(self.reach, 1), o["k"]*np.abs(1+.15*rng.normal(size=count)), np.abs(rng.uniform(0, widest, count))]
        columns += [np.log(days)+rng.normal(0, .08, count)] if self.free else [self.host[w][0]+self.host[w][1]*rng.normal(size=count) for w in ("mass", "radius")]
        p = np.column_stack(columns+[np.clip(min(max(u, .05), .4)+.5*self.dark*rng.normal(size=count), .01, .5) for u in self.edge])    # walkers that all begin at the same value could never leave it
        p[:, 2] /= self.rim(p)
        return p


def walk(task):
    """One group of walkers. Each half is moved with the help of the other one: mostly along the difference of two of its walkers (ter Braak
    2006), which follows a bent and narrow valley, else by a stretch (Goodman & Weare 2010). A group goes on from where it stood, if that is given."""
    model, where, seed, steps, burn, count, *p = task
    p = p[0] if p else None
    rng = np.random.default_rng(seed)
    if p is None:
        p = np.empty((0, len(model.names)))
        for turn in range(200):
            more = model.begin(rng, 4*count, where, .8 if turn < 50 else 1.1)    # a short dip of a wide star may only touch its rim
            p = np.concatenate([p, more[np.isfinite(model(more))]])[:count]
            if len(p) == count:
                break
        need(len(p) == count, "no walker finds a possible place to begin")
        if model.reach == 0:
            p[:, 1] = where[1]
    value, half, dim = model(p), count//2, len(model.names)-(model.reach == 0)
    out, moved = np.empty((steps, count, p.shape[1])), 0
    for step in range(-burn, steps):
        if burn and step in (-burn//2, -burn//4, 0):
            # A walker that sits in a side valley where next to nothing of the probability is may never come out. Before the counting begins it is set beside another one.
            lost_ = np.flatnonzero(value < value.max()-chi2_law.isf(1e-5, dim)/2)
            fine = np.setdiff1d(np.arange(count), lost_)
            if len(lost_) and len(fine) > dim:
                one, two = rng.choice(fine, len(lost_)), rng.choice(fine, len(lost_))
                new = p[one]+.1*(p[two]-p[one])
                v = model(new)
                bad = ~np.isfinite(v)
                p[lost_], value[lost_] = np.where(bad[:, None], p[one], new), np.where(bad, value[one], v)
        for a, b in ((slice(0, half), slice(half, None)), (slice(half, None), slice(0, half))):
            kind, other, one = rng.random(), p[b], rng.integers(half, size=half)
            if kind < .3:
                z = (1+rng.random(half))**2/2
                new, gain = other[one]+z[:, None]*(p[a]-other[one]), (dim-1)*np.log(z)
            else:
                far = 2.38/math.sqrt(2*dim)*rng.uniform(.5, 1.1, half) if kind < .95 else np.ones(half)    # a whole difference leads from one valley to the next
                new, gain = p[a]+(far*rng.normal(1, 1e-3, half))[:, None]*(other[one]-other[(one+rng.integers(1, half, half)) % half]), 0.
            v = model(new)
            yes = np.log(rng.random(half)) < gain+v-value[a]
            p[a], value[a] = np.where(yes[:, None], new, p[a]), np.where(yes, v, value[a])
            moved += yes.sum()*(step >= 0)
        if step >= 0:
            out[step] = p
    return out, moved/(steps*count)


def split_rhat(chains):
    """Split R-hat of one parameter, of the ranks of its values, as Vehtari et al. (2021, section 4, with their limit of 1.01) ask for it: the larger one of the place of the middle and of the width. Each group of walkers is one chain (steps, walkers), cut into halves.
    Until 28 December 2026 it was that of the values themselves, which a long thin tail rules alone: a planet of 2.5 Earth radii that crosses near the edge of its star (EPIC 211762841.01) may also be a large body that only grazes it, in 4 of 100 samples."""
    parts = [h.ravel() for c in chains for h in np.array_split(c, 2)]
    n, all_ = min(map(len, parts)), np.concatenate(parts)
    cut = np.cumsum([len(h) for h in parts])[:-1]

    def of(x):
        z = ndtri((rankdata(x)-.375)/(len(x)+.25))
        some = np.split(z, cut)
        return float(np.sqrt((n-1)/n+np.var([h.mean() for h in some], ddof=1)/max(np.mean([h.var(ddof=1) for h in some]), 1e-300)))
    return max(of(all_), of(np.abs(all_-np.median(all_))))


def effective(chains):
    """Number of independent samples of one parameter: steps times walkers over the autocorrelation time, summed over the groups."""
    total = 0.
    for c in chains:
        n = len(c)
        f = np.fft.rfft(c-c.mean(), 2*n, axis=0)
        acf = np.fft.irfft((f*f.conj()).real.mean(1))[:n]
        if acf[0] <= 0:
            return 0.
        tau = 2*np.cumsum(acf/acf[0])-1
        long = np.flatnonzero(np.arange(n) >= 5*tau)
        total += c.size/max(tau[long[0] if len(long) else -1], 1)
    return total


def settled_fit(rhat, size, beside):
    """Do the groups of walkers agree? The fit without the star's density stands beside the main one and only says which densities the transit allows. A long valley of depth against time makes it slow, and for a range that wide 150 independent samples are enough."""
    return rhat < 1.02 and size > 150 if beside else rhat < 1.01 and size > 1000


LOUD = 3.    # as in verdict.py, which this program does without so that a copy of it runs alone


def calm(kept):
    """The transits of light curves whose noise is not many times what single measurements promise. The formal error knows nothing of such noise: one drifting sector with a factor of 14.7 cost TOI-5727.02 its fit, as 6.4 stood there instead of 11.9."""
    return [t for t in kept if (getattr(t["sector"], "beta", None) or 1.) <= LOUD] or kept


def too_weak(sure, kept, hours):
    """Too weak for a planet by the rules (verdict.strength): below 7 times the formal error. Then its shape is not fitted either. The second number is the depth over its formal error."""
    kept = calm(kept)
    w = np.array([t["seen"]*hours/24/t["sector"].cad/t["sector"].white**2 for t in kept])
    plain = float((w*[t["depth"] for t in kept]).sum()/math.sqrt(w.sum()))
    return max(plain, 0.) < 7, plain


LENGTHS = (.35, .42, .5, .6, .72, .86, 1.04, 1.25)    # of a transit through the middle of the star. Shorter than .35 it would be only at the outermost edge, b > .94. Longer than 1 on a stretched orbit, or if the star is larger
CLEARLY = 16.    # by so much the square of the significance, which is a chi-square, has to rise


def less(sure, looks):
    """A significance that was the best of several looks, brought down to what one look would have to show for the same chance. The chance is at most so many times larger, which costs 2 ln(looks) of chi-square.
    The lengths overlap, so this is more than it has to be."""
    return math.copysign(math.sqrt(max(sure*sure-2*math.log(looks), 0.)), sure)


def through_the_middle(o, host):
    """Hours that a transit through the middle of this star would last on a circular orbit. Without the star, the listed length."""
    m, r = host.get("mass"), host.get("radius")
    if not (m and r and m[0] > 0 and r[0] > 0):
        return o["hours"]
    return 24*float(lasts(o["period"], o["k"], 0., np.cbrt(G*m[0]*MSUN*(o["period"]*DAY)**2/(4*np.pi**2))/(r[0]*RSUN)))


def other_lengths(sectors, o, host, pool):
    """The dip once more as if it were shorter or longer, with the noise of each length measured anew: [length in hours, transits, depth, error, significance], and which one of them is clearly better, or None.

    A length that is a guess can hide a planet. TOI-6460.02 was looked for with the 6.2 hours of a central transit and had 4.1 sigma, too weak for a fit. It lasts about 2.5, and with 2.2 hours it has 7.5. So before a dip is
    called too weak a few fixed lengths are tried. Eight looks find by chance more than one, so the best of them pays for the eight, and even then it has to be better by 16 in chi-square. Of
    450 artificial light curves with no dip, or with one as long as listed, a wrong length was taken once. It also has to have as many transits as before: one that is better because a bad place dropped out proves nothing."""
    whole, slowest, rows = through_the_middle(o, host), max(s.cad for s in sectors), []
    def sure(sectors_, one):
        some = [dict(t, depth=v, depth_err=e) for t in transits(sectors_, one) if t["state"] == "kept" for v, e in [at_its_own_time(dict(t, late=0.), one)] if math.isfinite(e)]
        d, e = mean(some)[:2] if some else (0., math.inf)
        return dict(hours=one["hours"], transits=len(some), depth_ppm=1e6*d, err_ppm=1e6*e if some else None, sigma=d/e)
    now = sure(sectors, o)
    for q in LENGTHS:
        hours = q*whole
        if 2*slowest <= hours/24 < .3*o["period"]:
            one = dict(o, hours=hours, a=float(scale(o["period"], hours/24, o["k"], o["b"])))
            new = pool(quiet, [(copy.copy(s), one) for s in sectors])
            if {s.telescope for s in new if s.sites >= 12} == {s.telescope for s in new}:    # else there is no noise to hold this length against
                rows.append(sure(lend(new), one))
    good = [r for r in rows if r["transits"] >= now["transits"]]
    best = max(good, key=lambda r: r["sigma"], default=None)
    return now, rows, best if best and best["sigma"] > 0 and less(best["sigma"], len(rows))**2-max(now["sigma"], 0.)**2 > CLEARLY else None


def lend(sectors):
    """Where there are not twelve places without a transit the noise of a sector cannot be measured. It then has the largest factors of the others of the same telescope."""
    for one in {s.telescope for s in sectors}:
        known = [(s.beta, s.beta_time) for s in sectors if s.sites >= 12 and s.telescope == one]
        need(known, f"nowhere are there twelve places without a transit in the data of {one}, so the noise is unknown")
        for s in sectors:
            if s.sites < 12 and s.telescope == one:
                s.beta, s.beta_time = map(max, zip(*known))
    return sectors


def at_odds(fit, o, host):
    """Do the transit alone and the star ask for different densities on a circular orbit? Then a fit with both would move the star until it suits the transit, and the planet would get the size of a star that is not there.
    TOI-1694: a radius of 5.7 instead of 5.2 Earths."""
    low, high = np.percentile(samples(fit, o)["density"], [2.3, 97.7])
    m, r = host["mass"], host["radius"]
    rho = 1.41*m[0]/r[0]**3
    err = rho*math.hypot(m[1]/m[0], 3*r[1]/r[0])
    return rho-err > high or rho+err < low


def beside_the_star(s, host, seed=23):
    """The samples of a fit that knew nothing of the star, with the star as it was measured. Its size of the orbit is that of Kepler's law, not of the length of the transit."""
    if "mass" in s or not (host.get("mass") and host.get("radius") and host["mass"][1] and host["radius"][1]):
        return s
    rng = np.random.default_rng(seed)
    m, r = (np.abs(host[k][0]+host[k][1]*rng.normal(size=len(s["k"]))) for k in ("mass", "radius"))
    a = np.cbrt(G*m*MSUN*(s["period"]*DAY)**2/(4*np.pi**2))/(r*RSUN)
    return dict(s, mass=m, radius=r, a=a, inclination=np.degrees(np.arccos(np.clip(s["b"]/a, 0, 1))))


def together(kept, o, host, pool, say, steps=1000, groups=4, count=36, tel=None):
    """The joint fit, twice where the star is known: with the star's density, and without. The chains go on until the groups agree, each time
    for as long as before. The first quarter of what is there is then left out, for it still knows where the walkers began."""
    where = start(kept, o)
    kinds = [True]+([False] if host.get("mass") and host.get("radius") and host["mass"][1] and host["radius"][1] else [])
    models, done, out = {free: Joint(kept, o, host, free, tel) for free in kinds}, {free: [None]*groups for free in kinds}, {}
    if False in kinds:
        try:
            walk((models[False], where, 0, 1, 0, count))
        except ValueError:    # then the transit is measured without the star, and the rule about its length says how far the two are apart
            say("no orbit around this star makes a dip as short as this one, so the star is left out of the fit")
            kinds = [True]
    for turn in range(5):    # a fit that has not settled by then stands in a corner, mostly because star and transit contradict each other. The report says so, and no rule takes its size
        todo = [free for free in kinds if free not in out or not settled_fit(*out[free][2:], free and len(kinds) > 1)]
        tasks = [(free, n, (models[free], where, 1000*free+10*n+turn, steps*2**max(turn-1, 0), 0 if turn else steps//2, count, None if done[free][n] is None else done[free][n][-1].copy())) for free in todo for n in range(groups)]
        moves = {}
        for (free, n, _), (chain, moved) in zip(tasks, pool(walk, [t[2] for t in tasks])):
            done[free][n] = chain if done[free][n] is None else np.concatenate([done[free][n], chain])
            moves.setdefault(free, []).append(moved)
        for free in todo:
            m, chains = models[free], [c[len(c)//4*(turn > 0):] for c in done[free]]
            use = [j for j in range(len(m.names)) if not (m.reach == 0 and j == 1)]
            rhat, size = max(split_rhat([c[..., j] for c in chains]) for j in use), min(effective([c[..., j] for c in chains]) for j in use)
            say(f"joint fit {'with free density' if free else 'with the density of the star'}: {len(chains[0])} steps, largest split R-hat {rhat:.4f}, smallest effective sample {size:.0f}, {np.mean(moves[free]):.2f} of the moves taken")
            out[free] = m, np.concatenate([c.reshape(-1, c.shape[-1]) for c in chains]), rhat, size
        if len(kinds) > 1 and settled_fit(*out[True][2:], True) and at_odds(out[True], o, host):
            say("star and transit ask for different densities on a circle, so the star is left out of the fit and stays as it was measured")
            kinds = [True]
            out.pop(False)
            moves.pop(False, None)
        if all(settled_fit(*f[2:], free and len(kinds) > 1) for free, f in out.items()):
            break
        if not moves:
            continue
        if turn >= 2 and max(np.mean(m) for m in moves.values()) < .1:    # hardly a move is taken: star and transit contradict each other, and more steps do not change that
            say("the fit stands in a corner, because the star and the transit contradict each other: ended")
            break
    return out


def samples(fit, o, seed=7, count=40000):
    """The chain as named columns, with everything that follows from it."""
    m, chain, _, _ = fit
    p = chain[np.random.default_rng(seed).choice(len(chain), min(count, len(chain)), replace=False)]
    P, k, b, a, u1, u2 = m.orbit(p)
    s = dict(period=P, epoch=o["epoch"]+p[:, 0]-m.mid*p[:, 1], k=k, b=b, a=a, u1=u1, u2=u2, hours=24*lasts(P, k, b, a), depth=1e6*lost(b, k, u1, u2))
    s["density"] = 3*np.pi/(G*(P*DAY)**2)*a**3/1000
    s["inclination"] = np.degrees(np.arccos(np.clip(b/a, 0, 1)))
    if not m.free:
        s["mass"], s["radius"] = p[:, 4], p[:, 5]
    return s


# ---------------------------------------------------------------- comparisons of depths

def mean(rows, value="depth", error="depth_err"):
    """Weighted mean, its error, and the chi-square of the values around it."""
    v, e = (np.array([r[k] for r in rows], float) for k in (value, error))
    w = 1/e**2
    m = (v*w).sum()/w.sum()
    return m, w.sum()**-.5, float(((v-m)**2*w).sum())


def raw_against_corrected(kept):
    """Depth in the raw flux minus depth in the corrected flux, transit by transit. The error is the scatter of the same difference where no transit is."""
    rows = [dict(depth=t["raw"]-t["depth"], depth_err=max(t["sector"].raw, 1e-9)/math.sqrt(t["weight"])) for t in kept if t["raw"] is not None and getattr(t["sector"], "raw", None)]
    need(rows, "no transit with raw flux and a measured noise of the difference")
    return mean(rows)


# ---------------------------------------------------------------- an eclipse at any phase

def eclipse_e_max(period, a_over_r=None):
    """Maximum orbital eccentricity allowed by Roche-lobe fill / tidal circularization (Moe & Di Stefano 2017, section 2, Eq. 3: e_max = 1 - (P / 2 d)^(-2/3) for P > 2 d, 0 otherwise)
    and geometric contact at periastron (Dawson & Johnson 2012, section 3.1: a(1 - e) > R_*, i.e. e < 1 - R_*/a)."""
    e_roche = max(0., 1.-(period/2.)**(-2./3.)) if period > 2. else 0.
    e_contact = max(0., 1.-1./a_over_r) if (a_over_r and a_over_r > 0.) else 1.
    return min(e_roche, e_contact)


def _dphi_ecc(e, w):
    """Exact secondary-eclipse phase offset phi - 0.5 for an edge-on Keplerian orbit of eccentricity e and argument of periastron w in [0, pi/2]."""
    k, h = e*math.cos(w), e*math.sin(w)
    den = 1.-h*h
    return (math.asin(max(-1., min(1., k/math.sqrt(den))))+k*math.sqrt(max(0., 1.-e*e))/den)/math.pi


def _h_max_phase(e_max, abs_dphi):
    """Largest |e sin w| allowed at phase offset |phi - 0.5| = abs_dphi for e <= e_max, or -1 if that phase is unreachable."""
    if e_max <= 0.:
        return 0. if abs_dphi <= 1e-12 else -1.
    if abs_dphi > _dphi_ecc(e_max, 0.)+1e-12:
        return -1.
    if abs_dphi <= 1e-12:
        return e_max
    lo, hi = 0., math.pi/2.
    for _ in range(44):
        mid = .5*(lo+hi)
        if _dphi_ecc(e_max, mid) > abs_dphi:
            lo = mid
        else:
            hi = mid
    return e_max*math.sin(.5*(lo+hi))


def eclipse_range(o, min_cad, host=None):
    """(e_max, lengths) for the second-dip search on this star and period.
    lengths is a symmetric geometric grid anchored at 1.0 spanning [(1 - e_max)/(1 + e_max), (1 + e_max)/(1 - e_max)] with step ratio <= sqrt(2),
    restricted to boxes resolvable by the cadence and fitting outside the primary transit."""
    p, days = o["period"], o["hours"]/24.
    a_r = o.get("a")
    if host and all(((host.get(k) or (0,))[0] or 0) > 0 for k in ("mass", "radius")):
        _, rho = size_and_density(host)
        a_r = (G*(rho*1e3)*(p*DAY)**2/(3*math.pi))**(1/3)
    e_max = eclipse_e_max(p, a_r)
    l_hi = (1.+e_max)/(1.-e_max) if e_max < 1. else 1.
    m = math.ceil(2.*math.log2(l_hi)) if l_hi > 1. else 0
    raw = [1.] if m == 0 else [l_hi**(k/m) for k in range(-m, m+1)]
    lengths = tuple(sorted({*[round(x, 6) for x in raw if x*days >= min_cad and x*days <= .5*p-1.1*days], 1.}))
    return e_max, lengths


def eclipse_mask(e_max, lengths, bins):
    """Edge-on, equal-chord approximation. Inclined grazing orbits may differ.
    Rows are duration ratios and columns are orbital phase bins."""
    mask = np.zeros((len(lengths), bins), np.uint8)
    for b in range(bins):
        hm = _h_max_phase(e_max, abs(b/bins-.5))
        if hm < 0.:
            continue
        lo, hi = (1.-hm)/(1.+hm), (1.+hm)/(1.-hm)
        for j, L in enumerate(lengths):
            if lo-1e-9 <= L <= hi+1e-9:
                mask[j, b] = 1
    mask[lengths.index(1.), bins//2] = 1
    return mask


def boxes(sec, o, centres, lengths=BOXES, extra=0.):
    """Depth and white weight of an eclipse of each length at each time, above a free polynomial, just as a transit is measured. The transits
    are left out. Because the polynomial is fitted together with the eclipse, it takes nothing of its depth away.
    Longer boxes use the same number of box lengths for the local baseline."""
    days = o["hours"]/24
    free = ~sec.hide
    t, y = sec.t[free], (sec.y*(1-extra))[free]
    centres = np.asarray(centres, float)
    lengths = tuple(float(L) for L in lengths)
    v, w = np.full((2, len(lengths), len(centres)), np.nan)
    if not len(centres) or not len(t) or not len(lengths):
        return v, w
    short = [j for j, L in enumerate(lengths) if L <= 1.]
    long_ = [j for j, L in enumerate(lengths) if L > 1.]
    if _K is not None and sec.order < 16:
        t_c, y_c = np.ascontiguousarray(t, np.float64), np.ascontiguousarray(y, np.float64)
        c_c = np.ascontiguousarray(centres, np.float64)
        away_c = np.ascontiguousarray(np.abs(phase(c_c, o))-.55*days, np.float64)
        if short:
            len_c = np.ascontiguousarray([lengths[j] for j in short], np.float64)
            vs, ws = np.empty((len(short), len(c_c)), np.float64), np.empty((len(short), len(c_c)), np.float64)
            _K.boxes_c(t_c.ctypes, y_c.ctypes, len(t_c), float(sec.cad), float(days), float(WIDE*days), int(sec.order),
                       c_c.ctypes, away_c.ctypes, len(c_c), len_c.ctypes, len(len_c), vs.ctypes, ws.ctypes)
            for ii, j in enumerate(short):
                v[j], w[j] = vs[ii], ws[ii]
        one_c = np.array([1.], np.float64)
        for j in long_:
            box_d = lengths[j]*days
            vl, wl = np.empty((1, len(c_c)), np.float64), np.empty((1, len(c_c)), np.float64)
            _K.boxes_c(t_c.ctypes, y_c.ctypes, len(t_c), float(sec.cad), float(box_d), float(WIDE*box_d), int(sec.order),
                       c_c.ctypes, away_c.ctypes, len(c_c), one_c.ctypes, 1, vl.ctypes, wl.ctypes)
            v[j], w[j] = vl[0], wl[0]
        return v, w
    for i, c in enumerate(centres):
        away = abs(phase(c, o))-.55*days
        if short:
            a, b = np.searchsorted(t, (c-WIDE*days, c+WIDE*days))
            if away >= min(lengths[j] for j in short)*days/2 and b-a >= sec.order+6:
                x = t[a:b]-c
                q = None
                for j in short:
                    half = lengths[j]*days/2
                    if away < half or 2*half < sec.cad or share(t, c-half, c+half, sec.cad) < .7 or min(share(t, c-half-days, c-half, sec.cad), share(t, c+half, c+half+days, sec.cad)) < .3:
                        continue
                    if q is None:
                        q = np.linalg.qr(np.vander(x/(WIDE*days), sec.order+1))[0]
                        z = y[a:b]/np.median(y[a:b])
                    m = np.clip((np.minimum(x+sec.cad/2, half)-np.maximum(x-sec.cad/2, -half))/sec.cad, 0, 1)
                    v[j, i], w[j, i] = amplitude(z, m, q)
        for j in long_:
            box_d = lengths[j]*days
            half = box_d/2
            if away < half or 2*half < sec.cad:
                continue
            a, b = np.searchsorted(t, (c-WIDE*box_d, c+WIDE*box_d))
            if b-a < sec.order+6:
                continue
            if share(t, c-half, c+half, sec.cad) < .7 or min(share(t, c-half-box_d, c-half, sec.cad), share(t, c+half, c+half+box_d, sec.cad)) < .3:
                continue
            x = t[a:b]-c
            q = np.linalg.qr(np.vander(x/(WIDE*box_d), sec.order+1))[0]
            z = y[a:b]/np.median(y[a:b])
            m = np.clip((np.minimum(x+sec.cad/2, half)-np.maximum(x-sec.cad/2, -half))/sec.cad, 0, 1)
            v[j, i], w[j, i] = amplitude(z, m, q)
    return v, w


def steps_of(task):
    """The depth of a box as long as the transit at every time of one sector, in steps of a fifth of it, nothing left out."""
    sec, o = task
    days = o["hours"]/24
    bare = copy.copy(sec)
    bare.hide = np.zeros(len(sec.t), bool)
    at = np.arange(sec.t[0]+days, sec.t[-1]-days, days/5)
    v, w = boxes(bare, dict(o, period=1e7, epoch=sec.t[0]-4e6, own=None), at, (1.,))    # with such a period no time counts as a transit
    v, w = v[0], w[0]
    good = np.isfinite(v) & np.isfinite(w)
    wide = 1.4826*np.median(np.abs(v[good]-np.median(v[good]))*np.sqrt(w[good]))/sec.white if good.sum() > 11 else 1.
    return at, np.where(good, v, 0.), np.where(good, w, 0.)/(sec.white*max(1., wide))**2


def find_again(sectors, o, pool, most=2., whole=False):
    """Where is the dip, if it is not at the listed times? A period from two sectors can be hours off after some years. Every period and epoch is tried that would move the farthest transit
    by up to two days, or by a fifth of the period, and in any case every period that stays in step within the longest sector: more than that no sector can say by itself. The lists had four periods
    for TOI-880.02, and the right one lay 1.9 days away at the farthest transit. (sureness, period, epoch, sureness of the listed pair) of the strongest. With `whole` the epoch may stand anywhere in the orbit."""
    days, tables = o["hours"]/24, pool(steps_of, [(s, o) for s in sectors])
    far = max(abs(x-o["epoch"])/o["period"] for s in sectors for x in s.span)
    turns = max((s.span[1]-s.span[0])/o["period"] for s in sectors)
    reach, step = max(min(most, max(.2*o["period"], .6)), days*far/turns if turns >= 2 else 0), .3*days    # of a planet that goes round in a day the farthest transit may be off by more than half an orbit: TOI-2345.01
    slopes = np.arange(-math.ceil(reach/step), math.ceil(reach/step)+1)*step/max(far, 1)
    early = math.ceil((o["period"]/2 if whole else max(10*step, min(.7, .1*o["period"])))/step)    # the listed epoch itself can be half a day off
    late = np.arange(-early, early+1)*step
    best, here = (0., o["period"], o["epoch"]), 0.
    for q in slopes:
        P, top, low = o["period"]+q, np.zeros(len(late)), np.zeros(len(late))
        for at, v, w in tables:
            n = np.arange(math.ceil((at[0]-o["epoch"]-late[-1])/P), math.floor((at[-1]-o["epoch"]-late[0])/P)+1)
            if not len(n):
                continue
            i = np.rint((o["epoch"]+n[:, None]*P+late-at[0])/(at[1]-at[0])).astype(int)
            ok = (i >= 0) & (i < len(at))
            i = np.clip(i, 0, len(at)-1)
            top += (v[i]*w[i]*ok).sum(0)
            low += (w[i]*ok).sum(0)
        sure = np.where(low > 0, top/np.sqrt(np.where(low > 0, low, 1)), 0)
        k = int(sure.argmax())
        if q == 0:
            here = float(sure[early])
        if sure[k] > best[0]:
            best = float(sure[k]), float(P), float(o["epoch"]+late[k])
    return *best, here


def box_places(times, apart):
    """How many of the times lie at least this far apart, taken one after the other."""
    n, last = 0, -math.inf
    for x in times:
        if x-last >= apart*(1-1e-9):
            n, last = n+1, x
    return n


def everywhere(task):
    """An eclipse at every time of one sector, on a grid that is the same in phase for all sectors, with the noise factor of each length."""
    sec, o, bins, *rest = task
    lengths = tuple(rest[0]) if rest else BOXES
    step = o["period"]/bins
    k = np.arange(math.ceil((sec.t[0]-o["epoch"])/step), math.floor((sec.t[-1]-o["epoch"])/step)+1)
    v, w = boxes(sec, o, o["epoch"]+k*step, lengths)
    # Twelve places a quarter of the box apart, as noise() asks for the transit. Grid steps are no places: 38 of them spanned 2.4 hours of a box of 108 hours, and their scatter gave TOI-5731.01 a dip of 15.7 sigma.
    beta = [max(1., scatter(a*np.sqrt(b))/sec.white) if box_places(k[np.isfinite(a) & np.isfinite(b)]*step, L*o["hours"]/96) >= 12 else math.nan for a, b, L in zip(v, w, lengths)]
    w = w/(sec.white*np.array(beta)[:, None])**2
    good = np.isfinite(v) & np.isfinite(w)
    return dict(sec=sec, bin=k % bins, turn=k//bins, vw=np.where(good, v*w, 0), w=np.where(good, w, 0), beta=beta)


class Search:
    """Fold the depths. The null shifts depths and weights together inside each sector and orbit."""
    def __init__(self, parts, o, bins, lengths=BOXES, mask=None):
        self.parts, self.o, self.bins, self.lengths = parts, o, bins, tuple(lengths)
        self.mask = np.ascontiguousarray(mask, np.uint8) if mask is not None else None
        need(self.mask is None or self.mask.shape == (len(self.lengths), bins), "invalid phase mask")
        need(all(p["w"].shape == p["vw"].shape == (len(self.lengths), len(p["bin"])) for p in parts), "invalid eclipse weights")
        self.at = np.concatenate([p["bin"] for p in parts])
        need(any(p["w"].any() for p in parts), "no phase is covered well enough")
        # A true eclipse comes back in every orbit. So the null turns every orbit by itself: turned as a whole, the eclipse of a star with one sector would stay as strong as it is, and nothing could ever stand out.
        self.pieces = []
        for p in parts:
            ends = np.r_[0, np.flatnonzero(np.diff(p["turn"]))+1, len(p["bin"])] if "turn" in p else np.array([0, len(p["bin"])])
            self.pieces.append([(int(a), int(b)) for a, b in zip(ends[:-1], ends[1:])])
        self.orbits = sum(1 for p, some in zip(parts, self.pieces) for a, b in some if (p["w"][:, a:b] > 0).any(0).sum() > .3*bins)
        self._at = np.ascontiguousarray(self.at, np.int64)
        self._vw = np.ascontiguousarray(np.concatenate([p["vw"] for p in parts], 1), np.float64)
        self._w = np.ascontiguousarray(np.concatenate([p["w"] for p in parts], 1), np.float64)
        starts, lens = [], []
        off = 0
        for p, some in zip(parts, self.pieces):
            for a, b in some:
                starts.append(off+a)
                lens.append(b-a)
            off += len(p["bin"])
        self._seg_start = np.ascontiguousarray(starts, np.int64)
        self._seg_len = np.ascontiguousarray(lens, np.int64)

    def strongest(self, rng=None, white=False, mixed=False):
        """The strongest dip; with rng that of one null. Two wrong nulls can be asked for, to find out how a saved threshold came about: errors
        without the noise factors, and depths that wander into other sectors while the weights stay."""
        if _K is not None and not white and not mixed and np.roll is _NP_ROLL:
            shifts = None
            if rng is not None:
                shifts = np.array([0 if L < 3 else int(rng.integers(max(1, L//20), max(2, L-L//20))) for L in self._seg_len.tolist()], np.int64)
            bsnr, bj, bi, bw = np.empty(1, np.float64), np.empty(1, np.int64), np.empty(1, np.int64), np.empty(1, np.float64)
            _K.null_strongest_c(len(self.lengths), self._vw.shape[1], int(self.bins), len(self._seg_len),
                                self._seg_start.ctypes, self._seg_len.ctypes, self._at.ctypes,
                                self._vw.ctypes, self._w.ctypes, None if self.mask is None else self.mask.ctypes,
                                1, None if shifts is None else shifts.ctypes,
                                bsnr.ctypes, bj.ctypes, bi.ctypes, bw.ctypes)
            return float(bsnr[0]), int(bj[0]), int(bi[0]), float(bw[0])
        cuts = [(p, a, b, 0 if rng is None or b-a < 3 else int(rng.integers(max(1, (b-a)//20), max(2, b-a-(b-a)//20)))) for p, some in zip(self.parts, self.pieces) for a, b in some]
        vw, w = (np.concatenate([np.roll(p[k][:, a:b], r, axis=1) for p, a, b, r in cuts], 1) for k in ("vw", "w"))
        if white:
            times = np.concatenate([np.tile(np.nan_to_num(np.array(p["beta"])[:, None], nan=1.)**2, len(p["bin"])) for p in self.parts], 1)
            vw, w = vw*times, w*times
        if mixed:
            still = np.concatenate([p["w"] for p in self.parts], 1)*(times if white else 1)
            vw, w = np.roll(np.where(still > 0, np.concatenate([p["vw"]/np.where(p["w"] > 0, p["w"], 1) for p in self.parts], 1), 0), int(rng.integers(20, still.shape[1]-20)), axis=1)*still, still
        best = -math.inf, 0, 0, 1.
        for j in range(len(self.lengths)):
            n, d = np.bincount(self.at, vw[j], self.bins), np.bincount(self.at, w[j], self.bins)
            ok = (d > 0) & (self.mask[j].astype(bool) if self.mask is not None else True)
            s = np.where(ok, n/np.sqrt(np.where(d > 0, d, 1)), -np.inf)
            i = int(s.argmax())
            if s[i] > best[0]:
                best = float(s[i]), j, i, float(d[i])
        return best

    def by_orbit(self, j, i):
        """[(depth, weight)] of the dip of length j at step i in each orbit that has data there, the one that gives most to it first."""
        rows = {}
        for p in self.parts:
            for k in np.flatnonzero((p["bin"] == i) & (p["w"][j] > 0)):
                n = int(p["turn"][k]) if "turn" in p else (id(p), int(k))
                rows[n] = rows.get(n, 0)+np.array([p["vw"][j, k], p["w"][j, k]])
        return [(vw/w, w) for vw, w in sorted(rows.values(), key=lambda x: -x[0])]

    def here(self, where, j, deep=0., white=False, optional=False):
        """Depth and error of an eclipse of length j at exactly this phase, in all sectors; with one of known depth put into the flux on demand.
        With white=True reproduce the old SPOC local fit for comparison only.
        The protected half-orbit screen has its own input and baseline."""
        o, half = self.o, self.lengths[j]*self.o["hours"]/48
        def accumulate(parts):
            n = d = 0.
            for p in parts:
                sec = p["sec"]
                turns = np.arange(math.floor((sec.t[0]-o["epoch"])/o["period"]), math.ceil((sec.t[-1]-o["epoch"])/o["period"])+1)
                put = deep*(np.abs((sec.t-o["epoch"]-where*o["period"]+o["period"]/2) % o["period"]-o["period"]/2) < half)
                v, w = boxes(sec, o, o["epoch"]+(turns+where)*o["period"], self.lengths[j:j+1], put)
                if white:
                    ok = np.isfinite(v[0]) & np.isfinite(w[0])
                    w = w[0]/sec.white**2
                else:
                    ok = np.isfinite(v[0]) & np.isfinite(p["beta"][j])
                    w = w[0]/(sec.white*p["beta"][j])**2
                n, d = n+(v[0]*w)[ok].sum(), d+w[ok].sum()
            return n, d
        if white:
            n, d = accumulate(p for p in self.parts if getattr(p["sec"], "kind", None) == "SPOC")
        else:
            n, d = accumulate(self.parts)
        if optional and not d > 0:
            return None, None
        need(d > 0, f"no data at phase {where:.3f}")
        return n/d, d**-.5

    def survives(self, where, j, deep=1e-3):
        """How much of a known eclipse is found again when it is put into the flux before anything is taken out."""
        return (self.here(where, j, deep)[0]-self.here(where, j)[0])/deep


def null(task):
    search, seed, count, *wrong = task
    rng = np.random.default_rng(seed)
    if _K is not None and not wrong:
        lens = search._seg_len.tolist()
        shifts = np.array([[0 if L < 3 else int(rng.integers(max(1, L//20), max(2, L-L//20))) for L in lens] for _ in range(count)], np.int64)
        out = np.empty(count, np.float64)
        _K.null_strongest_c(len(search.lengths), search._vw.shape[1], int(search.bins), len(lens),
                            search._seg_start.ctypes, search._seg_len.ctypes, search._at.ctypes,
                            search._vw.ctypes, search._w.ctypes, None if search.mask is None else search.mask.ctypes,
                            int(count), shifts.ctypes,
                            out.ctypes, None, None, None)
        return out.tolist()
    return [search.strongest(rng, *wrong)[0] for _ in range(count)]


def carried(rows):
    """What is left of a dip without the orbit that gives most to it, and without the first two, and whether these alone make it. A second eclipse comes back in every orbit. So if less than 3 sigma are left, and the
    one or two are deeper than all others together by more than 3 errors, it was an event of one night or two. At least two other orbits have to say so. TOI-4424.01: 5579 and 1319
    parts per million in two orbits, one of them at the end of a sector, and nothing in four others. TOI-7801.02: 1204 in one night, and about 340 in the three others."""
    v, w = (np.array(x) for x in zip(*rows))
    sure = lambda a, b: float((a*b).sum()/math.sqrt(b.sum())) if len(a) else 0.
    out = dict(orbits=len(v), share=float(v[0]*w[0]/(v*w).sum()), left=[sure(v[k:], w[k:]) for k in (1, 2)], by=None)
    for k in (1, 2):
        if len(v) < k+2:
            break
        a, b = ((x*y).sum()/y.sum() for x, y in ((v[:k], w[:k]), (v[k:], w[k:])))
        if out["left"][k-1] < 3 and a-b > 3*math.sqrt(1/w[:k].sum()+1/w[k:].sum()):
            out["by"] = k
            break
    return out


# Gandy (2009), eqs. 1–2 and Fig. 1. Spend .001 per direction over
# prespecified looks. Exact binomial tails plus the union bound conservatively
# satisfy the spending inequalities without needing recursive boundaries.
# 48,000 shifted grids took 169 s on the 43-sector reference (card 258,
# precision.log). Retain the original first two batches and parallel streams.
SHIFT_LOOKS = (1200, 4800, 12000, 24000, 48000)


def shift_interval(hits, draws):
    tail = .001 / len(SHIFT_LOOKS)
    lo = beta_law.ppf(tail, hits, draws-hits+1) if hits else 0.
    hi = beta_law.isf(tail, hits+1, draws-hits) if hits < draws else 1.
    return float(lo), float(hi)


def shift_trials(search, peak, pool, tries=1200, veto=False):
    import verdict
    # Explicit nonstandard sizes are single-look diagnostic runs.
    looks = SHIFT_LOOKS if tries == SHIFT_LOOKS[0] else (tries,)
    batches, hits, previous = [], 0, 0
    for index, total in enumerate(looks, 1):
        count = total-previous
        tasks = [(search, 100*index+k, count//12+int(k < count % 12)) for k in range(min(12, count))]
        batch = np.concatenate(pool(null, tasks))
        need(len(batch) == count, "incomplete shifted search")
        batches.append(batch)
        hits += int(np.count_nonzero(batch >= peak))
        lo, hi = shift_interval(hits, total)
        if not lo <= verdict.RARE <= hi and not (veto and lo <= .001 <= hi):
            break
        previous = total
    return np.concatenate(batches), lo, hi


def protected_trend(t, y, cadence, o):
    """Approximate Lightkurve flatten at the fitted clock (Collier 4.1.1).
    Our window is five durations. Clipping affects only the trend estimate.
    """
    days = o["hours"]/24
    size = max(3, 2*int(5*days/cadence/2)+1)
    use = (abs(phase(t, o)) >= days) & (abs(y-np.median(y)) <= 3*np.std(y))
    for _ in range(3):
        u, f = t[use], y[use]
        need(len(u) >= 2, "empty baseline")
        gaps = np.diff(u)
        cuts = np.r_[0, np.flatnonzero(gaps > 5*np.median(gaps))+1, len(u)]
        fit = np.empty_like(f)
        for i, j in zip(cuts, cuts[1:]):
            fit[i:j] = np.median(f[i:j]) if j-i < max(5, size) else savgol_filter(f[i:j], size, 2)
        good = abs(f-fit) < 3*np.std(f-fit)+1e-14
        use[use] = good
    need(good.sum() >= 2, "empty baseline after clipping")
    # Outside the measured baseline a sector has none. A line through its last two points ran below zero within nine hours (TIC 149927512, S48). NaN: the sample is not used.
    trend = interp1d(u[good], fit[good], bounds_error=False, fill_value=np.nan)(t)
    need((trend[np.isfinite(trend)] > 0).all(), "invalid baseline")
    return trend


def half_orbit_cells(path, o, masks):
    """Read before curve()'s spike rejection. Retain FITS errors and mask sisters."""
    with fits.open(path, memmap=False) as h:
        q, data = h[1].header, h[1].data
        ref = q["BJDREFI"]+(q.get("BJDREFF") or 0.)
        t = np.asarray(data["TIME"], float)+ref
        y = np.asarray(data["PDCSAP_FLUX"], float)
        err = np.asarray(data["PDCSAP_FLUX_ERR"], float)
        good = (data["QUALITY"] == 0) & np.isfinite(t+y+err) & (err > 0)
    cadence = np.nanmedian(np.diff(t))
    for orbit in companion_orbits(masks, ref):
        good[good] = abs(phase(t[good], orbit)) >= .6*orbit["hours"]/24
    need(good.any() and cadence > 0, "no usable SPOC cadences")
    t, y, err = t[good], y[good], err[good]
    norm = np.median(y)
    need(norm > 0, "nonpositive sector median")
    trend = protected_trend(t, y/norm, cadence, o)
    has = np.isfinite(trend)
    t, y, err, trend = t[has], y[has], err[has], trend[has]
    w = 1/(err/norm/trend)**2
    loss = 1-y/norm/trend
    half = o["hours"]/48
    primary = abs(phase(t, o)) < half
    secondary = (abs((t-o["epoch"]) % o["period"]-.5*o["period"]) < half) & ~primary
    return [(w[k].sum(), (loss[k]*w[k]).sum()) for k in (primary, secondary, ~(primary | secondary))]


def tell_half_orbit(R, sectors, o, masks):
    """Collier 4.2.2 reconstruction, independent of the shifted search."""
    result = R.tables["half_orbit"] = dict(method="protected_sg_v2", status="incomplete")
    try:
        spoc = [s for s in sectors if s.kind == "SPOC"]
        need(spoc, "no SPOC light")
        # Only the formal error is asked here, so the standing rule of calm() holds: light with more than LOUD times its formal noise is left out, unless there is no other.
        # Chosen by controls with the rule fixed before (card 319, form/RULE.md): 0 of 592 known planets and 36 of 84 eclipsing pairs flagged; with all light 1 and 38, with the paper's own stitched filter 5 and 38.
        quiet = [s for s in spoc if (getattr(s, "beta", None) or 1.) <= LOUD] or spoc
        result["left_out_loud"] = [s.file.name for s in spoc if s not in quiet]
        parts = [half_orbit_cells(s.file, o, masks) for s in quiet]
        (a, b), (c, d), (e, f) = np.sum(parts, axis=0)
        need(min(a, c, e) > 0, "missing primary, secondary or baseline coverage")
        # The BLS primary uses all out-of-transit data. The secondary
        # excludes primary samples from both the box and its reference level.
        primary = 1e6*(b/a-(d+f)/(c+e))
        need(primary > 0, "nonpositive primary")
        depth, error = 1e6*(d/c-f/e), 1e6*np.sqrt(1/c+1/e)
    except (ValueError, KeyError, OSError) as exc:
        result["status"] = str(exc)
        R.check("TESS half orbit", "NOT DONE", None, None, f"not measured: {exc}")
        return
    how = "TESS SPOC PDCSAP, transit-protected quadratic Savitzky-Golay over five durations, FITS inverse variance"
    R.add("eclipse_primary_phase_half_white", primary, None, None, "ppm", how+", primary box against all other samples")
    R.add("eclipse_depth_phase_half_white", depth, error, error, "ppm", how+", one duration at phase 0.5, primary excluded, formal error includes baseline")
    result["status"] = "ok"


def eclipse(sectors, o, pool, tries=1200, host=None):
    """The strongest dip across all physically allowed (phase, duration) pairs for this star and period (bounded by Roche-lobe fill and contact, Moe & Di Stefano 2017 Eq. 3 and Dawson & Johnson 2012 section 3.1), how often shifted noise makes a stronger one, and the red-noise measurement at phase 0.5."""
    # The joint fit can move the primary since noise() made its mask. Refresh
    # only this search's copy. Companion cadences have already been removed.
    have = [copy.copy(s) for s in sectors if s.sites and s.sites >= 12]
    for sec in have:
        sec.hide = np.abs(phase(sec.t, o)) < .6*o["hours"]/24
    need(have, "no sector with measured noise")
    e_max, lengths = eclipse_range(o, min(s.cad for s in have), host=host)
    bins = int(math.ceil(o["period"]/(min(lengths)*o["hours"]/24/4)))
    bins += bins % 2    # even so bins // 2 is exact phase 0.5
    mask = eclipse_mask(e_max, lengths, bins)
    f = Search(pool(everywhere, [(s, o, bins, lengths) for s in have]), o, bins, lengths=lengths, mask=mask)
    _spot_check_null(f, tag="eclipse")
    snr, j, i, w = f.strongest()
    need(math.isfinite(snr), "no allowed phase is covered well enough")
    need(0 < tries <= SHIFT_LOOKS[-1], "invalid number of eclipse trials")
    chance, lo, hi = shift_trials(f, snr, pool, tries, veto=snr > 7)
    full = lengths.index(1.)
    left = f.survives(i/bins, j)
    d, e = f.here(.5, full, optional=True)
    half = f.survives(.5, full) if d is not None else None
    return dict(search=f, carried=carried(f.by_orbit(j, i)), snr=snr, phase=i/bins, length=lengths[j], depth=1e6*snr/math.sqrt(w)/left, error=1e6/math.sqrt(w)/left, survives=left, chance=(1+(chance >= snr).sum())/(1+len(chance)), threshold=float(np.percentile(chance, 95)),
                half_depth=1e6*d/half if half else None, half_error=1e6*e/half if half else None,
                half_limit=1e6*(max(d, 0)+3*e)/half if half else None, half_survives=half,
                e_max=e_max, lengths=list(lengths),
                tries=len(chance), chance_low=lo, chance_high=hi, orbits=f.orbits, step=o["period"]/bins/(min(lengths)*o["hours"]/24), beta={p["sec"].name: dict(zip(lengths, p["beta"])) for p in f.parts})


# ---------------------------------------------------------------- what follows from the star and the fit

def predict(s, n):
    """Time of transit n and its error. Period and epoch of one sample belong together, which carries their correlation along."""
    t = s["epoch"]+n*s["period"]
    return float(np.median(t)), float(np.std(t))


def tsm_factor(radius):
    """Scale factor of the transmission metric (Kempton et al. 2018, table 1). There is none above ten Earth radii."""
    for top, f in ((1.5, .190), (2.75, 1.26), (4., 1.28), (10., 1.15)):
        if radius < top or radius == top == 10.:
            return f
    raise ValueError(f"the transmission metric has no scale factor for {radius:.1f} Earth radii")


def mass_from_radius(r):
    """Mean mass in Earths after Chen & Kipping (2017) in the form of Kempton et al. (2018). None above 14.26 Earth radii."""
    r = np.asarray(r, float)
    return np.where(r < 1.23, .9718*r**3.58, np.where(r < 14.26, 1.436*r**1.70, np.nan))


def planck(teff, micron=7.5):
    return 1/np.expm1(14387.77/(micron*np.asarray(teff, float)))


def from_luminosity(host):
    """Is the light of the star known better than its radius and temperature say? Then the radius was made from it, and to take radius and
    temperature as independent would count the temperature several times over. If it is known no better, it was made from them."""
    lum = host.get("lum")
    return bool(lum and lum[1] and lum[1]/lum[0] < .9*math.hypot(2*host["radius"][1]/host["radius"][0], 4*host["teff"][1]/host["teff"][0]))


def derived(s, host, seed=11):
    """Values of the planet, sample by sample. Mass and radius of the star are the ones of the same sample, so nothing is counted twice."""
    need("mass" in s, "no fit with the star, so mass and radius of the star are not known")
    need(host.get("teff") and host["teff"][1], "no temperature of the star with an error")
    rng = np.random.default_rng(seed)
    teff = host["teff"][0]+host["teff"][1]*rng.normal(size=len(s["k"]))
    a = s["a"]*s["radius"]*RSUN
    if from_luminosity(host):
        lum = np.abs(host["lum"][0]+host["lum"][1]*rng.normal(size=len(teff)))
    else:
        lum = s["radius"]**2*(teff/TSUN)**4
    d = dict(planet_radius=s["k"]*s["radius"]*RSUN/REARTH, orbit_au=a/AU, insolation=lum/(a/AU)**2, temperature=TSUN*np.sqrt(RSUN/(2*a))*lum**.25)
    d["planet_mass"] = mass_from_radius(d["planet_radius"])
    if np.isfinite(np.median(d["planet_mass"])):
        d["velocity"] = 28.4329*np.sin(np.radians(s["inclination"]))*d["planet_mass"]*MEARTH/MJUP*(s["mass"]+d["planet_mass"]*MEARTH/MSUN)**(-2/3)*(s["period"]/365.25)**(-1/3)
    r = float(np.median(d["planet_radius"]))
    if host.get("jmag") and r <= 10:
        d["tsm"] = tsm_factor(r)*d["planet_radius"]**3*d["temperature"]/(d["planet_mass"]*s["radius"]**2)*10**(-host["jmag"][0]/5)
        low, high = np.percentile(d["planet_radius"], [15.87, 84.13])
        d["tsm_factors"] = sorted({tsm_factor(q) for q in (low, r, min(high, 10.))}, key=lambda f: f != tsm_factor(r))
    if host.get("kmag"):
        d["esm"] = 4.29e6*planck(1.1*d["temperature"])/planck(teff)*s["k"]**2*10**(-host["kmag"][0]/5)
    d["star"] = {"star_radius": s["radius"], "star_mass": s["mass"], "star_density": 1.41*s["mass"]/s["radius"]**3}
    d["by_radius"] = dict(insolation=s["radius"]**2*(teff/TSUN)**4/(a/AU)**2, temperature=teff*np.sqrt(1/(2*s["a"])))
    if "tsm" in d:
        d["by_radius"]["tsm"] = d["tsm"]*d["by_radius"]["temperature"]/d["temperature"]
    if "esm" in d:
        d["by_radius"]["esm"] = d["esm"]*planck(1.1*d["by_radius"]["temperature"])/planck(1.1*d["temperature"])
    return d


# ---------------------------------------------------------------- the formulas of the saved analysis, with its own numbers

RELATIONS = {    # mass in Earths from the radius
    "Chen & Kipping in the form of Kempton et al. (2018)": lambda r: float(mass_from_radius(r)),
    "1.23 R^1.70, where 1.23 is the radius of the boundary and the right coefficient is 1.436": lambda r: 1.23*r**1.70,
    "(R/1.23)^(1/0.59), where 1.23 is the radius of the boundary and the right coefficient is 0.808": lambda r: (r/1.23)**(1/.59),
    "Chen & Kipping (2017), the relation turned round": lambda r: (r/1.008)**(1/.279) if r < 1.23 else (r/.808)**(1/.589),
    "Parc et al. (2024)": lambda r: .98*r**3.57 if r <= 1.75 else 1.64*r**1.49,
    "Mueller et al. (2024)": lambda r: (r/1.02)**(1/.27) if r <= 1.64 else (r/.56)**(1/.67),
    "Otegi et al. (2020)": lambda r: (r/.70)**(1/.63) if r > 1.6 else (r/1.03)**(1/.29),
    "Otegi et al. (2020), mass from radius": lambda r: 1.74*r**1.58 if r > 1.6 else .9*r**3.45,
    "Parc et al. (2024), radius from mass turned round": lambda r: (r/.61)**(1/.67) if r > 1.75 else (r/1.02)**(1/.28),
    "Weiss & Marcy (2014)": lambda r: math.nan if r > 4 else 2.69*r**.93 if r > 1.5 else (2.43+3.39*r)/5.513*r**3,
    "the rocky branch of Otegi et al. (2020), which ends at 1.6 Earth radii": lambda r: (r/1.03)**(1/.29),
    "the volatile branch of Parc et al. (2024), which begins at 1.75 Earth radii": lambda r: 1.64*r**1.49,
    "the volatile branch of Mueller et al. (2024), which begins at 1.64 Earth radii": lambda r: (r/.56)**(1/.67),
    "the rocky branch of Parc et al. (2024), which ends at 1.75 Earth radii": lambda r: .98*r**3.57,
    "the rocky branch of Mueller et al. (2024), which ends at 1.64 Earth radii": lambda r: (r/1.02)**(1/.27)}
NAMED = {r"parc\w*inv": "Parc et al. (2024), radius from mass turned round", r"parc": "Parc et al. (2024)", r"otegi\w*direct": "Otegi et al. (2020), mass from radius", r"weiss|wm14": "Weiss & Marcy (2014)", r"mueller|muller": "Mueller et al. (2024)", r"otegi": "Otegi et al. (2020)"}
FORMULAS = dict(    # names under which an analysis keeps what follows from a formula
    planet_mass=r"(?:\w+_)?mp?_(?:\w*_)?[mr]earth(?:_\w+)?", velocity=r"(?:expected_)?(?:rv_semiamplitude_)?k(?:_rv)?(?:_\w+)?_ms", tsm=r"tsm(?!\w*(?:scale|_sf|factor|regime|mearth))\w*", tsm_scale_factor=r"tsm_(?:scale_factor|sf)", esm=r"esm\w*",
    insolation=r"(?:s_?eff|s_inc|insol(?:ation)?)(?:_s?_?earth)?", temperature=r"t_?eq(?:_\w+)?", orbit_au=r"a_au|semi_?major_axis_au", density_of_the_star=r"rho_?star(?:_cgs|_gcc|_gcm3)?", luminosity=NAMES["lum"],
    density_of_the_planet=r"rho_p(?:l(?:anet)?)?(?:_\w+)?_(?:gcm3|cgs|gcc)", hill_radius_au=r"r_hill_au", roche_limit_au=r"a_roche(?:_fluid)?_au")
NOT_THESE = r"(?i)mr_model|modern_mr|curves|grid|assumed|zeng|tidal|precession|gr_1pn|megno|free|run_?b|unconstr|prior|catalog|compar|literature|flame|gspphot|\btic|neigh|rhat|_ess|limit_check|venus|greenhouse|mars|habitab|hz_|_hz|inner_edge|outer_edge|mmr|(?:outer|inner)_planet|comparator|benchmark_|threshold|cutoff|\dp\d+_cgs"
# Ends of a range, limits and assumed values are no result of a formula at the median.
NO_MEDIAN = ERROR+r"|^e_|(?:^|_)(?:p|q)\d\d?(?:_|$)|upper|lower|limit|_95|below|above|_ge_|_lt_|_gt_|threshold|assumed|zeng|_out_|_in_m|at_emin|\dp\dk?_cgs"
BY_MASS = ("planet_mass", "velocity", "tsm", "density_of_the_planet", "hill_radius_au", "roche_limit_au")


def formula(what, i, mass, mag="jmag", factor=None, albedo=0., light="radius and temperature", orbit=None):
    """One derived value from the inputs of an analysis: radius of the planet, period, inclination, and the star."""
    a = orbit or math.cbrt(G*i["mass"]*MSUN*(i["period"]*DAY)**2/(4*math.pi**2))/AU
    lum = i["lum"] if light == "luminosity" else i["radius"]**2*(i["teff"]/TSUN)**4
    warm = TSUN*math.sqrt(RSUN/(2*a*AU))*(lum*(1-albedo))**.25
    r = i["planet_radius"]
    if what == "planet_mass":
        return mass
    if what == "velocity":
        return 28.4329*math.sin(math.radians(i["inclination"]))*mass*MEARTH/MJUP*(i["mass"]+mass*MEARTH/MSUN)**(-2/3)*(i["period"]/365.25)**(-1/3)
    if what == "tsm":
        return (factor or tsm_factor(r))*r**3*warm/(mass*i["radius"]**2)*10**(-i[mag]/5)
    return {"tsm_scale_factor": lambda: tsm_factor(r), "esm": lambda: 4.29e6*float(planck(1.1*warm)/planck(i["teff"]))*(r*REARTH/(i["radius"]*RSUN))**2*10**(-i["kmag"]/5), "insolation": lambda: lum/a**2, "temperature": lambda: warm, "orbit_au": lambda: a,
            "density_of_the_star": lambda: 1.41*i["mass"]/i["radius"]**3, "luminosity": lambda: i["radius"]**2*(i["teff"]/TSUN)**4, "density_of_the_planet": lambda: 5.513*mass/r**3, "hill_radius_au": lambda: a*math.cbrt(mass*MEARTH/(3*i["mass"]*MSUN)),
            "roche_limit_au": lambda: 2.44*r*REARTH*math.cbrt(i["mass"]*MSUN/(mass*MEARTH))/AU}[what]()


def sound(radius):
    """Mass relations that may be used at this radius, each in its right form."""
    return [(n, f(radius)) for n, f in RELATIONS.items() if " branch of " not in n and "right coefficient" not in n and math.isfinite(f(radius))]


def guess(what, saved, i, right, albedo):
    """What the saved number would be the result of: the fewest changes to the formula that give it within two per cent. If two
    changes do, both are named, the saved mass first."""
    masses = [(None, right)]
    if what in BY_MASS and what != "planet_mass" and i.get("beside"):
        masses = [(None, m) for m in i["beside"]]
    elif what in BY_MASS:
        masses += [("the saved mass", m) for m in i.get("spoilt") or []]+[(n, f(i["planet_radius"])) for n, f in RELATIONS.items() if not ("rocky branch" in n and i["planet_radius"] < 1.64 or "volatile branch" in n and i["planet_radius"] > 1.75)]
    choices = [[(m[0], dict(mass=m[1])) for m in masses]]
    if what == "tsm":
        choices += [[(None, {}), ("the K magnitude in place of J", dict(mag="kmag"))], [(None, {})]+[(f"the factor {f} of another class of radius", dict(factor=f)) for f in (.190, 1.26, 1.28, 1.15) if f != tsm_factor(i["planet_radius"])]]
    if what in ("tsm", "esm", "temperature"):
        choices += [[(None, {}), ("an albedo of 0.3", dict(albedo=.3)), ("no albedo", dict(albedo=0.))]]
    tries = []
    for pick_ in itertools.product(*choices):
        names = [n for n, _ in pick_ if n]
        k = dict(albedo=albedo)
        for _, more in pick_:
            k.update(more)
        try:
            v = formula(what, i, **k)
        except (KeyError, TypeError, ValueError):
            continue
        if names and abs(v/saved-1) < .02 and (len(names) == 1 or len(names) == 2 and names[0] == "the saved mass"):    # with two free changes almost any number comes out
            tries.append((len(names), names[0] != "the saved mass", abs(v/saved-1), " and ".join(names)))
    tries = list(dict.fromkeys(t[3] for t in sorted(tries) if t[0] == min(tries)[0]))
    return " or with ".join(tries[:2]) if tries else None


def ways(what, i, other, right, albedo):
    """All right ways to this value, the plainest first: (what is said of it, value). A mass may come from any sound relation if its name says no
    other. What follows from a mass comes from the mass beside it, or from one that was saved. The orbit comes from the mass of the star, or
    from a/R* and its radius, the light of the star from radius and temperature, or from its own luminosity."""
    masses = [("with the mass beside it", m) for m in i.get("beside") or []] if what in BY_MASS and what != "planet_mass" else []
    masses += [("", RELATIONS[other](i["planet_radius"]) if other else right)]
    if what == "planet_mass" and not other:
        masses += [(f"with the relation of {n}", m) for n, m in sound(i["planet_radius"])]
    elif what in BY_MASS and not (other or i.get("own_group")):
        masses += [("with the saved mass", m) for m in i.get("saved_masses") or []]
        masses += [(f"with the relation of {n}", m) for n, m in sound(i["planet_radius"]) if not i.get("saved_masses") and not i.get("spoilt")]
    factors = [None]
    if what == "tsm" and i.get("radius_err"):    # near a boundary of the classes of radius the sample holds both factors
        factors += sorted({tsm_factor(q) for q in (i["planet_radius"]-i["radius_err"], min(i["planet_radius"]+i["radius_err"], 10.))}-{tsm_factor(i["planet_radius"])})
    for said, mass in masses:
        whole = [formula(what, i, mass, albedo=albedo, factor=f) for f in factors]
        yield said, whole[0]
        for v in whole[1:]:
            for q in np.linspace(0, 1, 26)[1:]:
                yield (said+", " if said else "")+"with the factors of both classes of radius that its error allows", (1-q)*whole[0]+q*v
        if i.get("a") and what in ("orbit_au", "insolation", "temperature", "esm", "tsm"):
            yield (said+", " if said else "")+"with the orbit from a/R* and the radius of the star", formula(what, i, mass, albedo=albedo, orbit=i["a"]*i["radius"]*RSUN/AU)
        before = {k: i["star"][k] for k in ("mass", "radius", "teff") if i.get("star", {}).get(k)}
        if any(before[k] != i[k] for k in before):
            yield (said+", " if said else "")+"with the star as it was before the fit", formula(what, {**i, **before}, mass, albedo=albedo)
    if what in ("insolation", "temperature") and i.get("lum"):
        yield "with the saved luminosity", formula(what, i, right, albedo=albedo, light="luminosity")


def formulas(files, i, here):
    """Every derived value of the analysis worked out again with the numbers that the analysis itself used: (name, state, saved, formula, why)."""
    seen, spoilt, main = set(), [], RELATIONS["Chen & Kipping in the form of Kempton et al. (2018)"]
    numbers = {file: [(p, v, ((down or up)+(up or down))/2 if down or up else None) for p, v, down, up in leaves(o) if not re.search(NOT_THESE, ".".join(p[:-1])) and not re.search(OTHER, ".".join(p[:-1])) and not re.search(NO_MEDIAN, p[-1].lower())] for file, o in files.items()}
    fair = lambda rows: [m for m in rows if not any(abs(m/w-1) < 1e-3 for w in spoilt)]
    for what, pattern in FORMULAS.items():    # the mass first, for what follows from a wrong one is wrong too
        for file, found in numbers.items():
            for p, v, err in found:
                name = p[-1].lower()
                grouped = what == "planet_mass" and name == "mass_mearth" and len(p) > 1 and re.search("|".join((*NAMED, "ck17", "chen")), p[-2].lower())    # mass_mearth alone says nothing, under the name of a relation it does
                if not (re.fullmatch(pattern, name) or grouped) or v <= 0 or (what in ("density_of_the_star", "luminosity")) != file.startswith("step1") or file.startswith("step1") and not re.search(STAR[0], ".".join(p[:-1]), re.I) or (what, name, f"{v:.3g}") in seen:
                    continue
                seen.add((what, name, f"{v:.3g}"))
                albedo = .3 if re.search(r"a(?:b|lb)?_?0?p?3", name) and what == "temperature" else 0.
                said = " ".join(p[-2:]).lower()    # the relation stands in the name of the value or of the group it is in
                other = next((n for q, n in NAMED.items() if re.search(q, said)), None)
                right, chen = main(i["planet_radius"]), re.search(r"ck17|chen|kipping", said)
                its = lambda q: "chen" if re.search(r"ck17|chen|kipping", q) else next((n for w, n in NAMED.items() if re.search(w, q)), None)
                near_by = [w for q, w, _ in found if q[:-1] == p[:-1] and its(q[-1].lower()) in (None, "chen" if chen else other) and re.fullmatch(FORMULAS["planet_mass"]+"|mass_mearth", q[-1].lower()) and w > 0][:4]
                inputs_ = {**i, **i.get("star", {})} if file.startswith("step1") else {**i, "own_group": chen, "beside": fair(near_by), "saved_masses": fair(i.get("saved_masses") or []), "spoilt": spoilt}
                got, missing = [], None
                try:
                    for one in ways(what, inputs_, other, right, albedo):
                        got.append(one)
                    if what in BY_MASS and other == "Parc et al. (2024)":
                        got.append(("from the radius as a function of the mass, turned round", formula(what, i, RELATIONS["Parc et al. (2024), radius from mass turned round"](i["planet_radius"]), albedo=albedo)))
                    if not other and chen:    # the relation as Chen & Kipping printed it is as good as the form of Kempton et al.
                        got.append(("with the relation as Chen & Kipping printed it", formula(what, i, RELATIONS["Chen & Kipping (2017), the relation turned round"](i["planet_radius"]), albedo=albedo)))
                except (KeyError, TypeError, ValueError) as exc:
                    missing = exc
                got = [g for g in got if math.isfinite(g[1])]
                if not got:
                    if missing:
                        yield what, "NOT DONE", dict(value=v, place=f"{file} {'.'.join(p)}"), None, f"an input of the formula is missing: {missing}"
                    continue
                # The median of a formula is not the formula of the medians. The two part by about the square of the relative error of what goes in.
                near = max(.02, .5001*10.**-len(f"{v:.6f}".rstrip("0").split(".")[1])/v)+min((3*(i.get("radius_err") or 0)/i["planet_radius"])**2, .04)
                how, mine = next((g for g in got if abs(v/g[1]-1) <= near), got[0])
                off, why = v/mine-1, f"{mine:.4g} from the numbers of the analysis, {v:.4g} is saved"+(f", {how}" if how else "")
                state_ = "DIFFERS" if abs(off) > near else "OK"
                if state_ == "DIFFERS" and what == "luminosity" and i.get("star", {}).get("lum_err") and abs(off) < 2*i["star"]["lum_err"]:
                    state_, why = "OK", why+": measured by itself, and equal to that of radius and temperature within its error"
                elif state_ == "DIFFERS" and what in BY_MASS and any(word in said and f"{word} branch" in n and abs(v/formula(what, i, f(i["planet_radius"]))-1) <= near for word in ("rocky", "volatile") for n, f in RELATIONS.items()):
                    state_, why = "OK", why+": what a planet of the kind in its name would have, though that branch of the relation does not reach this radius"
                elif state_ == "DIFFERS":
                    cause = guess(what, v, inputs_, right, albedo)
                    if what == "planet_mass":
                        spoilt.append(v)
                    possible = [m for _, m in sound(i["planet_radius"])]
                    if not cause and (what == "planet_mass" and not (other or chen) and .9*min(possible) < v < 1.1*max(possible) or re.search(r"scat|sampled|with_mr", name)):
                        state_, why = "NOT DONE", why+f", {100*off:+.0f} per cent: its name does not say how it was made"
                    elif not cause and what != "planet_mass" and abs(off) < (.1 if other or chen else .5):    # other inputs may stand behind it, such as the light of a second star
                        state_, why = "NOT DONE", why+f", {100*off:+.0f} per cent; no change of the formula that was tried gives the saved number, so it may rest on numbers that are not known here: look at it"
                    else:
                        why += f", {100*off:+.0f} per cent; the saved number is what comes out with {cause}" if cause else f", {100*off:+.0f} per cent; no change of the formula that was tried gives the saved number"
                elif other:
                    why += f", with the relation of {other} that its name says"
                now = here.get({"insolation": "insolation", "temperature": "temperature", "orbit_au": "orbit_au"}.get(what)) if not albedo else None
                if err and now:
                    e = (now["err_minus"]+now["err_plus"])/2
                    if not 1/1.5 <= err/e <= 1.5:
                        state_ = "DIFFERS"
                        why += f"; the saved error of {err:.3g} is {err/e:.1f} times this one"
                        if what == "orbit_au" and i.get("mass_err"):
                            why += f"; the error of {i['mass_err']:.3g} of the star's mass alone gives {v*i['mass_err']/i['mass']/3:.3g}"
                        elif i.get("by_light") and err > e:
                            why += ", because radius and temperature of the star were taken as independent though the radius comes from the luminosity"
                yield what, state_, dict(value=v, err=err, place=f"{file} {'.'.join(p)}"), dict(formula=mine, here=now and now["value"]), why


# ---------------------------------------------------------------- pixels

REDDEST, BLUEST = 1.8, .4    # G-RP of the reddest dwarfs of type M and L, and RP-G of the hottest stars


def red_light(g, rp):
    """How bright a neighbour is in red light. Gaia measures RP over 3.5 arcseconds, so beside a bright star a faint one gets its light: TOI-4424 has one with G 20.4 and RP 14.9.
    No star has such a colour. It then counts as bright as the reddest star of its G would be, which is more than it is and never less."""
    return rp if g is None or rp is None or not (math.isfinite(g) and math.isfinite(rp)) else max(min(rp, g+BLUEST), g-REDDEST)


def stars_near(folder, say):
    """Rows of the catalogue file that lists the stars around the target: identifier, place, motion, brightness."""
    files = sorted(p for p in folder.glob("*.csv") if re.search(r"(?i)gaia.*neigh|gaia_dr\d_vizier|tic\d*_scene|neighbou?rs", p.name))
    files.sort(key=lambda p: (0 if re.search(r"(?i)dr4.*neigh", p.name) else 1 if re.search(r"(?i)dr3", p.name) else 2, p.name))
    need(files, "no file with the stars around the target")
    path = files[0]
    with path.open(newline="", errors="replace") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    def cell(r, *names):
        for n in names:
            try:
                if r.get(n) not in (None, "") and math.isfinite(float(r[n])):
                    return float(r[n])
            except ValueError:
                pass
    epoch = 2017.5 if re.search(r"(?i)dr4", path.name) else 2000. if re.search(r"(?i)tic", path.name) else 2016.
    out = []
    for r in rows:
        who = next((r[k] for k in ("source_id", "Source", "SOURCE_ID", "ID", "id") if r.get(k)), None)
        ra, dec = cell(r, "ra", "RA_ICRS", "ra_deg"), cell(r, "dec", "DE_ICRS", "dec_deg")
        if who and ra is not None and dec is not None:
            out.append(dict(who=who, ra=ra, dec=dec, pmra=cell(r, "pmra", "pmRA") or 0., pmdec=cell(r, "pmdec", "pmDE") or 0., epoch=epoch, g=cell(r, "phot_g_mean_mag", "Gmag", "GAIAmag", "g_mag"),
                            red=cell(r, "Tmag", "phot_rp_mean_mag", "RPmag", "gaiarp"), tmag="Tmag" in r))
    need(out, f"{path.name} has no star with a place")
    for s in out:
        s["red"] = red_light(s["g"], s["red"])
    more = folder/"bright_far.csv"
    if more.is_file():
        with more.open(newline="") as f:
            out += [dict(who=r["source_id"], ra=float(r["ra"]), dec=float(r["dec"]), pmra=cell(r, "pmra") or 0., pmdec=cell(r, "pmdec") or 0., epoch=2016., g=cell(r, "phot_g_mean_mag"), red=cell(r, "phot_rp_mean_mag"), tmag=False, far=True) for r in csv.DictReader(f)]
    say(f"stars around the target: {len(out)} rows of {path.name}, epoch {epoch}")
    return out


def moved(star, year):
    d = (year-star["epoch"])/3.6e6
    return (star["ra"]+star["pmra"]*d/math.cos(math.radians(star["dec"]))) % 360, star["dec"]+star["pmdec"]*d


def apart(a, b):
    """Offset of b from a in arcsec, along right ascension and declination."""
    return ((b[0]-a[0]+180) % 360-180)*math.cos(math.radians(a[1]))*3600, (b[1]-a[1])*3600


def spot(shape_, x, y, p):
    """Share of the light of a star at (x, y) that falls into each pixel. Pixel i reaches from i-0.5 to i+0.5. Three Gaussians: a core with
    two widths, the foot around it, and the far wings."""
    core_x, core_y, foot, wings, in_foot, in_wings = p
    def one(sx, sy):
        ex, ey = (erf((np.arange(n+1)-.5-c)/(s*math.sqrt(2))) for n, c, s in ((shape_[1], x, sx), (shape_[0], y, sy)))
        return np.outer(np.diff(ey), np.diff(ex))/4
    return (1-in_foot-in_wings)*one(core_x, core_y)+in_foot*one(foot, foot)+in_wings*one(wings, wings)


def field(shape_, x, y, light, p):
    """The light of many stars at once: the sum of light x spot() over all of them. A star in the Large Magellanic Cloud has thousands of others around it, and one after another they took ten minutes for each image."""
    core_x, core_y, foot, wings, in_foot, in_wings = p
    def one(sx, sy):
        ex, ey = (np.diff(erf((np.arange(n+1)-.5-np.asarray(c)[:, None])/(s*math.sqrt(2))), axis=1) for n, c, s in ((shape_[1], x, sx), (shape_[0], y, sy)))
        return (ey*np.asarray(light)[:, None]).T@ex/4
    return (1-in_foot-in_wings)*one(core_x, core_y)+in_foot*one(foot, foot)+in_wings*one(wings, wings)


class Image:
    """One pixel file: the star's own image, the image of the light that is lost in transit, and where the stars stand."""
    def __init__(self, sec, flux, var, aperture, wcs, lost_, lost_err, ap_err):
        self.sec, self.flux, self.var, self.aperture, self.wcs, self.lost, self.err, self.ap_err = sec, flux, var, aperture, wcs, lost_, lost_err, ap_err
        self.ok = np.isfinite(flux) & np.isfinite(lost_) & (lost_err > 0)
        self.year = 2000+(np.mean(sec.span)-2451545)/365.25

    def xy(self, star):
        x, y = self.wcs.all_world2pix(*moved(star, self.year), 0)
        return float(x), float(y)

    def light(self, star, target):
        """Brightness against the target, in the colour of the telescope as well as the catalogue has it."""
        k = "red" if self.sec.telescope == "TESS" else "g"
        a, b = star[k] or star["g"], target[k] or target["g"]
        return None if a is None or b is None else 10**(-.4*(a-b))

    def settle(self, stars, target):
        """Fits the star's own image, with its neighbours at their known places and brightness: centre, light, width and wings."""
        self.home = self.xy(target)
        near = [(np.subtract(self.xy(s), self.home), f) for s in stars if s is not target for f in [self.light(s, target)] if f and f > 1e-4 and np.hypot(*np.subtract(self.xy(s), self.home)) < 14]
        ok, top = self.ok, float(np.nanmax(self.flux[self.ok]))
        err = .1*np.abs(self.flux[ok])+5e-4*top    # the faint feet count as much as the core, for they decide what a neighbour can do
        east, north, bright = (np.array([0., *some]) for some in ([d[0] for d, _ in near], [d[1] for d, _ in near], [f for _, f in near]))
        bright[0] = 1.    # the star itself
        def model(v):
            return v[2]*field(self.flux.shape, v[0]+east, v[1]+north, bright, tuple(v[3:9]))+v[9]*top
        low, high = [self.home[0]-1.5, self.home[1]-1.5, .5, .2, .2, .7, 1.8, 0, 0, -.002], [self.home[0]+1.5, self.home[1]+1.5, 2., 1.6, 1.6, 2.5, 6, .6, .3, .002]
        def off(v):
            v = np.r_[v[:2], v[2]*self.known, v[3:]]
            return np.r_[(model(v)[ok]-self.flux[ok])/err, (v[2]/self.known-1)/.05]
        tries = [least_squares(off, np.clip([*self.home, 1., w, w, 1.2, 3, .2, .05, 0], low, high), bounds=(low, high), x_scale=[.1, .1, .1, .1, .1, .3, 1, .1, .05, .001], loss="soft_l1", max_nfev=200) for w in (.45, .9)]
        v = min(tries, key=lambda t: t.cost).x
        self.x, self.y, self.star, self.p = v[0], v[1], v[2]*self.known, tuple(v[3:9])
        self.model = model(np.r_[v[:2], self.star, v[3:]])
        self.misfit = float(np.sqrt(np.mean(((self.model-self.flux)[ok]/top)**2)))
        # What the Gaussians leave over of the star's own image belongs to the image of every star here, except where neighbours give the light.
        alone_ = self.star*spot(self.flux.shape, self.x, self.y, self.p)
        self.seen = (ok & (alone_ > 2*(self.model-v[9]*top-alone_))).astype(float)
        self.rest = np.where(self.seen > 0, (self.flux-self.model)/self.star, 0)
        r = self.far(self.x, self.y)
        wing = (self.seen > 0) & (r > 1.8)
        self.wing = float(np.clip(np.median((self.flux/self.star*r**3)[wing]), 0, .15)) if wing.sum() > 4 else .05
        near_ = np.stack([np.subtract(self.xy(dict(target, ra=(target["ra"]+a/3600/math.cos(math.radians(target["dec"]))) % 360, dec=target["dec"]+b/3600)), self.home) for a, b in ((1, 0), (0, 1))], 1)
        self.per_arcsec = near_    # pixels per arcsec along right ascension and declination
        return self

    def far(self, x, y):
        grid = getattr(self, "_grid", None)
        if grid is None or grid[0].shape != self.flux.shape:
            grid = self._grid = np.mgrid[:self.flux.shape[0], :self.flux.shape[1]]
        yy, xx = grid
        return np.maximum(np.hypot(xx-x, yy-y), 1)

    def point(self, x, y):
        """Share of the light of a star at (x, y) in each pixel, as this telescope drew the target itself. Where the target's image does not
        reach, its wings are continued with the third power of the distance."""
        if _K is not None:
            H, W = self.flux.shape
            seen_c = np.ascontiguousarray(self.seen, np.float64)
            rest_c = np.ascontiguousarray(self.rest, np.float64)
            out = np.empty((H, W), np.float64)
            _K.point_eval_c(H, W, float(x), float(y),
                            *(float(v) for v in self.p), float(self.x), float(self.y),
                            seen_c.ctypes, rest_c.ctypes, float(self.wing), out.ctypes)
            return out
        p, move = spot(self.flux.shape, x, y, self.p), (y-self.y, x-self.x)
        known = shift(self.seen, move, order=1, mode="constant", cval=0.) if any(move) else self.seen
        r = self.far(x, y)
        return np.maximum(p+(shift(self.rest, move, order=1, mode="constant", cval=0.) if any(move) else self.rest), np.where(known < .5, self.wing/r**3*(r > 1.8), 0))

    def most(self, x, y):
        """The most light that a pixel may get from a star at (x, y): the wings of real images fall slowly, and beyond the edge nobody sees them."""
        return np.maximum(self.point(x, y), .15/self.far(x, y)**3)

    def place(self, star, target):
        """Where a star stands on this image, counted from the fitted centre of the target."""
        return tuple(np.add((self.x, self.y), np.subtract(self.xy(star), self.xy(target))))


def picture(task):
    """The images of one pixel file. A transit is measured in each pixel like in the light curve, also where there is none, which gives the errors."""
    path, sec, o, times, free = task
    with fits.open(path) as h:
        d, q = h[1].data, h[1].header
        t = np.asarray(d["TIME"], float)+q["BJDREFI"]+q["BJDREFF"]
        cube = np.asarray(d["FLUX"], float)
        bad = np.asarray(d["QUALITY" if "QUALITY" in h[1].columns.names else "SAP_QUALITY"], int) & ~ROLLING
        aperture = (np.asarray(h[2].data).astype(int) & 2) > 0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            wcs = WCS(h[2].header)
    size = cube.shape[1:]
    cube = cube.reshape(len(t), -1)
    live = np.isfinite(cube).mean(0) > .5
    ok = np.isfinite(t) & (bad == 0) & np.isfinite(cube[:, live]).all(1)
    t, cube = t[ok], np.where(live, cube[ok], 0.)
    cube = np.column_stack([cube, cube[:, aperture.ravel()].sum(1)])    # the last column is the whole aperture
    pix = Sector(t=t, y=cube[:, -1], cad=sec.cad, order=sec.order)
    pix.hide = np.abs(phase(t, o)) < .6*o["hours"]/24
    def loss(c, hide=None):
        i, x, basis = cut(pix, c, o["hours"]/24, sec.order, hide)
        m = shape(x, sec.cad, o)[0]
        return amplitude(cube[i], m, basis)
    real = [loss(c) for c in times if state(pix, c, o["hours"]/24)[0] == "kept"]
    need(real, f"no transit in the pixel file of {sec.name}")
    fake = [loss(c, pix.hide) for c in free if state(pix, c, o["hours"]/24)[0] == "kept" and share(t[~pix.hide], c-o["hours"]/48, c+o["hours"]/48, sec.cad) >= .7]
    need(len(fake) > 11, f"too few places without a transit in the pixel file of {sec.name}")
    w = np.array([r[1] for r in real])
    lost_ = np.sum([v*u for v, u in real], 0)/w.sum()
    noise_ = np.array([scatter(c) for c in np.array([v*math.sqrt(u) for v, u in fake]).T])
    err = noise_/math.sqrt(w.sum())
    flux = np.median(cube[~pix.hide], 0)
    blank = np.where(live, 1., np.nan)
    slim = Sector(telescope=sec.telescope, no=sec.no, name=sec.name, span=sec.span, white=sec.white, beta=sec.beta, beta_time=sec.beta_time)
    im = Image(slim, (flux[:-1]*blank).reshape(size), None, aperture, wcs, (lost_[:-1]*blank).reshape(size), (err[:-1]*blank).reshape(size), err[-1])
    im.ap_lost, im.count = lost_[-1], len(real)
    # The same measurement where there is no transit, as whole images. Pixels side by side err together: a star that shakes a little gives light from one to the next.
    im.chance = np.array([v[:-1]*math.sqrt(u) for v, u in fake])/math.sqrt(w.sum())
    im.known = flux[-1]*(number(q.get("CROWDSAP")) or 1)/(number(q.get("FLFRCSAP")) or .9)    # all light of the star, by the pipeline's own image model
    return im


def surface(images, ra, dec):
    """How much better the lost light is described by a point at each offset from the star, with one depth for all images, than by nothing."""
    ra_c, dec_c = np.ascontiguousarray(ra, np.float64), np.ascontiguousarray(dec, np.float64)
    a, b = np.zeros((len(dec_c), len(ra_c)), np.float64), np.zeros((len(dec_c), len(ra_c)), np.float64)
    if _K is not None:
        for im in images:
            H, W = im.flux.shape
            w = np.ascontiguousarray(np.where(im.ok, 1/im.err**2, 0), np.float64)
            seen_w = np.ascontiguousarray(np.where(im.ok, im.lost, 0)*w, np.float64)
            seen_c = np.ascontiguousarray(im.seen, np.float64)
            rest_c = np.ascontiguousarray(im.rest, np.float64)
            pa = np.asarray(im.per_arcsec, np.float64)
            _K.surface_grid_c(H, W, len(dec_c), dec_c.ctypes, len(ra_c), ra_c.ctypes,
                              float(im.x), float(im.y), float(pa[0, 0]), float(pa[0, 1]), float(pa[1, 0]), float(pa[1, 1]),
                              *(float(v) for v in im.p), seen_c.ctypes, rest_c.ctypes, float(im.wing),
                              float(im.star), w.ctypes, seen_w.ctypes, a.ctypes, b.ctypes)
        res = np.where(a > 0, a*a/np.maximum(b, 1e-300), 0)
        _spot_check_surface(images, ra_c, dec_c, res, tag="surface")
        return res
    for im in images:
        w = np.where(im.ok, 1/im.err**2, 0)
        seen = np.where(im.ok, im.lost, 0)
        for i, d in enumerate(dec):
            for j, r in enumerate(ra):
                m = im.star*im.point(*np.add((im.x, im.y), im.per_arcsec@(r, d)))
                a[i, j] += (m*seen*w).sum()
                b[i, j] += (m*m*w).sum()
    return np.where(a > 0, a*a/np.maximum(b, 1e-300), 0)


def wander(images, patterns):
    """How far a sum over pixels, each with its weight, moves by chance: measured where there is no transit, and held against what pixels
    that err each on their own would give. Returns the ratio of the variances, or 1 without such places."""
    real = own = 0.
    for im, m in zip(images, patterns):
        k = np.where(im.ok, m/np.where(im.ok, im.err, 1)**2, 0)
        own += float((k**2*np.where(im.ok, im.err, 0)**2).sum())
        real += float(scatter(np.where(im.ok, np.nan_to_num(im.chance.reshape(-1, *im.flux.shape)), 0).reshape(len(im.chance), -1)@k.ravel()))**2
    return real/own if own > 0 else 1.


def steps_aside(images):
    """How the image of the lost light changes when its source stands one arcsec to the east or north of the star, cleared of a change of the depth."""
    at = lambda im, r, d: im.star*im.point(*np.add((im.x, im.y), im.per_arcsec@(r, d)))
    w = [np.where(im.ok, 1/np.where(im.ok, im.err, 1)**2, 0) for im in images]
    flat = [at(im, 0, 0) for im in images]
    turn = [[(at(im, *(h*u for u in axis))-at(im, *(-h*u for u in axis)))/(2*h) for im in images for h in [.1/float(np.hypot(*im.per_arcsec[:, 0]))]] for axis in ((1, 0), (0, 1))]
    dot = lambda a, b: sum(float((x*y*v).sum()) for x, y, v in zip(a, b, w))
    depth = dot(flat, [np.where(im.ok, im.lost, 0) for im in images])/dot(flat, flat)
    return [[depth*(g-dot(t, flat)/dot(flat, flat)*f) for g, f in zip(t, flat)] for t in turn], dot


def shaken(images, ra, dec):
    """By how much the chi-square of an offset in this direction is too large because pixels err together, and the same for the two axes alone."""
    turn, dot = steps_aside(images)
    info = np.array([[dot(a, b) for b in turn] for a in turn])
    if not np.all(np.isfinite(info)) or np.linalg.det(info) <= 0:
        return 1., 1., 1.
    back = np.linalg.inv(info)
    one = lambda v: wander(images, [v[0]*a+v[1]*b for a, b in zip(*turn)])
    return tuple(max(1., one(v)) for v in ((ra, dec), back[0], back[1]))    # along the offset itself; and the sums that give right ascension and declination


def centre(images):
    """Where the lost light comes from, in arcsec from the star's own image, all given images together. The same image of a point serves for both."""
    pixel = min(1/float(np.hypot(*im.per_arcsec[:, 0])) for im in images)
    ra = dec = np.linspace(-2.5, 2.5, 41)*pixel
    data = sum(float((im.lost[im.ok]**2/im.err[im.ok]**2).sum()) for im in images)
    count = sum(int(im.ok.sum()) for im in images)
    for _ in range(3):
        gain = surface(images, ra, dec)
        i, j = np.unravel_index(gain.argmax(), gain.shape)
        top = float(gain[i, j])
        need(top > 16, f"the lost light is seen in the pixels with {math.sqrt(top):.1f} sigma only")
        misfit = (data-top)/(count-3)
        near = gain > top-max(1., misfit)    # the image of a real star is not exactly three Gaussians
        ra_err, dec_err = (max((g[near.any(k)][-1]-g[near.any(k)][0])/2, g[1]-g[0]) for g, k in ((ra, 0), (dec, 1)))
        best = float(ra[j]), float(dec[i]), float(ra_err), float(dec_err)
        ra, dec = np.linspace(-3, 3, 31)*ra_err+best[0], np.linspace(-3, 3, 31)*dec_err+best[1]
    much, *each = shaken(images, best[0], best[1])
    less = (top-float(surface(images, np.zeros(1), np.zeros(1))[0, 0]))/(max(1., misfit)+much-1)
    ra_err, dec_err = (e*math.sqrt(1+(k-1)/max(1., misfit)) for e, k in zip(best[2:], each))
    return dict(ra=best[0], dec=best[1], ra_err=ra_err, dec_err=dec_err, together=much, sigma=float(norm.isf(max(math.exp(-less/2), 1e-300)/2)), seen=math.sqrt(top), misfit=misfit, pixel=pixel, edge=max(abs(best[0]), abs(best[1])) > 2.4*pixel)


def fits_image(pairs, loose):
    """Chi-square of the lost light against predicted images. Their strength is given, not free: it may move only by the error it has."""
    data, cross, own = (sum(float(v[im.ok].sum()) for im, m in pairs for v in [f(im.lost, m, im.err)]) for f in (lambda d, m, e: (d/e)**2, lambda d, m, e: d*m/e**2, lambda d, m, e: (m/e)**2))
    c = (cross+1/loose**2)/(own+1/loose**2)
    return data-2*c*cross+c*c*own+((c-1)/loose)**2


def neighbour(images, star, target, depth, depth_err, depths={}, spread=1., centre_err=0.):
    """Can this star make the signal? The eclipse that it would need, the light that its own pixels must then lose, and the light that they do lose.
    Also: its share of the aperture changes from sector to sector, so a signal of its own would change with it."""
    out = dict(who=star["who"], arcsec=float(np.hypot(*apart(moved(target, images[0].year), moved(star, images[0].year)))))
    if images[0].light(star, target) is None:
        return dict(out, verdict="NOT TESTABLE", why="no brightness in the catalogue")
    rel, loose = depth_err/depth, math.hypot(depth_err/depth, .2)    # what it must lose is known as well as the depth, and as the wings of the image: a fifth
    seen = lit = could = 0.
    needs = {}
    for im in images:    # what the aperture loses by the light curve, and what this star has there
        own, place, inside, w = im.star*im.light(star, target), im.place(star, target), im.aperture & im.ok, 1/im.ap_err**2
        home, there = im.star*im.point(im.x, im.y)[inside].sum(), own*im.point(*place)[inside].sum()
        seen, lit, could = seen+w*depth*home, lit+w*there, could+w*own*im.most(*place)[inside].sum()
        needs[im.sec.name] = depth*home/there if there > 0 else math.inf
    out.update(needs=seen/lit if lit > 0 else math.inf, needs_by_sector=needs)
    if (seen-could)/(rel*seen) >= 3:
        return dict(out, verdict="EXCLUDED", sigma=(seen-could)/(rel*seen), why="its whole light is less than the signal takes")
    a = b = c = 0.
    rows, his, stars, used = [], [], [], []
    for im in images:
        x, y = im.place(star, target)
        outside = max(-.5-x, x-im.flux.shape[1]+.5, -.5-y, y-im.flux.shape[0]+.5) > 1.5
        if outside and not star.get("far"):
            continue    # farther outside than this it lights no pixel of the image that one could trust
        must, host = out["needs"]*im.star*im.light(star, target)*im.point(x, y), depth*im.star*im.point(im.x, im.y)
        his.append((im, must)), stars.append((im, host))
        mine = im.ok & (must > 3*host) & (not outside)    # of a very bright star far away only the shape counts: its wings are spread over the whole image, and the light of the target is lost in one spot
        if mine.any():
            w = np.where(mine, 1/np.where(im.ok, im.err, 1)**2, 0)
            a, b, c = a+(must*np.where(im.ok, im.lost, 0)*w).sum(), b+(must**2*w).sum(), c+(must*host*w).sum()
            used.append((im, np.where(mine, must, 0)))
            k = np.unravel_index((must**2*w).argmax(), must.shape)
            rows.append((im.sec.name, float(must[k]), float(im.lost[k]), float(im.err[k]), float(im.flux[k]/max(im.model[k], 1e-9)), float(must[k]*needs[im.sec.name]/out["needs"])))
    if not his:
        return dict(out, verdict="NOT TESTABLE", why="it stands too far outside of every image")
    here, there = fits_image(stars, loose), fits_image(his, loose)
    shaking = max(1., wander([im for im, _ in his], [m-h for (_, m), (_, h) in zip(his, stars)]))
    unclean = max(max(1., here/max(sum(int(im.ok.sum()) for im, _ in his)-1, 1))+shaking-1, spread)    # sectors that point to different places know the place less well than any one of them says
    power = math.sqrt(sum(float((((m-h)/im.err)**2)[im.ok].sum()) for (im, m), (_, h) in zip(his, stars))/unclean)
    whole = math.sqrt(max(0., there-here)/unclean)
    out.update(sigma_images=whole, sectors=[r[0] for r in rows] or [im.sec.name for im, _ in his])
    own = 0.
    if rows:
        w = np.array([1/r[3]**2 for r in rows])
        one = lambda n: float(np.average([r[n] for r in rows], weights=w))
        shown_err = math.sqrt(max(1., wander(*zip(*used)))/b)
        out.update(shown=a/b, shown_err=shown_err, shown_if_from_target=c/b, pixel_needs=one(1), pixel_shows=one(2), pixel_err=float(w.sum()**-.5), light_found=float(np.median([r[4] for r in rows])),
                   pixels=[dict(zip(("sector", "must_lose_e_s", "loses_e_s", "err_e_s", "light_found_over_model", "must_lose_if_this_sector_alone_e_s"), r)) for r in rows])
        own = (1-a/b)/math.hypot(shown_err*math.sqrt(max(1., spread)), loose) if shown_err < 1/3 else 0.
        out["sigma_own_pixels"] = own
    both = [(depths[im.sec.name], 1/needs[im.sec.name]) for im in images if im.sec.name in depths and math.isfinite(needs[im.sec.name])]
    turns = 0.
    if len(both) > 1:
        d, e, r = (np.array(v) for v in ([p[0][0] for p in both], [p[0][1] for p in both], [p[1] for p in both]))
        spread = lambda r_: float(((d/e)**2).sum()-max((d*r_/e**2).sum(), 0)**2/(r_**2/e**2).sum())
        turns = out["sigma_sectors"] = math.sqrt(max(0., spread(r)-spread(np.ones(len(r)))))
    if out["arcsec"] < 2*centre_err:    # nearer than the place of the lost light is known
        own = whole = 0.
    best = max(own, whole, turns)
    if best >= 3:
        return dict(out, verdict="EXCLUDED", sigma=best, why="its own pixels do not lose that light" if own == best else "the image of the lost light is that of the target and not its" if whole == best else "its share of the aperture changes from sector to sector and the depth does not follow")
    if power < 3 and not (rows and shown_err < 1/3):
        return dict(out, verdict="NOT TESTABLE", why="the images could not show the difference")
    return dict(out, verdict="NOT EXCLUDED", sigma=best, why="its own pixels lose about what they would have to" if rows and a/b > .6 else "the images do not decide it")


# ---------------------------------------------------------------- the report

class Report:
    """Values, checks and log. Every number passes through here."""
    def __init__(self, out):
        self.values, self.checks, self.tables, self.lines, self.out, self.began = {}, [], {}, [], out, time.time()
        self.new = False    # a star without an older analysis: then nothing is said about how it compares with one

    def say(self, text):
        self.lines.append(f"{time.time()-self.began:7.1f} s  {text}")
        print(self.lines[-1], flush=True)

    def add(self, name, value, down, up, unit, how):
        clean = [None if v is None else float(v) for v in (value, down, up)]
        need(all(v is None or math.isfinite(v) for v in clean) and clean[0] is not None, f"{name} is not a number")
        self.values[name] = dict(value=clean[0], err_minus=clean[1], err_plus=clean[2], unit=unit, replaces=None, how=how)

    def spread(self, name, v, unit, how):
        low, mid, high = np.percentile(v, [15.865, 50, 84.135])
        self.add(name, mid, mid-low, high-mid, unit, how)

    def check(self, what, state_, saved, measured, why):
        if self.new and state_ == "NOT DONE" and re.search(r"of the analysis$|^errors of the saved depths$", what):
            return
        self.checks.append(dict(what=what, state=state_, saved=saved, measured=measured, why=why))
        self.say(f"{state_:8} {what}: {why}")

    def part(self, what, f, *a):
        """One part of the work. If it fails, that is said, and the others go on."""
        try:
            return f(*a)
        except (_FastFallback, BrokenProcessPool):
            raise
        except Exception as exc:    # noqa: a part that fails must not cost the others
            self.check(what, "NOT DONE", None, None, f"{type(exc).__name__}: {exc}" if not isinstance(exc, ValueError) else str(exc))
            self.lines.append(traceback.format_exc())

    def against(self, what, saved, measured, err, unit, unlike=None):
        """A saved value beside the new one. Both come from the same data, but not by the same way, so they may part by an error or so. An error that is
    too small by a third counts, one that is too large is on the safe side."""
        if saved is None or not err:    # with one transit the period is held, so there is nothing to compare
            return
        v, down, up, place = saved
        old = ((down or up)+(up or down))/2 if down or up else None
        if self.new and not old:    # a list without errors proves nothing, whatever it says. A difference that matters is found by issues.py
            return
        far, ratio = abs(v-measured) > 2*err, old/err if old else 1.
        why = f"{(measured-v)/err:+.2f} of its error from the saved value" + (f"; the saved error is {ratio:.2f} times this one" if old else "; no error is saved")
        state_ = "DIFFERS" if far or ratio < 1/1.5 else "OK"
        if ratio < 1/1.5 and unlike:
            state_, why = "DIFFERS" if far else "NOT DONE", why+f". {unlike}, so the errors cannot be compared"
        elif ratio < .5:
            why += ". So small an error does not come from these light curves: a limit of the prior may have cut the chain off, or noise was left out"
        elif ratio > 1.5:
            why += ", larger than these light curves need, which is the safe side"
        self.check(what, state_, dict(value=v, err=old, place=place), dict(value=measured, err=err, unit=unit), why)

    def write(self, what):
        def plain(o):
            if isinstance(o, dict):
                return {str(k): plain(v) for k, v in o.items()}
            if isinstance(o, (list, tuple)):
                return [plain(v) for v in o]
            if isinstance(o, (bool, np.bool_)):
                return bool(o)
            if isinstance(o, (int, np.integer)):
                return int(o)
            if isinstance(o, (float, np.floating)):
                return None if not math.isfinite(o) else round(float(o), 7) if abs(o) > 1e5 else float(f"{o:.10g}")
            return o
        (self.out/"remeasured.json").write_text(json.dumps(plain(dict(what_this_is=what, values=self.values, checks=self.checks, **self.tables)), indent=1, allow_nan=False)+"\n")
        (self.out/"measure.log").write_text("\n".join(self.lines)+"\n")


NAMES.update(planet_radius=r"r_?p(?:lanet)?_(?:r_?)?earth(?:_median)?|rp_re", depth=r"(?:delta|depth)_ld(?:_exact|_finite_disk)?_ppm", inclination=r"inc(?:lination)?(?:_deg)?")


def tell_curves(R, sectors, all_):
    """Noise of each sector, and the transits that were counted."""
    kept = [t for t in all_ if t["state"] == "kept"]
    R.tables["sectors"] = [dict(name=s.name, cadence_s=s.cad*DAY, good_cadences=len(s.t), white_ppm=s.white*1e6, noise_factor=s.beta, noise_factor_of_times=s.beta_time, measured_at=s.sites, polynomial=s.order, file=s.file.name, noise_factor_by_polynomial=getattr(s, "factors", None), depth_scatter_by_polynomial_ppm={q: 1e6*v for q, v in getattr(s, "spreads", {}).items()}) for s in sectors]
    for s in sectors:
        if s.sites >= 12:
            R.add(f"noise_factor_{s.name.replace(' ', '_')}", s.beta, s.beta/math.sqrt(2*s.independent), s.beta/math.sqrt(2*s.independent), "", f"scatter of {s.sites} depths measured without a transit over white noise")
            R.add(f"noise_factor_times_{s.name.replace(' ', '_')}", s.beta_time, s.beta_time/math.sqrt(2*s.independent), s.beta_time/math.sqrt(2*s.independent), "", "the same for mid-times")
        else:
            R.check(f"noise of {s.name}", "NOT DONE", None, s.beta, f"only {s.sites} places without a transit; the largest factor of the other sectors is used")
    for state_ in ("spoiled", "missing"):
        R.add("transits_"+state_, sum(t["state"] == state_ for t in all_), None, None, "",
              f"{state_} windows excluded from the fit and usable count")
    for name, value, how in (("transits_expected", len(all_), "predicted mid-times between the first and last cadence of a sector"), ("transits_used", len(kept), "most of the transit and both sides were observed"),
                             ("transits_watched", len({t["n"] for t in all_ if t.get("watched") and t["state"] not in ("spoiled", "missing")}), "at least half observed, excluding spoiled and missing dips"),
                             ("transits_fitted", sum(t["state"] in ("kept", "half") for t in all_), "in the joint fit: at least half was watched, with light beside"),
                             ("transits_dropped", sum(t["state"] == "dropped" for t in all_), "partly observed, not used"), ("transits_in_gaps", sum(t["state"] == "gap" for t in all_), "no data in transit")):
        R.add(name, value, None, None, "", how)


def odd_even_times(kept, o):
    """Do the odd dips come early and the even ones late? Then two stars go round each other in twice the period on an orbit that is not quite round, and when they are alike their depths show nothing (Twicken et al. 2018, PASP 130, 064502,
    section 3.3: the epochs of the fits to the odd and to the even transits against half of the period). The data validation of Kepler takes the length of a transit as the error of each epoch, so that only shifts of hours can count; here it is the error of the times.
    Asked: time = a + b n, with the even ones later by `shift`, against the same with no shift. With enough strong transits from their own times, and what they scatter beyond their errors around the model with the shift makes the error larger, for other planets pull too.
    Else from the chi-square curves of all, laid on each other. dict(shift, err, sigma, used, how) in days, or None if the light cannot say it."""
    n = np.array([t["n"] for t in kept], float)
    if len(kept) < 4 or min((n % 2 == 1).sum(), (n % 2 == 0).sum()) < 2:    # three numbers are fitted, and with one transit on a side nobody knows whether it is only late itself
        return None
    clear = [t for t in kept if t["timed"] and t["depth"] > 5*t["depth_err"]]    # as for times of their own
    m = np.array([t["n"] for t in clear], float)
    if len(clear) >= 4 and min((m % 2 == 1).sum(), (m % 2 == 0).sum()) >= 2 and len(clear) >= .6*len(kept):
        late = np.array([t["late"]+(o.get("own") or {}).get(t["n"], 0.) for t in clear])
        w = 1/np.array([max((t["late_high"]-t["late_low"])/2, 1/1440) for t in clear])
        X = np.stack([np.ones(len(m)), (m-m.mean())/np.ptp(m), np.where(m % 2 == 0, .5, -.5)], 1)*w[:, None]
        fit_ = np.linalg.lstsq(X, late*w, rcond=None)[0]
        dof = len(m)-3
        more = max(float(((late*w-X@fit_)**2).sum())/dof, 1.)
        err = math.sqrt(np.linalg.inv(X.T@X)[2, 2]*more)
        z = abs(fit_[2])/err
        return dict(shift=float(fit_[2]), err=err, sigma=float(norm.isf(student.sf(z, dof))) if more > 1 else float(z), used=len(clear), how=f"from {len(clear)} transits, scatter {math.sqrt(more):.1f} times errors" if more > 1 else f"from {len(clear)} single transits")
    if o.get("own") or any(d <= 5*e for d, e, _ in (mean([t for t in kept if t["n"] % 2 == q]) for q in (0, 1))):    # each half has to be as clear as one transit that has a time of its own
        return None
    tau = kept[0]["curve"][0]
    grid = np.array([np.interp(tau, *t["curve"]) for t in kept])
    step, rows, end, half = tau[1]-tau[0], np.arange(len(n)), tau[-1], np.where(n % 2 == 0, .5, -.5)
    far = (n-n.mean())/np.ptp(n)*2

    def total(a, b, s):
        at = np.clip((a+b*far+s*half-tau[0])/step, 0, len(tau)-1.000001)
        k = at.astype(int)
        return float((grid[rows, k]*(1-at+k)+grid[rows, k+1]*(at-k)).sum())

    def lowest_at(s, a=0., b=0.):
        """The best even beat for this shift: smaller and smaller steps from the one of the fit."""
        best, size = total(a, b, s), end/4
        while size > step/4:
            other = min(((total(a+x, b+y, s), a+x, b+y) for x, y in ((size, 0), (-size, 0), (0, size), (0, -size), (size, size), (-size, -size), (size, -size), (-size, size)) if abs(a+x)+abs(b+y)+abs(s)/2 <= end), default=(np.inf, a, b))
            if other[0] < best-1e-9:
                best, a, b = other
            else:
                size /= 2
        return best
    tries = np.linspace(-end, end, 2*(len(tau)//4)+1)
    chi = np.array([lowest_at(s) for s in tries])
    at, low, high, parts, edge = valley(tries, chi)
    gain = lowest_at(0.)-chi.min()
    return None if edge else dict(shift=float(at), err=float(max((high-low)/2, tries[1]-tries[0])), sigma=math.sqrt(max(gain, 0.)), used=len(kept), how=f"from {len(kept)} transits laid on each other")


def tell_single(R, kept, all_, o):
    """Depth and time of every transit alone, and what groups of them say."""
    rows = []
    for t in all_:
        row = dict(n=t["n"], sector=t["sector"].name, state=t["state"], expected_bjd=t["expected"], observed_hours=t["seen"]*o["hours"], **({"beside_the_beat_min": 1440*o["own"].get(t["n"], 0.)} if o.get("own") else {}))
        if t.get("reason"):
            row["reason"] = t["reason"]
        elif t["state"] in ("spoiled", "missing"):
            row.update(peer_depth_ppm=t["peer_depth_ppm"], structure_p=t["structure_p"])
        if "depth" in t:
            row.update(depth_ppm=t["depth"]*1e6, depth_err_ppm=t["depth_err"]*1e6, raw_depth_ppm=None if t["raw"] is None else t["raw"]*1e6, late_min=t["late"]*1440, time_bjd=t["expected"]+t["late"], late_from_min=t["late_low"]*1440, late_to_min=t["late_high"]*1440, pieces=t["parts"], timed=t["timed"],
                       late_with_other_polynomials_min=[1440*v for v in t["late_other"]])
        rows.append(row)
    R.tables["transits"] = rows
    if not kept:
        return
    if len(kept) <= 30:
        for t in kept:
            name = f"transit_{t['n']}".replace("-", "minus_")
            R.add(name+"_depth", 1e6*t["depth"], 1e6*t["depth_err"], 1e6*t["depth_err"], "ppm", "this transit alone, at its predicted time")
            if t["timed"]:
                how = "lowest chi-square; 68 per cent range is one piece" if t["parts"] == 1 else f"lowest chi-square; 68 per cent range spans {t['parts']} separate pieces"
                R.add(name+"_time", t["expected"]+t["late"], t["late"]-t["late_low"], t["late_high"]-t["late"], "BJD_TDB", how)
                R.add(name+"_late", 1440*t["late"], 1440*(t["late"]-t["late_low"]), 1440*(t["late_high"]-t["late"]), "min", "observed minus predicted time, same measurement")
            else:
                R.check(f"time of transit {t['n']}", "NOT DONE", None, None, "its chi-square stays within 1 of the lowest up to the edge of the range: alone it has no time")
    elif not all(t["timed"] for t in kept):
        R.check("transits with a time of their own", "NOT DONE", None, None, f"{sum(not t['timed'] for t in kept)} of {len(kept)} transits are too shallow to have a time of their own")
    m, e, c = mean(kept)
    R.add("depth_mean", 1e6*m, 1e6*e, 1e6*e, "ppm", "weighted mean of single transits, shape held at the joint fit")
    if o.get("looks"):
        R.add("signal_to_noise", less(m/e, o["looks"]), None, None, "sigma", f"depth over its error, less what {o['looks']} tried lengths find by chance")
    if len(kept) > 1:
        R.add("depth_scatter_probability", chi2_law.sf(c, len(kept)-1), None, None, "", "chance of this scatter among single depths, chi-square")
    odd, even = ([t for t in kept if t["n"] % 2 == q] for q in (1, 0))
    if odd and even:
        (a, ea, _), (b, eb, _) = mean(odd), mean(even)
        R.add("depth_odd", 1e6*a, 1e6*ea, 1e6*ea, "ppm", f"{len(odd)} transits with odd number"), R.add("depth_even", 1e6*b, 1e6*eb, 1e6*eb, "ppm", f"{len(even)} transits with even number")
        R.add("odd_minus_even", 1e6*(a-b), 1e6*math.hypot(ea, eb), 1e6*math.hypot(ea, eb), "ppm", "difference, with the noise of each sector")
        R.add("odd_even_sigma", abs(a-b)/math.hypot(ea, eb), None, None, "sigma", "size of the difference over its error")
    else:
        R.check("odd against even transits", "NOT DONE", None, None, f"{len(odd)} odd and {len(even)} even transits")
    apart = odd_even_times(kept, o)
    if apart:
        R.add("odd_even_shift", 1440*apart["shift"], 1440*apart["err"], 1440*apart["err"], "min", "how much later the even transits come, "+apart["how"])
        R.add("odd_even_times_sigma", apart["sigma"], None, None, "sigma", "one shift between odd and even transits against none")
    sets = [(s, [t for t in kept if t["sector"] is s]) for s in dict.fromkeys(t["sector"] for t in kept)]
    if len(sets) > 1:
        each = [dict(zip(("depth", "depth_err"), mean(r)[:2]), name=s.name) for s, r in sets]
        for r in each:
            R.add(f"depth_{r['name'].replace(' ', '_')}", 1e6*r["depth"], 1e6*r["depth_err"], 1e6*r["depth_err"], "ppm", "weighted mean of the transits of this sector")
        c = mean(each)[2]
        R.add("sectors_agree_probability", chi2_law.sf(c, len(each)-1), None, None, "", "chance of this scatter among sectors, chi-square")


def fold(kept, o):
    """All transits on top of each other, for a figure: means of equal steps with their errors, and the model as the telescope sees it. The trend of each transit is fitted together with its depth, so it takes nothing of the transit."""
    hours, flux, weight = [], [], []
    for t in kept:
        sec = t["sector"]
        i, x, q, y = window(t, o)
        m = shape(x, sec.cad, o)
        m = m[0] if m.ndim > 1 else m
        r = y+t["depth"]*m
        hours.append(x*24), flux.append(y-(r@q)@q.T), weight.append(np.full(len(x), 1/(sec.white*sec.beta)**2))
    hours, flux, weight = map(np.concatenate, (hours, flux, weight))
    cad = np.median([t["sector"].cad for t in kept])*24
    step = max(cad, next(s for s in (1/30, 1/12, 1/6, .25, .5, 1., 2., 4.) if s >= o["hours"]/16))
    at = np.round(hours/step).astype(int)
    rows = []
    for b in np.unique(at):
        k = at == b
        rows.append((np.average(hours[k], weights=weight[k]), 1e6*np.average(flux[k], weights=weight[k]), 1e6/math.sqrt(weight[k].sum()), int(k.sum())))
    # At the outermost steps only a few transits have data, and one bad point there would set the scale of the figure. The table ends where a quarter of the usual number is left.
    enough = np.array([r[3] for r in rows]) >= .25*np.median([r[3] for r in rows])
    first, last = int(enough.argmax()), len(rows)-int(enough[::-1].argmax())
    rows = rows[first:last]
    x = np.linspace(rows[0][0], rows[-1][0], 401)
    m = shape(x/24, cad/24, o)
    return rows, list(zip(x, -1e6*middle(o)*(m[0] if m.ndim > 1 else m)))


def tell_fold(R, kept, o):
    """Two small tables that a figure of the paper is drawn from."""
    rows, model = fold(kept, o)
    for name, head, some in (("remeasured_fold.csv", ("hours", "flux_ppm", "err_ppm", "points"), rows), ("remeasured_model.csv", ("hours", "flux_ppm"), model)):
        with (R.out/name).open("w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(head)
            out.writerows([f"{v:.6g}" for v in r] for r in some)


def tell_raw(R, kept):
    """The depth in the two versions of the light curve. If they disagree, one of the corrections has eaten or made a part of the transit."""
    second, first = next((t["sector"].pair for t in kept if t["sector"].pair), (None, None))    # a light curve of QLP has only one version, and the others can still be asked
    need(second, "there is only one version of the light curve")
    m, e, _ = raw_against_corrected(kept)
    R.add("raw_minus_corrected", 1e6*m, 1e6*e, 1e6*e, "ppm", f"depth in {second} minus depth in {first}"+(", neighbours' light taken out" if second == "SAP" else ""))
    R.add("raw_minus_corrected_sigma", abs(m)/e, None, None, "sigma", "size of the difference over its error")
    if second == "K2SFF":
        both = [t for t in kept if t["raw"] is not None]
        deep = mean(both)[0]
        R.check("depth in EVEREST against K2SFF", "DIFFERS" if abs(m) > 3*e else "OK", None, dict(everest_ppm=1e6*deep, k2sff_ppm=1e6*(deep+m), difference_err_ppm=1e6*e),
                f"{1e6*deep:.0f} ppm in EVEREST and {1e6*(deep+m):.0f} in K2SFF for the same {len(both)} transits, {abs(m)/e:.1f} sigma apart"+(f". {'EVEREST' if m > 0 else 'K2SFF'} may have taken a part of the transit for noise of the telescope, or the other one has added to it: the depth is not better known than this" if abs(m) > 3*e else ""))


def tell_other(R, kept, rows, tel, other):
    """The depth that another telescope sees with the same shape."""
    (a, ea, _), (b, eb, _) = mean(kept), mean(rows)
    R.add(f"depth_{other}", 1e6*b, 1e6*eb, 1e6*eb, "ppm", f"weighted mean of {len(rows)} transits, shape held at the joint fit")
    off = abs(a-b)/math.hypot(ea, eb)
    R.check(f"depth in {other} against {tel}", "DIFFERS" if off > 3 else "OK", None, {tel: 1e6*a, other: 1e6*b}, f"{1e6*a:.0f} +- {1e6*ea:.0f} ppm in {tel} and {1e6*b:.0f} +- {1e6*eb:.0f} ppm in {other}, {off:.1f} sigma apart")


def tell_times(R, files, kept, o, saved):
    """Saved times of single transits beside the new ones, in one line. A saved error that is larger than the measured one is on the safe side."""
    rows = []
    for t in kept:
        old = None
        for name, f in files.items():
            for row in dictionaries(f):
                late = next((number(row[k]) for k in ("omc_min", "oc_min", "o_minus_c_min") if number(row.get(k)) is not None), None)
                line = next((number(v)+(0 if number(v) > 2.4e6 else 2454833 if "bkjd" in k.lower() else 2457000) for k, v in row.items() if re.search(r"(?i)(?:lin(?:ear)?|pred(?:icted)?)_b[tk]?jd", k) and number(v)), None)
                n = next((number(row[k]) for k in ("epoch", "epoch_k", "n") if number(row.get(k)) is not None), None)
                line = line if line else saved[1]+n*saved[0] if n is not None else math.inf
                if late is not None and abs(line-t["expected"]) < .25*o["period"]:    # by its time, for files count transits from different ones
                    old = line+late/1440, error_in_minutes(row), f"{name} {late:+.2f} min"
        if old and t["timed"]:
            new, err = t["expected"]+t["late"], (t["late_high"]-t["late_low"])/2
            inside, ratio = t["late_low"] <= old[0]-t["expected"] <= t["late_high"], old[1]/1440/err if old[1] else None
            rows.append(dict(n=t["n"], inside=inside, bad=not inside or ratio is not None and ratio < 1/1.5, ratio=ratio, saved=dict(value=old[0], err_min=old[1], place=old[2]), here=dict(value=new, err_min=err*1440),
                             why=f"transit {t['n']} is saved {1440*(old[0]-t['expected']):+.1f} min from the new prediction, lowest chi-square at {1440*t['late']:+.1f} min, 68 per cent from {1440*t['late_low']:+.1f} to {1440*t['late_high']:+.1f}"+("" if inside else ", the saved time is outside")+(f", the saved error is {ratio:.2f} times this one" if ratio else "")))
    if not rows:
        return
    bad, ratios = [q for q in rows if q["bad"]], [q["ratio"] for q in rows if q["ratio"]]
    why = f"{len(bad)} of {len(rows)} saved times are outside the 68 per cent range or have an error less than two thirds of the measured one"+(f"; the saved errors are {min(ratios):.2f} to {max(ratios):.2f} times these" if ratios else "")
    # A third of them may be outside by chance, and one odd time among many says nothing.
    out, small = sum(not q["inside"] for q in rows), sum(q["ratio"] is not None and q["ratio"] < 1/1.5 for q in rows)
    R.check("times of single transits", "DIFFERS" if out > .32*len(rows)+2*math.sqrt(.22*len(rows)) or small > .25*len(rows) else "OK", [q["saved"] for q in rows], [q["here"] for q in rows], "; ".join([why]+[q["why"] for q in bad[:6]]))


def error_in_minutes(row):
    """The saved error of one mid-time. Of several the largest counts, for that is the one enlarged by slow noise. The unit stands in the name."""
    found = [(k.lower(), number(v)) for k, v in row.items() if re.search(r"(?i)err|sig|halfwidth", k) and not re.search(r"(?i)depth|ppm|chi|scale|(?:oc|omc|z|n)_sig(?:ma)?$|_(?:hi|lo)_1sig", k) and number(v)]
    return max((abs(v) for k, v in found if k.endswith("_min")), default=None) or max((1440*abs(v) for k, v in found if re.search(r"_(?:d|days|bjd|btjd|bkjd)$", k)), default=None)


def dictionaries(o):
    if isinstance(o, dict):
        yield o
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        yield from dictionaries(v)


def tell_joint(R, fits_, o, files, host, saved):
    """The joint fit in numbers, and its chain."""
    main = fits_.get(False) or fits_[True]
    s, free = beside_the_star(samples(main, o), host), samples(fits_[True], o)
    held = np.ptp(s["period"]) == 0    # one transit gives no period. It was held in the fit, and an error of 0 would say that it is known for certain: TIC 233056078.01 stood there with 333.9189 +- 0 days, and has 333.90
    if held:
        P, err = float(s["period"][0]), o.get("period_err")
        R.check("period from one transit", "NOT DONE", None, P, f"one transit gives no period, so the listed {P:.10g} days were held. "+(f"Their error of {err:.2g} days is that of the list" if err else "No list says how well they are known, so they stand here without an error, and no later transit is predicted"))
        if err:
            s["period"] = P+err*np.random.default_rng(29).normal(size=len(s["k"]))
        else:
            s["period_unknown"] = True
    if main[0].free and "mass" in s:
        R.check("star and transit in one fit", "DIFFERS", None, None, "on a circular orbit the length of the transit asks for another density than the star has. The orbit may be stretched, or the star is not as it was measured. The transit was fitted without the star, and the star was left as it is")
    for free_, fit in fits_.items():
        if not settled_fit(*fit[2:], free_ and len(fits_) > 1):
            R.check(f"convergence of the joint fit{' with free density' if free_ else ''}", "NOT DONE", None, dict(rhat=fit[2], effective=fit[3]), "the four groups of walkers do not agree yet: do not use these values")
    how = "joint fit, circular orbit, density of the star as prior" if not main[0].free else "joint fit without the star, which contradicts a circular orbit" if "mass" in s else "joint fit, no star known, all densities allowed"
    for name, key, unit in (("period", "period", "d"), ("epoch", "epoch", "BJD_TDB"), ("depth", "depth", "ppm"), ("duration", "hours", "h"), ("radius_ratio", "k", ""), ("impact_parameter", "b", ""), ("orbit_over_star", "a", ""), ("inclination", "inclination", "deg")):
        if key == "period" and held:
            R.add(name, P, err, err, unit, "as listed, with the error of the list" if err else "as listed, without an error")
        else:
            R.spread(name, s[key], unit, how)
    R.spread("radius_ratio_free_density", free["k"], "", "joint fit without the star, density free, circular orbit, not grazing")
    R.spread("stellar_density_from_transit", free["density"], "g/cm3", "joint fit without the star, density free, circular orbit, not grazing")
    if np.ptp(s["period"]) > 0:
        R.add("period_epoch_correlation", np.corrcoef(s["period"], s["epoch"])[0, 1], None, None, "", "of period and epoch in the chain"), R.add("period_epoch_covariance", np.cov(s["period"], s["epoch"]-o["epoch"])[0, 1], None, None, "d2", "of period and epoch in the chain")
    R.add("samples_used", len(main[1]), None, None, "", "samples of all four groups after the burn-in"), R.add("largest_rhat", main[2], None, None, "", "largest split R-hat of all parameters, four groups"), R.add("smallest_effective_sample", main[3], None, None, "", "smallest of all parameters, four groups together")
    keep = np.random.default_rng(5).choice(len(s["k"]), min(10000, len(s["k"])), replace=False)
    names = [("period_d", "period"), ("epoch_bjd", "epoch"), ("radius_ratio", "k"), ("impact_parameter", "b"), ("orbit_over_star", "a"), ("duration_h", "hours"), ("depth_ppm", "depth"), ("u1", "u1"), ("u2", "u2")]+[(f"{q}_star", q) for q in ("mass", "radius") if q in s]
    with (R.out/"remeasured_chain.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow([n for n, _ in names])
        out.writerows([f"{s[k][i]:.10g}" if k != "epoch" else f"{s[k][i]:.8f}" for _, k in names] for i in keep)
    for what, name, unit in (("period", "period", "d"), ("epoch", "epoch", "BJD_TDB"), ("hours", "duration", "h"), ("k", "radius_ratio", ""), ("b", "impact_parameter", ""), ("a", "orbit_over_star", "")):
        v = R.values[name]
        unlike = o.get("unused") if what in ("period", "epoch") else "This fit does not know the density of the star, that of the analysis perhaps did" if main[0].free and what in ("k", "b", "a") else None
        R.against(name.replace("_", " "), saved.get(what), v["value"], 0. if what == "period" and held else (v["err_minus"]+v["err_plus"])/2, unit, unlike)
    old = R.part("saved depth", lambda: pick(files, "depth", FIT, must=False))
    R.against("depth at the middle", old, R.values["depth"]["value"], (R.values["depth"]["err_minus"]+R.values["depth"]["err_plus"])/2, "ppm")
    if host.get("mass") and host.get("radius") and host["mass"][1] and host["radius"][1]:
        star = 1.41*host["mass"][0]/host["radius"][0]**3
        low, high = np.percentile(free["density"], [2.3, 97.7])
        R.add("stellar_density_from_transit_low", low, None, None, "g/cm3", "2.3 per cent of the samples lie below"), R.add("stellar_density_from_transit_high", high, None, None, "g/cm3", "2.3 per cent of the samples lie above")
        R.check("density of the star against the transit", "OK" if low < star < high else "DIFFERS", star, R.values["stellar_density_from_transit"]["value"], f"the transit alone allows {low:.3g} to {high:.3g} g/cm3 (95 per cent), the star has {star:.3g}")
    return s


def tell_future(R, s, dates, left=None, seen=(), beside=0.):
    """The next transit after each date. While several periods fit, the likeliest one is used, each prediction says so, and its error holds how far the planet may be beside its beat."""
    if left and len(left) > 1:
        P, (first, e1), (last, e2) = min(left), seen[0], seen[-1]
        for bjd in dates:
            n, turns = math.ceil((bjd-last)/P), round((last-first)/P)
            e = math.hypot(e2*(1+n/turns), e1*n/turns, beside)
            how = f"with {P:.2f} days, the likeliest of {len(left)} periods that fit; counted from the last"
            R.add(f"transit_{n}_predicted", last+n*P, e, e, "BJD_TDB", how), R.add(f"transit_{n}_predicted_error", 1440*e, None, None, "min", how)
            R.say(f"if the period is {P:.2f} d, one of {len(left)} that fit: a transit at BJD {last+n*P:.3f} +- {1440*e:.0f} min")
        return
    need(not s.get("period_unknown"), "one transit was seen, and no list says how well the period is known")
    for bjd in dates:
        n = math.ceil((bjd-np.median(s["epoch"]))/np.median(s["period"]))
        t, e = predict(s, n)
        naive = math.hypot(np.std(s["epoch"]), n*np.std(s["period"]))
        R.add(f"transit_{n}_predicted", t, e, e, "BJD_TDB", "from the chain, with the correlation of period and epoch")
        R.add(f"transit_{n}_predicted_error", 1440*e, None, None, "min", "from the chain, with the correlation of period and epoch")
        R.say(f"transit {n} at BJD {t:.4f} +- {1440*e:.1f} min; without the correlation it would be {1440*naive:.1f} min")


def tell_derived(R, s, host, files):
    d = derived(s, host)
    light = "from the luminosity of the star, which is known best" if from_luminosity(host) else "from radius and temperature of the star; its luminosity was made from them" if host.get("lum") else "from radius and temperature of the star; no luminosity is saved"
    for name, unit in (("star_radius", "R_sun"), ("star_mass", "M_sun"), ("star_density", "g/cm3")):
        R.spread(name, d["star"][name], unit, "the star as the joint fit has it, belongs to radius ratio and a/R*")
    if from_luminosity(host):
        # The fit may move the star a little, its measured light does not follow. Both values are right for their star, and a paper has to say which star it means.
        light = "from the star's luminosity, known best, not from the fitted star"
        for name, unit in (("insolation", "S_earth"), ("temperature", "K"), ("tsm", ""), ("esm", "")):
            if name in d["by_radius"] and np.isfinite(d["by_radius"][name]).all():
                R.spread(name+"_fitted_star", d["by_radius"][name], unit, "with radius and a/R* of the fitted star, not with its luminosity")
    for name, unit, how in (("planet_radius", "R_earth", "joint fit with the radius of the star, sample by sample"), ("orbit_au", "AU", "Kepler's third law with the mass of the star, sample by sample"), ("insolation", "S_earth", light),
                            ("temperature", "K", light), ("planet_mass", "M_earth", "mean relation of Chen and Kipping, after Kempton; its scatter not included"), ("velocity", "m/s", "from the predicted mass, circular orbit"),
                            ("tsm", "", "Kempton 2018 with the predicted mass"), ("esm", "", "Kempton 2018 at 7.5 micron")):
        if name in d and np.isfinite(d[name]).all():
            R.spread(name, d[name], unit, how)
        else:
            R.check(name, "NOT DONE", None, None, {"tsm": "no J magnitude, or the radius is above ten Earth radii", "esm": "no K magnitude"}.get(name, "outside the range of the mass relation"))
    factors = d.get("tsm_factors", [])
    if factors:
        R.add("tsm_scale_factor", factors[0], None, None, "", "Kempton 2018 table 1 at the median radius")
        for f in factors[1:]:
            R.add("tsm_across_the_boundary", R.values["tsm"]["value"]*f/factors[0], None, None, "", f"with the factor {f}, which the radius allows within its error")
    old = R.part("saved planet radius", lambda: pick(files, "planet_radius", FIT, must=False))
    v = R.values["planet_radius"]
    R.against("planet radius", old, v["value"], (v["err_minus"]+v["err_plus"])/2, v["unit"])


def tell_formulas(R, s, host, files, all_files, saved):
    """One line for each meaning, whatever number of values was saved for it."""
    need(all(host.get(k) for k in ("mass", "radius", "teff")) and saved.get("period"), "the star or the period of the analysis is not known")
    old, tilt = (R.part(f"saved {w.replace('_', ' ')}", lambda w=w: pick(files, w, FIT, must=False)) for w in ("planet_radius", "inclination"))
    own = {k: host[k][0] for k in ("mass", "radius", "teff", "lum", "jmag", "kmag") if host.get(k)}
    own["star"] = dict(own, lum_err=host["lum"][1]/host["lum"][0] if host.get("lum") and host["lum"][1] else None)
    own["mass_err"] = host["mass"][1]
    for w in ("mass", "radius", "teff"):    # a fit that also moves the star works its values out with the star that comes out of it
        try:
            fitted = pick(files, w, FIT[:2], must=False)
        except ValueError:
            fitted = None
        own[w] = fitted[0] if fitted else own[w]
    own.update(radius_err=old and old[1], a=saved["a"][0] if saved.get("a") else None, period=saved["period"][0], inclination=tilt[0] if tilt else 90., by_light=bool(host["teff"][1] and host["radius"][1] and from_luminosity(host)))
    need(old or saved.get("k"), "no radius of the planet is saved")
    own["planet_radius"] = old[0] if old else saved["k"][0]*host["radius"][0]*RSUN/REARTH
    masses = [v for name, o in all_files.items() for p, v, _, _ in leaves(o) if re.fullmatch(FORMULAS["planet_mass"], p[-1].lower()) and not re.search(NOT_THESE, ".".join(p[:-1])) and v > 0]
    own["saved_masses"] = list({f"{v:.3g}": v for v in masses}.values())[:8]
    groups = {}
    for what, *rest in formulas(all_files, own, R.values if s else {}):
        groups.setdefault(what, []).append(rest)
    text = f"planet {own['planet_radius']:.4g} Earth radii, period {own['period']:.6g} d, star {own['mass']:.4g} Msun, {own['radius']:.4g} Rsun, {own['teff']:.0f} K"
    for what, rows in groups.items():
        bad = [r for r in rows if r[0] != "OK"]
        ends = [r[1]["place"].split(" ", 1)[1].split(".") for r in rows]
        name = lambda r: r[1]["place"].split(".")[-1] if len({e[-1] for e in ends}) == len(ends) else ".".join(r[1]["place"].split(" ", 1)[1].split(".")[-2:])
        why = "; ".join(f"{name(r)}: {r[3]}" for r in bad or rows[:1])
        why += "" if len(rows) == 1 else f". {len(rows)} values are saved, {len(rows)-len(bad)} of them follow from the formula" if bad else f". All {len(rows)} saved values follow from the formula: {', '.join(map(name, rows))}"
        R.check(f"{what.replace('_', ' ')} by its formula", "DIFFERS" if any(r[0] == "DIFFERS" for r in rows) else "NOT DONE" if bad else "OK", [r[1] for r in rows], [r[2] for r in rows], f"{why} (numbers of the analysis: {text})")


def tell_eclipse(R, e, files, o, pool):
    R.add("eclipse_strongest_depth", e["depth"], e["error"], e["error"], "ppm", "strongest dip outside transit, corrected for what the baseline takes"), R.add("eclipse_strongest_phase", e["phase"], None, None, "", "phase of the strongest dip")
    R.add("eclipse_strongest_length", e["length"], None, None, "transit durations", "length of the strongest dip"), R.add("eclipse_strongest_sigma", e["snr"], None, None, "sigma", "depth over error, noise of each sector included")
    R.add("eclipse_orbits", e["orbits"], None, None, "", "orbits with data that the search could turn one by one")
    c = e["carried"]
    R.add("eclipse_strongest_orbits", c["orbits"], None, None, "", "orbits with data at the phase of the strongest dip"), R.add("eclipse_strongest_orbit_share", c["share"], None, None, "", "part of that dip that comes from its strongest orbit alone")
    R.add("eclipse_left_without_one", c["left"][0], None, None, "sigma", "the same dip without its strongest orbit"), R.add("eclipse_left_without_two", c["left"][1], None, None, "sigma", "the same dip without its two strongest orbits")
    R.add("eclipse_carried_by", c["by"] or 0, None, None, "orbits", "so few orbits make that dip, and the others lack it; 0: none")
    R.add("eclipse_trials", e["tries"], None, None, "", "random shifts including the last look")
    for bound in ("low", "high"):
        R.add("eclipse_chance_"+bound, e["chance_"+bound], None, None, "",
              "exact binomial bound with Gandy spending across all looks")
    R.add("eclipse_chance", e["chance"], None, None, "", f"share of {e['tries']} searches of shifted noise with a stronger dip"), R.add("eclipse_threshold_95", e["threshold"], None, None, "sigma", "95 per cent of searches of shifted noise stay below")
    R.add("eclipse_e_max", e["e_max"], None, None, "", "eccentricity bound from period and contact")
    if e["half_depth"] is not None:
        R.add("eclipse_depth_phase_half", e["half_depth"], e["half_error"], e["half_error"], "ppm", "one transit long, corrected for what the baseline takes"), R.add("eclipse_limit_phase_half", e["half_limit"], None, None, "ppm", "3 sigma above the depth at 0.5, or above zero if negative")
    if e["half_survives"] is not None:
        R.add("eclipse_survives_detrending", e["half_survives"], None, None, "", "share of an injected eclipse that is left at phase 0.5")
    R.add("eclipse_strongest_survives_detrending", e["survives"], None, None, "", "share of an injected eclipse left at the strongest dip")
    R.add("eclipse_step", e["step"], None, None, "shortest boxes", "step in phase over the shortest box")
    R.tables["eclipse_noise_factors"] = e["beta"]
    old = saved_eclipse(files)
    if not old:
        R.check("eclipse search of the analysis", "NOT DONE", None, None, "no saved search for an eclipse was recognised")
        return
    here = dict(phase=e["phase"], depth_ppm=e["depth"], sigma=e["snr"], chance=e["chance"], threshold=e["threshold"])
    if old.get("depth") is not None:
        near = abs((old["phase"]-e["phase"]+.5) % 1-.5) < max(e["lengths"])*o["hours"]/24/o["period"]
        quiet_ = e["chance"] > .05 and old["depth"] < e["threshold"]*e["error"]
        R.check("strongest dip outside transit", "OK" if near and abs(old["depth"]-e["depth"]) < 1.5*e["error"] or quiet_ else "DIFFERS", old, here,
                f"saved {old['depth']:.0f} ppm at phase {old['phase']:.3f}, here {e['depth']:.0f} +- {e['error']:.0f} ppm at {e['phase']:.3f} with a chance of {e['chance']:.2f}"+("; noise makes such dips anywhere" if quiet_ else ""))
    if old.get("threshold"):
        off, blind = old["threshold"]/e["threshold"], False
        why = f"95 per cent of the searches of noise stay below {old['threshold']:.2f} in the analysis and below {e['threshold']:.2f} here"
        if off < 1/1.3:
            why += "; a lower threshold is on the safe side, and other lengths and steps of the search give another one"
        elif off > 1.3:    # too high a threshold hides an eclipse
            cause, blind = cause_of_threshold(e["search"], old["threshold"], pool)
            why += cause
        R.check("threshold of the eclipse search", "DIFFERS" if blind else "OK" if 1/1.3 <= off <= 1.3 else "NOT DONE", old, here, why)
    if old.get("chance") is not None:
        a, b = max(old["chance"], 1e-3), max(e["chance"], 1e-3)
        R.check("chance of the strongest dip", "OK" if 1/3 <= a/b <= 3 or min(a, b) > .05 else "DIFFERS", old, here, f"noise alone gives such a dip in {100*a:.3g} per cent of the searches of the analysis and in {100*b:.3g} per cent here"+("; for both the dip is noise" if min(a, b) > .05 else ""))


def cause_of_threshold(search, saved, pool):
    """Tries the known mistakes in a null and says which one gives the saved threshold."""
    ways = ((True, False, "errors without the noise factors"), (False, True, "shifting residuals across sectors while the weights stay"), (True, True, "shifting residuals across sectors while the weights stay, with errors without the noise factors"))
    got = []
    for white, mixed, name in ways:
        v = float(np.percentile(np.concatenate(pool(null, [(search, 500+k, 40, white, mixed) for k in range(6)])), 95))
        got.append((abs(math.log(v/saved)), name, v))
    best = min(got)
    if best[0] < math.log(1.2):
        return f"; {best[1]} reproduces it ({best[2]:.1f})", True
    return "; none of the known mistakes reproduces it: "+", ".join(f"{name} gives {v:.1f}" for _, name, v in got)+". It may be another kind of search", False


def saved_eclipse(files):
    """The strongest dip, the 95 per cent threshold and the chance of the saved search, under whatever names."""
    out = {}
    for name, f in files.items():
        for place, row in placed(f):
            if not re.search(r"(?i)second|eclips|full_phase|adv016", place):
                continue
            for start_, last in (("", place.split(".")[-1]), ("max_snr_", "best")):    # a row of its own, or fields with a common beginning
                get = lambda *names: next((number(row[start_+k]) for k in names if number(row.get(start_+k)) is not None), None)
                phase_, deep = get("phase"), get("depth_ppm")
                if phase_ is not None and deep is not None and "depth" not in out and re.search(r"(?i)best|max|strong|peak", last):
                    out.update(phase=phase_, depth=deep, err=get("err_ppm", "depth_err_ppm", "err_emp_ppm", "err_white_ppm"), sigma=get("snr", "snr_emp", "snr_white", "observed"), place=f"{name} {place}")
            for k, v in row.items():
                if number(v) is not None and re.search(r"95", k) and re.search(r"(?i)null.*snr", f"{place}.{k}") and "threshold" not in out:
                    out["threshold"] = number(v)
            chances = [k for k, v in row.items() if number(v) is not None and re.fullmatch(r"(?i)p_emp\w*|p_value\w*|empirical_p\w*", k) and not re.search(r"(?i)_bin", k)]
            if chances and "chance" not in out:
                out["chance"] = number(row[max(chances, key=lambda k: "global" in k)])
    return out


def placed(o, at=""):
    if isinstance(o, dict):
        yield at, o
    for k, v in o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ():
        yield from placed(v, f"{at}.{k}")


DEPTH_WORDS = r"_?(?:depth|ppm|err|error|beta|emp)(?=_|$)"


def saved_depths(files):
    """Saved depths with an error, each with what it is of: a transit (by number or time), odd, even, a sector, or all together."""
    for name, f in files.items():
        for place, row in placed(f):
            if re.search(r"(?i)second|eclips|full_phase|adv016|mod_?4|loto|loso|season|holdout|split|half|gap|inject|neigh|harmon|dr25|tpf|prf|check|null", place):
                continue
            last = place.split(".")[-1]
            for k, v in row.items():
                if not re.search(r"(?i)depth", k) or re.search(r"(?i)err|scatter|sem|ratio|sap", re.sub(r"(?i)pdc_?sap", "", k)) or number(v) is None:
                    continue
                mark = re.sub(DEPTH_WORDS, "", k.lower())
                errs = {q: number(w) for q, w in row.items() if re.search(r"(?i)err", q) and "ppm" in q.lower() and number(w) and re.sub(DEPTH_WORDS, "", q.lower()) == mark}
                if not errs:
                    continue
                who = mark if mark in ("odd", "even") else last.lower() if last.lower() in ("odd", "even") else None
                no, n = row.get("sector", row.get("quarter")), next((number(row[q]) for q in ("epoch", "epoch_k", "n") if number(row.get(q)) is not None), None)
                when = next((number(w)+(0 if number(w) > 2.4e6 else 2454833 if "bkjd" in q else 2457000) for q, w in row.items() if re.search(r"(?i)^t_?c.*(?:bjd|bkjd|btjd)", q) and number(w)), None)
                if who is None and (n is not None or when is not None):
                    who = "transit"
                elif who is None and re.fullmatch(r"[SQC]\d+", last):
                    who, no = "sector", int(last[1:])
                elif who is None and re.fullmatch(r"(?i)|pdc|pdcsap|box|all|weighted_core|mean|combined", mark) and (mark or re.search(r"(?i)comb|all|box|recovery", last)):
                    who = "all"
                if who:    # an error that was enlarged by the noise is the one that counts
                    yield dict(who=who, n=n, when=when, no=no, depth=number(v), err=max(errs.values()), larger=max((number(w) for q, w in row.items() if re.search(r"(?i)(?:emp|beta).*err|err.*(?:emp|beta)", q) and number(w)), default=None), place=f"{name} {place}.{k}")


def known(rows):
    """How well the measured error of a mean depth is known, as a share of it. A noise factor comes from a limited number of independent places."""
    parts = {}
    for t in rows:
        sec = t["sector"]
        parts.setdefault(id(sec), [getattr(sec, "independent", 12), 0.])[1] += t["depth_err"]**-2
    whole = sum(w for _, w in parts.values())
    return math.sqrt(sum((w/whole)**2/(2*max(n, 2)) for n, w in parts.values()))


def tell_depths(R, files, everyone, o, tel):
    """The errors of the saved depths beside the ones measured here. An error that is more than 15 per cent too small gives a signal strength that the data do not have."""
    e = lambda rows: mean(rows)[:2] if rows else None
    of = lambda place: "TESS" if re.search(r"(?i)tess", place) and tel != "TESS" else tel    # a depth that the file names after another telescope is held against that one
    # Such depths are means over the transit, those of this program are at its middle. The mean of the shape turns one into the other.
    x = np.linspace(-.45, .45, 91)*o["hours"]/24
    flat, groups = float(shape(x, min(t["sector"].cad for t in everyone if t["sector"].telescope == tel), o).mean()), {}
    for d in saved_depths(files):
        kept = [t for t in everyone if t["sector"].telescope == of(d["place"])]
        if d["who"] == "transit":
            rows = [t for t in kept if (abs(t["expected"]-d["when"]) < .25*o["period"] if d["when"] else t["n"] == d["n"])]
        elif d["who"] == "sector":
            rows = [t for t in kept if t["sector"].no == d["no"]]
        else:
            rows = [t for t in kept if d["who"] == "all" or t["n"] % 2 == (d["who"] == "odd")]
        here = e(rows)
        if here:
            groups.setdefault({"transit": "single depths", "sector": "depths of sectors", "all": "combined depth", "odd": "depth of odd transits", "even": "depth of even transits"}[d["who"]], []).append((d, 1e6*here[0]*flat, 1e6*here[1]*flat, rows[0], known(rows)))
    if not groups:
        R.check("errors of the saved depths", "NOT DONE", None, None, "no saved depth with an error was recognised")
    for what, rows in groups.items():
        good = [max(d["err"], d["larger"] or 0) if what == "combined depth" else d["err"] for d, *_ in rows]
        ratio = [g/err for g, (_, _, err, _, _) in zip(good, rows)]
        low = [k for k, q in enumerate(ratio) if q < min(.85, 1-2*rows[k][4])]    # too small by more than the measured error itself is uncertain
        d, v, err, t, _ = rows[int(np.argmin(ratio))]
        name = f"transit {t['n']}" if d["who"] == "transit" else t["sector"].name if d["who"] == "sector" else d["who"]
        why = f"the saved error of {name} is {d['err']:.3g} ppm ({d['depth']/d['err']:.1f} sigma), measured is {err:.3g} ppm ({v/err:.1f} sigma)"
        if len(rows) > 1:
            why = f"{len(low)} of {len(rows)} saved errors are more than 15 per cent too small and by more than the measured ones are uncertain, the saved ones are {min(ratio):.2f} to {max(ratio):.2f} times these; "+why
        elif not low and d["larger"] and d["err"] < .85*err:
            why += f"; the analysis also gives {d['larger']:.3g} ppm from the scatter of the data, which agrees"
        why += f" (all as means over the transit, {flat:.2f} of the depth at its middle)"
        R.check(f"errors of the {what}" if len(rows) > 1 else f"error of the {what}", "DIFFERS" if len(low) > .1*len(rows) else "OK", [dict(value=d_["depth"], err=d_["err"], place=d_["place"]) for d_, *_ in rows], [dict(value=v_, err=e_) for _, v_, e_, *_ in rows], why)


def tell_noise(R, files, sectors, kept, tel):
    """The one noise factor that the analysis used beside the one of each sector."""
    pattern = r"(?:k2_|tess_)?(?:pont06_)?beta_(?:eff|red)(?:_adopted\w*|_tempering|_nullbox)?|red_noise_beta"
    found = [(v, f"{n} {'.'.join(p)}") for n in sorted(files, key=lambda n: not n.startswith("step3")) for p, v, _, _ in leaves(files[n]) if re.fullmatch(pattern, p[-1].lower()) and not re.search(r"(?i)free|run_b|null|(?<!com)bin", ".".join(p[:-1])) and not re.search("k2_" if tel == "TESS" else "tess", ".".join(p).lower())]
    need(found, "no saved noise factor was recognised")
    v, place = found[0]
    used = [s for s in sectors if any(t["sector"] is s for t in kept) and s.sites >= 12]
    need(used, "no sector with a transit and a measured noise")
    low = [s for s in used if v < s.beta*min(.85, 1-2/math.sqrt(2*s.independent))]
    why = f"one factor of {v:.3g} was used; measured for a depth are "+", ".join(f"{s.beta:.2f} ({s.name})" for s in (used if len(used) < 7 else sorted(used, key=lambda s: -s.beta)[:4]))
    if low:
        why += f". It is too small for {', '.join(s.name for s in low)}, so a depth from there has too small an error"
    elif v > 1.15*max(s.beta for s in used):
        same_ = [s.name for s in used if any(.87 < q/v < 1.15 for q in s.factors.values())]
        why += ". It is larger than needed"+(f"; with a polynomial of another order this program finds it too ({', '.join(same_)})" if same_ else "")
    R.check("noise factor of the analysis", "DIFFERS" if low else "OK", dict(value=v, place=place), {s.name: s.beta for s in used}, why)


def tell_pixels(R, images, stars, target, depth, depth_err, depths):
    """Where the lost light comes from, and what each neighbour would have to do."""
    each = []
    for im in images:
        if im.lost[im.ok].size:
            sum_ = float(im.ap_lost/im.ap_err)
            row = dict(name=im.sec.name, transits=im.count, star_x=im.x, star_y=im.y, star_e_s=im.star, aperture_loses_e_s=im.ap_lost, aperture_err_e_s=im.ap_err, image_misfit=im.misfit)
            if sum_ > 5:
                try:
                    c = centre([im])
                    row.update(offset_ra_arcsec=c["ra"], offset_dec_arcsec=c["dec"], ra_err=c["ra_err"], dec_err=c["dec_err"], offset_sigma=c["sigma"])
                except ValueError as exc:
                    row["offset"] = f"NOT DONE: {exc}"
            else:
                row["offset"] = f"NOT DONE: the aperture loses only {sum_:.1f} sigma in this sector"
            each.append(row)
    R.tables["images"] = each
    c = R.part("centre of the lost light", centre, images)
    alone_ = [row for row in each if "ra_err" in row]
    spread = 1.
    if c and len(alone_) > 1:    # sectors that point to different places have an error that no single one of them shows
        spread = sum((row["offset_ra_arcsec"]-c["ra"])**2/row["ra_err"]**2+(row["offset_dec_arcsec"]-c["dec"])**2/row["dec_err"]**2 for row in alone_)/(2*len(alone_)-2)
        if spread > 1:
            c.update(ra_err=c["ra_err"]*math.sqrt(spread), dec_err=c["dec_err"]*math.sqrt(spread), sigma=c["sigma"]/math.sqrt(spread))
    if c:
        far = math.hypot(c["ra"], c["dec"])
        err = max(math.hypot(c["ra"]*c["ra_err"], c["dec"]*c["dec_err"])/max(far, 1e-9), min(c["ra_err"], c["dec_err"]))    # a place right on the star is no surer than its two axes
        R.add("offset_ra", c["ra"], c["ra_err"], c["ra_err"], "arcsec", "lost light from the star's own image, all sectors"), R.add("offset_dec", c["dec"], c["dec_err"], c["dec_err"], "arcsec", "lost light from the star's own image, all sectors")
        R.add("offset", far, err, err, "arcsec", "lost light from the star's own image, all sectors"), R.add("offset_sigma", c["sigma"], None, None, "sigma", "of the offset, two dimensions")
        R.check("the lost light comes from the star", "DIFFERS" if c["sigma"] >= 3 or c["edge"] else "OK", None, dict(offset_arcsec=far, sigma=c["sigma"], seen_sigma=c["seen"]), f"offset {far:.2f} arcsec, {c['sigma']:.1f} sigma; a pixel is {c['pixel']:.1f} arcsec wide"+(f". Single sectors scatter {math.sqrt(spread):.1f} times wider than their errors, which is counted" if spread > 4 else ""))
    rows, rest = [], []
    for s in stars:
        if s is not target and np.hypot(*apart(moved(target, images[0].year), moved(s, images[0].year))) < NEAR:
            rows.append(neighbour(images, s, target, depth, depth_err, depths, spread, max(c["ra_err"], c["dec_err"]) if c else 0.))
        elif s is not target:
            row = neighbour(images, s, target, depth, depth_err, depths, spread, max(c["ra_err"], c["dec_err"]) if c else 0.)
            if row.get("needs", math.inf) < 1 or row["verdict"] == "NOT EXCLUDED":    # farther out only a star counts whose wings could bring enough light into the aperture. TOI-282: one of 11.8 mag, 86 arcsec away
                rows.append(row)
            else:    # The others have their line too, a short one: TRICERATOPS draws the image of a star in its own way, and may count one that has not enough light here. It asks what the pixels say, and silence is no answer (TOI-7103.02)
                rest.append({**{k: row[k] for k in ("who", "arcsec", "needs", "verdict", "sigma", "why", "shown", "shown_err") if k in row}, "beyond": True})
    R.tables["neighbours"] = sorted(rows+rest, key=lambda r: r["arcsec"])
    for kind in ("EXCLUDED", "NOT EXCLUDED", "NOT TESTABLE"):
        R.add(f"neighbours_{kind.lower().replace(' ', '_')}", sum(r["verdict"] == kind for r in rows), None, None, "", f"catalogue stars within {NEAR} arcsec, by their needed eclipse")
    if rest:
        R.say(f"{len(rest)} stars farther out have less light in the aperture than the signal takes: {sum(r['verdict'] == 'EXCLUDED' for r in rest)} are excluded, for the others the images show no difference")
    for r in sorted(rows, key=lambda r: r["arcsec"]):
        text = f"{r['who']} at {r['arcsec']:.1f} arcsec: {r['verdict']}"+(f" ({r['sigma']:.1f} sigma)" if "sigma" in r else "")+f", {r['why']}; needs an eclipse of {100*r['needs']:.3g} per cent (by sector {100*min(r['needs_by_sector'].values()):.3g} to {100*max(r['needs_by_sector'].values()):.3g})" if "needs" in r else f"{r['who']}: {r['verdict']}, {r['why']}"
        if "pixel_needs" in r:
            text += f"; its best pixel must lose {r['pixel_needs']:.3g} e/s and loses {r['pixel_shows']:.2g} +- {r['pixel_err']:.2g} ({len(r['sectors'])} sectors)"
            R.add(f"neighbour_{r['who']}_needs", r["needs"], r["needs"]*depth_err/depth, r["needs"]*depth_err/depth, "of its light", "eclipse it needs, from its share of the aperture")
            R.add(f"neighbour_{r['who']}_shows", r["shown"], r["shown_err"], r["shown_err"], "of the needed loss", "what its own pixels lose in transit")
        R.say(text)


def tell_source(R, ask):
    """All stars asked together, the target among them: which one loses the light (where.py)?"""
    import verdict, where
    got = ask()
    is_kepler = "the Kepler project" in str(got.get("by") or "")
    null_ln = -math.log(math.pi*where.FAR_KEPLER**2) if is_kepler and not got.get("full") else None
    min_gain = verdict.KEPLER_MIN_GAIN if null_ln is not None else None
    ev = verdict.pixel_evidence(sources=got.get("stars"), best=got.get("best_place"), need_best=True, full=bool(got.get("full")), sectors=got.get("sectors"), null_ln=null_ln, min_gain=min_gain, no_star_there=bool(got.get("no_star_there") and got.get("word") != "OTHER STAR"))
    usable = bool(ev["usable"]) and not (got.get("word") == "NOT DECIDED" and len(got.get("stars") or []) <= 1 and not got.get("no_star_there"))
    if not usable:
        got = dict(got, word="NOT DECIDED")
    R.tables["sources"] = got["stars"][:20]
    R.add("source_target", got["target"], None, None, "", "chance that the target itself loses the light"), R.add("source_others", got["others"], None, None, "", "chance that any other catalogue star loses it")
    best = next((s for s in got["stars"] if not s["target"]), None)
    R.check("which star loses the light", {"ON TARGET": "OK", "OTHER STAR": "DIFFERS"}.get(got["word"], "NOT DONE"), None, dict(word=got["word"], target=got["target"], others=got["others"], sectors=got["sectors"], full=bool(got.get("full")), usable=usable, no_star_there=bool(got.get("no_star_there"))),
            f"{got['word']}: the target {got['target']:.4g}, all other stars together {got['others']:.2g}, from {got.get('by') or str(got['sectors'])+' sectors'}"+(f". The likeliest other one is {best['who']}, {best['arcsec']:.1f} arcsec away, with {best['chance']:.2g}; it would need an eclipse of {100*best['needs']:.3g} per cent" if best else ". No other star has the light for it")+(". The place where the light is lost fits none of them" if got["no_star_there"] else ""))


PARTS = ("noise of each sector", "joint fit", "single transits", "depths compared", "predicted times", "values of the planet", "eclipse at any phase", "pixels")


def run(args, R, pool):
    """The whole measurement, part by part."""
    say, folder = R.say, args.folder
    if plain_why := os.environ.get("AUTOLAB_PLAIN_WHY", "").strip():
        say(f"WARNING: fast measuring: {plain_why}")
        R.check("fast measuring", "DIFFERS", None, dict(why=plain_why), plain_why)
    light, pixel, refused = survey(folder)
    left = []
    sectors = curves(light, say, left)
    if left:    # what is left out stands in the record, and not only in a log
        R.check("light curves that were not used", "DIFFERS", None, None, "; ".join(left))
    R.new = bool(args.record)
    have = {s.telescope for s in sectors}
    for (name, why), files_ in refused.items():
        if not (name.startswith("raw") and "K2" in have or name.startswith("pixel")):
            R.check(name, "NOT DONE", None, None, f"{len(files_)} file(s) not used ({', '.join(files_[:3])}{' ...' if len(files_) > 3 else ''}): {why}")
        elif name.startswith("raw"):
            say(f"not used: {', '.join(files_)}, {name}: {why}")
    reference = max(sectors, key=lambda s: len(s.t)).reference if sectors else 2454833 if any("K2" in n or "Kepler" in n for n, _ in refused) else 2457000
    o, saved, host, files = inputs(folder, args, reference)
    steps = {p.name: json.loads(p.read_text()) for p in sorted(folder.glob("step[25]*.json"))}
    if args.within:
        steps = {n: f for n, f in ((n, within(f, args.within)) for n, f in steps.items()) if f}
    step2 = {n: f for n, f in steps.items() if n.startswith("step2")}
    derived_files = {} if args.record else {**{p.name: json.loads(p.read_text()) for p in sorted(folder.glob("step1*.json"))}, **files, **{n: f for n, f in steps.items() if n.startswith("step5")}}
    if not sectors:
        why = "; ".join(f"{n}: {w}" for n, w in refused) or "there is no FITS file with a light curve below this folder"
        for part in PARTS:
            R.check(part, "NOT DONE", None, None, f"no light curve of a kind that can be measured ({why})")
        R.part("formulas of the analysis", tell_formulas, R, None, host, files, derived_files, saved)
        return
    unflattened(sectors, o["hours"])
    if raised := [s.name for s in sectors if getattr(s, "raised", False)]:
        say(f"{', '.join(raised)}: the flux of QLP before its spline is used, for the spline follows a dip of {o['hours']:.1f} hours")
    for what in ("jmag", "kmag"):    # the header of a Kepler file has them too
        host[what] = host[what] or next(((s.mags[what], None) for s in sectors if s.mags[what]), None)
    mask_signals(sectors, args.mask, reference)
    seen = {tel: sum(t["state"] == "kept" for t in transits([s for s in sectors if s.telescope == tel], o)) for tel in have}
    need(max(seen.values()), "no transit was observed well enough to be measured")
    # The telescope that measures the depth best is the one that counts.
    worth = {tel: seen[tel]/np.median([np.median(np.abs(np.diff(s.y)))**2*s.cad for s in sectors if s.telescope == tel]) for tel in have}
    tel = max(worth, key=lambda k: (worth[k], k))
    for other in sorted(have-{tel}):
        if not seen[other]:
            R.check(f"light curves of {other}", "NOT DONE", None, None, f"{sum(s.telescope == other for s in sectors)} sector(s) without a transit that can be measured, left out")
        else:
            say(f"{other}: {seen[other]} transits, for period and epoch only, if it sees them; all other values come from {tel}")
    sectors = [s for s in sectors if seen[s.telescope]]
    main = [s for s in sectors if s.telescope == tel]
    if tel == "K2":
        R.check("foreign light in the light curve of K2", "NOT DONE", None, None, "the corrected light curves of K2 say nothing about the share of neighbours in their aperture: the depth is that of all the light together")
    o["u1"], o["u2"], o["dark"] = darkening(files, tel)
    if "guess" in o["dark"] and all(host.get(k) for k in ("teff", "mass", "radius")):
        found = edge(host["teff"][0], 4.438+math.log10(host["mass"][0]/host["radius"][0]**2), tel)
        if found:
            o["u1"], o["u2"], o["dark"] = *found, "tables of Claret for this temperature and gravity"
    R.check("limb darkening", "NOT DONE" if "guess" in o["dark"] else "OK", None, dict(u1=round(o["u1"], 4), u2=round(o["u2"], 4)), ("a wide guess, because the star is outside of the tables or not known" if "guess" in o["dark"] else f"from {'the tables of Claret (2017)' if tel == 'TESS' else 'the tables of Claret & Bloemen (2011)'} for this temperature and gravity" if "Claret" in o["dark"] else f"saved in {o['dark']}")+", left free within "+(".2" if "guess" in o["dark"] else ".1"))
    unused = [n for n, _ in refused if n.startswith("light curves") or "unknown kind" in n or "full frames" in n]
    o["period_err"] = getattr(args, "period_err", None)
    o["unused"] = f"The analysis may have used {' and '.join(unused)} too" if unused else None
    say(f"period {o['period']:.7f} d, epoch {o['epoch']:.5f}, duration {o['hours']:.3f} h, k {o['k']:.5f}, b {o['b']:.3f}, a/R* {o['a']:.2f}, limb darkening {o['u1']:.3f} {o['u2']:.3f} ({o['dark']})")
    say("star: "+", ".join(f"{k} {v[0]:g}"+(f" +- {v[1]:g}" if v[1] else "") if v else f"{k} not found" for k, v in host.items()))
    def prepare(o_):
        for s, n in zip(sectors, pool(quiet, [(s, o_) for s in sectors])):
            s.__dict__ = n.__dict__
    def own_times(kept_, o_, wide=False):
        """The orbit with a time of its own for each transit, if they keep no even beat."""
        moved = wandering(kept_, o_, wide)
        if not moved and np.median([t["depth_err"] for t in kept_]) > middle(o_)/5 and (moved := swinging(kept_, o_, sectors)):
            worse_, chance_ = moved.pop("worse"), moved.pop("chance")
            o_ = dict(o_, **moved)
            most = 1440*max(map(abs, o_["own"].values()))
            say(f"the transits swing around an even beat, up to {most:.0f} min early or late. None is strong enough to show it alone: one smooth swing for all of them lowers chi-square by {worse_:.0f}, and by {chance_:.0f} at most where there is no transit")
            R.add("own_times_largest", most, None, None, "min", "largest distance of a transit from an even beat, on one smooth swing")
            R.check("an even beat of the transits", "DIFFERS", None, dict(chi_square_gained=worse_, by_chance=chance_), f"the transits come up to {most:.0f} min early or late, on one smooth swing. It lowers chi-square by {worse_:.0f}; the same search where there is no transit by {chance_:.0f} at most. Another planet may pull on it. Each transit is taken at its time on the swing")
            return o_
        if not moved:
            return None
        worse_ = moved.pop("worse")
        o_ = dict(o_, **moved)
        most = 1440*max(map(abs, o_["own"].values()))
        say(f"the transits do not keep an even beat: up to {most:.0f} min early or late. Each is taken at its own time")
        R.add("own_times_largest", most, None, None, "min", "largest distance of a transit from an even beat")
        R.check("an even beat of the transits", "DIFFERS", None, dict(chi_square_per_time=worse_), f"{len(o_['own'])} transits come up to {most:.0f} min early or late, and their errors are {math.sqrt(worse_):.0f} times smaller than that scatter. Another planet may pull on it. Each transit is taken at its own time, and period and epoch are those of the mean beat")
        return o_
    clock = getattr(args, "clock", None)
    if clock:    # tools/explain has asked which period and which day explain the light best, for all planets of the star together. Nothing is mended here, and at the end the fit has to agree with it
        o.update(found_again=True, stretched=True, halved=9)
        tell_clock(R, clock)
    elif (x := getattr(args, "light_says", None)) and x["end"] == "open":    # beats.rather_once
        tell_clock(R, x, False)
    elif x:    # not seen, or not asked. tools/verdict reads what the light says about the period
        R.tables["explained"] = x
    _spot_check_star(sectors, o, host, tel, seed=0, tag="start")
    prepare(o)
    if any(s.telescope == "K2" for s in sectors):
        import k2_bursts
        pixel_k2, _ = k2_files(folder)
        burst_cut = []
        for s in sectors:
            if s.telescope == "K2" and s.no in pixel_k2:
                drop, info = k2_bursts.burst_cadences(pixel_k2[s.no], s, o["hours"], o, wide=WIDE)
                if info["cut"] > 0:
                    s.t, s.y, s.sap = s.t[~drop], s.y[~drop], s.sap[~drop]
                    if getattr(s, "cadence", None) is not None and len(s.cadence) == len(drop):
                        s.cadence = s.cadence[~drop]
                    s.bad = s.bad + int(drop.sum())
                    s.burst_times = np.asarray(info["times"], float)
                    s.__dict__ = noise(s, o).__dict__
                    burst_cut.append(info)
        if burst_cut:
            total_cut = sum(x["cut"] for x in burst_cut)
            dip_cut = sum(x["near_dip"] for x in burst_cut)
            campaigns = sorted({x["campaign"] for x in burst_cut if x.get("campaign") is not None})
            max_extra = max(x["max_extra_ppm"] for x in burst_cut)
            limit_ppm = min(x["limit_ppm"] for x in burst_cut)
            sent = k2_bursts.sentence(total_cut)
            say(f"{sent} Maximum extra light {max_extra:.0f} ppm > limit {limit_ppm:.0f} ppm ({dip_cut} near dips)")
            R.check("background bursts in K2", "DIFFERS", None,
                    dict(cadences=total_cut, near_dip_cadences=dip_cut, campaigns=campaigns,
                         max_extra_ppm=round(max_extra, 1), limit_ppm=round(limit_ppm, 1),
                         files=[x["file"] for x in burst_cut], sentence=sent),
                    f"{sent} Maximum extra light inside the aperture was {max_extra:.0f} ppm against a limit of {limit_ppm:.0f} ppm from one transit's depth error ({dip_cut} near dips across campaign(s) {', '.join(map(str, campaigns))}).")
    tried = [(o["period"], o["epoch"], "")]
    if getattr(args, "others_say", ()):
        import beats
    for p, t, by in getattr(args, "others_say", ()):
        half = next((k for k in (1, 2, 3, .5) if abs(p*k/o["period"]-1) < .01), None)    # a list may have twice the period. That is asked later, by itself
        if half == 1 and all(beats.off((p, t), (q, u), *(f(x for s in sectors for x in s.span) for f in (min, max))) > .2*o["hours"] for q, u, _ in tried):
            tried.append((p, t, by))
    if len(tried) > 1:
        found = []
        for p, t, by in tried[:6]:
            other = dict(o, period=p, epoch=t)
            some = [alone(x, other, middle(other)) for x in transits(sectors, other) if x["state"] == "kept"]
            found.append((mean(some)[0]/mean(some)[1] if some else 0., p, t, by))
        best = max(found)
        if best[3] and best[0]**2-max(found[0][0], 0)**2 > 25:
            say(f"the lists disagree about the period: with that of {best[3]} the dip has {best[0]:.1f} sigma, with the first {found[0][0]:.1f}")
            R.check("the listed period", "DIFFERS", o["period"], best[1], f"the lists disagree. With the {best[1]:.7g} days of {best[3]} the dip has {best[0]:.1f} sigma, and with the {o['period']:.7g} of the first list {found[0][0]:.1f}. So the first is a little wrong")
            o = dict(o, period=best[1], epoch=best[2])
            prepare(o)
    excluded = {}
    def screen(rows, orbit):
        # Always compare the original set, never recursively trim its tails.
        usable(rows, orbit)
        for t in rows:
            t.update(excluded.get((t["sector"].name, t["n"]), {}))
            if t["state"] in ("spoiled", "missing"):
                excluded[t["sector"].name, t["n"]] = {k: t[k] for k in ("state", "peer_depth_ppm", "structure_p")}
        return [t for t in rows if t["state"] == "kept"]

    passes, done_mine = 0, None
    while True:
        passes += 1
        lend(sectors)
        kept = [alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "kept"]
        for _ in range(2):    # a listed period that is a little wrong adds up over thousands of orbits. The fit looks only near the expected times, so the times are moved first
            late, slope = start(kept, o)
            far = max(abs(late+slope*t["n"]) for t in kept)
            if far < .35*o["hours"]/24:
                break
            say(f"the best times lie up to {1440*far:.0f} min from the listed ones, so period and epoch are moved to {o['period']+slope:.7f} d and {o['epoch']+late:.5f}")
            o = dict(o, period=o["period"]+slope, epoch=o["epoch"]+late)
            kept = [alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "kept"]
        d, e, _ = mean(kept)
        if not o.get("found_again") and not o.get("own"):
            # With nothing at all at the listed times the epoch itself may be wrong. TIC 235713297 b: the list of this project had it 5 days off, with a period of 5.6. A search near the listed epoch found a
            # wrong pair with 11 sigma; the whole orbit gave that of the paper.
            sure, period, epoch, here = find_again(sectors, o, pool, whole=True)
            gone = abs(epoch-o["epoch"])+abs(period-o["period"])*max(abs(t["n"]) for t in kept)
            # Thousands of times are tried, and chance alone reaches about 5. How much better the new times are says the difference of the squares, which is that of chi-square. "Half as sure again" was asked
            # before, and the period of TOI-5069.01, ten hours off after two years, was not mended: 7.8 sigma at the listed times, for the first half of the data has them right.
            if sure > 8 and sure**2-max(here, 0)**2 > 40 and gone > .5*o["hours"]/24:
                say(f"at the listed times the dip has {d/e:.1f} sigma, with a period of {period:.6f} d and an epoch of {epoch:.4f} it has {sure:.0f}: the listed {'epoch or period is wrong' if d/e < 3 else 'period had drifted'}")
                R.check("the listed period", "DIFFERS", o["period"], period, f"at the listed times the dip has only {d/e:.1f} sigma. It was found again with a period of {period:.6f} days, {1440*abs(period-o['period']):.2g} minutes from the listed one. By the farthest transit that adds up to {gone:.2g} days")
                excluded.clear()
                o = dict(o, period=period, epoch=epoch, found_again=True)
                prepare(o)
                kept = [alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "kept"]
        few = None if o.get("own") or o.get("stretched") else every_third(kept)
        if few:
            a, j, m, e, n, g = few
            say(f"only every {a}. dip is there: the period is {a} times as long")
            R.check("the listed period", "DIFFERS", o["period"], a*o["period"], f"only {'every third' if a == 3 else 'every fourth' if a == 4 else 'every fifth'} dip is there, with {1e6*m:.0f} +- {1e6*e:.0f} ppm. Those between have {1e6*n:.0f} +- {1e6*g:.0f}. So the period is {a*o['period']:.6f} days, {a} times the listed one")
            excluded.clear()
            o = dict(o, epoch=o["epoch"]+j*o["period"], period=a*o["period"], stretched=True)
            o["a"] = float(scale(o["period"], o["hours"]/24, o["k"], o["b"]))
            prepare(o)
            kept = [alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "kept"]
        twice = None if few or o.get("own") or o.get("halved", 0) > 1 else halfway(sectors, o)
        if twice:
            d, e, _ = mean(kept)
            say(f"exactly halfway there is a dip of {1e6*twice[0]:.0f} +- {1e6*twice[1]:.0f} ppm, as deep as the first: the period is half as long")
            R.check("the listed period", "DIFFERS", o["period"], o["period"]/2, f"exactly between two dips there is another one of {1e6*twice[0]:.0f} +- {1e6*twice[1]:.0f} ppm, as deep as the first with {1e6*d:.0f} +- {1e6*e:.0f}. So the period is {o['period']/2:.6f} days, half of the listed one")
            excluded.clear()  # a new period numbers the windows differently
            o = dict(o, period=o["period"]/2, halved=o.get("halved", 0)+1)
            o["a"] = float(scale(o["period"], o["hours"]/24, o["k"], o["b"]))    # the dip is as long as before, so the orbit is a smaller one
            prepare(o)
            kept = [alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "kept"]
        for other in sorted({s.telescope for s in sectors}-{tel}):    # a telescope that does not see the transit would tie the period to its own noise
            d, e, _ = mean([t for t in kept if t["sector"].telescope == other])
            if d < 5*e:
                R.check(f"light curves of {other}", "NOT DONE", None, dict(depth_ppm=1e6*d, err_ppm=1e6*e), f"at the predicted times its {seen[other]} transits show {1e6*d:.0f} +- {1e6*e:.0f} ppm, {d/e:.1f} sigma: too little to help with period and epoch, so it is left out")
                sectors, kept = ([x for x in v if (x["sector"] if isinstance(x, dict) else x).telescope != other] for v in (sectors, kept))
        kept = screen(kept, o)
        if not any(t["sector"].telescope == tel for t in kept):
            R.check("joint fit", "NOT DONE", None, None, "no usable primary transits after checking the windows")
            fits_, new = None, o
            break
        d, e, _ = mean(kept)
        sure = less(d/e, o["looks"]) if o.get("looks") else d/e
        weak, plain = too_weak(sure, kept, o["hours"])
        if weak and not o.get("own") and (new := own_times(kept, o)):    # laid on top of each other at even times, transits that swing by hours are shallow
            o = new
            prepare(o)
            continue
        if weak and "looks" not in o:
            now, rows, best = other_lengths(sectors, o, host, pool)
            R.tables["lengths_tried"], o = [now, *rows], dict(o, looks=len(rows) if best else 0)
            if rows:
                top, span_ = best or max(rows, key=lambda r: r["sigma"]), f"{rows[0]['hours']:.2f} to {rows[-1]['hours']:.2f}"
                R.check("the listed length", "DIFFERS" if best else "OK", now["hours"], top["hours"], f"with {now['hours']:.2f} hours the dip has {now['sigma']:.1f} sigma, too few for a fit, so {len(rows)} lengths from {span_} hours were tried. "+
                        (f"With {top['hours']:.2f} hours it has {top['sigma']:.1f}, and still {less(top['sigma'], len(rows)):.1f} after taking off what {len(rows)} looks find by chance. So the listed length was wrong" if best else
                         f"The best one has {top['sigma']:.1f} with {top['hours']:.2f} hours, and that is not clearly more than chance gives to {len(rows)} looks"))
            if best:
                o.update(hours=best["hours"], a=float(scale(o["period"], best["hours"]/24, o["k"], o["b"])))
                prepare(o)
                passes = 0
                continue
        if weak:
            R.check("joint fit", "NOT DONE", None, dict(depth_ppm=1e6*d, err_ppm=1e6*e), f"at the best times {len(kept)} transits together show {1e6*d:.0f} +- {1e6*e:.0f} ppm, {sure:.1f} times the noise{', less what looking at several lengths finds by chance' if o.get('looks') else ''}, and {plain:.1f} times the formal error: too weak for a fit of its shape")
            fits_, new = None, o
            break
        try:
            fits_ = together(sorted(kept+[alone(t, o, middle(o)) for t in transits(sectors, o) if t["state"] == "half" and (t["sector"].name, t["n"]) not in excluded], key=lambda t: t["expected"]), o, host, pool, say, args.steps, tel=tel)
        except ValueError as exc:    # no orbit makes such a dip. That is a finding about the dip, and everything that needs no fit is still looked at
            if not o.get("own") and (new := own_times(kept, o)):
                o = new
                prepare(o)
                continue
            R.check("joint fit", "NOT DONE", None, dict(depth_ppm=1e6*d, err_ppm=1e6*e), f"no orbit of this period makes a dip like this one ({exc})")
            fits_, new = None, o
            break
        s = beside_the_star(samples(fits_.get(False) or fits_[True], o), host)
        new = dict(o, edge_known=o.get("edge_known") or (o["u1"], o["u2"]), **{k: float(np.median(s[k])) for k in ("period", "epoch", "k", "b", "u1", "u2", "hours")})
        new["a"] = float(scale(new["period"], new["hours"]/24, new["k"], new["b"]))
        settled_ = abs(math.log(new["hours"]/o["hours"])) < .15
        if not settled_:
            say(f"the duration is {new['hours']:.2f} h and not {o['hours']:.2f} h: noise and fit once more")
            o = new
            prepare(o)
        if settled_ or passes > 1:
            # Whether the transits keep an even beat is asked of the shape that the fit found, not of the listed one. With 2.0 hours from the list, and steep edges, those of TOI-220 b wandered by 18 sigma.
            # They last 2.2 hours and only graze the star, as Hoyer et al. (2021) say too, and then they are on time.
            measured = [alone(t, new, middle(new)) for t in transits(sectors, new) if t["state"] == "kept"]
            before = len(excluded)
            clean = screen(measured, new)
            if len(excluded) > before:
                # Refit when only the refined clock revealed a bad window.
                o = new
                prepare(o)
                continue
            done_mine = {(id(t["sector"]), t["n"]): t for t in measured}
            if not new.get("own"):
                mine = [t for t in clean if t["sector"].telescope == tel]
                empty = any(p["missing"] for p in where_a_dip_is_missing(mine, new, middle(new)))
                moved = own_times(mine, new) or empty and own_times(mine, new, wide=True)
                if moved:
                    o, passes = moved, 1
                    prepare(o)
                    continue
            break
    if clock:
        still_that(R, clock, new, s if fits_ else None)
    all_ = transits(sectors, new)
    if not fits_:
        done_mine = None
    everyone = []
    for t in all_:
        if t["state"] != "kept":
            # A refined duration may turn an excluded full window into a
            # partial one. It must not re-enter via the odds fold.
            bad = excluded.get((t["sector"].name, t["n"]))
            if bad:
                t.update(bad)
            continue
        prev = done_mine.get((id(t["sector"]), t["n"])) if done_mine is not None else None
        if prev is not None:
            t.update(prev)
            everyone.append(t)
        else:
            everyone.append(alone(t, new, middle(new)))
    everyone = screen(everyone, new) if done_mine is None else [t for t in everyone if t["state"] == "kept"]
    kept = [t for t in everyone if t["sector"].telescope == tel]
    R.part("noise and count of transits", tell_curves, R, sectors, [t for t in all_ if t["sector"].telescope == tel])
    if kept:
        R.part("a dip wherever one should be", tell_missing, R, [t for t in all_ if t["sector"].telescope == tel], new, middle(new) if fits_ else mean(kept)[0])    # without a fit the listed depth is only a claim
    swing = max((abs(x) for m in args.mask if len(m) > 3 for x in m[3].values()), default=0.)
    left = R.part("the transits fix the period", tell_periods, R, everyone, sectors, new, middle(new), swing) if fits_ and len({t["n"] for t in everyone}) in (2, 3) else None
    s = R.part("joint fit", tell_joint, R, fits_, o, files, host, saved) if fits_ else None
    if clock:
        reach(R, clock)
    if s and left and len(left) > 1:
        R.values["period"]["how"] = f"joint fit, if this one of {len(left)} periods that fit is the true one"
    R.part("single transits", tell_single, R, kept, all_, new)
    if tel == "TESS":
        R.part("TESS half orbit", tell_half_orbit, R, main, new, args.mask)
    if not kept:
        R.check("single transits", "NOT DONE", None, None, "no usable primary transits")
        return
    if not new.get("own") and (fast_ := fast_swing(kept, new, label=f"{folder.name}.{args.signal or '01'}")) and fast_["word"] == "WARN":
        R.check("fast swing of the transit times", "DIFFERS", None, fast_,
                f"WARN: dense search on {fast_['transits']} timed transits finds a {fast_['period_d']:.2f} d swing of amplitude {fast_['amp_min']:.1f} min (delta chi2 {fast_['delta_chi2']:.1f}, R2 {fast_['r2']:.2f} vs shuffled-times max {fast_['null_r2_max']:.2f}, p={fast_['p_r2']:.4g} +- {fast_['se_r2']:.2g} over {fast_['shuffles']} shuffles). Told and does not decide")
    for other in sorted({t["sector"].telescope for t in everyone}-{tel}):
        R.part(f"depth in {other}", tell_other, R, kept, [t for t in everyone if t["sector"].telescope == other], tel, other)
    if fits_:
        R.part("tables for a figure", tell_fold, R, kept, new)
    R.part("one correction of the light curve against the other", tell_raw, R, kept)
    if saved.get("period"):
        R.part("saved times of transits", tell_times, R, {**steps, **files}, everyone, new, (saved["period"][0], saved["epoch"][0]))
    R.part("errors of the saved depths", tell_depths, R, step2, everyone, new, tel)
    R.part("noise factor of the analysis", tell_noise, R, {**files, **step2}, main, kept, tel)
    if s:
        R.part("predicted times", tell_future, R, s, args.at, left, sorted((t["expected"]+(t["late"] if t["timed"] else 0.), (t["late_high"]-t["late_low"])/2) for t in everyone), swing)
        R.part("values of the planet", tell_derived, R, s, host, files)
        R.part("formulas of the analysis", tell_formulas, R, s, host, files, derived_files, saved)
    e = R.part("eclipse at any phase", eclipse, main, new, pool, 1200, host)
    if e:
        R.part("eclipse at any phase", tell_eclipse, R, e, step2 or steps, new, pool)
    if tel == "K2":
        R.check("pixels of K2", "NOT DONE", None, None, "the star moves over the pixels with the roll of the telescope, so a difference of images shows the motion and not the transit")
        R.part("which star loses the light", by_patches, R, folder, kept, new, args.mask, host)
        R.part("patches of several sizes", by_apertures, R, folder, sectors, kept, new, *mean(kept)[:2])
        everyone = [t for t in everyone if t["sector"].telescope != "K2"]
    else:
        everyone = kept
    if everyone or tel != "K2":
        R.part("pixels", pixels, R, folder, pixel, sectors, everyone, new, pool, host)
    _spot_check_star(sectors, new, host, tel, kept=kept, fits_=fits_, seed=1, tag="end")


def quiet(task):
    return noise(*task)


def size_and_density(host):
    """Radius (suns) and mean density (g/cm3) of the star, for how often it has a planet that makes such a dip. Those of the Sun if they are not known."""
    m, r = ((host or {}).get(k) or (0,) for k in ("mass", "radius"))
    return (r[0], 1.41*m[0]/r[0]**3) if m[0] and r[0] and m[0] > 0 and r[0] > 0 else (1., 1.41)


def pixels(R, folder, files, sectors, kept, o, pool, host=None):
    """Finds the pixel file of each sector with a transit, and measures them."""
    byname, found = {(s.telescope, s.no): s for s in sectors if any(t["sector"] is s for t in kept)}, {}
    for p, _ in files:
        h = fits.getheader(p, 0)
        key = mission(h), h.get("SECTOR", h.get("QUARTER"))
        if key in byname and "fast" not in p.name:
            found.setdefault(key, p)
    need(found, "no pixel file of a sector with a transit")
    missing = [s.name for k, s in byname.items() if k not in found]
    if missing:
        R.check("pixels of all sectors", "NOT DONE", None, None, f"no pixel file for {', '.join(missing)}")
    tasks = [(p, byname[k], o, [t["expected"] for t in kept if t["sector"] is byname[k]], byname[k].free) for k, p in sorted(found.items(), key=str) if hasattr(byname[k], "free")]
    images = []
    for t, im in zip(tasks, pool(careful, tasks)):
        if isinstance(im, str):
            R.check(f"pixels of {t[1].name}", "NOT DONE", None, None, im)
        else:
            images.append(im)
    need(images, "no pixel file could be measured")
    images.sort(key=lambda im: im.sec.span[0])
    stars = stars_near(folder, R.say)
    sky = byname[next(iter(found))].sky
    sky = moved(dict(ra=sky[0], dec=sky[1], pmra=sky[2] or 0, pmdec=sky[3] or 0, epoch=2000.), images[0].year)    # TESS gives the place of 2000 and the motion
    near = sorted((s for s in stars if np.hypot(*apart(sky, moved(s, images[0].year))) < 4), key=lambda s: s["g"] or s["red"] or 99)
    need(near, "the target itself is not in the list of stars")
    target = near[0]
    for im, new in zip(images, pool(settled, [(im, stars, target) for im in images])):
        im.__dict__ = new.__dict__
    m, e, _ = mean(kept)
    import where    # it reads this file, so it comes late
    tess = [im for im in images if im.sec.telescope == "TESS"]    # also those that say nothing about each neighbour alone: how badly an image is understood is a part of its error there
    found_, size = (place_by_kepler(folder, o, m) or {}).get("both"), size_and_density(host)
    if found_ and (not tess or found_["row"]["magnitude"] >= where.FULL_KEPLER):    # its pixels are 4 arcsec wide, those of TESS 21
        R.part("which star loses the light", tell_source, R, lambda: where.by_kepler(found_["row"], stars, target, found_["home"], *size))
    elif tess:
        R.part("which star loses the light", tell_source, R, lambda: where.source(tess, stars, target, m, e, o["period"], *size))
    for im in list(images):
        top = float(np.nanmax(im.flux))
        other = (target["red"] or target["g"]) and 10**(-.4*((target["red"] or target["g"])-10))*1.5e4 < .1*top    # a star of 10 mag gives about 15,000 e/s in all its pixels together
        why = f"its brightest pixel gets {top:.2g} e/s and is full{', by the light of a much brighter star near it' if other else ''}, so the light runs along the column" if top > FULL[im.sec.telescope] else f"the pixels miss the model of the star and its neighbours by {im.misfit:.1f} of the brightest one" if im.misfit > MISFIT else None
        if why:
            R.check(f"pixels of {im.sec.name}", "NOT DONE", None, None, why+": no place of the lost light can be read from it")
            images.remove(im)
    if not images and (row := place_by_kepler(folder, o)):
        return tell_kepler(R, row, stars, target)
    need(images, "no pixel file shows an image of the star that is understood")
    tell_pixels(R, images, stars, target, m, e, {s.name: mean([t for t in kept if t["sector"] is s])[:2] for s in byname.values()})


def k2_files(folder):
    """The pixel file and the file of K2SFF for each campaign. survey() leaves the pixels out, for a difference of their images shows the roll."""
    pixel, tables = {}, {}
    for p in sorted(folder.rglob("ktwo*targ.fits*")):
        pixel.setdefault(fits.getheader(p, 0).get("CAMPAIGN"), p)
    for p in sorted(folder.rglob("hlsp_k2sff_*_llc.fits")):
        tables[fits.getheader(p, 0).get("CAMPAIGN")] = p
    return pixel, tables


def by_patches(R, folder, kept, o, masks, host=None):
    """All stars asked together, for K2: what the patches of the pixels lose (roll.py)."""
    import roll    # it reads this file, so it comes late
    pixel, tables = k2_files(folder)
    seen = {t["sector"].no: t["sector"] for t in kept}
    mine = {c: (pixel[c], tables.get(c)) for c in seen if c in pixel}
    need(mine, "no pixel file of a campaign with a transit")
    stars, sky = stars_near(folder, R.say), next(iter(seen.values())).sky
    near = sorted((s for s in stars if min(np.hypot(*apart(sky[:2], moved(s, y))) for y in (2000., 2009., 2018.)) < 4), key=lambda s: s["g"] or s["red"] or 99)
    need(near, "the target itself is not in the list of stars")
    tell_source(R, lambda: roll.source(mine, stars, near[0], o["period"], o["epoch"], o["hours"]/24, [(float(p), float(e), float(h)/24) for p, e, h, *_ in masks], star=size_and_density(host)))


def by_apertures(R, folder, sectors, kept, o, depth, depth_err):
    """Which stars around a target of K2 cannot make the dip? A dip that belongs to another star gets shallower, or is gone, when the light is summed over a small patch around the target, for the patch keeps
    the target and loses the other star. K2SFF gives the light curve of every star for twenty patches (Vanderburg & Johnson 2014), and published validations compare them (Mayo et al. 2018; Livingston et al. 2018).
    Here each star is asked by number: how deep would its dip be in the patch that tells it apart best? That patch is chosen by what is expected there, before its depth is looked at."""
    pixel, tables = k2_files(folder)
    mine = [s for s in sectors if any(t["sector"] is s for t in kept) and hasattr(s, "free") and s.no in pixel and s.no in tables]
    need(mine, "no campaign with a pixel file and a file of K2SFF")
    stars, views = stars_near(folder, R.say), []
    for sec in mine:
        with fits.open(pixel[sec.no]) as h, warnings.catch_warnings():
            warnings.simplefilter("ignore")
            cube, bad, wcs, q = np.asarray(h[1].data["FLUX"], float), np.asarray(h[1].data["QUALITY"], int), WCS(h[2].header), h[1].header
            flux, own = np.nanmedian(cube[bad == 0], 0), (np.asarray(h[2].data).astype(int) & 2) > 0
        if "everest" in sec.file.name:    # this light curve has a patch of its own, on the same pixels
            with fits.open(sec.file) as h:
                own = next((np.asarray(x.data) > 0 for x in h if x.data is not None and "APERTURE" in x.name.upper() and np.shape(x.data) == own.shape), own)
        im = Image(sec, flux, None, own, wcs, np.zeros_like(flux), np.ones_like(flux), 1.)
        im.known = float(flux[own & im.ok].sum())
        ra, dec = sec.sky[0], sec.sky[1]
        near = sorted((s for s in stars if np.hypot(*apart((ra, dec), moved(s, 2000.))) < 4), key=lambda s: s["g"] or s["red"] or 99)
        need(near, "the target itself is not in the list of stars")
        target = near[0]
        im.settle(stars, target)
        need(im.misfit < MISFIT, f"the pixels miss the model of the star and its neighbours by {im.misfit:.1f} of the brightest one")
        with fits.open(tables[sec.no]) as h:
            for table, masks in (("CIRC_APER", h["CIRC_APER_TBL"].data), ("PRF_APER", h["PRF_APER_TBL"].data)):
                for k, mask in enumerate(np.asarray(masks) > 0):
                    if mask.shape != flux.shape or not mask.any() or not (mask & im.ok).any() or any(v["sec"] is sec and np.array_equal(v["mask"], mask) for v in views):
                        continue
                    d = h[f"{table}{k}"].data
                    t, y = np.asarray(d["T"], float)+2454833, np.asarray(d["FCOR"], float)
                    ok = np.isfinite(t) & np.isfinite(y) & (np.asarray(d["MOVING"], int) == 0)
                    if ok.any() and len(getattr(sec, "burst_times", ())):
                        ok &= np.min(np.abs(t[:, None] - sec.burst_times[None, :]), axis=1) >= .5 * sec.cad
                    if ok.sum() < 50:
                        continue
                    light = Sector(t=t[ok], y=y[ok]/np.median(y[ok]), cad=sec.cad, order=sec.order)
                    hide = np.abs(phase(light.t, o)) < .6*o["hours"]/24
                    def loss(c, hide=None):
                        i, x, basis = cut(light, c, o["hours"]/24, sec.order, hide)
                        return amplitude(light.y[i], shape(x, sec.cad, o)[0], basis)
                    real = [loss(t["expected"]) for t in kept if t["sector"] is sec and state(light, t["expected"], o["hours"]/24)[0] == "kept"]
                    fake = [loss(c, hide) for c in sec.free if state(light, c, o["hours"]/24)[0] == "kept" and share(light.t[~hide], c-o["hours"]/48, c+o["hours"]/48, sec.cad) >= .7]
                    if not real or len(fake) < 12:
                        continue
                    w = sum(u for _, u in real)
                    views.append(dict(sec=sec, im=im, target=target, mask=mask, name=f"{table}{k}", pixels=int(mask.sum()), depth=sum(v*u for v, u in real)/w, err=scatter(np.array([v*math.sqrt(u) for v, u in fake]))/math.sqrt(w), count=len(real)))
    need(views, "no patch of K2SFF saw a transit and enough places without one")
    rel = math.hypot(depth_err/depth, .2)    # the wings of the image are known to a fifth, as for TESS
    def ratios(v, star):
        """How much of the light of a star is in this patch, against the patch of the light curve that was fitted. Two answers for a star beside the target: with its wings as the image shows them, and as wide as they can be."""
        im = v["im"]
        x, y = (im.x, im.y) if star is v["target"] else im.place(star, v["target"])
        looks = [im.point(x, y)] if star is v["target"] else [im.point(x, y), im.most(x, y)]
        return [(float(p[v["mask"] & im.ok].sum()), float(p[im.aperture & im.ok].sum())) for p in looks]
    for v in views:
        im, all_ = v["im"], lambda m: float(im.flux[m & im.ok].sum())
        v["light"], v["lost"] = all_(v["mask"]), depth*all_(im.aperture)
        (a, b), = ratios(v, v["target"])
        v["target_gives"] = v["lost"]*a/b/v["light"]
    rows = []
    target = views[0]["target"]
    for s in stars:
        if s is target:
            continue
        far, best, needs = float(np.hypot(*apart(moved(target, views[0]["im"].year), moved(s, views[0]["im"].year)))), None, {}
        if far >= NEAR:
            continue
        out = dict(who=s["who"], arcsec=far)
        for v in views:
            light = v["im"].light(s, target)
            if light is None:
                continue
            two = [(p, q) for p, q in ratios(v, s) if q > 0]
            if not two:
                continue
            needs[v["sec"].name] = v["lost"]/(v["im"].star*light*max(q for _, q in two))
            each = [min(v["lost"]*p/q, v["im"].star*light*p)/v["light"] for p, q in two]    # it cannot lose more than it has
            if min(each) < v["target_gives"] < max(each):
                continue    # so unsure are its wings that this patch cannot tell the two apart
            gives = min(each, key=lambda x: abs(x-v["target_gives"]))
            err = math.hypot(v["err"], rel*gives, depth_err/depth*v["target_gives"])
            if best is None or abs(v["target_gives"]-gives)/err > best[0]:
                best = abs(v["target_gives"]-gives)/err, v, gives, err
        if best is None:
            rows.append(dict(out, verdict="NOT TESTABLE", why="no brightness in the catalogue") if views[0]["im"].light(s, target) is None else dict(out, verdict="NOT EXCLUDED", why="no patch can tell it from the target"))
            continue
        _, v, gives, err = best
        away, fits_ = abs(v["depth"]-gives)/err, abs(v["depth"]-v["target_gives"])/math.hypot(v["err"], depth_err/depth*v["target_gives"], .1*v["target_gives"])
        out.update(needs=min(needs.values()), needs_by_sector=needs, patch=f"{v['sec'].name} {v['name']}", patch_pixels=v["pixels"], patch_depth=v["depth"], patch_err=v["err"], if_target=v["target_gives"], if_this_star=gives)
        gone = away >= 3 and fits_ < 3
        rows.append(dict(out, verdict="EXCLUDED" if gone else "NOT EXCLUDED", sigma=away, by="the light in patches of several sizes",
                         why=f"in a patch of {v['pixels']} pixels the dip is {1e6*v['depth']:.0f} +- {1e6*v['err']:.0f} ppm deep; it would be {1e6*gives:.0f} if this star made it and {1e6*v['target_gives']:.0f} if the target did"))
    R.tables["patches"] = [dict(name=f"{v['sec'].name} {v['name']}", pixels=v["pixels"], transits=v["count"], depth_ppm=1e6*v["depth"], err_ppm=1e6*v["err"], if_target_ppm=1e6*v["target_gives"]) for v in views]
    R.tables["neighbours"] = sorted(rows, key=lambda r: r["arcsec"])
    for kind in ("EXCLUDED", "NOT EXCLUDED", "NOT TESTABLE"):
        R.add(f"neighbours_{kind.lower().replace(' ', '_')}", sum(r["verdict"] == kind for r in rows), None, None, "", f"stars within {NEAR} arcsec, by the depth in patches of several sizes")
    for r in R.tables["neighbours"]:
        R.say(f"{r['who']} at {r['arcsec']:.1f} arcsec: {r['verdict']}"+(f" ({r['sigma']:.1f} sigma)" if "sigma" in r else "")+f", {r['why']}")
    R.check("patches of several sizes", "OK", None, dict(patches=len(views)), f"{len(views)} patches of K2SFF were compared; {sum(r['verdict'] == 'EXCLUDED' for r in rows)} of {len(rows)} neighbours cannot make the dip")


def place_by_kepler(folder, o, depth_=None):
    """Where the Kepler project itself saw the light get lost: the row of its last catalogue (DR25) for this signal, from the images of all quarters with the measured shape of a star on the chip (Bryson et al. 2013), or the row of an earlier one. depth_: as measured here, where the table has none."""
    p = folder/"signals.json"
    rows = (json.loads(p.read_text()).get("archive") or {}).get("rows") or {} if p.is_file() else {}
    for r in [*rows.get("q1_q17_dr25_koi", []), *rows.get("cumulative", [])]:
        try:    # the archive gives text
            period, off, err = (float(r[k]) for k in ("koi_period", "koi_dikco_msky", "koi_dikco_msky_err"))
        except (KeyError, TypeError, ValueError):
            continue
        if err > 0 and abs(period/o["period"]-1) < .001:
            try:    # the same place in two directions, for where.by_kepler()
                east, north, e, n, mag, ra, dec = (float(r[k]) for k in ("koi_dikco_mra", "koi_dikco_mdec", "koi_dikco_mra_err", "koi_dikco_mdec_err", "koi_kepmag", "ra", "dec"))
                depth = 1e-6*float(r.get("koi_depth") or 0) or depth_ or 0
                both = dict(row=dict(off=(east, north), err=(e, n), depth=depth, period=period, magnitude=mag), home=(ra, dec)) if depth > 0 and min(e, n) > 0 else None
            except (KeyError, TypeError, ValueError):
                both = None
            import verdict
            try:
                mag = float(r.get("koi_kepmag"))
            except (TypeError, ValueError):
                mag = None
            return dict(name=r.get("kepoi_name"), off=off, err=err, full="SATUR" in str(r.get("koi_comment")) or (mag is not None and mag < verdict.FULL_KEPLER), both=both)
    return None


def tell_kepler(R, row, stars, target):
    """The neighbours against that place. A star falls out only by positive evidence (verdict.pixel_evidence): if the star fills its pixels (< 11.5 mag or SATUR) or pixel evidence as a whole is NOT DECIDED, no neighbour is excluded."""
    import verdict
    off, err, full = row["off"], row["err"], bool(row.get("full"))
    ev = verdict.pixel_evidence(planet=dict(checks=getattr(R, "checks", []), sources=(getattr(R, "tables", None) or {}).get("sources")), full=full, sectors=0 if full else None, by="Kepler project")
    who = f"the Kepler project itself measured it in the images of all quarters, for {row['name']} (table DR25 of the NASA Exoplanet Archive)"+(". The star is a little too bright for the chip, which that table says too" if full else "")
    if not ev["can_exclude"]:
        R.check("the lost light comes from the star", "NOT DONE", None, dict(offset_arcsec=off, sigma=off/err, full=full, usable=False), f"offset {off:.2f} arcsec, {off/err:.1f} sigma; a pixel is 4.0 arcsec wide; {who}")
    else:
        pair_note = "; holds for the star or a close companion that cannot be told apart" if ev["word"] == "NOT DECIDED" else ""
        R.add("offset", off, err, err, "arcsec", "lost light from the catalogue place of the star, by the Kepler project (koi_dikco_msky)"), R.add("offset_sigma", off/err, None, None, "sigma", "of the offset, by the Kepler project")
        R.check("the lost light comes from the star", "DIFFERS" if off > 3*err else "OK", None, dict(offset_arcsec=off, sigma=off/err, full=False, usable=True), f"offset {off:.2f} arcsec, {off/err:.1f} sigma; a pixel is 4.0 arcsec wide; {who}{pair_note}")
    rows, year = [], 2011.4
    for s in stars:
        far = float(np.hypot(*apart(moved(target, year), moved(s, year))))
        if s is not target and far < NEAR:
            if not ev["can_exclude"]:
                rows.append(dict(who=s["who"], arcsec=far, verdict="NOT TESTABLE", by="Kepler project", why=ev["why"] or "no usable place of the lost light to exclude a neighbour"))
                continue
            sure = (far-off)/err
            gone = sure > 3 and far > off+4
            rows.append(dict(who=s["who"], arcsec=far, verdict="EXCLUDED" if gone else "NOT EXCLUDED", sigma=sure, by="Kepler project", why="the place of the lost light by the Kepler project is not there" if gone else "the place of the lost light by the Kepler project is too near"))
    R.tables["neighbours"] = sorted(rows, key=lambda r: r["arcsec"])
    for kind in ("EXCLUDED", "NOT EXCLUDED", "NOT TESTABLE"):
        R.add(f"neighbours_{kind.lower().replace(' ', '_')}", sum(r["verdict"] == kind for r in rows), None, None, "", f"catalogue stars within {NEAR} arcsec, by the place that the Kepler project measured")


def careful(task):
    try:
        return picture(task)
    except (ValueError, OSError, KeyError) as exc:
        return f"{exc}"


def settled(task):
    return task[0].settle(*task[1:])


def _LazyPool(workers):
    # A standalone copy of measure.py can still be imported without the CLI.
    from worker_pool import WorkerPool
    return WorkerPool(workers, "fork")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folder", type=Path, help="the folder of the analysis, which is only read")
    ap.add_argument("out", type=Path, help="where the results go")
    for name, unit in (("period", "days"), ("epoch", "BJD, or as in the light curves"), ("duration", "hours"), ("depth", "ppm")):
        ap.add_argument(f"--{name}", type=float, help=unit)
    ap.add_argument("--within", help="use only saved values whose place holds this text, for a file with several planets")
    ap.add_argument("--signal", metavar="NN", help="the folder is a record of the new pipeline (RECORD.md), and this is the number of the signal")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dip-controls", action="store_true", help="only measure control sites for a measured --signal. Pool dip_controls_NN.jsonl files for --dip-mixture")
    mode.add_argument("--dip-mixture", type=Path, metavar="SITES", help="only audit a measured --signal with off-transit controls (JSONL). Write dip_mixture_NN.json separately")
    ap.add_argument("--mask", nargs=3, action="append", default=[], metavar=("PERIOD", "EPOCH", "HOURS"), help="another planet whose transits are left out")
    ap.add_argument("--at", type=float, nargs="+", default=[2461406.5, 2461771.5, 2462502.5], help="BJD after which a transit is predicted")
    ap.add_argument("--steps", type=int, default=1000, help="steps of the first chains; they grow by themselves until the groups agree")
    ap.add_argument("--workers", type=int, default=None, help="worker processes (or AUTOLAB_WORKERS)")
    args = ap.parse_args(argv)
    try:
        need(args.folder.is_dir(), f"no folder {args.folder}")
        need(not args.out.resolve().is_relative_to(args.folder.resolve()) or args.signal and args.out.name.startswith("measured_"), "the results must not go into the folder of the analysis")
        if args.dip_mixture or args.dip_controls:
            need(args.signal and args.signal.isdigit(), "give the number of a measured --signal")
            need((args.folder/f"planet_{args.signal}.json").is_file(), "need an existing planet measurement")
            need(not args.dip_controls or (args.folder/"data.json").is_file(), "need the light curve manifest")
            sys.path.insert(0, str(HERE))
            import dip_mixture
            if args.dip_controls:
                rows = list(dip_mixture.controls_for(args.folder, args.signal))
                need(any(r["sites"] for r in rows), "no usable off-transit sites")
                name = f"dip_controls_{args.signal}.jsonl"
                data = "".join(json.dumps(row, allow_nan=False)+"\n" for row in rows)
            else:
                need(args.dip_mixture.is_file(), "need the off-transit measurements")
                result = dip_mixture.sensitivity(args.folder, args.signal, args.dip_mixture)
                name = f"dip_mixture_{args.signal}.json"
                data = json.dumps(result, indent=1, allow_nan=False)+"\n"
            args.out.mkdir(parents=True, exist_ok=True)
            (args.out/name).write_text(data)
            return 0
        if _K is None and _K_WHY not in ("", "AUTOLAB_PLAIN=1", "standalone (no measure_kernels.c)"):
            raise _FastFallback(f"measure_kernels.c not used ({_K_WHY}); restart with AUTOLAB_PLAIN=1")
        args.record, others = from_record(args.folder, args.signal) if args.signal else ({}, {})
        args.mask = [*args.mask, *others.values()]
        args.out.mkdir(parents=True, exist_ok=True)
        R = Report(args.out)
        if args.signal:
            R.tables["masked"] = args.record["step1_star.json"]["adopted"].pop("masked")
            args.others_say, args.period_err, args.clock, args.light_says = (args.record["step1_star.json"]["adopted"].pop(k) for k in ("others_say", "period_err", "clock", "light_says"))
        sys.path.insert(0, str(HERE))
        import own
        with _LazyPool(own.workers(PROCESSES, args.workers)) as pool:
            run(args, R, pool)
    except _FastFallback as exc:
        why = str(exc)
        if args.out.is_dir():
            for stale in args.out.glob("remeasured_*.csv"):
                stale.unlink(missing_ok=True)
        print(f"FALLBACK: {why}", file=sys.stderr, flush=True)
        if os.environ.get("AUTOLAB_FAST_EXIT") == "1" or (os.environ.get("AUTOLAB_PLAIN", "") not in ("", "0")):
            return FALLBACK_CODE
        env = {**os.environ, "AUTOLAB_PLAIN": "1", "AUTOLAB_PLAIN_WHY": why}
        cmd = [sys.executable, "-IB", str(Path(__file__).resolve()), *(sys.argv[1:] if argv is None else list(argv))]
        return subprocess.run(cmd, env=env).returncode
    except (ValueError, BrokenProcessPool) as exc:
        print("HOLD", exc)
        return 2
    R.say("done")
    R.write(f"Values of {args.folder.resolve().name} measured again from the light curves and pixel files by remeasure.py. No number was typed.")
    if Path(__file__).resolve() != (args.out/"remeasure.py").resolve():
        shutil.copyfile(__file__, args.out/"remeasure.py")
    return 0


_K = _load_kernels()


if __name__ == "__main__":
    raise SystemExit(main())
