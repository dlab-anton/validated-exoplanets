"""Exact-output C99 acceleration layer for scoring inside fpp.py + TRICERATOPS 1.1.0.

Preserves every random draw order and every scenario's lnZ for the same random seed:
  1. Portable C99 kernels (fpp_kernels.c, built via fast.built on any CPU, no AVX-512 required):
     - Exact PyTransit QuadraticModel(interpolate=False) without Numba JIT startup
     - Fused dilution + chi2/2 with proven lower bound (zero pos_floor, fallback to full eval outside proven domain)
     - Exact secondary-eclipse filter (full 25-point eval, t=0 closed-form first + early exit)
     - Exact PPoly cubic splines matching SciPy InterpolatedUnivariateSpline
     - Single-pass prior samplers (sample_rp, sample_q) and lazy geometric transit masks
  2. Exact scenario-level optimizations (no inter-scenario pruning and no cross-run checkpoints:
     every trial and every scenario lnZ is self-contained and exact alone):
     - Skip dead stellar_relations calls in PTP/PEB and duplicate flux_relation calls across filters
     - Evaluate companion flux ratios, contrast curves, LDCs, and Unseen priors on transiting draws only
     - Cache parsed background star tables, vectorized background LDCs, and contrast-curve CSVs
"""
import contextlib
import ctypes
import math
import os
from pathlib import Path
import shutil

import numpy as np
from scipy.interpolate import PPoly

import fast

HERE = Path(__file__).resolve().parent
vp, i64, f64, i32 = ctypes.c_void_p, ctypes.c_int64, ctypes.c_double, ctypes.c_int

CALLS = dict(
    eval_quad_z_s_export=(f64, [f64, f64, f64, f64]),
    min_flux_bound_export=(f64, [f64, f64, f64]),
    eval_pv_c=(None, [i64, i64, vp, f64, i64, vp, vp, vp, vp, vp, vp, vp, vp, vp]),
    score_fused_c=(None, [i64, i64, vp, vp, f64, f64, i64, f64, i32, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp]),
    filter_sec_eclipse_c=(None, [i64, f64, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp]),
    eval_ppoly_c=(None, [i64, vp, i32, vp, vp, vp, vp, vp, i32, vp]),
    stellar_relations_c=(None, [i64, vp, vp, i32, vp, i32, i32, vp, vp, vp, vp, vp, vp, vp, vp, vp, i32, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp]),
    sample_rp_c=(None, [i64, vp, vp, i32, i32]),
    sample_q_c=(None, [i64, vp, f64, f64, f64]),
    transit_mask_planet_c=(i64, [i64, vp, vp, f64, vp, i32, f64, vp, i32, vp, vp, vp, vp, vp]),
    transit_mask_eb_lazy_c=(None, [i64, vp, vp, vp, i32, vp, i32, f64, f64, vp, vp, vp, i32, vp, vp, vp, vp, vp, i32, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp, vp]),
    mt_skip_doubles_c=(None, [vp, vp, i64]),
    mt_rand_scale_c=(None, [vp, vp, i64, f64, vp]),
    mt_beta_ecc_c=(None, [vp, vp, vp, vp, i64, f64, f64, vp]),
    mt_powerlaw_c=(None, [vp, vp, i64, f64, vp]),
    mt_sample_rp_c=(None, [vp, vp, i64, vp, vp, i32, i32]),
    mt_sample_q_c=(None, [vp, vp, i64, vp, f64, f64, f64]),
)

_LIB = None
_LIB_TRIED = False
LAST_ERROR = ""
_PPOLY = {}
_CC_CACHE = {}
_TRILEGAL_CACHE = {}
_BG_LDC_CACHE = {}
_CLEAR = 80.0
_IN_PLAIN = False


def clear_star_caches():
    """Drop per-star contrast-curve, background-field, and background-LDC caches between stars."""
    _CC_CACHE.clear()
    _TRILEGAL_CACHE.clear()
    _BG_LDC_CACHE.clear()


def plain():
    """True when AUTOLAB_PLAIN is set (and non-zero) or inside a spot-check plain-mode block."""
    v = os.environ.get("AUTOLAB_PLAIN", "")
    return _IN_PLAIN or bool(v and v != "0")


@contextlib.contextmanager
def plain_mode():
    """Temporarily force the unmodified TRICERATOPS + PyTransit path inside this process."""
    global _IN_PLAIN
    was, _IN_PLAIN = _IN_PLAIN, True
    try:
        yield
    finally:
        _IN_PLAIN = was


def _self_test(lib):
    """Verify compiled C library on synthetic transits, scoring, and bounds before accepting it."""
    t = np.linspace(-0.06, 0.06, 30, dtype=np.float64)
    k = np.array([0.1, 0.5, 1.2], dtype=np.float64)
    p = np.array([3.5, 5.0, 2.0], dtype=np.float64)
    a = np.array([10.0, 12.0, 6.0], dtype=np.float64)
    inc = np.array([1.54, 1.50, 1.56], dtype=np.float64)
    ecc = np.array([0.0, 0.3, 0.1], dtype=np.float64)
    w = np.array([1.57, 0.8, 2.4], dtype=np.float64)
    u1 = np.array([0.3, 0.4, 0.2], dtype=np.float64)
    u2 = np.array([0.2, 0.1, 0.3], dtype=np.float64)
    out = np.empty((3, 30), dtype=np.float64)
    lib.eval_pv_c(3, 30, t.ctypes.data, 0.00139, 5, k.ctypes.data, p.ctypes.data, a.ctypes.data,
                  inc.ctypes.data, ecc.ctypes.data, w.ctypes.data, u1.ctypes.data, u2.ctypes.data, out.ctypes.data)
    if not (np.all(np.isfinite(out)) and out[0, 15] < 0.995 and out[0, 0] == 1.0 and out[2, 15] == 0.0):
        return False
    # Verify k >= 0.85 (including k = 1.0) returns NAN from min_flux_bound_export (full fallback)
    if not (math.isnan(lib.min_flux_bound_export(0.85, 0.3, 0.2)) and math.isnan(lib.min_flux_bound_export(1.0, 0.3, 0.2))):
        return False
    chi2 = np.empty(3, dtype=np.float64)
    r1 = np.zeros(3, dtype=np.float64)
    lib.score_fused_c(3, 30, t.ctypes.data, out[0].copy().ctypes.data, 1e-4, 0.00139, 5, 80.0, 0,
                      k.ctypes.data, p.ctypes.data, a.ctypes.data, inc.ctypes.data, ecc.ctypes.data,
                      w.ctypes.data, u1.ctypes.data, u2.ctypes.data, r1.ctypes.data, 0, 0, chi2.ctypes.data)
    if not (abs(chi2[0]) < 1e-12 and (np.isinf(chi2[2]) or chi2[2] > 1e6)):
        return False
    chi2_raw = np.empty(3, dtype=np.float64)
    lib.score_fused_c(3, 30, t.ctypes.data, out[0].copy().ctypes.data, 1e-4, 0.00139, 5, 1e30, 0,
                      k.ctypes.data, p.ctypes.data, a.ctypes.data, inc.ctypes.data, ecc.ctypes.data,
                      w.ctypes.data, u1.ctypes.data, u2.ctypes.data, r1.ctypes.data, 0, 0, chi2_raw.ctypes.data)
    if not (abs(chi2_raw[0]) < 1e-12 and np.isfinite(chi2_raw[2]) and chi2_raw[2] > 1e6):
        return False
    # Verify exact MT19937 C beta/powerlaw/skip stream matches NumPy RandomState bit-for-bit
    rs = np.random.RandomState(7)
    ref_b = rs.beta(0.867, 3.030, size=64)
    st_ref = rs.get_state()
    rs2 = np.random.RandomState(7)
    s0 = rs2.get_state()
    keys = np.ascontiguousarray(s0[1], dtype=np.uint32)
    pos, hg, gv = ctypes.c_int32(s0[2]), ctypes.c_int32(s0[3]), ctypes.c_double(s0[4])
    got_b = np.empty(64, dtype=np.float64)
    lib.mt_beta_ecc_c(keys.ctypes.data, ctypes.byref(pos), ctypes.byref(hg), ctypes.byref(gv), 64, 0.867, 3.030, got_b.ctypes.data)
    return bool(np.array_equal(ref_b, got_b) and pos.value == st_ref[2] and hg.value == st_ref[3] and gv.value == st_ref[4])


def load_lib(source=None, folder=None):
    """Build (once, atomically via fast.built) and load fpp_kernels.so. Returns None and sets LAST_ERROR if unavailable."""
    global _LIB, _LIB_TRIED, LAST_ERROR
    if plain():
        LAST_ERROR = "AUTOLAB_PLAIN=1"
        return None
    if _LIB_TRIED and source is None and folder is None:
        return _LIB
    src = Path(source) if source else HERE / "fpp_kernels.c"
    if not src.is_file():
        LAST_ERROR = f"source file not found: {src}"
        lib = None
    else:
        lib = fast.built(folder=folder, source=src, calls=CALLS, right=_self_test)
        if lib is None:
            if not shutil.which("gcc"):
                LAST_ERROR = "gcc is not installed and no prebuilt kernel exists"
            else:
                LAST_ERROR = f"{src.name} failed to compile, load, or pass self-test"
        else:
            LAST_ERROR = ""
    if source is None and folder is None:
        _LIB, _LIB_TRIED = lib, True
    return lib


def _extract_ppoly(spline):
    """Convert SciPy InterpolatedUnivariateSpline to contiguous C PPoly arrays."""
    pp = PPoly.from_spline(spline._eval_args)
    dx = np.diff(pp.x)
    idx = np.flatnonzero(dx > 0)
    knots = np.ascontiguousarray(np.r_[pp.x[idx], pp.x[idx[-1] + 1]], dtype=np.float64)
    c = pp.c[:, idx]
    return (
        len(idx), knots,
        np.ascontiguousarray(c[0], dtype=np.float64),
        np.ascontiguousarray(c[1], dtype=np.float64),
        np.ascontiguousarray(c[2], dtype=np.float64),
        np.ascontiguousarray(c[3], dtype=np.float64),
    )


