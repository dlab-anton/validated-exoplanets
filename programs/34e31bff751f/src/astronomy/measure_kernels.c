/* Portable C99 kernels for measure.py and where.py.
   Built on demand via fast.built() with -O3 -march=native -ffp-contract=off -fno-tree-slp-vectorize.
   No SIMD intrinsics: runs on every x86-64 / ARM processor. AUTOLAB_PLAIN=1 falls back to NumPy. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

typedef int64_t I;

/* Exact 16-ring quadrature constants from measure.py:
   _ANGLE = (np.arange(16) + 0.5) / 16 * pi - pi / 2
   _SIN = sin(_ANGLE), _COS = cos(_ANGLE) * pi / 16 */
static const double ring_sin[16] = {
    -9.95184726672196818e-01, -9.56940335732208935e-01, -8.81921264348354939e-01, -7.73010453362736993e-01,
    -6.34393284163645488e-01, -4.71396736825997753e-01, -2.90284677254462276e-01, -9.80171403295607147e-02,
     9.80171403295607147e-02,  2.90284677254462276e-01,  4.71396736825997753e-01,  6.34393284163645377e-01,
     7.73010453362736993e-01,  8.81921264348354939e-01,  9.56940335732208935e-01,  9.95184726672196818e-01
};
static const double ring_cos[16] = {
     1.92456204990767467e-02,  5.69972630945189337e-02,  9.25585328336722413e-02,  1.24562830063450675e-01,
     1.51780247589530626e-01,  1.73164835320088362e-01,  1.87894795541253601e-01,  1.95404064142383760e-01,
     1.95404064142383760e-01,  1.87894795541253601e-01,  1.73164835320088362e-01,  1.51780247589530626e-01,
     1.24562830063450675e-01,  9.25585328336722413e-02,  5.69972630945189337e-02,  1.92456204990767467e-02
};

static inline double lasts_one(double P, double k, double b, double a) {
    double den = a * a - b * b;
    if (den < 1e-9) den = 1e-9;
    double arg = ((1.0 + k) * (1.0 + k) - b * b) / den;
    if (arg < 0.0) arg = 0.0;
    else if (arg > 1.0) arg = 1.0;
    return (P / M_PI) * asin(sqrt(arg));
}

/* Build cumulative trapezoid table sums[0..steps] for a single orbit (P, k, b, a, u1, u2).
   Outer-s vectorized portable C99: evaluates the exact 16-ring quadrature with exact sin/cos angles
   and a division-free degree-11 Chebyshev polynomial for (asin(x)-x)/(x*x^2) on z in [0, 0.25]
   (max acos error < 9e-16 across [-1, 1]), so GCC auto-vectorizes across s on any architecture
   without intrinsics and without angle-recurrence drift at extreme grazing orbits. */
