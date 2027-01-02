"""Is there one more planet at this star? Looks for further transits in the light curves of a record, after those of the known planets were taken out.

  tools/search RECORD            what is found, and what would have been found: RECORD/search.json
  tools/search RECORD --upside-down   the same light curves turned over, where no planet can be: whatever holds there is a false alarm
  tools/search RECORD --take     the same, and what holds goes into own_signals.json, so that tools/pipe measures and judges it like any other signal

What is searched, how, and what counts is written down in PLAN before any light curve is opened, and its checksum stands in the result. Nothing found is an answer only together with what would have been
found: planets of many sizes are planted into the same light curves and looked for in the same way. A signal found here is no planet and no candidate of anybody. It is a period to look at.
"""
import argparse
from concurrent.futures.process import BrokenProcessPool
import copy
import functools
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
from worker_pool import WorkerPool
import ledger
import measure
import verdict

PLAN = dict(
    periods_days=[.5, 60.],            # from, to
    hours=[1., 1.6, 2.6, 4.2, 6.8, 11.],    # lengths of a dip. Each period is searched with those that suit the density of the star
    lengths_allowed=[.35, 1.25],       # times the length of a central transit on a circular orbit
    steps_per_length=4,                # a dip is tried at every quarter of its length, and neighbouring periods are so close that the farthest transit moves by one step
    multiples=[2, 3, 4],               # a dip found at a period is also tried at these multiples of it: a planet slower than the slowest period shows itself at a half or a third of its own, among empty places
    fuller=1.15,                       # and the multiple is taken if it is this many times as sure. A true double gains 1.41, and at the true period every multiple loses
    transits=3,                        # fewer do not fix a period
    sure=7.1,                          # sigma with the measured noise, the limit of the Kepler search
    above_the_mirror=1.1,              # and this many times the strongest dip in the same light curves turned upside down, where no planet can be
    without_the_strongest=5.,          # sigma that have to be left when the deepest single transit is taken away
    lone=.7,                           # a single event with this share of the whole strength, and nothing left without it, is cut out and the search goes on. Dips of this kind are told apart
    alike=1e-4,                        # chance of the scatter between the single depths
    alike_share=.2,                    # beside its noise, a single depth may differ by this share: a box that stands a quarter of its length aside loses as much. Deep dips would fail for that alone
    wave=1.,                           # the limit of MS3 in Thompson et al. (2018), equation A8: at the same period no brightening may be nearly as strong as the dip. A wave goes up as much as down
    beside_a_known_period=.003,        # a period this near to that of a known planet, or to a simple part or multiple of it, is a rest of that planet
    planted=40)                        # planets put into the light curves, by lot


# Where each test of a find comes from: (key in more.bib, place, what it says there, what is ours about it). It stands in every search.json. A test without a source is not added.
SOURCES = dict(
    transits=("Thompson2018", "appendix A.3.7", "at least three valid transits make a signal", ""),
    sure=("Thompson2018", "appendix A.3.7", "the combined strength is at least 7.1", ""),
    above_the_mirror=("Thompson2018", "section 2.3.2", "the light curves turned upside down show what false alarms look like", "that a dip has to be 1.1 times as strong as the strongest one upside down in the same light curves is our own limit"),
    without_the_strongest=("Thompson2018", "appendix A.3.5", "a signal that one event dominates is no transit: the strongest single one has more than 0.8 of the whole", "we ask for all periods, and for 5 sigma without the strongest one"),
    alike=("Thompson2018", "appendix A.3.5", "the depths of the single transits of a planet should be equal", "the test of the scatter and its limit of 1 in 10,000 are ours"),
    no_wave=("Thompson2018", "appendix A.3.4, equations A5 and A8", "fails if FA2-(primary-positive) is above 1 in the alternative detrending", "the strengths are those of our boxes with the measured noise"),
    no_rest_of_a_known_planet=("Thompson2018", "appendix A.3.6", "a second signal at the period of a known one, or at a simple part or multiple of it, is a rest of it", "the width of 0.3 per cent is ours"))


def plan_sum():
    return hashlib.sha256(json.dumps(PLAN, sort_keys=True).encode()).hexdigest()[:16]


def length(period, density):
    """Hours of a central transit of a small planet on a circular orbit, for a star of this density in g/cm3."""
    return 24*period/math.pi*math.asin(min(1., 1/(4.2083*(period**2*density/1.41)**(1/3))))


ECCENTRIC = .867, 3.03    # the Beta distribution of the eccentricities of 396 planets, Kipping (2013), MNRAS Letters 434, L51