def _init_splines(funcs):
    if _PPOLY:
        return
    for name, sp in (
        ("TESS", funcs.flux_spline), ("J", funcs.flux_spline_J), ("H", funcs.flux_spline_H), ("K", funcs.flux_spline_K),
        ("Rad_h", funcs.Rad_spline_Torres), ("Teff_h", funcs.Teff_spline_Torres),
        ("Rad_c", funcs.Rad_spline_cdwrf), ("Teff_c", funcs.Teff_spline_cdwrf),
    ):
        _PPOLY[name] = _extract_ppoly(sp)
    _PPOLY["Vis"] = _PPOLY["TESS"]


def fast_flux_relation(lib, masses, filt="TESS"):
    m = np.ascontiguousarray(masses, dtype=np.float64)
    n_seg, knots, c3, c2, c1, c0 = _PPOLY[filt]
    out = np.empty(m.size, dtype=np.float64)
    lib.eval_ppoly_c(m.size, m.ctypes.data, n_seg, knots.ctypes.data, c3.ctypes.data, c2.ctypes.data, c1.ctypes.data, c0.ctypes.data, 1, out.ctypes.data)
    return out


def fast_stellar_relations(lib, masses, max_r, max_t):
    m = np.ascontiguousarray(masses, dtype=np.float64)
    n = m.size
    mr_s, mt_s = int(np.ndim(max_r) == 0), int(np.ndim(max_t) == 0)
    mr = np.ascontiguousarray([float(max_r)] if mr_s else max_r, dtype=np.float64)
    mt = np.ascontiguousarray([float(max_t)] if mt_s else max_t, dtype=np.float64)
    nh, kh, rh3, rh2, rh1, rh0 = _PPOLY["Rad_h"]
    _, _, th3, th2, th1, th0 = _PPOLY["Teff_h"]
    nc, kc, rc3, rc2, rc1, rc0 = _PPOLY["Rad_c"]
    _, _, tc3, tc2, tc1, tc0 = _PPOLY["Teff_c"]
    out_r, out_t = np.empty(n, dtype=np.float64), np.empty(n, dtype=np.float64)
    lib.stellar_relations_c(
        n, m.ctypes.data, mr.ctypes.data, mr_s, mt.ctypes.data, mt_s,
        nh, kh.ctypes.data, rh3.ctypes.data, rh2.ctypes.data, rh1.ctypes.data, rh0.ctypes.data,
        th3.ctypes.data, th2.ctypes.data, th1.ctypes.data, th0.ctypes.data,
        nc, kc.ctypes.data, rc3.ctypes.data, rc2.ctypes.data, rc1.ctypes.data, rc0.ctypes.data,
        tc3.ctypes.data, tc2.ctypes.data, tc1.ctypes.data, tc0.ctypes.data,
        out_r.ctypes.data, out_t.ctypes.data,
    )
    return out_r, out_t


def _file_key(path):
    st = os.stat(path)
    return (str(path), st.st_dev, st.st_ino, st.st_mtime_ns, st.st_size)


def _cached_cc(cc_file, orig_loader):
    """Proof (contrast curve cache): file_to_contrast_curve is a pure function of the CSV contents;
    keying by (path, dev, ino, mtime_ns, size) avoids re-parsing the same CSV 10+ times per trial."""
    key = _file_key(cc_file)
    val = _CC_CACHE.get(key)
    if val is None:
        val = orig_loader(cc_file)
        if len(_CC_CACHE) > 64:
            _CC_CACHE.clear()
        _CC_CACHE[key] = val
    return val


def _cached_limiting_separation(delta_mags_list, contrast_curve_files, orig_loader):
    seps = None
    for delta_mags, cc_file in zip(delta_mags_list, contrast_curve_files):
        separations, contrasts = _cached_cc(cc_file, orig_loader)
        this_seps = np.interp(delta_mags, contrasts, separations)
        seps = this_seps if seps is None else np.minimum(seps, this_seps)
    return seps


def _cached_trilegal(trilegal_fname, Tmag, orig_trilegal):
    """Proof (TRILEGAL/Gaia field cache): trilegal_results(fname, Tmag) is a pure function of file + Tmag;
    keying by (path, dev, ino, mtime_ns, size, Tmag) avoids 4 identical CSV parses per trial."""
    key = (*_file_key(trilegal_fname), float(Tmag))
    val = _TRILEGAL_CACHE.get(key)
    if val is None:
        val = orig_trilegal(trilegal_fname, Tmag)
        if len(_TRILEGAL_CACHE) > 32:
            _TRILEGAL_CACHE.clear()
        _TRILEGAL_CACHE[key] = val
    return val


def _bg_ldc_lookup(ml, mission, Teffs_comp, loggs_comp, Zs_comp, cache_key):
    """Proof (vectorized background LDC lookup): TRICERATOPS picks the nearest Teff, logg, and Z via
    np.argmin(np.abs(grid - x)), which breaks ties by first occurrence in the LDC table. Ordering the
    unique grid values by their first-occurrence index guarantees exact tie-breaking for every star."""
    cached = _BG_LDC_CACHE.get(cache_key)
    if cached is not None:
        return cached
    if mission == "TESS":
        ldc_Zs, ldc_Teffs, ldc_loggs, ldc_u1s, ldc_u2s = ml.ldc_T_Zs, ml.ldc_T_Teffs, ml.ldc_T_loggs, ml.ldc_T_u1s, ml.ldc_T_u2s
    else:
        ldc_Zs, ldc_Teffs, ldc_loggs, ldc_u1s, ldc_u2s = ml.ldc_K_Zs, ml.ldc_K_Teffs, ml.ldc_K_loggs, ml.ldc_K_u1s, ml.ldc_K_u2s
    uT, uG = np.unique(ldc_Teffs), np.unique(ldc_loggs)
    uT_ord = uT[np.argsort([int(np.flatnonzero(ldc_Teffs == v)[0]) for v in uT])]
    uG_ord = uG[np.argsort([int(np.flatnonzero(ldc_loggs == v)[0]) for v in uG])]
    best_T = uT_ord[np.argmin(np.abs(uT_ord[None, :] - Teffs_comp[:, None]), axis=1)]
    best_G = uG_ord[np.argmin(np.abs(uG_ord[None, :] - loggs_comp[:, None]), axis=1)]
    u1s = np.empty(len(Teffs_comp), dtype=np.float64)
    u2s = np.empty(len(Teffs_comp), dtype=np.float64)
    pair_key = best_T.astype(np.int64) * 100 + np.rint(best_G * 10).astype(np.int64)
    for pk in np.unique(pair_key):
        m = pair_key == pk
        idx0 = int(np.flatnonzero(m)[0])
        mask1 = (ldc_Teffs == best_T[idx0]) & (ldc_loggs == best_G[idx0])
        z_sub, u1_sub, u2_sub = ldc_Zs[mask1], ldc_u1s[mask1], ldc_u2s[mask1]
        zi = np.argmin(np.abs(z_sub[None, :] - Zs_comp[m, None]), axis=1)
        u1s[m], u2s[m] = u1_sub[zi], u2_sub[zi]
    if len(_BG_LDC_CACHE) > 32:
        _BG_LDC_CACHE.clear()
    _BG_LDC_CACHE[cache_key] = (u1s, u2s)
    return u1s, u2s


def _target_ldc(ml, mission, Teff, logg, Z):
    if mission == "TESS":
        ldc_Zs, ldc_Teffs, ldc_loggs, ldc_u1s, ldc_u2s = ml.ldc_T_Zs, ml.ldc_T_Teffs, ml.ldc_T_loggs, ml.ldc_T_u1s, ml.ldc_T_u2s
    else:
        ldc_Zs, ldc_Teffs, ldc_loggs, ldc_u1s, ldc_u2s = ml.ldc_K_Zs, ml.ldc_K_Teffs, ml.ldc_K_loggs, ml.ldc_K_u1s, ml.ldc_K_u2s
    this_Z = ldc_Zs[np.argmin(np.abs(ldc_Zs - Z))]
    this_Teff = ldc_Teffs[np.argmin(np.abs(ldc_Teffs - Teff))]
    this_logg = ldc_loggs[np.argmin(np.abs(ldc_loggs - logg))]
    mask = (ldc_Zs == this_Z) & (ldc_Teffs == this_Teff) & (ldc_loggs == this_logg)
    return float(ldc_u1s[mask].item()), float(ldc_u2s[mask].item())


def _comp_ldc_at_Z(ml, mission, Z, Teffs_comp, loggs_comp, max_teff=10000):
    if mission == "TESS":
        ldc_Zs = ml.ldc_T_Zs
        ldc_at_Z = ml.ldc_T[ldc_Zs == ldc_Zs[np.abs(ldc_Zs - Z).argmin()]]
        Teffs_at_Z, loggs_at_Z = np.array(ldc_at_Z.Teff, dtype=int), np.array(ldc_at_Z.logg, dtype=float)
        u1s_at_Z, u2s_at_Z = np.array(ldc_at_Z.aLSM, dtype=float), np.array(ldc_at_Z.bLSM, dtype=float)
    else:
        ldc_Zs = ml.ldc_K_Zs
        ldc_at_Z = ml.ldc_K[ldc_Zs == ldc_Zs[np.abs(ldc_Zs - Z).argmin()]]
        Teffs_at_Z, loggs_at_Z = np.array(ldc_at_Z.Teff, dtype=int), np.array(ldc_at_Z.logg, dtype=float)
        u1s_at_Z, u2s_at_Z = np.array(ldc_at_Z.a, dtype=float), np.array(ldc_at_Z.b, dtype=float)
    rg = np.clip(np.round(loggs_comp / 0.5) * 0.5, 3.5, 5.0)
    rt = np.clip(np.round(Teffs_comp / 250.0) * 250.0, 3500.0, float(max_teff))
    return ml._table(rt, rg, Teffs_at_Z, loggs_at_Z, u1s_at_Z, u2s_at_Z)


