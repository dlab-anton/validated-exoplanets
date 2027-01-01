/* The slow loops of decide.py. Built like kernels.c, by fast.built with this source.

   A `Table` holds what the light says about one dip at every place and of every length: b = m' C^-1 y and G = m' C^-1 m, on a grid for each length j and each light curve i (first place, step, how many, where they begin in b and G).
   `id` says which visible event a place touches (-1: none), lone[v] how much better that event is explained by coming once than by nothing (ln), and top[v] the largest b^2/G that any dip has there.
   What a clock gets for a visible event: all of its light (top/2), less what its own dip misses of it, in place, length or depth, against the noise and the shape error together. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef int64_t I;
typedef struct { I lengths, curves; const double *from, *step, *days; const I *many, *at; const float *b, *G; const int32_t *id; const double *lone, *top, *full, *points, *exposure, *still; const I *curve; const float *bare; const int32_t *free; } Table;    // full: G of a dip that was seen as a whole, for each length and light curve; points: the days of all light curves, light curve i from curve[i] on, each point as long as exposure[i]; still: see quiet(); bare, free: b and id without all known planets
#define MOST 6000
typedef struct { double b, G, soft[5], top, lone, none; int32_t v, i; } Dip;    /* soft: the square of the part by which its depth may be off, for each shape error; none: what a lone dip there adds to nothing at all */
#define CURVES 512
/* A light curve does not always show the whole dip of a planet: the star is learned with a part of it, or other light is mixed in. With this chance (ln) it shows only a share r of the depth, and the shares have the density 3 r^2: most of it is there as a rule.
   Counted in 203 stars (gone.py, gone_law.py): 822 light curves, each against all others of its signal, where the whole dip would have 8 sigma. The fit to all 822 depths gives 1 in 18, 1 in 16 to 1 in 23, and the power 2 (1 to 3 are less than 2 worse in
   ln L, every share as likely is 9 worse). It expects .4, 1.2, 2.9 and 5.6 light curves below a share of .2, .3, .4 and .5. Counted are 0, 1, 4 and 8. Left out: every light curve in which the dips of two entries of the list lie on each other (toi173 and
   toi772 have the same dips twice in the list, and the fit had shared them out), and toi1545 and toi6355, where the dips lie up to eight lengths beside the clock of the list */
const double GONE = -2.91;
static double WHOLE; __attribute__((constructor)) static void begin(void) { WHOLE = log1p(-exp(GONE)); }    /* ln of how often it shows all of it */
typedef struct { double b[CURVES], G[CURVES]; I n; } Empty;    /* what the places that touch no visible event say, light curve by light curve */
/* The depth of a visible dip is off by a part of it, for exposure, grid and the one shape of the table do not suit each dip in the same way. Simulated for real transits with limb darkening (shape_error.py, 720 of them, 10 dips each): ln of that part is
   -5.22 with a spread of 1.11. Four places of that law and ln of the share that belongs to each */
static const double SHAPE[5] = {.002, .005, .016, .05, .016}, SHARE[5] = {-1.14, -1.04, -1.36, -2.67, -5};
/* and more, if only a part of the dip was seen: 0.1 times the part of the weight that is lost, if it was lost to a gap, and 0.35 times if the floor was cut out as outliers (shape_error2.py, 3,460 simulated dips). That second kind is taken to be as rare as what is not searched for, 1 in 148 */
static const double PART[5] = {.1, .1, .1, .1, .35};
static inline double off(int e, double less) { return sqrt(SHAPE[e]*SHAPE[e]+PART[e]*PART[e]*less*less); }

static inline double both(double a, double b) { if (a <= b) { double x = a; a = b; b = x; } return a-b > 60 && fabs(a) > 1e-9 ? a : a+log1p(exp(b-a)); }    /* exp(-60) is less than the last digit of a */

/* ln of the integral of 3 r^2 exp(r D b - (r D)^2 G/2) over the share r from 0 to 1: 16 points (Gauss and Legendre) where the integrand is above exp(-14) of its top */
double shallow(double D, double b, double G) {
  static const double X[16] = {-0.98940093499165, -0.944575023073233, -0.865631202387832, -0.755404408355003, -0.617876244402644, -0.458016777657227, -0.281603550779259, -0.0950125098376374, 0.0950125098376374, 0.281603550779259, 0.458016777657227, 0.617876244402644, 0.755404408355003, 0.865631202387832, 0.944575023073233, 0.98940093499165}, W[16] = {0.0271524594117542, 0.0622535239386475, 0.0951585116824926, 0.124628971255534, 0.149595988816577, 0.169156519395003, 0.182603415044924, 0.189450610455069, 0.189450610455069, 0.182603415044924, 0.169156519395003, 0.149595988816577, 0.124628971255534, 0.0951585116824926, 0.0622535239386475, 0.0271524594117542};
  double u = D*sqrt(G); if (!(u > 1e-2)) return .75*D*b;
  double z = b/sqrt(G), top = z > u ? u : z > 0 ? z : 0, slope = z > u ? z-u : z < 0 ? -z : 0, far = sqrt(slope*slope+28)-slope, lo = z < 0 ? 0 : fmax(top-far, 0), hi = z > u ? u : fmin(top+far, u), most = z*top-.5*top*top, sum = 0;
  double e[16], w[16], mid = .5*(lo+hi), half = .5*(hi-lo);    /* exp(x) as (1+x/4096)^4096, all 16 side by side: right to 1e-4 */
  for (int k = 0; k < 16; k++) { double y = mid+half*X[k]; w[k] = W[k]*y*y; e[k] = 1+(z*y-.5*y*y-most)/4096; }
  for (int m = 0; m < 12; m++) for (int k = 0; k < 16; k++) e[k] *= e[k];
  for (int k = 0; k < 16; k++) sum += w[k]*e[k];
  return most+log(1.5*(hi-lo)*sum/(u*u*u)); }

