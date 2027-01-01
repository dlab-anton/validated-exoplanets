"""K2 whole-field background bursts measured from outer pixels of K2 target pixel files.

Why this exists:
  In K2 Campaigns 3+, the Kepler/K2 pipeline removes a channel-wide 2D background polynomial
  interpolated from ~4500 dedicated background pixels per channel (Kepler Archive Manual,
  Thompson et al. 2016, KDMC-10008-006, Sec. 2.3.2 & 2.3.6). Localized scattered light and
  optical ghosts (e.g. Mars crossing the C12 focal plane on 2017-01-16 to 2017-02-09, K2 C12
  Data Release Notes DR39) are not removed by FLUX_BKG and carry QUALITY = 0 (Table 2-3 has
  bits 7/13 for Argabrightening and 20-21 for thrusters, none for localized scattered light).
  K2SFF (Vanderburg & Johnson 2014, PASP 126, 948, Sec. 2; Vanderburg et al. 2016, ApJS 222,
  14, Sec. 2.2 & 5.3) and EVEREST (Luger et al. 2016, AJ 152, 100, Sec. 3.1; Luger et al.
  2018, AJ 156, 99, Sec. 3.1) rely on Kepler background subtraction from C3 onward and leave
  burst wings unflagged (EVEREST clips light-curve outliers at 5 sigma, leaving the wings
  around a transit unmasked). Published K2 validation and candidate pipelines (Crossfield et
  al. 2016; Mayo et al. 2018; Livingston et al. 2018; Kruse et al. 2019, Sec. 2.3; Zink et al.
  2020, Sec. 3.2.1) do not check per-cadence outer-pixel background bursts in individual TPFs.

What is ours:
  At each cadence of a K2 TPF, measure the median excess flux per pixel db(t) and its lower
  quartile db25(t) across quiet outer pixels (outside the star's aperture, excluding bright
  neighbour stars) relative to a local two-day running median (removing slow zodiacal drift).
  Scale db(t) into the star's photometric patch: extra(t) = N_ap * db(t) / F_star. Leave out
  a cadence when all three hold:
    1. db(t) > 5 * sigma_b    (published 5-sigma outlier threshold, Luger et al. 2016/2018 Sec. 3.1),
    2. db25(t) > 3 * sigma_25 (whole-field uniformity at 3 sigma / verdict.RARE = 0.0027,
                               rejecting K2 pointing roll where outer stars shift into some
                               pixels and out of others, and single-pixel cosmic rays),
    3. extra(t) > limit       where limit = sqrt(N_in) * white * beta is derived directly from
                              one transit's measured 1-sigma depth error sigma_1 = white * beta /
                              sqrt(N_in), so a single cadence whose extra light in the aperture
                              exceeds N_in * sigma_1 shifts that transit's depth by more than 1 sigma.
"""
import math
from pathlib import Path
import warnings

from astropy.io import fits
import numpy as np
from scipy.ndimage import median_filter

# Published and derived thresholds (no numbers by taste):
SIGMA_OUTER = 5.0    # Luger et al. (2016, Sec. 3.1; 2018, Sec. 3.1): 5-sigma outlier mask
SIGMA_FIELD = 3.0    # 3-sigma (verdict.RARE = 0.0027) lower-quartile whole-field uniformity check
WINDOW_DAYS = 2.0    # +/- 1 day running median removes multi-week zodiacal drift, keeps multi-hour bursts
BJD_K2 = 2454833.0   # Kepler/K2 BKJD offset (Kepler Archive Manual, Sec. 2.3.1)

SOURCES = dict(
    kepler_archive_manual=(
        "Thompson et al. (2016), Kepler Archive Manual (KDMC-10008-006): "
        "Sec. 2.3.1 Table 2-3 (QUALITY bits 7/13 Argabrightening, 20-21 thrusters, no localized scattered-light bit); "
        "Sec. 2.3.2 & 2.3.6 (FLUX_BKG interpolated across ~4500 channel-wide background pixels; Table 2-4 aperture bits 1=collected, 2=optimal)."
    ),
    k2_c12_drn=(
        "K2 Campaign 12 Data Release Notes (DR39, KeplerGO, 'Features and Events - Mars'): "
        "Mars (V ~ -0.2) crossed active silicon 2017-01-16 to 2017-02-09 (relative cadences 1550-2728), "
        "producing scattered light and an optical ghost image."
    ),
    k2sff=(
        "Vanderburg & Johnson (2014, PASP 126, 948, Sec. 2) and Vanderburg et al. (2016, ApJS 222, 14, Sec. 2.2 & 5.3): "
        "subtracted outer-pixel median in C0-C2, relied on Kepler FLUX_BKG from C3 onward, and flagged MOVING thruster cadences."
    ),
    everest=(
        "Luger et al. (2016, AJ 152, 100, Sec. 3.1) and Luger et al. (2018, AJ 156, 99, Sec. 3.1): "
        "masks QUALITY bits 1-9, 11-14, 16-17, relies on Kepler background removal from C3 onward, and iteratively masks 5-sigma light-curve outliers."
    ),
    k2_validations=(
        "Crossfield et al. (2016, ApJS 226, 7), Mayo et al. (2018, AJ 155, 136), Livingston et al. (2018, AJ 156, 78 & 277), "
        "Kruse et al. (2019, ApJS 244, 11, Sec. 2.3), Zink et al. (2020, AJ 159, 154, Sec. 3.2.1): "
        "none tests per-cadence outer-pixel background bursts in individual K2 TPFs."
    ),
    ours=(
        "Our own step: cadence-by-cadence quiet outer-pixel median excess db(t) and lower quartile db25(t) from K2 TPFs "
        "after a two-day local median baseline, scaled into the aperture as extra(t) = N_ap * db(t) / F_star, "
        "masking cadences with db > 5*sigma_b, db25 > 3*sigma_25, and extra > sqrt(N_in) * white * beta."
    ),
)


