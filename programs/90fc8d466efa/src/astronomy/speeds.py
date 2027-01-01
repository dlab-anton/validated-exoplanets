"""The single speeds of Gaia DR4 for one star, and the swing of the star on the clock of the dips.

A heavy body swings its star. From 13 Jupiter masses on it is a brown dwarf, and a dip alone cannot tell it from a planet of the same size. The clock is known from the dips, so nothing is searched: on a circular orbit
the speed of the star is mean - K sin(2 pi phase), with the dip at phase 0. The same was done to validate TOI-4600 c, a planet of 9.4 Earth radii (Mireles et al. 2023, section 3.3), and with these very speeds by
Binnenfeld et al. (2026) and Semedo (2026). What it says is about the star that Gaia measured: a pair of stars beside or behind it does not swing it. So the source of the dips and the odds of another cause are asked as always."""
import csv
import functools
import io
import json
import math
from pathlib import Path
import seal
import re

ADDRESS = "https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE=EPOCH_PARAMETERS_RVS_SINGLE&ID=Gaia%20DR4%20{id}&DATA_STRUCTURE=DATAMODEL_STANDARD&DATA_RELEASE=Gaia%20DR4&FORMAT=csv"
FILE = "followup/gaia_dr4_speeds.csv"
ZERO = 2455197.5    # the times of Gaia are days since this day, in TCB. That runs 18 seconds beside the clock of the transits, and the shortest orbit has seven hours
FEWEST = 10    # valid speeds. Below that the scatter does not tell how large the errors are (Semedo 2026, section 2, asks for the same number)


def bring(record, net=None):
    """The single speeds into the record, once. Nothing, or why there are none."""
    import observers
    import prior
    record = Path(record)
    here = lambda name: json.loads((record/name).read_text()) if (record/name).is_file() else {}
    star = here("identity.json").get("gaia_dr4_source_id")
    if not star:
        return "the record does not say which star of Gaia DR4 this is"
    if not (here("catalogues.json").get("gaia_dr4") or {}).get("all_source_rvs"):
        return "Gaia DR4 has no speeds of it"
    done, body = observers.bring(net or prior.Net(), record, ADDRESS, "single speeds of Gaia DR4", Path(FILE).name, id=star)
    return "" if body is not None else f"NOT DONE: the archive of Gaia gave no single speeds: {done['error']}"


PATH = "gaia_dr4_epoch_astrometry.fits"    # where fpp.from_orbits looks for it


def path(record):
    """The places of the star over the years of Gaia DR4 into the record, once: the odds hold them against orbits of unseen companions (orbits.py). Nothing, or why it is not there; then the odds go on without it, which is never kinder."""
    import archives
    record = Path(record)
    if (record/PATH).is_file():
        return ""
    star = (json.loads((record/"identity.json").read_text()) if (record/"identity.json").is_file() else {}).get("gaia_dr4_source_id")
    if not star:
        return "the record does not say which star of Gaia DR4 this is"
    try:
        body = archives.load(ADDRESS.format(id=star).replace("EPOCH_PARAMETERS_RVS_SINGLE", "EPOCH_ASTROMETRY").replace("FORMAT=csv", "FORMAT=fits"), 180)
    except OSError as exc:
        return f"the archive of Gaia gave no path of the star: {exc}"
    if body[:6] != b"SIMPLE":
        return "the archive of Gaia gave no path of the star, but something else"
    new = record/(PATH+".new")
    new.write_bytes(body)
    new.replace(record/PATH)
    return ""


def read(text):
    """[(day in BJD, km/s, error)] of the speeds that Gaia calls valid (Blomme et al. 2026, section 5)."""
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        try:
            day, v, e = float(r["obs_time_rv"]), float(r["radial_velocity"]), float(r["radial_velocity_error"])
        except (KeyError, TypeError, ValueError):
            continue
        if r.get("rv_invalid_reason") == "0" and e > 0 and all(map(math.isfinite, (day, v, e))):
            out.append((day+ZERO, v, e))
    return out