/* What a place without a visible event counts for a clock: 1/k^2, k how restless the light is beside the model of the star. still has for each length the mean of z^2 = b^2/G over all such places without the known planets, how many dips fit side by side,
   and the mean of ln k for all stars, whose law is exponential: light is never quieter than its star has it. The dips of the clock itself are no noise: a dip leaves 2/3 of its z^2 in the mean over all places around it, for two boxes lie on each other by 1-x,
   and so that part goes from the sum and from the number. own: the sum of z^2 at the places of the clock, m how many. ln k is then the mean of a normal law above 0 */
static double quiet(const Table *T, I j, double own, double m) {
  const double *a = T->still+3*j; double n = a[1]-2/3.*m; if (!(n > 0)) return exp(-2*a[2]);
  double e = sqrt(.5/n), t = (.5*log(fmax((a[1]*a[0]-2/3.*own)/n, .1))-e*e/a[2])/e;
  return exp(-2*e*(t < -8 ? -1/t : t+exp(-.5*t*t)/(sqrt(.5*M_PI)*erfc(-t*sqrt(.5))))); }
static inline void own_place(const Table *T, I q, double *own, double *m) { if (T->free[q] < 0) { *own += (double)T->bare[q]*T->bare[q]/T->G[q]; *m += 1; } }
double quiet_of(const Table *T, I j, I n, const I *q) { double own = 0, m = 0; for (I k = 0; k < n; k++) own_place(T, q[k], &own, &m); return quiet(T, j, own, m); }

/* the places of a clock that hold light: (sum of b, sum of G) of those that touch no visible event, and the others one by one */
static I places(const Table *T, double P, double t0, I j, double *B, double *W, Dip *v, I *seen, Empty *E) {
  I n = 0, k = 0; double x = 0, w = 0, own = 0, m_own = 0; E->n = T->curves < CURVES ? T->curves : CURVES;
  for (I i = 0; i < E->n; i++) { E->b[i] = E->G[i] = 0;
    I c = j*T->curves+i, m = T->many[c]; if (!m) continue;
    double g0 = T->from[c], h = T->step[c], end = g0+(m-1+.5)*h;
    for (double o = ceil((g0-.5*h-t0)/P); ; o++) {
      double t = t0+o*P; if (t > end) break;
      I q = (I)((t-g0)/h+.5); if (q < 0) q = 0; if (q >= m) q = m-1; q += T->at[c];
      double G = T->G[q]; if (!(G > 0)) continue;
      k++;
      own_place(T, q, &own, &m_own); if (T->id[q] < 0) { x += T->b[q]; w += G; E->b[i] += T->b[q]; E->G[i] += G; } else if (n < MOST) { double l = 1-G/T->full[c]; Dip *x = v+n++; x->b = T->b[q]; x->G = G; x->v = T->id[q]; x->i = (int32_t)i; x->top = T->top[x->v]; x->lone = T->lone[x->v]; x->none = both(0, x->lone);
        for (int e = 0; e < 5; e++) { double f = off(e, l > 0 ? l : 0); x->soft[e] = f*f; } }
    }
  }
  double s = quiet(T, j, own, m_own); for (I i = 0; i < E->n; i++) { E->b[i] *= s; E->G[i] *= s; }
  *B = s*x; *W = s*w; *seen = k; return n;
}

/* ln of what a clock with this depth explains of a visible event. soft: the square of the part by which the depth may be off */
static inline double event(double b, double G, double top, double D, double soft, double *w) {
  double d = b/G, z = b*d, more = soft*D*D, loud = 1+more*G; *w = G/loud; if (b <= 0) return D*b-.5*D*D*G < 0 ? D*b-.5*D*D*G : 0;    /* no dip explains light that is brighter */
  if (top < z) top = z; return .5*top-.5*(top-z)/loud-.5*(d-D)*(d-D)**w-.5*log(loud); }

/* the clock or a lone dip, whichever is likelier (both ways added). A dip gives no more than exp(30) times its lone price */
static inline double either(double q, double l) { return q >= l+30 ? l+30 : q <= l-30 ? l : both(q, l); }

/* what one depth D is worth: the empty places, and each visible event explained by the clock or by itself, whichever is likelier (both ways added). pull: two sums over the dips that the clock explains, to begin with those of the empty places: their mean is the depth that suits them */
static double worth(const Table *T, const Empty *E, const Dip *v, I n, double D, int e, double *curve, double *pull) {
  double s = 0, c = 0, all = 0, whole = WHOLE, a0 = pull[0], w0 = pull[1]; I k = 0;
  for (I i = 0; i < E->n; i++) {
    double x = D*E->b[i]-.5*D*D*E->G[i], y = E->G[i], B = E->b[i], W = E->G[i], none = 0; I a = k; if (!(y > 0) && !(k < n && v[k].i == i)) continue;
    for (; k < n && v[k].i == i; k++) { double w, q = event(v[k].b, v[k].G, v[k].top, D, v[k].soft[e], &w), l = v[k].lone;
      x += either(q, l)-v[k].none; none += v[k].none; B += v[k].b; W += v[k].G; if (q > l) { y += w; if (v[k].b > 0) { a0 += w*(v[k].b/v[k].G); w0 += w; } } }
    all += y;
    if (D*D*W > .1) {    /* below 1/3 sigma a share cannot be told from the whole. And the integral is never more than three times what the best share gives, so it is asked only where it can matter */
      double free = E->b[i] > 0 ? .5*E->b[i]*E->b[i]/E->G[i] : 0, all_ = k > a ? (B > 0 ? .5*B*B/W : 0)-none : -1e300;
      if (x > GONE+(free > all_ ? free : all_)+6) x += whole; else {    /* only a share of the depth, in all of these dips, or in what no visible event has, and those came once */
      double part = shallow(D, E->b[i], E->G[i]); if (k > a) part = both(part, shallow(D, B, W)-none); part += GONE; x += whole; if (x > part) c += y; x = both(x, part); s += x; continue; } }
    s += x; c += y;
  }
  *curve = c > 0 ? c : all; pull[0] = a0; pull[1] = w0; return s;
}

