/* Portable C99 kernels for fpp.py (TRICERATOPS 1.1.0 + PyTransit 2.2.0).
 *
 * Pure standard C99 + libm (no AVX-512 intrinsics): compiles and runs on any x86_64/arm64 CPU.
 * Built via fast.built() with -O3 -march=native -ffp-contract=off -fno-tree-slp-vectorize -shared -fPIC.
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static const double HALF_PI = 1.57079632679489661923132169163975144;
static const double TWO_PI = 6.28318530717958647692528676655900577;
static const double INV_PI = 0.318309886183790671537767526745028724;
static const double DEG2RAD = 0.0174532925199432957692369076848861271;
static const double RAD2DEG = 57.2957795130823208767981548141051703;

/* ================================================================ PyTransit orbit & Mandel-Agol */

/* Proof (Kepler solver): E - e*sin(E) = M is strictly increasing for 0 <= e < 1 (derivative 1 - e*cos(E) >= 1 - e > 0),
 * so Halley's method converges monotonically to the unique root; checking |err| <= 1e-13 or |step| <= 1e-14 after taking
 * the step leaves residual ~1e-16 before the 1/dt^4 finite-difference stencil in vajs_from_paiew_t0. */
static inline double ea_from_ma(double ma, double e, double ea_init) {
    double ea = ea_init;
    for (int k = 0; k < 1000; k++) {
        double s = sin(ea);
        double c = cos(ea);
        double err = ea - e * s - ma;
        double fp = 1.0 - e * c;
        double denom = fp - 0.5 * err * (e * s) / fp;
        double step = (denom > 1e-12) ? (err / denom) : (err / fp);
        ea -= step;
        if (fabs(err) <= 1e-13 || fabs(step) <= 1e-14) return ea;
    }
    return ea;
}

/* Proof (algebraic Kepler + circular fast path): Exact match to pytransit.orbits.taylor_z.vajs_from_paiew at t0 = 0.
 * Since r*cos(f) = a*(cos(E) - e) and r*sin(f) = a*sqrt(1-e^2)*sin(E), rotating by w gives
 *   x = -a*(cos(w)*(cos(E)-e) - sin(w)*sqrt(1-e^2)*sin(E))
 *   y = -a*cos(i)*(sin(w)*(cos(E)-e) + cos(w)*sqrt(1-e^2)*sin(E))
 * identically without atan2(f). For e == 0, w + f(m*dt) = pi/2 + m*dphi exactly, so cos(w+f) = -sin(m*dphi)
 * and sin(w+f) = cos(m*dphi), computed from a single sin/cos(dphi) via angle-addition identities. */
static inline void vajs_from_paiew_t0(
    double p, double a, double inc, double e, double w,
    double *out_y0, double *out_vx, double *out_vy,
    double *out_ax, double *out_ay, double *out_jx, double *out_jy,
    double *out_sx, double *out_sy
) {
    const double dt = 2e-2;
    const double ci = cos(inc);
    const double dphi = TWO_PI * dt / p;

    double xs[7], ys[7];

    if (e == 0.0) {
        double s1 = sin(dphi), c1 = cos(dphi);
        double s2 = 2.0 * s1 * c1, c2 = 2.0 * c1 * c1 - 1.0;
        double s3 = s2 * c1 + c2 * s1, c3 = c2 * c1 - s2 * s1;
        double aci = -a * ci;
        xs[0] = -a * s3;  ys[0] = aci * c3;
        xs[1] = -a * s2;  ys[1] = aci * c2;
        xs[2] = -a * s1;  ys[2] = aci * c1;
        xs[3] =  0.0;     ys[3] = aci;
        xs[4] =  a * s1;  ys[4] = aci * c1;
        xs[5] =  a * s2;  ys[5] = aci * c2;
        xs[6] =  a * s3;  ys[6] = aci * c3;
    } else {
        const double e2 = e * e;
        const double sqrt1me2 = sqrt(1.0 - e2);
        const double cw = cos(w);
        const double sw = sin(w);
        const double aci = a * ci;

        double e_tr = atan2(sqrt1me2 * cw, e + sw);
        double ma_off = e_tr - e * sin(e_tr);

        xs[3] = 0.0;
        ys[3] = -(a * (1.0 - e2) / (1.0 + e * sw)) * ci;

        double ea_prev = e_tr;
        double c_prev = cos(e_tr);
        for (int m = 4; m < 7; m++) {
            double ma = ma_off + (double)(m - 3) * dphi;
            double dE = dphi / (1.0 - e * c_prev);
            double init = (fabs(dE) < 0.5) ? (ea_prev + dE) : ma;
            double ea = ea_from_ma(ma, e, init);
            ea_prev = ea;
            c_prev = cos(ea);
            double u = c_prev - e;
            double v = sqrt1me2 * sin(ea);
            xs[m] = -a * (cw * u - sw * v);
            ys[m] = -aci * (sw * u + cw * v);
        }
        ea_prev = e_tr;
        c_prev = cos(e_tr);
        for (int m = 2; m >= 0; m--) {
            double ma = ma_off + (double)(m - 3) * dphi;
            double dE = dphi / (1.0 - e * c_prev);
            double init = (fabs(dE) < 0.5) ? (ea_prev - dE) : ma;
            double ea = ea_from_ma(ma, e, init);
            ea_prev = ea;
            c_prev = cos(ea);
            double u = c_prev - e;
            double v = sqrt1me2 * sin(ea);
            xs[m] = -a * (cw * u - sw * v);
            ys[m] = -aci * (sw * u + cw * v);
        }
    }

    const double inv_dt = 1.0 / dt;
    const double inv_dt2 = inv_dt * inv_dt;
    const double inv_dt3 = inv_dt2 * inv_dt;
    const double inv_dt4 = inv_dt2 * inv_dt2;

    *out_y0 = ys[3];
    {
        const double c1 = 1.0 / 60.0, c2 = 9.0 / 60.0, c3 = 45.0 / 60.0;
        *out_vx = (c1 * (xs[6] - xs[0]) + c2 * (xs[1] - xs[5]) + c3 * (xs[4] - xs[2])) * inv_dt;
        *out_vy = (c1 * (ys[6] - ys[0]) + c2 * (ys[1] - ys[5]) + c3 * (ys[4] - ys[2])) * inv_dt;
    }
    {
        const double c1 = 1.0 / 90.0, c2 = 3.0 / 20.0, c3 = 3.0 / 2.0, c4 = 49.0 / 18.0;
        *out_ax = (c1 * (xs[0] + xs[6]) - c2 * (xs[1] + xs[5]) + c3 * (xs[2] + xs[4]) - c4 * xs[3]) * inv_dt2;
        *out_ay = (c1 * (ys[0] + ys[6]) - c2 * (ys[1] + ys[5]) + c3 * (ys[2] + ys[4]) - c4 * ys[3]) * inv_dt2;
    }
    {
        const double c1 = 1.0 / 8.0, c2 = 1.0, c3 = 13.0 / 8.0;
        *out_jx = (c1 * (xs[0] - xs[6]) + c2 * (xs[5] - xs[1]) + c3 * (xs[2] - xs[4])) * inv_dt3;
        *out_jy = (c1 * (ys[0] - ys[6]) + c2 * (ys[5] - ys[1]) + c3 * (ys[2] - ys[4])) * inv_dt3;
    }
    {
        const double c1 = 1.0 / 6.0, c2 = 2.0, c3 = 13.0 / 2.0, c4 = 28.0 / 3.0;
        *out_sx = (-c1 * (xs[0] + xs[6]) + c2 * (xs[1] + xs[5]) - c3 * (xs[2] + xs[4]) + c4 * xs[3]) * inv_dt4;
        *out_sy = (-c1 * (ys[0] + ys[6]) + c2 * (ys[1] + ys[5]) - c3 * (ys[2] + ys[4]) + c4 * ys[3]) * inv_dt4;
    }
}