void dip_curve_c(double P, double k, double b, double a, double u1, double u2, I steps,
                 double *half_out, double *sums_out) {
    double half = lasts_one(P, k, b, a) * 0.5;
    if (half < 1e-6) half = 1e-6;
    *half_out = half;
    double inv_denom = 1.0 / (M_PI * (1.0 - u1 / 3.0 - u2 / 6.0));
    I n = steps + 1;
    double sbuf[5 * 264];
    double *buf = (n <= 264) ? sbuf : (double *)malloc((size_t)(5 * n) * sizeof(double));
    double *z_arr = buf;
    double *low_arr = z_arr + n;
    double *half_arr = low_arr + n;
    double *mid_arr = half_arr + n;
    double *acc_arr = mid_arr + n;

    for (I s = 0; s < n; s++) {
        double g = (half * (double)s) / (double)steps;
        double turn = (2.0 * M_PI * g) / P;
        double st = a * sin(turn), ct = b * cos(turn);
        double z = sqrt(st * st + ct * ct);
        if (z < 1e-9) z = 1e-9;
        z_arr[s] = z;
        double lo = fabs(z - k);
        double hi = z + k;
        if (hi > 1.0) hi = 1.0;
        low_arr[s] = lo;
        half_arr[s] = (hi > lo) ? (hi - lo) * 0.5 : 0.0;
        mid_arr[s] = (lo + hi) * 0.5;
        acc_arr[s] = 0.0;
    }

    const double c0  = 1.76804601993998028e-01;
    const double c1  = 1.09729676077927833e-02;
    const double c2  = 9.14564855120849653e-04;
    const double c3  = 8.77802113553741506e-05;
    const double c4  = 9.15197308381842746e-06;
    const double c5  = 1.00747234847103455e-06;
    const double c6  = 1.15247303151927853e-07;
    const double c7  = 1.35653667101654861e-08;
    const double c8  = 1.63096255948293659e-09;
    const double c9  = 1.99714836037285632e-10;
    const double c10 = 2.60602692211404734e-11;
    const double c11 = 3.28393523271271797e-12;
    double k2 = k * k;
    for (int j = 0; j < 16; j++) {
        double sj = ring_sin[j], cj = ring_cos[j];
        for (I s = 0; s < n; s++) {
            double z = z_arr[s];
            double h = half_arr[s];
            double r = mid_arr[s] + h * sj;
            double arg = (r * r + (z * z - k2)) / (2.0 * r * z);
            arg = (arg < -1.0) ? -1.0 : ((arg > 1.0) ? 1.0 : arg);
            double ax = fabs(arg);
            int large = (ax > 0.5);
            double zz = large ? (0.5 * (1.0 - ax)) : (arg * arg);
            double w = 8.0 * zz - 1.0;
            double rr = c11;
            rr = rr * w + c10;
            rr = rr * w + c9;
            rr = rr * w + c8;
            rr = rr * w + c7;
            rr = rr * w + c6;
            rr = rr * w + c5;
            rr = rr * w + c4;
            rr = rr * w + c3;
            rr = rr * w + c2;
            rr = rr * w + c1;
            rr = rr * w + c0;
            double sq = sqrt(large ? zz : 0.0);
            double res_l = 2.0 * (sq + sq * zz * rr);
            double ac = large ? ((arg < 0.0) ? (M_PI - res_l) : res_l)
                              : ((M_PI * 0.5) - (arg + arg * zz * rr));
            double one_r2 = 1.0 - r * r;
            double dark = 1.0 - sqrt(one_r2 > 0.0 ? one_r2 : 0.0);
            double light = 1.0 - u1 * dark - u2 * dark * dark;
            acc_arr[s] += (2.0 * r * ac) * light * cj;
        }
    }

    double prev = 0.0, cum = 0.0;
    sums_out[0] = 0.0;
    for (I s = 0; s < n; s++) {
        double whole = 0.0;
        if (z_arr[s] < k) {
            double lo = low_arr[s];
            double one_l2 = 1.0 - lo * lo;
            double q = 1.0 - sqrt(one_l2 > 0.0 ? one_l2 : 0.0);
            double q2 = q * q;
            whole = 2.0 * M_PI * (q - (1.0 + u1) * q2 * 0.5 + (u1 - u2) * (q2 * q) / 3.0 + u2 * (q2 * q2) * 0.25);
        }
        double cur = (acc_arr[s] * half_arr[s] + whole) * inv_denom;
        if (s > 0) {
            cum += (cur + prev) * 0.5;
            sums_out[s] = cum;
        }
        prev = cur;
    }
    if (buf != sbuf) free(buf);
}

static inline double upto_c(double q, const double *sums, double inv_step, double s_max) {
    if (!(q == q)) return NAN;
    double aq = fabs(q);
    double s = aq * inv_step;
    if (!(s >= 0.0)) return NAN;
    if (s > s_max) s = s_max;
    I idx = (I)s;
    double low = sums[idx];
    double val = low + (s - (double)idx) * (sums[idx + 1] - low);
    return copysign(val, q);
}

/* Evaluate scalar-orbit dip() (or shape() when scale_div == middle) over x[0..n-1].
   If exposure_arr != NULL, uses exposure_arr[i % exp_len]; else scalar exp_val. */