static int up(const void *a, const void *b) { double x = *(const double*)a, y = *(const double*)b; return x < y ? -1 : x > y; }

/* the best depth and shape error: value, and depth, error, curvature */
static double best(const Table *T, double B, double W, const Empty *E, const Dip *v, I n, double *D, double *F, double *C) {
  double top = 0, d[MOST], c; *D = 0; *F = 0; *C = W;
  I m = 0; for (I k = 0; k < n; k++) if (v[k].b > 0) d[m++] = v[k].b/v[k].G;
  if (m > 14) { qsort(d, m, 8, up); for (I k = 0; k < 14; k++) d[k] = d[(I)((k+.5)*m/14)]; m = 14; }
  if (B > 0) d[m++] = B/W;
  { double x = 0, y = 0; for (I i = 0; i < E->n; i++) if (E->b[i] > 0 && E->b[i]*E->b[i] > 4*E->G[i]) { x += E->b[i]; y += E->G[i]; } if (y > 0 && y < W) d[m++] = x/y; }    /* only the light curves that show something */
  double tb = B, tw = W; for (I k = 0; k < n; k++) { tb += v[k].b; tw += v[k].G; } if (tb > 0 && n) d[m++] = tb/tw;
  double all = -1e300;    /* over the shape errors, each at its best depth: every depth is asked with the widest one, and the others start from what is best there, for it hardly hangs on the error */
  double from = 0; for (int turn = 0; turn < (n ? 5 : 1); turn++) { int e = !n ? 0 : turn == 0 ? 3 : turn <= 3 ? turn-1 : turn; double mine = -1e300, here = from; for (I k = 0; k < (turn ? 1 : m); k++) {
    double x = turn ? here : d[k], less = n ? SHARE[e] : 0, u[2] = {B, W}, s = worth(T, E, v, n, x, e, &c, u)+less;
    if (s < top-20 && k) continue;
    for (int r = 0; r < 4 && n; r++) {    /* the depth that suits the dips which the clock explains */
      if (!(u[0] > 0) || !(u[1] > 0)) break; double y = u[0]/u[1], c2, u2[2] = {B, W}; if (fabs(y-x) < 1e-3*x) break;
      double s2 = worth(T, E, v, n, y, e, &c2, u2)+less; if (s2 <= s) break; s = s2; x = y; c = c2; u[0] = u2[0]; u[1] = u2[1]; }
    if (s > mine) { mine = s; if (!turn) from = x; }
    if (s > top) { top = s; *D = x; *F = e; *C = c; }
  } all = both(all, mine); }
  return top > 0 && all > top ? all : top;
}

/* The same beside a place where the best depth and shape error are known: from there, and with the shape errors next to it. A clock with 200 visible dips is asked at a thousand places, and its depth hardly changes among them. Never more than best() */
static double beside(const Table *T, double B, double W, const Empty *E, const Dip *v, I n, double D0, double F0, double *D, double *F, double *C) {
  double top = -1e300, all = -1e300, c; *D = 0; *F = F0; *C = W;
  for (int e = 0; e < (n ? 5 : 1); e++) {
    double x = n ? D0 : B > 0 ? B/W : 0, less = n ? SHARE[e] : 0; if (!(x > 0)) continue;
    double u[2] = {B, W}, s = worth(T, E, v, n, x, e, &c, u)+less;
    for (int r = 0; r < 4 && n; r++) {
      if (!(u[0] > 0) || !(u[1] > 0)) break; double y = u[0]/u[1], c2, u2[2] = {B, W}; if (fabs(y-x) < 1e-3*x) break;
      double s2 = worth(T, E, v, n, y, e, &c2, u2)+less; if (s2 <= s) break; s = s2; x = y; c = c2; u[0] = u2[0]; u[1] = u2[1]; }
    all = both(all, s);
    if (s > top) { top = s; *D = x; *F = e; *C = c; }
  }
  return top > 0 ? all : 0;
}

/* least: what a clock has to be worth to be of any use, or 0. What cannot reach it by the sum of all that each place could give is left at -1e9.
   many clocks: value, depth, shape error, curvature, places seen, visible events that it explains */
void clocks(const Table *T, I n, const double *P, const double *t0, const I *j, const double *least, const double *depth, double *out) {    /* depth: near which depth to look, if it is known, or 0 */
  Dip *v = malloc(MOST*sizeof(Dip)); Empty *E = malloc(sizeof(Empty));
  for (I i = 0; i < n; i++) { double B, W, *o = out+6*i; I seen, m = places(T, P[i], t0[i], j[i], &B, &W, v, &seen, E); if (least) { double most = 0; for (I k = 0; k < E->n; k++) if (E->b[k] > 0) most += .5*E->b[k]*E->b[k]/E->G[k]; for (I k = 0; k < m; k++) if (v[k].b > 0) { double c = .5*v[k].top-v[k].lone; if (c > 0) most += c+.7; else most += .7; } if (depth && most >= least[i] && worth(T, E, v, m, depth[i], 3, &most, (double[2]){0, 0}) < least[i]-7) most = -1e300;    /* a clock with the depth of a known one is asked once with it: if many places were watched and nothing is there, no depth beside this one helps */
    if (most < least[i]) { o[0] = -1e9; o[1] = o[2] = 0; o[3] = 1; o[4] = seen; o[5] = 0; continue; } } o[0] = depth ? beside(T, B, W, E, v, m, depth[i], 0, o+1, o+2, o+3) : best(T, B, W, E, v, m, o+1, o+2, o+3); o[4] = seen; o[5] = 0;
    for (I k = 0; k < m; k++) { double w; if (v[k].b > 0 && event(v[k].b, v[k].G, v[k].top, o[1], v[k].soft[(int)o[2]], &w) > v[k].lone) o[5]++; } }
  free(v); free(E);
}