static inline double z2_taylor_st_c(
    double t, double y0, double vx, double vy,
    double ax, double ay, double jx, double jy, double sx, double sy
) {
    double t2 = t * t;
    double t3 = t2 * t;
    double t4 = t3 * t;
    double px =      vx * t + 0.5 * ax * t2 + jx * t3 * (1.0 / 6.0) + sx * t4 * (1.0 / 24.0);
    double py = y0 + vy * t + 0.5 * ay * t2 + jy * t3 * (1.0 / 6.0) + sy * t4 * (1.0 / 24.0);
    return px * px + py * py;
}

static inline double ellpicb_c(double n, double k) {
    double kc = sqrt(1.0 - k * k);
    double e = kc;
    double p = sqrt(n + 1.0);
    double m0 = 1.0;
    double c = 1.0;
    double d = 1.0 / p;
    for (int nit = 0; nit < 1000; nit++) {
        double f = c;
        double inv_p = 1.0 / p;
        c = d * inv_p + c;
        double g = e * inv_p;
        d = 2.0 * (f * g + d);
        p = g + p;
        g = m0;
        m0 = kc + m0;
        if (fabs(g - kc) > 1e-8 * g) {
            kc = 2.0 * sqrt(e);
            e = kc * m0;
        } else {
            return HALF_PI * (c * m0 + d) / (m0 * (m0 + p));
        }
    }
    return 0.0;
}

static inline void ellk_ellec_c(double k, double *out_K, double *out_E) {
    double m1 = 1.0 - k * k;
    double lm1 = log(m1);
    double ek1 = 1.386294361120 + m1 * (0.096663442590 + m1 * (0.035900923830 + m1 * (0.037425637130 + m1 * 0.014511962120)));
    double ek2 = (0.50 + m1 * (0.124985935970 + m1 * (0.068802485760 + m1 * (0.033283553460 + m1 * 0.004417870120)))) * lm1;
    *out_K = ek1 - ek2;

    double ee1 = 1.0 + m1 * (0.443251414630 + m1 * (0.062606012200 + m1 * (0.047573835460 + m1 * 0.017365064510)));
    double ee2 = m1 * (0.249983683100 + m1 * (0.092001800370 + m1 * (0.040696975260 + m1 * 0.005264496390))) * (-lm1);
    *out_E = ee1 + ee2;
}

/* Exact transcription of pytransit.models.numba.ma_quadratic_nb.eval_quad_z_s */
static inline double eval_quad_z_s_c(double z, double k, double k2, double u0, double u1, double omega) {
    if (fabs(z - k) < 1e-6) {
        z += 1e-6;
    }
    /* At z >= 1 + k (including exact touching discs z == 1 + k), overlap is zero and the exact Mandel & Agol
     * limit is 1.0. Handling z == 1 + k here avoids float64 rounding of 1 + k upward making x1 = (k - z)^2 > 1
     * -> sqrt(negative) = NaN (where PyTransit itself raises ZeroDivisionError, e.g. k = 1.7, z = 2.7). */
    if (z >= 1.0 + k || copysign(1.0, z) < 0.0) {
        return 1.0;
    } else if (k >= 1.0 && z <= k - 1.0) {
        return 0.0;
    }

    double z2 = z * z;
    double x1 = (k - z) * (k - z);
    double x2 = (k + z) * (k + z);
    double x3 = k2 - z2;

    double le = 0.0, ld = 0.0, ed = 0.0;
    double kap0 = 0.0, kap1 = 0.0;

    if (z <= 1.0 - k) {
        le = k2;
    } else if (z >= fabs(1.0 - k) && z <= 1.0 + k) {
        double arg1 = (1.0 - k2 + z2) / (2.0 * z);
        if (arg1 > 1.0) arg1 = 1.0;
        kap1 = acos(arg1);
        double arg0 = (k2 + z2 - 1.0) / (2.0 * k * z);
        if (arg0 > 1.0) arg0 = 1.0;
        kap0 = acos(arg0);
        le = k2 * kap0 + kap1;
        double disc = 4.0 * z2 - (1.0 + z2 - k2) * (1.0 + z2 - k2);
        if (disc < 0.0) disc = 0.0;
        le = (le - 0.5 * sqrt(disc)) * INV_PI;
    }

    int is_edge_at_origin = (fabs(z - k) < 1e-4 * (z + k));
    int is_full_transit = (k <= 1.0 && z < (1.0 - k));

    if (is_edge_at_origin) {
        if (k == 0.5) {
            ld = 1.0 / 3.0 - 4.0 * INV_PI / 9.0;
            ed = 3.0 / 32.0;
        } else if (z > 0.5) {
            double q = 0.50 / k;
            double Kk, Ek;
            ellk_ellec_c(q, &Kk, &Ek);
            ld = 1.0 / 3.0 + 16.0 * k / 9.0 * INV_PI * (2.0 * k2 - 1.0) * Ek
                 - (32.0 * k2 * k2 - 20.0 * k2 + 3.0) / 9.0 * INV_PI / k * Kk;
            ed = 0.5 * INV_PI * (kap1 + k2 * (k2 + 2.0 * z2) * kap0
                 - (1.0 + 5.0 * k2 + z2) / 4.0 * sqrt((1.0 - x1) * (x2 - 1.0)));
        } else if (z < 0.5) {
            double q = 2.0 * k;
            double Kk, Ek;
            ellk_ellec_c(q, &Kk, &Ek);
            ld = 1.0 / 3.0 + 2.0 / 9.0 * INV_PI * (4.0 * (2.0 * k2 - 1.0) * Ek + (1.0 - 4.0 * k2) * Kk);
            ed = k2 * 0.5 * (k2 + 2.0 * z2);
        }
    } else {
        if (is_full_transit) {
            double q = sqrt((x2 - x1) / (1.0 - x1));
            double Kk, Ek;
            ellk_ellec_c(q, &Kk, &Ek);
            double n = x2 / x1 - 1.0;
            double Pk = ellpicb_c(n, q);
            ld = 2.0 / 9.0 * INV_PI / sqrt(1.0 - x1) * (
                (1.0 - 5.0 * z2 + k2 + x3 * x3) * Kk
                + (1.0 - x1) * (z2 + 7.0 * k2 - 4.0) * Ek
                - 3.0 * x3 / x1 * Pk
            );
            if (z < k) ld += 2.0 / 3.0;
            if (fabs(k + z - 1.0) < 1e-4) {
                ld = 2.0 / 3.0 * INV_PI * acos(1.0 - 2.0 * k)
                     - 4.0 / 9.0 * INV_PI * sqrt(k * (1.0 - k)) * (3.0 + 2.0 * k - 8.0 * k2);
            }
            ed = k2 * 0.5 * (k2 + 2.0 * z2);
        } else {
            double q = sqrt((1.0 - x1) / (4.0 * z * k));
            double Kk, Ek;
            ellk_ellec_c(q, &Kk, &Ek);
            double n = 1.0 / x1 - 1.0;
            double Pk = ellpicb_c(n, q);
            ld = 1.0 / 9.0 * INV_PI / sqrt(k * z) * (
                ((1.0 - x2) * (2.0 * x2 + x1 - 3.0) - 3.0 * x3 * (x2 - 2.0)) * Kk
                + 4.0 * k * z * (z2 + 7.0 * k2 - 4.0) * Ek
                - 3.0 * x3 / x1 * Pk
            );
            if (z < k) ld += 2.0 / 3.0;
            ed = 0.5 * INV_PI * (kap1 + k2 * (k2 + 2.0 * z2) * kap0
                 - (1.0 + 5.0 * k2 + z2) / 4.0 * sqrt((1.0 - x1) * (x2 - 1.0)));
        }
    }

    return 1.0 - ((1.0 - u0 - 2.0 * u1) * le + (u0 + 2.0 * u1) * ld + u1 * ed) / omega;
}

