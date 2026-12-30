/* Portable C99 + optional AVX-512/AVX2 kernels for fpp.py (TRICERATOPS 1.1.0 + PyTransit 2.2.0).
 *
 * Uses AVX-512 (8-wide) or AVX2 (4-wide) when enabled by -march=native, with full portable C99 scalar fallback.
 * Built via fast.built() with -O3 -march=native -ffp-contract=off -fno-tree-slp-vectorize -shared -fPIC.
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#if defined(__AVX512F__) || defined(__AVX2__)
#include <immintrin.h>
#endif

#if defined(__AVX512F__)
static const double PI      = 3.14159265358979323846264338327950288;
#endif
static const double HALF_PI = 1.57079632679489661923132169163975144;
static const double TWO_PI  = 6.28318530717958647692528676655900577;
static const double INV_PI  = 0.318309886183790671537767526745028724;
static const double DEG2RAD = 0.0174532925199432957692369076848861271;
static const double RAD2DEG = 57.2957795130823208767981548141051703;

/* ================================================================ PyTransit orbit & Mandel-Agol */

/* Proof (Kepler solver): E - e*sin(E) = M is strictly increasing for 0 <= e < 1 (derivative 1 - e*cos(E) >= 1 - e > 0),
 * so Halley's method converges monotonically to the unique root; checking |err| <= 1e-13 or |step| <= 1e-14 after taking
 * the step leaves residual ~1e-16 before the 1/dt^4 finite-difference stencil in vajs_from_paiew_t0.
 * Returning (ea, sin(ea), cos(ea)) directly avoids redundant trig calls in vajs_from_paiew_t0. */
static inline double ea_from_ma_sc(double ma, double e, double ea_init, double *out_s, double *out_c) {
    double ea = ea_init;
    for (int k = 0; k < 1000; k++) {
        double s = sin(ea);
        double c = cos(ea);
        double err = ea - e * s - ma;
        double fp = 1.0 - e * c;
        double denom = fp - 0.5 * err * (e * s) / fp;
        double step = (denom > 1e-12) ? (err / denom) : (err / fp);
        ea -= step;
        if (fabs(err) <= 1e-13 || fabs(step) <= 1e-14) {
            /* Update sin/cos to the final step using exact trig if step was non-trivial */
            if (fabs(step) <= 1e-14) {
                *out_s = s - step * c;
                *out_c = c + step * s;
            } else {
                *out_s = sin(ea);
                *out_c = cos(ea);
            }
            return ea;
        }
    }
    *out_s = sin(ea);
    *out_c = cos(ea);
    return ea;
}

#if defined(__AVX512F__)
/* Exact 8-wide AVX-512 sin/cos via 3-part Cody-Waite range reduction + degree-15/16 Taylor (< 2.5e-16 on |x| < 1e4). */
static inline void sincos_avx512(__m512d x, __m512d *out_s, __m512d *out_c) {
    const __m512d inv_hp = _mm512_set1_pd(0.636619772367581343075535053490057448);
    __m512d qd = _mm512_roundscale_pd(_mm512_mul_pd(x, inv_hp), _MM_FROUND_TO_NEAREST_INT | _MM_FROUND_NO_EXC);
    __m512i q64 = _mm512_cvtepi32_epi64(_mm512_cvttpd_epi32(qd));
    __m512d r = _mm512_sub_pd(x, _mm512_mul_pd(qd, _mm512_set1_pd(1.57079632673412561417)));
    r = _mm512_sub_pd(r, _mm512_mul_pd(qd, _mm512_set1_pd(6.07710050650619224932e-11)));
    r = _mm512_sub_pd(r, _mm512_mul_pd(qd, _mm512_set1_pd(2.02226624879595063154e-21)));
    __m512d r2 = _mm512_mul_pd(r, r);

    __m512d sp = _mm512_set1_pd(-1.0 / 1307674368000.0);
    sp = _mm512_add_pd(_mm512_mul_pd(sp, r2), _mm512_set1_pd(1.0 / 6227020800.0));
    sp = _mm512_add_pd(_mm512_mul_pd(sp, r2), _mm512_set1_pd(-1.0 / 39916800.0));
    sp = _mm512_add_pd(_mm512_mul_pd(sp, r2), _mm512_set1_pd(1.0 / 362880.0));
    sp = _mm512_add_pd(_mm512_mul_pd(sp, r2), _mm512_set1_pd(-1.0 / 5040.0));
    sp = _mm512_add_pd(_mm512_mul_pd(sp, r2), _mm512_set1_pd(1.0 / 120.0));
    sp = _mm512_add_pd(_mm512_mul_pd(sp, r2), _mm512_set1_pd(-1.0 / 6.0));
    __m512d sr = _mm512_add_pd(r, _mm512_mul_pd(_mm512_mul_pd(r, r2), sp));

    __m512d cp = _mm512_set1_pd(1.0 / 20922789888000.0);
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(-1.0 / 87178291200.0));
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(1.0 / 479001600.0));
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(-1.0 / 3628800.0));
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(1.0 / 40320.0));
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(-1.0 / 720.0));
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(1.0 / 24.0));
    cp = _mm512_add_pd(_mm512_mul_pd(cp, r2), _mm512_set1_pd(-0.5));
    __m512d cr = _mm512_add_pd(_mm512_set1_pd(1.0), _mm512_mul_pd(r2, cp));

    const __m512i vzero_i = _mm512_setzero_si512();
    const __m512d vzero_d = _mm512_setzero_pd();
    __mmask8 swap_m = _mm512_cmpneq_epi64_mask(_mm512_and_si512(q64, _mm512_set1_epi64(1)), vzero_i);
    __mmask8 sneg_m = _mm512_cmpneq_epi64_mask(_mm512_and_si512(q64, _mm512_set1_epi64(2)), vzero_i);
    __mmask8 cneg_m = _mm512_cmpneq_epi64_mask(_mm512_and_si512(_mm512_add_epi64(q64, _mm512_set1_epi64(1)), _mm512_set1_epi64(2)), vzero_i);
    __m512d s0 = _mm512_mask_blend_pd(swap_m, sr, cr);
    __m512d c0 = _mm512_mask_blend_pd(swap_m, cr, sr);
    *out_s = _mm512_mask_sub_pd(s0, sneg_m, vzero_d, s0);
    *out_c = _mm512_mask_sub_pd(c0, cneg_m, vzero_d, c0);
}
#endif

/* Proof (algebraic Kepler + circular fast path): Exact match to pytransit.orbits.taylor_z.vajs_from_paiew at t0 = 0.
 * Since r*cos(f) = a*(cos(E) - e) and r*sin(f) = a*sqrt(1-e^2)*sin(E), rotating by w gives
 *   x = -a*(cos(w)*(cos(E)-e) - sin(w)*sqrt(1-e^2)*sin(E))
 *   y = -a*cos(i)*(sin(w)*(cos(E)-e) + cos(w)*sqrt(1-e^2)*sin(E))
 * identically without atan2(f). Moreover (sqrt(1-e^2)*cos(w))^2 + (e + sin(w))^2 = (1 + e*sin(w))^2 identically,
 * so sin(e_tr) = sqrt(1-e^2)*cos(w)/(1+e*sin(w)) and cos(e_tr) = (e+sin(w))/(1+e*sin(w)) with zero extra sin/cos calls.
 * For e == 0, w + f(m*dt) = pi/2 + m*dphi exactly, computed from a single sin/cos(dphi) via angle-addition identities. */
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
        const double opesw = 1.0 + e * sw;
        const double inv_opesw = 1.0 / opesw;

        double e_tr = atan2(sqrt1me2 * cw, e + sw);
        double sin_etr = (sqrt1me2 * cw) * inv_opesw;
        double cos_etr = (e + sw) * inv_opesw;
        double ma_off = e_tr - e * sin_etr;

        xs[3] = 0.0;
        ys[3] = -(a * (1.0 - e2) * inv_opesw) * ci;

        int vec_ok = 0;
#if defined(__AVX512F__)
        if (fabs(dphi) < 0.5 && e < 0.999) {
            const __m512d vdm = _mm512_set_pd(0.0, 0.0, 3.0, 2.0, 1.0, -1.0, -2.0, -3.0);
            const __m512d vma = _mm512_add_pd(_mm512_set1_pd(ma_off), _mm512_mul_pd(vdm, _mm512_set1_pd(dphi)));
            const __m512d ve = _mm512_set1_pd(e);
            const __m512d vone = _mm512_set1_pd(1.0);
            const __m512d vhalf = _mm512_set1_pd(0.5);
            const __m512d vabs = _mm512_castsi512_pd(_mm512_set1_epi64(0x7fffffffffffffffLL));
            __m512d vdE = _mm512_mul_pd(vdm, _mm512_set1_pd(dphi / (1.0 - e * cos_etr)));
            __mmask8 small_dE = _mm512_cmp_pd_mask(_mm512_and_pd(vdE, vabs), vhalf, _CMP_LT_OQ);
            __m512d vea = _mm512_mask_blend_pd(small_dE, vma, _mm512_add_pd(_mm512_set1_pd(e_tr), vdE));
            __m512d vs = _mm512_setzero_pd(), vc = vone;
            __mmask8 active = 0x3F;
            for (int it = 0; it < 32; it++) {
                sincos_avx512(vea, &vs, &vc);
                __m512d es = _mm512_mul_pd(ve, vs);
                __m512d err = _mm512_sub_pd(_mm512_sub_pd(vea, es), vma);
                __m512d fp = _mm512_sub_pd(vone, _mm512_mul_pd(ve, vc));
                __m512d denom = _mm512_sub_pd(fp, _mm512_div_pd(_mm512_mul_pd(_mm512_mul_pd(vhalf, err), es), fp));
                __mmask8 good_d = _mm512_cmp_pd_mask(denom, _mm512_set1_pd(1e-12), _CMP_GT_OQ);
                __m512d step = _mm512_div_pd(err, _mm512_mask_blend_pd(good_d, fp, denom));
                vea = _mm512_mask_sub_pd(vea, active, vea, step);
                __mmask8 need_e = _mm512_cmp_pd_mask(_mm512_and_pd(err, vabs), _mm512_set1_pd(1e-13), _CMP_GT_OQ);
                __mmask8 need_s = _mm512_cmp_pd_mask(_mm512_and_pd(step, vabs), _mm512_set1_pd(1e-14), _CMP_GT_OQ);
                active &= (need_e & need_s);
                if (!active) {
                    if (need_s & 0x3F) {
                        sincos_avx512(vea, &vs, &vc);
                    } else {
                        __m512d vs_n = _mm512_sub_pd(vs, _mm512_mul_pd(step, vc));
                        __m512d vc_n = _mm512_add_pd(vc, _mm512_mul_pd(step, vs));
                        vs = vs_n; vc = vc_n;
                    }
                    __m512d vu = _mm512_sub_pd(vc, ve);
                    __m512d vv = _mm512_mul_pd(_mm512_set1_pd(sqrt1me2), vs);
                    __m512d vcw = _mm512_set1_pd(cw), vsw = _mm512_set1_pd(sw);
                    __m512d vx6 = _mm512_mul_pd(_mm512_set1_pd(-a), _mm512_sub_pd(_mm512_mul_pd(vcw, vu), _mm512_mul_pd(vsw, vv)));
                    __m512d vy6 = _mm512_mul_pd(_mm512_set1_pd(-aci), _mm512_add_pd(_mm512_mul_pd(vsw, vu), _mm512_mul_pd(vcw, vv)));
                    double bx[8], by[8];
                    _mm512_storeu_pd(bx, vx6);
                    _mm512_storeu_pd(by, vy6);
                    xs[0] = bx[0]; xs[1] = bx[1]; xs[2] = bx[2]; xs[4] = bx[3]; xs[5] = bx[4]; xs[6] = bx[5];
                    ys[0] = by[0]; ys[1] = by[1]; ys[2] = by[2]; ys[4] = by[3]; ys[5] = by[4]; ys[6] = by[5];
                    vec_ok = 1;
                    break;
                }
            }
        }