/* ln of the prior of a depth, on an even grid of ln D: line between its points */
static inline double prior(const double *p, double first, double step, I n, double D) { double u = (log(D)-first)/step; if (u < 0) u = 0; if (u > n-1.000001) u = n-1.000001; I i = (I)u; u -= i; return p[i]*(1-u)+p[i+1]*u; }

/* One clock, integrated over the times of two of its orbits (a and b), its length and its depth; the shape error at its best. moved: how far the two may go, in parts of the length; long_: ln prior of each length, already times d ln T.
   out: ln of the integral, and the best P, t0, length, depth, shape error, value alone. The best place is found first, by steps that are halved. */
void needle(const Table *T, double P, double t0, I j, I a, I b, const double *length, const double *depth, double dfirst, double dstep, I nd, I half, double wide, double *out) {
  const double *days = T->days; Dip *v = malloc(MOST*sizeof(Dip)); Empty *E = malloc(sizeof(Empty)); double B, W, D, F, C, val, top = -1e300, D0 = 0, F0 = 0, ta = t0+a*P, tb = t0+b*P; I seen, m, J = j;
#define ASK(x, y, l) (m = places(T, a == b ? P : ((y)-(x))/(b-a), a == b ? (x) : (x)-a*((y)-(x))/(b-a), l, &B, &W, v, &seen, E), val = D0 > 0 ? beside(T, B, W, E, v, m, D0, F0, &D, &F, &C) : best(T, B, W, E, v, m, &D, &F, &C), val+(D > 0 ? prior(depth, dfirst, dstep, nd, D) : -50)+length[l])
  int again = 0;
 find:
  D0 = 0; top = ASK(ta, tb, J); D0 = D; F0 = F;    /* the first place with every depth, all others from there */
  for (double h = .25; h > .02; h /= 2) for (int turn = 0, moved = 1; moved && turn < 30; turn++) { moved = 0; double da = h*days[J], xa = ta, xb = tb; I xl = J;
    for (int p = -1; p <= 1; p++) for (int q = -1; q <= 1; q++) { if (a == b && p != q) continue; for (int l = -1; l <= 1; l++) { if ((!p && !q && !l) || (l && (p || q) && h < .25) || J+l < 0 || J+l >= T->lengths) continue;
      double s = ASK(ta+p*da, tb+q*da, J+l); if (s > top+1e-9) { top = s; xa = ta+p*da; xb = tb+q*da; xl = J+l; moved = 1; } } }
    ta = xa; tb = xb; J = xl; }
  double sum = -1e300, h = fmin(days[J]/wide, 1/36.);    /* 40 minutes: the edges of a long dip beside a restless star */ val = 0;
  D0 = 0; double s0 = ASK(ta, tb, J); (void)s0; D0 = D; F0 = F; out[1] = a == b ? P : (tb-ta)/(b-a); out[2] = a == b ? ta : ta-a*out[1]; out[3] = J; out[4] = D; out[5] = F; out[6] = val; out[8] = seen;
  double middle = -1e300, seen_top = top, fa = 0, fb = 0; I fl = J;
  for (int l = -4; l <= 4; l++) { I L = J+l; if (L < 0 || L >= T->lengths || length[L] < -1e200) continue; double row = -1e300;
    for (I p = -half; p <= half; p++) for (I q = -half; q <= half; q++) { if (a == b && p != q) continue; double s = ASK(ta+p*h, tb+q*h, L); if (s > seen_top) { seen_top = s; fa = ta+p*h; fb = tb+q*h; fl = L; } if (!(D > 0) || !(C > 0) || s < top-14) continue; s += .5*log(2*M_PI/C)-log(D); row = both(row, s); }
    sum = both(sum, row); if (!l) middle = row; }
  if (seen_top > top+.5 && again++ < 30) { ta = fa; tb = fb; J = fl; goto find; }    /* a better place lies beside this one: start again from there */
  out[7] = middle; out[0] = sum+(a == b ? 1 : 2)*log(h)-(a == b ? 0 : log(fabs((double)(b-a))));
  free(v); free(E);
}

/* which part of two dips in light curve i lies on each other, 1 if they are the same: over the points of the light, each with the part of its exposure that lies in a dip */
static double together(const Table *T, I i, double t1, double len1, double t2, double len2) {
  double c = T->exposure[i], h1 = .5*(len1+c), h2 = .5*(len2+c), from = fmin(t1-h1, t2-h2), to = fmax(t1+h1, t2+h2), a = 0, b = 0, ab = 0;
  I lo = T->curve[i], hi = T->curve[i+1], end = hi; while (lo < hi) { I m = (lo+hi)/2; if (T->points[m] < from) lo = m+1; else hi = m; }
  for (; lo < end && T->points[lo] <= to; lo++) { double x = fmin(1, (h1-fabs(T->points[lo]-t1))/c), y = fmin(1, (h2-fabs(T->points[lo]-t2))/c); x = fmax(x, 0); y = fmax(y, 0); a += x*x; b += y*y; ab += x*y; }
  return a > 0 && b > 0 ? ab/sqrt(a*b) : 0; }