void dip_scalar_c(const double *x, I n, const double *exposure_arr, I exp_len, double exp_val,
                  double half, const double *sums, I steps, double scale_div, double *out) {
    double inv_step = (double)steps / half;
    double s_max = (double)steps - 1e-9;
    double factor = (half / (double)steps) / scale_div;
    if (exposure_arr == NULL) {
        double h_exp = exp_val * 0.5;
        double mult = factor / exp_val;
        double cutoff = half + h_exp + 1e-12;
        for (I i = 0; i < n; i++) {
            double xi = x[i];
            if (!(xi == xi)) {
                out[i] = NAN;
            } else if (fabs(xi) > cutoff) {
                out[i] = 0.0;
            } else {
                out[i] = (upto_c(xi + h_exp, sums, inv_step, s_max) -
                          upto_c(xi - h_exp, sums, inv_step, s_max)) * mult;
            }
        }
    } else {
        for (I i = 0; i < n; i++) {
            double xi = x[i];
            double ei = exposure_arr[i % exp_len];
            double h_exp = ei * 0.5;
            if (!(xi == xi) || !(ei == ei)) {
                out[i] = NAN;
            } else if (fabs(xi) > half + h_exp + 1e-12) {
                out[i] = 0.0;
            } else {
                out[i] = (upto_c(xi + h_exp, sums, inv_step, s_max) -
                          upto_c(xi - h_exp, sums, inv_step, s_max)) * (factor / ei);
            }
        }
    }
}

/* Joint.__call__ likelihood quadratic form for W walkers in one pass, zero (W, N) matrix allocation.
   q_mat is row-major (N, nq). first has length nseg+1 (segment boundaries, first[nseg] == N).
   When nloose == 0: standard single-telescope mode.
   When nloose > 0: multi-telescope mode; main_mask[nseg] and loose_masks[nloose * nseg] are uint8. */
void joint_eval_c(I W, I N, I nseg, I nq,
                  const double *x, const double *n_arr, const double *e,
                  const double *y, const double *w_arr, const double *q_mat,
                  const I *first, const double *sign,
                  const double *shift, const double *stretch,
                  const double *P_arr, const double *k_arr, const double *b_arr,
                  const double *a_arr, const double *u1_arr, const double *u2_arr,
                  I steps, I nloose, const uint8_t *main_mask, const uint8_t *loose_masks,
                  double *c_out) {
    (void)N;
    double sums_stack[257];
    double *sums = (steps <= 256) ? sums_stack : (double *)malloc((size_t)(steps + 1) * sizeof(double));
    double mq_stack[16];
    double *seg_mq = (nq <= 16) ? mq_stack : (double *)malloc((size_t)nq * sizeof(double));
    double la_stack[16], lb_stack[16];
    double *la = (nloose <= 16) ? la_stack : (double *)malloc((size_t)nloose * sizeof(double));
    double *lb = (nloose <= 16) ? lb_stack : (double *)malloc((size_t)nloose * sizeof(double));
    double s_max = (double)steps - 1e-9;

    for (I w = 0; w < W; w++) {
        double half = 0.0;
        dip_curve_c(P_arr[w], k_arr[w], b_arr[w], a_arr[w], u1_arr[w], u2_arr[w], steps, &half, sums);
        double inv_step = (double)steps / half;
        double step_scale = half / (double)steps;
        double sh = shift[w];
        double st = stretch[w];

        if (nloose == 0) {
            double total_my = 0.0;
            double total_mmw = 0.0;
            double total_proj = 0.0;
            for (I seg = 0; seg < nseg; seg++) {
                I i0 = first[seg];
                I i1 = first[seg + 1];
                double seg_my = 0.0;
                double seg_mmw = 0.0;
                for (I j = 0; j < nq; j++) seg_mq[j] = 0.0;
                for (I i = i0; i < i1; i++) {
                    double xi = x[i] - sh - n_arr[i] * st;
                    double ei = e[i];
                    double h_exp = ei * 0.5;
                    if (fabs(xi) > half + h_exp + 1e-12) continue;
                    double m = (upto_c(xi + h_exp, sums, inv_step, s_max) -
                                upto_c(xi - h_exp, sums, inv_step, s_max)) * (step_scale / ei);
                    seg_my += m * y[i];
                    seg_mmw += (m * m) * w_arr[i];
                    const double *qi = q_mat + i * nq;
                    for (I j = 0; j < nq; j++) seg_mq[j] += m * qi[j];
                }
                total_my += seg_my;
                total_mmw += seg_mmw;
                double sgn = sign[seg];
                for (I j = 0; j < nq - 1; j++) total_proj += seg_mq[j] * seg_mq[j];
                if (nq > 0) total_proj += (seg_mq[nq - 1] * seg_mq[nq - 1]) * sgn;
            }
            c_out[w] = 2.0 * total_my + total_mmw - total_proj;
        } else {
            double c_val = 0.0;
            for (I t = 0; t < nloose; t++) { la[t] = 0.0; lb[t] = 0.0; }
            for (I seg = 0; seg < nseg; seg++) {
                I i0 = first[seg];
                I i1 = first[seg + 1];
                double seg_my = 0.0;
                double seg_mmw = 0.0;
                for (I j = 0; j < nq; j++) seg_mq[j] = 0.0;
                for (I i = i0; i < i1; i++) {
                    double xi = x[i] - sh - n_arr[i] * st;
                    double ei = e[i];
                    double h_exp = ei * 0.5;
                    if (fabs(xi) > half + h_exp + 1e-12) continue;
                    double m = (upto_c(xi + h_exp, sums, inv_step, s_max) -
                                upto_c(xi - h_exp, sums, inv_step, s_max)) * (step_scale / ei);
                    seg_my += m * y[i];
                    seg_mmw += (m * m) * w_arr[i];
                    const double *qi = q_mat + i * nq;
                    for (I j = 0; j < nq; j++) seg_mq[j] += m * qi[j];
                }
                double proj = 0.0;
                double sgn = sign[seg];
                for (I j = 0; j < nq - 1; j++) proj += seg_mq[j] * seg_mq[j];
                if (nq > 0) proj += (seg_mq[nq - 1] * seg_mq[nq - 1]) * sgn;
                double seg_sq = seg_mmw - proj;
                if (main_mask[seg]) {
                    c_val += 2.0 * seg_my + seg_sq;
                }
                for (I t = 0; t < nloose; t++) {
                    if (loose_masks[t * nseg + seg]) {
                        la[t] += seg_my;
                        lb[t] += seg_sq;
                    }
                }
            }
            for (I t = 0; t < nloose; t++) {
                if (la[t] < 0.0 && lb[t] > 0.0) {
                    c_val -= (la[t] * la[t]) / lb[t];
                }
            }
            c_out[w] = c_val;
        }
    }

    if (sums != sums_stack) free(sums);
    if (seg_mq != mq_stack) free(seg_mq);
    if (la != la_stack) free(la);
    if (lb != lb_stack) free(lb);
}