#endif
        if (!vec_ok) {
            double ea_prev = e_tr;
            double c_prev = cos_etr;
            double s_cur, c_cur;
            for (int m = 4; m < 7; m++) {
                double ma = ma_off + (double)(m - 3) * dphi;
                double dE = dphi / (1.0 - e * c_prev);
                double init = (fabs(dE) < 0.5) ? (ea_prev + dE) : ma;
                double ea = ea_from_ma_sc(ma, e, init, &s_cur, &c_cur);
                ea_prev = ea;
                c_prev = c_cur;
                double u = c_cur - e;
                double v = sqrt1me2 * s_cur;
                xs[m] = -a * (cw * u - sw * v);
                ys[m] = -aci * (sw * u + cw * v);
            }
            ea_prev = e_tr;
            c_prev = cos_etr;
            for (int m = 2; m >= 0; m--) {
                double ma = ma_off + (double)(m - 3) * dphi;
                double dE = dphi / (1.0 - e * c_prev);
                double init = (fabs(dE) < 0.5) ? (ea_prev - dE) : ma;
                double ea = ea_from_ma_sc(ma, e, init, &s_cur, &c_cur);
                ea_prev = ea;
                c_prev = c_cur;
                double u = c_cur - e;
                double v = sqrt1me2 * s_cur;
                xs[m] = -a * (cw * u - sw * v);
                ys[m] = -aci * (sw * u + cw * v);
            }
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

static inline double z2_taylor_horner_c(
    double t, double y0, double vx, double vy,
    double ax2, double ay2, double jx6, double jy6, double sx24, double sy24
) {
    double px =      t * (vx + t * (ax2 + t * (jx6 + t * sx24)));
    double py = y0 + t * (vy + t * (ay2 + t * (jy6 + t * sy24)));
    return px * px + py * py;
}

static inline double z2_taylor_st_c(
    double t, double y0, double vx, double vy,
    double ax, double ay, double jx, double jy, double sx, double sy
) {
    return z2_taylor_horner_c(t, y0, vx, vy, 0.5 * ax, 0.5 * ay, jx * (1.0 / 6.0), jy * (1.0 / 6.0), sx * (1.0 / 24.0), sy * (1.0 / 24.0));
}

static inline double ellpicb_pre_c(double kc, double p, double d) {
    double e = kc;
    double m0 = 1.0;
    double c = 1.0;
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

static inline void ellk_ellec_m1_c(double m1, double *out_K, double *out_E) {
    double lm1 = log(m1);
    double ek1 = 1.386294361120 + m1 * (0.096663442590 + m1 * (0.035900923830 + m1 * (0.037425637130 + m1 * 0.014511962120)));
    double ek2 = (0.50 + m1 * (0.124985935970 + m1 * (0.068802485760 + m1 * (0.033283553460 + m1 * 0.004417870120)))) * lm1;
    *out_K = ek1 - ek2;

    double ee1 = 1.0 + m1 * (0.443251414630 + m1 * (0.062606012200 + m1 * (0.047573835460 + m1 * 0.017365064510)));
    double ee2 = m1 * (0.249983683100 + m1 * (0.092001800370 + m1 * (0.040696975260 + m1 * 0.005264496390))) * (-lm1);
    *out_E = ee1 + ee2;
}

static inline void ellk_ellec_c(double k, double *out_K, double *out_E) {
    ellk_ellec_m1_c(1.0 - k * k, out_K, out_E);
}

/* Exact transcription of pytransit.models.numba.ma_quadratic_nb.eval_quad_z_s
 * (using exact algebraic identities m1 = 1 - q^2, p = sqrt(n+1) to eliminate 2 sqrts + 1 div per call). */
static inline double eval_quad_z_s_c(double z, double k, double k2, double u0, double u1, double omega) {
    if (isnan(z)) {
        return NAN;
    }
    if (fabs(z - k) < 1e-6) {
        z += 1e-6;
    }
    if (z >= 1.0 + k || copysign(1.0, z) < 0.0) {
        return 1.0;
    } else if (k >= 1.0 && z <= k - 1.0) {
        return 0.0;
    }

    double z2 = z * z;
    double kmz = fabs(k - z);
    double kpz = k + z;
    double x1 = kmz * kmz;
    double x2 = kpz * kpz;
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
            double omx1 = 1.0 - x1;
            double m1 = (1.0 - x2) / omx1;
            double Kk, Ek;
            ellk_ellec_m1_c(m1, &Kk, &Ek);
            double Pk = ellpicb_pre_c(sqrt(m1), kpz / kmz, kmz / kpz);
            ld = 2.0 / 9.0 * INV_PI / sqrt(omx1) * (
                (1.0 - 5.0 * z2 + k2 + x3 * x3) * Kk
                + omx1 * (z2 + 7.0 * k2 - 4.0) * Ek
                - 3.0 * x3 / x1 * Pk
            );
            if (z < k) ld += 2.0 / 3.0;
            if (fabs(k + z - 1.0) < 1e-4) {
                ld = 2.0 / 3.0 * INV_PI * acos(1.0 - 2.0 * k)
                     - 4.0 / 9.0 * INV_PI * sqrt(k * (1.0 - k)) * (3.0 + 2.0 * k - 8.0 * k2);
            }
            ed = k2 * 0.5 * (k2 + 2.0 * z2);
        } else {
            double m1 = (x2 - 1.0) / (4.0 * z * k);
            double Kk, Ek;
            ellk_ellec_m1_c(m1, &Kk, &Ek);
            double Pk = ellpicb_pre_c(sqrt(m1), 1.0 / kmz, kmz);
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

/* ================================================================ SIMD batched Mandel-Agol evaluators
 * Exact to < 1e-14 (all boundary/edge points routed to scalar eval_quad_z_s_c).
 * Uses 8-wide AVX-512 when compiled on AVX-512 CPUs, 4-wide AVX2 on AVX2 CPUs, and portable scalar C99 otherwise. */

#if defined(__AVX512F__)
static inline __m512d log_avx512(__m512d x) {
    __m512i xi = _mm512_castpd_si512(x);
    __m512i exp_i = _mm512_sub_epi64(_mm512_and_si512(_mm512_srli_epi64(xi, 52), _mm512_set1_epi64(0x7ffLL)), _mm512_set1_epi64(1023LL));
    __m512d m = _mm512_castsi512_pd(_mm512_or_si512(_mm512_and_si512(xi, _mm512_set1_epi64(0x000fffffffffffffLL)), _mm512_set1_epi64(0x3ff0000000000000LL)));
    __mmask8 gt = _mm512_cmp_pd_mask(m, _mm512_set1_pd(1.4142135623730951), _CMP_GT_OQ);
    m = _mm512_mask_mul_pd(m, gt, m, _mm512_set1_pd(0.5));
    exp_i = _mm512_mask_add_epi64(exp_i, gt, exp_i, _mm512_set1_epi64(1LL));
    __m512d e = _mm512_cvtepi32_pd(_mm512_cvtepi64_epi32(exp_i));
    __m512d one = _mm512_set1_pd(1.0);
    __m512d s = _mm512_div_pd(_mm512_sub_pd(m, one), _mm512_add_pd(m, one));
    __m512d s2 = _mm512_mul_pd(s, s);
    __m512d p = _mm512_set1_pd(0.13333333333333333);
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(0.15384615384615385));
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(0.18181818181818182));
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(0.22222222222222221));
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(0.28571428571428570));
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(0.4));
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(0.66666666666666663));
    p = _mm512_add_pd(_mm512_mul_pd(p, s2), _mm512_set1_pd(2.0));
    return _mm512_add_pd(_mm512_mul_pd(e, _mm512_set1_pd(0.69314718055994530942)), _mm512_mul_pd(s, p));
}

static inline __m512d asin_poly_avx512(__m512d x2) {
    __m512d p = _mm512_set1_pd(4.253011369004428248960E-3);
    p = _mm512_add_pd(_mm512_mul_pd(p, x2), _mm512_set1_pd(-6.019598008014123785661E-1));
    p = _mm512_add_pd(_mm512_mul_pd(p, x2), _mm512_set1_pd(5.444622390564711410273E0));
    p = _mm512_add_pd(_mm512_mul_pd(p, x2), _mm512_set1_pd(-1.626247967210700244449E1));
    p = _mm512_add_pd(_mm512_mul_pd(p, x2), _mm512_set1_pd(1.956261983317594739197E1));
    p = _mm512_add_pd(_mm512_mul_pd(p, x2), _mm512_set1_pd(-8.198089802484824371615E0));
    __m512d q = _mm512_add_pd(x2, _mm512_set1_pd(-1.474091372988853791896E1));
    q = _mm512_add_pd(_mm512_mul_pd(q, x2), _mm512_set1_pd(7.049610280856842141659E1));
    q = _mm512_add_pd(_mm512_mul_pd(q, x2), _mm512_set1_pd(-1.471791292232726029859E2));
    q = _mm512_add_pd(_mm512_mul_pd(q, x2), _mm512_set1_pd(1.395105614657485689735E2));
    q = _mm512_add_pd(_mm512_mul_pd(q, x2), _mm512_set1_pd(-4.918853881490881290097E1));
    return _mm512_div_pd(_mm512_mul_pd(x2, p), q);
}