/* value of a set of clocks together, one depth for each: part: the share of its depth that a clock has in each light curve. Where two touch one visible event their depths add, and at empty places too. Returns the value; D: the depths */
double set_of(const Table *T, I n, const double *P, const double *t0, const I *j, const double *f, const double *part, const double *late, const I *from, const I *first, const I *many, I hold, double *D) {    /* hold: with the depths D as they are, and not with the best ones. late: for clock k, by how much its orbits first[k] ... come late, many[k] of them from late[from[k]] on */
  typedef struct { double t, len, b, G, less, part; int32_t v, c, i; I g, on; } Place; I room = 4096, m = 0; Place *p = malloc(room*sizeof(Place));
  for (I k = 0; k < n; k++) { double own = 0, m_own = 0; I m0 = m; for (I i = 0; i < T->curves; i++) { I c = j[k]*T->curves+i, q0 = T->many[c]; if (!q0 || !(part[k*T->curves+i] > 0)) continue; double g0 = T->from[c], h = T->step[c], end = g0+(q0-.5)*h, len = T->days[j[k]];
    for (double o = ceil((g0-.5*h-t0[k])/P[k])-1; t0[k]+(o-1)*P[k] <= end; o++) { double t = t0[k]+o*P[k]; I x = (I)o-first[k]; if (x >= 0 && x < many[k]) t += late[from[k]+x]; if (t < g0-.5*h || t > end) continue; I q = (I)((t-g0)/h+.5); if (q < 0) q = 0; if (q >= q0) q = q0-1; q += T->at[c]; if (!(T->G[q] > 0)) continue;
      if (m == room) { room *= 2; p = realloc(p, room*sizeof(Place)); } { double l = 1-T->G[q]/T->full[c]; own_place(T, q, &own, &m_own); p[m++] = (Place){t, len, T->b[q], T->G[q], l > 0 ? l : 0, part[k*T->curves+i], T->id[q], (int32_t)k, (int32_t)i, 0, 0}; } } }
    double s = quiet(T, j[k], own, m_own); for (I x = m0; x < m; x++) if (p[x].v < 0) { p[x].b *= s; p[x].G *= s; } }
  int cmp(const void *x, const void *y) { double a = ((const Place*)x)->t, b = ((const Place*)y)->t; return a < b ? -1 : a > b; }
  qsort(p, m, sizeof(Place), cmp);
  /* Groups: all places of one event, and with them the places of no event that they touch. Two events that lie side by side stay two, for each has its own price as a lone one */
  I ng = 0; int32_t *whose = malloc((m+1)*sizeof(int32_t));    /* the event of each group, or -1 */
  for (I i = 0; i < m; i++) { I with = -1; double far = p[i].len+T->days[T->lengths-1];
    for (I l = i-1; l >= 0 && p[i].t-p[l].t < far; l--) {    /* the group of its event, or else the nearest that it touches and that is not another event's */
      int touch = p[i].t-p[l].t < .5*(p[i].len+p[l].len), of = whose[p[l].g];
      if (p[i].v >= 0 && of == p[i].v) { with = p[l].g; break; }
      if (with < 0 && touch && (p[i].v < 0 || of < 0)) with = p[l].g; }
    p[i].g = with >= 0 ? with : ng++; if (with < 0) whose[p[i].g] = -1; if (p[i].v >= 0) whose[p[i].g] = p[i].v; }
  free(whose);
  int by_group(const void *x, const void *y) { const Place *a = x, *b = y; return a->g != b->g ? (a->g < b->g ? -1 : 1) : a->t < b->t ? -1 : a->t > b->t; }
  qsort(p, m, sizeof(Place), by_group);
  I *g = malloc((ng+1)*sizeof(I)); { I k = 0; for (I i = 0; i < m; i++) if (!i || p[i].g != p[i-1].g) g[k++] = i; g[k] = m; ng = k; }
  /* two dips and what of them lies on each other: b of the one has so much of the other. Counted in the points of the light, for a gap can take a part of one of them */
  I pairs = 0; for (I q = 0; q < ng; q++) for (I i = g[q]; i < g[q+1]; i++) { p[i].on = pairs; pairs += i-g[q]; }
  double *on = malloc((pairs+1)*sizeof(double));
  for (I q = 0; q < ng; q++) for (I i = g[q]; i < g[q+1]; i++) for (I l = g[q]; l < i; l++) { 
    on[p[i].on+l-g[q]] = p[i].i == p[l].i && p[i].t-p[l].t < .5*(p[i].len+p[l].len) ? together(T, p[i].i, p[i].t, p[i].len, p[l].t, p[l].len)*sqrt(p[i].G*p[l].G) : 0; }
  /* Index each group once for every clock it contains. The value still
     visits every group in order. Each slope visits exactly its old subset. */
  I *next = malloc((m+ng)*sizeof(I)), *head = malloc((n+1)*sizeof(I)), *last = malloc(n*sizeof(I));
  for (I k = 0; k < n; k++) head[k] = last[k] = -1;
  int32_t *event_id = malloc(ng*sizeof(int32_t));
  for (I q = ng; q-- > 0;) {
    event_id[q] = -1;
    for (I i = g[q]; i < g[q+1]; i++) {
      I k = p[i].c;
      if (p[i].v >= 0) event_id[q] = p[i].v;
      if (last[k] != q) { next[i] = head[k]; head[k] = i; last[k] = q; }
    }
    next[m+q] = q+1 < ng ? m+q+1 : -1;
  }
  head[n] = ng ? m : -1;
  double val = -1e300;
  for (int round = 0; round < 12; round++) {
    double old = val;
    for (I k = -1; k < (hold ? 0 : n); k++) {
      double s = 0, slope = 0, curve = 0;
      for (I link = head[k < 0 ? n : k]; link >= 0; link = next[link]) {
        I q = k < 0 ? link-m : p[link].g, a = g[q], z = g[q+1];
        int ev = event_id[q];
        double lin = 0, quad = 0, loose = 0, bk = 0, Gk = 0;
        /* At an empty place share is one. Only bk and Gk enter the
           coordinate step. The likelihood itself is read only for k=-1. */
        if (k >= 0 && ev < 0) {
          for (I i = a; i < z; i++) {
            if (p[i].c == k) { bk += p[i].part*p[i].b; Gk += p[i].part*p[i].part*p[i].G; }
            for (I l = a; l < i; l++) {
              double x = on[p[i].on+l-a];
              if (x > 0) {
                if (p[i].c == k) bk -= p[i].part*x*(D[p[l].c]*p[l].part);
                if (p[l].c == k) bk -= p[l].part*x*(D[p[i].c]*p[i].part);
              }
            }
          }
          slope += bk-D[k]*Gk; curve += Gk;
          continue;
        }
        for (I i = a; i < z; i++) { double Di = D[p[i].c]*p[i].part, fi = off((int)f[p[i].c], p[i].less)*Di; lin += Di*p[i].b; quad += Di*Di*p[i].G; loose += fi*fi*p[i].G; if (p[i].c == k) { bk += p[i].part*p[i].b; Gk += p[i].part*p[i].part*p[i].G; }
          for (I l = a; l < i; l++) { double x = on[p[i].on+l-a]; if (x > 0) { double Dl = D[p[l].c]*p[l].part; quad += 2*x*Di*Dl; loose += 2*x*fi*off((int)f[p[l].c], p[l].less)*Dl; if (p[i].c == k) bk -= p[i].part*x*Dl; if (p[l].c == k) bk -= p[l].part*x*Di; } } }
        double y = lin-.5*quad, share = 1; if (k >= 0) bk -= D[k]*Gk;
        if (ev >= 0) {    /* a visible event: explained by all clocks on it together, or it came once. See event() */
          double loud = 1+loose, top = fmax(T->top[ev], 2*y), l = T->lone[ev]; if (lin > 0) { y = .5*top-.5*(top-2*y)/loud-.5*log(loud); bk /= loud; Gk /= loud; } else if (y > 0) y = 0;
          share = 1/(1+exp(l-y > 500 ? 500 : l-y)); y = both(y, l)-both(0, l); }
        s += y; slope += share*bk; curve += share*Gk;
      }
      if (k < 0) { val = s; continue; }
      if (curve > 0) { D[k] += slope/curve; if (D[k] < 0) D[k] = 0; }
    }
    if (round && fabs(val-old) < 1e-3) break;
  }
  free(next); free(head); free(last); free(event_id); free(p); free(g); free(on); return val;
}