@functools.lru_cache(maxsize=None)
def _lengths(step):
    """How long do transits last, in parts of a central one on a circular orbit? (lengths, share of the transiting planets that last at least as long), for orbits of exp(step/10) radii of the star. The eccentricity is drawn as Kipping (2013)
    has it, the direction of the orbit and the place on the star by chance, each orbit counts with its chance to transit, and no orbit may touch the star. The length is sqrt(1-b^2) sqrt(1-e^2)/(1+e sin w) (Winn 2010, equations 14 to 16)."""
    far, n = math.exp(max(step, .5)/10), 400    # an orbit at the surface of the star itself: round, and no other one
    e = (np.arange(n)+.5)/n*max(1-1/far, 0)
    w = (np.arange(n)+.5)/n*2*math.pi
    e, w = np.meshgrid(e, w)
    much = e**(ECCENTRIC[0]-1)*(1-e)**(ECCENTRIC[1]-1)*(1+e*np.sin(w))/(1-e*e)
    long = np.sqrt(1-e*e)/(1+e*np.sin(w))
    x = np.linspace(0, float(long.max()), 1000)
    order = np.argsort(long.ravel())
    long, much = long.ravel()[order], much.ravel()[order]/much.sum()
    return x, np.array([float((much[i:]*np.sqrt(1-(a/long[i:])**2)).sum()) if (i := int(np.searchsorted(long, a, side="right"))) < len(long) else 0. for a in x])    # b by chance: sqrt(1-b^2) is above a/long with this share


def as_long(period, density, hours):
    """The share of the transiting planets of this period whose transit lasts at least so long. No limit: a long one is only rare, until the orbit would have to pass through the star."""
    x, share = _lengths(round(10*math.log(max(4.2083*(period**2*density/1.41)**(1/3), 1.0001))))
    return float(np.interp(hours/length(period, density), x, share, right=0.))


@functools.lru_cache(maxsize=None)
def _usual(step, rare):
    x, share = _lengths(step)
    return float(x[np.searchsorted(1-share, rare)]), float(x[len(x)-1-np.searchsorted(share[::-1], rare)])


def usual_lengths(period, density, rare):
    """The shortest and the longest transit, in hours, that planets of these periods have, but for this share of them on each side."""
    period = np.atleast_1d(np.asarray(period, float))
    steps = np.rint(10*np.log(np.maximum(4.2083*(period**2*density/1.41)**(1/3), 1.0001))).astype(int)
    every, back = np.unique(steps, return_inverse=True)
    parts = np.array([_usual(int(s), rare) for s in every])[back]
    full = 24*period/math.pi*np.arcsin(np.minimum(1., 1/(4.2083*(period**2*density/1.41)**(1/3))))
    return parts[:, 0]*full, parts[:, 1]*full


# ---------------------------------------------------------------- one light curve

def boxed(task):
    """How deep is a box at every step of one sector? (step, depth, weight with the white noise alone). For one length. The steps are those of a clock that all sectors share."""
    sec, hours, zero = task
    days = hours/24
    step = days/PLAN["steps_per_length"]
    k = np.arange(math.ceil((sec.t[0]+.6*days-zero)/step), math.floor((sec.t[-1]-.6*days-zero)/step)+1)
    if len(k) < 12:
        return None
    bare = copy.copy(sec)
    bare.hide = np.zeros(len(sec.t), bool)
    v, w = measure.boxes(bare, dict(hours=hours, period=1e7, epoch=sec.t[0]-4e6, own=None), zero+k*step, (1.,))
    v, w = v[0], w[0]
    good = np.isfinite(v) & np.isfinite(w) & (w > 0)
    return (k[good], v[good], w[good]/sec.white**2) if good.sum() >= 12 else None


def loud(got):
    """How many times louder than white noise the light is for boxes of this length: by the core and by the wings, so that a restless sector counts less. It is measured where it gets brighter, for no planet does that. With the dips among
    it, a planet was noise to itself: a dip of 18 hours fills a good part of a sector, and one of 30 sigma was left with 5."""
    k, v, w = got
    z = v*np.sqrt(w)
    far = np.abs(k-k[z.argmax()]) > (measure.WIDE+1)*PLAN["steps_per_length"]    # not beside the strongest dip of the sector: the line under it is pulled down there, and the light seems to go up
    for some in (far, np.ones(len(k), bool)):
        up = -z[some & (z < 0)]
        if len(up) > 20:
            break
    return max(1., 1.4826*float(np.median(up)), float(np.percentile(up, 95))/1.96) if len(up) > 5 else math.inf    # nothing brighter at all is no light curve to trust


def events(task):
    """boxed(), with the noise that this light has."""
    got = boxed(task)
    return got and (got[0], got[1], got[2]/loud(got)**2)


# ---------------------------------------------------------------- one light curve

def smaller(sec, minutes=10.):
    """The same light curve in steps of ten minutes. Dips last an hour and longer, and the search is ten times as quick."""
    wide = minutes/1440
    if sec.cad > .6*wide:
        return sec
    bin_ = np.floor((sec.t-sec.t[0])/wide).astype(int)
    n = np.bincount(bin_)
    full = n >= .5*np.median(n[n > 0])
    out = copy.copy(sec)
    out.t, out.y = (np.bincount(bin_, x)[full]/n[full] for x in (sec.t, sec.y))
    out.sap, out.cad = np.full(len(out.t), np.nan), wide
    out.white = measure.white_noise(out.y)
    return out