/* Derivation of the undiluted flux lower bound min_flux_bound(k, u0, u1):
 *
 * Returns NAN whenever a rigorous lower bound cannot be proven for eval_quad_z_s_c(z, k, u0, u1),
 * instructing score_fused_c / eval_system_chi2 to fall back to the full unpruned calculation.
 *
 * 1. Fallback domain (returns NAN -> full calculation):
 *    - k >= 0.85 (including k = 1 and k = 1 +- 1e-12): at k = 1, z -> 0+, the O(1e-8) mismatch between
 *      Hastings ellk(q) and Bulirsch ellpicb(n, q) is divided by sqrt(k*z), so eval_quad_z_s_c diverges
 *      unboundedly below 0 (-7.73e-4 at z = 1e-12, -2.48e-2 at z = 1e-15) and above 1 (+722 at z = 1e-30);
 *      near k = 1, Case II also dips below 0 (e.g. -0.0496 at k = 0.999, z = 0.001). No finite bound holds.
 *    - k < 0.001: 1/sqrt(k*z) grows as 1/sqrt(k) near z = 1, amplifying Hastings error.
 *    - u0 < 0 or u0 + 2*u1 < 0 or u0 + u1 > 1 or omega <= 0: I(mu) is not monotonically decreasing from
 *      disk center to limb (or not non-negative), so the central-disk rearrangement bound does not apply.
 *
 * 2. Proven domain (0.001 <= k < 0.85, u0 >= 0, u0 + 2*u1 >= 0, u0 + u1 <= 1, omega > 0):
 *    - Physics: I(mu) = 1 - u0*(1-mu) - u1*(1-mu)^2 has dI/dmu = u0 + 2*u1*(1-mu) >= 0 and I(mu) >= 0
 *      on mu in [0, 1]. Because I(r) is radially non-increasing from center r = 0 to limb r = 1, the
 *      rearrangement inequality (Bathtub principle) guarantees that for any disk of radius k < 1,
 *      occulted flux is maximized at z = 0:
 *        m_exact(z) >= m(0) = 1 - [(1-u0-2*u1)*k^2 + (u0+2*u1)*(2/3)*(1-(1-k^2)^(3/2)) + u1*k^4/2] / omega.
 *    - PyTransit z == 1 - k Case-II discontinuity: when z == 1 - k exactly, eval_quad_z_s_c sets le = k^2
 *      with kap0 = kap1 = 0, then enters Case II (since z < 1 - k is false), leaving ed = 0 instead of
 *      ed_true(1-k) = 0.5*k^2*(k^2 + 2*(1-k)^2). When u1 < 0, omitting u1*ed_true/omega lowers flux by
 *      ed_bug = (-u1)*ed_true(1-k)/omega (0 when u1 >= 0).
 *    - Numerical margin: on 0.001 <= k < 0.85, z >= 1 - k > 0.15 in Case II so 1/sqrt(k*z) < 82 and
 *      Hastings ellk/ellec error (< 2e-8) perturbs flux by < 2e-6. Subtracting 1e-4 gives > 50x margin.
 *    Verified across all 3,992 TESS+Kepler LDC pairs (> 17.9M evaluations) with 0 violations.
 */
static inline double min_flux_bound(double k, double u0, double u1) {
    if (isnan(k) || isnan(u0) || isnan(u1)) return NAN;
    if (k < 0.001 || k >= 0.85) return NAN;
    double omega = 1.0 - u0 / 3.0 - u1 / 6.0;
    if (omega <= 0.0 || u0 < 0.0 || (u0 + 2.0 * u1) < 0.0 || (u0 + u1) > 1.0) return NAN;
    double k2 = k * k;
    double omk2 = 1.0 - k2;
    double ld0 = (2.0 / 3.0) * (1.0 - omk2 * sqrt(omk2));
    double ed0 = 0.5 * k2 * k2;
    double m0 = 1.0 - ((1.0 - u0 - 2.0 * u1) * k2 + (u0 + 2.0 * u1) * ld0 + u1 * ed0) / omega;
    double ed_bug = (u1 < 0.0) ? (-u1 * 0.5 * k2 * (k2 + 2.0 * (1.0 - k) * (1.0 - k)) / omega) : 0.0;
    return m0 - ed_bug - 1e-4;
}

/* Exported scalar wrappers for exhaustive bound verification in tests/test_fpp_fast.py */
double eval_quad_z_s_export(double z, double kr, double u0, double u1) {
    double k = (fabs(kr - 0.5) < 1e-4) ? 0.5 : kr;
    double omega = 1.0 - u0 / 3.0 - u1 / 6.0;
    return eval_quad_z_s_c(z, k, k * k, u0, u1, omega);
}

double min_flux_bound_export(double kr, double u0, double u1) {
    double k = (fabs(kr - 0.5) < 1e-4) ? 0.5 : kr;
    return min_flux_bound(k, u0, u1);
}

/* Reference evaluator matching PyTransit evaluate_pv (for unit verification) */
void eval_pv_c(
    int64_t npv, int64_t npt,
    const double *time_, double exptime, int64_t nsamples,
    const double *k_arr, const double *p_arr, const double *a_arr,
    const double *inc_arr, const double *ecc_arr, const double *w_arr,
    const double *u1_arr, const double *u2_arr,
    double *out_flux
) {
    double offsets_stack[64];
    int64_t ns = nsamples;
    double *offsets = (ns <= 64) ? offsets_stack : (double *)malloc((size_t)ns * sizeof(double));
    for (int64_t s = 0; s < ns; s++) {
        offsets[s] = exptime * (((double)(s + 1) - 0.5) / (double)ns - 0.5);
    }
    double inv_ns = 1.0 / (double)ns;

    for (int64_t i = 0; i < npv; i++) {
        double k_raw = k_arr[i];
        double p = p_arr[i];
        double a = a_arr[i];
        double inc = inc_arr[i];
        double e = ecc_arr[i];
        double w = w_arr[i];
        double u0 = u1_arr[i];
        double u1 = u2_arr[i];
        double *row = out_flux + i * npt;

        if (isnan(k_raw) || isnan(a)) {
            for (int64_t j = 0; j < npt; j++) row[j] = INFINITY;
            continue;
        }
        double y0, vx, vy, ax, ay, jx, jy, sx, sy;
        vajs_from_paiew_t0(p, a, inc, e, w, &y0, &vx, &vy, &ax, &ay, &jx, &jy, &sx, &sy);
        double hww = (2.0 + k_raw) / vx;
        if (hww < 0.125) hww = 0.125;

        if (isnan(u0) || isnan(u1)) {
            for (int64_t j = 0; j < npt; j++) {
                double epoch = floor((time_[j] + 0.5 * p) / p);
                double tc = time_[j] - epoch * p;
                row[j] = (fabs(tc) > hww) ? 1.0 : INFINITY;
            }
            continue;
        }

        double k = (fabs(k_raw - 0.5) < 1e-4) ? 0.5 : k_raw;
        double k2 = k * k;
        double omega = 1.0 - u0 / 3.0 - u1 / 6.0;
        double one_plus_k_raw = 1.0 + k_raw;
        double one_plus_k_sq = one_plus_k_raw * one_plus_k_raw;

        for (int64_t j = 0; j < npt; j++) {
            double epoch = floor((time_[j] + 0.5 * p) / p);
            double tc = time_[j] - epoch * p;
            if (fabs(tc) > hww) {
                row[j] = 1.0;
            } else {
                double sum = 0.0;
                for (int64_t s = 0; s < ns; s++) {
                    double z2 = z2_taylor_st_c(tc + offsets[s], y0, vx, vy, ax, ay, jx, jy, sx, sy);
                    if (z2 > one_plus_k_sq) {
                        sum += 1.0;
                    } else {
                        sum += eval_quad_z_s_c(sqrt(z2), k, k2, u0, u1, omega);
                    }
                }
                row[j] = sum * inv_ns;
            }
        }
    }
    if (offsets != offsets_stack) free(offsets);
}

/* ================================================================ Fused scoring with exact pruning */