/* A clock whose dips come early and late: ln of the integral over the place of each dip, drawn from a normal law with this spread (in parts of the period) around its orbit, at the depth D. late: the likeliest place of the orbits first ..., if a dip is there */
double swing(const Table *T, double P, double t0, I j, double spread, double D, I e, I first, I many, double *late) {
  double total = 0, still = quiet(T, j, 0, 0), wide = spread*P, reach = fmin(4*wide, P/8);
  for (I i = 0; i < T->curves; i++) { I c = j*T->curves+i, m = T->many[c]; if (!m) continue;
    double g = T->from[c], h = T->step[c];
    for (double o = ceil((g-reach-t0)/P); t0+o*P <= g+(m-1)*h+reach; o++) { double t = t0+o*P, seen = -1e300, sum = -1e300, top = -1e300;
      I lo = (I)fmax(0, rint((t-reach-g)/h)), hi = (I)fmin(m-1, rint((t+reach-g)/h)), x = (I)o-first; if (lo > hi) continue;
      for (I k = lo; k <= hi; k++) { I q = T->at[c]+k; double d = g+k*h-t, law = -.5*d*d/(wide*wide)-log(wide*sqrt(2*M_PI))+log(h), s = T->id[q] < 0 ? still : 1, b = s*T->b[q], G = s*T->G[q], y = 0, w;
        if (G > 0) { y = D*b-.5*D*D*G; int v = T->id[q]; if (v >= 0 && b > 0) { double l = T->lone[v], f = off((int)e, fmax(1-G/T->full[c], 0)); y = either(event(b, G, T->top[v], D, f*f, &w), l)-both(0, l); } }
        seen = both(seen, law); sum = both(sum, law+y); if (law+y > top) { top = law+y; if (x >= 0 && x < many) late[x] = y > 0 ? d : NAN; } }
      total += both(sum, log(fmax(1-exp(fmin(seen, 0)), 1e-300))); } }    /* where the light ends the law goes on */
  return total;
}

/* The first place in t (which begins at t0) that lies beyond x, or not before it, looked for from the last one found */
static inline I beyond(const double *t, I n, double t0, double x, int open, I near) {
#define LEFT(g) (open ? t[g]-t0 <= x : t[g]-t0 < x)
  I lo = 0, hi = n; if (near > n) near = n;
  if (near > 0 && !LEFT(near-1)) { hi = near-1; I a = near-9; if (a >= 0 && LEFT(a)) lo = a+1; } else { lo = near; I a = near+8; if (a < n && !LEFT(a)) hi = a; }
  while (lo < hi) { I g = (lo+hi)/2; if (LEFT(g)) lo = g+1; else hi = g; } return lo; }