/* ================================================================ Pixel PSF, where.Place.grid, measure.surface */

static inline double bilinear_shift_at(const double *arr, I H, I W, double sr, double sc) {
    if (sr < 0.0 || sr > (double)(H - 1) || sc < 0.0 || sc > (double)(W - 1)) return 0.0;
    I r0 = (I)floor(sr);
    I c0 = (I)floor(sc);
    double fr = sr - (double)r0;
    double fc = sc - (double)c0;
    I r1 = (r0 + 1 < H) ? r0 + 1 : r0;
    I c1 = (c0 + 1 < W) ? c0 + 1 : c0;
    double v00 = arr[r0 * W + c0];
    double v01 = arr[r0 * W + c1];
    double v10 = arr[r1 * W + c0];
    double v11 = arr[r1 * W + c1];
    return (1.0 - fr) * ((1.0 - fc) * v00 + fc * v01) + fr * ((1.0 - fc) * v10 + fc * v11);
}

static inline void erf_diff_1d(I n, double center, double sigma, double *out) {
    double scale = 1.0 / (sqrt(2.0) * sigma);
    double prev = erf((-0.5 - center) * scale);
    for (I i = 0; i < n; i++) {
        double next = erf(((double)i + 0.5 - center) * scale);
        out[i] = 0.5 * (next - prev);
        prev = next;
    }
}

