"""Chance that a Kepler DR25 transit signal is instrumental noise, after Burke et al. (2019, AJ 157, 143).

Uses only the standard library and the local Table 1 sample (kepler_noise_table.json: 51 false alarms
from the DR25 inverted and scrambled runs against 346 observed planet candidates on quiet GK dwarfs,
P > 12 d, 3 <= N_tran < 100, 7.1 <= MES < 15.0). No network, no numpy.

Kernel density estimation matches statsmodels KDEMultivariate(var_type='cc', bw='normal_reference'):
a 2D diagonal Gaussian kernel in (log10(N_tran), MES) with bandwidth h_j = 1.06 * std_pop(X_j) * n^(-1/6).
The prior odds ratio is pi_r = n_FA(x, y) / n_OBS(x, y), and the probability of an instrumental false
alarm is P(SFA) = pi_r / (1 + pi_r). For multi-planet systems Burke et al. (2019, section 4) divide
pi_r by pi_gm = 10 (two planets) or 14 (three or more). Validation requires P(SFA) < 0.01 (section 7).
"""
import functools
import json
import math
from pathlib import Path
import seal

HERE = Path(__file__).resolve().parent
TABLE = HERE / "kepler_noise_table.json"

LIMIT = 0.01          # Burke et al. (2019, section 7): 99 per cent level
MIN_PERIOD = 12.0     # section 3: Porb > 12 d
MIN_TRANSITS = 3      # section 3: Kepler pipeline Ntran >= 3
MAX_TRANSITS = 100    # section 3: Ntran < 100
MIN_MES = 7.1         # section 3: Kepler pipeline MES >= 7.1
MAX_MES = 15.0        # section 3: MES < 15
MULTI_TWO = 10.0      # section 4: pi_gm = 10 for two-planet systems
MULTI_THREE = 14.0    # section 4: pi_gm = 14 for systems with three or more planets
SCATTER_SIGMA = 0.8   # section 5: empirical MES scatter sigma = 0.8 between DR24 and DR25
REFLECT_MES = 7.5     # section 5: additive reflection peak MES_pk = 7.5 for extrapolating below MES = 7.1
GK_TEFF_MIN = 3900.0  # section 3: quiet GK dwarf sample 3900 < Teff < 6000 K
GK_TEFF_MAX = 6000.0  # section 3: quiet GK dwarf sample 3900 < Teff < 6000 K
GK_LOGG_MIN = 3.8     # section 3: quiet GK dwarf sample log g > 3.8
TINY = 1e-6           # below this Gaussian-tail ratio we report "below 1e-6" rather than meaningless tail digits
_QUAD_ZMAX = 6.5      # deterministic quadrature span in standard deviations (tail < 1e-10)
_QUAD_N = 1300        # uniform dz = 0.01 midpoint bins; sorted-weight quantile makes no monotonicity assumption
_SQRT2 = math.sqrt(2.0)

_QUAD_NODES = None


def _num(x):
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x) if math.isfinite(x) else None
    try:
        v = float(str(x).strip())
    except (ValueError, TypeError):
        return None
    return v if math.isfinite(v) else None


def _bw_normal_reference(pts):
    """statsmodels KDEMultivariate normal_reference bandwidth in 2D: 1.06 * std_pop * n^(-1/6)."""
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sx = math.sqrt(sum((p[0] - mx) ** 2 for p in pts) / n)
    sy = math.sqrt(sum((p[1] - my) ** 2 for p in pts) / n)
    scale = 1.06 * (n ** (-1.0 / 6.0))
    return sx * scale, sy * scale


def _load():
    return _sample(seal.using(TABLE, "program/"+TABLE.name).read_bytes())


@functools.lru_cache(1)
def _sample(data):
    raw = json.loads(data)
    fa = [(math.log10(float(nt)), float(mes)) for nt, mes in raw["fa"]]
    obs = [(math.log10(float(nt)), float(mes)) for nt, mes in raw["obs"]]
    return dict(fa=fa, obs=obs, h_fa=_bw_normal_reference(fa),
                h_obs=_bw_normal_reference(obs), counts=raw["counts"])


def _number_density(pts, hx, hy, x, y):
    """Unnormalized KDE number density n * f_hat(x, y) = (1 / (2*pi*hx*hy)) * sum exp(-0.5*(dx^2+dy^2))."""
    inv_hx = 1.0 / hx
    inv_hy = 1.0 / hy
    total = 0.0
    for px, py in pts:
        dx = (x - px) * inv_hx
        dy = (y - py) * inv_hy
        u = -0.5 * (dx * dx + dy * dy)
        if u > -745.0:
            total += math.exp(u)
    return total / (2.0 * math.pi * hx * hy)