/* The part of the weight of each dip that the waves of the star take: r' A r with r = m'Z, see waved.against(). s0, s1, s2: the three sums along the n points, K columns; edge: a part of the length */
void waves(I n, const double *t, I K, const double *s0, const double *s1, const double *s2, const double *A, I m, const double *middle, double days, double edge, double cad, double *out) {
#define SIDE 16
  typedef double Eight __attribute__((vector_size(64), aligned(8)));    /* so many dips go through the last sum side by side: the order of its terms stays as it is for one, and one alone waits for each term */
  double *restrict r = malloc(K*sizeof(double)), *all = malloc(K*SIDE*sizeof(double)); const double at[4] = {-days/2, -days/2+edge*days, days/2-edge*days, days/2}, sign[4] = {1, -1, -1, 1}; I low[4] = {0}, high[4] = {0};
  for (I from = 0; from < m; from += SIDE) { I here = m-from < SIDE ? m-from : SIDE;
    for (I q = 0; q < here; q++) { for (I k = 0; k < K; k++) r[k] = 0;
      for (int e = 0; e < 4; e++) { double c = middle[from+q]-t[0]+at[e], h = c-cad/2; I a = low[e] = beyond(t, n, t[0], h, 1, low[e]), b = high[e] = beyond(t, n, t[0], c+cad/2, 0, high[e]);
        for (I k = 0; k < K; k++) r[k] += sign[e]*((s2[b*K+k]-s2[a*K+k]-2*h*(s1[b*K+k]-s1[a*K+k])+h*h*(s0[b*K+k]-s0[a*K+k]))/(2*cad)+s1[n*K+k]-s1[b*K+k]-c*(s0[n*K+k]-s0[b*K+k])); }
      for (I k = 0; k < K; k++) all[k*SIDE+q] = r[k]; }
    if (here < 3) for (I q = 0; q < here; q++) { double sum = 0; for (I k = 0; k < K; k++) for (I l = 0; l < K; l++) sum += all[k*SIDE+q]*A[k*K+l]*all[l*SIDE+q]; out[from+q] = sum/(edge*days*edge*days); }
    else { for (I k = 0; k < K; k++) for (I q = here; q < SIDE; q++) all[k*SIDE+q] = 0;
      Eight u = {0}, v = {0}; for (I k = 0; k < K; k++) { Eight a = *(const Eight*)(all+k*SIDE), b = *(const Eight*)(all+k*SIDE+8); const double *row = A+k*K, *r1 = all; for (I l = 0; l < K; l++, r1 += SIDE) { u += a*row[l]**(const Eight*)r1; v += b*row[l]**(const Eight*)(r1+8); } }
      for (I q = 0; q < here; q++) out[from+q] = (q < 8 ? u[q] : v[q-8])/(edge*days*edge*days); } }
  free(r); free(all); }

/* waved.sums(): the sums of z, z u and z u^2 along the n points, for K columns; u the days since the first point */
void sums(I n, const double *t, I K, const double *restrict z, double *restrict s0, double *restrict s1, double *restrict s2) {
  for (I k = 0; k < K; k++) s0[k] = s1[k] = s2[k] = 0;
  for (I i = 0; i < n; i++) { double u = t[i]-t[0], uu = u*u; const double *y = z+i*K, *a0 = s0+i*K, *a1 = s1+i*K, *a2 = s2+i*K; double *b0 = s0+(i+1)*K, *b1 = s1+(i+1)*K, *b2 = s2+(i+1)*K;
    for (I k = 0; k < K; k++) b0[k] = a0[k]+y[k]; for (I k = 0; k < K; k++) b1[k] = a1[k]+y[k]*u; for (I k = 0; k < K; k++) b2[k] = a2[k]+y[k]*uu; } }

/* waved.against(), all K columns for each dip */
void against(I n, const double *t, I K, const double *restrict s0, const double *restrict s1, const double *restrict s2, I m, const double *middle, double days, double edge, double cad, double *restrict out) {
  const double at[4] = {-days/2, -days/2+edge*days, days/2-edge*days, days/2}, sign[4] = {1, -1, -1, 1}; I a[4] = {0}, b[4] = {0}; const double *all0 = s0+n*K, *all1 = s1+n*K;
  for (I q = 0; q < m; q++) { double *restrict sum = out+q*K; for (I k = 0; k < K; k++) sum[k] = 0;
    for (int e = 0; e < 4; e++) { double c = middle[q]-t[0]+at[e], h = c-cad/2; a[e] = beyond(t, n, t[0], h, 1, a[e]); b[e] = beyond(t, n, t[0], c+cad/2, 0, b[e]); I x = a[e]*K, y = b[e]*K;
      for (I k = 0; k < K; k++) sum[k] = sum[k]+sign[e]*(((s2[y+k]-s2[x+k])-2*h*(s1[y+k]-s1[x+k])+h*h*(s0[y+k]-s0[x+k]))/(2*cad)+all1[k]-s1[y+k]-c*(all0[k]-s0[y+k])); }
    for (I k = 0; k < K; k++) sum[k] /= edge*days; } }

/* and with one column for each. down, across: how far the next point and the next column lie in the sums, for they are asked column by column, and stored so they are read out of the cache */
void against_one(I n, const double *t, I down, I across, const double *s0, const double *s1, const double *s2, I m, const double *middle, const I *column, double days, double edge, double cad, double *restrict out) {
  const double at[4] = {-days/2, -days/2+edge*days, days/2-edge*days, days/2}, sign[4] = {1, -1, -1, 1}; I a[4] = {0}, b[4] = {0};
  for (I q = 0; q < m; q++) { double sum = 0; I k = column[q]*across; const double *u = s0+k, *v = s1+k, *w = s2+k; double all0 = u[n*down], all1 = v[n*down];
    for (int e = 0; e < 4; e++) { double c = middle[q]-t[0]+at[e], h = c-cad/2; a[e] = beyond(t, n, t[0], h, 1, a[e]); b[e] = beyond(t, n, t[0], c+cad/2, 0, b[e]); I x = a[e]*down, y = b[e]*down;
      sum = sum+sign[e]*(((w[y]-w[x])-2*h*(v[y]-v[x])+h*h*(u[y]-u[x]))/(2*cad)+all1-v[y]-c*(all0-u[y])); }
    out[q] = sum/(edge*days); } }

/* settle() in decide.py: the place, the length and the edges that suit one dip best, by the simplex of Nelder and Mead exactly as scipy walks it (three numbers, 80 rounds at most). x: day (in lengths), ln of the length, edge. simplex: four rows. solved: the light. waves: 0, or how many columns the star has for its waves, with their sums and matrix.
   Each cost is the one of the Python beside it, from the same dips_of() of kernels.c and with the same exp, log and pow. Gives 0 if two corners are equally good: then the order is that of numpy, and scipy has to do it */
