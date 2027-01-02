"""Optional fixed-shape sensitivity analysis. The ordinary fit and its independent tests stay intact."""
import copy
import hashlib
import json
import math

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit

import verdict


def log_ratio(z):
    """Log density ratio, unit-scale Cauchy versus standard normal."""
    return .5*z*z - np.log1p(z*z) + .5*math.log(2/math.pi)


def calibrate(sites):
    """MLE of the mixing fraction from standardized amplitudes away from transits.

    The derivative of the log likelihood is decreasing. A boundary maximum
    of zero is a measurement. Missing controls are not a measurement.
    """
    z = np.asarray(sites, float)
    if z.ndim != 1 or not z.size or not np.isfinite(z).all():
        raise ValueError("need finite off-transit depths divided by their errors")
    r = np.exp(-log_ratio(z))

    def score(p):
        with np.errstate(divide="ignore", over="ignore"):
            return np.sum((1-r)/(p+(1-p)*r))

    if score(0) <= 0:
        return 0.
    if score(1) >= 0:
        raise ValueError("controls do not identify a clean component")
    return float(brentq(score, 0., 1.))


def posterior(depth, error, chance):
    """Flat prior on signed depth. Integrate over depth, including separated modes.

    Return median, lower and upper errors and each event's marginal
    probability of being clean. Keep the grid fine relative to the sharpest
    possible common peak, even when one event has almost all the precision.
    """
    d, e = np.asarray(depth, float), np.asarray(error, float)
    if (d.ndim != 1 or len(d) < 2 or d.shape != e.shape or
            not np.isfinite(d).all() or not np.isfinite(e).all() or
            np.any(e <= 0) or not 0 <= chance < 1):
        raise ValueError("need multiple finite depths, positive errors and a measured fraction in [0,1)")
    w = e**-2
    sigma = w.sum()**-.5
    if chance == 0:
        return float(np.average(d, weights=w)), sigma, sigma, np.ones(len(d))
    left, right = d.min()-20*e.max(), d.max()+20*e.max()
    count = math.ceil((right-left)*20/sigma)
    if count <= 500000:
        x = np.linspace(left, right, count+1)
        width = 1.
    else:
        # An extremely noisy sector can put an observation thousands of
        # errors away. Resolve all modes without a fine grid across the gaps.
        points = [np.linspace(left, right, 10001)]
        for y, s in zip(d, e):
            offsets = np.geomspace(.025*sigma, 20*s, 1500)
            points.extend(([y], y-offsets, y+offsets))
        x = np.unique(np.concatenate(points))
        width = np.gradient(x)
    log_odds = math.log(chance/(1-chance))
    logp = np.zeros_like(x)
    for y, s in zip(d, e):
        z2 = ((x-y)/s)**2
        logp += np.logaddexp(-.5*z2, log_odds+.5*math.log(2/math.pi)-np.log1p(z2))
    mass = width*np.exp(logp-logp.max())
    mass /= mass.sum()
    low, mid, high = np.interp([.158655254, .5, .841344746], mass.cumsum()-.5*mass, x)
    clean = np.array([mass @ expit(-log_odds-log_ratio((x-y)/s)) for y, s in zip(d, e)])
    return float(mid), float(mid-low), float(high-mid), np.clip(clean, 0., 1.)