def kde_odds(ntran, mes):
    """Return (n_fa, n_obs, pi_r, prob) at (ntran, mes) using the Burke et al. (2019) Table 1 KDE.

    The 51 false alarms come from four independent simulated runs (INV, SCR1, SCR2, SCR3), so the
    expected false-alarm number density per mission is divided by 4 (Burke et al. 2019, section 3).
    """
    if ntran is None or mes is None or ntran <= 0:
        raise ValueError("ntran must be positive and mes must be finite")
    d = _load()
    x, y = math.log10(float(ntran)), float(mes)
    n_fa = _number_density(d["fa"], d["h_fa"][0], d["h_fa"][1], x, y) / 4.0
    n_obs = _number_density(d["obs"], d["h_obs"][0], d["h_obs"][1], x, y)
    if n_obs <= 0.0:
        pi_r = math.inf if n_fa > 0.0 else 0.0
    else:
        pi_r = n_fa / n_obs
    prob = 1.0 if math.isinf(pi_r) else pi_r / (1.0 + pi_r)
    return n_fa, n_obs, pi_r, prob


def _quad_nodes():
    """Deterministic Gaussian midpoint quadrature nodes (z_k, weight_k) summing to 1."""
    global _QUAD_NODES
    if _QUAD_NODES is None:
        dz = (2.0 * _QUAD_ZMAX) / _QUAD_N
        cdf = lambda z: 0.5 * (1.0 + math.erf(z / _SQRT2))
        nodes = []
        for i in range(_QUAD_N):
            lo = -_QUAD_ZMAX + i * dz
            hi = lo + dz
            z = lo + 0.5 * dz
            w = cdf(hi) - cdf(lo)
            if i == 0:
                w += cdf(lo)
            elif i == _QUAD_N - 1:
                w += 1.0 - cdf(hi)
            nodes.append((z, w))
        _QUAD_NODES = tuple(nodes)
    return _QUAD_NODES


def _x_weights(pts, hx, hy, x, scale=1.0):
    """Precompute x-axis Gaussian weights at fixed x = log10(Ntran) for fast 1D y-quadrature."""
    inv_hx = 1.0 / hx
    norm = scale / (2.0 * math.pi * hx * hy)
    out = []
    for px, py in pts:
        dx = (x - px) * inv_hx
        u = -0.5 * dx * dx
        if u > -745.0:
            out.append((py, norm * math.exp(u)))
    return out


def _eval_y(x_wts, inv_hy, y):
    total = 0.0
    for py, wx in x_wts:
        dy = (y - py) * inv_hy
        u = -0.5 * dy * dy
        if u > -745.0:
            total += wx * math.exp(u)
    return total


def sec5_quantile(ntran, mes, q=0.95, sigma=SCATTER_SIGMA, mes_pk=REFLECT_MES, factor=1.0):
    """Deterministic Burke et al. (2019, section 5) quantile of P(SFA) under Gaussian MES scatter.

    Models MES measurement scatter as m ~ Normal(mes, sigma^2) with sigma = 0.8 and additively
    reflects log(n_FA) at MES_pk = 7.5 for m < MES_pk:
        log n_FA(m) = 2 * log n_FA(MES_pk) - log n_FA(2 * MES_pk - m).
    Evaluated by deterministic Gaussian quadrature with no random numbers.
    """
    if ntran is None or mes is None or ntran <= 0:
        raise ValueError("ntran must be positive and mes must be finite")
    if not (0.0 < q < 1.0):
        raise ValueError("q must lie in (0, 1)")
    d = _load()
    x = math.log10(float(ntran))
    m0 = float(mes)
    fa_xw = _x_weights(d["fa"], d["h_fa"][0], d["h_fa"][1], x, scale=0.25)
    obs_xw = _x_weights(d["obs"], d["h_obs"][0], d["h_obs"][1], x, scale=1.0)
    inv_hy_fa = 1.0 / d["h_fa"][1]
    inv_hy_obs = 1.0 / d["h_obs"][1]
    fa_pk = _eval_y(fa_xw, inv_hy_fa, mes_pk)
    log_fa_pk = math.log(max(fa_pk, 1e-300))
    log_factor = math.log(max(float(factor), 1e-300))

    pairs = []
    for z, w in _quad_nodes():
        y = m0 + sigma * z
        if y < mes_pk:
            fa_hi = _eval_y(fa_xw, inv_hy_fa, 2.0 * mes_pk - y)
            log_fa = 2.0 * log_fa_pk - math.log(max(fa_hi, 1e-300))
        else:
            fa_d = _eval_y(fa_xw, inv_hy_fa, y)
            log_fa = math.log(max(fa_d, 1e-300))
        obs_d = _eval_y(obs_xw, inv_hy_obs, y)
        log_obs = math.log(max(obs_d, 1e-300))
        log_pi_r = log_fa - log_obs - log_factor
        if log_pi_r > 40.0:
            prob = 1.0
        elif log_pi_r < -700.0:
            prob = 0.0
        else:
            prob = 1.0 / (1.0 + math.exp(-log_pi_r))
        pairs.append((prob, w))

    pairs.sort(key=lambda t: t[0])
    cum = 0.0
    prev_mid = None
    prev_p = None
    for p, w in pairs:
        mid = cum + 0.5 * w
        if mid >= q:
            if prev_mid is None or mid == prev_mid:
                return p
            frac = (q - prev_mid) / (mid - prev_mid)
            return prev_p + frac * (p - prev_p)
        cum += w
        prev_mid = mid
        prev_p = p
    return pairs[-1][0]