/* Evaluate Image.point(x, y) into p_out[H * W]. */
static void point_eval_one(I H, I W, double px, double py,
                           double cx, double cy, double foot, double wings,
                           double in_foot, double in_wings,
                           double im_x, double im_y,
                           const double *seen, const double *rest, double wing,
                           double *dx0, double *dy0, double *dx1, double *dy1,
                           double *dx2, double *dy2, double *p_out) {
    erf_diff_1d(W, px, cx, dx0);
    erf_diff_1d(H, py, cy, dy0);
    erf_diff_1d(W, px, foot, dx1);
    erf_diff_1d(H, py, foot, dy1);
    erf_diff_1d(W, px, wings, dx2);
    erf_diff_1d(H, py, wings, dy2);
    double w0 = 1.0 - in_foot - in_wings;
    double sh_r = py - im_y;
    double sh_c = px - im_x;
    for (I r = 0; r < H; r++) {
        double sr = (double)r - sh_r;
        double y0 = dy0[r], y1 = dy1[r], y2 = dy2[r];
        double dpy = (double)r - py;
        double dpy2 = dpy * dpy;
        double *row = p_out + r * W;
        for (I c = 0; c < W; c++) {
            double sc = (double)c - sh_c;
            double sp = w0 * (y0 * dx0[c]) + in_foot * (y1 * dx1[c]) + in_wings * (y2 * dx2[c]);
            double rst = bilinear_shift_at(rest, H, W, sr, sc);
            double knw = bilinear_shift_at(seen, H, W, sr, sc);
            double val = sp + rst;
            double fl = 0.0;
            if (knw < 0.5) {
                double dpx = (double)c - px;
                double rr = sqrt(dpx * dpx + dpy2);
                if (rr < 1.0) rr = 1.0;
                if (rr > 1.8) fl = wing / (rr * rr * rr);
            }
            row[c] = (val > fl) ? val : fl;
        }
    }
}

void point_eval_c(I H, I W, double px, double py,
                  double cx, double cy, double foot, double wings,
                  double in_foot, double in_wings,
                  double im_x, double im_y,
                  const double *seen, const double *rest, double wing,
                  double *p_out) {
    double sbuf[6 * 64];
    double *buf = (H <= 64 && W <= 64) ? sbuf : (double *)malloc((size_t)(3 * (H + W)) * sizeof(double));
    double *dx0 = buf, *dx1 = dx0 + W, *dx2 = dx1 + W;
    double *dy0 = dx2 + W, *dy1 = dy0 + H, *dy2 = dy1 + H;
    point_eval_one(H, W, px, py, cx, cy, foot, wings, in_foot, in_wings,
                   im_x, im_y, seen, rest, wing, dx0, dy0, dx1, dy1, dx2, dy2, p_out);
    if (buf != sbuf) free(buf);
}

/* where.Place grid evaluation: matches np.add((im.x, im.y), im.per_arcsec@(r, d)) addition order
   and max(p[inside].sum(), least) verbatim. */
void where_grid_c(I H, I W, I n_axis, const double *axis,
                  double im_x, double im_y,
                  double pa00, double pa01, double pa10, double pa11,
                  double cx, double cy, double foot, double wings,
                  double in_foot, double in_wings,
                  const double *seen, const double *rest, double wing,
                  const uint8_t *inside, const uint8_t *ok_mask, I n_ok,
                  const double *Wmat, const double *Wd,
                  double dWd, double loses, double s2, double least,
                  double *grid_out) {
    I npix = H * W;
    double sbuf[6 * 64];
    double *buf = (H <= 64 && W <= 64) ? sbuf : (double *)malloc((size_t)(3 * (H + W)) * sizeof(double));
    double *dx0 = buf, *dx1 = dx0 + W, *dx2 = dx1 + W;
    double *dy0 = dx2 + W, *dy1 = dy0 + H, *dy2 = dy1 + H;
    double p_stack[4096], pok_stack[4096];
    double *p = (npix <= 4096) ? p_stack : (double *)malloc((size_t)npix * sizeof(double));
    double *pok = (n_ok <= 4096) ? pok_stack : (double *)malloc((size_t)n_ok * sizeof(double));
    I in_idx_stack[4096], ok_idx_stack[4096];
    I *in_idx = (npix <= 4096) ? in_idx_stack : (I *)malloc((size_t)npix * sizeof(I));
    I *ok_idx = (npix <= 4096) ? ok_idx_stack : (I *)malloc((size_t)npix * sizeof(I));
    I n_in = 0, ok_cnt = 0;
    for (I i = 0; i < npix; i++) {
        if (inside[i]) in_idx[n_in++] = i;
        if (ok_mask[i]) ok_idx[ok_cnt++] = i;
    }
    double inv_s2 = 1.0 / s2;

    for (I di = 0; di < n_axis; di++) {
        double d = axis[di];
        for (I ri = 0; ri < n_axis; ri++) {
            double r = axis[ri];
            double px = im_x + (pa00 * r + pa01 * d);
            double py = im_y + (pa10 * r + pa11 * d);
            point_eval_one(H, W, px, py, cx, cy, foot, wings, in_foot, in_wings,
                           im_x, im_y, seen, rest, wing, dx0, dy0, dx1, dy1, dx2, dy2, p);
            double a = 0.0;
            for (I u = 0; u < n_in; u++) a += p[in_idx[u]];
            if (a < least) a = least;
            double scale = loses / a;
            double dm = 0.0;
            for (I u = 0; u < n_ok; u++) {
                double mv = scale * p[ok_idx[u]];
                pok[u] = mv;
                dm += mv * Wd[u];
            }
            double mm = 0.0;
            for (I u = 0; u < n_ok; u++) {
                double mu = pok[u];
                if (mu == 0.0) continue;
                const double *row = Wmat + u * n_ok;
                double acc = 0.0;
                for (I v = 0; v < n_ok; v++) acc += row[v] * pok[v];
                mm += mu * acc;
            }
            double num = dm + inv_s2;
            grid_out[di * n_axis + ri] = -0.5 * (dWd + inv_s2 - (num * num) / (mm + inv_s2)) - 0.5 * log1p(s2 * mm);
        }
    }

    if (buf != sbuf) free(buf);
    if (p != p_stack) free(p);
    if (pok != pok_stack) free(pok);
    if (in_idx != in_idx_stack) free(in_idx);
    if (ok_idx != ok_idx_stack) free(ok_idx);
}