def estimate(planet, rates):
    """Compare like with like. Use the same mission and events as depth_mean."""
    rows = verdict._main_kept(planet)
    if not rows:
        raise ValueError("no single depths")
    tel = rows[0]["sector"].split()[0]
    if tel not in rates:
        raise ValueError(f"no off-transit calibration for {tel}")
    p = rates[tel]
    y = np.array([t.get("depth_ppm") for t in rows], float)
    e = np.array([t.get("depth_err_ppm") for t in rows], float)
    depth, down, up, clean = posterior(y, e, p)
    old = verdict.number(planet, "depth_mean")
    if not old or old <= 0 or not math.isclose(old, np.average(y, weights=e**-2), rel_tol=1e-5):
        raise ValueError("single depths do not reproduce the reported positive depth_mean")
    ratio = depth/old
    radius = verdict.number(planet, "planet_radius")
    events = [dict(sector=t["sector"], n=t["n"], clean=float(a)) for t, a in zip(rows, clean)]
    return dict(mission=tel, fraction=p, events=events,
                depth_mean_ppm=depth, err_minus=down, err_plus=up,
                signal_to_noise=2*depth/(down+up),
                depth_ppm=verdict.number(planet, "depth")*ratio if verdict.number(planet, "depth") else None,
                radius_earth=radius*math.sqrt(ratio) if radius and ratio > 0 else None,
                dmm=float(y.mean()/np.median(y)) if np.median(y) > 0 else None)


def projected(planet, result):
    """In-memory sensitivity only. Never erase the original odd/even, timing or scatter evidence."""
    out = copy.deepcopy(planet)
    v = out["values"]
    v["depth_mean"].update(value=result["depth_mean_ppm"], err_minus=result["err_minus"], err_plus=result["err_plus"])
    for key, field in (("depth", "depth_ppm"), ("planet_radius", "radius_earth"), ("signal_to_noise", "signal_to_noise")):
        if key in v or key == "signal_to_noise":
            v.setdefault(key, {})["value"] = result[field]
    weights = {(r["sector"], r["n"]): r["clean"] for r in result["events"]}
    for t in out["transits"]:
        if (t["sector"], t["n"]) in weights:
            t["dip_weight"] = weights[t["sector"], t["n"]]
    out["dip_mixture"] = result
    return out


def calibration(lines):
    """Pool only control measurements. Repeated clocks must not count a file twice."""
    groups, used = {}, set()
    for line in lines:
        row = json.loads(line)
        if not isinstance(row, dict) or not all(row.get(k) for k in ("file", "sector")) or not isinstance(row.get("sites"), list):
            raise ValueError("each control row needs file, sector and a list of standardized depths")
        tel = row["sector"].split()[0]
        name = row["file"]
        if name not in used and row["sites"]:
            groups.setdefault(tel, []).extend(row["sites"])
            used.add(name)
    return {k: calibrate(v) for k, v in groups.items()}, {k: len(v) for k, v in groups.items()}


def verified_light(folder, planet):
    """Only a light-curve diagnostic. Pixel files are needed for actual odds."""
    import measure
    manifest = json.loads((folder/"data.json").read_text())
    paths = {s["file"] for s in planet["sectors"]}
    files = []
    for entry in manifest["files"]:
        name = entry["name"]
        if name not in paths and entry.get("what") != "light curve":
            continue
        path = folder/"data"/name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry.get("sha256"):
            raise ValueError(f"missing or changed light curve {name}")
        kind = measure.kind(path)
        if kind and kind[0] == "light" and "fast-lc" not in name:
            files.append((path, kind[1]))
    if paths - {p.name for p, _ in files}:
        raise ValueError("missing measured light curves")
    return sorted(files)


def sites(sec, sector, orbit, companions=()):
    """Standardized control depths at most once per duration.

    Use the same local baseline, transit template, exposure and error
    model as for a single dip. Mask the known clocks in the entire window.
    Windows may share baseline points, so counts are not independent trials.
    """
    import measure
    days = orbit["hours"]/24
    sig = 1e-6*sector["white_ppm"]*(sector.get("noise_factor") or 1.)
    order = int(sector["polynomial"] or 2)
    hide = abs(measure.phase(sec.t, orbit)) < .65*days
    for other in companions:
        hide |= abs(measure.phase(sec.t, other)) < .65*other["hours"]/24
    clean = sec.t[~hide]
    z = []
    for c in np.arange(sec.t[0]+days, sec.t[-1]-days, max(days, np.ptp(sec.t)/100)):
        if abs(measure.phase(c, orbit)) < 1.15*days or measure.state(sec, c, days)[0] != "kept":
            continue
        if measure.share(clean, c-days/2, c+days/2, sec.cad) < .7:
            continue
        i, x, q = measure.cut(sec, c, days, order, hide)
        if len(i) <= order+2:
            continue
        model = measure.shape(x, sec.cad, orbit)[0]
        v, w = measure.amplitude(sec.y[i]/np.median(sec.y[i]), model, q)
        if w > 0 and np.isfinite(v):
            z.append(float(v*np.sqrt(w)/sig))
    return z