# ---------------------------------------------------------------- all together

def fold(task):
    """The strongest dip for each of these periods: how sure, where, and the same upside down."""
    k, vw, w, periods, step = task
    out, k = np.zeros((len(periods), 3)), k.astype(float)
    for j, p in enumerate(periods/step):
        i = k*(1/p)    # the rest of a division, three times as quick as %
        i -= np.floor(i)
        i *= p
        i = i.astype(np.int32)
        low = np.bincount(i, w)
        top = np.bincount(i, vw, len(low))
        z = top/np.sqrt(np.where(low > 0, low, np.inf))
        a = int(z.argmax())
        out[j] = z[a], a, -z.min()
    return out


def single(table, period, epoch, step, zero):
    """The single dips at one period: (number, depth, weight), each at the step that lies nearest."""
    k, v, w = table
    at = (zero+k*step-epoch)/period
    n = np.rint(at).astype(int)
    off = np.abs(at-n)*period
    out = {}
    for m in np.unique(n[off < .75*step]):
        some = np.flatnonzero((n == m) & (off < .75*step))
        i = some[off[some].argmin()]
        out[int(m)] = float(v[i]), float(w[i])
    return out


def grid(span, step, low, high):
    """Periods from low to high, so close that the last transit moves by one step from each to the next. That is an even step in the logarithm: a longer period has fewer transits, and each moves by more."""
    return np.geomspace(low, high, max(2, math.ceil(math.log(high/low)*span/step)+1))