def swing(rows, period, epoch):
    """(K, its error, chi square for each degree of freedom, how many) by least squares: a line through speed against -sin(phase). If the speeds scatter more than their errors say, the error of K grows with it; it never shrinks.
    Two speeds fit always, so their errors are taken as they are."""
    n = len(rows)
    if n < 2:
        return None
    x = [-math.sin(2*math.pi*(((t-epoch)/period) % 1)) for t, _, _ in rows]
    w = [1/e**2 for *_, e in rows]
    all_ = sum(w)
    mx, mv = sum(a*b for a, b in zip(w, x))/all_, sum(a*r[1] for a, r in zip(w, rows))/all_
    lever = sum(a*(b-mx)**2 for a, b in zip(w, x))
    if lever <= 0:
        return None
    k = sum(a*(b-mx)*(r[1]-mv) for a, b, r in zip(w, x, rows))/lever
    chi = sum(a*(r[1]-mv-k*(b-mx))**2 for a, b, r in zip(w, x, rows))/max(n-2, 1)
    return k, math.sqrt(max(chi, 1.)/lever), chi, n


def loose(chi, free):
    """By how many standard errors the scatter around a fit is wider than the errors say (Wilson and Hilferty). Gaia gives the same number for one speed that never changes, and calls a star variable from 4 on (Katz et al. 2023)."""
    return math.sqrt(4.5*free)*(max(chi, 1e-9)**(1/3)-1+2/(9*free))


VARIES = 4.    # Katz et al. (2023, sections 3.7 and 11) call a star variable when this goodness is above 4 and the chance of the scatter is at most .01; a goodness of 4 is a chance of 3e-5


def still(rows):
    """(goodness for one speed that never changes, that speed)."""
    w = [1/e**2 for *_, e in rows]
    mean = sum(a*r[1] for a, r in zip(w, rows))/sum(w)
    return loose(sum(a*(r[1]-mean)**2 for a, r in zip(w, rows))/(len(rows)-1), len(rows)-1), mean


FARTHEST = 1000.    # km/s: Gaia looks for the speed of a star between minus and plus this (Katz et al. 2023)
SCATTERS = [10**(-1+4*(i+.5)/200) for i in range(200)]    # km/s, .1 to 1000 with equal chance for each factor


def one_wrong(rows):
    """ln of how much likelier "one speed is wrong, the others belong to one steady star" makes these speeds than "all of them scatter by more than their errors". The wrong one is any of them and comes from anywhere in the range that Gaia searches; the steady speed likewise; the scatter has
    any size. No limit is put on how far off a speed has to lie. To leave out the farthest speed and look at the goodness alone would clear pairs too: TIC 251061007, RUWE 5 and a pair in Gaia's own list, falls from 4.2 to 3.5. Of 49 stars on 31 December 2026 the six with one wrong
    speed stand at e^31 and more, and no star that varies above e^4 (.local/experiments/board/205_gaia_velocities, two.py)."""
    def steady(v, var):
        w = [1/x for x in var]
        all_ = sum(w)
        m = sum(a*b for a, b in zip(w, v))/all_
        return -.5*sum(a*(b-m)**2 for a, b in zip(w, v))-.5*sum(math.log(2*math.pi*x) for x in var)+.5*math.log(2*math.pi/all_)-math.log(2*FARTHEST)
    def mean(logs):
        top = max(logs)
        return top+math.log(sum(math.exp(x-top) for x in logs)/len(logs))
    v, var = [r[1] for r in rows], [r[2]**2 for r in rows]
    wrong = mean([steady(v[:i]+v[i+1:], var[:i]+var[i+1:]) for i in range(len(v))])-math.log(2*FARTHEST)
    return wrong-mean([steady(v, [x+s*s for x in var]) for s in SCATTERS])


def alone(text):
    """Does one single speed make the scatter that Gaia's summary tells of? None for too few speeds, else dict(n, all: goodness of all valid ones, rest: goodness without the one whose loss lowers it most, one: that speed, its error and its distance from the others, wrong: one_wrong,
    invalid: the farthest speed that Gaia calls invalid and yet counts in its summary)."""
    rows = read(text)
    if len(rows) < FEWEST:
        return None
    whole, mean = still(rows)
    k = min(range(len(rows)), key=lambda i: still(rows[:i]+rows[i+1:])[0])
    rest, middle = still(rows[:k]+rows[k+1:])
    bad = []
    for r in csv.DictReader(io.StringIO(text)):
        try:
            v, e = float(r["radial_velocity"]), float(r["radial_velocity_error"])
        except (KeyError, TypeError, ValueError):
            continue
        if r.get("rv_invalid_reason") != "0" and math.isfinite(v) and math.isfinite(e):
            bad.append((v, e, v-mean))
    return dict(n=len(rows), all=whole, rest=rest, one=(rows[k][1], rows[k][2], rows[k][1]-middle), wrong=one_wrong(rows), invalid=max(bad, key=lambda b: abs(b[2]), default=None))