def _score_planets_c(lib, time_, flux, sigma, R_p, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                     companion_fluxratio=None, companion_is_host=False, exptime=0.00139, nsamples=20, lnpi=None):
    n = len(R_p)
    out = np.full(n, np.inf, dtype=np.float64)
    if n == 0:
        return out
    t_arr = np.ascontiguousarray(time_, dtype=np.float64)
    f_arr = np.ascontiguousarray(flux, dtype=np.float64)
    from triceratops import likelihoods as tl
    k = np.ascontiguousarray(R_p * tl.Rearth / (R_s * tl.Rsun), dtype=np.float64)
    p_arr = np.ascontiguousarray(np.full(n, P_orb, dtype=np.float64) if np.ndim(P_orb) == 0 else P_orb, dtype=np.float64)
    a_arr = np.ascontiguousarray(a / (R_s * tl.Rsun), dtype=np.float64)
    inc_arr = np.ascontiguousarray(inc * (np.pi / 180.0), dtype=np.float64)
    ecc_arr = np.ascontiguousarray(ecc, dtype=np.float64)
    w_arr = np.ascontiguousarray((90.0 - argp) * (np.pi / 180.0), dtype=np.float64)
    u1_arr = np.ascontiguousarray(np.full(n, u1, dtype=np.float64) if np.ndim(u1) == 0 else u1, dtype=np.float64)
    u2_arr = np.ascontiguousarray(np.full(n, u2, dtype=np.float64) if np.ndim(u2) == 0 else u2, dtype=np.float64)
    if companion_fluxratio is None:
        r1_arr = np.zeros(n, dtype=np.float64)
    else:
        ratio = companion_fluxratio / (1.0 - companion_fluxratio)
        r1_arr = np.ascontiguousarray(1.0 / ratio if companion_is_host else ratio, dtype=np.float64)
    lnpi_c = np.ascontiguousarray(lnpi, dtype=np.float64) if lnpi is not None else None
    lib.score_fused_c(
        n, len(t_arr), t_arr.ctypes.data, f_arr.ctypes.data, float(sigma), float(exptime), int(nsamples), _CLEAR,
        0, k.ctypes.data, p_arr.ctypes.data, a_arr.ctypes.data, inc_arr.ctypes.data, ecc_arr.ctypes.data, w_arr.ctypes.data,
        u1_arr.ctypes.data, u2_arr.ctypes.data, r1_arr.ctypes.data, 0,
        lnpi_c.ctypes.data if lnpi_c is not None else 0, out.ctypes.data,
    )
    return out


def _score_binaries_c(lib, time_, flux, sigma, R_EB, EB_fluxratio, P_orb, inc, a, R_s, u1, u2, ecc, argp,
                      companion_fluxratio=None, companion_is_host=False, exptime=0.00139, nsamples=20,
                      twin=False, lnpi=None):
    n = len(R_EB)
    out = np.full(n, np.inf, dtype=np.float64)
    if n == 0:
        return out
    from triceratops import likelihoods as tl
    comp = np.zeros(n, dtype=np.float64) if companion_fluxratio is None else np.ascontiguousarray(companion_fluxratio / (1.0 - companion_fluxratio), dtype=np.float64)
    eb = np.ascontiguousarray(EB_fluxratio / (1.0 - EB_fluxratio), dtype=np.float64)
    host, other = (comp, np.ones(n, dtype=np.float64)) if companion_is_host else (np.ones(n, dtype=np.float64), comp)
    dilute = np.ascontiguousarray(other / (host + eb), dtype=np.float64)
    k = R_EB / R_s
    k = np.ascontiguousarray(np.where(np.abs(k - 1.0) < 1e-6, k * 0.999, k), dtype=np.float64)
    p_arr = np.ascontiguousarray(np.full(n, P_orb, dtype=np.float64) if np.ndim(P_orb) == 0 else P_orb, dtype=np.float64)
    axis = np.ascontiguousarray(a / (R_s * tl.Rsun), dtype=np.float64)
    inc_arr = np.ascontiguousarray(inc * (np.pi / 180.0), dtype=np.float64)
    ecc_arr = np.ascontiguousarray(ecc, dtype=np.float64)
    argp_arr = np.ascontiguousarray(argp, dtype=np.float64)
    u1_arr = np.ascontiguousarray(np.full(n, u1, dtype=np.float64) if np.ndim(u1) == 0 else u1, dtype=np.float64)
    u2_arr = np.ascontiguousarray(np.full(n, u2, dtype=np.float64) if np.ndim(u2) == 0 else u2, dtype=np.float64)
    lnpi_c = np.ascontiguousarray(lnpi, dtype=np.float64) if lnpi is not None else None

    if twin:
        keep = (R_EB * tl.Rsun + R_s * tl.Rsun) / (a / 2.0 ** (2.0 / 3.0)) * ((1.0 + ecc_arr * np.sin(argp_arr * (np.pi / 180.0))) / (1.0 - ecc_arr ** 2)) <= 1.0
        if lnpi_c is not None:
            keep &= np.isfinite(lnpi_c)
        j = np.flatnonzero(keep)
    else:
        keep_u8 = np.empty(n, dtype=np.uint8)
        lib.filter_sec_eclipse_c(
            n, float(sigma), k.ctypes.data, p_arr.ctypes.data, axis.ctypes.data, inc_arr.ctypes.data,
            ecc_arr.ctypes.data, argp_arr.ctypes.data, u1_arr.ctypes.data, u2_arr.ctypes.data,
            host.ctypes.data, eb.ctypes.data, dilute.ctypes.data,
            lnpi_c.ctypes.data if lnpi_c is not None else 0, keep_u8.ctypes.data,
        )
        j = np.flatnonzero(keep_u8)

    if len(j) == 0:
        return out

    t_arr = np.ascontiguousarray(time_, dtype=np.float64)
    f_arr = np.ascontiguousarray(flux, dtype=np.float64)
    kj, pj, aj = np.ascontiguousarray(k[j]), np.ascontiguousarray(p_arr[j]), np.ascontiguousarray(axis[j])
    ij, ej = np.ascontiguousarray(inc_arr[j]), np.ascontiguousarray(ecc_arr[j])
    wj = np.ascontiguousarray((90.0 - argp_arr[j]) * (np.pi / 180.0))
    u1j, u2j = np.ascontiguousarray(u1_arr[j]), np.ascontiguousarray(u2_arr[j])
    r1j, r2j = np.ascontiguousarray((eb / host)[j]), np.ascontiguousarray(dilute[j])
    lpj = np.ascontiguousarray(lnpi_c[j]) if lnpi_c is not None else None
    got = np.empty(len(j), dtype=np.float64)
    lib.score_fused_c(
        len(j), len(t_arr), t_arr.ctypes.data, f_arr.ctypes.data, float(sigma), float(exptime), int(nsamples), _CLEAR,
        1, kj.ctypes.data, pj.ctypes.data, aj.ctypes.data, ij.ctypes.data, ej.ctypes.data, wj.ctypes.data,
        u1j.ctypes.data, u2j.ctypes.data, r1j.ctypes.data, r2j.ctypes.data,
        lpj.ctypes.data if lpj is not None else 0, got.ctypes.data,
    )
    out[j] = got
    return out


def _dummy_res(lnZ, M_s=0.0, R_s=0.0, u1=0.0, u2=0.0, P_orb=0.0,
               R_p=0.0, ecc=0.0, inc=0.0, argp=0.0, M_EB=0.0, R_EB=0.0):
    return {
        "M_s": np.array([M_s], dtype=np.float64), "R_s": np.array([R_s], dtype=np.float64),
        "u1": np.array([u1], dtype=np.float64), "u2": np.array([u2], dtype=np.float64),
        "P_orb": np.array([P_orb], dtype=np.float64),
        "inc": np.array([inc], dtype=np.float64), "b": np.array([0.0], dtype=np.float64),
        "R_p": np.array([R_p], dtype=np.float64), "ecc": np.array([ecc], dtype=np.float64),
        "argp": np.array([argp], dtype=np.float64),
        "M_EB": np.array([M_EB], dtype=np.float64), "R_EB": np.array([R_EB], dtype=np.float64),
        "fluxratio_EB": np.zeros(1, dtype=np.float64), "fluxratio_comp": np.zeros(1, dtype=np.float64),
        "lnZ": lnZ if isinstance(lnZ, _LnZ) else float(lnZ),
    }


def _best_idx(logw):
    """Index of the highest-weight finite draw, or None if none are finite."""
    if logw.size == 0:
        return None
    finite = np.isfinite(logw)
    if not np.any(finite):
        return None
    vals = np.where(finite, logw, -np.inf)
    return int(np.argmax(vals))


STATS = None    # of fpp.py: how many draws carry a scenario; it reads the weights and changes nothing


class _LnZ(float):
    """A log evidence that remembers how many draws carry it."""
    draws = None


def _log_mean_exp_masked(logw_masked, N_total):
    """Proof (masked log-mean-exp): Draws outside the transit mask have lnL = -inf (exp(-inf) = 0),
    contributing 0 to sum_i exp(logw_i). Dividing by the full N_total preserves the exact mean."""
    from scipy.special import logsumexp
    if logw_masked.size == 0:
        return -np.inf
    if np.any(np.isposinf(logw_masked)):
        return np.inf
    finite = np.isfinite(logw_masked)
    if not np.any(finite):
        return -np.inf
    z = _LnZ(logsumexp(logw_masked[finite]) - np.log(N_total))
    if STATS:
        z.draws = STATS(logw_masked)
    return z


def _bound_lnprior(ml, is_eb, M_s, plx, masses_comp, fluxratios_comp, contrast_curve_file, filt):
    """Proof (lazy companion prior + filter dedup): Non-transiting draws have lnL = -inf regardless of
    lnprior_companion, and flux_relation depends only on (masses, cc_filt), so evaluating once per unique
    filter on transiting draws yields the exact lnprior_companion for every contributing draw."""
    if contrast_curve_file is None:
        delta_mags = 2.5 * np.log10(fluxratios_comp / (1.0 - fluxratios_comp))
        fn = ml.lnprior_bound_EB if is_eb else ml.lnprior_bound_TP
        lnp = fn(M_s, plx, np.full(delta_mags.shape, 2.2))
        lnp[lnp > 0.0] = 0.0
        lnp[delta_mags > 0.0] = -np.inf
        return lnp
    cc_files, cc_filts = ml.parse_contrast_curves(contrast_curve_file, filt)
    ms_arr = np.array([M_s])
    delta_mags_list, f_by_filt = [], {}
    for cc_filt in cc_filts:
        if cc_filt not in f_by_filt:
            fc = ml.flux_relation(masses_comp, cc_filt)
            f0 = ml.flux_relation(ms_arr, cc_filt)
            fr = fc / (fc + f0)
            f_by_filt[cc_filt] = 2.5 * np.log10(fr / (1.0 - fr))
        delta_mags_list.append(f_by_filt[cc_filt])
    seps = ml.limiting_separation([np.abs(dm) for dm in delta_mags_list], cc_files)
    fn = ml.lnprior_bound_EB if is_eb else ml.lnprior_bound_TP
    lnp = fn(M_s, plx, seps)
    lnp[lnp > 0.0] = 0.0
    bad = delta_mags_list[0] > 0.0
    for dm in delta_mags_list[1:]:
        bad |= dm > 0.0
    lnp[bad] = -np.inf
    return lnp