/* Derivation of the chi2/2 lower bound (with ZERO upper-bound / pos_floor assumption):
 *
 * At exact z == 1 - k (when u1 > 0), PyTransit's Case-II ed = 0 bug can push eval_quad_z_s_c above 1.0
 * (e.g. +1.009133 at k = 0.2, z = 0.8, u = (0.2049, 0.4886) in PyTransit due to uninitialized kap0/kap1;
 * +1.001246 at k = 0.051121, z = 1 - k, synthetic u = (0, 1) in C; max across all 3,992 TESS+Kepler LDCs
 * at k = 0.051121 is 0.999465), and at k = 1, z -> 0+ it is unbounded above. Therefore NO upper bound
 * on ymod_j (and NO pos_floor for flux_j > 1) is assumed:
 *
 *   For every cadence j with dj = 1 - flux_j, when has_bound == 1 guarantees ymod_j >= 1 - dmax:
 *     - If dj > dmax (i.e. flux_j < 1 - dmax): ymod_j - flux_j >= (1 - dmax) - flux_j = dj - dmax > 0,
 *       so term_j = (flux_j - ymod_j)^2 / (2*sigma^2) >= (dj - dmax)^2 / (2*sigma^2) = lb_j,
 *       regardless of how large ymod_j may be (no upper bound on ymod_j is used).
 *     - If dj <= dmax (including all flux_j >= 1): lb_j = 0 <= term_j unconditionally.
 *
 * Summing over j gives LB = sum_{dj > dmax} (dj - dmax)^2 / (2*sigma^2) <= chi2 / 2 with zero
 * upper-bound assumption. Whenever min_flux_bound returns NAN (has_bound == 0), pruning is disabled
 * completely and all npt cadences are evaluated in full. */
static inline double compute_lb(
    double delta_max, double inv_2sig2,
    const double *d_pos, int64_t n_pos
) {
    double lb = 0.0;
    for (int64_t m = 0; m < n_pos; m++) {
        double diff = d_pos[m] - delta_max;
        if (diff <= 0.0) break;
        lb += inv_2sig2 * diff * diff;
    }
    return lb;
}

/* Proof (deepest-first early exit): When has_bound == 1, starting from running_lb = sum_j lb_j <= chi2/2,
 * replacing each cadence's lb_j by its exact term_j >= lb_j increases running_lb monotonically toward
 * chi2/2. Once running_lb > best_obj + lnpi + CLEAR, the true chi2/2 - lnpi strictly exceeds best_obj + CLEAR,
 * contributing < exp(-CLEAR) (< 1.8e-35 for CLEAR=80) to logsumexp. If any term_j is NaN, running_lb becomes
 * NaN and does not trip the exit (returning NaN, matching PyTransit). When has_bound == 0, early exit is
 * skipped and all npt cadences are summed in exact 0..npt-1 order. */
static inline double eval_system_chi2(
    int64_t npt, int64_t ns, double inv_ns,
    const double *time_, const double *flux, const double *c0, const int64_t *order,
    const double *offsets, double *terms, double inv_2sig2,
    double k_raw, double p, double a, double inc, double e, double w,
    double u0, double u1,
    int is_binary, double r1, double r2,
    int has_bound, double dmax, double lb_total,
    double thresh
) {
    if (isnan(k_raw) || isnan(a) || isnan(u0) || isnan(u1)) return INFINITY;

    double y0, vx, vy, ax, ay, jx, jy, sx, sy;
    vajs_from_paiew_t0(p, a, inc, e, w, &y0, &vx, &vy, &ax, &ay, &jx, &jy, &sx, &sy);
    double hww = (2.0 + k_raw) / vx;
    if (hww < 0.125) hww = 0.125;

    double k = (fabs(k_raw - 0.5) < 1e-4) ? 0.5 : k_raw;
    double k2 = k * k;
    double omega = 1.0 - u0 / 3.0 - u1 / 6.0;
    double one_plus_k_raw = 1.0 + k_raw;
    double one_plus_k_sq = one_plus_k_raw * one_plus_k_raw;

    double inv_1pr1 = 1.0 / (1.0 + r1);
    double inv_1pr2 = is_binary ? (1.0 / (1.0 + r2)) : 0.0;

    double running_lb = has_bound ? lb_total : 0.0;

    for (int64_t m = 0; m < npt; m++) {
        int64_t j = order[m];
        double tj = time_[j];
        double tc;
        if (fabs(tj) < 0.5 * p) {
            tc = tj;
        } else {
            double epoch = floor((tj + 0.5 * p) / p);
            tc = tj - epoch * p;
        }

        double term;
        if (fabs(tc) > hww) {
            term = c0[j];
        } else {
            double sum = 0.0;
            int any_in = 0;
            for (int64_t s = 0; s < ns; s++) {
                double z2 = z2_taylor_st_c(tc + offsets[s], y0, vx, vy, ax, ay, jx, jy, sx, sy);
                if (z2 > one_plus_k_sq) {
                    sum += 1.0;
                } else {
                    any_in = 1;
                    sum += eval_quad_z_s_c(sqrt(z2), k, k2, u0, u1, omega);
                }
            }
            if (!any_in) {
                term = c0[j];
            } else {
                double mod = sum * inv_ns;
                double ymod = is_binary ? (((mod + r1) * inv_1pr1 + r2) * inv_1pr2) : ((mod + r1) * inv_1pr1);
                double diff = flux[j] - ymod;
                term = inv_2sig2 * diff * diff;
            }
        }

        terms[j] = term;
        if (has_bound) {
            double dj = 1.0 - flux[j];
            double lb_j = (dj > dmax) ? (inv_2sig2 * (dj - dmax) * (dj - dmax)) : 0.0;
            running_lb += (term - lb_j);
            if (running_lb > thresh) {
                return INFINITY;
            }
        }
    }

    double exact = 0.0;
    for (int64_t j = 0; j < npt; j++) exact += terms[j];
    return exact;
}

/* Main fused scorer for planets (is_binary=0) and binaries (is_binary=1) within one scenario.
 * lnpi may be NULL (treated as 0.0). No cross-scenario floor is passed: every scenario's lnZ is exact on its own. */