/* measure.surface grid accumulation for one image; matches np.add((im.x, im.y), im.per_arcsec@(r, d)). */
void surface_grid_c(I H, I W, I n_dec, const double *dec, I n_ra, const double *ra,
                    double im_x, double im_y,
                    double pa00, double pa01, double pa10, double pa11,
                    double cx, double cy, double foot, double wings,
                    double in_foot, double in_wings,
                    const double *seen, const double *rest, double wing,
                    double star_flux, const double *w_arr, const double *seen_w_arr,
                    double *a_io, double *b_io) {
    I npix = H * W;
    double sbuf[6 * 64];
    double *buf = (H <= 64 && W <= 64) ? sbuf : (double *)malloc((size_t)(3 * (H + W)) * sizeof(double));
    double *dx0 = buf, *dx1 = dx0 + W, *dx2 = dx1 + W;
    double *dy0 = dx2 + W, *dy1 = dy0 + H, *dy2 = dy1 + H;
    double p_stack[4096];
    double *p = (npix <= 4096) ? p_stack : (double *)malloc((size_t)npix * sizeof(double));

    for (I i = 0; i < n_dec; i++) {
        double d = dec[i];
        for (I j = 0; j < n_ra; j++) {
            double r = ra[j];
            double px = im_x + (pa00 * r + pa01 * d);
            double py = im_y + (pa10 * r + pa11 * d);
            point_eval_one(H, W, px, py, cx, cy, foot, wings, in_foot, in_wings,
                           im_x, im_y, seen, rest, wing, dx0, dy0, dx1, dy1, dx2, dy2, p);
            double sa = 0.0, sb = 0.0;
            for (I idx = 0; idx < npix; idx++) {
                double m = star_flux * p[idx];
                sa += m * seen_w_arr[idx];
                sb += (m * m) * w_arr[idx];
            }
            a_io[i * n_ra + j] += sa;
            b_io[i * n_ra + j] += sb;
        }
    }

    if (buf != sbuf) free(buf);
    if (p != p_stack) free(p);
}

/* ================================================================ Eclipse search: boxes_c & null_strongest_c */

static inline I search_left(const double *a, I n, double v) {
    I lo = 0, hi = n;
    while (lo < hi) {
        I mid = lo + ((hi - lo) >> 1);
        if (a[mid] < v) lo = mid + 1;
        else hi = mid;
    }
    return lo;
}

static inline I search_right(const double *a, I n, double v) {
    I lo = 0, hi = n;
    while (lo < hi) {
        I mid = lo + ((hi - lo) >> 1);
        if (a[mid] <= v) lo = mid + 1;
        else hi = mid;
    }
    return lo;
}

static inline double share_c(const double *t, I n, double lo, double hi, double cad) {
    if (n <= 0 || hi <= lo) return 0.0;
    I cnt = search_left(t, n, hi) - search_right(t, n, lo);
    return (cnt > 0 ? (double)cnt : 0.0) * cad / (hi - lo);
}