def _bound_seb_lnprior(ml, M_s, plx, masses_comp, masses_eb, fluxratios_comp, fluxratios_eb, contrast_curve_file, filt):
    if contrast_curve_file is None:
        delta_mags = 2.5 * np.log10(fluxratios_comp / (1.0 - fluxratios_comp) + fluxratios_eb / (1.0 - fluxratios_eb))
        lnp = ml.lnprior_bound_EB(M_s, plx, np.full(delta_mags.shape, 2.2))
        lnp[lnp > 0.0] = 0.0
        lnp[delta_mags > 0.0] = -np.inf
        return lnp
    cc_files, cc_filts = ml.parse_contrast_curves(contrast_curve_file, filt)
    ms_arr = np.array([M_s])
    delta_mags_list, dm_by_filt = [], {}
    for cc_filt in cc_filts:
        if cc_filt not in dm_by_filt:
            f0 = ml.flux_relation(ms_arr, cc_filt)
            fe = ml.flux_relation(masses_eb, cc_filt)
            fr_e = fe / (fe + f0)
            fc = ml.flux_relation(masses_comp, cc_filt)
            fr_c = fc / (fc + f0)
            dm_by_filt[cc_filt] = 2.5 * np.log10(fr_c / (1.0 - fr_c) + fr_e / (1.0 - fr_e))
        delta_mags_list.append(dm_by_filt[cc_filt])
    seps = ml.limiting_separation([np.abs(dm) for dm in delta_mags_list], cc_files)
    lnp = ml.lnprior_bound_EB(M_s, plx, seps)
    lnp[lnp > 0.0] = 0.0
    bad = delta_mags_list[0] > 0.0
    for dm in delta_mags_list[1:]:
        bad |= dm > 0.0
    lnp[bad] = -np.inf
    return lnp


def _bg_lnprior(ml, N_comp, idxs_m, delta_mags, delta_Jmags, delta_Hmags, delta_Kmags, fluxratios_comp, contrast_curve_file, filt):
    if contrast_curve_file is None:
        dm = 2.5 * np.log10(fluxratios_comp[idxs_m] / (1.0 - fluxratios_comp[idxs_m]))
        lnp = np.full(len(idxs_m), np.log((N_comp / 0.1) * (1.0 / 3600.0) ** 2 * 2.2 ** 2))
        lnp[lnp > 0.0] = 0.0
        lnp[dm > 0.0] = -np.inf
        return lnp
    cc_files, cc_filts = ml.parse_contrast_curves(contrast_curve_file, filt)
    by_f = {"J": delta_Jmags, "H": delta_Hmags, "K": delta_Kmags}
    delta_mags_list = [by_f.get(cf, delta_mags)[idxs_m] for cf in cc_filts]
    seps = ml.limiting_separation([np.abs(dm) for dm in delta_mags_list], cc_files)
    lnp = ml.lnprior_background(N_comp, seps)
    lnp[lnp > 0.0] = 0.0
    bad = delta_mags_list[0] > 0.0
    for dm in delta_mags_list[1:]:
        bad |= dm > 0.0
    lnp[bad] = -np.inf
    return lnp


def _bg_beb_lnprior(ml, M_s, N_comp, idxs_m, masses_comp_m, masses_eb_m, fr_comp_table, fr_J, fr_H, fr_K, fr_eb_m, contrast_curve_file, filt):
    if contrast_curve_file is None:
        fr_c = fr_comp_table[idxs_m]
        dm = 2.5 * np.log10(fr_c / (1.0 - fr_c) + fr_eb_m / (1.0 - fr_eb_m))
        lnp = np.full(len(idxs_m), np.log((N_comp / 0.1) * (1.0 / 3600.0) ** 2 * 2.2 ** 2))
        lnp[lnp > 0.0] = 0.0
        lnp[dm > 0.0] = -np.inf
        return lnp
    cc_files, cc_filts = ml.parse_contrast_curves(contrast_curve_file, filt)
    by_f = {"J": fr_J, "H": fr_H, "K": fr_K}
    ms_arr = np.array([M_s])
    delta_mags_list, dm_by_filt = [], {}
    for cf in cc_filts:
        if cf not in dm_by_filt:
            f0 = ml.flux_relation(ms_arr, cf)
            fr_c = by_f.get(cf, fr_comp_table)[idxs_m]
            fc_b = ml.flux_relation(masses_comp_m, cf)
            dist_corr = fr_c / (fc_b / (fc_b + f0))
            fe = ml.flux_relation(masses_eb_m, cf)
            fr_e = (fe / (fe + f0)) * dist_corr
            dm_by_filt[cf] = 2.5 * np.log10(fr_c / (1.0 - fr_c) + fr_e / (1.0 - fr_e))
        delta_mags_list.append(dm_by_filt[cf])
    seps = ml.limiting_separation([np.abs(dm) for dm in delta_mags_list], cc_files)
    lnp = ml.lnprior_background(N_comp, seps)
    lnp[lnp > 0.0] = 0.0
    bad = delta_mags_list[0] > 0.0
    for dm in delta_mags_list[1:]:
        bad |= dm > 0.0
    lnp[bad] = -np.inf
    return lnp


def _mt_state():
    st = np.random.get_state()
    if st[0] != "MT19937":
        return None
    return st, np.ascontiguousarray(st[1], dtype=np.uint32)


def _mt_skip_rand(lib, n):
    got = _mt_state()
    if got is None:
        _ = np.random.rand(n)
        return
    st, keys = got
    pos = ctypes.c_int32(st[2])
    lib.mt_skip_doubles_c(keys.ctypes.data, ctypes.byref(pos), int(n))
    np.random.set_state((st[0], keys, pos.value, st[3], st[4]))


def _mt_rand_scale(lib, n, scale=1.0):
    got = _mt_state()
    if got is None:
        u = np.random.rand(n)
        return np.ascontiguousarray(u if scale == 1.0 else u * scale, dtype=np.float64)
    st, keys = got
    pos = ctypes.c_int32(st[2])
    out = np.empty(n, dtype=np.float64)
    lib.mt_rand_scale_c(keys.ctypes.data, ctypes.byref(pos), int(n), float(scale), out.ctypes.data)
    np.random.set_state((st[0], keys, pos.value, st[3], st[4]))
    return out


def _mt_sample_ecc(lib, ml, n, planet, P_orb):
    """Exact same MT19937 stream as ml.sample_ecc(np.random.rand(n), planet=planet, P_orb=P_orb),
    including the discarded rand(n) advance before Beta/Powerlaw draws."""
    if ml.sample_ecc is not getattr(ml, "_ecc", None):
        return np.ascontiguousarray(ml.sample_ecc(np.random.rand(n), planet=planet, P_orb=P_orb), dtype=np.float64)
    got = _mt_state()
    if got is None:
        return np.ascontiguousarray(ml.sample_ecc(np.random.rand(n), planet=planet, P_orb=P_orb), dtype=np.float64)
    st, keys = got
    pos = ctypes.c_int32(st[2])
    hg = ctypes.c_int32(st[3])
    gv = ctypes.c_double(st[4])
    # Advance past the discarded np.random.rand(n) argument to sample_ecc
    lib.mt_skip_doubles_c(keys.ctypes.data, ctypes.byref(pos), int(n))
    out = np.empty(n, dtype=np.float64)
    if planet:
        lib.mt_beta_ecc_c(keys.ctypes.data, ctypes.byref(pos), ctypes.byref(hg), ctypes.byref(gv), int(n), 0.867, 3.030, out.ctypes.data)
    else:
        alpha = 0.2 if P_orb <= 10.0 else 0.6
        lib.mt_powerlaw_c(keys.ctypes.data, ctypes.byref(pos), int(n), alpha, out.ctypes.data)
    np.random.set_state((st[0], keys, pos.value, hg.value, gv.value))
    return out


def _sample_rp(lib, u, ms_val_or_arr, flatpriors):
    arr = np.ascontiguousarray(u, dtype=np.float64)
    ms_s = int(np.ndim(ms_val_or_arr) == 0)
    ms = np.ascontiguousarray([float(ms_val_or_arr)] if ms_s else ms_val_or_arr, dtype=np.float64)
    lib.sample_rp_c(arr.size, arr.ctypes.data, ms.ctypes.data, ms_s, int(bool(flatpriors)))
    return arr


def _mt_sample_rp(lib, n, ms_val_or_arr, flatpriors):
    got = _mt_state()
    if got is None:
        return _sample_rp(lib, np.random.rand(n), ms_val_or_arr, flatpriors)
    st, keys = got
    pos = ctypes.c_int32(st[2])
    out = np.empty(n, dtype=np.float64)
    ms_s = int(np.ndim(ms_val_or_arr) == 0)
    ms = np.ascontiguousarray([float(ms_val_or_arr)] if ms_s else ms_val_or_arr, dtype=np.float64)
    lib.mt_sample_rp_c(keys.ctypes.data, ctypes.byref(pos), int(n), out.ctypes.data, ms.ctypes.data, ms_s, int(bool(flatpriors)))
    np.random.set_state((st[0], keys, pos.value, st[3], st[4]))
    return out


def _sample_q(lib, u, M_s, companion=False):
    arr = np.ascontiguousarray(u, dtype=np.float64)
    lib.sample_q_c(arr.size, arr.ctypes.data, float(M_s), -0.95 if companion else -0.5, 0.05 if companion else 0.30)
    return arr