static inline __m512d acos_avx512(__m512d x) {
    __m512d vabs = _mm512_castsi512_pd(_mm512_set1_epi64(0x7fffffffffffffffLL));
    __m512d ax = _mm512_and_pd(x, vabs);
    __m512d one = _mm512_set1_pd(1.0);
    __m512d half = _mm512_set1_pd(0.5);
    __mmask8 gt = _mm512_cmp_pd_mask(ax, half, _CMP_GT_OQ);
    __mmask8 neg = _mm512_cmp_pd_mask(x, _mm512_setzero_pd(), _CMP_LT_OQ);
    __m512d z_hi = _mm512_max_pd(_mm512_mul_pd(_mm512_sub_pd(one, ax), half), _mm512_setzero_pd());
    __m512d z_lo = _mm512_mul_pd(x, x);
    __m512d z = _mm512_mask_mov_pd(z_lo, gt, z_hi);
    __m512d r = asin_poly_avx512(z);
    __m512d s_hi = _mm512_sqrt_pd(z_hi);
    __m512d w_hi = _mm512_mul_pd(_mm512_set1_pd(2.0), _mm512_add_pd(s_hi, _mm512_mul_pd(s_hi, r)));
    __m512d res_hi = _mm512_mask_sub_pd(w_hi, neg, _mm512_set1_pd(PI), w_hi);
    __m512d res_lo = _mm512_sub_pd(_mm512_set1_pd(HALF_PI), _mm512_add_pd(x, _mm512_mul_pd(x, r)));
    return _mm512_mask_mov_pd(res_lo, gt, res_hi);
}

static inline __m512d ellpicb_avx512(__m512d kc, __m512d pp, __m512d dd) {
    const __m512d vone = _mm512_set1_pd(1.0);
    const __m512d vtwo = _mm512_set1_pd(2.0);
    const __m512d vtol = _mm512_set1_pd(1e-8);
    const __m512d vabs = _mm512_castsi512_pd(_mm512_set1_epi64(0x7fffffffffffffffLL));
    __m512d ee = kc, m0 = vone, cc = vone;
    __mmask8 active = 0xff;
    for (int nit = 0; nit < 64; nit++) {
        __m512d f = cc;
        __m512d inv_p = _mm512_div_pd(vone, pp);
        cc = _mm512_mask_add_pd(cc, active, _mm512_mul_pd(dd, inv_p), cc);
        __m512d g = _mm512_mul_pd(ee, inv_p);
        dd = _mm512_mask_mul_pd(dd, active, vtwo, _mm512_add_pd(_mm512_mul_pd(f, g), dd));
        pp = _mm512_mask_add_pd(pp, active, g, pp);
        __m512d g0 = m0;
        m0 = _mm512_mask_add_pd(m0, active, kc, g0);
        active = _mm512_mask_cmp_pd_mask(active, _mm512_and_pd(_mm512_sub_pd(g0, kc), vabs), _mm512_mul_pd(vtol, g0), _CMP_GT_OQ);
        if (!active) break;
        kc = _mm512_mask_mul_pd(kc, active, vtwo, _mm512_sqrt_pd(ee));
        ee = _mm512_mask_mul_pd(ee, active, kc, m0);
    }
    return _mm512_div_pd(_mm512_mul_pd(_mm512_set1_pd(HALF_PI), _mm512_add_pd(_mm512_mul_pd(cc, m0), dd)), _mm512_mul_pd(m0, _mm512_add_pd(m0, pp)));
}

static inline void eval_quad_full_batch_c(
    int count, const double *restrict zs, double k, double k2, double u0, double u1, double omega, double *restrict out
) {
    if (count <= 0) return;
    const __m512d vk = _mm512_set1_pd(k), vk2 = _mm512_set1_pd(k2);
    const double inv_omega = 1.0 / omega;
    const __m512d vc_le = _mm512_set1_pd((1.0 - u0 - 2.0 * u1) * k2 * inv_omega);
    const __m512d vc_ld = _mm512_set1_pd((u0 + 2.0 * u1) * inv_omega);
    const __m512d vc_ed = _mm512_set1_pd(u1 * (0.5 * k2) * inv_omega);
    const __m512d vc_29pi = _mm512_set1_pd((2.0 / 9.0) * INV_PI);
    const __m512d vone = _mm512_set1_pd(1.0), vtwo = _mm512_set1_pd(2.0);
    const __m512d vabs = _mm512_castsi512_pd(_mm512_set1_epi64(0x7fffffffffffffffLL));

    for (int i = 0; i < count; i += 8) {
        int rem = count - i;
        __m512d z;
        double pad_in[8];
        if (rem >= 8) {
            z = _mm512_loadu_pd(zs + i);
        } else {
            for (int r = 0; r < rem; r++) pad_in[r] = zs[i + r];
            for (int r = rem; r < 8; r++) pad_in[r] = zs[i];
            z = _mm512_loadu_pd(pad_in);
        }
        __m512d z2 = _mm512_mul_pd(z, z);
        __m512d kmz = _mm512_and_pd(_mm512_sub_pd(vk, z), vabs);
        __m512d kpz = _mm512_add_pd(vk, z);
        __m512d x1 = _mm512_mul_pd(kmz, kmz);
        __m512d x2 = _mm512_mul_pd(kpz, kpz);
        __m512d x3 = _mm512_sub_pd(vk2, z2);
        __m512d omx1 = _mm512_sub_pd(vone, x1);
        __m512d m1 = _mm512_div_pd(_mm512_sub_pd(vone, x2), omx1);
        __m512d lm1 = log_avx512(m1);
        __m512d pk = ellpicb_avx512(_mm512_sqrt_pd(m1), _mm512_div_pd(kpz, kmz), _mm512_div_pd(kmz, kpz));

        __m512d ek1 = _mm512_set1_pd(0.014511962120);
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(0.037425637130));
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(0.035900923830));
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(0.096663442590));
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(1.386294361120));
        __m512d ek2 = _mm512_set1_pd(0.004417870120);
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.033283553460));
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.068802485760));
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.124985935970));
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.50));
        __m512d Kk = _mm512_sub_pd(ek1, _mm512_mul_pd(ek2, lm1));

        __m512d ee1 = _mm512_set1_pd(0.017365064510);
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), _mm512_set1_pd(0.047573835460));
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), _mm512_set1_pd(0.062606012200));
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), _mm512_set1_pd(0.443251414630));
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), vone);
        __m512d ee2 = _mm512_set1_pd(0.005264496390);
        ee2 = _mm512_add_pd(_mm512_mul_pd(ee2, m1), _mm512_set1_pd(0.040696975260));
        ee2 = _mm512_add_pd(_mm512_mul_pd(ee2, m1), _mm512_set1_pd(0.092001800370));
        ee2 = _mm512_add_pd(_mm512_mul_pd(ee2, m1), _mm512_set1_pd(0.249983683100));
        __m512d Ek = _mm512_sub_pd(ee1, _mm512_mul_pd(_mm512_mul_pd(m1, ee2), lm1));

        __m512d t1 = _mm512_mul_pd(_mm512_add_pd(_mm512_add_pd(_mm512_sub_pd(vone, _mm512_mul_pd(_mm512_set1_pd(5.0), z2)), vk2), _mm512_mul_pd(x3, x3)), Kk);
        __m512d t2 = _mm512_mul_pd(_mm512_mul_pd(omx1, _mm512_sub_pd(_mm512_add_pd(z2, _mm512_mul_pd(_mm512_set1_pd(7.0), vk2)), _mm512_set1_pd(4.0))), Ek);
        __m512d t3 = _mm512_mul_pd(_mm512_div_pd(_mm512_mul_pd(_mm512_set1_pd(3.0), x3), x1), pk);
        __m512d ld = _mm512_mul_pd(_mm512_div_pd(vc_29pi, _mm512_sqrt_pd(omx1)), _mm512_sub_pd(_mm512_add_pd(t1, t2), t3));
        __mmask8 zltk = _mm512_cmp_pd_mask(z, vk, _CMP_LT_OQ);
        ld = _mm512_mask_add_pd(ld, zltk, ld, _mm512_set1_pd(2.0 / 3.0));
        __m512d res = _mm512_sub_pd(vone, _mm512_add_pd(_mm512_add_pd(vc_le, _mm512_mul_pd(vc_ld, ld)), _mm512_mul_pd(vc_ed, _mm512_add_pd(vk2, _mm512_mul_pd(vtwo, z2)))));
        if (rem >= 8) {
            _mm512_storeu_pd(out + i, res);
        } else {
            double pad_out[8];
            _mm512_storeu_pd(pad_out, res);
            for (int r = 0; r < rem; r++) out[i + r] = pad_out[r];
        }
    }
}