def controls_for(folder, nn):
    """Make JSONL control measurements for pooling across records."""
    import fpp
    import measure
    planet = json.loads((folder/f"planet_{nn}.json").read_text())
    orbit = fpp.orbit(planet, folder/f"planet_{nn}_chain.csv")
    orbit["own"] = {t["n"]: t["beside_the_beat_min"]/1440 for t in planet["transits"] if t.get("beside_the_beat_min")}
    by = {s["file"]: s for s in planet["sectors"]}
    sectors = measure.curves(verified_light(folder, planet), lambda _: None)
    measure.unflattened(sectors, orbit["hours"])
    companions = []
    for f in sorted(folder.glob("planet_*.json")):
        if f.stem != f"planet_{nn}":
            p = json.loads(f.read_text())
            other = {k: verdict.number(p, v) for k, v in (("period","period"), ("epoch","epoch"), ("hours","duration"))}
            if all(other.values()):
                companions.append(other)
    for sec in sectors:
        if sec.file.name not in by:
            continue
        for mask in planet.get("masked", []):
            measure.without(sec, dict(mask, own={int(k): v for k, v in mask.get("own", {}).items()}))
        z = sites(sec, by[sec.file.name], orbit, companions) if len(sec.t) > 50 else []
        yield dict(file=sec.file.name, sector=sec.name, sites=z)


def sensitivity(folder, nn, controls):
    """Read a finished record. Never write a replacement chain, odds or verdict."""
    import fpp
    import measure
    data = controls.read_bytes()
    rates, counts = calibration(data.splitlines())
    given = verdict.inputs(folder, nn)
    planet = given["planet"]
    if not planet:
        raise ValueError("need an existing planet measurement")
    if verdict.number(planet, "signal_to_noise") is not None:
        raise ValueError("a search over durations needs its original trials correction")
    result = estimate(planet, rates)
    changed = projected(planet, result)
    before = verdict.judge(**given)
    after = verdict.judge(**dict(given, planet=changed))
    out = dict(measurement=result, calibration=dict(sites=counts, rates=rates,
               sha256=hashlib.sha256(data).hexdigest()),
               how="Fixed geometry. Signed Gaussian + Cauchy depth, median and central 68.27%. "
                   "Radii use the square root of the depth ratio. Existing odds held fixed. "
                   "A new joint fit and new odds are required before adoption.",
               formal=verdict.formal(changed), baseline=before["verdict"],
               at_fixed_odds=after["verdict"], rules=after["rules"])
    try:
        _, o, _, _, _, selected, fold = fpp.record_fold(folder, nn, changed, lights=verified_light(folder, planet))
        if fold["lost"] or any(t["state"] == "kept" and "dip_weight" not in t for t in selected["transits"]):
            raise ValueError("missing data or no weights for the mission selected by the odds")
        profile = measure.shape(fold["time"], fold["exposure"], o)[0]
        out["odds_curve"] = dict(state="OK", half=sum(t["state"] == "half" for t in selected["transits"]),
                                 fitted_ppm=float(1e6*profile@(1-fold["flux"])/(profile@profile)),
                                 **{k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in fold.items()})
    except (ValueError, OSError) as exc:
        out["odds_curve"] = dict(state="NOT DONE", why=str(exc))
    return out