def _mt_sample_q(lib, n, M_s, companion=False):
    got = _mt_state()
    if got is None:
        return _sample_q(lib, np.random.rand(n), M_s, companion=companion)
    st, keys = got
    pos = ctypes.c_int32(st[2])
    out = np.empty(n, dtype=np.float64)
    lib.mt_sample_q_c(keys.ctypes.data, ctypes.byref(pos), int(n), out.ctypes.data, float(M_s), -0.95 if companion else -0.5, 0.05 if companion else 0.30)
    np.random.set_state((st[0], keys, pos.value, st[3], st[4]))
    return out


def _mask_planet(lib, inc_u, rps, rs, a, eccs, argps, extra_ok=None, ml=None):
    n = inc_u.size
    rs_s, a_s = int(np.ndim(rs) == 0), int(np.ndim(a) == 0)
    rs_a = np.ascontiguousarray([float(rs)] if rs_s else rs, dtype=np.float64)
    a_a = np.ascontiguousarray([float(a)] if a_s else a, dtype=np.float64)
    ex = np.ascontiguousarray(extra_ok, dtype=np.uint8) if extra_ok is not None else None
    out_idx, out_inc = np.empty(n, dtype=np.int64), np.empty(n, dtype=np.float64)
    cnt = lib.transit_mask_planet_c(
        n, inc_u.ctypes.data, rps.ctypes.data, ml.Rearth,
        rs_a.ctypes.data, rs_s, ml.Rsun, a_a.ctypes.data, a_s,
        eccs.ctypes.data, argps.ctypes.data, ex.ctypes.data if ex is not None else 0,
        out_idx.ctypes.data, out_inc.ctypes.data,
    )
    return out_idx[:cnt], out_inc[:cnt]


def _mask_eb_lazy(lib, inc_u, qs, ms, rs, P_orb, eccs, argps, extra_ok=None, ml=None):
    n = inc_u.size
    ms_s, rs_s = int(np.ndim(ms) == 0), int(np.ndim(rs) == 0)
    ms_a = np.ascontiguousarray([float(ms)] if ms_s else ms, dtype=np.float64)
    rs_a = np.ascontiguousarray([float(rs)] if rs_s else rs, dtype=np.float64)
    const_a = (ml.G * ml.Msun) / (4.0 * ml.pi ** 2) * (float(P_orb) * 86400.0) ** 2
    ex = np.ascontiguousarray(extra_ok, dtype=np.uint8) if extra_ok is not None else None
    nh, kh, rh3, rh2, rh1, rh0 = _PPOLY["Rad_h"]
    nc, kc, rc3, rc2, rc1, rc0 = _PPOLY["Rad_c"]
    out_idx, out_inc, out_rad, out_a = np.empty(n, dtype=np.int64), np.empty(n, dtype=np.float64), np.empty(n, dtype=np.float64), np.empty(n, dtype=np.float64)
    out_idx_t, out_inc_t, out_rad_t, out_a_t = np.empty(n, dtype=np.int64), np.empty(n, dtype=np.float64), np.empty(n, dtype=np.float64), np.empty(n, dtype=np.float64)
    out_n, out_n_t = ctypes.c_int64(0), ctypes.c_int64(0)
    lib.transit_mask_eb_lazy_c(
        n, inc_u.ctypes.data, qs.ctypes.data, ms_a.ctypes.data, ms_s, rs_a.ctypes.data, rs_s, ml.Rsun,
        const_a, eccs.ctypes.data, argps.ctypes.data, ex.ctypes.data if ex is not None else 0,
        nh, kh.ctypes.data, rh3.ctypes.data, rh2.ctypes.data, rh1.ctypes.data, rh0.ctypes.data,
        nc, kc.ctypes.data, rc3.ctypes.data, rc2.ctypes.data, rc1.ctypes.data, rc0.ctypes.data,
        out_idx.ctypes.data, out_inc.ctypes.data, out_rad.ctypes.data, out_a.ctypes.data, ctypes.byref(out_n),
        out_idx_t.ctypes.data, out_inc_t.ctypes.data, out_rad_t.ctypes.data, out_a_t.ctypes.data, ctypes.byref(out_n_t),
    )
    c1, c2 = out_n.value, out_n_t.value
    return (out_idx[:c1], out_inc[:c1], out_rad[:c1], out_a[:c1]), (out_idx_t[:c2], out_inc_t[:c2], out_rad_t[:c2], out_a_t[:c2])


# ================================================================ Fast exact lnZ_* implementations