static inline void eval_quad_part_batch_c(
    int count, const double *restrict zs, double k, double k2, double u0, double u1, double omega, double *restrict out
) {
    if (count <= 0) return;
    const __m512d vk = _mm512_set1_pd(k), vk2 = _mm512_set1_pd(k2);
    const __m512d vinv_2k = _mm512_set1_pd(0.5 / k);
    const double inv_omega = 1.0 / omega;
    const __m512d vc_le = _mm512_set1_pd((1.0 - u0 - 2.0 * u1) * INV_PI * inv_omega);
    const __m512d vc_ld = _mm512_set1_pd((u0 + 2.0 * u1) * inv_omega);
    const __m512d vc_ed = _mm512_set1_pd(u1 * 0.5 * INV_PI * inv_omega);
    const __m512d vc_19pi = _mm512_set1_pd((1.0 / 9.0) * INV_PI);
    const __m512d vone = _mm512_set1_pd(1.0), vtwo = _mm512_set1_pd(2.0), vfour = _mm512_set1_pd(4.0);
    const __m512d vzero = _mm512_setzero_pd();
    const __m512d vabs = _mm512_castsi512_pd(_mm512_set1_epi64(0x7fffffffffffffffLL));

    for (int i = 0; i < count; i += 8) {
        int rem = count - i;
        __m512d z;
        double pad_in[8];
        if (rem >= 8) {
            z = _mm512_loadu_pd(zs + i);
        } else {
            for (int r = 0; r < rem; r++) pad_in[r] = zs[i + r];
            for (int r = rem; r < 8; r++) pad_in[r] = zs[i];
            z = _mm512_loadu_pd(pad_in);
        }
        __m512d z2 = _mm512_mul_pd(z, z);
        __m512d kmz = _mm512_and_pd(_mm512_sub_pd(vk, z), vabs);
        __m512d kpz = _mm512_add_pd(vk, z);
        __m512d x1 = _mm512_mul_pd(kmz, kmz);
        __m512d x2 = _mm512_mul_pd(kpz, kpz);
        __m512d x3 = _mm512_sub_pd(vk2, z2);
        __m512d inv_2z = _mm512_div_pd(_mm512_set1_pd(0.5), z);
        __m512d arg1 = _mm512_min_pd(_mm512_mul_pd(_mm512_add_pd(_mm512_sub_pd(vone, vk2), z2), inv_2z), vone);
        __m512d arg0 = _mm512_min_pd(_mm512_mul_pd(_mm512_sub_pd(_mm512_add_pd(vk2, z2), vone), _mm512_div_pd(vinv_2k, z)), vone);
        __m512d kap1 = acos_avx512(arg1);
        __m512d kap0 = acos_avx512(arg0);
        __m512d sq_disc = _mm512_sqrt_pd(_mm512_max_pd(_mm512_mul_pd(_mm512_sub_pd(vone, x1), _mm512_sub_pd(x2, vone)), vzero));
        __m512d le_pi = _mm512_sub_pd(_mm512_add_pd(_mm512_mul_pd(vk2, kap0), kap1), _mm512_mul_pd(_mm512_set1_pd(0.5), sq_disc));

        __m512d kz = _mm512_mul_pd(vk, z);
        __m512d four_kz = _mm512_mul_pd(vfour, kz);
        __m512d m1 = _mm512_div_pd(_mm512_sub_pd(x2, vone), four_kz);
        __m512d lm1 = log_avx512(m1);
        __m512d pk = ellpicb_avx512(_mm512_sqrt_pd(m1), _mm512_div_pd(vone, kmz), kmz);

        __m512d ek1 = _mm512_set1_pd(0.014511962120);
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(0.037425637130));
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(0.035900923830));
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(0.096663442590));
        ek1 = _mm512_add_pd(_mm512_mul_pd(ek1, m1), _mm512_set1_pd(1.386294361120));
        __m512d ek2 = _mm512_set1_pd(0.004417870120);
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.033283553460));
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.068802485760));
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.124985935970));
        ek2 = _mm512_add_pd(_mm512_mul_pd(ek2, m1), _mm512_set1_pd(0.50));
        __m512d Kk = _mm512_sub_pd(ek1, _mm512_mul_pd(ek2, lm1));

        __m512d ee1 = _mm512_set1_pd(0.017365064510);
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), _mm512_set1_pd(0.047573835460));
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), _mm512_set1_pd(0.062606012200));
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), _mm512_set1_pd(0.443251414630));
        ee1 = _mm512_add_pd(_mm512_mul_pd(ee1, m1), vone);
        __m512d ee2 = _mm512_set1_pd(0.005264496390);
        ee2 = _mm512_add_pd(_mm512_mul_pd(ee2, m1), _mm512_set1_pd(0.040696975260));
        ee2 = _mm512_add_pd(_mm512_mul_pd(ee2, m1), _mm512_set1_pd(0.092001800370));
        ee2 = _mm512_add_pd(_mm512_mul_pd(ee2, m1), _mm512_set1_pd(0.249983683100));
        __m512d Ek = _mm512_sub_pd(ee1, _mm512_mul_pd(_mm512_mul_pd(m1, ee2), lm1));

        __m512d cK = _mm512_sub_pd(_mm512_mul_pd(_mm512_sub_pd(vone, x2), _mm512_sub_pd(_mm512_add_pd(_mm512_mul_pd(vtwo, x2), x1), _mm512_set1_pd(3.0))),
                                   _mm512_mul_pd(_mm512_mul_pd(_mm512_set1_pd(3.0), x3), _mm512_sub_pd(x2, vtwo)));
        __m512d cE = _mm512_mul_pd(four_kz, _mm512_sub_pd(_mm512_add_pd(z2, _mm512_mul_pd(_mm512_set1_pd(7.0), vk2)), vfour));
        __m512d t3 = _mm512_mul_pd(_mm512_div_pd(_mm512_mul_pd(_mm512_set1_pd(3.0), x3), x1), pk);
        __m512d ld = _mm512_mul_pd(_mm512_div_pd(vc_19pi, _mm512_sqrt_pd(kz)), _mm512_sub_pd(_mm512_add_pd(_mm512_mul_pd(cK, Kk), _mm512_mul_pd(cE, Ek)), t3));
        __mmask8 zltk = _mm512_cmp_pd_mask(z, vk, _CMP_LT_OQ);
        ld = _mm512_mask_add_pd(ld, zltk, ld, _mm512_set1_pd(2.0 / 3.0));

        __m512d ed_pi = _mm512_sub_pd(_mm512_add_pd(kap1, _mm512_mul_pd(_mm512_mul_pd(vk2, _mm512_add_pd(vk2, _mm512_mul_pd(vtwo, z2))), kap0)),
                                      _mm512_mul_pd(_mm512_mul_pd(_mm512_add_pd(_mm512_add_pd(vone, _mm512_mul_pd(_mm512_set1_pd(5.0), vk2)), z2), _mm512_set1_pd(0.25)), sq_disc));
        __m512d res = _mm512_sub_pd(vone, _mm512_add_pd(_mm512_add_pd(_mm512_mul_pd(vc_le, le_pi), _mm512_mul_pd(vc_ld, ld)), _mm512_mul_pd(vc_ed, ed_pi)));
        if (rem >= 8) {
            _mm512_storeu_pd(out + i, res);
        } else {
            double pad_out[8];
            _mm512_storeu_pd(pad_out, res);
            for (int r = 0; r < rem; r++) out[i + r] = pad_out[r];
        }
    }
}
#elif defined(__AVX2__)
static inline __m256d log_avx2(__m256d x) {
    __m256i xi = _mm256_castpd_si256(x);
    __m256i exp_i = _mm256_sub_epi64(_mm256_and_si256(_mm256_srli_epi64(xi, 52), _mm256_set1_epi64x(0x7ffLL)), _mm256_set1_epi64x(1023LL));
    __m256d m = _mm256_castsi256_pd(_mm256_or_si256(_mm256_and_si256(xi, _mm256_set1_epi64x(0x000fffffffffffffLL)), _mm256_set1_epi64x(0x3ff0000000000000LL)));
    __m256d gt = _mm256_cmp_pd(m, _mm256_set1_pd(1.4142135623730951), _CMP_GT_OQ);
    m = _mm256_blendv_pd(m, _mm256_mul_pd(m, _mm256_set1_pd(0.5)), gt);
    exp_i = _mm256_sub_epi64(exp_i, _mm256_castpd_si256(gt));
    int64_t eb[4];
    _mm256_storeu_si256((__m256i *)eb, exp_i);
    __m256d e = _mm256_set_pd((double)eb[3], (double)eb[2], (double)eb[1], (double)eb[0]);
    __m256d one = _mm256_set1_pd(1.0);
    __m256d s = _mm256_div_pd(_mm256_sub_pd(m, one), _mm256_add_pd(m, one));
    __m256d s2 = _mm256_mul_pd(s, s);
    __m256d p = _mm256_set1_pd(0.13333333333333333);
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(0.15384615384615385));
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(0.18181818181818182));
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(0.22222222222222221));
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(0.28571428571428570));
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(0.4));
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(0.66666666666666663));
    p = _mm256_add_pd(_mm256_mul_pd(p, s2), _mm256_set1_pd(2.0));
    return _mm256_add_pd(_mm256_mul_pd(e, _mm256_set1_pd(0.69314718055994530942)), _mm256_mul_pd(s, p));
}

static inline __m256d ellpicb_avx2(__m256d kc, __m256d pp, __m256d dd) {
    const __m256d vone = _mm256_set1_pd(1.0), vtwo = _mm256_set1_pd(2.0), vtol = _mm256_set1_pd(1e-8);
    const __m256d vabs = _mm256_castsi256_pd(_mm256_set1_epi64x(0x7fffffffffffffffLL));
    __m256d ee = kc, m0 = vone, cc = vone;
    __m256d active = _mm256_cmp_pd(vone, vone, _CMP_EQ_OQ);
    for (int nit = 0; nit < 64; nit++) {
        __m256d f = cc;
        __m256d inv_p = _mm256_div_pd(vone, pp);
        cc = _mm256_blendv_pd(cc, _mm256_add_pd(_mm256_mul_pd(dd, inv_p), cc), active);
        __m256d g = _mm256_mul_pd(ee, inv_p);
        dd = _mm256_blendv_pd(dd, _mm256_mul_pd(vtwo, _mm256_add_pd(_mm256_mul_pd(f, g), dd)), active);
        pp = _mm256_blendv_pd(pp, _mm256_add_pd(g, pp), active);
        __m256d g0 = m0;
        m0 = _mm256_blendv_pd(m0, _mm256_add_pd(kc, g0), active);
        active = _mm256_and_pd(active, _mm256_cmp_pd(_mm256_and_pd(_mm256_sub_pd(g0, kc), vabs), _mm256_mul_pd(vtol, g0), _CMP_GT_OQ));
        if (!_mm256_movemask_pd(active)) break;
        kc = _mm256_blendv_pd(kc, _mm256_mul_pd(vtwo, _mm256_sqrt_pd(ee)), active);
        ee = _mm256_blendv_pd(ee, _mm256_mul_pd(kc, m0), active);
    }
    return _mm256_div_pd(_mm256_mul_pd(_mm256_set1_pd(HALF_PI), _mm256_add_pd(_mm256_mul_pd(cc, m0), dd)), _mm256_mul_pd(m0, _mm256_add_pd(m0, pp)));
}