def sec5_p95(ntran, mes, factor=1.0):
    """Deterministic 95th percentile of P(SFA) under Burke et al. (2019, section 5) MES scatter."""
    return sec5_quantile(ntran, mes, q=0.95, factor=factor)


def outside_gk_dwarf(star):
    """Check whether a star lies outside Burke et al. (2019, section 3) quiet GK dwarfs (3900 < Teff < 6000 K, log g > 3.8).

    Returns None when inside the sample (or when neither Teff nor log g is in star.json), else
    a dict describing which bound(s) the star lies outside.
    """
    vals = (star or {}).get("values") or {}
    teff = _num((vals.get("star_temperature") or {}).get("value"))
    logg = _num((vals.get("star_logg") or {}).get("value"))
    cool = teff is not None and teff <= GK_TEFF_MIN
    hot = teff is not None and teff >= GK_TEFF_MAX
    low_logg = logg is not None and logg <= GK_LOGG_MIN
    if not (cool or hot or low_logg):
        return None
    return dict(teff=teff, logg=logg, cool=cool, hot=hot, low_logg=low_logg)


def dr25_row(signals, number_, period=None):
    """Extract the matching Kepler DR25 KOI row from a record's signals.json, or None."""
    rows = ((signals or {}).get("archive") or {}).get("rows") or {}
    dr25 = rows.get("q1_q17_dr25_koi") or []
    if not dr25:
        return None
    suffix = "." + str(number_).zfill(2)
    p_want = _num(period)

    def pack(r):
        p = _num(r.get("koi_period"))
        nt = _num(r.get("koi_num_transits"))
        mes = _num(r.get("koi_max_mult_ev"))
        sc = _num(r.get("koi_score"))
        return dict(
            kepoi=str(r.get("kepoi_name") or "").strip() or None,
            period=p,
            ntran=int(round(nt)) if nt is not None else None,
            mes=mes,
            score=sc,
            pdisposition=str(r.get("koi_pdisposition") or "").strip() or None,
        )

    # 1. Exact KOI signal suffix (.01, .02, ...) with period sanity check if period is known
    for r in dr25:
        name = str(r.get("kepoi_name") or "").strip()
        if name.endswith(suffix):
            p = _num(r.get("koi_period"))
            if p_want is None or p is None or (p_want > 0 and abs(p / p_want - 1.0) < 0.02):
                return pack(r)
    # 2. Fallback: match by orbital period within 1 per cent
    if p_want and p_want > 0:
        matches = []
        for r in dr25:
            p = _num(r.get("koi_period"))
            if p and abs(p / p_want - 1.0) < 0.01:
                matches.append((abs(p / p_want - 1.0), r))
        if matches:
            matches.sort(key=lambda t: t[0])
            return pack(matches[0][1])
    return None