/* Guaranteed-terminating 3-way quickselect for median (handles duplicates cleanly). */
static double select_kth(double *a, I n, I k) {
    I lo = 0, hi = n - 1;
    while (lo < hi) {
        I mid = lo + ((hi - lo) >> 1);
        double pivot = a[mid];
        I lt = lo, i = lo, gt = hi;
        while (i <= gt) {
            if (a[i] < pivot) {
                double tmp = a[lt]; a[lt] = a[i]; a[i] = tmp;
                lt++; i++;
            } else if (a[i] > pivot) {
                double tmp = a[i]; a[i] = a[gt]; a[gt] = tmp;
                gt--;
            } else {
                i++;
            }
        }
        if (k < lt) hi = lt - 1;
        else if (k > gt) lo = gt + 1;
        else return pivot;
    }
    return a[lo];
}

static double median_c(double *a, I n) {
    if (n <= 0) return NAN;
    I mid = n >> 1;
    double hi = select_kth(a, n, mid);
    if (n & 1) return hi;
    double lo = a[0];
    for (I i = 1; i < mid; i++) if (a[i] > lo) lo = a[i];
    return 0.5 * (lo + hi);
}

/* measure.boxes() for one sector across M centres and L box lengths. */
void boxes_c(const double *t, const double *y, I N,
             double cad, double days, double wide_days, I order,
             const double *centres, const double *away_arr, I M,
             const double *lengths, I L,
             double *v_out, double *w_out) {
    for (I idx = 0; idx < L * M; idx++) {
        v_out[idx] = NAN;
        w_out[idx] = NAN;
    }
    if (N <= 0 || M <= 0 || L <= 0) return;

    double min_len = lengths[0];
    for (I j = 1; j < L; j++) if (lengths[j] < min_len) min_len = lengths[j];
    double min_half = min_len * days * 0.5;
    I p = order + 1;

    I cap = 512;
    double *work = (double *)malloc((size_t)(cap * (p + 3)) * sizeof(double));

    for (I i = 0; i < M; i++) {
        double c = centres[i];
        double away = away_arr[i];
        if (away < min_half) continue;
        I a = search_left(t, N, c - wide_days);
        I b = search_left(t, N, c + wide_days);
        I m = b - a;
        if (m < order + 6) continue;

        if (m > cap) {
            cap = m * 2;
            free(work);
            work = (double *)malloc((size_t)(cap * (p + 3)) * sizeof(double));
        }
        double *x = work;
        double *z = x + m;
        double *tmp = z + m;
        double *Q = tmp + m; /* p columns of length m, column-major */

        int q_built = 0;
        for (I j = 0; j < L; j++) {
            double half = lengths[j] * days * 0.5;
            if (away < half || 2.0 * half < cad) continue;
            if (share_c(t, N, c - half, c + half, cad) < 0.7) continue;
            double s_lo = share_c(t, N, c - half - days, c - half, cad);
            double s_hi = share_c(t, N, c + half, c + half + days, cad);
            if ((s_lo < s_hi ? s_lo : s_hi) < 0.3) continue;

            if (!q_built) {
                double inv_wide = 1.0 / wide_days;
                for (I k = 0; k < m; k++) {
                    x[k] = t[a + k] - c;
                    tmp[k] = y[a + k];
                }
                double med = median_c(tmp, m);
                double inv_med = 1.0 / med;
                for (I k = 0; k < m; k++) z[k] = y[a + k] * inv_med;

                /* Build monomial columns u^0, u^1, ..., u^order and orthonormalize via 2-pass MGS */
                for (I k = 0; k < m; k++) Q[k] = 1.0;
                for (I r = 1; r < p; r++) {
                    const double *prev = Q + (r - 1) * m;
                    double *cur = Q + r * m;
                    for (I k = 0; k < m; k++) cur[k] = prev[k] * (x[k] * inv_wide);
                }
                for (I r = 0; r < p; r++) {
                    double *qr = Q + r * m;
                    for (int pass = 0; pass < 2; pass++) {
                        for (I prev_c = 0; prev_c < r; prev_c++) {
                            const double *qc = Q + prev_c * m;
                            double dot = 0.0;
                            for (I k = 0; k < m; k++) dot += qc[k] * qr[k];
                            for (I k = 0; k < m; k++) qr[k] -= dot * qc[k];
                        }
                    }
                    double nrm2 = 0.0;
                    for (I k = 0; k < m; k++) nrm2 += qr[k] * qr[k];
                    double inv_nrm = (nrm2 > 0.0) ? (1.0 / sqrt(nrm2)) : 0.0;
                    for (I k = 0; k < m; k++) qr[k] *= inv_nrm;
                }
                q_built = 1;
            }

            /* Box shape m_vec and amplitude(z, m_vec, Q) */
            double h_cad = cad * 0.5;
            double inv_cad = 1.0 / cad;
            double dots[16];
            for (I r = 0; r < p; r++) dots[r] = 0.0;
            for (I k = 0; k < m; k++) {
                double lo = x[k] - h_cad;
                double hi = x[k] + h_cad;
                if (lo < -half) lo = -half;
                if (hi > half) hi = half;
                double mv = (hi - lo) * inv_cad;
                if (mv < 0.0) mv = 0.0;
                else if (mv > 1.0) mv = 1.0;
                tmp[k] = mv;
                if (mv != 0.0) {
                    for (I r = 0; r < p; r++) dots[r] += Q[r * m + k] * mv;
                }
            }
            double ww = 0.0, fy = 0.0;
            for (I k = 0; k < m; k++) {
                double fv = tmp[k];
                for (I r = 0; r < p; r++) fv -= dots[r] * Q[r * m + k];
                ww += fv * fv;
                fy += fv * z[k];
            }
            v_out[j * M + i] = -fy / ww;
            w_out[j * M + i] = ww;
        }
    }

    free(work);
}