static inline void eval_quad_full_batch_c(
    int count, const double *restrict zs, double k, double k2, double u0, double u1, double omega, double *restrict out
) {
    if (count <= 0) return;
    const __m256d vk = _mm256_set1_pd(k), vk2 = _mm256_set1_pd(k2);
    const double inv_omega = 1.0 / omega;
    const __m256d vc_le = _mm256_set1_pd((1.0 - u0 - 2.0 * u1) * k2 * inv_omega);
    const __m256d vc_ld = _mm256_set1_pd((u0 + 2.0 * u1) * inv_omega);
    const __m256d vc_ed = _mm256_set1_pd(u1 * (0.5 * k2) * inv_omega);
    const __m256d vc_29pi = _mm256_set1_pd((2.0 / 9.0) * INV_PI);
    const __m256d vone = _mm256_set1_pd(1.0), vtwo = _mm256_set1_pd(2.0);
    const __m256d vabs = _mm256_castsi256_pd(_mm256_set1_epi64x(0x7fffffffffffffffLL));

    for (int i = 0; i < count; i += 4) {
        int rem = count - i;
        __m256d z;
        double pad_in[4];
        if (rem >= 4) { z = _mm256_loadu_pd(zs + i); }
        else { for (int r = 0; r < rem; r++) pad_in[r] = zs[i + r]; for (int r = rem; r < 4; r++) pad_in[r] = zs[i]; z = _mm256_loadu_pd(pad_in); }
        __m256d z2 = _mm256_mul_pd(z, z);
        __m256d kmz = _mm256_and_pd(_mm256_sub_pd(vk, z), vabs);
        __m256d kpz = _mm256_add_pd(vk, z);
        __m256d x1 = _mm256_mul_pd(kmz, kmz);
        __m256d x2 = _mm256_mul_pd(kpz, kpz);
        __m256d x3 = _mm256_sub_pd(vk2, z2);
        __m256d omx1 = _mm256_sub_pd(vone, x1);
        __m256d m1 = _mm256_div_pd(_mm256_sub_pd(vone, x2), omx1);
        __m256d lm1 = log_avx2(m1);
        __m256d pk = ellpicb_avx2(_mm256_sqrt_pd(m1), _mm256_div_pd(kpz, kmz), _mm256_div_pd(kmz, kpz));
        __m256d ek1 = _mm256_set1_pd(0.014511962120);
        ek1 = _mm256_add_pd(_mm256_mul_pd(ek1, m1), _mm256_set1_pd(0.037425637130));
        ek1 = _mm256_add_pd(_mm256_mul_pd(ek1, m1), _mm256_set1_pd(0.035900923830));
        ek1 = _mm256_add_pd(_mm256_mul_pd(ek1, m1), _mm256_set1_pd(0.096663442590));
        ek1 = _mm256_add_pd(_mm256_mul_pd(ek1, m1), _mm256_set1_pd(1.386294361120));
        __m256d ek2 = _mm256_set1_pd(0.004417870120);
        ek2 = _mm256_add_pd(_mm256_mul_pd(ek2, m1), _mm256_set1_pd(0.033283553460));
        ek2 = _mm256_add_pd(_mm256_mul_pd(ek2, m1), _mm256_set1_pd(0.068802485760));
        ek2 = _mm256_add_pd(_mm256_mul_pd(ek2, m1), _mm256_set1_pd(0.124985935970));
        ek2 = _mm256_add_pd(_mm256_mul_pd(ek2, m1), _mm256_set1_pd(0.50));
        __m256d Kk = _mm256_sub_pd(ek1, _mm256_mul_pd(ek2, lm1));
        __m256d ee1 = _mm256_set1_pd(0.017365064510);
        ee1 = _mm256_add_pd(_mm256_mul_pd(ee1, m1), _mm256_set1_pd(0.047573835460));
        ee1 = _mm256_add_pd(_mm256_mul_pd(ee1, m1), _mm256_set1_pd(0.062606012200));
        ee1 = _mm256_add_pd(_mm256_mul_pd(ee1, m1), _mm256_set1_pd(0.443251414630));
        ee1 = _mm256_add_pd(_mm256_mul_pd(ee1, m1), vone);
        __m256d ee2 = _mm256_set1_pd(0.005264496390);
        ee2 = _mm256_add_pd(_mm256_mul_pd(ee2, m1), _mm256_set1_pd(0.040696975260));
        ee2 = _mm256_add_pd(_mm256_mul_pd(ee2, m1), _mm256_set1_pd(0.092001800370));
        ee2 = _mm256_add_pd(_mm256_mul_pd(ee2, m1), _mm256_set1_pd(0.249983683100));
        __m256d Ek = _mm256_sub_pd(ee1, _mm256_mul_pd(_mm256_mul_pd(m1, ee2), lm1));
        __m256d t1 = _mm256_mul_pd(_mm256_add_pd(_mm256_add_pd(_mm256_sub_pd(vone, _mm256_mul_pd(_mm256_set1_pd(5.0), z2)), vk2), _mm256_mul_pd(x3, x3)), Kk);
        __m256d t2 = _mm256_mul_pd(_mm256_mul_pd(omx1, _mm256_sub_pd(_mm256_add_pd(z2, _mm256_mul_pd(_mm256_set1_pd(7.0), vk2)), _mm256_set1_pd(4.0))), Ek);
        __m256d t3 = _mm256_mul_pd(_mm256_div_pd(_mm256_mul_pd(_mm256_set1_pd(3.0), x3), x1), pk);
        __m256d ld = _mm256_mul_pd(_mm256_div_pd(vc_29pi, _mm256_sqrt_pd(omx1)), _mm256_sub_pd(_mm256_add_pd(t1, t2), t3));
        __m256d zltk = _mm256_cmp_pd(z, vk, _CMP_LT_OQ);
        ld = _mm256_add_pd(ld, _mm256_and_pd(zltk, _mm256_set1_pd(2.0 / 3.0)));
        __m256d res = _mm256_sub_pd(vone, _mm256_add_pd(_mm256_add_pd(vc_le, _mm256_mul_pd(vc_ld, ld)), _mm256_mul_pd(vc_ed, _mm256_add_pd(vk2, _mm256_mul_pd(vtwo, z2)))));
        if (rem >= 4) { _mm256_storeu_pd(out + i, res); }
        else { double pad_out[4]; _mm256_storeu_pd(pad_out, res); for (int r = 0; r < rem; r++) out[i + r] = pad_out[r]; }
    }
}

static inline void eval_quad_part_batch_c(
    int count, const double *restrict zs, double k, double k2, double u0, double u1, double omega, double *restrict out
) {
    for (int i = 0; i < count; i++) out[i] = eval_quad_z_s_c(zs[i], k, k2, u0, u1, omega);
}
#else
static inline void eval_quad_full_batch_c(
    int count, const double *restrict zs, double k, double k2, double u0, double u1, double omega, double *restrict out
) {
    for (int i = 0; i < count; i++) out[i] = eval_quad_z_s_c(zs[i], k, k2, u0, u1, omega);
}
static inline void eval_quad_part_batch_c(
    int count, const double *restrict zs, double k, double k2, double u0, double u1, double omega, double *restrict out
) {
    for (int i = 0; i < count; i++) out[i] = eval_quad_z_s_c(zs[i], k, k2, u0, u1, omega);
}
#endif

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
 * upper-bound assumption. Whenever min_flux_bound returns NAN (has_bound == 0), pre-loop LB pruning
 * is skipped (lb_j = 0), while chunked early exit uses only term_j >= 0 (running_lb = sum_{eval} term_j <= chi2/2). */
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

/* Proof (batched SIMD + proven out-of-transit cadence skip + chunked early exit):
 * 1. Out-of-transit cadence skip: For any cadence j with |tc| <= hww and subsample offsets in [-h, +h] (h = 0.5*exptime),
 *    let tmax >= |tc| + h. On [tc - h, tc + h], |px'(tau)| <= M_vx = |vx| + |ax|*tmax + 0.5*|jx|*tmax^2 + (1/6)*|sx|*tmax^3
 *    and similarly for |py'(tau)| <= M_vy. By the Mean Value Theorem and triangle inequality, for every subsample s,
 *      z(tc + offsets[s]) >= z(tc) - h * hypot(M_vx, M_vy) > z(tc) - pad.
 *    Thus z2(tc) > (1 + k_raw + pad)^2 guarantees z2(tc + offsets[s]) > (1 + k_raw)^2 for ALL s, so any_in == 0 and
 *    term_j = c0[j] identically in 1 z2 check instead of ns checks.
 * 2. Batched SIMD Mandel-Agol: All strictly-interior full-transit and partial-transit subsamples of a cadence chunk are
 *    accumulated into contiguous buffers and evaluated via eval_quad_full_batch_c / eval_quad_part_batch_c (8-wide AVX-512
 *    or 4-wide AVX2); all boundary/edge/special points go to scalar eval_quad_z_s_c.
 * 3. Chunked deepest+wing early exit: When has_bound == 1 and pruning is active (isfinite(thresh)), cadences are evaluated
 *    in chunks (4, 8, 16, ...) checking running_lb > thresh after each chunk. Final exact sum runs in 0..npt-1 order. */