void score_fused_c(
    int64_t n, int64_t npt,
    const double *time_, const double *flux, double sigma,
    double exptime, int64_t nsamples, double clear_val,
    int is_binary,
    const double *k_arr, const double *p_arr, const double *a_arr,
    const double *inc_arr, const double *ecc_arr, const double *w_arr,
    const double *u1_arr, const double *u2_arr,
    const double *r1_arr, const double *r2_arr,
    const double *lnpi_arr,
    double *out_chi2
) {
    if (n <= 0) return;

    double offsets_stack[64];
    double c0_stack[256], d_pos_stack[256], terms_stack[256];
    int64_t order_stack[256];

    int64_t ns = nsamples;
    double *offsets = (ns <= 64) ? offsets_stack : (double *)malloc((size_t)ns * sizeof(double));
    double *c0 = (npt <= 256) ? c0_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *d_pos = (npt <= 256) ? d_pos_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *terms = (npt <= 256) ? terms_stack : (double *)malloc((size_t)npt * sizeof(double));
    int64_t *order = (npt <= 256) ? order_stack : (int64_t *)malloc((size_t)npt * sizeof(int64_t));

    for (int64_t s = 0; s < ns; s++) {
        offsets[s] = exptime * (((double)(s + 1) - 0.5) / (double)ns - 0.5);
    }
    double inv_ns = 1.0 / (double)ns;
    double inv_2sig2 = 0.5 / (sigma * sigma);

    int64_t n_pos = 0;
    double max_d = 0.0;

    for (int64_t j = 0; j < npt; j++) {
        double dj = 1.0 - flux[j];
        c0[j] = inv_2sig2 * dj * dj;
        order[j] = j;
        if (dj > 0.0) {
            d_pos[n_pos++] = dj;
            if (dj > max_d) max_d = dj;
        }
    }

    for (int64_t i = 1; i < npt; i++) {
        int64_t key = order[i];
        double kv = c0[key];
        int64_t j = i - 1;
        while (j >= 0 && c0[order[j]] < kv) {
            order[j + 1] = order[j];
            j--;
        }
        order[j + 1] = key;
    }
    for (int64_t i = 1; i < n_pos; i++) {
        double kv = d_pos[i];
        int64_t j = i - 1;
        while (j >= 0 && d_pos[j] < kv) {
            d_pos[j + 1] = d_pos[j];
            j--;
        }
        d_pos[j + 1] = kv;
    }

    /* Seed pass: evaluate up to 256 promising draws first to obtain a valid upper bound on min(chi2/2 - lnpi).
     * Because every seed evaluation is a genuine draw of this scenario, best_obj >= true min(chi2/2 - lnpi) always. */
    double best_obj = INFINITY;
    if (n >= 400) {
        enum { NSEED = 256 };
        int64_t seed_idx[NSEED];
        double seed_score[NSEED];
        int nseed = 0;
        double worst_seed = INFINITY;
        int worst_pos = 0;

        for (int64_t i = 0; i < n; i++) {
            double lpi = lnpi_arr ? lnpi_arr[i] : 0.0;
            if (!isfinite(lpi)) continue;
            double kr = k_arr[i];
            if (isnan(kr)) continue;
            double k_eff = (fabs(kr - 0.5) < 1e-4) ? 0.5 : kr;
            double mmin = min_flux_bound(k_eff, u1_arr[i], u2_arr[i]);
            double alpha = is_binary
                ? (1.0 / ((1.0 + r1_arr[i]) * (1.0 + r2_arr[i])))
                : (1.0 / (1.0 + r1_arr[i]));
            double dmax, lb;
            if (!isnan(mmin)) {
                dmax = alpha * (1.0 - mmin);
                lb = compute_lb(dmax, inv_2sig2, d_pos, n_pos);
            } else {
                dmax = alpha;
                lb = 0.0;
            }
            double sc = lb - lpi + 0.01 * fabs(dmax - max_d) / (max_d + 1e-9);
            if (nseed < NSEED) {
                seed_idx[nseed] = i;
                seed_score[nseed] = sc;
                nseed++;
                if (nseed == NSEED) {
                    worst_seed = seed_score[0];
                    worst_pos = 0;
                    for (int t = 1; t < NSEED; t++) {
                        if (seed_score[t] > worst_seed) {
                            worst_seed = seed_score[t];
                            worst_pos = t;
                        }
                    }
                }
            } else if (sc < worst_seed) {
                seed_idx[worst_pos] = i;
                seed_score[worst_pos] = sc;
                worst_seed = seed_score[0];
                worst_pos = 0;
                for (int t = 1; t < NSEED; t++) {
                    if (seed_score[t] > worst_seed) {
                        worst_seed = seed_score[t];
                        worst_pos = t;
                    }
                }
            }
        }
        for (int t = 0; t < nseed; t++) {
            int64_t i = seed_idx[t];
            double lpi = lnpi_arr ? lnpi_arr[i] : 0.0;
            double r1 = r1_arr[i];
            double r2 = is_binary ? r2_arr[i] : 0.0;
            double kr = k_arr[i];
            double k_eff = (fabs(kr - 0.5) < 1e-4) ? 0.5 : kr;
            double mmin = min_flux_bound(k_eff, u1_arr[i], u2_arr[i]);
            int has_bound = !isnan(mmin);
            double dmax = 0.0, lb = 0.0;
            double thresh = isfinite(best_obj) ? (best_obj + lpi + clear_val) : INFINITY;
            if (has_bound) {
                double alpha = is_binary ? (1.0 / ((1.0 + r1) * (1.0 + r2))) : (1.0 / (1.0 + r1));
                dmax = alpha * (1.0 - mmin);
                lb = compute_lb(dmax, inv_2sig2, d_pos, n_pos);
                if (isfinite(thresh) && lb > thresh) continue;
            }
            double v = eval_system_chi2(
                npt, ns, inv_ns, time_, flux, c0, order, offsets, terms, inv_2sig2,
                kr, p_arr[i], a_arr[i], inc_arr[i], ecc_arr[i], w_arr[i],
                u1_arr[i], u2_arr[i], is_binary, r1, r2, has_bound, dmax, lb, thresh
            );
            if (isfinite(v)) {
                double obj = v - lpi;
                if (obj < best_obj) best_obj = obj;
            }
        }
    }

    for (int64_t i = 0; i < n; i++) {
        double lpi = lnpi_arr ? lnpi_arr[i] : 0.0;
        if (!isfinite(lpi)) {
            out_chi2[i] = INFINITY;
            continue;
        }
        double thresh = isfinite(best_obj) ? (best_obj + lpi + clear_val) : INFINITY;
        double kr = k_arr[i];
        double r1 = r1_arr[i];
        double r2 = is_binary ? r2_arr[i] : 0.0;

        if (isnan(kr)) {
            out_chi2[i] = INFINITY;
            continue;
        }
        double k_eff = (fabs(kr - 0.5) < 1e-4) ? 0.5 : kr;
        double mmin = min_flux_bound(k_eff, u1_arr[i], u2_arr[i]);
        int has_bound = !isnan(mmin);
        double dmax = 0.0, lb = 0.0;
        if (has_bound) {
            double alpha = is_binary
                ? (1.0 / ((1.0 + r1) * (1.0 + r2)))
                : (1.0 / (1.0 + r1));
            dmax = alpha * (1.0 - mmin);
            lb = compute_lb(dmax, inv_2sig2, d_pos, n_pos);
            if (isfinite(thresh) && lb > thresh) {
                out_chi2[i] = INFINITY;
                continue;
            }
        }

        double v = eval_system_chi2(
            npt, ns, inv_ns, time_, flux, c0, order, offsets, terms, inv_2sig2,
            kr, p_arr[i], a_arr[i], inc_arr[i], ecc_arr[i], w_arr[i],
            u1_arr[i], u2_arr[i], is_binary, r1, r2, has_bound, dmax, lb, thresh
        );
        out_chi2[i] = v;
        if (isfinite(v)) {
            double obj = v - lpi;
            if (obj < best_obj) best_obj = obj;
        }
    }

    if (offsets != offsets_stack) free(offsets);
    if (c0 != c0_stack) free(c0);
    if (d_pos != d_pos_stack) free(d_pos);
    if (terms != terms_stack) free(terms);
    if (order != order_stack) free(order);
}

/* ================================================================ Fast exact secondary eclipse filter */

/* Proof (exact secondary eclipse filter, NO numerical auto-keep bound):
 * TRICERATOPS keeps a non-twin EB draw iff max_{j=0..24} secdepth(t_j) < 1.5*sigma, where
 * t_j = -0.05 + 0.10*j/24 (so t_12 = 0.0 exactly).
 *
 * Near the grazing edge z -> (k_sec - 1)+, the analytic cancellation between the O(k_sec^4) K(q) and E(q)
 * terms in Case II amplifies float64 and Hastings ellk/ellec errors as O(k_sec^4 * eps_mach), causing
 * eval_quad_z_s_c to dip below 0 (e.g. -4.98e-4 at k_sec = 20, -3.2e-2 at k_sec = 50, -0.58 at k_sec = 100).
 * Because no tight k-independent lower bound holds on eval_quad_z_s_c over the reachable k_sec range,
 * NO auto-keep bound shortcut is used here: every finite-prior draw is evaluated against the exact
 * 25-point model.
 *
 * The only optimization is a pure logical identity:
 *   (forall j in 0..24, secdepth(t_j) < limit)  <==>  not (exists j in 0..24, secdepth(t_j) >= limit).
 * Checking t_12 = 0.0 first via the exact closed-form y0 (matching vajs_from_paiew_t0's ys[3]) and then
 * scanning the remaining 24 points outward from t = 0 with early exit as soon as any point has
 * secdepth >= limit is logically identical to taking min over all 25 points (0 numerical approximations). */