SURE = math.log(99)    # one wrong speed is 99 times as likely as a scatter of all: the same 1 per cent that a wrong period may have


WIDE = [0, 8, 12, 16, 20, 28, math.inf]    # km/s: the classes of line width of the table
PAIRS = (10., 50.)    # a goodness that only pairs reach


def pair_share(gaia, table=None):
    """(the chance that scattering velocities come from a companion, one sentence), or None where the table has no such star. The more a star turns, the wider its lines and the more its velocities scatter without any companion, by more than Gaia's errors allow. How often, the field stars tell: velocity_scatter.json
    counts single-looking stars (RUWE below 1.4) of Gaia DR4 by goodness, line width and brightness. Pairs are counted where only they reach (PAIRS) and taken to be as many for each factor in the goodness below it. The share is that number over all stars seen within one unit of the goodness of this one.
    Our own step, not a published one; the test of the velocities is that of Katz et al. (2023)."""
    star, rvs = gaia.get("star") or {}, gaia.get("all_source_rvs") or {}
    try:
        g, mag = float(rvs.get("rv_renormalised_gof") or star["rv_renormalised_gof"]), float(star["phot_g_mean_mag"])
        width = float(rvs.get("vbroad") or "nan")
    except (KeyError, TypeError, ValueError):
        return None
    if not table:
        path = Path(__file__).parent/"velocity_scatter.json"
        table = json.loads(seal.using(path, "program/"+path.name).read_text())
    k = "none" if width != width else str(next(i for i, top in enumerate(WIDE[1:]) if width < top))
    h = {float(a): n for a, n in table["counts"].get("faint" if mag >= 12 else "bright", {}).get(k, {}).items()}
    seen = lambda lo, hi: sum(n for a, n in h.items() if lo <= a < hi)
    here, low = math.floor(2*g)/2, max(VARIES, math.floor(2*g)/2-1)
    near, high = seen(low, here+1.5), here+1.5
    if not near:
        return None
    pairs = seen(*PAIRS)/math.log(PAIRS[1]/PAIRS[0])*math.log(high/low)
    q = min(1., pairs/near)
    lines = "no line width" if k == "none" else f"lines of {width:.0f} km/s"
    return q, f"Of {near} field stars of Gaia with {lines} and a goodness near {g:.1f}, about {100*q:.0f} per cent are pairs"


def told(found):
    """(does the star itself vary, one sentence)."""
    bad = found["invalid"]
    if found["all"] <= VARIES and bad and abs(bad[2]) > 5*bad[1]:
        return False, f"One speed of {bad[0]:.1f} +/- {bad[1]:.1f} km/s makes that, which Gaia itself calls invalid; the {found['n']} valid ones agree within their errors (goodness {found['all']:.1f}; a star varies above {VARIES:.0f})"
    v, e, off_ = found["one"]
    if found["wrong"] > SURE and found["rest"] <= VARIES:
        return False, f"One of its {found['n']} single speeds makes that ({v:.1f} +/- {e:.1f} km/s, {abs(off_):.0f} km/s from the others); the other {found['n']-1} agree within their errors (goodness {found['rest']:.1f}; a star varies above {VARIES:.0f})"
    return True, f"None of its {found['n']} single speeds makes that alone"


def across(rows, period, epoch):
    """The part of a swing that a body in front of the star at the time of the dips cannot bring about on a circular orbit, with the other part in the fit: (size, error, chi2_red), or None."""
    n = len(rows)
    if n < FEWEST:
        return None
    phase = [2*math.pi*(((t-epoch)/period) % 1) for t, _, _ in rows]
    w = [1/e**2 for *_, e in rows]
    base = [[1.]*n, [-math.sin(p) for p in phase], [math.cos(p) for p in phase]]
    a = [[sum(q*x*y for q, x, y in zip(w, u, v)) for v in base]+[sum(q*x*r[1] for q, x, r in zip(w, u, rows))]+[float(i == j) for j in range(3)] for i, u in enumerate(base)]
    for i in range(3):    # Gauss and Jordan: the solution, and the inverse beside it
        p = max(range(i, 3), key=lambda j: abs(a[j][i]))
        a[i], a[p] = a[p], a[i]
        if abs(a[i][i]) < 1e-12:
            return None
        a[i] = [x/a[i][i] for x in a[i]]
        for j in range(3):
            if j != i:
                a[j] = [x-a[j][i]*y for x, y in zip(a[j], a[i])]
    fit = [row[3] for row in a]
    chi = sum(q*(r[1]-sum(f*u[k] for f, u in zip(fit, base)))**2 for k, (q, r) in enumerate(zip(w, rows)))/(n-3)
    return fit[2], math.sqrt(max(chi, 1.)*a[2][6]), chi