def strongest(tables, density, span, zero, pool, low, high):
    """[(sure, period, epoch, hours)] of the best periods of each length, the strongest one upside down, and how many periods were tried."""
    found, mirror, tried = [], (0., None, None), 0
    for hours, table in tables.items():
        k, v, w = table
        step = hours/24/PLAN["steps_per_length"]
        every = grid(span, step, low, high)
        full = np.array([length(p, density) for p in every[::50]])
        full = np.interp(np.arange(len(every)), np.arange(len(every))[::50], full)
        some = every[(hours >= PLAN["lengths_allowed"][0]*full) & (hours <= PLAN["lengths_allowed"][1]*full)]
        if not len(some):
            continue
        tried += len(some)
        got = np.concatenate(pool(fold, [(k, v*w, w, x, step) for x in np.array_split(some, max(1, len(some)//1500))]))
        j = int(got[:, 2].argmax())
        if got[j, 2] > mirror[0]:
            mirror = float(got[j, 2]), float(some[j]), hours
        order = np.argsort(-got[:, 0])[:400]
        kept = []
        for j in order:
            if all(abs(some[j]/p-1) > .002 for _, p, _, _ in kept):
                kept.append((float(got[j, 0]), float(some[j]), zero+(got[j, 1]+.5)*step, hours))
            if len(kept) > 23:
                break
        found += kept
    return sorted(found, reverse=True), mirror, tried


def finer(tables, one, span, zero):
    """The same dip on a grid ten times as fine in period and epoch, with the neighbouring lengths as well."""
    _, period, epoch, hours = one
    best = None
    for h in tables:
        if not .6 < h/hours < 1.7:
            continue
        step = h/24/PLAN["steps_per_length"]
        k, v, w = tables[h]
        t = zero+k*step
        reach = step*period/span
        for p in period+np.linspace(-2, 2, 41)*reach:
            n = np.rint((t-epoch)/p)
            off = t-epoch-n*p
            for shift in np.linspace(-1.5, 1.5, 13)*hours/24/PLAN["steps_per_length"]:
                near = np.abs(off-shift) < .5*step
                low = w[near].sum()
                if low > 0:
                    z = float((v[near]*w[near]).sum()/math.sqrt(low))
                    if best is None or z > best[0]:
                        best = z, float(p), float(epoch+shift), h
    return best


def longer(tables, one, zero):
    """The same dip at two, three or four times the period, if the places between are empty. TOI-7910.01, 77 days, was found at 25.8 with 16 sigma, and two of three dips were missing there."""
    sure, period, epoch, hours = one
    rows = single(tables[hours], period, epoch, hours/24/PLAN["steps_per_length"], zero)
    best = one
    for a in PLAN["multiples"]:
        for j in range(a):
            some = [x for n, x in rows.items() if n % a == j]
            if len(some) < PLAN["transits"]:
                continue
            v, w = (np.array(x) for x in zip(*some))
            z = float((v*w).sum()/math.sqrt(w.sum()))
            if z >= PLAN["fuller"]*sure and z > best[0]:
                best = z, a*period, epoch+j*period, hours
    return best


KIN = [(a, b) for a in (1, 2, 3, 4) for b in (1, 2, 3, 4) if math.gcd(a, b) == 1 and (a == 1 or b == 1)]


def kin(p, q, by):
    """The ratio by which one period is a rest of the other, or None."""
    return next((f"{a}:{b}" for a, b in KIN if abs(p/q*b/a-1) < by), None)


def look(tables, one, known, mirror, zero):
    """What speaks for this dip and what against it. (row, whether it holds)"""
    sure, period, epoch, hours = one
    rows = single(tables[hours], period, epoch, hours/24/PLAN["steps_per_length"], zero)
    if len(rows) < 2:
        return dict(period_days=period, epoch_bjd=epoch, hours=hours, depth_ppm=0., sigma=sure, transits=len(rows), odd_even_sigma=None, strongest_single_sigma=0., tests=dict(transits=dict(holds=False, value=len(rows)))), False
    v, w = (np.array(x) for x in zip(*rows.values()))
    mean = float((v*w).sum()/w.sum())
    z = v*np.sqrt(w)
    top = int((v*w).argmax())
    rest = np.arange(len(v)) != top
    left = float((v[rest]*w[rest]).sum()/math.sqrt(w[rest].sum())) if rest.any() else 0.
    from scipy.stats import chi2
    loose = 1/(1/w+(PLAN["alike_share"]*mean)**2)
    middle = float((v*loose).sum()/loose.sum())
    scatter = float(chi2.sf(((v-middle)**2*loose).sum(), len(v)-1)) if len(v) > 1 else 1.
    odd = np.array([n % 2 for n in rows]) == 1
    parity = abs((v[odd]*w[odd]).sum()/w[odd].sum()-(v[~odd]*w[~odd]).sum()/w[~odd].sum())/math.sqrt(1/w[odd].sum()+1/w[~odd].sum()) if odd.any() and (~odd).any() else None
    k, dips, weight = tables[hours]
    from scipy.special import erfcinv
    up = float(fold((k, dips*weight, weight, np.array([period]), hours/24/PLAN["steps_per_length"]))[0][2])    # TOI-6004: 16 sigma at 2.24 days, and the light goes up by 530 ppm half a turn later
    beside = next((f"{r} of the period of {name}" for name, q in known if (r := kin(period, q, PLAN["beside_a_known_period"]))), None)
    tests = dict(transits=(len(v) >= PLAN["transits"], len(v)), sure=(sure >= PLAN["sure"], sure), above_the_mirror=(sure >= PLAN["above_the_mirror"]*mirror, sure/max(mirror, 1e-9)),
                 without_the_strongest=(left >= PLAN["without_the_strongest"], left), alike=(scatter >= PLAN["alike"], scatter), no_wave=((ms3 := math.sqrt(2)*float(erfcinv(min(1., hours/24/period)))-(sure-up)) <= PLAN["wave"], ms3), no_rest_of_a_known_planet=(beside is None, beside))
    row = dict(period_days=period, epoch_bjd=epoch, hours=hours, depth_ppm=1e6*mean, sigma=sure, transits=len(v), odd_even_sigma=parity, strongest_single_sigma=float(z.max()),
               tests={k: dict(holds=bool(a), value=b if not isinstance(b, float) else float(f"{b:.4g}")) for k, (a, b) in tests.items()})
    return row, all(a for a, _ in tests.values())


def lone(table, hours, zero, total, period=None, epoch=None):
    """Is this strength that of one single dip, seen under every period that touches it? Then its time, strength and depth. Without a period the strongest one upside down is asked about."""
    k, v, w = table
    z = v*np.sqrt(w)
    if period is None:
        i = int(z.argmin())
        return (zero+k[i]*hours/24/PLAN["steps_per_length"], float(-z[i]), float(v[i])) if -z[i] >= PLAN["lone"]*total else None
    step = hours/24/PLAN["steps_per_length"]
    off = zero+k*step-epoch
    near = np.flatnonzero(np.abs(off-np.rint(off/period)*period) < .75*step)
    if not len(near):
        return None
    i = int(near[z[near].argmax()])
    rows = single(table, period, epoch, step, zero)
    a, b = (np.array(x) for x in zip(*rows.values())) if rows else (np.zeros(1), np.ones(1))
    rest = np.arange(len(a)) != int((a*b).argmax())
    left = float((a[rest]*b[rest]).sum()/math.sqrt(b[rest].sum())) if rest.any() else 0.
    return (zero+k[i]*step, float(z[i]), float(v[i])) if z[i] >= PLAN["lone"]*total and left < PLAN["without_the_strongest"] else None


def cleaned(sectors, tables, density, span, zero, pool, low, high, singles, most=12):
    """The strongest dip, after every single event that hid the others was cut out: a flare, a jump, a dip that came once. Each lies under every period, and nothing else could be the strongest beside it.
    TOI-6850: one dip of 17 sigma and one jump of 44 upwards hid a planet with ten transits. Dips that came once are kept in a list, for a planet with a long period makes them too."""
    tried = 0
    for turn in range(most+1):
        found, mirror, n = strongest(tables, density, span, zero, pool, low, high)
        tried += n
        found = sorted((longer(tables, finer(tables, one, span, zero) or one, zero) for one in found), key=lambda x: -x[0])    # the coarse order means little: TOI-5493 c, 78 transits of eight sectors, was the 25th there and is the first
        if not found or turn == most:
            break
        if mirror[0]:    # what is upside down gets the same chance to grow
            k, v, w = tables[mirror[2]]
            over = {mirror[2]: (k, -v, w)}
            _, at, _ = fold((k, -v*w, w, np.array([mirror[1]]), mirror[2]/24/PLAN["steps_per_length"]))[0]
            grown = longer(over, (mirror[0], mirror[1], zero+(at+.5)*mirror[2]/24/PLAN["steps_per_length"], mirror[2]), zero)
            mirror = grown[0], grown[1], mirror[2]
        best = found[0]
        dip = lone(tables[best[3]], best[3], zero, best[0], best[1], best[2]) if best[0] >= PLAN["sure"] else None
        jump = lone(tables[mirror[2]], mirror[2], zero, mirror[0]) if mirror[0] >= PLAN["sure"] else None
        if not dip and not jump:
            break
        sectors = [copy.copy(s) for s in sectors]
        for event, hours in ((dip, best[3]), (jump, mirror[2])):
            if event:
                for s in sectors:
                    keep = np.abs(s.t-event[0]) >= .75*hours/24
                    s.t, s.y, s.sap = s.t[keep], s.y[keep], s.sap[keep]
        if dip:
            singles.append(dict(bjd=dip[0], hours=best[3], depth_ppm=1e6*dip[2], sigma=dip[1]))
        sectors = [s for s in sectors if len(s.t) > 200]
        if not sectors:
            break
        tables = all_events(sectors, zero, pool)
    return sectors, tables, found, mirror, tried


def rounds(sectors, tables, density, known, span, zero, pool, low, high, say=lambda text: None, most=5, singles=None):
    """The strongest dip, then the strongest one after its transits were taken out, and so on. A deep dip lifts the light beside it, because the polynomial leans on both, and so there is something upside down too.
    What is upside down is therefore looked at without the dip that is judged."""
    rows, tried, waiting, mirror, singles = [], 0, None, (0., None, None), [] if singles is None else singles
    for _ in range(most):
        sectors, tables, found, mirror, n = cleaned(sectors, tables, density, span, zero, pool, low, high, singles)
        tried += n
        say(f"{n} periods tried; the strongest dip has {found[0][0]:.1f} sigma, and upside down {mirror[0]:.1f}")
        if waiting:
            row, holds = look(waiting[0], waiting[1], known, mirror[0], zero)
            rows.append(dict(row, holds=holds))
            waiting = None
        best = found[0]
        if best[0] < PLAN["sure"]:
            break
        waiting = tables, best
        o = dict(period=best[1], epoch=best[2], hours=1.3*best[3])
        sectors = [copy.copy(s) for s in sectors]
        for s in sectors:
            measure.without(s, o)
        sectors = [s for s in sectors if len(s.t) > 200]
        if not sectors:
            break
        tables = all_events(sectors, zero, pool)
    if waiting:    # the last round had no time left to look again
        row, holds = look(waiting[0], waiting[1], known, mirror[0], zero)
        rows.append(dict(row, holds=holds))
    seen = [r["period_days"] for r in rows]
    for one in found[:40]:    # and what is left of the noise, to show how near it came
        if len(rows) < 8 and one[3] in tables and not any(kin(one[1], q, .003) for q in seen):    # after the last cut a length may have no light left
            row, holds = look(tables, one, known, mirror[0], zero)
            seen.append(row["period_days"])
            rows.append(dict(row, holds=holds))
    return rows, tried, mirror


# ---------------------------------------------------------------- a star

def sees_most(sectors):
    """(the light curves of the one telescope that sees most, with more than 200 points; which one)."""
    kinds = {}
    for x in sectors:
        kinds.setdefault(x.telescope, []).append(x)
    tel = max(kinds, key=lambda k: sum(len(x.t)*x.cad/measure.white_noise(x.y)**2 for x in kinds[k]))
    return [x for x in kinds[tel] if len(x.t) > 200], tel


def read_star(record, blind=()):
    """Light curves without the known planets, the star, and the known planets."""
    lights, _, _ = measure.survey(record/"data")
    need(lights, "no light curve of a known kind in data/. tools/fetch brings them")
    sectors = measure.curves(lights, lambda text: None)
    star = verdict.read(record/"star.json")
    density, radius = verdict.number(star, "star_density"), verdict.number(star, "star_radius")
    need(density and radius, "star.json has no density or no radius. tools/star makes it")
    known, listed = [], {str(s["number"]).zfill(2): s for s in (verdict.read(record/"signals.json") or {}).get("signals", [])}
    for nn in sorted(set(listed) | {p.stem[7:] for p in record.glob("planet_[0-9][0-9].json")}):
        if nn in blind:
            continue
        v, s = verdict.read(record/f"planet_{nn}.json"), listed.get(nn) or {}
        P, t0, h = ((verdict.number(v, a) or s.get(b)) for a, b in (("period", "period"), ("epoch", "epoch"), ("duration", "duration_hours")))
        if not (P and t0):
            continue
        h = h or length(P, density)
        own = {t["n"]: t["beside_the_beat_min"]/1440 for t in (v or {}).get("transits", []) if t.get("beside_the_beat_min")}
        for x in sectors:
            measure.without(x, dict(period=P, epoch=t0, hours=1.3*h, own=own))
        known.append((s.get("name") or nn, float(P)))
    mine, tel = sees_most(sectors)
    return mine, density, radius, known, tel


def ready(sectors, pool, density):
    """Ten-minute steps, and the order of the polynomial for each sector."""
    o = dict(period=10., epoch=sectors[0].t[0]-3e5, hours=max(1.5, .8*length(5., density)), k=.02, b=.3, a=20., u1=.3, u2=.2)
    out = []
    for s in pool(noise_of, [(smaller(s), o) for s in sectors]):
        if s.sites >= 12:
            out.append(s)
    need(out, "no light curve is long enough to measure its noise")
    return out


def noise_of(task):
    return measure.noise(*task)


def all_events(sectors, zero, pool):
    out = {}
    for hours in PLAN["hours"]:
        got = [x for x in pool(events, [(s, hours, zero) for s in sectors]) if x is not None]
        if got:
            out[hours] = tuple(np.concatenate(x) for x in zip(*got))
    return out


def plant(sectors, density, radius, span, tables, zero, pool, seed=20261225):
    """Planets by lot in the same light curves: which of them come back? Each is looked for around its own period, with the same steps and the same limit."""
    rng, rows = np.random.default_rng(seed), []
    low, high = PLAN["periods_days"][0], min(PLAN["periods_days"][1], span/3)
    # how sure would a dip of this depth be at this period and length?
    def noise_at(P, h):
        k, _, w = tables[min(tables, key=lambda x: abs(math.log(x/h)))]
        return 1/math.sqrt(w.sum()*(h/24/PLAN["steps_per_length"])/P)
    tasks = []
    for _ in range(PLAN["planted"]):
        P, b, z = math.exp(rng.uniform(math.log(low), math.log(high))), rng.uniform(0, .8), rng.uniform(5, 16)
        h = max(.7, length(P, density)*math.sqrt(1-b*b))
        depth = z*noise_at(P, h)
        tasks.append((sectors, P, sectors[0].t[0]+rng.uniform(0, P), h, depth, b, density, zero, span, z))
    for r in pool(come_back, tasks):
        rows.append(dict(r, earth_radii=math.sqrt(r["depth_ppm"]*1e-6)*radius*109.1))
    return rows


def come_back(task):
    sectors, P, t0, h, depth, b, density, zero, span, wanted = task
    mine = []
    o = dict(period=P, epoch=t0, hours=h, k=math.sqrt(depth), b=b, a=4.2083*(P**2*density/1.41)**(1/3), u1=.35, u2=.25)
    for s in sectors:
        x = copy.copy(s)
        x.y = s.y-depth*measure.shape(measure.phase(s.t, o), s.cad, o)[0]
        mine.append(x)
    best = None
    for hours in PLAN["hours"]:
        if not .5 < hours/h < 2.:
            continue
        got = [x for x in map(events, [(s, hours, zero) for s in mine]) if x is not None]
        if not got:
            continue
        table = tuple(np.concatenate(x) for x in zip(*got))
        step = hours/24/PLAN["steps_per_length"]
        near = P+np.arange(-6, 7)*step*P/span
        out = fold((table[0], table[1]*table[2], table[2], near[near > .3], step))
        j = int(out[:, 0].argmax())
        n = len(single(table, float(near[near > .3][j]), zero+(out[j, 1]+.5)*step, step, zero))
        if best is None or out[j, 0] > best[0]:
            best = float(out[j, 0]), n
    sure, n = best or (0., 0)
    return dict(period_days=P, hours=h, depth_ppm=1e6*depth, impact=b, expected_sigma=wanted, sigma=sure, transits=n, found=bool(sure >= PLAN["sure"] and n >= PLAN["transits"]))


def reach(rows, tables, radius, density):
    """What size would have been found, by period: from the noise, and lowered by what the planted ones lost."""
    good = [r["sigma"]/r["expected_sigma"] for r in rows if r["expected_sigma"] > 7 and r["transits"] >= PLAN["transits"]]
    kept = float(np.median(good)) if len(good) > 4 else None
    out = []
    for a, b in ((.5, 1), (1, 3), (3, 10), (10, 30), (30, 60)):
        P = math.sqrt(a*b)
        h = .8*length(P, density)
        k, _, w = tables[min(tables, key=lambda x: abs(math.log(x/h)))]
        depth = PLAN["sure"]/math.sqrt(w.sum()*(h/24/PLAN["steps_per_length"])/P)/(kept or 1)
        some = [r for r in rows if a <= r["period_days"] < b]
        out.append(dict(from_days=a, to_days=b, earth_radii=float(f"{math.sqrt(depth)*radius*109.1:.3g}"), planted=len(some), came_back=sum(r["found"] for r in some)))
    return kept, out


def version():
    """The commit of the whole program, or None where there is no git. The sum of this file alone says nothing about measure.py, which reads the light."""
    import subprocess
    got = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True)
    return got.stdout.strip() or None


def lacking(record):
    """The light that should be there and is not: a search without it is not the whole search."""
    data = verdict.read(Path(record)/"data.json") or {}
    return "; ".join(sorted({f"{x.get('mission', '')} {x.get('no', '')}: {x.get('why') or 'no light curve'}".strip() for x in data.get("not_found") or []}))[:600] or None


def program_sum():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]


def search(record, pool, say=print, blind=(), over=False, again=False):
    begin = time.monotonic()
    sectors, density, radius, known, tel = read_star(record, blind)
    if over:
        for s in sectors:
            s.y = 2*np.nanmedian(s.y)-s.y
    sectors = ready(sectors, pool, density)
    before = None if blind or over or again else ledger.searched(record, tel, [s.file.name for s in sectors], [p for _, p in known], plan_sum(), program_sum())
    if before:    # the same light, the same planets taken out, the same plan and program: the answer is there
        say(f"this very search was made already: {before}. --again makes it once more")
        return json.loads(before.read_text())
    zero, span = float(min(s.t[0] for s in sectors)), float(max(s.t[-1] for s in sectors)-min(s.t[0] for s in sectors))
    tables = all_events(sectors, zero, pool)
    say(f"{len(sectors)} light curves of {tel} over {span:.0f} days, {sum(len(s.t)*s.cad for s in sectors):.0f} days of data, {len(known)} known signals taken out")
    low, high = PLAN["periods_days"][0], min(PLAN["periods_days"][1], span/2)
    singles = []
    rows, tried, mirror = rounds(sectors, tables, density, known, span, zero, pool, low, high, say, singles=singles)
    rows.sort(key=lambda r: (-r["holds"], -r["sigma"]))
    planted = plant(sectors, density, radius, span, tables, zero, pool)
    kept, limits = reach(planted, tables, radius, density)
    out = dict(what_this_is="A search for further planets of this star. The plan was fixed before. `found` has the strongest dips, whether they hold or not. `reach` says what would have been found.",
               plan=PLAN, plan_sum=plan_sum(), sources={k: dict(zip(("paper", "place", "says", "ours"), v)) for k, v in SOURCES.items()}, program=program_sum(), at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), telescope=tel, version=version(), lacking=lacking(record),
               light_curves=[dict(name=s.name, file=s.file.name) for s in sectors], days_of_data=float(sum(len(s.t)*s.cad for s in sectors)), span_days=span, known=[dict(name=n, period_days=p) for n, p in known],
               periods_tried=tried, strongest_upside_down=dict(sigma=mirror[0], period_days=mirror[1], hours=mirror[2]), found=rows, came_once=sorted(singles, key=lambda x: -x["sigma"]), planted=planted, planted_keep=kept, reach=limits, seconds=round(time.monotonic()-begin, 1))
    if blind or over:    # a test, and no result
        return dict(out, blind=list(blind), upside_down=over, cannot={nn: why for nn in blind if (why := beyond(record, nn, tables, zero, density, high))})
    (record/"search.json").write_text(json.dumps(out, indent=1, allow_nan=False)+"\n")
    ledger.file_search(record, record/"search.json")    # under its key, where no later search writes over it
    for r in rows[:5]:
        bad = [k.replace("_", " ") for k, t in r["tests"].items() if not t["holds"]]
        say(f"  {'HOLDS' if r['holds'] else 'no   '} {r['period_days']:.5f} d, {r['sigma']:.1f} sigma, {r['depth_ppm']:.0f} ppm, {r['transits']} transits"+(f": fails on {', '.join(bad)}" if bad else ""))
    if singles:
        say(f"  {len(singles)} dips came once, the strongest at BJD {out['came_once'][0]['bjd']:.3f} with {out['came_once'][0]['sigma']:.1f} sigma. A planet with a long period makes such a dip, and so do many other things")
    say("would have been found: "+", ".join(f"{x['earth_radii']:.2g} Earth radii at {x['from_days']:g} to {x['to_days']:g} days" for x in limits)+f". {sum(r['found'] for r in planted)} of {len(planted)} planted ones came back")
    return out


def take(record, out, say=print):
    """What holds, as signals of our own. The numbers follow those that are there."""
    p = record/"own_signals.json"
    own = json.loads(p.read_text()) if p.is_file() else dict(what_this_is="Signals that no public list has.", signals=[])
    listed = [s for s in (verdict.read(record/"signals.json") or {}).get("signals", [])]
    taken = {str(s["number"]).zfill(2) for s in [*listed, *own["signals"]]}
    new = 0
    for r in out["found"]:
        if not r["holds"] or any(kin(r["period_days"], float(s["period"]), .003) for s in own["signals"] if s.get("period")):
            continue
        no = next(f"{k:02d}" for k in range(1, 99) if f"{k:02d}" not in taken)
        taken.add(no)
        who = (verdict.read(record/"identity.json") or {}).get("name") or record.name
        own["signals"].append(dict(number=no, name=f"{who} signal {no}", names=[], period=r["period_days"], epoch=r["epoch_bjd"], duration_hours=r["hours"], depth_ppm=r["depth_ppm"], listed_by="this project", found_by=f"tools/search, plan {out['plan_sum']}"))
        new += 1
    if new:
        p.write_text(json.dumps(own, indent=1, ensure_ascii=False)+"\n")
    say(f"{new} taken into own_signals.json. tools/pipe judges them" if new else "nothing to take")
    return new


def beat_of(record, nn):
    """Period, epoch and length of a signal, as measured or else as listed."""
    v = verdict.read(Path(record)/f"planet_{nn}.json")
    s = next((s for s in (verdict.read(Path(record)/"signals.json") or {}).get("signals", []) if str(s["number"]).zfill(2) == nn), {})
    return tuple(verdict.number(v, a) or s.get(b) for a, b in (("period", "period"), ("epoch", "epoch"), ("duration", "duration_hours")))


def beyond(record, nn, tables, zero, density, high):
    """Why the search could not find this signal, however sure it is, or None. Then that it was not found says nothing. TOI-4185.02 has two transits in the light curves, and three are asked for. TOI-5735.02 goes
    round in 0.304 days, and the search begins at half a day."""
    P, t0, h = beat_of(record, nn)
    most = PLAN["multiples"][-1]*high
    if P < PLAN["periods_days"][0]:
        return f"its period of {P:.4g} days is shorter than the {PLAN['periods_days'][0]:g} days with which the search begins"
    if P > most:
        return f"its period of {P:.4g} days is longer than the {most:.4g} days that the search reaches"
    h = h or length(P, density)
    hours = min(tables, key=lambda x: abs(math.log(x/h)))
    n = len(single(tables[hours], P, t0, hours/24/PLAN["steps_per_length"], zero))    # places with data where a transit was due, whatever is there
    return f"the light curves hold {n} of its transits, and the search asks for {PLAN['transits']}" if n < PLAN["transits"] else None


def told(record, nn, period, words):
    """Whether the search found a signal that it was not told of. None if it could not have found it."""
    (Path(record)/f"blind_{nn}.json").write_text(json.dumps(dict(what_this_is="The search of this star, without a word about this signal. Did it find it?", period_days=period, found=None if words.startswith("cannot be asked") else words.startswith("found as"), words=words, plan=plan_sum()), indent=1)+"\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("--take", action="store_true")
    ap.add_argument("--blind", nargs="+", default=[], metavar="NN", help="these signals are not taken out and not told. Are they found? The answer goes into blind_NN.json, as a second witness of a signal that nobody else has seen")
    ap.add_argument("--upside-down", action="store_true", dest="over", help="a test: how many false alarms come out of these light curves? Nothing is written")
    ap.add_argument("--again", action="store_true", help="although the very same search was made already")
    ap.add_argument("--workers", type=int, default=max(1, min(16, (os.cpu_count() or 4)-2)))
    a = ap.parse_args()
    try:
        need((a.record/"data").is_dir(), f"{a.record} has no light curves")
        with WorkerPool(a.workers, "spawn") as many:
            out = search(a.record.resolve(), many, lambda text: print(text, flush=True), a.blind, a.over, a.again)
        if a.blind:
            for nn in a.blind:
                P = beat_of(a.record, nn)[0]
                hit = next(((r, k) for r in out["found"] if (k := kin(r["period_days"], P, .002))), None)
                words = f"found as {hit[0]['period_days']:.5f} d ({hit[1]}), {hit[0]['sigma']:.1f} sigma, {'holds' if hit[0]['holds'] else 'fails on '+', '.join(k for k, t in hit[0]['tests'].items() if not t['holds'])}" if hit else f"cannot be asked: {out['cannot'][nn]}" if nn in out["cannot"] else "not found"
                told(a.record, nn, P, words)
                print(f"BLIND {a.record.name} {nn} {P:.5f} d: {words}")
        elif a.over:
            for r in out["found"]:
                if r["holds"]:
                    print(f"FALSE ALARM {a.record.name} {r['period_days']:.5f} d, {r['sigma']:.1f} sigma, {r['transits']} transits")
            print(f"UPSIDE DOWN {a.record.name} {sum(r['holds'] for r in out['found'])} of {len(out['found'])} hold")
        elif a.take:
            take(a.record.resolve(), out)
        return 0
    except (ValueError, OSError, BrokenProcessPool) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