def make_fast_scenarios(lib, tr, ml, funcs):
    """Build fast exact-output scenario functions bound to lib, ml, funcs.
    Original ml.lnZ_* remain untouched so fpp.correction() still inspects real TRICERATOPS source,
    and plain_mode()/AUTOLAB_PLAIN=1 executes the completely unmodified original code."""
    _init_splines(funcs)
    orig_cc = funcs.file_to_contrast_curve
    orig_tri = funcs.trilegal_results
    orig_flux = getattr(ml, "_orig_flux", ml._flux)
    orig_limsep = getattr(ml, "_orig_limiting_separation", ml.limiting_separation)
    ml._orig_flux = orig_flux
    ml._orig_limiting_separation = orig_limsep

    def _dispatch_flux(masses, filt="TESS"):
        return orig_flux(masses, filt) if plain() else fast_flux_relation(lib, masses, filt)

    def _dispatch_limsep(dms, files):
        return orig_limsep(dms, files) if plain() else _cached_limiting_separation(dms, files, orig_cc)

    ml._flux = _dispatch_flux
    ml.limiting_separation = _dispatch_limsep

    def lnZ_TTP_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, N=1000000, parallel=False,
                     mission="TESS", flatpriors=False, exptime=0.00139, nsamples=20):
        if not parallel or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_TTP(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, N, parallel, mission, flatpriors, exptime, nsamples)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)
        a_scalar = ((ml.G * M_s * ml.Msun) / (4.0 * ml.pi ** 2) * (P_orb * 86400.0) ** 2) ** (1.0 / 3.0)
        logg = math.log10(ml.G * (M_s * ml.Msun) / (R_s * ml.Rsun) ** 2)
        u1, u2 = _target_ldc(ml, mission, Teff, logg, Z)

        # Exact RNG order: rp, inc, ecc, argp
        rps = _mt_sample_rp(lib, N, M_s, flatpriors)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        eccs = _mt_sample_ecc(lib, ml, N, True, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        idx, inc_m = _mask_planet(lib, inc_u, rps, R_s, a_scalar, eccs, argps, ml=ml)
        chi2 = _score_planets_c(
            lib, time, flux, sigma, rps[idx], P_orb, inc_m,
            np.full(len(idx), a_scalar, dtype=np.float64),
            np.full(len(idx), R_s, dtype=np.float64), u1, u2, eccs[idx], argps[idx],
            exptime=exptime, nsamples=nsamples,
        )
        logw = -0.5 * ml.ln2pi - lnsigma - chi2
        bi = _best_idx(logw)
        if bi is not None:
            return _dummy_res(_log_mean_exp_masked(logw, N), M_s, R_s, u1, u2, P_orb,
                              R_p=float(rps[idx[bi]]), ecc=float(eccs[idx[bi]]), inc=float(inc_m[bi]), argp=float(argps[idx[bi]]))
        return _dummy_res(_log_mean_exp_masked(logw, N), M_s, R_s, u1, u2, P_orb)

    def lnZ_TEB_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, N=1000000, parallel=False,
                     mission="TESS", flatpriors=False, exptime=0.00139, nsamples=20):
        if not parallel or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_TEB(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, N, parallel, mission, flatpriors, exptime, nsamples)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)
        logg = math.log10(ml.G * (M_s * ml.Msun) / (R_s * ml.Rsun) ** 2)
        u1, u2 = _target_ldc(ml, mission, Teff, logg, Z)

        # Exact RNG order: inc, q, ecc, argp
        inc_u = _mt_rand_scale(lib, N, 1.0)
        qs = _mt_sample_q(lib, N, M_s, companion=False)
        eccs = _mt_sample_ecc(lib, ml, N, False, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        (idx1, inc1, rad1, a1), (idx2, inc2, rad2, a2) = _mask_eb_lazy(lib, inc_u, qs, M_s, R_s, P_orb, eccs, argps, ml=ml)
        f0 = ml.flux_relation(np.array([M_s]))

        res1 = _dummy_res(-np.inf, M_s, R_s, u1, u2, P_orb)
        if len(idx1):
            fe1 = ml.flux_relation(qs[idx1] * M_s)
            chi2_1 = _score_binaries_c(
                lib, time, flux, sigma, rad1, fe1 / (fe1 + f0), P_orb, inc1, a1,
                np.full(len(idx1), R_s, dtype=np.float64), u1, u2, eccs[idx1], argps[idx1],
                exptime=exptime, nsamples=nsamples, twin=False,
            )
            logw1 = -0.5 * ml.ln2pi - lnsigma - chi2_1
            bi1 = _best_idx(logw1)
            res1 = _dummy_res(_log_mean_exp_masked(logw1, N), M_s, R_s, u1, u2, P_orb,
                              ecc=float(eccs[idx1[bi1]]) if bi1 is not None else 0.0,
                              inc=float(inc1[bi1]) if bi1 is not None else 0.0,
                              argp=float(argps[idx1[bi1]]) if bi1 is not None else 0.0,
                              M_EB=float(qs[idx1[bi1]] * M_s) if bi1 is not None else 0.0,
                              R_EB=float(rad1[bi1]) if bi1 is not None else 0.0)

        res2 = _dummy_res(-np.inf, M_s, R_s, u1, u2, 2.0 * P_orb)
        if len(idx2):
            fe2 = ml.flux_relation(qs[idx2] * M_s)
            chi2_2 = _score_binaries_c(
                lib, time, flux, sigma, rad2, fe2 / (fe2 + f0), 2.0 * P_orb, inc2, a2,
                np.full(len(idx2), R_s, dtype=np.float64), u1, u2, eccs[idx2], argps[idx2],
                exptime=exptime, nsamples=nsamples, twin=True,
            )
            logw2 = -0.5 * ml.ln2pi - lnsigma - chi2_2
            bi2 = _best_idx(logw2)
            res2 = _dummy_res(_log_mean_exp_masked(logw2, N), M_s, R_s, u1, u2, 2.0 * P_orb,
                              ecc=float(eccs[idx2[bi2]]) if bi2 is not None else 0.0,
                              inc=float(inc2[bi2]) if bi2 is not None else 0.0,
                              argp=float(argps[idx2[bi2]]) if bi2 is not None else 0.0,
                              M_EB=float(qs[idx2[bi2]] * M_s) if bi2 is not None else 0.0,
                              R_EB=float(rad2[bi2]) if bi2 is not None else 0.0)

        return res1, res2

    def lnZ_PTP_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file=None,
                     filt="TESS", N=1000000, parallel=False, mission="TESS", flatpriors=False,
                     exptime=0.00139, nsamples=20, molusc_file=None):
        if not parallel or molusc_file is not None or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_PTP(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples, molusc_file)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)
        a_scalar = ((ml.G * M_s * ml.Msun) / (4.0 * ml.pi ** 2) * (P_orb * 86400.0) ** 2) ** (1.0 / 3.0)
        logg = math.log10(ml.G * (M_s * ml.Msun) / (R_s * ml.Rsun) ** 2)
        u1, u2 = _target_ldc(ml, mission, Teff, logg, Z)

        # Exact RNG order: qs_comp, rps, inc, ecc, argp (dead stellar_relations(masses_comp) omitted: unused in PTP)
        qs_comp = _mt_sample_q(lib, N, M_s, companion=True)
        rps = _mt_sample_rp(lib, N, M_s, flatpriors)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        eccs = _mt_sample_ecc(lib, ml, N, True, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        idx, inc_m = _mask_planet(lib, inc_u, rps, R_s, a_scalar, eccs, argps, extra_ok=(qs_comp != 0.0), ml=ml)
        if not len(idx):
            return _dummy_res(-np.inf, M_s, R_s, u1, u2, P_orb)

        mc = qs_comp[idx] * M_s
        fc, f0 = ml.flux_relation(mc), ml.flux_relation(np.array([M_s]))
        frc = fc / (fc + f0)
        lnp = _bound_lnprior(ml, False, M_s, plx, mc, frc, contrast_curve_file, filt)
        chi2 = _score_planets_c(
            lib, time, flux, sigma, rps[idx], P_orb, inc_m,
            np.full(len(idx), a_scalar, dtype=np.float64),
            np.full(len(idx), R_s, dtype=np.float64), u1, u2, eccs[idx], argps[idx],
            companion_fluxratio=frc, companion_is_host=False, exptime=exptime, nsamples=nsamples, lnpi=lnp,
        )
        logw = -0.5 * ml.ln2pi - lnsigma - chi2 + lnp
        bi = _best_idx(logw)
        return _dummy_res(_log_mean_exp_masked(logw, N), M_s, R_s, u1, u2, P_orb,
                          R_p=float(rps[idx[bi]]) if bi is not None else 0.0,
                          ecc=float(eccs[idx[bi]]) if bi is not None else 0.0,
                          inc=float(inc_m[bi]) if bi is not None else 0.0,
                          argp=float(argps[idx[bi]]) if bi is not None else 0.0)

    def lnZ_PEB_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file=None,
                     filt="TESS", N=1000000, parallel=False, mission="TESS", flatpriors=False,
                     exptime=0.00139, nsamples=20, molusc_file=None):
        if not parallel or molusc_file is not None or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_PEB(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples, molusc_file)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)
        logg = math.log10(ml.G * (M_s * ml.Msun) / (R_s * ml.Rsun) ** 2)
        u1, u2 = _target_ldc(ml, mission, Teff, logg, Z)

        # Exact RNG order: inc, q, ecc, argp, qs_comp (dead stellar_relations(masses_comp) omitted: unused in PEB)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        qs = _mt_sample_q(lib, N, M_s, companion=False)
        eccs = _mt_sample_ecc(lib, ml, N, False, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)
        qs_comp = _mt_sample_q(lib, N, M_s, companion=True)

        (idx1, inc1, rad1, a1), (idx2, inc2, rad2, a2) = _mask_eb_lazy(lib, inc_u, qs, M_s, R_s, P_orb, eccs, argps, extra_ok=(qs_comp != 0.0), ml=ml)
        f0 = ml.flux_relation(np.array([M_s]))

        def run_half(idx, inc_m, rad_m, a_m, P_use, twin):
            if not len(idx):
                return -np.inf
            fe = ml.flux_relation(qs[idx] * M_s)
            mc = qs_comp[idx] * M_s
            fc = ml.flux_relation(mc)
            frc = fc / (fc + f0)
            lnp = _bound_lnprior(ml, True, M_s, plx, mc, frc, contrast_curve_file, filt)
            chi2 = _score_binaries_c(
                lib, time, flux, sigma, rad_m, fe / (fe + f0), P_use, inc_m, a_m,
                np.full(len(idx), R_s, dtype=np.float64), u1, u2, eccs[idx], argps[idx],
                companion_fluxratio=frc, companion_is_host=False, exptime=exptime, nsamples=nsamples, twin=twin, lnpi=lnp,
            )
            return _log_mean_exp_masked(-0.5 * ml.ln2pi - lnsigma - chi2 + lnp, N)

        lnZ1 = run_half(idx1, inc1, rad1, a1, P_orb, False)
        lnZ2 = run_half(idx2, inc2, rad2, a2, 2.0 * P_orb, True)
        return _dummy_res(lnZ1, M_s, R_s, u1, u2, P_orb), _dummy_res(lnZ2, M_s, R_s, u1, u2, 2.0 * P_orb)

    def lnZ_STP_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file=None,
                     filt="TESS", N=1000000, parallel=False, mission="TESS", flatpriors=False,
                     exptime=0.00139, nsamples=20, molusc_file=None):
        if not parallel or molusc_file is not None or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_STP(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples, molusc_file)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)

        # Exact RNG order: qs_comp, rps, inc, ecc, argp
        qs_comp = _mt_sample_q(lib, N, M_s, companion=True)
        masses_comp = qs_comp * M_s
        radii_comp, Teffs_comp = fast_stellar_relations(lib, masses_comp, R_s, Teff)
        rps = _mt_sample_rp(lib, N, masses_comp, flatpriors)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        eccs = _mt_sample_ecc(lib, ml, N, True, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        const_a = (ml.G * ml.Msun) / (4.0 * ml.pi ** 2) * (P_orb * 86400.0) ** 2
        a = np.cbrt(const_a * masses_comp)
        idx, inc_m = _mask_planet(lib, inc_u, rps, radii_comp, a, eccs, argps, extra_ok=(qs_comp != 0.0), ml=ml)
        if not len(idx):
            return _dummy_res(-np.inf)

        mc, rc, tc = masses_comp[idx], radii_comp[idx], Teffs_comp[idx]
        loggc = np.log10(ml.G * (mc * ml.Msun) / (rc * ml.Rsun) ** 2)
        u1c, u2c = _comp_ldc_at_Z(ml, mission, Z, tc, loggc, max_teff=10000)
        fc, f0 = ml.flux_relation(mc), ml.flux_relation(np.array([M_s]))
        frc = fc / (fc + f0)
        lnp = _bound_lnprior(ml, False, M_s, plx, mc, frc, contrast_curve_file, filt)
        chi2 = _score_planets_c(
            lib, time, flux, sigma, rps[idx], P_orb, inc_m, a[idx], rc, u1c, u2c, eccs[idx], argps[idx],
            companion_fluxratio=frc, companion_is_host=True, exptime=exptime, nsamples=nsamples, lnpi=lnp,
        )
        return _dummy_res(_log_mean_exp_masked(-0.5 * ml.ln2pi - lnsigma - chi2 + lnp, N))

    def lnZ_SEB_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file=None,
                     filt="TESS", N=1000000, parallel=False, mission="TESS", flatpriors=False,
                     exptime=0.00139, nsamples=20, molusc_file=None):
        if not parallel or molusc_file is not None or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_SEB(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples, molusc_file)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)

        # Exact RNG order: inc, q, ecc, argp, qs_comp
        inc_u = _mt_rand_scale(lib, N, 1.0)
        qs = _mt_sample_q(lib, N, M_s, companion=False)
        eccs = _mt_sample_ecc(lib, ml, N, False, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)
        qs_comp = _mt_sample_q(lib, N, M_s, companion=True)

        masses_comp = qs_comp * M_s
        radii_comp, Teffs_comp = fast_stellar_relations(lib, masses_comp, R_s, Teff)
        (idx1, inc1, rad1, a1), (idx2, inc2, rad2, a2) = _mask_eb_lazy(
            lib, inc_u, qs, masses_comp, radii_comp, P_orb, eccs, argps, extra_ok=(qs_comp != 0.0), ml=ml,
        )
        f0 = ml.flux_relation(np.array([M_s]))

        def run_half(idx, inc_m, rad_m, a_m, P_use, twin):
            if not len(idx):
                return -np.inf
            mc, rc, tc = masses_comp[idx], radii_comp[idx], Teffs_comp[idx]
            loggc = np.log10(ml.G * (mc * ml.Msun) / (rc * ml.Rsun) ** 2)
            u1c, u2c = _comp_ldc_at_Z(ml, mission, Z, tc, loggc, max_teff=13000)
            me = qs[idx] * mc
            fe, fc = ml.flux_relation(me), ml.flux_relation(mc)
            fr_eb, frc = fe / (fe + f0), fc / (fc + f0)
            lnp = _bound_seb_lnprior(ml, M_s, plx, mc, me, frc, fr_eb, contrast_curve_file, filt)
            chi2 = _score_binaries_c(
                lib, time, flux, sigma, rad_m, fr_eb, P_use, inc_m, a_m, rc, u1c, u2c, eccs[idx], argps[idx],
                companion_fluxratio=frc, companion_is_host=True, exptime=exptime, nsamples=nsamples, twin=twin, lnpi=lnp,
            )
            return _log_mean_exp_masked(-0.5 * ml.ln2pi - lnsigma - chi2 + lnp, N)

        return _dummy_res(run_half(idx1, inc1, rad1, a1, P_orb, False)), _dummy_res(run_half(idx2, inc2, rad2, a2, 2.0 * P_orb, True))

    def lnZ_DTP_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, Tmag, Jmag, Hmag, Kmag,
                     trilegal_fname, contrast_curve_file=None, filt="TESS", N=1000000, parallel=False,
                     mission="TESS", flatpriors=False, exptime=0.00139, nsamples=20):
        if not parallel or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_DTP(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)
        a_scalar = ((ml.G * M_s * ml.Msun) / (4.0 * ml.pi ** 2) * (P_orb * 86400.0) ** 2) ** (1.0 / 3.0)
        logg = math.log10(ml.G * (M_s * ml.Msun) / (R_s * ml.Rsun) ** 2)
        u1, u2 = _target_ldc(ml, mission, Teff, logg, Z)

        Tmags_c, masses_c, loggs_c, Teffs_c, Zs_c, Jmags_c, Hmags_c, Kmags_c = _cached_trilegal(trilegal_fname, Tmag, orig_tri)
        delta_mags, delta_Jmags, delta_Hmags, delta_Kmags = Tmag - Tmags_c, Jmag - Jmags_c, Hmag - Hmags_c, Kmag - Kmags_c
        fluxratios_comp = 10.0 ** (delta_mags / 2.5) / (1.0 + 10.0 ** (delta_mags / 2.5))
        N_comp = Tmags_c.shape[0]

        # Exact RNG order: randint(0, N_comp-1, N), rps, inc, ecc, argp
        idxs = np.random.randint(0, N_comp - 1, N)
        rps = _mt_sample_rp(lib, N, M_s, flatpriors)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        eccs = _mt_sample_ecc(lib, ml, N, True, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        idx, inc_m = _mask_planet(lib, inc_u, rps, R_s, a_scalar, eccs, argps, ml=ml)
        if not len(idx):
            return _dummy_res(-np.inf, M_s, R_s, u1, u2, P_orb)

        idxs_m = idxs[idx]
        lnp = _bg_lnprior(ml, N_comp, idxs_m, delta_mags, delta_Jmags, delta_Hmags, delta_Kmags, fluxratios_comp, contrast_curve_file, filt)
        chi2 = _score_planets_c(
            lib, time, flux, sigma, rps[idx], P_orb, inc_m,
            np.full(len(idx), a_scalar, dtype=np.float64),
            np.full(len(idx), R_s, dtype=np.float64), u1, u2, eccs[idx], argps[idx],
            companion_fluxratio=fluxratios_comp[idxs_m], companion_is_host=False, exptime=exptime, nsamples=nsamples, lnpi=lnp,
        )
        logw = -0.5 * ml.ln2pi - lnsigma - chi2 + lnp
        bi = _best_idx(logw)
        return _dummy_res(_log_mean_exp_masked(logw, N), M_s, R_s, u1, u2, P_orb,
                          R_p=float(rps[idx[bi]]) if bi is not None else 0.0,
                          ecc=float(eccs[idx[bi]]) if bi is not None else 0.0,
                          inc=float(inc_m[bi]) if bi is not None else 0.0,
                          argp=float(argps[idx[bi]]) if bi is not None else 0.0)

    def lnZ_DEB_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, Tmag, Jmag, Hmag, Kmag,
                     trilegal_fname, contrast_curve_file=None, filt="TESS", N=1000000, parallel=False,
                     mission="TESS", flatpriors=False, exptime=0.00139, nsamples=20):
        if not parallel or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_DEB(time, flux, sigma, P_orb, M_s, R_s, Teff, Z, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)
        logg = math.log10(ml.G * (M_s * ml.Msun) / (R_s * ml.Rsun) ** 2)
        u1, u2 = _target_ldc(ml, mission, Teff, logg, Z)

        # Exact RNG order: inc, q, ecc, argp, randint(0, N_comp-1, N)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        qs = _mt_sample_q(lib, N, M_s, companion=False)
        eccs = _mt_sample_ecc(lib, ml, N, False, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        Tmags_c, masses_c, loggs_c, Teffs_c, Zs_c, Jmags_c, Hmags_c, Kmags_c = _cached_trilegal(trilegal_fname, Tmag, orig_tri)
        delta_mags, delta_Jmags, delta_Hmags, delta_Kmags = Tmag - Tmags_c, Jmag - Jmags_c, Hmag - Hmags_c, Kmag - Kmags_c
        fluxratios_comp = 10.0 ** (delta_mags / 2.5) / (1.0 + 10.0 ** (delta_mags / 2.5))
        N_comp = Tmags_c.shape[0]
        idxs = np.random.randint(0, N_comp - 1, N)

        (idx1, inc1, rad1, a1), (idx2, inc2, rad2, a2) = _mask_eb_lazy(lib, inc_u, qs, M_s, R_s, P_orb, eccs, argps, ml=ml)
        f0 = ml.flux_relation(np.array([M_s]))

        def run_half(idx, inc_m, rad_m, a_m, P_use, twin):
            if not len(idx):
                return -np.inf
            fe = ml.flux_relation(qs[idx] * M_s)
            idxs_m = idxs[idx]
            lnp = _bg_lnprior(ml, N_comp, idxs_m, delta_mags, delta_Jmags, delta_Hmags, delta_Kmags, fluxratios_comp, contrast_curve_file, filt)
            chi2 = _score_binaries_c(
                lib, time, flux, sigma, rad_m, fe / (fe + f0), P_use, inc_m, a_m,
                np.full(len(idx), R_s, dtype=np.float64), u1, u2, eccs[idx], argps[idx],
                companion_fluxratio=fluxratios_comp[idxs_m], companion_is_host=False, exptime=exptime, nsamples=nsamples, twin=twin, lnpi=lnp,
            )
            return _log_mean_exp_masked(-0.5 * ml.ln2pi - lnsigma - chi2 + lnp, N)

        lnZ1 = run_half(idx1, inc1, rad1, a1, P_orb, False)
        lnZ2 = run_half(idx2, inc2, rad2, a2, 2.0 * P_orb, True)
        return _dummy_res(lnZ1, M_s, R_s, u1, u2, P_orb), _dummy_res(lnZ2, M_s, R_s, u1, u2, 2.0 * P_orb)

    def lnZ_BTP_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Tmag, Jmag, Hmag, Kmag,
                     trilegal_fname, contrast_curve_file=None, filt="TESS", N=1000000, parallel=False,
                     mission="TESS", flatpriors=False, exptime=0.00139, nsamples=20):
        if not parallel or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_BTP(time, flux, sigma, P_orb, M_s, R_s, Teff, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)

        Tmags_c, masses_c, loggs_c, Teffs_c, Zs_c, Jmags_c, Hmags_c, Kmags_c = _cached_trilegal(trilegal_fname, Tmag, orig_tri)
        radii_c = np.sqrt(ml.G * masses_c * ml.Msun / 10.0 ** loggs_c) / ml.Rsun
        delta_mags, delta_Jmags, delta_Hmags, delta_Kmags = Tmag - Tmags_c, Jmag - Jmags_c, Hmag - Hmags_c, Kmag - Kmags_c
        fluxratios_comp = 10.0 ** (delta_mags / 2.5) / (1.0 + 10.0 ** (delta_mags / 2.5))
        N_comp = Tmags_c.shape[0]
        u1s_c, u2s_c = _bg_ldc_lookup(ml, mission, Teffs_c, loggs_c, Zs_c, (*_file_key(trilegal_fname), float(Tmag), mission))

        # Exact RNG order: randint(0, N_comp, N), rps, inc, ecc, argp
        idxs = np.random.randint(0, N_comp, N)
        rps = _mt_sample_rp(lib, N, masses_c[idxs], flatpriors)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        eccs = _mt_sample_ecc(lib, ml, N, True, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        const_a = (ml.G * ml.Msun) / (4.0 * ml.pi ** 2) * (P_orb * 86400.0) ** 2
        a_table = np.cbrt(const_a * masses_c)
        ok_table = (loggs_c >= 3.5) & (Teffs_c <= 10000.0)
        idx, inc_m = _mask_planet(lib, inc_u, rps, radii_c[idxs], a_table[idxs], eccs, argps, extra_ok=ok_table[idxs], ml=ml)
        if not len(idx):
            return _dummy_res(-np.inf)

        idxs_m = idxs[idx]
        lnp = _bg_lnprior(ml, N_comp, idxs_m, delta_mags, delta_Jmags, delta_Hmags, delta_Kmags, fluxratios_comp, contrast_curve_file, filt)
        chi2 = _score_planets_c(
            lib, time, flux, sigma, rps[idx], P_orb, inc_m, a_table[idxs_m], radii_c[idxs_m],
            u1s_c[idxs_m], u2s_c[idxs_m], eccs[idx], argps[idx],
            companion_fluxratio=fluxratios_comp[idxs_m], companion_is_host=True, exptime=exptime, nsamples=nsamples, lnpi=lnp,
        )
        return _dummy_res(_log_mean_exp_masked(-0.5 * ml.ln2pi - lnsigma - chi2 + lnp, N))

    def lnZ_BEB_fast(time, flux, sigma, P_orb, M_s, R_s, Teff, Tmag, Jmag, Hmag, Kmag,
                     trilegal_fname, contrast_curve_file=None, filt="TESS", N=1000000, parallel=False,
                     mission="TESS", flatpriors=False, exptime=0.00139, nsamples=20):
        if not parallel or type(P_orb) not in (float, int, np.floating, np.integer):
            return ml.lnZ_BEB(time, flux, sigma, P_orb, M_s, R_s, Teff, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, mission, flatpriors, exptime, nsamples)
        P_orb = float(P_orb)
        lnsigma = math.log(sigma)

        # Exact RNG order: inc, q, unused qs_comp (must still advance MT19937 by N doubles!), ecc, argp, randint(0, N_comp, N)
        inc_u = _mt_rand_scale(lib, N, 1.0)
        qs = _mt_sample_q(lib, N, M_s, companion=False)
        _mt_skip_rand(lib, N)
        eccs = _mt_sample_ecc(lib, ml, N, False, P_orb)
        argps = _mt_rand_scale(lib, N, 360.0)

        Tmags_c, masses_c, loggs_c, Teffs_c, Zs_c, Jmags_c, Hmags_c, Kmags_c = _cached_trilegal(trilegal_fname, Tmag, orig_tri)
        radii_c = np.sqrt(ml.G * masses_c * ml.Msun / 10.0 ** loggs_c) / ml.Rsun
        delta_mags, delta_Jmags, delta_Hmags, delta_Kmags = Tmag - Tmags_c, Jmag - Jmags_c, Hmag - Hmags_c, Kmag - Kmags_c
        fr_c = 10.0 ** (delta_mags / 2.5) / (1.0 + 10.0 ** (delta_mags / 2.5))
        fr_J = 10.0 ** (delta_Jmags / 2.5) / (1.0 + 10.0 ** (delta_Jmags / 2.5))
        fr_H = 10.0 ** (delta_Hmags / 2.5) / (1.0 + 10.0 ** (delta_Hmags / 2.5))
        fr_K = 10.0 ** (delta_Kmags / 2.5) / (1.0 + 10.0 ** (delta_Kmags / 2.5))
        N_comp = Tmags_c.shape[0]
        u1s_c, u2s_c = _bg_ldc_lookup(ml, mission, Teffs_c, loggs_c, Zs_c, (*_file_key(trilegal_fname), float(Tmag), mission))
        idxs = np.random.randint(0, N_comp, N)

        ok_table = (loggs_c >= 3.5) & (Teffs_c <= 10000.0)
        (idx1, inc1, rad1, a1), (idx2, inc2, rad2, a2) = _mask_eb_lazy(
            lib, inc_u, qs, masses_c[idxs], radii_c[idxs], P_orb, eccs, argps, extra_ok=ok_table[idxs], ml=ml,
        )
        f0 = ml.flux_relation(np.array([M_s]))

        def run_half(idx, inc_m, rad_m, a_m, P_use, twin):
            if not len(idx):
                return -np.inf
            idxs_m = idxs[idx]
            mc = masses_c[idxs_m]
            me = qs[idx] * mc
            fc_b = ml.flux_relation(mc)
            dist_corr = fr_c[idxs_m] / (fc_b / (fc_b + f0))
            fe = ml.flux_relation(me)
            fr_eb = (fe / (fe + f0)) * dist_corr
            lnp = _bg_beb_lnprior(ml, M_s, N_comp, idxs_m, mc, me, fr_c, fr_J, fr_H, fr_K, fr_eb, contrast_curve_file, filt)
            chi2 = _score_binaries_c(
                lib, time, flux, sigma, rad_m, fr_eb, P_use, inc_m, a_m, radii_c[idxs_m],
                u1s_c[idxs_m], u2s_c[idxs_m], eccs[idx], argps[idx],
                companion_fluxratio=fr_c[idxs_m], companion_is_host=True, exptime=exptime, nsamples=nsamples, twin=twin, lnpi=lnp,
            )
            return _log_mean_exp_masked(-0.5 * ml.ln2pi - lnsigma - chi2 + lnp, N)

        return _dummy_res(run_half(idx1, inc1, rad1, a1, P_orb, False)), _dummy_res(run_half(idx2, inc2, rad2, a2, 2.0 * P_orb, True))

    return dict(
        lnZ_TTP=lnZ_TTP_fast, lnZ_TEB=lnZ_TEB_fast,
        lnZ_PTP=lnZ_PTP_fast, lnZ_PEB=lnZ_PEB_fast,
        lnZ_STP=lnZ_STP_fast, lnZ_SEB=lnZ_SEB_fast,
        lnZ_DTP=lnZ_DTP_fast, lnZ_DEB=lnZ_DEB_fast,
        lnZ_BTP=lnZ_BTP_fast, lnZ_BEB=lnZ_BEB_fast,
    )


def run_calc_probs_fast(target, options, fns):
    """Exact equivalent of target.calc_probs(**options) using fast C99 scenarios.
    Self-contained per trial: no cross-run checkpoints and no inter-scenario pruning."""
    from pandas import DataFrame
    from triceratops._numerics import _normalize_probabilities
    from triceratops.funcs import renorm_flux

    time = options["time"]
    flux_0 = options["flux_0"]
    flux_err_0 = options["flux_err_0"]
    P_orb = options["P_orb"]
    contrast_curve_file = options.get("contrast_curve_file")
    filt = options.get("filt", "TESS")
    N = options.get("N", 1000000)
    parallel = options.get("parallel", True)
    flatpriors = options.get("flatpriors", False)
    exptime = options.get("exptime", 0.00139)
    nsamples = options.get("nsamples", 20)
    dilution_corrected = options.get("dilution_corrected", True)

    mask = ~np.isnan(time) & ~np.isnan(flux_0)
    time, flux_0 = time[mask], flux_0[mask]
    target.dilution_corrected = dilution_corrected
    fluxratio_target = target.stars["fluxratio"].values[0]
    if not dilution_corrected:
        flux_0, flux_err_0 = renorm_flux(flux_0, flux_err_0, fluxratio_target)

    filtered_stars = target.stars[target.stars["tdepth"] > 0]
    n_scen = 3 * len(filtered_stars) + 12
    targets = np.zeros(n_scen, dtype=np.dtype("i8"))
    scenarios = np.zeros(n_scen, dtype=np.dtype("U6"))
    lnZ = np.full(n_scen, -np.inf, dtype=np.float64)
    col_Ms, col_Rs, col_P = np.zeros(n_scen), np.zeros(n_scen), np.zeros(n_scen)
    col_inc, col_b, col_ecc, col_w = np.zeros(n_scen), np.zeros(n_scen), np.zeros(n_scen), np.zeros(n_scen)
    col_Rp, col_MEB, col_REB = np.zeros(n_scen), np.zeros(n_scen), np.zeros(n_scen)

    draws = [dict(ess=0., largest=0., finite=0) for _ in range(n_scen)] if STATS and isinstance(target.trilegal_fname, str) else None

    def _put(j, res):
        if draws and getattr(res["lnZ"], "draws", None):
            draws[j] = res["lnZ"].draws
        lnZ[j] = res["lnZ"]
        col_Ms[j], col_Rs[j], col_P[j] = float(res["M_s"][0]), float(res["R_s"][0]), float(res["P_orb"][0])
        col_inc[j], col_b[j], col_ecc[j], col_w[j] = float(res["inc"][0]), float(res["b"][0]), float(res["ecc"][0]), float(res["argp"][0])
        col_Rp[j], col_MEB[j], col_REB[j] = float(res["R_p"][0]), float(res["M_EB"][0]), float(res["R_EB"][0])

    trilegal_fname = target.trilegal_fname
    trilegal_missing = not isinstance(trilegal_fname, str)
    own_names = ["TP", "EB", "EBx2P", "PTP", "PEB", "PEBx2P", "STP", "SEB", "SEBx2P", "DTP", "DEB", "DEBx2P", "BTP", "BEB", "BEBx2P"]

    for i, ID in enumerate(filtered_stars["ID"].values):
        fluxratio_i = float(filtered_stars["fluxratio"].values[i])
        flux = 1.0 + (fluxratio_target / fluxratio_i) * (flux_0 - 1.0)
        flux_err = flux_err_0 * fluxratio_target / fluxratio_i
        M_s = filtered_stars["mass"].values[i]
        R_s = filtered_stars["rad"].values[i]
        Teff = filtered_stars["Teff"].values[i]
        Tmag, Jmag, Hmag, Kmag = (filtered_stars[c].values[i] for c in ("Tmag", "Jmag", "Hmag", "Kmag"))
        plx = filtered_stars["plx"].values[i]
        Z = 0.0

        if i == 0:
            if np.isnan(M_s) or np.isnan(R_s) or np.isnan(Teff) or np.isnan(plx):
                break
            for j, nm in enumerate(own_names):
                targets[j], scenarios[j] = ID, nm

            _put(0, fns["lnZ_TTP"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, N, parallel, target.mission, flatpriors, exptime, nsamples))
            r1, r2 = fns["lnZ_TEB"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, N, parallel, target.mission, flatpriors, exptime, nsamples)
            _put(1, r1); _put(2, r2)

            _put(3, fns["lnZ_PTP"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples))
            r1, r2 = fns["lnZ_PEB"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples)
            _put(4, r1); _put(5, r2)
            _put(6, fns["lnZ_STP"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples))
            r1, r2 = fns["lnZ_SEB"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, plx, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples)
            _put(7, r1); _put(8, r2)

            if not trilegal_missing:
                _put(9, fns["lnZ_DTP"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples))
                r1, r2 = fns["lnZ_DEB"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples)
                _put(10, r1); _put(11, r2)
                _put(12, fns["lnZ_BTP"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples))
                r1, r2 = fns["lnZ_BEB"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Tmag, Jmag, Hmag, Kmag, trilegal_fname, contrast_curve_file, filt, N, parallel, target.mission, flatpriors, exptime, nsamples)
                _put(13, r1); _put(14, r2)
        else:
            if np.isnan(Teff):
                Teff = 5777.0
            if np.isnan(M_s):
                M_s = 1.0
            if np.isnan(R_s):
                R_s = 1.0
            j0 = 15 + 3 * (i - 1)
            targets[j0:j0 + 3] = ID
            scenarios[j0], scenarios[j0 + 1], scenarios[j0 + 2] = "NTP", "NEB", "NEBx2P"
            _put(j0, fns["lnZ_TTP"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, N, parallel, target.mission, flatpriors, exptime, nsamples))
            r1, r2 = fns["lnZ_TEB"](time, flux, flux_err, P_orb, M_s, R_s, Teff, Z, N, parallel, target.mission, flatpriors, exptime, nsamples)
            _put(j0 + 1, r1); _put(j0 + 2, r2)

    relative_probs, _norm_status = _normalize_probabilities(lnZ)
    target.FPP_degenerate = (_norm_status != "ok")
    target.probs = DataFrame({
        "ID": targets, "scenario": scenarios,
        "M_s": col_Ms, "R_s": col_Rs, "P_orb": col_P,
        "inc": col_inc, "b": col_b, "ecc": col_ecc, "w": col_w,
        "R_p": col_Rp, "M_EB": col_MEB, "R_EB": col_REB,
        "prob": relative_probs,
    })
    target.lnZ, target._draws = lnZ, draws
    target.FPP = 1.0 - (relative_probs[0] + relative_probs[3] + relative_probs[9])
    target.NFPP = float(np.sum(relative_probs[15:])) if len(relative_probs) > 15 else 0.0