def assess(dr25, period=None, ntran=None, multiplicity=1):
    """Assess a Kepler signal against Burke et al. (2019, AJ 157, 143).

    Returns dict(ok, state, prob, prob_alone, prob_p95, pi_r, factor, domain, why):
      ok=True  (PASS)        : P(SFA) < 0.01 (prob measured), or outside the FA domain on the reliable side
                               (P <= 12 d, N >= 100, MES >= 15; prob=None because nothing was measured there)
      ok=False (FAIL)        : inside the domain with P(SFA) >= 0.01
      ok=None  (NOT DECIDED) : no DR25 row and a period above 12 d, or missing/sub-threshold DR25 transit count (< 3) or MES (< 7.1)
    """
    if not dr25:
        ours = _num(period)
        if ours is not None and 0 < ours <= MIN_PERIOD:    # the region is given by the period alone, so our own period says it as well
            return dict(
                ok=True, state="PASS", prob=None, prob_alone=None, prob_p95=None, pi_r=None, factor=1.0, domain="outside_short_period",
                why=f"the period is {ours:.2f} days (at most 12 days), outside the Kepler instrumental false-alarm region of Burke et al. (2019)",
            )
        return dict(
            ok=None, state="NOT DECIDED", prob=None, prob_alone=None, prob_p95=None, pi_r=None, factor=1.0, domain="missing_dr25",
            why="no Kepler DR25 table row is in the record, so the chance of instrumental noise cannot be measured by Burke et al. (2019)",
        )
    p = _num(dr25.get("period"))
    if p is None:
        p = _num(period)
    nt = _num(dr25.get("ntran"))
    mes = _num(dr25.get("mes"))
    sc = _num(dr25.get("score"))
    sc_txt = f", score {sc:.2f}" if sc is not None else ""

    # Outside Burke et al. (2019, section 3) false-alarm box on the high-reliability side:
    # nothing was measured by the KDE here, so prob/prob_alone/prob_p95/pi_r stay None.
    if p is not None and p <= MIN_PERIOD:
        return dict(
            ok=True, state="PASS", prob=None, prob_alone=None, prob_p95=None, pi_r=None, factor=1.0, domain="outside_short_period",
            why=f"in Kepler DR25 the period is {p:.2f} days (at most 12 days{sc_txt}), outside the Kepler instrumental false-alarm region of Burke et al. (2019)",
        )
    if nt is not None and nt >= MAX_TRANSITS:
        return dict(
            ok=True, state="PASS", prob=None, prob_alone=None, prob_p95=None, pi_r=None, factor=1.0, domain="outside_many_transits",
            why=f"in Kepler DR25 there are {int(round(nt))} transits (at least 100{sc_txt}), outside the Kepler instrumental false-alarm region of Burke et al. (2019)",
        )
    if mes is not None and mes >= MAX_MES:
        return dict(
            ok=True, state="PASS", prob=None, prob_alone=None, prob_p95=None, pi_r=None, factor=1.0, domain="outside_high_mes",
            why=f"in Kepler DR25 the MES is {mes:.2f} (at least 15{sc_txt}), outside the Kepler instrumental false-alarm region of Burke et al. (2019)",
        )

    # Missing or below Kepler DR25 search thresholds (Ntran < 3 or MES < 7.1)
    if nt is None or mes is None or nt < MIN_TRANSITS or mes < MIN_MES:
        return dict(
            ok=None, state="NOT DECIDED", prob=None, prob_alone=None, prob_p95=None, pi_r=None, factor=1.0, domain="below_threshold",
            why=f"the Kepler DR25 row lacks usable transit count ({'missing' if nt is None else int(round(nt))}) or MES ({'missing' if mes is None else f'{mes:.2f}'}) above the DR25 limits (3 transits, MES 7.1), so Burke et al. (2019) cannot be applied",
        )

    _, _, pi_r_alone, prob_alone = kde_odds(nt, mes)
    mult = int(multiplicity or 1)
    if mult >= 2 and prob_alone >= LIMIT:
        factor = MULTI_THREE if mult >= 3 else MULTI_TWO
        pi_r = pi_r_alone / factor
        prob = pi_r / (1.0 + pi_r)
    else:
        factor = 1.0
        pi_r = pi_r_alone
        prob = prob_alone

    prob_p95 = sec5_p95(nt, mes, factor=factor)
    ok = prob < LIMIT
    p_str = "below 1e-6" if prob < TINY else f"{prob:.3g}"
    p95_str = "below 1e-6" if prob_p95 < TINY else f"{prob_p95:.3g}"
    m_txt = f", with the Burke et al. (2019) factor of {factor:.0f} for {mult} planets (alone {prob_alone:.3g})" if factor > 1.0 else ""
    why = (
        f"chance of Kepler instrumental noise is {p_str} (limit 0.01; "
        f"95th percentile {p95_str} with Burke et al. 2019 section 5 MES scatter 0.8 and reflection at MES 7.5), "
        f"from Kepler DR25 ({int(round(nt))} transits, MES {mes:.2f}{sc_txt}){m_txt}"
    )
    return dict(
        ok=ok,
        state="PASS" if ok else "FAIL",
        prob=prob,
        prob_alone=prob_alone,
        prob_p95=prob_p95,
        pi_r=pi_r,
        factor=factor,
        domain="in_box",
        why=why,
    )