def off(rows, epoch, period, epoch_err, period_err):
    """How far the clock can be off at the days of Gaia, as a part of the period."""
    return math.hypot(epoch_err or 0, (period_err or 0)/period*max(abs(t-epoch) for t, *_ in rows))/period


def usable(row, rows):
    """Why the speeds of this star say nothing about a swing, or nothing. row: all_source_rvs of Gaia DR4"""
    if len(rows) < FEWEST:
        return f"Gaia has {len(rows)} valid single speeds of it"
    if re.match("(?i)t", str((row or {}).get("rv_assumed_sb2") or "")):
        return "Gaia sees two sets of lines"    # the lines of two stars blended into one stand still while both stars move
    return ""


# ---- planet, brown dwarf or star? The odds, where the swing alone draws no line
SANTERNE = dict(planet=45.3, dwarf=2.3, star=37.2)    # Kepler's giant candidates after ~50 % of FPs were already removed (Santerne et al. 2016, section 4.1)
# Own addition: prior fitted to OUR open giant-candidate list (.local/experiments/board/72_giants; whole.txt, runs/sample.jsonl, runs/truth3.jsonl):
# 6/98 pass at 11/27 planet recall -> 15.0 % planets; 68 % stopped at star/size (63 % by RVs alone) leaving ~16 % blends -> 65.0 % eclipsing stars;
# brown dwarfs scaled with eclipsing stars at Santerne's 2.3/37.2 ratio -> 4.0 % (not depleted like confirmed hot Jupiters).
MIX = dict(planet=15.0, dwarf=4.0, star=65.0)
GRID = .02    # eccentricities are rounded to this. Accuracy: a grid ten times finer moves the chance by a thousandth of itself
SIDES = [math.pi*(k/4+1/8) for k in range(8)]    # directions of the ellipse, all alike
DARK = [13+67*(k+.5)/34 for k in range(34)]    # masses of the brown dwarfs, even from 13 to 80 Jupiter masses. Ours: the known ones that transit leave a hole just above 13 and have 15 per cent below 30, this has 25
STARS = [80*10**(k/40) for k in range(41)]    # masses of the stars, even in the logarithm from 80 to 800 Jupiter masses. Ours: 42 per cent lie below 0.2 suns, and 31 per cent of the pairs of Triaud et al. (2017) do
# Own addition: 5-point Gauss-Hermite quadrature nodes and normalized weights for integrating over host star mass uncertainty
MASS_GH5 = ((-2.0201828704560856, 0.011257411327720689), (-0.9585724646138185, 0.22207592200561264), (0.0, 0.5333333333333333), (0.9585724646138185, 0.22207592200561264), (2.0201828704560856, 0.011257411327720689))


_companions = functools.lru_cache(1)(json.loads)


def companions():
    path = Path(__file__).resolve().parent/"companions.json"
    return _companions(seal.using(path, "program/"+path.name).read_bytes())


def votes(own=None):
    """[(mass, eccentricity, weight within its class, class)]: one for each known planet, and for brown dwarfs and stars the eccentricities of the known brown dwarfs. The star itself never votes for itself."""
    c = companions()
    dwarfs = [x for x in c["dwarfs"] if x[2] != own]
    kinds = dict(planet=[x for x in c["planets"] if x[2] != own], dwarf=[(m, x) for m in DARK for x in sorted(x[1] for x in dwarfs)[::4]], star=[(m, x) for m in STARS for x in sorted(x[1] for x in dwarfs)[::4]])
    return [(x[0], min(x[1], .9), 1/len(some), kind) for kind, some in kinds.items() for x in some]