def aperture_of(ap_bitmap, lc_path=None):
    """Photometric aperture mask of the K2 light curve (EVEREST or K2SFF), or TPF optimal aperture."""
    opt = (ap_bitmap & 2) > 0
    if lc_path is None:
        return opt
    name = Path(lc_path).name.lower()
    try:
        if "everest" in name:
            with fits.open(lc_path) as h:
                for x in h:
                    if x.data is not None and "APERTURE" in x.name.upper() and np.shape(x.data) == opt.shape:
                        mask = np.asarray(x.data) > 0
                        if mask.any():
                            return mask
        elif "k2sff" in name:
            with fits.open(lc_path) as h:
                idx = h[1].header.get("MASKINDE")
                if idx is not None:
                    idx = int(idx)
                    for tbl in ("CIRC_APER_TBL", "PRF_APER_TBL"):
                        if tbl in h and h[tbl].data is not None and 0 <= idx < len(h[tbl].data):
                            mask = np.asarray(h[tbl].data[idx]) > 0
                            if mask.shape == opt.shape and mask.any():
                                return mask
    except Exception:
        pass
    return opt


def _robust_sigma(x):
    """MAD-based Gaussian-equivalent scatter of finite values."""
    v = x[np.isfinite(x)]
    if v.size < 3:
        return 0.0
    med = float(np.median(v))
    sig = 1.4826 * float(np.median(np.abs(v - med)))
    return sig if sig > 0 else float(np.std(v))