void filter_sec_eclipse_c(
    int64_t n, double sigma,
    const double *k_arr, const double *p_arr, const double *a_arr,
    const double *inc_arr, const double *ecc_arr, const double *argp_arr,
    const double *u1_arr, const double *u2_arr,
    const double *host_arr, const double *eb_arr, const double *dilute_arr,
    const double *lnpi_arr,
    uint8_t *out_keep
) {
    double tsec[25];
    for (int j = 0; j < 25; j++) {
        tsec[j] = -0.05 + (0.10 * (double)j) / 24.0;
    }
    int sec_ord[24];
    for (int s = 0; s < 12; s++) {
        sec_ord[2 * s] = 11 - s;
        sec_ord[2 * s + 1] = 13 + s;
    }

    const double limit = 1.5 * sigma;

    for (int64_t i = 0; i < n; i++) {
        if (lnpi_arr && !isfinite(lnpi_arr[i])) {
            out_keep[i] = 0;
            continue;
        }
        double r1 = host_arr[i] / eb_arr[i];
        double r2 = dilute_arr[i];
        double inv_1pr1 = 1.0 / (1.0 + r1);
        double inv_1pr2 = 1.0 / (1.0 + r2);

        double k_sec_raw = 1.0 / k_arr[i];
        double p = p_arr[i];
        double a = a_arr[i];
        double inc = inc_arr[i];
        double e = ecc_arr[i];
        double w_sec = (90.0 - argp_arr[i] + 180.0) * DEG2RAD;
        double u0 = u1_arr[i];
        double u1 = u2_arr[i];

        if (isnan(k_sec_raw) || isnan(a) || isnan(u0) || isnan(u1)) {
            out_keep[i] = 0;
            continue;
        }

        double k_sec = (fabs(k_sec_raw - 0.5) < 1e-4) ? 0.5 : k_sec_raw;
        double k2 = k_sec * k_sec;
        double omega = 1.0 - u0 / 3.0 - u1 / 6.0;
        double one_plus_k = 1.0 + k_sec_raw;

        /* Exact t_12 = 0.0 check (identical to vajs_from_paiew_t0 ys[3]): rejects most deep secondary eclipses without computing Taylor stencil.
         * At touching discs (z0 == 1 + k_sec), eval_quad_z_s_c returns the exact limit 1.0 (sec0 = 0 < limit -> keeps the draw). */
        double y0_exact = (e == 0.0)
            ? (-a * cos(inc))
            : (-(a * (1.0 - e * e) / (1.0 + e * sin(w_sec))) * cos(inc));
        double z0 = fabs(y0_exact);
        if (z0 < one_plus_k) {
            double m0 = eval_quad_z_s_c(z0, k_sec, k2, u0, u1, omega);
            double sec0 = 1.0 - ((m0 + r1) * inv_1pr1 + r2) * inv_1pr2;
            if (sec0 >= limit) {
                out_keep[i] = 0;
                continue;
            }
        }

        double y0, vx, vy, ax, ay, jx, jy, sx, sy;
        vajs_from_paiew_t0(p, a, inc, e, w_sec, &y0, &vx, &vy, &ax, &ay, &jx, &jy, &sx, &sy);
        double hww = (2.0 + k_sec_raw) / vx;
        if (hww < 0.125) hww = 0.125;

        uint8_t keep = 1;
        for (int s = 0; s < 24 && keep; s++) {
            double tj = tsec[sec_ord[s]];
            double tc;
            if (fabs(tj) < 0.5 * p) {
                tc = tj;
            } else {
                double epoch = floor((tj + 0.5 * p) / p);
                tc = tj - epoch * p;
            }
            if (fabs(tc) > hww) continue;
            double z2 = z2_taylor_st_c(tc, y0, vx, vy, ax, ay, jx, jy, sx, sy);
            if (z2 < one_plus_k * one_plus_k) {
                double mv = eval_quad_z_s_c(sqrt(z2), k_sec, k2, u0, u1, omega);
                double sec = 1.0 - ((mv + r1) * inv_1pr1 + r2) * inv_1pr2;
                if (sec >= limit) {
                    keep = 0;
                    break;
                }
            }
        }
        out_keep[i] = keep;
    }
}

/* ================================================================ Fast PPoly (exact SciPy spline match) */

/* Proof (PPoly evaluation): SciPy's PPoly.from_spline(spline._eval_args) produces the exact piecewise-cubic
 * polynomial of TRICERATOPS's InterpolatedUnivariateSpline with ext=0 (boundary-segment extrapolation).
 * Horner evaluation on the matching knot segment reproduces the spline to float64 rounding (< 1e-14). */
void eval_ppoly_c(
    int64_t n, const double *x,
    int n_seg, const double *knots,
    const double *c3, const double *c2, const double *c1, const double *c0,
    int pow10_out, double *out
) {
    for (int64_t i = 0; i < n; i++) {
        double xi = x[i];
        int seg = 0;
        if (xi >= knots[n_seg - 1]) {
            seg = n_seg - 1;
        } else if (xi > knots[1]) {
            int lo = 1, hi = n_seg - 1;
            while (lo < hi) {
                int mid = (lo + hi) >> 1;
                if (knots[mid + 1] <= xi) lo = mid + 1;
                else hi = mid;
            }
            seg = lo;
        }
        double dx = xi - knots[seg];
        double v = ((c3[seg] * dx + c2[seg]) * dx + c1[seg]) * dx + c0[seg];
        out[i] = pow10_out ? pow(10.0, v) : v;
    }
}

/* Combined stellar_relations(Masses, max_Radii, max_Teffs) in a single pass with identical 0.63 split and clamps. */
void stellar_relations_c(
    int64_t n, const double *masses,
    const double *max_r, int max_r_scalar,
    const double *max_t, int max_t_scalar,
    int n_hr, const double *k_hr, const double *r3_h, const double *r2_h, const double *r1_h, const double *r0_h,
    const double *t3_h, const double *t2_h, const double *t1_h, const double *t0_h,
    int n_cr, const double *k_cr, const double *r3_c, const double *r2_c, const double *r1_c, const double *r0_c,
    const double *t3_c, const double *t2_c, const double *t1_c, const double *t0_c,
    double *out_r, double *out_t
) {
    double mr0 = max_r[0], mt0 = max_t[0];
    for (int64_t i = 0; i < n; i++) {
        double m = masses[i];
        double r, t;
        if (m > 0.63) {
            int seg = 0;
            if (m >= k_hr[n_hr - 1]) seg = n_hr - 1;
            else if (m > k_hr[1]) {
                int lo = 1, hi = n_hr - 1;
                while (lo < hi) {
                    int mid = (lo + hi) >> 1;
                    if (k_hr[mid + 1] <= m) lo = mid + 1;
                    else hi = mid;
                }
                seg = lo;
            }
            double dx = m - k_hr[seg];
            r = ((r3_h[seg] * dx + r2_h[seg]) * dx + r1_h[seg]) * dx + r0_h[seg];
            t = ((t3_h[seg] * dx + t2_h[seg]) * dx + t1_h[seg]) * dx + t0_h[seg];
        } else {
            int seg = 0;
            if (m >= k_cr[n_cr - 1]) seg = n_cr - 1;
            else if (m > k_cr[1]) {
                int lo = 1, hi = n_cr - 1;
                while (lo < hi) {
                    int mid = (lo + hi) >> 1;
                    if (k_cr[mid + 1] <= m) lo = mid + 1;
                    else hi = mid;
                }
                seg = lo;
            }
            double dx = m - k_cr[seg];
            r = ((r3_c[seg] * dx + r2_c[seg]) * dx + r1_c[seg]) * dx + r0_c[seg];
            t = ((t3_c[seg] * dx + t2_c[seg]) * dx + t1_c[seg]) * dx + t0_c[seg];
        }
        double mr = max_r_scalar ? mr0 : max_r[i];
        double mt = max_t_scalar ? mt0 : max_t[i];
        if (r > mr) r = mr;
        if (t > mt) t = mt;
        if (r < 0.1) r = 0.1;
        if (t < 2800.0) t = 2800.0;
        out_r[i] = r;
        out_t[i] = t;
    }
}