def shape(days, period, epoch, e, side):
    """The speed of the star on an ellipse for a swing of one, when what goes round it is in front of it at the epoch."""
    half = math.sqrt((1+e)/(1-e))
    nu = math.pi/2-side
    begin = 2*math.atan(math.tan(nu/2)/half) if abs(math.cos(nu/2)) > 1e-12 else math.pi
    begin -= e*math.sin(begin)
    out = []
    for t in days:
        mean = (2*math.pi*(t-epoch)/period+begin+math.pi) % (2*math.pi)-math.pi
        x = mean+e*math.sin(mean)
        for _ in range(12):
            x -= (x-e*math.sin(x)-mean)/(1-e*math.cos(x))
        nu = 2*math.atan2(half*math.sin(x/2), math.cos(x/2))
        out.append(math.cos(nu+side)+e*math.cos(side))
    return out


def _mass_nodes(star, star_err):
    """[(star_mass, weight)] for Gauss-Hermite integration over host star mass uncertainty."""
    if isinstance(star_err, (tuple, list)):
        em, ep = abs(star_err[0] or 0.), abs(star_err[1] or 0.)
    else:
        em = ep = abs(star_err or 0.)
    if em <= 0 and ep <= 0:
        return [(star, 1.)]
    return [(max(.08, star+math.sqrt(2)*x*(ep if x >= 0 else em)), w) for x, w in MASS_GH5]


def odds(rows, period, epoch, star, pull, off=0., own=None, star_err=0., mix=None):
    """What a companion of the size of Jupiter is, by the speeds of its star: dict(heavy=chance that it has 13 Jupiter masses or more, above_30=the same for 30, star=for 80, sixth=heavy, if brown dwarfs were a sixth of the planets).
    Beforehand the mix fitted to our open giant-candidate list (own addition, MIX), one vote for each known companion, and orbits with their eccentricities; then the likelihood of the speeds, with their mean free, their errors grown to their scatter,
    and host star mass uncertainty integrated by 5-point Gauss-Hermite quadrature (own addition). pull: verdict.pull.
    The odds of light and speeds together are the way of PASTIS (Diaz et al. 2014, Santerne et al. 2015). The votes, our-list mix, and mass integration are ours."""
    circle = swing(rows, period, epoch)
    if not circle:
        return None
    prior_mix = mix or MIX
    w = [1/e**2/max(circle[2], 1.) for *_, e in rows]
    all_ = sum(w)
    mean = sum(a*r[1] for a, r in zip(w, rows))/all_
    days, speed = [r[0] for r in rows], [r[1]-mean for r in rows]
    knots = [(0., 1.)] if off < .003 else [(-math.sqrt(3), 1/6), (0., 2/3), (math.sqrt(3), 1/6)]    # Gauss and Hermite: the clock as unsure as it is
    m_nodes = _mass_nodes(star, star_err)
    sums, terms = {}, []
    for mass, e, weight, kind in votes(own):
        g = round(e/GRID)*GRID
        if g not in sums:
            sums[g] = []
            for knot, share in knots:
                for side in SIDES:
                    x = shape(days, period, epoch+knot*off*period, g, side)
                    mx = sum(a*b for a, b in zip(w, x))/all_
                    sums[g].append((sum(a*(b-mx)**2 for a, b in zip(w, x)), sum(a*(b-mx)*v for a, b, v in zip(w, x, speed)), share/len(SIDES)))
        inv_e = 1/math.sqrt(1-e*e)
        ks = [(pull(mass, period, ms)*inv_e, mw) for ms, mw in m_nodes]
        base_w = weight*prior_mix[kind]
        for a, b, share in sums[g]:
            for k, mw in ks:
                terms.append((k*b-k*k*a/2, base_w*share*mw, kind, mass))
    top = max(t[0] for t in terms)
    part = lambda which: sum(f*math.exp(l-top) for l, f, kind, mass in terms if which(kind, mass))
    planet, light, dark, stars = part(lambda k, m: k == "planet"), part(lambda k, m: k == "dwarf" and m < 30), part(lambda k, m: k == "dwarf" and m >= 30), part(lambda k, m: k == "star")
    whole, more = planet+light+dark+stars, prior_mix["planet"]/6/prior_mix["dwarf"]
    return dict(heavy=(light+dark+stars)/whole, above_30=(dark+stars)/whole, star=stars/whole, sixth=(more*(light+dark)+stars)/(planet+more*(light+dark)+stars))