static inline double eval_system_chi2(
    int64_t npt, int64_t ns, double inv_ns, double half_exp,
    const double *time_, const double *tc_ord, double tmax_const,
    const double *flux_ord, const double *c0_ord, const double *dj_ord, double c0_sum, double max_d,
    const int64_t *order, const double *offsets, double *terms, double *cad_sum, uint8_t *cad_in,
    double inv_2sig2,
    double k_raw, double p, double a, double inc, double e, double w,
    double u0, double u1,
    int is_binary, double r1, double r2,
    int has_bound, double dmax, double lb_total,
    double thresh
) {
    if (isnan(k_raw) || isnan(a) || isnan(u0) || isnan(u1)) return INFINITY;
    if (isnan(p) || isnan(inc) || isnan(e) || isnan(w) || isnan(r1) || (is_binary && isnan(r2))) return NAN;

    double y0, vx, vy, ax, ay, jx, jy, sx, sy;
    vajs_from_paiew_t0(p, a, inc, e, w, &y0, &vx, &vy, &ax, &ay, &jx, &jy, &sx, &sy);
    double hww = (2.0 + k_raw) / vx;
    if (hww < 0.125) hww = 0.125;

    double ax2 = 0.5 * ax, ay2 = 0.5 * ay;
    double jx6 = jx * (1.0 / 6.0), jy6 = jy * (1.0 / 6.0);
    double sx24 = sx * (1.0 / 24.0), sy24 = sy * (1.0 / 24.0);

    double k = (fabs(k_raw - 0.5) < 1e-4) ? 0.5 : k_raw;
    double k2 = k * k;
    double omega = 1.0 - u0 / 3.0 - u1 / 6.0;
    double one_plus_k_raw = 1.0 + k_raw;
    double one_plus_k_sq = one_plus_k_raw * one_plus_k_raw;
    double one_plus_k = 1.0 + k;
    double one_minus_k = 1.0 - k;
    double abs_1mk = fabs(one_minus_k);
    double k_minus_1 = k - 1.0;

    double inv_1pr1 = 1.0 / (1.0 + r1);
    double inv_1pr2 = is_binary ? (1.0 / (1.0 + r2)) : 0.0;

    /* Proven out-of-transit cadence skip radius (exact 0 pad when ns == 1 since offsets[0] == 0) */
    double pad = 0.0;
    if (ns > 1) {
        double tmax = tc_ord ? tmax_const : (0.5 * p + half_exp);
        double tmax2 = tmax * tmax;
        double tmax3 = tmax2 * tmax;
        double mvx = fabs(vx) + fabs(ax) * tmax + 0.5 * fabs(jx) * tmax2 + (1.0 / 6.0) * fabs(sx) * tmax3;
        double mvy = fabs(vy) + fabs(ay) * tmax + 0.5 * fabs(jy) * tmax2 + (1.0 / 6.0) * fabs(sy) * tmax3;
        pad = half_exp * hypot(mvx, mvy) * (1.0 + 1e-12);
    }
    double out_r = one_plus_k_raw + pad;
    double out_sq = out_r * out_r;

    double running_lb = has_bound ? lb_total : 0.0;
    /* Proof (unconditional non-negativity early exit when has_bound == 0):
     * Every cadence contributes term_j = (flux_j - ymod_j)^2 / (2*sigma^2) >= 0 (or NaN, which is excluded
     * identically to +inf by isfinite(logw) in _log_mean_exp_masked). Thus with lb_j = 0 when !has_bound,
     * running_lb = sum_{evaluated} term_j <= chi2/2 unconditionally; once running_lb > thresh, true chi2/2 > thresh. */
    int can_prune = isfinite(thresh) && (!has_bound || c0_sum > thresh || dmax > 1.5 * max_d);

    /* Batch buffers (256 entries = 2 KB, L1 resident, flushed automatically if full) */
    double full_z[256], full_val[256];
    int64_t full_cad[256];
    double part_z[256], part_val[256];
    int64_t part_cad[256];
    int n_full = 0, n_part = 0;

#if defined(__AVX512F__)
    double z2c_lane[8], z_lane[8];
    const __m512d vy0 = _mm512_set1_pd(y0), vvx = _mm512_set1_pd(vx), vvy = _mm512_set1_pd(vy);
    const __m512d vax2 = _mm512_set1_pd(ax2), vay2 = _mm512_set1_pd(ay2);
    const __m512d vjx6 = _mm512_set1_pd(jx6), vjy6 = _mm512_set1_pd(jy6);
    const __m512d vsx24 = _mm512_set1_pd(sx24), vsy24 = _mm512_set1_pd(sy24);
    const __m512d vhww = _mm512_set1_pd(hww), vout_sq = _mm512_set1_pd(out_sq);
    const __m512d vone_plus_k_sq = _mm512_set1_pd(one_plus_k_sq);
    const __m512d vabs_mask = _mm512_castsi512_pd(_mm512_set1_epi64(0x7fffffffffffffffLL));
#endif

    int64_t m = 0;
    int64_t chunk_sz = can_prune ? ((ns >= 10) ? 1 : ((ns == 1) ? 8 : 4)) : npt;
    while (m < npt) {
        int64_t m_end = m + chunk_sz;
        if (m_end > npt) m_end = npt;
        memset(cad_in + m, 0, (size_t)(m_end - m));

        int64_t mm_cur = m;
#if defined(__AVX512F__)
        if (tc_ord) {
            for (; mm_cur < m_end; mm_cur += 8) {
                int64_t rem = m_end - mm_cur;
                uint32_t valid_c = (rem >= 8) ? 0xFFu : ((1u << rem) - 1u);
                __m512d vtc8 = _mm512_mask_loadu_pd(_mm512_set1_pd(1e30), (__mmask8)valid_c, tc_ord + mm_cur);
                __mmask8 in_hww = _mm512_cmp_pd_mask(_mm512_and_pd(vtc8, vabs_mask), vhww, _CMP_NGT_UQ);
                uint32_t cand = (uint32_t)in_hww & valid_c;
                if (!cand) continue;
                __m512d px = _mm512_mul_pd(vtc8, _mm512_add_pd(vvx, _mm512_mul_pd(vtc8, _mm512_add_pd(vax2, _mm512_mul_pd(vtc8, _mm512_add_pd(vjx6, _mm512_mul_pd(vtc8, vsx24)))))));
                __m512d py = _mm512_add_pd(vy0, _mm512_mul_pd(vtc8, _mm512_add_pd(vvy, _mm512_mul_pd(vtc8, _mm512_add_pd(vay2, _mm512_mul_pd(vtc8, _mm512_add_pd(vjy6, _mm512_mul_pd(vtc8, vsy24))))))));
                __m512d vz2c = _mm512_add_pd(_mm512_mul_pd(px, px), _mm512_mul_pd(py, py));
                cand &= (uint32_t)_mm512_cmp_pd_mask(vz2c, vout_sq, _CMP_NGT_UQ);
                if (!cand) continue;
                if (ns == 1) _mm512_storeu_pd(z2c_lane, vz2c);
                while (cand) {
                    int cb = __builtin_ctz(cand);
                    cand &= cand - 1u;
                    int64_t mm = mm_cur + cb;
                    double tc = tc_ord[mm];
                    double sum = 0.0;
                    uint8_t any_in = 0;
                    if (ns == 1) {
                        double z2 = z2c_lane[cb];
                        if (z2 > one_plus_k_sq) {
                            sum = 1.0;
                        } else {
                            any_in = 1;
                            double z = sqrt(z2);
                            double z_adj = (fabs(z - k) < 1e-6) ? (z + 1e-6) : z;
                            if (isnan(z_adj)) sum = NAN;
                            else if (z_adj >= one_plus_k || copysign(1.0, z_adj) < 0.0) sum = 1.0;
                            else if (k >= 1.0 && z_adj <= k_minus_1) {}
                            else if (fabs(z_adj - k) < 1e-4 * (z_adj + k)) sum = eval_quad_z_s_c(z, k, k2, u0, u1, omega);
                            else if (k <= 1.0 && z_adj < one_minus_k - 1e-4) {
                                full_z[n_full] = z_adj; full_cad[n_full] = mm; n_full++;
                                if (n_full == 256) {
                                    eval_quad_full_batch_c(n_full, full_z, k, k2, u0, u1, omega, full_val);
                                    for (int b = 0; b < n_full; b++) { if (full_cad[b] == mm) sum += full_val[b]; else cad_sum[full_cad[b]] += full_val[b]; }
                                    n_full = 0;
                                }
                            } else if (z_adj > abs_1mk + 1e-12 && z_adj < one_plus_k - 1e-12 && !(k <= 1.0 && z_adj < one_minus_k)) {
                                part_z[n_part] = z_adj; part_cad[n_part] = mm; n_part++;
                                if (n_part == 256) {
                                    eval_quad_part_batch_c(n_part, part_z, k, k2, u0, u1, omega, part_val);
                                    for (int b = 0; b < n_part; b++) { if (part_cad[b] == mm) sum += part_val[b]; else cad_sum[part_cad[b]] += part_val[b]; }
                                    n_part = 0;
                                }
                            } else sum = eval_quad_z_s_c(z, k, k2, u0, u1, omega);
                        }
                    } else {
                        const __m512d vtc = _mm512_set1_pd(tc);
                        for (int64_t s0 = 0; s0 < ns; s0 += 8) {
                            int64_t srem = ns - s0;
                            int n_lane = (srem >= 8) ? 8 : (int)srem;
                            uint32_t valid_s = (srem >= 8) ? 0xFFu : ((1u << srem) - 1u);
                            __m512d t = _mm512_add_pd(vtc, _mm512_mask_loadu_pd(_mm512_setzero_pd(), (__mmask8)valid_s, offsets + s0));
                            __m512d spx = _mm512_mul_pd(t, _mm512_add_pd(vvx, _mm512_mul_pd(t, _mm512_add_pd(vax2, _mm512_mul_pd(t, _mm512_add_pd(vjx6, _mm512_mul_pd(t, vsx24)))))));
                            __m512d spy = _mm512_add_pd(vy0, _mm512_mul_pd(t, _mm512_add_pd(vvy, _mm512_mul_pd(t, _mm512_add_pd(vay2, _mm512_mul_pd(t, _mm512_add_pd(vjy6, _mm512_mul_pd(t, vsy24))))))));
                            __m512d vz2 = _mm512_add_pd(_mm512_mul_pd(spx, spx), _mm512_mul_pd(spy, spy));
                            uint32_t in_m = (uint32_t)_mm512_cmp_pd_mask(vz2, vone_plus_k_sq, _CMP_NGT_UQ) & valid_s;
                            if (!in_m) {
                                sum += (double)n_lane;
                                continue;
                            }
                            any_in = 1;
                            sum += (double)(n_lane - __builtin_popcount(in_m));
                            __m512d vz = _mm512_sqrt_pd(_mm512_maskz_mov_pd((__mmask8)in_m, vz2));
                            _mm512_storeu_pd(z_lane, vz);
                            while (in_m) {
                                int sb = __builtin_ctz(in_m);
                                in_m &= in_m - 1u;
                                double z = z_lane[sb];
                                double z_adj = (fabs(z - k) < 1e-6) ? (z + 1e-6) : z;
                                if (isnan(z_adj)) {
                                    sum += NAN;
                                } else if (z_adj >= one_plus_k || copysign(1.0, z_adj) < 0.0) {
                                    sum += 1.0;
                                } else if (k >= 1.0 && z_adj <= k_minus_1) {
                                } else if (fabs(z_adj - k) < 1e-4 * (z_adj + k)) {
                                    sum += eval_quad_z_s_c(z, k, k2, u0, u1, omega);
                                } else if (k <= 1.0 && z_adj < one_minus_k - 1e-4) {
                                    full_z[n_full] = z_adj; full_cad[n_full] = mm; n_full++;
                                    if (n_full == 256) {
                                        eval_quad_full_batch_c(n_full, full_z, k, k2, u0, u1, omega, full_val);
                                        for (int b = 0; b < n_full; b++) { if (full_cad[b] == mm) sum += full_val[b]; else cad_sum[full_cad[b]] += full_val[b]; }
                                        n_full = 0;
                                    }
                                } else if (z_adj > abs_1mk + 1e-12 && z_adj < one_plus_k - 1e-12 && !(k <= 1.0 && z_adj < one_minus_k)) {
                                    part_z[n_part] = z_adj; part_cad[n_part] = mm; n_part++;
                                    if (n_part == 256) {
                                        eval_quad_part_batch_c(n_part, part_z, k, k2, u0, u1, omega, part_val);
                                        for (int b = 0; b < n_part; b++) { if (part_cad[b] == mm) sum += part_val[b]; else cad_sum[part_cad[b]] += part_val[b]; }
                                        n_part = 0;
                                    }
                                } else {
                                    sum += eval_quad_z_s_c(z, k, k2, u0, u1, omega);
                                }
                            }
                        }
                    }
                    cad_in[mm] = any_in;
                    cad_sum[mm] = sum;
                }
            }
        }
#endif
        for (int64_t mm = mm_cur; mm < m_end; mm++) {
            double tc;
            if (tc_ord) {
                tc = tc_ord[mm];
            } else {
                double tj = time_[order[mm]];
                if (fabs(tj) < 0.5 * p) tc = tj;
                else {
                    double epoch = floor((tj + 0.5 * p) / p);
                    tc = tj - epoch * p;
                }
            }
            if (fabs(tc) > hww) continue;
            double z2_c = z2_taylor_horner_c(tc, y0, vx, vy, ax2, ay2, jx6, jy6, sx24, sy24);
            if (z2_c > out_sq) continue;
            double sum = 0.0;
            uint8_t any_in = 0;
            for (int64_t s = 0; s < ns; s++) {
                double z2 = (ns == 1) ? z2_c : z2_taylor_horner_c(tc + offsets[s], y0, vx, vy, ax2, ay2, jx6, jy6, sx24, sy24);
                if (z2 > one_plus_k_sq) {
                    sum += 1.0;
                } else {
                    any_in = 1;
                    double z = sqrt(z2);
                    double z_adj = (fabs(z - k) < 1e-6) ? (z + 1e-6) : z;
                    if (isnan(z_adj)) {
                        sum += NAN;
                    } else if (z_adj >= one_plus_k || copysign(1.0, z_adj) < 0.0) {
                        sum += 1.0;
                    } else if (k >= 1.0 && z_adj <= k_minus_1) {
                        /* occluded flux = 0.0 */
                    } else if (fabs(z_adj - k) < 1e-4 * (z_adj + k)) {
                        sum += eval_quad_z_s_c(z, k, k2, u0, u1, omega);
                    } else if (k <= 1.0 && z_adj < one_minus_k - 1e-4) {
                        full_z[n_full] = z_adj;
                        full_cad[n_full] = mm;
                        n_full++;
                        if (n_full == 256) {
                            eval_quad_full_batch_c(n_full, full_z, k, k2, u0, u1, omega, full_val);
                            for (int b = 0; b < n_full; b++) {
                                if (full_cad[b] == mm) sum += full_val[b];
                                else cad_sum[full_cad[b]] += full_val[b];
                            }
                            n_full = 0;
                        }
                    } else if (z_adj > abs_1mk + 1e-12 && z_adj < one_plus_k - 1e-12 && !(k <= 1.0 && z_adj < one_minus_k)) {
                        part_z[n_part] = z_adj;
                        part_cad[n_part] = mm;
                        n_part++;
                        if (n_part == 256) {
                            eval_quad_part_batch_c(n_part, part_z, k, k2, u0, u1, omega, part_val);
                            for (int b = 0; b < n_part; b++) {
                                if (part_cad[b] == mm) sum += part_val[b];
                                else cad_sum[part_cad[b]] += part_val[b];
                            }
                            n_part = 0;
                        }
                    } else {
                        sum += eval_quad_z_s_c(z, k, k2, u0, u1, omega);
                    }
                }
            }
            cad_in[mm] = any_in;
            cad_sum[mm] = sum;
        }
        /* Flush SIMD batches for this chunk */
        if (n_full > 0) {
            eval_quad_full_batch_c(n_full, full_z, k, k2, u0, u1, omega, full_val);
            for (int b = 0; b < n_full; b++) cad_sum[full_cad[b]] += full_val[b];
            n_full = 0;
        }
        if (n_part > 0) {
            eval_quad_part_batch_c(n_part, part_z, k, k2, u0, u1, omega, part_val);
            for (int b = 0; b < n_part; b++) cad_sum[part_cad[b]] += part_val[b];
            n_part = 0;
        }
        /* Finalize terms for cadences in this chunk and check early exit */
        for (int64_t mm = m; mm < m_end; mm++) {
            double term;
            if (!cad_in[mm]) {
                term = c0_ord[mm];
            } else {
                double mod = cad_sum[mm] * inv_ns;
                double ymod = is_binary ? (((mod + r1) * inv_1pr1 + r2) * inv_1pr2) : ((mod + r1) * inv_1pr1);
                double diff = flux_ord[mm] - ymod;
                term = inv_2sig2 * diff * diff;
            }
            terms[order[mm]] = term;
            if (can_prune) {
                double lb_j = 0.0;
                if (has_bound) {
                    double dj = dj_ord[mm];
                    if (dj > dmax) lb_j = inv_2sig2 * (dj - dmax) * (dj - dmax);
                }
                running_lb += (term - lb_j);
                if (running_lb > thresh) {
                    return INFINITY;
                }
            }
        }
        m = m_end;
        if (can_prune) chunk_sz = (chunk_sz < 16) ? (chunk_sz * 2) : 32;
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

    double offsets_stack[72];
    double c0_stack[256], d_pos_stack[256], terms_stack[256], cad_sum_stack[256];
    double tc_ord_stack[264], flux_ord_stack[256], c0_ord_stack[256], dj_ord_stack[256];
    int64_t order_stack[256], deep_stack[256];
    uint8_t cad_in_stack[256];

    int64_t ns = nsamples;
    int64_t ns_pad = ns + 7;
    int64_t npt_pad = npt + 7;
    double *offsets = (ns_pad <= 72) ? offsets_stack : (double *)malloc((size_t)ns_pad * sizeof(double));
    double *c0 = (npt <= 256) ? c0_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *d_pos = (npt <= 256) ? d_pos_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *terms = (npt <= 256) ? terms_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *cad_sum = (npt <= 256) ? cad_sum_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *tc_ord_buf = (npt_pad <= 264) ? tc_ord_stack : (double *)malloc((size_t)npt_pad * sizeof(double));
    double *flux_ord = (npt <= 256) ? flux_ord_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *c0_ord = (npt <= 256) ? c0_ord_stack : (double *)malloc((size_t)npt * sizeof(double));
    double *dj_ord = (npt <= 256) ? dj_ord_stack : (double *)malloc((size_t)npt * sizeof(double));
    int64_t *order = (npt <= 256) ? order_stack : (int64_t *)malloc((size_t)npt * sizeof(int64_t));
    int64_t *deep_ord = (npt <= 256) ? deep_stack : (int64_t *)malloc((size_t)npt * sizeof(int64_t));
    uint8_t *cad_in = (npt <= 256) ? cad_in_stack : (uint8_t *)malloc((size_t)npt * sizeof(uint8_t));

    for (int64_t s = 0; s < ns; s++) {
        offsets[s] = exptime * (((double)(s + 1) - 0.5) / (double)ns - 0.5);
    }
    for (int64_t s = ns; s < ns_pad; s++) offsets[s] = offsets[0];
    double inv_ns = 1.0 / (double)ns;
    double half_exp = 0.5 * fabs(exptime);
    double inv_2sig2 = 0.5 / (sigma * sigma);

    int64_t n_pos = 0;
    double max_d = 0.0;
    double c0_sum = 0.0;

    for (int64_t j = 0; j < npt; j++) {
        double dj = 1.0 - flux[j];
        c0[j] = inv_2sig2 * dj * dj;
        c0_sum += c0[j];
        deep_ord[j] = j;
        if (dj > 0.0) {
            d_pos[n_pos++] = dj;
            if (dj > max_d) max_d = dj;
        }
    }

    for (int64_t i = 1; i < npt; i++) {
        int64_t key = deep_ord[i];
        double kv = c0[key];
        int64_t j = i - 1;
        while (j >= 0 && c0[deep_ord[j]] < kv) {
            deep_ord[j + 1] = deep_ord[j];
            j--;
        }
        deep_ord[j + 1] = key;
    }
    /* Interleave deepest in-transit points with out-of-transit/wing points so both too-shallow and too-wide draws exit early */
    {
        int64_t lo = 0, hi = npt - 1, out_i = 0;
        while (lo <= hi) {
            for (int r = 0; r < 2 && lo <= hi; r++) order[out_i++] = deep_ord[lo++];
            if (lo <= hi) order[out_i++] = deep_ord[hi--];
        }
    }
    for (int64_t mm = 0; mm < npt; mm++) {
        int64_t j = order[mm];
        flux_ord[mm] = flux[j];
        c0_ord[mm] = c0[j];
        dj_ord[mm] = 1.0 - flux[j];
    }

    /* Check if period is constant across all draws (true for all standard TRICERATOPS scenarios) */
    int p_is_const = 1;
    double p0 = p_arr[0];
    for (int64_t i = 1; i < n; i++) {
        if (p_arr[i] != p0) { p_is_const = 0; break; }
    }
    double tmax_const = 0.0;
    if (p_is_const && isfinite(p0) && p0 > 0.0) {
        for (int64_t mm = 0; mm < npt; mm++) {
            double tj = time_[order[mm]];
            double tc = (fabs(tj) < 0.5 * p0) ? tj : (tj - floor((tj + 0.5 * p0) / p0) * p0);
            tc_ord_buf[mm] = tc;
            double at = fabs(tc) + half_exp;
            if (at > tmax_const) tmax_const = at;
        }
        for (int64_t mm = npt; mm < npt_pad; mm++) tc_ord_buf[mm] = 1e30;
    } else {
        p_is_const = 0;
    }
    const double *tc_ord = p_is_const ? tc_ord_buf : NULL;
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
                npt, ns, inv_ns, half_exp, time_, tc_ord, tmax_const,
                flux_ord, c0_ord, dj_ord, c0_sum, max_d, order, offsets, terms, cad_sum, cad_in, inv_2sig2,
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
            npt, ns, inv_ns, half_exp, time_, tc_ord, tmax_const,
            flux_ord, c0_ord, dj_ord, c0_sum, max_d, order, offsets, terms, cad_sum, cad_in, inv_2sig2,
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
    if (cad_sum != cad_sum_stack) free(cad_sum);
    if (tc_ord_buf != tc_ord_stack) free(tc_ord_buf);
    if (flux_ord != flux_ord_stack) free(flux_ord);
    if (c0_ord != c0_ord_stack) free(c0_ord);
    if (dj_ord != dj_ord_stack) free(dj_ord);
    if (order != order_stack) free(order);
    if (deep_ord != deep_stack) free(deep_ord);
    if (cad_in != cad_in_stack) free(cad_in);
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

/* ================================================================ Exact MT19937-stream C prior samplers */

/* Exact transcription of NumPy 1.26.4 legacy MT19937 (mt19937_next32, legacy_double, legacy_gauss,
 * legacy_standard_gamma, legacy_beta) with hoisted constants and zero indirect function-pointer overhead.
 * Preserves the exact RandomState tuple (keys[624], pos, has_gauss, cached_gaussian) bit-for-bit. */
typedef struct {
    uint32_t *key;
    int pos;
    int has_gauss;
    double gauss;
} mt_state_t;

static inline void mt_twist(uint32_t *mt) {
    int kk;
    uint32_t y;
    for (kk = 0; kk < 624 - 397; kk++) {
        y = (mt[kk] & 0x80000000U) | (mt[kk + 1] & 0x7fffffffU);
        mt[kk] = mt[kk + 397] ^ (y >> 1) ^ ((uint32_t)(-(int32_t)(y & 1U)) & 0x9908b0dfU);
    }
    for (; kk < 623; kk++) {
        y = (mt[kk] & 0x80000000U) | (mt[kk + 1] & 0x7fffffffU);
        mt[kk] = mt[kk + (397 - 624)] ^ (y >> 1) ^ ((uint32_t)(-(int32_t)(y & 1U)) & 0x9908b0dfU);
    }
    y = (mt[623] & 0x80000000U) | (mt[0] & 0x7fffffffU);
    mt[623] = mt[396] ^ (y >> 1) ^ ((uint32_t)(-(int32_t)(y & 1U)) & 0x9908b0dfU);
}

static inline uint32_t mt_next32(mt_state_t *st) {
    if (st->pos >= 624) {
        mt_twist(st->key);
        st->pos = 0;
    }
    uint32_t y = st->key[st->pos++];
    y ^= (y >> 11);
    y ^= (y << 7) & 0x9d2c5680U;
    y ^= (y << 15) & 0xefc60000U;
    y ^= (y >> 18);
    return y;
}

static inline double mt_double(mt_state_t *st) {
    int32_t a = (int32_t)(mt_next32(st) >> 5);
    int32_t b = (int32_t)(mt_next32(st) >> 6);
    return (a * 67108864.0 + b) / 9007199254740992.0;
}

static inline double mt_gauss(mt_state_t *st) {
    if (st->has_gauss) {
        double tmp = st->gauss;
        st->has_gauss = 0;
        st->gauss = 0.0;
        return tmp;
    }
    double x1, x2, r2;
    do {
        x1 = 2.0 * mt_double(st) - 1.0;
        x2 = 2.0 * mt_double(st) - 1.0;
        r2 = x1 * x1 + x2 * x2;
    } while (r2 >= 1.0 || r2 == 0.0);
    double f = sqrt(-2.0 * log(r2) / r2);
    st->has_gauss = 1;
    st->gauss = f * x1;
    return f * x2;
}

static inline double pow20(double v) {
    double v2 = v * v;
    double v4 = v2 * v2;
    double v8 = v4 * v4;
    double v16 = v8 * v8;
    return v16 * v4;
}

/* Advance MT19937 state by n_doubles rk_double() calls (2*n_doubles uint32 words) without allocating or converting. */
void mt_skip_doubles_c(uint32_t *key, int32_t *pos_io, int64_t n_doubles) {
    int64_t rem = 2 * n_doubles;
    int pos = *pos_io;
    while (rem > 0) {
        int avail = 624 - pos;
        if (rem <= avail) {
            pos += (int)rem;
            rem = 0;
        } else {
            rem -= avail;
            mt_twist(key);
            pos = 0;
        }
    }
    *pos_io = pos;
}

/* Generate n scaled MT19937 uniforms (scale == 1.0 -> rand(n); scale == 360.0 -> rand(n)*360.0). */
void mt_rand_scale_c(uint32_t *key, int32_t *pos_io, int64_t n, double scale, double *out) {
    mt_state_t st = {key, *pos_io, 0, 0.0};
    if (scale == 1.0) {
        for (int64_t i = 0; i < n; i++) out[i] = mt_double(&st);
    } else {
        for (int64_t i = 0; i < n; i++) out[i] = mt_double(&st) * scale;
    }
    *pos_io = st.pos;
}

/* Exact bit-for-bit NumPy legacy_beta(a, b) for 0 < a <= 1 < b (TRICERATOPS planet ecc: a=0.867, b=3.030). */
void mt_beta_ecc_c(
    uint32_t *key, int32_t *pos_io, int32_t *hg_io, double *g_io,
    int64_t n, double a, double b, double *out
) {
    mt_state_t st = {key, *pos_io, *hg_io, *g_io};
    const double oma = 1.0 - a;
    const double inv_a = 1.0 / a;
    const double gb_b = b - 1.0 / 3.0;
    const double gb_c = 1.0 / sqrt(9.0 * gb_b);

    for (int64_t i = 0; i < n; i++) {
        double Ga;
        for (;;) {
            double U = mt_double(&st);
            double V = -log(1.0 - mt_double(&st));
            if (U <= oma) {
                double X = pow(U, inv_a);
                if (X <= V) { Ga = X; break; }
            } else {
                double Y = -log((1.0 - U) / a);
                double X = pow(oma + a * Y, inv_a);
                if (X <= (V + Y)) { Ga = X; break; }
            }
        }
        double Gb;
        for (;;) {
            double X, V;
            do {
                X = mt_gauss(&st);
                V = 1.0 + gb_c * X;
            } while (V <= 0.0);
            V = V * V * V;
            double U = mt_double(&st);
            double X2 = X * X;
            if (U < 1.0 - 0.0331 * X2 * X2) { Gb = gb_b * V; break; }
            if (log(U) < 0.5 * X2 + gb_b * (1.0 - V + log(V))) { Gb = gb_b * V; break; }
        }
        out[i] = Ga / (Ga + Gb);
    }
    *pos_io = st.pos;
    *hg_io = st.has_gauss;
    *g_io = st.gauss;
}

/* Exact SciPy powerlaw.rvs(alpha, size=n) = U^(1/alpha); uses exact u^5 multiplication for alpha == 0.2. */
void mt_powerlaw_c(uint32_t *key, int32_t *pos_io, int64_t n, double alpha, double *out) {
    mt_state_t st = {key, *pos_io, 0, 0.0};
    const double inv_alpha = 1.0 / alpha;
    if (fabs(inv_alpha - 5.0) < 1e-12) {
        for (int64_t i = 0; i < n; i++) {
            double u = mt_double(&st);
            double u2 = u * u;
            out[i] = u2 * u2 * u;
        }
    } else {
        for (int64_t i = 0; i < n; i++) {
            out[i] = pow(mt_double(&st), inv_alpha);
        }
    }
    *pos_io = st.pos;
}

/* Fused MT19937 + sample_rp_c (uses 1/cbrt for p2=-4 and 1/sqrt(cbrt) for p5=-7). */
void mt_sample_rp_c(
    uint32_t *key, int32_t *pos_io, int64_t n, double *out,
    const double *ms, int ms_scalar, int flatpriors
) {
    mt_state_t st = {key, *pos_io, 0, 0.0};
    if (flatpriors) {
        for (int64_t i = 0; i < n; i++) out[i] = mt_double(&st) * 19.5 + 0.5;
        *pos_io = st.pos;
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
    const double inv_N1 = 1.0 / Norm1, inv_N2 = 1.0 / Norm2;
    const double c12 = (p2 + 1.0) / A1, c13 = (p3 + 1.0) / (A1 * A2);
    const double c22 = (p5 + 1.0) / A3, c23 = (p6 + 1.0) / (A3 * A4);
    const double m0 = ms[0];

    for (int64_t i = 0; i < n; i++) {
        double xi = mt_double(&st);
        double mi = ms_scalar ? m0 : ms[i];
        if (mi > 0.45) {
            if (xi <= t11) {
                out[i] = xi * inv_N1 + R_min;
            } else if (xi <= t12) {
                out[i] = 1.0 / cbrt((xi * inv_N1 - I1) * c12 + rb1_p2);
            } else if (xi <= t13) {
                double u = (xi * inv_N1 - I1 - I2) * c13 + rb2_p3;
                out[i] = u * u;
            } else {
                out[i] = xi;
            }
        } else {
            if (xi <= t21) {
                out[i] = xi * inv_N2 + R_min;
            } else if (xi <= t22) {
                out[i] = 1.0 / sqrt(cbrt((xi * inv_N2 - I4) * c22 + rb1_p5));
            } else if (xi <= t23) {
                double u = (xi * inv_N2 - I4 - I5) * c23 + rb2_p6;
                out[i] = u * u;
            } else {
                out[i] = xi;
            }
        }
    }
    *pos_io = st.pos;
}

/* Fused MT19937 + sample_q_c (uses base*base for inv_p2p1==2 and pow20 for inv_p2p1==20). */
void mt_sample_q_c(
    uint32_t *key, int32_t *pos_io, int64_t n, double *out,
    double M_s, double p2, double F_twin
) {
    mt_state_t st = {key, *pos_io, 0, 0.0};
    if (M_s <= 0.1) {
        mt_skip_doubles_c(key, pos_io, n);
        for (int64_t i = 0; i < n; i++) out[i] = 1.0;
        return;
    }
    const double p1 = 0.3;
    const double inv_p1p1 = 1.0 / (p1 + 1.0);
    const double inv_p2p1 = 1.0 / (p2 + 1.0);
    const int is_sq = (fabs(inv_p2p1 - 2.0) < 1e-12);
    const int is_p20 = (fabs(inv_p2p1 - 20.0) < 1e-12);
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
        double inv_N = 1.0 / Norm;
        double c1 = (p1 + 1.0), c2 = (p2 + 1.0) / A1, c3 = (p2 + 1.0) / (A1 * A2);
        for (int64_t i = 0; i < n; i++) {
            double xi = mt_double(&st);
            if (xi <= t1) {
                out[i] = pow(xi * inv_N * c1 + qmin_p1, inv_p1p1);
            } else if (xi <= t2) {
                double base = (xi * inv_N - I1) * c2 + p3_p2;
                out[i] = is_sq ? (base * base) : is_p20 ? pow20(base) : pow(base, inv_p2p1);
            } else if (xi <= t3) {
                double base = (xi * inv_N - I1 - I2) * c3 + p95_p2;
                out[i] = is_sq ? (base * base) : is_p20 ? pow20(base) : pow(base, inv_p2p1);
            } else {
                out[i] = xi;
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
        double inv_N = 1.0 / Norm;
        double c3 = (p2 + 1.0) / A2;
        for (int64_t i = 0; i < n; i++) {
            double xi = mt_double(&st);
            if (xi <= t2) {
                double base = xi * inv_N * (p2 + 1.0) + qmin_p2;
                out[i] = is_sq ? (base * base) : is_p20 ? pow20(base) : pow(base, inv_p2p1);
            } else if (xi <= t3) {
                double base = (xi * inv_N - I2) * c3 + p95_p2;
                out[i] = is_sq ? (base * base) : is_p20 ? pow20(base) : pow(base, inv_p2p1);
            } else {
                out[i] = xi;
            }
        }
    }
    *pos_io = st.pos;
}