/* Search.strongest() / null() across count shift trials, exact addition order matching np.bincount.
   When mask != NULL (n_boxes * bins uint8), only (j, b) with mask[j * bins + b] != 0 are searched. */
void null_strongest_c(I n_boxes, I total_M, I bins, I n_pieces,
                      const I *seg_start, const I *seg_len, const I *at,
                      const double *vw, const double *w, const uint8_t *mask,
                      I count, const I *shifts,
                      double *best_snr, I *best_j, I *best_i, double *best_w) {
    double *n_bin = (double *)malloc((size_t)bins * sizeof(double));
    double *d_bin = (double *)malloc((size_t)bins * sizeof(double));

    for (I tr = 0; tr < count; tr++) {
        const I *sh = shifts ? (shifts + tr * n_pieces) : NULL;
        double bsnr = -INFINITY;
        I bj = 0, bi = 0;
        double bw = 1.0;

        for (I j = 0; j < n_boxes; j++) {
            const uint8_t *mask_j = mask ? (mask + j * bins) : NULL;
            memset(n_bin, 0, (size_t)bins * sizeof(double));
            memset(d_bin, 0, (size_t)bins * sizeof(double));
            const double *vw_j = vw + j * total_M;
            const double *w_j = w + j * total_M;

            for (I seg = 0; seg < n_pieces; seg++) {
                I s0 = seg_start[seg];
                I len = seg_len[seg];
                I r = sh ? sh[seg] : 0;
                const I *at_seg = at + s0;
                const double *vw_src0 = vw_j + s0 + len - r;
                const double *w_src0 = w_j + s0 + len - r;
                for (I pos = 0; pos < r; pos++) {
                    I b = at_seg[pos];
                    n_bin[b] += vw_src0[pos];
                    d_bin[b] += w_src0[pos];
                }
                const double *vw_src1 = vw_j + s0 - r;
                const double *w_src1 = w_j + s0 - r;
                for (I pos = r; pos < len; pos++) {
                    I b = at_seg[pos];
                    n_bin[b] += vw_src1[pos];
                    d_bin[b] += w_src1[pos];
                }
            }

            double max_s = -INFINITY;
            I max_i = 0;
            for (I b = 0; b < bins; b++) {
                if (mask_j && !mask_j[b]) continue;
                double d = d_bin[b];
                if (d > 0.0) {
                    double s = n_bin[b] / sqrt(d);
                    if (s > max_s) {
                        max_s = s;
                        max_i = b;
                    }
                }
            }
            if (max_s > bsnr) {
                bsnr = max_s;
                bj = j;
                bi = max_i;
                bw = d_bin[max_i];
            }
        }
        best_snr[tr] = bsnr;
        if (best_j) best_j[tr] = bj;
        if (best_i) best_i[tr] = bi;
        if (best_w) best_w[tr] = bw;
    }

    free(n_bin);
    free(d_bin);
}