typedef void Dips(const double*, I, const double*, const double*, const double*, const double*, double, const double*, const double*, I, double, double, double, double*, double*);
typedef struct { Dips *dips; I n; const double *t, *band, *tail, *free, *inner, *solved; double w, cad, day, hours, shortest, longest, way, middle, spread; I K; const double *s0, *s1, *s2, *A; } Place_of;
static double misses(const Place_of *a, const double *x) {
  static volatile double two = 2; double h = a->hours*exp(x[1]), at, b, G;    /* two: pow() and not a product, as in Python */
  if (!(.02 < x[2] && x[2] <= .5) || !(a->shortest*.8 < h && h < a->longest*1.2) || fabs(x[0]) > .5 || fabs(x[1]) > .7) return 0;
  at = a->day+x[0]*a->hours/24; a->dips(a->t, a->n, a->band, a->tail, a->free, a->inner, a->w, a->solved, &at, 1, h/24, x[2], a->cad, &b, &G);
  if (a->K) { double less; waves(a->n, a->t, a->K, a->s0, a->s1, a->s2, a->A, 1, &at, h/24, x[2], a->cad, &less); G = G > 0 ? (G-less > 0 ? G-less : 0) : 0; }
  return G > 0 && b*a->way > 0 ? -.5*pow(b, two)/G+.5*pow((log(h)-a->middle)/a->spread, two) : 0; }
I simplex(const Place_of *a, double *s, double xatol, double fatol, I rounds, double *f, double *start) {
#define TRY(name, p, q) double name[3]; for (int k = 0; k < 3; k++) name[k] = (p)*mid[k]-(q)*s[9+k]; double f##name = misses(a, name)
#define TAKE(name) { memcpy(s+9, name, 24); f[3] = f##name; }
  for (int j = 0; j < 4; j++) f[j] = misses(a, s+3*j);
  *start = f[0];
  for (I round = 0; ; round++) {
    for (int i = 0; i < 4; i++) for (int j = 0; j < i; j++) if (f[i] == f[j]) return 0;
    for (int i = 1; i < 4; i++) for (int j = i; j > 0 && f[j] < f[j-1]; j--) { double y = f[j]; f[j] = f[j-1]; f[j-1] = y; for (int k = 0; k < 3; k++) { y = s[3*j+k]; s[3*j+k] = s[3*j-3+k]; s[3*j-3+k] = y; } }
    if (round+1 >= rounds) return 1;
    double wide = 0, high = 0, mid[3]; for (int j = 1; j < 4; j++) { for (int k = 0; k < 3; k++) wide = fmax(wide, fabs(s[3*j+k]-s[k])); high = fmax(high, fabs(f[0]-f[j])); }
    if (wide <= xatol && high <= fatol) return 1;
    for (int k = 0; k < 3; k++) mid[k] = (s[k]+s[3+k]+s[6+k])/3;
    int shrink = 0; TRY(r, 2, 1.);
    if (fr < f[0]) { TRY(e, 3, 2.); if (fe < fr) TAKE(e) else TAKE(r) }
    else if (fr < f[2]) TAKE(r)
    else if (fr < f[3]) { TRY(c, 1.5, .5); if (fc <= fr) TAKE(c) else shrink = 1; }
    else { double c[3]; for (int k = 0; k < 3; k++) c[k] = .5*mid[k]+.5*s[9+k]; double fc = misses(a, c); if (fc < f[3]) TAKE(c) else shrink = 1; }
    if (shrink) for (int j = 1; j < 4; j++) { for (int k = 0; k < 3; k++) s[3*j+k] = s[k]+.5*(s[3*j+k]-s[k]); f[j] = misses(a, s+3*j); }
  } }

/* the table of alone_depth() in decide.py, between its points: x, y: ln depth and strength; depths by strengths points. The same numbers as there */
void between(I n, const double *lnD, const double *z2, double first, const double *much, I depths, I strengths, double *restrict out) {
  double most = depths-1.001, high = strengths-1.001;
  for (I q = 0; q < n; q++) { double x = (lnD[q]-first)/.25, y = sqrt(z2[q])/.1; x = x > 0 ? x : 0; x = x < most ? x : most; y = y < high ? y : high;
    I i = (I)x, k = (I)y; x -= i; y -= k; const double *a = much+i*strengths+k, *b = a+strengths; out[q] = (1-x)*((1-y)*a[0]+y*a[1])+x*((1-y)*b[0]+y*b[1]); } }

/* beside() in decide.py: G is 0 at every place of the table that a clock touches, where the event of the place is one of `mine` (one byte for each event, the last one for no event). Only places around its orbits are looked at, one more at each end, and there the question is that of the Python: abs((t-t0+P/2) % P-P/2) < reach */
void touched(const Table *T, double P, double t0, double hours, const uint8_t *mine, I events, I j, double length, float *G) {
  for (I i = 0; i < T->curves; i++) { I c = j*T->curves+i, m = T->many[c]; if (!m) continue;
    double g = T->from[c], h = T->step[c], reach = length/48+hours/48; I next = 0;
    for (double o = floor((g-reach-t0)/P)-1; t0+o*P-reach <= g+m*h; o++) {
      I lo = (I)fmax(floor((t0+o*P-reach-g)/h)-1, 0), hi = (I)fmin(ceil((t0+o*P+reach-g)/h)+1, m-1); if (lo < next) lo = next;
      for (I k = lo; k <= hi; k++) { double x = g+h*k-t0+P/2, y = fmod(x, P); if (y < 0) y += P; int32_t v = T->id[T->at[c]+k]; if (fabs(y-P/2) < reach && mine[v < 0 ? events : v]) G[T->at[c]+k] = 0; }
      if (hi+1 > next) next = hi+1; } } }