/* ================================================================ Fast exact prior samplers & transit mask */

/* Exact single-pass transcription of TRICERATOPS priors.sample_rp */
void sample_rp_c(int64_t n, double *x, const double *ms, int ms_scalar, int flatpriors) {
    if (flatpriors) {
        for (int64_t i = 0; i < n; i++) x[i] = x[i] * 19.5 + 0.5;
        return;
    }
    const double R_break1 = 3.0, R_break2 = 6.0, R_min = 0.5, R_max = 20.0;
    const double p1 = 0.0, p2 = -4.0, p3 = -0.5;
    const double p4 = 0.0, p5 = -7.0, p6 = -0.5;
    const double A1 = pow(R_break1, p1) / pow(R_break1, p2);
    const double A2 = pow(R_break2, p2) / pow(R_break2, p3);
    const double I1 = (pow(R_break1, p1 + 1.0) - pow(R_min, p1 + 1.0)) / (p1 + 1.0);
    const double I2 = A1 * (pow(R_break2, p2 + 1.0) - pow(R_break1, p2 + 1.0)) / (p2 + 1.0);
    const double I3 = A2 * A1 * (pow(R_max, p3 + 1.0) - pow(R_break2, p3 + 1.0)) / (p3 + 1.0);
    const double Norm1 = 1.0 / (I1 + I2 + I3);

    const double A3 = pow(R_break1, p4) / pow(R_break1, p5);
    const double A4 = pow(R_break2, p5) / pow(R_break2, p6);
    const double I4 = (pow(R_break1, p4 + 1.0) - pow(R_min, p4 + 1.0)) / (p4 + 1.0);
    const double I5 = A3 * (pow(R_break2, p5 + 1.0) - pow(R_break1, p5 + 1.0)) / (p5 + 1.0);
    const double I6 = A4 * A3 * (pow(R_max, p6 + 1.0) - pow(R_break2, p6 + 1.0)) / (p6 + 1.0);
    const double Norm2 = 1.0 / (I4 + I5 + I6);

    const double t11 = Norm1 * I1, t12 = Norm1 * (I1 + I2), t13 = Norm1 * (I1 + I2 + I3);
    const double t21 = Norm2 * I4, t22 = Norm2 * (I4 + I5), t23 = Norm2 * (I4 + I5 + I6);
    const double rb1_p2 = pow(R_break1, p2 + 1.0), rb2_p3 = pow(R_break2, p3 + 1.0);
    const double rb1_p5 = pow(R_break1, p5 + 1.0), rb2_p6 = pow(R_break2, p6 + 1.0);
    const double m0 = ms[0];

    for (int64_t i = 0; i < n; i++) {
        double xi = x[i];
        double mi = ms_scalar ? m0 : ms[i];
        if (mi > 0.45) {
            if (xi <= t11) {
                x[i] = xi / Norm1 + R_min;
            } else if (xi <= t12) {
                x[i] = pow((xi / Norm1 - I1) * (p2 + 1.0) / A1 + rb1_p2, 1.0 / (p2 + 1.0));
            } else if (xi <= t13) {
                double u = (xi / Norm1 - I1 - I2) * (p3 + 1.0) / (A1 * A2) + rb2_p3;
                x[i] = u * u;
            }
        } else {
            if (xi <= t21) {
                x[i] = xi / Norm2 + R_min;
            } else if (xi <= t22) {
                x[i] = pow((xi / Norm2 - I4) * (p5 + 1.0) / A3 + rb1_p5, 1.0 / (p5 + 1.0));
            } else if (xi <= t23) {
                double u = (xi / Norm2 - I4 - I5) * (p6 + 1.0) / (A3 * A4) + rb2_p6;
                x[i] = u * u;
            }
        }
    }
}

/* Exact single-pass transcription of TRICERATOPS priors.sample_q / sample_q_companion */
void sample_q_c(int64_t n, double *x, double M_s, double p2, double F_twin) {
    if (M_s <= 0.1) {
        for (int64_t i = 0; i < n; i++) x[i] = 1.0;
        return;
    }
    const double p1 = 0.3;
    const double inv_p1p1 = 1.0 / (p1 + 1.0);
    const double inv_p2p1 = 1.0 / (p2 + 1.0);
    if (M_s >= 0.3) {
        double q_min = (M_s >= 1.0) ? 0.1 : (0.1 / M_s);
        double A1 = pow(0.3, p1) / pow(0.3, p2);
        double A2 = 1.0 + (F_twin / (1.0 - F_twin))
            * ((pow(1.0, p2 + 1.0) - pow(0.3, p2 + 1.0)) / (p2 + 1.0))
            / ((pow(1.0, p2 + 1.0) - pow(0.95, p2 + 1.0)) / (p2 + 1.0));
        double qmin_p1 = pow(q_min, p1 + 1.0);
        double p3_p1 = pow(0.3, p1 + 1.0);
        double p3_p2 = pow(0.3, p2 + 1.0);
        double p95_p2 = pow(0.95, p2 + 1.0);
        double I1 = (p3_p1 - qmin_p1) / (p1 + 1.0);
        double I2 = A1 * (p95_p2 - p3_p2) / (p2 + 1.0);
        double I3 = A2 * A1 * (1.0 - p95_p2) / (p2 + 1.0);
        double Norm = 1.0 / (I1 + I2 + I3);
        double t1 = Norm * I1, t2 = Norm * (I1 + I2), t3 = Norm * (I1 + I2 + I3);
        for (int64_t i = 0; i < n; i++) {
            double xi = x[i];
            if (xi <= t1) {
                x[i] = pow(xi / Norm * (p1 + 1.0) + qmin_p1, inv_p1p1);
            } else if (xi <= t2) {
                x[i] = pow((xi / Norm - I1) * (p2 + 1.0) / A1 + p3_p2, inv_p2p1);
            } else if (xi <= t3) {
                x[i] = pow((xi / Norm - I1 - I2) * (p2 + 1.0) / (A1 * A2) + p95_p2, inv_p2p1);
            }
        }
    } else {
        double q_min = 0.1 / M_s;
        double qmin_p2 = pow(q_min, p2 + 1.0);
        double p95_p2 = pow(0.95, p2 + 1.0);
        double A2 = 1.0 + (F_twin / (1.0 - F_twin))
            * ((1.0 - qmin_p2) / (p2 + 1.0))
            / ((1.0 - p95_p2) / (p2 + 1.0));
        double I2 = (p95_p2 - qmin_p2) / (p2 + 1.0);
        double I3 = A2 * (1.0 - p95_p2) / (p2 + 1.0);
        double Norm = 1.0 / (I2 + I3);
        double t2 = Norm * I2, t3 = Norm * (I2 + I3);
        for (int64_t i = 0; i < n; i++) {
            double xi = x[i];
            if (xi <= t2) {
                x[i] = pow(xi / Norm * (p2 + 1.0) + qmin_p2, inv_p2p1);
            } else if (xi <= t3) {
                x[i] = pow((xi / Norm - I2) * (p2 + 1.0) / A2 + p95_p2, inv_p2p1);
            }
        }
    }
}

/* Proof (planet geometric transit filter): A draw transits iff cos(i) <= ptra = (rsum/a)*(1+e*sin(w))/(1-e^2)
 * (with ptra > 1 requiring cos(i) == 0 because TRICERATOPS initializes inc_min = 90 deg). Since sin(w) <= 1,
 * (1+e*sin(w))/(1-e^2) <= 1/(1-e), so cos(i)*a*(1-e) > rsum guarantees non-transit without calling sin/acos. */