def eccentric_hide(rows, period, epoch, star, pull, star_radius=0., star_err=0., mass=80., limit_cap=30., drawn=600):
    """Own addition: how eccentric an eclipsing star of `mass` Jupiter masses (default 80, hydrogen-burning limit) must be to hide from these Gaia DR4 speeds, and how likely such an orbit is.
    Evaluated at the exact Gaia DR4 timestamps and errors using Moe & Di Stefano (2017) Eq. (3) (Roche-lobe e_max = 1 - (P/2 d)^(-2/3)) and Eq. (17) as printed (eta = 0.6 - 0.7 / (log10 P - 0.5) for 0.5 < log10 P < 6.0; tidally circularized where eta <= -1 or P <= 2 d), weighted by transit probability (1 + e sin w)/(1 - e^2).
    Returns dict(e_min=minimum e that passes all RV gates or None, p_hide=weighted fraction of eclipsing orbits that hide, e_max=contact limit, mass=mass)."""
    import random
    n = len(rows)
    if n < FEWEST:
        return dict(e_min=None, p_hide=None, e_max=None, mass=mass)
    ep = abs(star_err[1] or 0.) if isinstance(star_err, (tuple, list)) else abs(star_err or 0.)
    m_high = star+ep
    k_cap = pull(limit_cap, period, m_high)
    reach = ((star_radius or 0.)+.1)*.0046505/((star+mass/1047.57)*(period/365.25)**2)**(1/3)
    e_roche = max(0., 1.-(period/2.)**(-2/3)) if period > 2. else 0.    # Moe & Di Stefano (2017) Eq. 3
    e_max = max(0., min(.95, 1.-reach, e_roche))
    days, errs = [r[0] for r in rows], [r[2] for r in rows]
    k0 = pull(mass, period, star)

    def hides(e, side):
        k = k0/math.sqrt(1-e*e)
        synth = [(t, k*v, er) for t, v, er in zip(days, shape(days, period, epoch, e, side), errs)]
        c = swing(synth, period, epoch)
        if not c:
            return False
        chi_exp = 1.+c[2]    # expected reduced chi2 when real Gaussian noise of unit variance is added to the model residual
        err_exp = c[1]*math.sqrt(chi_exp/max(c[2], 1.))
        if c[0]+3*err_exp < 0:    # anti-phase
            return False
        if loose(chi_exp, n-2) > 3.:    # scatter gate
            return False
        tw = swing(synth, 2*period, epoch)
        if tw and abs(tw[0]) > 3*tw[1]*math.sqrt((1.+tw[2])/max(tw[2], 1.)):
            return False
        ac = across(synth, period, epoch)
        if ac and abs(ac[0]) > 3*ac[1]*math.sqrt((1.+ac[2])/max(ac[2], 1.)):
            return False
        return max(c[0], 0.)+3*err_exp < k_cap

    e_min = None
    steps = [round(.05*j, 2) for j in range(1, int(e_max/.05)+1)]
    sides16 = [math.pi*(j/8) for j in range(16)]
    if hides(0., 0.):
        e_min = 0.
    else:
        for e in steps:
            if any(hides(e, s) for s in sides16):
                e_min = e
                break
    rng, top, whole = random.Random(20261228), 0., 0.
    logp = math.log10(max(period, 1e-6))
    eta = (0.6-0.7/(logp-0.5)) if logp > 0.5 else -1e9    # Moe & Di Stefano (2017) Eq. 17 as printed
    alpha = eta+1.
    if e_max <= 0. or alpha <= 0.:    # tidally circularized under Moe & Di Stefano Eq. 3 & Eq. 17
        p_hide = 1. if hides(0., 0.) else 0.
    else:
        for _ in range(drawn):
            e, w = e_max*(rng.random()**(1./alpha)), 2*math.pi*rng.random()
            wt = (1+e*math.sin(w))/(1-e*e)
            whole += wt
            if (e_min is None or e >= max(0., e_min-.05)) and hides(e, w):
                top += wt
                if e_min is None or e < e_min:
                    e_min = round(e, 2)
        p_hide = (top/whole) if whole > 0 else 0.
    return dict(e_min=e_min, p_hide=round(p_hide, 5), e_max=round(e_max, 3), mass=mass)