def measure_outer(tpf_path, lc_path=None):
    """Measure per-cadence whole-field excess light in outer pixels of a K2 TPF.

    Returns a dict with BJD times, local-baseline-subtracted median excess db_loc (e-/s/px),
    lower-quartile excess db25_loc (e-/s/px), fractional extra light inside the star's patch
    extra = N_ap * db_loc / F_star, robust scatter estimates, and metadata; or None if unusable.
    """
    tpf_path = Path(tpf_path)
    with fits.open(tpf_path) as h:
        ap = np.asarray(h[2].data, int)
        d = h[1].data
        t = np.asarray(d["TIME"], float) + BJD_K2
        q = np.asarray(d["QUALITY"], int)
        flux = np.asarray(d["FLUX"], float)
        campaign = h[0].header.get("CAMPAIGN")
    collected = (ap & 1) > 0
    opt = (ap & 2) > 0
    ap_mask = aperture_of(ap, lc_path)
    if not ap_mask.any():
        ap_mask = opt
    outer = collected & (~ap_mask)
    if int(outer.sum()) < 4:
        outer = collected & (~opt)
    good = np.isfinite(t) & (q == 0)
    if int(good.sum()) < 20 or int(outer.sum()) < 4 or not ap_mask.any():
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        fl_g = flux[good]
        base = np.nanmedian(fl_g, axis=0)
        outer_vals = base[outer]
        fin_o = np.isfinite(outer_vals)
        if int(fin_o.sum()) < 4:
            return None
        med_o = float(np.nanmedian(outer_vals))
        mad_o = 1.4826 * float(np.nanmedian(np.abs(outer_vals[fin_o] - med_o)))
        quiet_outer = outer & np.isfinite(base) & (base <= med_o + SIGMA_FIELD * max(mad_o, 1.0))
        if int(quiet_outer.sum()) < 4:
            quiet_outer = outer & np.isfinite(base)
        df = fl_g[:, quiet_outer] - base[quiet_outer]
        db = np.nanmedian(df, axis=1)
        db25 = np.nanpercentile(df, 25, axis=1)
        ap_flux = np.nansum(fl_g[:, ap_mask], axis=1)
        f_star = float(np.nanmedian(ap_flux[np.isfinite(ap_flux)]))
    tg = t[good]
    ok = np.isfinite(db) & np.isfinite(db25)
    if int(ok.sum()) < 20 or not (f_star > 0):
        return None
    tg, db, db25 = tg[ok], db[ok], db25[ok]
    dt = np.diff(tg)
    dt = dt[dt > 0]
    if not dt.size:
        return None
    cad = float(np.median(dt))
    half_win = max(7, int(round((WINDOW_DAYS / 2.0) / max(cad, 1e-4))))
    win = min(2 * half_win + 1, (len(db) // 2) * 2 - 1)
    if win < 3:
        return None
    db_loc = db - median_filter(db, size=win, mode="nearest")
    db25_loc = db25 - median_filter(db25, size=win, mode="nearest")
    sig_b = _robust_sigma(db_loc)
    sig_25 = _robust_sigma(db25_loc)
    if not (sig_b > 0 and sig_25 > 0):
        return None
    n_ap = int(ap_mask.sum())
    extra = n_ap * db_loc / f_star
    return dict(
        t=tg,
        extra=extra,
        db_loc=db_loc,
        db25_loc=db25_loc,
        sigma_b=sig_b,
        sigma_25=sig_25,
        n_ap=n_ap,
        f_star=f_star,
        n_outer=int(quiet_outer.sum()),
        campaign=int(campaign) if campaign is not None else None,
        file=tpf_path.name,
    )


def limit_for(white, beta, hours, cad):
    """Maximum fractional extra light inside the star's patch that one transit depth can bear.

    A single cadence with extra fractional light e shifts one transit's depth by e / N_in,
    where N_in = (hours / 24) / cad is the number of cadences in one transit. The measured
    1-sigma depth error of a single transit is sigma_1 = white * beta / sqrt(N_in).
    Requiring e / N_in > sigma_1 gives e > sqrt(N_in) * white * beta.
    """
    n_in = max(1.0, (hours / 24.0) / max(cad, 1e-5))
    return math.sqrt(n_in) * float(white) * float(beta)


def burst_cadences(tpf_path, sec, hours, o=None, wide=3.0):
    """Identify cadences of K2 Sector `sec` spoiled by whole-field background bursts.

    Returns (drop_mask, info) where drop_mask is a bool array of len(sec.t).
    When no cadence exceeds the criteria, drop_mask is all False and info['cut'] == 0.
    """
    empty = np.zeros(len(sec.t), bool)
    measured = measure_outer(tpf_path, getattr(sec, "file", None))
    if measured is None:
        return empty, dict(cut=0, file=Path(tpf_path).name, campaign=getattr(sec, "no", None))
    limit = limit_for(sec.white, sec.beta, hours, sec.cad)
    hit = (
        (measured["db_loc"] > SIGMA_OUTER * measured["sigma_b"])
        & (measured["db25_loc"] > SIGMA_FIELD * measured["sigma_25"])
        & (measured["extra"] > limit)
    )
    if not hit.any():
        return empty, dict(
            cut=0,
            limit_ppm=limit * 1e6,
            file=measured["file"],
            campaign=measured["campaign"] if measured["campaign"] is not None else getattr(sec, "no", None),
        )
    hit_t = measured["t"][hit]
    hit_ex = measured["extra"][hit]
    tol = 0.5 * sec.cad
    drop = np.zeros(len(sec.t), bool)
    matched_extra = []
    for k, tk in enumerate(sec.t):
        j = int(np.argmin(np.abs(hit_t - tk)))
        if abs(hit_t[j] - tk) < tol:
            drop[k] = True
            matched_extra.append(float(hit_ex[j]))
    if not drop.any():
        return empty, dict(
            cut=0,
            limit_ppm=limit * 1e6,
            file=measured["file"],
            campaign=measured["campaign"] if measured["campaign"] is not None else getattr(sec, "no", None),
        )
    cut_t = sec.t[drop]
    near_dip = 0
    if o and o.get("period") and o.get("epoch"):
        p, e, half_w = float(o["period"]), float(o["epoch"]), wide * float(hours) / 24.0
        ph = (cut_t - e + p / 2.0) % p - p / 2.0
        near_dip = int(np.sum(np.abs(ph) <= half_w))
    return drop, dict(
        cut=int(drop.sum()),
        near_dip=near_dip,
        times=[float(x) for x in cut_t],
        max_extra_ppm=max(matched_extra) * 1e6,
        limit_ppm=limit * 1e6,
        n_ap=measured["n_ap"],
        n_outer=measured["n_outer"],
        sigma_b_es=measured["sigma_b"],
        file=measured["file"],
        campaign=measured["campaign"] if measured["campaign"] is not None else getattr(sec, "no", None),
    )


def sentence(count):
    """One plain sentence for the page (<= 30 words, no jargon) telling what was left out and why."""
    n = int(count)
    if n <= 0:
        return ""
    noun = "measurement" if n == 1 else "measurements"
    return (
        f"I left out {n} K2 {noun} because extra light across the whole image "
        f"added more brightness inside the star's patch than one dip can bear."
    )