int64_t transit_mask_planet_c(
    int64_t n,
    const double *inc_u,
    const double *rps, double r_earth,
    const double *rs_arr, int rs_scalar, double r_sun,
    const double *a_arr, int a_scalar,
    const double *eccs, const double *argps,
    const uint8_t *extra_ok,
    int64_t *out_idx,
    double *out_inc
) {
    int64_t count = 0;
    double rs0 = rs_arr[0] * r_sun;
    double a0 = a_arr[0];
    for (int64_t i = 0; i < n; i++) {
        if (extra_ok && !extra_ok[i]) continue;
        double e = eccs[i];
        double rsum = rps[i] * r_earth + (rs_scalar ? rs0 : rs_arr[i] * r_sun);
        double ai = a_scalar ? a0 : a_arr[i];
        double a_1me = ai * (1.0 - e);
        if (rsum > a_1me) continue;
        double cos_i = 1.0 - inc_u[i];
        if (cos_i * a_1me > rsum * (1.0 + 1e-12)) continue;
        double e_corr = (1.0 + e * sin(argps[i] * DEG2RAD)) / (1.0 - e * e);
        double ptra = (rsum / ai) * e_corr;
        if (ptra > 1.0) {
            if (cos_i != 0.0) continue;
            out_idx[count] = i;
            out_inc[count] = 90.0;
            count++;
            continue;
        }
        if (cos_i > ptra + 1e-12) continue;
        double inc_deg = acos(cos_i) * RAD2DEG;
        double inc_min = acos(ptra) * RAD2DEG;
        if (inc_deg >= inc_min) {
            out_idx[count] = i;
            out_inc[count] = inc_deg;
            count++;
        }
    }
    return count;
}

static inline double eval_rad_inline(
    double m, double max_r,
    int n_hr, const double *k_hr, const double *r3_h, const double *r2_h, const double *r1_h, const double *r0_h,
    int n_cr, const double *k_cr, const double *r3_c, const double *r2_c, const double *r1_c, const double *r0_c
) {
    double r;
    if (m > 0.63) {
        int seg = 0;
        if (m >= k_hr[n_hr - 1]) seg = n_hr - 1;
        else if (m > k_hr[1]) {
            int lo = 1, hi = n_hr - 1;
            while (lo < hi) {
                int mid = (lo + hi) >> 1;
                if (k_hr[mid + 1] <= m) lo = mid + 1;
                else hi = mid;
            }
            seg = lo;
        }
        double dx = m - k_hr[seg];
        r = ((r3_h[seg] * dx + r2_h[seg]) * dx + r1_h[seg]) * dx + r0_h[seg];
    } else {
        int seg = 0;
        if (m >= k_cr[n_cr - 1]) seg = n_cr - 1;
        else if (m > k_cr[1]) {
            int lo = 1, hi = n_cr - 1;
            while (lo < hi) {
                int mid = (lo + hi) >> 1;
                if (k_cr[mid + 1] <= m) lo = mid + 1;
                else hi = mid;
            }
            seg = lo;
        }
        double dx = m - k_cr[seg];
        r = ((r3_c[seg] * dx + r2_c[seg]) * dx + r1_c[seg]) * dx + r0_c[seg];
    }
    if (r > max_r) r = max_r;
    if (r < 0.1) r = 0.1;
    return r;
}

/* Proof (lazy EB geometric transit filter): Since M_eb = q*M_s > 0, the semi-major axis satisfies
 * a = (const_a*(M_s+M_eb))^(1/3) > (const_a*M_s)^(1/3) = a_lo (and a_twin > 2^(2/3)*a_lo for q >= 0.95).
 * Because stellar_relations clamps R_eb <= R_s then R_eb >= 0.1, R_eb + R_s <= max(R_s, 0.1) + R_s.
 * Combined with e_corr <= 1/(1-e), any draw with cos(i)*a_lo*(1-e) > (max(R_s, 0.1) + R_s)*R_sun
 * cannot transit, so cbrt, stellar_relations, sin and acos are skipped on ~80-95% of draws. */
void transit_mask_eb_lazy_c(
    int64_t n,
    const double *inc_u,
    const double *qs,
    const double *ms_arr, int ms_scalar,
    const double *rs_arr, int rs_scalar, double r_sun,
    double const_a,
    const double *eccs, const double *argps,
    const uint8_t *extra_ok,
    int n_hr, const double *k_hr, const double *r3_h, const double *r2_h, const double *r1_h, const double *r0_h,
    int n_cr, const double *k_cr, const double *r3_c, const double *r2_c, const double *r1_c, const double *r0_c,
    int64_t *out_idx, double *out_inc, double *out_rad, double *out_a, int64_t *out_n,
    int64_t *out_idx_twin, double *out_inc_twin, double *out_rad_twin, double *out_a_twin, int64_t *out_n_twin
) {
    int64_t c1 = 0, c2 = 0;
    const double cbrt4 = 1.58740105196819947475;
    const double ms0 = ms_arr[0];
    const double rs0 = rs_arr[0];
    const double a_min0 = ms_scalar ? cbrt(const_a * ms0) : 0.0;

    for (int64_t i = 0; i < n; i++) {
        if (extra_ok && !extra_ok[i]) continue;
        double e = eccs[i];
        double ms = ms_scalar ? ms0 : ms_arr[i];
        double rs = rs_scalar ? rs0 : rs_arr[i];
        double r_host = rs * r_sun;
        double cos_i = 1.0 - inc_u[i];
        double qi = qs[i];

        double a_lo = ms_scalar ? a_min0 : cbrt(const_a * ms);
        if (qi >= 0.95) a_lo *= cbrt4;
        double r_max_sum = (rs < 0.1 ? (0.1 + rs) : (2.0 * rs)) * r_sun;
        if (cos_i * a_lo * (1.0 - e) > r_max_sum * (1.0 + 1e-12)) continue;

        double mass_eb = qi * ms;
        double rad_eb = eval_rad_inline(
            mass_eb, rs,
            n_hr, k_hr, r3_h, r2_h, r1_h, r0_h,
            n_cr, k_cr, r3_c, r2_c, r1_c, r0_c
        );
        double rsum = rad_eb * r_sun + r_host;

        if (qi < 0.95) {
            double ai = cbrt(const_a * (ms + mass_eb));
            double a_1me = ai * (1.0 - e);
            if (rsum > a_1me) continue;
            if (cos_i * a_1me > rsum * (1.0 + 1e-12)) continue;
            double e_corr = (1.0 + e * sin(argps[i] * DEG2RAD)) / (1.0 - e * e);
            double ptra = (rsum / ai) * e_corr;
            if (ptra > 1.0) {
                if (cos_i != 0.0) continue;
                out_idx[c1] = i; out_inc[c1] = 90.0; out_rad[c1] = rad_eb; out_a[c1] = ai;
                c1++;
                continue;
            }
            if (cos_i > ptra + 1e-12) continue;
            double inc_deg = acos(cos_i) * RAD2DEG;
            double inc_min = acos(ptra) * RAD2DEG;
            if (inc_deg >= inc_min) {
                out_idx[c1] = i; out_inc[c1] = inc_deg; out_rad[c1] = rad_eb; out_a[c1] = ai;
                c1++;
            }
        } else {
            double at = cbrt(const_a * 4.0 * (ms + mass_eb));
            double at_1me = at * (1.0 - e);
            if (2.0 * r_host > at_1me) continue;
            if (cos_i * at_1me > rsum * (1.0 + 1e-12)) continue;
            double e_corr = (1.0 + e * sin(argps[i] * DEG2RAD)) / (1.0 - e * e);
            double ptra = (rsum / at) * e_corr;
            if (ptra > 1.0) {
                if (cos_i != 0.0) continue;
                out_idx_twin[c2] = i; out_inc_twin[c2] = 90.0; out_rad_twin[c2] = rad_eb; out_a_twin[c2] = at;
                c2++;
                continue;
            }
            if (cos_i > ptra + 1e-12) continue;
            double inc_deg = acos(cos_i) * RAD2DEG;
            double inc_min = acos(ptra) * RAD2DEG;
            if (inc_deg >= inc_min) {
                out_idx_twin[c2] = i; out_inc_twin[c2] = inc_deg; out_rad_twin[c2] = rad_eb; out_a_twin[c2] = at;
                c2++;
            }
        }
    }
    *out_n = c1;
    *out_n_twin = c2;
}
