/* The slow loops of joint.py and explain.py in C, for processors with AVX-512 or AVX2+FMA. fast.py builds this file and calls it. Each function gives the numbers of the numpy form that stands beside it in joint.py or explain.py, and
   tests/test_fast.py holds the two against each other. Whoever changes one has to change the other.

   Not with -ffast-math, and without the vectorizer for straight-line code: gcc 15.2 with plain -O3 made one number of factor() 1e9 times too large. fast.py says which options are used.

   Everything about a star hangs on one matrix. The star is a process with a state of two numbers in each point (its value and its slope). J, the inverse covariance of all states plus the white noise, is a chain of 2x2 blocks, and J = L D L'.
   For each point `band` holds eight numbers: K (four), which leads from this point to the next one, and the inverse of D (three). `tail` holds three: if a vector has the state s when it comes to point i and nothing is added
   from there on, then s' tail s is all that it adds to x' J^-1 x from i to the end. So a dip costs only its own points. */
#include <immintrin.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#if defined(__AVX512F__) && defined(__AVX512DQ__) && defined(__AVX512BW__) && defined(__AVX512VL__) && defined(__FMA__)
#define HAS_AVX512 1
#else
#define HAS_AVX512 0
#endif

typedef int64_t I;
typedef double v1;
typedef double v2 __attribute__((vector_size(16), aligned(8), may_alias));
#if HAS_AVX512
typedef double v8 __attribute__((vector_size(64), aligned(8), may_alias));
#define ALL(x) _mm512_set1_pd(x)
#else
typedef double v4 __attribute__((vector_size(32), aligned(8), may_alias));
#define ALL4(x) _mm256_set1_pd(x)
#endif
#define ROOM(bytes) aligned_alloc(64, ((size_t)(bytes)+4095)/4096*4096+4096)
#define FMA(a, b, c) __builtin_fma(a, b, c)

#if HAS_AVX512
/* e^x of eight numbers, to the last digit or the one before: x = (k+j/16) ln 2 + r. 2^(j/16) stands in a table, and the power series of e^r is short.
   Below -600 it is e^-600, which is nothing beside anything here: numbers near 1e-308 take the processor a hundred times as long */
static inline __m512d power_of_e(__m512d x) {
  static const double root[16] __attribute__((aligned(64))) = {1.0, 1.0442737824274138, 1.0905077326652577, 1.1387886347566916, 1.189207115002721, 1.241857812073484, 1.2968395546510096, 1.3542555469368927, 1.4142135623730951, 1.4768261459394993, 1.5422108254079407, 1.6104903319492543, 1.681792830507429, 1.7562521603732995, 1.8340080864093424, 1.9152065613971474};
  static const double part[] = {1./120, 1./24, 1./6, .5, 1, 1};
  x = _mm512_max_pd(x, ALL(-600));
  __m512d k = _mm512_roundscale_pd(_mm512_mul_pd(x, ALL(16*1.4426950408889634)), _MM_FROUND_TO_NEAREST_INT|_MM_FROUND_NO_EXC), s = ALL(1./720);
  __m512d r = _mm512_fnmadd_pd(k, ALL(1.9082149292705877e-10/16), _mm512_fnmadd_pd(k, ALL(6.93147180369123816490e-01/16), x));
  __m512d two = _mm512_permutex2var_pd(_mm512_load_pd(root), _mm512_castpd_si512(_mm512_add_pd(k, ALL(6755399441055744.))), _mm512_load_pd(root+8));    /* with 1.5 2^52 added, the lowest four bits are j */
  for (int i = 0; i < 6; i++) s = _mm512_fmadd_pd(s, r, ALL(part[i]));
  return _mm512_scalef_pd(_mm512_mul_pd(two, s), _mm512_mul_pd(k, ALL(1./16)));    /* scalef takes the whole part of k/16 */
}
/* 1/sqrt(x), to the last digits */
static inline __m512d one_over_root(__m512d x) {
  __m512d y = _mm512_rsqrt14_pd(x);
  for (int i = 0; i < 2; i++) y = _mm512_mul_pd(_mm512_mul_pd(ALL(.5), y), _mm512_fnmadd_pd(_mm512_mul_pd(x, y), y, ALL(3)));
  return y;
}
#else
static inline __m256d abs4_pd(__m256d x) { return _mm256_andnot_pd(_mm256_set1_pd(-0.0), x); }
static inline double hsum4_pd(__m256d a) {
  __m128d s = _mm_add_pd(_mm256_castpd256_pd128(a), _mm256_extractf128_pd(a, 1));
  return _mm_cvtsd_f64(_mm_add_sd(s, _mm_unpackhi_pd(s, s)));
}
static inline double hsum8_pd(__m256d lo, __m256d hi) { return hsum4_pd(_mm256_add_pd(lo, hi)); }
static inline double hmax4_pd(__m256d a) {
  __m128d m = _mm_max_pd(_mm256_castpd256_pd128(a), _mm256_extractf128_pd(a, 1));
  return _mm_cvtsd_f64(_mm_max_sd(m, _mm_unpackhi_pd(m, m)));
}
static inline float hmax8_ps(__m256 a) {
  __m128 m = _mm_max_ps(_mm256_castps256_ps128(a), _mm256_extractf128_ps(a, 1));
  m = _mm_max_ps(m, _mm_movehl_ps(m, m));
  return _mm_cvtss_f32(_mm_max_ss(m, _mm_shuffle_ps(m, m, 1)));
}
static inline float hmin8_ps(__m256 a) {
  __m128 m = _mm_min_ps(_mm256_castps256_ps128(a), _mm256_extractf128_ps(a, 1));
  m = _mm_min_ps(m, _mm_movehl_ps(m, m));
  return _mm_cvtss_f32(_mm_min_ss(m, _mm_shuffle_ps(m, m, 1)));
}
static inline __m256d power_of_e4(__m256d x) {
  static const double root[16] __attribute__((aligned(64))) = {1.0, 1.0442737824274138, 1.0905077326652577, 1.1387886347566916, 1.189207115002721, 1.241857812073484, 1.2968395546510096, 1.3542555469368927, 1.4142135623730951, 1.4768261459394993, 1.5422108254079407, 1.6104903319492543, 1.681792830507429, 1.7562521603732995, 1.8340080864093424, 1.9152065613971474};
  static const double part[] = {1./120, 1./24, 1./6, .5, 1, 1};
  x = _mm256_max_pd(x, ALL4(-600));
  __m256d k = _mm256_round_pd(_mm256_mul_pd(x, ALL4(16*1.4426950408889634)), _MM_FROUND_TO_NEAREST_INT|_MM_FROUND_NO_EXC), s = ALL4(1./720);
  __m256d r = _mm256_fnmadd_pd(k, ALL4(1.9082149292705877e-10/16), _mm256_fnmadd_pd(k, ALL4(6.93147180369123816490e-01/16), x));
  __m128i ki = _mm256_cvtpd_epi32(k);
  __m128i j = _mm_and_si128(ki, _mm_set1_epi32(15));
  __m256d two = _mm256_i32gather_pd(root, j, 8);
  for (int i = 0; i < 6; i++) s = _mm256_fmadd_pd(s, r, ALL4(part[i]));
  __m128i e = _mm_add_epi32(_mm_srai_epi32(ki, 4), _mm_set1_epi32(1023));
  __m256d scale = _mm256_castsi256_pd(_mm256_slli_epi64(_mm256_cvtepi32_epi64(e), 52));
  return _mm256_mul_pd(_mm256_mul_pd(two, s), scale);
}
static inline __m256d one_over_root4(__m256d x) { return _mm256_div_pd(ALL4(1.0), _mm256_sqrt_pd(x)); }
static inline void split_exp_mant4(__m256d v, __m256d *mant, __m256d *exp_d) {
  const __m256i exp_mask = _mm256_set1_epi64x(0x7ff0000000000000LL);
  const __m256i bias_bits = _mm256_set1_epi64x(0x3ff0000000000000LL);
  const __m256i magic = _mm256_set1_epi64x(0x4330000000000000LL);
  __m256i vi = _mm256_castpd_si256(v);
  *mant = _mm256_castsi256_pd(_mm256_or_si256(_mm256_andnot_si256(exp_mask, vi), bias_bits));
  __m256i ei = _mm256_srli_epi64(_mm256_and_si256(vi, exp_mask), 52);
  *exp_d = _mm256_sub_pd(_mm256_castsi256_pd(_mm256_or_si256(ei, magic)), ALL4(4503599627370496.0 + 1023.0));
}
#endif

/* ================================================================ folding: explain.folds */

static I doublings(I n) { I l = 0; while (((I)1 << l) < n) l++; return l; }

/* strength x and weight y, two places to work in for each, how many steps up to here hold light, and the period */
typedef struct { const float *x, *y; float *bx[2], *by[2]; const int32_t *seen; I p; } Fold;

/* out = top + late moved round by m, for strength and weight. What is written past the end of a row is written again by the next row */
static inline void add_moved(const float *restrict tx, const float *restrict lx, float *restrict ox, const float *restrict ty, const float *restrict ly, float *restrict oy, I p, I m) {
  I c = p-m;
#if HAS_AVX512
  for (I i = 0; i < c; i += 16) {
    _mm512_storeu_ps(ox+i, _mm512_add_ps(_mm512_loadu_ps(tx+i), _mm512_loadu_ps(lx+m+i)));
    _mm512_storeu_ps(oy+i, _mm512_add_ps(_mm512_loadu_ps(ty+i), _mm512_loadu_ps(ly+m+i)));
  }
  for (I i = c; i < p; i += 16) {
    _mm512_storeu_ps(ox+i, _mm512_add_ps(_mm512_loadu_ps(tx+i), _mm512_loadu_ps(lx+i-c)));
    _mm512_storeu_ps(oy+i, _mm512_add_ps(_mm512_loadu_ps(ty+i), _mm512_loadu_ps(ly+i-c)));
  }
#else
  for (I i = 0; i < c; i += 8) {
    _mm256_storeu_ps(ox+i, _mm256_add_ps(_mm256_loadu_ps(tx+i), _mm256_loadu_ps(lx+m+i)));
    _mm256_storeu_ps(oy+i, _mm256_add_ps(_mm256_loadu_ps(ty+i), _mm256_loadu_ps(ly+m+i)));
  }
  for (I i = c; i < p; i += 8) {
    _mm256_storeu_ps(ox+i, _mm256_add_ps(_mm256_loadu_ps(tx+i), _mm256_loadu_ps(lx+i-c)));
    _mm256_storeu_ps(oy+i, _mm256_add_ps(_mm256_loadu_ps(ty+i), _mm256_loadu_ps(ly+i-c)));
  }
#endif
}

static inline void copy_moved(const float *restrict l, float *restrict o, I p, I m) {
  I c = p-m;
#if HAS_AVX512
  for (I i = 0; i < c; i += 16) _mm512_storeu_ps(o+i, _mm512_loadu_ps(l+m+i));
  for (I i = c; i < p; i += 16) _mm512_storeu_ps(o+i, _mm512_loadu_ps(l+i-c));
#else
  for (I i = 0; i < c; i += 8) _mm256_storeu_ps(o+i, _mm256_loadu_ps(l+m+i));
  for (I i = c; i < p; i += 8) _mm256_storeu_ps(o+i, _mm256_loadu_ps(l+i-c));
#endif
}

/* The sums of 2^level orbits from orbit b*2^level on. First all of the first half, then all of the second one, so what is worked on stays in the cache. A stretch without any light is left out: most of eight years is empty */
static int fold_block(const Fold *f, int level, I b, const float **X, const float **Y) {
  I p = f->p, from = b << level, to = (b+1) << level;
  if (f->seen[to*p] == f->seen[from*p]) return 0;
  if (!level) { *X = f->x+b*p; *Y = f->y+b*p; return 1; }
  const float *tx = 0, *ty = 0, *lx = 0, *ly = 0;
  int top = fold_block(f, level-1, 2*b, &tx, &ty), late = fold_block(f, level-1, 2*b+1, &lx, &ly);
  float *ox = f->bx[level&1]+from*p, *oy = f->by[level&1]+from*p;
  I half = (I)1 << (level-1);
  for (I j = 0; j < half; j++) for (I q = 0; q < 2; q++) {
    I o = (2*j+q)*p, m = (j+q)%p;
    if (top && late) add_moved(tx+j*p, lx+j*p, ox+o, ty+j*p, ly+j*p, oy+o, p, m);
    else if (top) { copy_moved(tx+j*p, ox+o, p, 0); copy_moved(ty+j*p, oy+o, p, 0); }
    else { copy_moved(lx+j*p, ox+o, p, m); copy_moved(ly+j*p, oy+o, p, m); }
  }
  *X = ox; *Y = oy;
  return 1;
}

static inline float exactly(float x, float y) { return y > 0 ? x/sqrtf(y) : 0; }

#if HAS_AVX512
/* x/sqrt(y), good to one part in ten million, and 0 where nothing was seen */
static inline __m512 nearly(__m512 x, __m512 y) {
  __mmask16 k = _mm512_cmp_ps_mask(y, _mm512_setzero_ps(), _CMP_GT_OQ);
  __m512 r = _mm512_maskz_rsqrt14_ps(k, y);
  r = _mm512_mul_ps(_mm512_mul_ps(_mm512_set1_ps(.5f), r), _mm512_fnmadd_ps(_mm512_mul_ps(y, r), r, _mm512_set1_ps(3.f)));
  return _mm512_maskz_mul_ps(k, x, r);
}
/* The largest x/sqrt(y) of a row and its first place, as numpy has it: roughly for all, exactly only where it can be the largest. sign -1: the smallest one, turned round */
static float largest(const float *x, const float *y, I p, float about, float sign, I *place) {
  __m512 near = _mm512_set1_ps(about-fabsf(about)*1e-6f), s = _mm512_set1_ps(sign);
  float best = -INFINITY;
  for (I j = 0; j < p; j += 16) {
    __mmask16 k = _mm512_cmp_ps_mask(_mm512_mul_ps(s, nearly(_mm512_loadu_ps(x+j), _mm512_loadu_ps(y+j))), near, _CMP_GE_OQ);
    if (p-j < 16) k &= (1u << (p-j))-1;
    while (k) { I i = j+__builtin_ctz(k); k &= k-1; float z = sign*exactly(x[i], y[i]); if (z > best) { best = z; *place = i; } }
  }
  return best;
}
#else
static inline __m256 nearly8(__m256 x, __m256 y) {
  __m256 mask = _mm256_cmp_ps(y, _mm256_setzero_ps(), _CMP_GT_OQ);
  __m256 yp = _mm256_and_ps(mask, y);
  __m256 r = _mm256_and_ps(mask, _mm256_rsqrt_ps(_mm256_blendv_ps(_mm256_set1_ps(1.f), yp, mask)));
  r = _mm256_mul_ps(_mm256_mul_ps(_mm256_set1_ps(.5f), r), _mm256_fnmadd_ps(_mm256_mul_ps(yp, r), r, _mm256_set1_ps(3.f)));
  return _mm256_and_ps(mask, _mm256_mul_ps(x, r));
}
static float largest(const float *x, const float *y, I p, float about, float sign, I *place) {
  __m256 near = _mm256_set1_ps(about-fabsf(about)*1e-6f), s = _mm256_set1_ps(sign);
  float best = -INFINITY;
  for (I j = 0; j < p; j += 8) {
    unsigned k = (unsigned)_mm256_movemask_ps(_mm256_cmp_ps(_mm256_mul_ps(s, nearly8(_mm256_loadu_ps(x+j), _mm256_loadu_ps(y+j))), near, _CMP_GE_OQ));
    if (p-j < 8) k &= (1u << (p-j))-1;
    while (k) { I i = j+__builtin_ctz(k); k &= k-1; float z = sign*exactly(x[i], y[i]); if (z > best) { best = z; *place = i; } }
  }
  return best;
}
#endif

typedef struct { float z; I row, at; } Row;

/* Can any fold of a period be as strong as asked? (sum of x)^2/(sum of y) is at most the sum of x^2/y over the cells with x > 0 (Cauchy and Schwarz). Row d moves orbit m by moved(d, m) steps, which never falls with d, so for a phase and some rows side by side
   the best cell within reach is taken from each orbit, and their sum is a bound. First for all rows at once, one pass over the light; where that is not enough, for each half of the rows, and so on down to one row, whose own sum is asked.
   best[l]: the largest x^2/y in 2^l steps from each one on, up to all 2^REACH: so far the last of as many orbits can move */
#define REACH 8
typedef struct { const float *x, *y; float *best[REACH+1]; const uint8_t *move; const int32_t *orbit; I p, orbits, left; double need; } Reach;    /* move: rows by orbits. left: how many cells may still be looked at. Folding is quicker beyond that */
static inline float within(const Reach *r, I m, I from, I to) {
  I p = r->p; const float *b; if (from >= p) { from -= p; to -= p; }
  if (to >= p) { float u = within(r, m, from, p-1), v = within(r, m, 0, to-p); return u > v ? u : v; }
  int l = 63-__builtin_clzll(to-from+1); b = r->best[l]+m*p; float u = b[from], v = b[to+1-((I)1 << l)]; return u > v ? u : v;
}
static int reached(Reach *r, I at, I d0, I d1) {
  const uint8_t *a = r->move+((I)d0 << REACH), *b = r->move+((I)d1 << REACH);
  if ((r->left -= r->orbits) < 0) return 1;
  if (d0 == d1) { double x = 0, y = 0; for (I k = 0; k < r->orbits; k++) { I m = r->orbit[k], i = at+a[m]; i = m*r->p+(i >= r->p ? i-r->p : i); x += r->x[i]; y += r->y[i]; } return x > 0 && x*x*1.001 >= r->need*y; }    /* the thousandth is for the seven digits of the sums */
  double sum = 0; for (I k = 0; k < r->orbits; k++) { I m = r->orbit[k]; sum += within(r, m, at+a[m], at+b[m]); }
  if (sum*1.001 < r->need) return 0;
  I half = (d0+d1)/2; return reached(r, at, d0, half) || reached(r, at, half+1, d1);
}
/* the same for all phases at once, as long as many are left */
static inline void add_best(float *restrict sum, const float *u, const float *v, I many) {
#if HAS_AVX512
  for (I j = 0; j < many; j += 16) _mm512_storeu_ps(sum+j, _mm512_add_ps(_mm512_loadu_ps(sum+j), _mm512_maskz_max_ps(many-j > 15 ? 0xffff : (1u << (many-j))-1, _mm512_loadu_ps(u+j), _mm512_loadu_ps(v+j))));
#else
  I j = 0;
  for (; j+8 <= many; j += 8) _mm256_storeu_ps(sum+j, _mm256_add_ps(_mm256_loadu_ps(sum+j), _mm256_max_ps(_mm256_loadu_ps(u+j), _mm256_loadu_ps(v+j))));
  for (; j < many; j++) sum[j] += u[j] > v[j] ? u[j] : v[j];
#endif
}
static int in_reach(Reach *r, I d0, I d1, float *sum) {
  const uint8_t *a = r->move+(d0 << REACH), *b = r->move+(d1 << REACH); I p = r->p, many = 0;
  if ((r->left -= r->orbits*(p/16+1)) < 0) return 1;
  memset(sum, 0, (p+16)*4);
  for (I k = 0; k < r->orbits; k++) {
    I m = r->orbit[k], from = a[m], to = b[m], l = 63-__builtin_clzll(to-from+1), over = to+1-((I)1 << l); const float *u = r->best[l]+m*p;
    add_best(sum, u+from, u+over, p-to);
    for (I j = p-to; j < p-from; j++) sum[j] += within(r, m, j+from, j+to);
    if (from) add_best(sum+p-from, u, u+over-from, from);
  }
#if HAS_AVX512
  __m512 need = _mm512_set1_ps((float)(r->need*.999));
#define MAY(j) ((__mmask16)(_mm512_cmp_ps_mask(_mm512_loadu_ps(sum+(j)), need, _CMP_GE_OQ) & (p-(j) < 16 ? (1u << (p-(j)))-1 : 0xffff)))
  for (I j = 0; j < p; j += 16) many += __builtin_popcount(MAY(j));
  if (!many) return 0;
  if (d0 < d1 && many > p/64) { I half = (d0+d1)/2; return in_reach(r, d0, half, sum) || in_reach(r, half+1, d1, sum); }
  for (I j = 0; j < p; j += 16) for (__mmask16 k = MAY(j); k; k &= k-1) if (reached(r, j+__builtin_ctz(k), d0, d1)) return 1;
#undef MAY
#else
  __m256 need = _mm256_set1_ps((float)(r->need*.999));
#define MAY8(j) ((unsigned)_mm256_movemask_ps(_mm256_cmp_ps(_mm256_loadu_ps(sum+(j)), need, _CMP_GE_OQ)) & (p-(j) < 8 ? (1u << (p-(j)))-1 : 0xffu))
  for (I j = 0; j < p; j += 8) many += __builtin_popcount(MAY8(j));
  if (!many) return 0;
  if (d0 < d1 && many > p/64) { I half = (d0+d1)/2; return in_reach(r, d0, half, sum) || in_reach(r, half+1, d1, sum); }
  for (I j = 0; j < p; j += 8) for (unsigned k = MAY8(j); k; k &= k-1) if (reached(r, j+__builtin_ctz(k), d0, d1)) return 1;
#undef MAY8
#endif
  return 0;
}

/* explain.folds. x, y: strength and weight in each step. out: `most` times (sigma, row, phase, how many rows) for each of the periods; how many there are of each stands in `many`.
   need: if it is given, a period that has nowhere this many sigma may be left out, and then nothing is said of brightenings */
void folds(const float *x0, const float *y0, I n, const int32_t *periods, I np, I most, const double *need, double *out, int32_t *many, double *up) {
  I room = 0;
  if (np < 1) { *up = 0; return; }    /* no period to try: the room is as large as the periods ask for */
  for (I i = 0; i < np; i++) { I m = ((I)1 << doublings((n+periods[i]-1)/periods[i]))*periods[i]; if (m > room) room = m; }
  room += 128;
  float *work = ROOM(room*4*6), *x = work, *y = work+room;
  int32_t *seen = ROOM((room+1)*4);
  memset(work, 0, room*8); memcpy(x, x0, n*4); memcpy(y, y0, n*4);
  seen[0] = 0;
  for (I i = 0; i < room; i++) seen[i+1] = seen[i]+(y[i] != 0);
  Fold f = {x, y, {work+2*room, work+3*room}, {work+4*room, work+5*room}, seen, 0};
  Row *top = malloc(sizeof(Row)*(most+1));
  float strongest = 0, *held = 0, *sum = 0;
  Reach r = {x, y}; uint8_t *move = 0; int32_t orbit[1 << REACH]; int moves = -1;
  if (need) {
    I wide = room+(1 << REACH)+16; held = ROOM(wide*4*(REACH+1)); sum = ROOM((room+32)*4); move = malloc((size_t)1 << 2*REACH); r.move = move;
    memset(held, 0, wide*4*(REACH+1)); for (int l = 0; l <= REACH; l++) r.best[l] = held+l*wide;
    for (I i = 0; i < n; i++) r.best[0][i] = x[i] > 0 && y[i] > 0 ? x[i]*x[i]/y[i] : 0;
    for (int l = 1; l <= REACH; l++) { I half = (I)1 << (l-1); const float *a = r.best[l-1]; float *b = r.best[l]; for (I i = 0; i < room; i++) b[i] = a[i] > a[i+half] ? a[i] : a[i+half]; }
  }
  for (I i = 0; i < np; i++) {
    I p = f.p = periods[i], level = doublings((n+p-1)/p), rows = (I)1 << level, have = 0;
    if (need && level <= REACH && rows <= p) {
      if (moves != level) { moves = (int)level; for (I d = 0; d < rows; d++) for (I m = 0; m < rows; m++) { I by = 0, e = d; for (I l = level; l > 0; l--) { if (m >> (l-1) & 1) by += (e+1) >> 1; e >>= 1; } move[(d << REACH)+m] = (uint8_t)by; } }    /* as fold_block() moves them */
      r.p = p; r.need = need[i]*need[i]; r.orbit = orbit; r.orbits = 0; r.left = rows*(p/16+1)*(level+4);    /* half of what folding takes */
      for (I m = 0; m < rows; m++) if (seen[(m+1)*p] > seen[m*p]) orbit[r.orbits++] = (int32_t)m;
      if (r.orbits < 24 && !in_reach(&r, 0, rows-1, sum)) { many[i] = 0; continue; }    /* with more orbits the bound is nearly always too large (toi1669: 95 of 100 periods with 24 to 27 orbits) */
    }
    const float *X = 0, *Y = 0;
    int any = fold_block(&f, level, 0, &X, &Y);
#if HAS_AVX512
    __mmask16 last = p%16 ? (1u << (p%16))-1 : 0xffff;
#endif
    for (I r = 0; r < rows; r++) {
      if (!any) { if (have < most) top[have++] = (Row){0, r, 0}; continue; }
      const float *s = X+r*p, *w = Y+r*p;
#if HAS_AVX512
      __m512 high = _mm512_set1_ps(-INFINITY), low = _mm512_set1_ps(INFINITY);
      for (I j = 0; j < p; j += 16) {
        __mmask16 k = p-j > 16 ? 0xffff : last;
        __m512 z = nearly(_mm512_loadu_ps(s+j), _mm512_loadu_ps(w+j));
        high = _mm512_mask_max_ps(high, k, high, z); low = _mm512_mask_min_ps(low, k, low, z);
      }
      float h = _mm512_reduce_max_ps(high), l = -_mm512_reduce_min_ps(low);
#else
      __m256 high = _mm256_set1_ps(-INFINITY), low = _mm256_set1_ps(INFINITY);
      I j = 0;
      for (; j+8 <= p; j += 8) {
        __m256 z = nearly8(_mm256_loadu_ps(s+j), _mm256_loadu_ps(w+j));
        high = _mm256_max_ps(high, z); low = _mm256_min_ps(low, z);
      }
      float h = hmax8_ps(high), l = -hmin8_ps(low);
      for (; j < p; j++) {
        float z = exactly(s[j], w[j]);
        if (z > h) h = z;
        if (-z > l) l = -z;
      }
#endif
      I at = 0;
      if (l > strongest*(1-1e-6f)) { float z = largest(s, w, p, l, -1, &at); if (z > strongest) strongest = z; }
      if (have < most || h > top[most-1].z-fabsf(top[most-1].z)*1e-6f) {
        at = 0;
        float z = largest(s, w, p, h, 1, &at);
        if (have == most && !(z > top[most-1].z)) continue;    /* of two that are equal the first row stays */
        I j = have < most ? have++ : most-1;
        while (j > 0 && top[j-1].z < z) { top[j] = top[j-1]; j--; }
        top[j] = (Row){z, r, at};
      }
    }
    many[i] = (int32_t)have;
    for (I j = 0; j < have; j++) { double *o = out+4*(i*most+j); o[0] = top[j].z; o[1] = top[j].row; o[2] = top[j].at; o[3] = rows; }
  }
  *up = strongest;
  free(top); free(work); free(seen); free(held); free(sum); free(move);
}

/* ================================================================ the star: joint.Star */

/* From one point to the next, for x = sqrt(3) dt/tau and in units of a^2: the covariance (q0, q1, q2) of what is new, and e = exp(-x). With T, the sum of z^k/k! from k = 3 on, and z = 2x:
   q0 = exp(-z) T, q1 = exp(-z) z^2/2, q2 = exp(-z) (2z+T). So no number is the small difference of two large ones */
#if HAS_AVX512
static inline void one_step(__m512d x, __m512d *e, __m512d *q0, __m512d *q1, __m512d *q2) {
  __m512d z = _mm512_add_pd(x, x), one = ALL(1), a = one, b = one;
  *e = power_of_e(_mm512_sub_pd(_mm512_setzero_pd(), x));
  __m512d ez = _mm512_mul_pd(*e, *e), h = _mm512_mul_pd(_mm512_mul_pd(z, z), ALL(.5));
  *q1 = _mm512_mul_pd(ez, h);
  __mmask8 small = _mm512_cmp_pd_mask(z, one, _CMP_LT_OQ);
  if (small) {
    static const double part[] = {1./20, 1./19, 1./18, 1./17, 1./16, 1./15, 1./14, 1./13, 1./12, 1./11, 1./10, 1./9, 1./8, 1./7, 1./6, 1./5, 1./4};
    __m512d s = one;
    for (int i = 0; i < 17; i++) s = _mm512_fmadd_pd(_mm512_mul_pd(z, ALL(part[i])), s, one);
    __m512d T = _mm512_mul_pd(_mm512_mul_pd(h, _mm512_mul_pd(z, ALL(1./3))), s);
    a = _mm512_mul_pd(ez, T); b = _mm512_mul_pd(ez, _mm512_add_pd(_mm512_add_pd(z, z), T));
  }
  if (small != 0xff) {
    __m512d c = _mm512_fnmadd_pd(ez, _mm512_add_pd(_mm512_add_pd(one, z), h), one), d = _mm512_fmadd_pd(ez, _mm512_sub_pd(_mm512_sub_pd(z, h), one), one);
    a = _mm512_mask_blend_pd(small, c, a); b = _mm512_mask_blend_pd(small, d, b);
  }
  *q0 = a; *q2 = b;
}

/* e, x, q0, q1, q2 for all steps of a light curve, n+8 numbers each */
static double *steps(const double *t, I n, double tau) {
  double *b = ROOM(8*(n+8)*5), f = sqrt(3)/tau;
  for (I i = 0; i < n-1; i += 8) {
    __mmask8 k = n-1-i >= 8 ? 0xff : (1u << (n-1-i))-1;
    __m512d d = _mm512_sub_pd(_mm512_maskz_loadu_pd(k, t+i+1), _mm512_maskz_loadu_pd(k, t+i)), x = _mm512_mul_pd(ALL(f), _mm512_max_pd(d, ALL(1e-6))), e, q0, q1, q2;
    one_step(x, &e, &q0, &q1, &q2);
    _mm512_storeu_pd(b+i, e); _mm512_storeu_pd(b+(n+8)+i, x); _mm512_storeu_pd(b+2*(n+8)+i, q0); _mm512_storeu_pd(b+3*(n+8)+i, q1); _mm512_storeu_pd(b+4*(n+8)+i, q2);
  }
  return b;
}
#else
static inline void one_step4(__m256d x, __m256d *e, __m256d *q0, __m256d *q1, __m256d *q2) {
  __m256d z = _mm256_add_pd(x, x), one = ALL4(1), a = one, b = one;
  *e = power_of_e4(_mm256_sub_pd(_mm256_setzero_pd(), x));
  __m256d ez = _mm256_mul_pd(*e, *e), h = _mm256_mul_pd(_mm256_mul_pd(z, z), ALL4(.5));
  *q1 = _mm256_mul_pd(ez, h);
  __m256d smask = _mm256_cmp_pd(z, one, _CMP_LT_OQ);
  int small = _mm256_movemask_pd(smask);
  if (small) {
    static const double part[] = {1./20, 1./19, 1./18, 1./17, 1./16, 1./15, 1./14, 1./13, 1./12, 1./11, 1./10, 1./9, 1./8, 1./7, 1./6, 1./5, 1./4};
    __m256d s = one;
    for (int i = 0; i < 17; i++) s = _mm256_fmadd_pd(_mm256_mul_pd(z, ALL4(part[i])), s, one);
    __m256d T = _mm256_mul_pd(_mm256_mul_pd(h, _mm256_mul_pd(z, ALL4(1./3))), s);
    a = _mm256_mul_pd(ez, T); b = _mm256_mul_pd(ez, _mm256_add_pd(_mm256_add_pd(z, z), T));
  }
  if (small != 0xf) {
    __m256d c = _mm256_fnmadd_pd(ez, _mm256_add_pd(_mm256_add_pd(one, z), h), one), d = _mm256_fmadd_pd(ez, _mm256_sub_pd(_mm256_sub_pd(z, h), one), one);
    a = _mm256_blendv_pd(c, a, smask); b = _mm256_blendv_pd(d, b, smask);
  }
  *q0 = a; *q2 = b;
}

static double *steps(const double *t, I n, double tau) {
  double *b = ROOM(8*(n+8)*5), f = sqrt(3)/tau;
  for (I i = 0; i < n-1; i += 4) {
    __m256d d;
    if (n-1-i >= 4) d = _mm256_sub_pd(_mm256_loadu_pd(t+i+1), _mm256_loadu_pd(t+i));
    else {
      double dt[4] = {0, 0, 0, 0};
      for (I j = 0; j < n-1-i; j++) dt[j] = t[i+j+1]-t[i+j];
      d = _mm256_loadu_pd(dt);
    }
    __m256d x = _mm256_mul_pd(ALL4(f), _mm256_max_pd(d, ALL4(1e-6))), e, q0, q1, q2;
    one_step4(x, &e, &q0, &q1, &q2);
    _mm256_storeu_pd(b+i, e); _mm256_storeu_pd(b+(n+8)+i, x); _mm256_storeu_pd(b+2*(n+8)+i, q0); _mm256_storeu_pd(b+3*(n+8)+i, q1); _mm256_storeu_pd(b+4*(n+8)+i, q2);
  }
  return b;
}
#endif

/* a product of many numbers, as fraction and power of two, because one logarithm is quicker than ten thousand */
typedef struct { double x; I power; } Product;
static inline void times(Product *p, double v) { p->x *= v; if (p->x < 1e-150 || p->x > 1e150) { int k; p->x = frexp(p->x, &k); p->power += k; } }
static double logarithm(Product p) { return log(p.x)+(double)p.power*M_LN2; }

/* J = L D L' of a star with these (amplitude, days, white error). 1 if it is not positive, as cholesky_banded would say it */
static int factor(const double *t, I n, const double *pars, double *band, double *tail, double *logdet) {
  double a2 = pars[0]*pars[0], w = 1/(pars[2]*pars[2]), *b = steps(t, n, pars[1]), p00 = 1/a2, p01 = 0, p11 = 1/a2;
  Product blocks = {1, 0}, news = {1, 0};
  int bad = 0;
  for (I i = 0; i < n; i++) {
    double B00 = 0, B01 = 0, B10 = 0, B11 = 0, r0 = 0, r1 = 0, r2 = 0;
    if (i < n-1) {
      double e = b[i], x = b[(n+8)+i], q0 = b[2*(n+8)+i], q1 = b[3*(n+8)+i], q2 = b[4*(n+8)+i], A00 = e*(1+x), A01 = e*x, A10 = -e*x, A11 = e*(1-x), det = q0*q2-q1*q1, r = 1/(a2*det);
      times(&news, det);
      r0 = q2*r; r1 = -q1*r; r2 = q0*r;
      B00 = -(A00*r0+A10*r1); B01 = -(A00*r1+A10*r2); B10 = -(A01*r0+A11*r1); B11 = -(A01*r1+A11*r2);    /* -A' Q^-1, the block beside the diagonal */
      p00 -= B00*A00+B01*A10; p01 -= B00*A01+B01*A11; p11 -= B10*A01+B11*A11;
    }
    p00 += w;
    double det = p00*p11-p01*p01, one = 1/det, d0 = p11*one, d1 = -p01*one, d2 = p00*one, *c = band+8*i;
    if (!(det > 0) || !(p00 > 0)) bad = 1;
    times(&blocks, det);
    c[0] = d0*B00+d1*B10; c[1] = d0*B01+d1*B11; c[2] = d1*B00+d2*B10; c[3] = d1*B01+d2*B11; c[4] = d0; c[5] = d1; c[6] = d2; c[7] = 0;
    p00 = r0-(B00*c[0]+B10*c[2]); p01 = r1-(B00*c[1]+B10*c[3]); p11 = r2-(B01*c[1]+B11*c[3]);
  }
  double T0 = 0, T1 = 0, T2 = 0;
  tail[4*n] = tail[4*n+1] = tail[4*n+2] = tail[4*n+3] = 0;
  for (I i = n-1; i >= 0; i--) {
    double *c = band+8*i, a0 = c[0]*T0+c[1]*T1, a1 = c[0]*T1+c[1]*T2, b0 = c[2]*T0+c[3]*T1, b1 = c[2]*T1+c[3]*T2;
    T0 = c[4]+a0*c[0]+a1*c[1]; T1 = c[5]+a0*c[2]+a1*c[3]; T2 = c[6]+b0*c[2]+b1*c[3];
    tail[4*i] = T0; tail[4*i+1] = T1; tail[4*i+2] = T2; tail[4*i+3] = 0;
  }
  *logdet = logarithm(blocks)+logarithm(news)+(double)(n-1)*2*log(a2)+2*log(a2)+2*(double)n*log(pars[2]);
  free(b);
  return bad || !isfinite(*logdet);
}

/* C^-1 x for G times as many columns as V holds. lo..hi: where x is not zero. With `short_`, what has died away to 1e-20 of the largest is zero, and from..to is what is left */
#define SOLVER(NAME, V, G, MA, LARGEST) \
static void NAME(const double *band, I n, double w, const V *restrict in, V *restrict out, V *restrict work, I lo, I hi, int short_, I *from, I *to) { \
  V p[G], q[G]; double peak = 0; I end = n, begin = 0; \
  for (int g = 0; g < G; g++) p[g] = q[g] = (V){0}; \
  for (I i = lo; i < n; i++) { \
    const double *k = band+8*(i > lo ? i-1 : i); \
    for (int g = 0; g < G; g++) { \
      V u = {0}, v = {0}; \
      if (i > lo) { u = -MA(k[2], q[g], k[0]*p[g]); v = -MA(k[3], q[g], k[1]*p[g]); } \
      if (i < hi) u += w*in[i*G+g]; \
      p[g] = u; q[g] = v; work[2*(i*G+g)] = u; work[2*(i*G+g)+1] = v; \
    } \
    if (short_ && (i&31) == 31) { double b = 0; for (int g = 0; g < G; g++) b = fmax(b, LARGEST(p[g], q[g])); if (b > peak) peak = b; else if (i >= hi && b < 1e-20*peak) { end = i+1; break; } } \
  } \
  for (int g = 0; g < G; g++) p[g] = q[g] = (V){0}; \
  peak = 0; \
  for (I i = end-1; i >= 0; i--) { \
    const double *k = band+8*i; \
    for (int g = 0; g < G; g++) { \
      V u = -MA(k[1], q[g], k[0]*p[g]), v = -MA(k[3], q[g], k[2]*p[g]); \
      if (i >= lo) { V a = work[2*(i*G+g)], b = work[2*(i*G+g)+1]; u = MA(k[4], a, MA(k[5], b, u)); v = MA(k[5], a, MA(k[6], b, v)); } \
      p[g] = u; q[g] = v; \
      out[i*G+g] = i >= lo && i < hi ? w*(in[i*G+g]-u) : -w*u; \
    } \
    if (short_ && !(i&31)) { double b = 0; for (int g = 0; g < G; g++) b = fmax(b, LARGEST(p[g], q[g])); if (b > peak) peak = b; else if (i < lo && b < 1e-20*peak) { begin = i; break; } } \
  } \
  *from = begin; *to = end; \
}
static inline v2 fma2(double a, v2 b, v2 c) { return (v2)_mm_fmadd_pd(_mm_set1_pd(a), (__m128d)b, (__m128d)c); }
static inline double largest1(v1 a, v1 b) { return fmax(fabs(a), fabs(b)); }
static inline double largest2(v2 a, v2 b) { return fmax(largest1(a[0], a[1]), largest1(b[0], b[1])); }
SOLVER(solve_1, v1, 1, FMA, largest1)
SOLVER(solve_2, v2, 1, fma2, largest2)
#if HAS_AVX512
static inline v8 fma8(double a, v8 b, v8 c) { return (v8)_mm512_fmadd_pd(ALL(a), (__m512d)b, (__m512d)c); }
static inline double largest8(v8 a, v8 b) { return _mm512_reduce_max_pd(_mm512_max_pd(_mm512_abs_pd((__m512d)a), _mm512_abs_pd((__m512d)b))); }
SOLVER(solve_8, v8, 1, fma8, largest8)
SOLVER(solve_16, v8, 2, fma8, largest8)
#else
static inline v4 fma4(double a, v4 b, v4 c) { return (v4)_mm256_fmadd_pd(ALL4(a), (__m256d)b, (__m256d)c); }
static inline double largest4(v4 a, v4 b) { return hmax4_pd(_mm256_max_pd(abs4_pd((__m256d)a), abs4_pd((__m256d)b))); }
SOLVER(solve_8, v4, 2, fma4, largest4)
SOLVER(solve_16, v4, 4, fma4, largest4)
#endif

/* joint.Star.raw: z = C^-1 x, x with m columns */
void raw(const double *band, I n, double w, const double *x, I m, double *z) {
  I a, b;
  double *work = ROOM(8*n*2*16);
  if (m == 1) solve_1(band, n, w, x, z, work, 0, n, 0, &a, &b);
  else if (m == 2) solve_2(band, n, w, (const void *)x, (void *)z, (void *)work, 0, n, 0, &a, &b);
  else {
    double *in = ROOM(8*n*16), *out = ROOM(8*n*16);
    for (I g = 0; g < m; g += 16) {
      I c = m-g < 16 ? m-g : 16, wide = c > 8 ? 16 : 8, lo = n, hi = 0;
      for (I i = 0; i < n; i++) for (I j = 0; j < wide; j++) { double v = in[i*wide+j] = j < c ? x[i*m+g+j] : 0; if (v != 0) { if (lo == n) lo = i; hi = i+1; } }
      a = b = 0;
      if (hi) (wide == 16 ? solve_16 : solve_8)(band, n, w, (const void *)in, (void *)out, (void *)work, lo, hi, 1, &a, &b);
      for (I i = 0; i < n; i++) { if (i < a || i >= b) memset(z+i*m+g, 0, 8*c); else memcpy(z+i*m+g, out+i*wide, 8*c); }
    }
    free(in); free(out);
  }
  free(work);
}

/* Takes offset and slope off a solution with m columns: z - solved (inner (free' z)) */
void beside_line(I n, const double *line, const double *solved, const double *inner, I m, double *z) {
  double *f = calloc(4*m, 8), *c = f+2*m;
  for (I i = 0; i < n; i++) for (I j = 0; j < m; j++) { f[j] += z[i*m+j]; f[m+j] += line[2*i+1]*z[i*m+j]; }
  for (I j = 0; j < m; j++) { c[j] = inner[0]*f[j]+inner[1]*f[m+j]; c[m+j] = inner[2]*f[j]+inner[3]*f[m+j]; }
  for (I i = 0; i < n; i++) for (I j = 0; j < m; j++) z[i*m+j] -= solved[2*i]*c[j]+solved[2*i+1]*c[m+j];
  free(f);
}

/* joint.Star.__init__. pars: amplitude, days, white error. line, solved: n x 2, inner: 2 x 2 */
int star(const double *t, I n, const double *pars, double *band, double *tail, double *line, double *solved, double *inner, double *logdet) {
  if (factor(t, n, pars, band, tail, logdet)) return 1;
  double mean = 0, low = t[0], high = t[0];
  for (I i = 0; i < n; i++) { mean += t[i]-t[0]; if (t[i] < low) low = t[i]; if (t[i] > high) high = t[i]; }
  mean = mean/(double)n+t[0];
  double wide = high-low > 1e-9 ? high-low : 1e-9, a = 0, b = 0, c = 0, d = 0;
  for (I i = 0; i < n; i++) { line[2*i] = 1; line[2*i+1] = (t[i]-mean)/wide; }
  raw(band, n, 1/(pars[2]*pars[2]), line, 2, solved);
  for (I i = 0; i < n; i++) { a += solved[2*i]; b += solved[2*i+1]; c += line[2*i+1]*solved[2*i]; d += line[2*i+1]*solved[2*i+1]; }
  double det = a*d-b*c;
  inner[0] = d/det; inner[1] = -b/det; inner[2] = -c/det; inner[3] = a/det;
  return 0;
}

/* ================================================================ dips with edges: joint.dips_of and joint.comb_of */

static inline double ramp(double u, double e) { return u <= -e/2 ? 0 : u >= e/2 ? u : (u+e/2)*(u+e/2)/(2*e); }
static I first_at(const double *t, I lo, I hi, double x) { while (lo < hi) { I m = (lo+hi)/2; if (t[m] < x) lo = m+1; else hi = m; } return lo; }
static inline double form(const double *T, double a, double b) { return T[0]*a*a+2*T[1]*a*b+T[2]*b*b; }

/* Dips one after the other: the state that comes to the next point, and the sums so far */
typedef struct { double u, v, squares, forms, bottom0, bottom1, top; } Sum;

/* one dip, points lo..: adds up m^2, the part of the star, m' solved and m' q */
static inline I one_dip(const double *t, I lo, I n, const double *band, const double *solved, double w, const double *q, double middle, double last, double days, double edge, double cad, Sum *s) {
  double wide = edge*days;
  for (; lo < n && t[lo] <= last; lo++) {
    double u = fabs(t[lo]-middle), m = (ramp(days/2-u, cad)-ramp(days/2-wide-u, cad))/wide, a = s->u+w*m, b = s->v;
    const double *c = band+8*lo;
    s->squares += m*m; s->forms += c[4]*a*a+2*c[5]*a*b+c[6]*b*b; s->bottom0 += m*solved[2*lo]; s->bottom1 += m*solved[2*lo+1]; s->top += m*q[lo];
    s->u = -(c[0]*a+c[2]*b); s->v = -(c[1]*a+c[3]*b);
  }
  return lo;
}
static inline double weight(const Sum *s, double w, const double *inner) {
  return w*s->squares-s->forms-(s->bottom0*(inner[0]*s->bottom0+inner[1]*s->bottom1)+s->bottom1*(inner[2]*s->bottom0+inner[3]*s->bottom1));
}

#if HAS_AVX512
/* one_dip() for eight dips side by side, each with its own points lo ... hi-1: the same steps in the same order, so the same numbers to the last digit. Where the dips lie close to each other every point is read once for all of them */
static inline __m512d ramps(__m512d u, __m512d half, __m512d two) {
  __mmask8 up = _mm512_cmp_pd_mask(u, half, _CMP_GE_OQ), in = _mm512_cmp_pd_mask(u, _mm512_sub_pd(_mm512_setzero_pd(), half), _CMP_GT_OQ) & ~up;
  __m512d x = _mm512_maskz_mov_pd(up, u);
  if (in) { __m512d y = _mm512_add_pd(u, half); x = _mm512_mask_div_pd(x, in, _mm512_mul_pd(y, y), two); }
  return x;
}
static void eight_dips(const double *t, const double *band, const double *solved, double w, const double *q, const double *middles, const I *lo, const I *hi, I first, I last, double days, double edge, double cad, Sum *s) {
  double wide = edge*days;
  __m512d mid = _mm512_loadu_pd(middles), half = ALL(cad/2), two = ALL(2*cad), out = ALL(days/2), in = ALL(days/2-wide), over = ALL(wide), W = ALL(w), none = _mm512_setzero_pd();
  __m512d u = none, v = none, squares = none, forms = none, bottom0 = none, bottom1 = none, top = none;
  __m512i a0 = _mm512_loadu_si512(lo), a1 = _mm512_loadu_si512(hi);
  for (I i = first; i < last; i++) {
    __mmask8 k = _mm512_cmple_epi64_mask(a0, _mm512_set1_epi64(i)) & _mm512_cmpgt_epi64_mask(a1, _mm512_set1_epi64(i));
    if (!k) continue;
    __m512d x = _mm512_abs_pd(_mm512_sub_pd(ALL(t[i]), mid)), m = _mm512_div_pd(_mm512_sub_pd(ramps(_mm512_sub_pd(out, x), half, two), ramps(_mm512_sub_pd(in, x), half, two)), over);
    __m512d a = _mm512_add_pd(u, _mm512_mul_pd(W, m)), b = v;
    const double *c = band+8*i;
    __m512d form = _mm512_add_pd(_mm512_add_pd(_mm512_mul_pd(_mm512_mul_pd(ALL(c[4]), a), a), _mm512_mul_pd(_mm512_mul_pd(ALL(2*c[5]), a), b)), _mm512_mul_pd(_mm512_mul_pd(ALL(c[6]), b), b));
    squares = _mm512_mask_add_pd(squares, k, squares, _mm512_mul_pd(m, m)); forms = _mm512_mask_add_pd(forms, k, forms, form);
    bottom0 = _mm512_mask_add_pd(bottom0, k, bottom0, _mm512_mul_pd(m, ALL(solved[2*i]))); bottom1 = _mm512_mask_add_pd(bottom1, k, bottom1, _mm512_mul_pd(m, ALL(solved[2*i+1]))); top = _mm512_mask_add_pd(top, k, top, _mm512_mul_pd(m, ALL(q[i])));
    u = _mm512_mask_sub_pd(u, k, none, _mm512_add_pd(_mm512_mul_pd(ALL(c[0]), a), _mm512_mul_pd(ALL(c[2]), b))); v = _mm512_mask_sub_pd(v, k, none, _mm512_add_pd(_mm512_mul_pd(ALL(c[1]), a), _mm512_mul_pd(ALL(c[3]), b)));
  }
  double all[7][8]; _mm512_storeu_pd(all[0], u); _mm512_storeu_pd(all[1], v); _mm512_storeu_pd(all[2], squares); _mm512_storeu_pd(all[3], forms); _mm512_storeu_pd(all[4], bottom0); _mm512_storeu_pd(all[5], bottom1); _mm512_storeu_pd(all[6], top);
  for (int j = 0; j < 8; j++) s[j] = (Sum){all[0][j], all[1][j], all[2][j], all[3][j], all[4][j], all[5][j], all[6][j]};
}
#else
static inline __m256d ramps4(__m256d u, __m256d half, __m256d two) {
  __m256d up = _mm256_cmp_pd(u, half, _CMP_GE_OQ);
  __m256d in = _mm256_andnot_pd(up, _mm256_cmp_pd(u, _mm256_sub_pd(_mm256_setzero_pd(), half), _CMP_GT_OQ));
  __m256d x = _mm256_and_pd(up, u);
  if (_mm256_movemask_pd(in)) {
    __m256d y = _mm256_add_pd(u, half);
    x = _mm256_blendv_pd(x, _mm256_div_pd(_mm256_mul_pd(y, y), two), in);
  }
  return x;
}
static void eight_dips(const double *t, const double *band, const double *solved, double w, const double *q, const double *middles, const I *lo, const I *hi, I first, I last, double days, double edge, double cad, Sum *s) {
  double wide = edge*days;
  __m256d half = ALL4(cad/2), two = ALL4(2*cad), out = ALL4(days/2), in = ALL4(days/2-wide), over = ALL4(wide), W = ALL4(w), none = _mm256_setzero_pd();
  for (int h = 0; h < 2; h++) {
    __m256d mid = _mm256_loadu_pd(middles+4*h);
    __m256d u = none, v = none, squares = none, forms = none, bottom0 = none, bottom1 = none, top = none;
    __m256i a0 = _mm256_loadu_si256((const __m256i *)(lo+4*h)), a1 = _mm256_loadu_si256((const __m256i *)(hi+4*h));
    I f0 = last, l0 = first;
    for (int j = 0; j < 4; j++) { if (lo[4*h+j] < f0) f0 = lo[4*h+j]; if (hi[4*h+j] > l0) l0 = hi[4*h+j]; }
    for (I i = f0; i < l0; i++) {
      __m256d k = _mm256_castsi256_pd(_mm256_and_si256(_mm256_cmpgt_epi64(_mm256_set1_epi64x(i+1), a0), _mm256_cmpgt_epi64(a1, _mm256_set1_epi64x(i))));
      if (!_mm256_movemask_pd(k)) continue;
      __m256d x = abs4_pd(_mm256_sub_pd(ALL4(t[i]), mid)), m = _mm256_div_pd(_mm256_sub_pd(ramps4(_mm256_sub_pd(out, x), half, two), ramps4(_mm256_sub_pd(in, x), half, two)), over);
      __m256d a = _mm256_add_pd(u, _mm256_mul_pd(W, m)), b = v;
      const double *c = band+8*i;
      __m256d fm = _mm256_add_pd(_mm256_add_pd(_mm256_mul_pd(_mm256_mul_pd(ALL4(c[4]), a), a), _mm256_mul_pd(_mm256_mul_pd(ALL4(2*c[5]), a), b)), _mm256_mul_pd(_mm256_mul_pd(ALL4(c[6]), b), b));
      squares = _mm256_blendv_pd(squares, _mm256_add_pd(squares, _mm256_mul_pd(m, m)), k);
      forms = _mm256_blendv_pd(forms, _mm256_add_pd(forms, fm), k);
      bottom0 = _mm256_blendv_pd(bottom0, _mm256_add_pd(bottom0, _mm256_mul_pd(m, ALL4(solved[2*i]))), k);
      bottom1 = _mm256_blendv_pd(bottom1, _mm256_add_pd(bottom1, _mm256_mul_pd(m, ALL4(solved[2*i+1]))), k);
      top = _mm256_blendv_pd(top, _mm256_add_pd(top, _mm256_mul_pd(m, ALL4(q[i]))), k);
      u = _mm256_blendv_pd(u, _mm256_sub_pd(none, _mm256_add_pd(_mm256_mul_pd(ALL4(c[0]), a), _mm256_mul_pd(ALL4(c[2]), b))), k);
      v = _mm256_blendv_pd(v, _mm256_sub_pd(none, _mm256_add_pd(_mm256_mul_pd(ALL4(c[1]), a), _mm256_mul_pd(ALL4(c[3]), b))), k);
    }
    double all[7][4];
    _mm256_storeu_pd(all[0], u); _mm256_storeu_pd(all[1], v); _mm256_storeu_pd(all[2], squares); _mm256_storeu_pd(all[3], forms); _mm256_storeu_pd(all[4], bottom0); _mm256_storeu_pd(all[5], bottom1); _mm256_storeu_pd(all[6], top);
    for (int j = 0; j < 4; j++) s[4*h+j] = (Sum){all[0][j], all[1][j], all[2][j], all[3][j], all[4][j], all[5][j], all[6][j]};
  }
}
#endif

/* joint.dips_of: each dip alone. q = C^-1 y beside offset and slope */
void dips_of(const double *t, I n, const double *band, const double *tail, const double *solved, const double *inner, double w, const double *q, const double *middles, I many, double days, double edge, double cad, double *b, double *G) {
  double reach = (days+cad)/2;
  for (I k = 0; k < many; k++) {
    if (k+8 <= many) {
      I lo[8], hi[8], first = n, last = 0, points = 0;
      for (int j = 0; j < 8; j++) {
        lo[j] = first_at(t, 0, n, middles[k+j]-reach); I end = n, at = lo[j]; while (at < end) { I m = (at+end)/2; if (t[m] <= middles[k+j]+reach) at = m+1; else end = m; } hi[j] = at;
        if (lo[j] < first) first = lo[j]; if (hi[j] > last) last = hi[j]; points += hi[j]-lo[j]; }
      if (points >= 2*(last-first)) {
        Sum s[8]; eight_dips(t, band, solved, w, q, middles+k, lo, hi, first, last, days, edge, cad, s);
        for (int j = 0; j < 8; j++) { s[j].forms += form(tail+4*hi[j], s[j].u, s[j].v); b[k+j] = s[j].top; G[k+j] = s[j].squares > 0 ? weight(s+j, w, inner) : 0; }
        k += 7; continue;
      }
    }
    Sum s = {0};
    I at = one_dip(t, first_at(t, 0, n, middles[k]-reach), n, band, solved, w, q, middles[k], middles[k]+reach, days, edge, cad, &s);
    s.forms += form(tail+4*at, s.u, s.v);
    b[k] = s.top; G[k] = s.squares > 0 ? weight(&s, w, inner) : 0;
  }
}

/* joint.comb_of: all dips of a clock as one shape */
void comb_of(const double *t, I n, const double *band, const double *tail, const double *solved, const double *inner, double w, const double *q, double period, double epoch, double days, double edge, double cad, double *b, double *G) {
  double reach = fmin((days+cad)/2, period/2);
  Sum s = {0};
  I at = 0;
  for (double k = ceil((t[0]-reach-epoch)/period); epoch+k*period-reach <= t[n-1]; k++) {
    double middle = epoch+k*period;
    if (t[at < n ? at : n-1] > middle+reach) { k += fmax(0, floor((t[at < n ? at : n-1]-reach-middle)/period)-1); continue; }    /* a gap between two seasons */
    I lo = first_at(t, at, n, middle-reach);
    if (lo >= n) break;
    if (t[lo] > middle+reach) continue;
    /* what the last dip has left behind dies away on the way to this one */
    s.forms += form(tail+4*at, s.u, s.v);
    double high = fabs(s.u)+fabs(s.v), a = s.u, c = s.v;
    for (I i = at; i < lo; i++) {
      const double *K = band+8*i;
      double u = -FMA(K[2], c, K[0]*a);
      c = -FMA(K[3], c, K[1]*a); a = u;
      if (!(i&15) && fabs(a)+fabs(c) < 1e-20*high) { a = c = 0; break; }
    }
    s.u = a; s.v = c;
    s.forms -= form(tail+4*lo, s.u, s.v);
    at = one_dip(t, lo, n, band, solved, w, q, middle, middle+reach, days, edge, cad, &s);
  }
  s.forms += form(tail+4*at, s.u, s.v);
  *b = s.top; *G = s.squares > 0 ? weight(&s, w, inner) : 0;
}

/* ================================================================ all boxes of a light curve: joint.Boxes.dips and explain.Light.loose */

/* The pieces of the dips of one signal (explain.Light.loose): for each orbit that is seen, 2*half+1 tents, each `piece` wide on both sides and `much` high. late: by how much the dips of the orbits from `orbit0` on come late.
   Column c has the values val[at[c]..at[c+1]) from point first[c] on. Gives how many columns there are now, or -1 if there is no room */
I pieces(const double *t, I n, double period, double epoch, const double *late, I orbit0, I orbits, double days, double piece, double much, I half, I *first, I *at, double *val, I have, I most, I room) {
  double reach = fmax(days/2, (double)(half+1)*piece);
  I from = 0;
  for (I o = 0; o < orbits; o++) {
    double m = (double)(orbit0+o), middle = epoch+m*period+late[o], slack = 1e-6;
    if (from < n && t[from] > middle+reach+slack) continue;
    I lo = first_at(t, from, n, middle-reach-slack), hi = lo;
    while (hi < n && t[hi] <= middle+reach+slack) hi++;
    int seen = 0;
    for (I i = lo; i < hi; i++) if (rint((t[i]-epoch)/period) == m && fabs(t[i]-epoch-m*period-late[o]) < .5*days) seen = 1;
    if (!seen) continue;
    for (I q = 0; q < 2*half+1; q++) {
      I begin = -1, p = at[have];
      if (have+1 >= most || p+hi-lo >= room) return -1;
      for (I i = lo; i < hi; i++) {
        double x = t[i]-epoch-m*period-late[o], v = 1-fabs(x/piece-(double)q+(double)half);
        v = rint((t[i]-epoch)/period) == m && v > 0 ? much*v : 0;
        if (v != 0 && begin < 0) begin = i;
        if (begin >= 0) { val[p+i-begin] = v; if (v != 0) at[have+1] = p+i-begin+1; }
      }
      if (begin >= 0) first[have++] = begin;
    }
    from = period > 4*reach ? hi : 0;    /* dips that swing may lie one over the other */
  }
  return have;
}

/* Keep eight independent dot-product lanes until the final reduction.
   In both builds lane i meets i+4, then i+2, then i+1. */
#if HAS_AVX512
typedef __m512d Eight;
#define load8 _mm512_loadu_pd
#define product8 _mm512_fmadd_pd
#define sum8 _mm512_reduce_add_pd
#else
typedef struct { __m256d lo, hi; } Eight;
static inline Eight load8(const double *x) {
  return (Eight){_mm256_loadu_pd(x), _mm256_loadu_pd(x+4)};
}
static inline Eight product8(Eight a, Eight b, Eight c) {
  return (Eight){_mm256_fmadd_pd(a.lo, b.lo, c.lo), _mm256_fmadd_pd(a.hi, b.hi, c.hi)};
}
static inline double sum8(Eight x) { return hsum8_pd(x.lo, x.hi); }
#endif

/* joint.Boxes.dips: (depth, weight) of all boxes beside the star and beside m loose pieces. j0, part0, j1, part1: where the lower and the upper edges of the boxes lie, as Boxes.of works it out.
   The sums under the boxes, L'Z and Z'y are taken while sixteen columns of Z = C^-1 L are in the cache, and offset and slope are taken off the sums and not off the light */
I dips(const double *band, I n, double w, const double *line, const double *solved, const double *inner, const double *y, I nb, const int32_t *j0, const double *part0, const int32_t *j1, const double *part1, const double *G,
          I m, const I *first, const I *at, const double *val, double *depth, double *out) {
  I a, b, M = (m+15)/16*16;
  double *work = ROOM(8*n*2*16), *zy = ROOM(8*n), *sum = ROOM(8*(n+1));
  if (!work || !zy || !sum) { free(work); free(zy); free(sum); return -1; }
  solve_1(band, n, w, y, zy, work, 0, n, 0, &a, &b);
  beside_line(n, line, solved, inner, 1, zy);
  sum[0] = 0;
  for (I i = 0; i < n; i++) sum[i+1] = sum[i]+zy[i];
#define UP_TO(S, x, j, part) (S[j]+((j) > 0 ? (part)*x[(j)-1] : 0))
  for (I i = 0; i < nb; i++) depth[i] = UP_TO(sum, zy, j1[i], part1[i])-UP_TO(sum, zy, j0[i], part0[i]);
  free(zy); free(sum);
  if (!m) { for (I i = 0; i < nb; i++) { depth[i] /= G[i]; out[i] = G[i]; } free(work); return 0; }
  double *R = ROOM(8*nb*M), *A = ROOM(8*(m+1)*M), *u = ROOM(8*(M+16)), *under = ROOM(16*(nb+1)), *take = ROOM(16*M), *bottom = ROOM(16*M), *in = ROOM(8*n*16), *z = ROOM(8*n*16);
  double *one = ROOM(8*m), *T = ROOM(8*32*m);
  double *two = ROOM(16*(n+1)), s0 = 0, s1 = 0, y0 = 0, y1 = 0;
  if (!R || !A || !u || !under || !take || !bottom || !in || !z || !one || !T || !two) {
    free(two); free(one); free(T); free(work); free(R); free(A); free(u); free(under); free(take); free(bottom); free(in); free(z);
    return -1;
  }
  memset(in, 0, 8*n*16);
  two[0] = two[1] = 0;
  for (I i = 0; i < n; i++) { s0 += solved[2*i]; s1 += solved[2*i+1]; two[2*i+2] = s0; two[2*i+3] = s1; y0 += solved[2*i]*y[i]; y1 += solved[2*i+1]*y[i]; }
  for (I i = 0; i < nb; i++) for (int q = 0; q < 2; q++) { I J = j1[i], K = j0[i]; under[2*i+q] = two[2*J+q]+(J ? part1[i]*solved[2*J-2+q] : 0)-two[2*K+q]-(K ? part0[i]*solved[2*K-2+q] : 0); }
  free(two);
  for (I c = 0; c < m; c++) {    /* f' C^-1 L is (C^-1 f)' L */
    s0 = s1 = 0;
    for (I k = at[c]; k < at[c+1]; k++) { I r = first[c]+k-at[c]; s0 += val[k]*solved[2*r]; s1 += val[k]*solved[2*r+1]; }
    bottom[2*c] = s0; bottom[2*c+1] = s1;
  }
  for (I c = 0; c < M; c++) { s0 = c < m ? bottom[2*c] : 0; s1 = c < m ? bottom[2*c+1] : 0; take[c] = inner[0]*s0+inner[1]*s1; take[M+c] = inner[2]*s0+inner[3]*s1; }
  for (I q = 0; q < m; q += 16) {
    I e = q+16 < m ? q+16 : m, lo = n, hi = 0;
    for (I c = q; c < e; c++) { I r = first[c], k = at[c+1]-at[c]; if (r < lo) lo = r; if (r+k > hi) hi = r+k; for (I i = 0; i < k; i++) in[(r+i)*16+c-q] = val[at[c]+i]; }
    solve_16(band, n, w, (const void *)in, (void *)z, (void *)work, lo, hi, 1, &a, &b);
    double *C = work;    /* the sums up to each point */
#if HAS_AVX512
    __m512d k0 = _mm512_loadu_pd(take+q), k1 = _mm512_loadu_pd(take+q+8), l0 = _mm512_loadu_pd(take+M+q), l1 = _mm512_loadu_pd(take+M+q+8), S0 = _mm512_setzero_pd(), S1 = S0, g0 = S0, g1 = S0;
    for (I i = a; i < b; i++) {
      __m512d x0 = _mm512_loadu_pd(z+16*i), x1 = _mm512_loadu_pd(z+16*i+8), yy = ALL(y[i]);
      _mm512_storeu_pd(C+16*i, S0); _mm512_storeu_pd(C+16*i+8, S1);
      S0 = _mm512_add_pd(S0, x0); S1 = _mm512_add_pd(S1, x1); g0 = _mm512_fmadd_pd(x0, yy, g0); g1 = _mm512_fmadd_pd(x1, yy, g1);
    }
    _mm512_storeu_pd(u+q, _mm512_sub_pd(g0, _mm512_fmadd_pd(k0, ALL(y0), _mm512_mul_pd(l0, ALL(y1)))));
    _mm512_storeu_pd(u+q+8, _mm512_sub_pd(g1, _mm512_fmadd_pd(k1, ALL(y0), _mm512_mul_pd(l1, ALL(y1)))));
    for (I i = 0; i < nb; i++) {
      __m512d r0 = _mm512_setzero_pd(), r1 = r0;
      for (int h = 0; h < 2; h++) {
        I j = h ? j1[i] : j0[i];
        if (j <= a) continue;
        __m512d x0 = S0, x1 = S1, part = ALL(1+(h ? part1[i] : part0[i]));
        if (j <= b) { x0 = _mm512_fmadd_pd(part, _mm512_loadu_pd(z+16*(j-1)), _mm512_loadu_pd(C+16*(j-1))); x1 = _mm512_fmadd_pd(part, _mm512_loadu_pd(z+16*(j-1)+8), _mm512_loadu_pd(C+16*(j-1)+8)); }
        r0 = h ? _mm512_add_pd(r0, x0) : _mm512_sub_pd(r0, x0); r1 = h ? _mm512_add_pd(r1, x1) : _mm512_sub_pd(r1, x1);
      }
      __m512d f0 = ALL(under[2*i]), f1 = ALL(under[2*i+1]);
      _mm512_storeu_pd(R+i*M+q, _mm512_fnmadd_pd(k0, f0, _mm512_fnmadd_pd(l0, f1, r0))); _mm512_storeu_pd(R+i*M+q+8, _mm512_fnmadd_pd(k1, f0, _mm512_fnmadd_pd(l1, f1, r1)));
    }
    for (I c = 0; c < m; c++) {
      __m512d r0 = _mm512_setzero_pd(), r1 = r0, f0 = ALL(bottom[2*c]), f1 = ALL(bottom[2*c+1]);
      for (I k = at[c]; k < at[c+1]; k++) { I r = first[c]+k-at[c]; if (r < a || r >= b) continue; r0 = _mm512_fmadd_pd(ALL(val[k]), _mm512_loadu_pd(z+16*r), r0); r1 = _mm512_fmadd_pd(ALL(val[k]), _mm512_loadu_pd(z+16*r+8), r1); }
      _mm512_storeu_pd(A+c*M+q, _mm512_fnmadd_pd(k0, f0, _mm512_fnmadd_pd(l0, f1, r0))); _mm512_storeu_pd(A+c*M+q+8, _mm512_fnmadd_pd(k1, f0, _mm512_fnmadd_pd(l1, f1, r1)));
    }
#else
    __m256d kv[4], lv[4], Sv[4], gv[4];
    for (int t = 0; t < 4; t++) { kv[t] = _mm256_loadu_pd(take+q+4*t); lv[t] = _mm256_loadu_pd(take+M+q+4*t); Sv[t] = gv[t] = _mm256_setzero_pd(); }
    for (I i = a; i < b; i++) {
      __m256d yy = ALL4(y[i]);
      for (int t = 0; t < 4; t++) {
        __m256d xt = _mm256_loadu_pd(z+16*i+4*t);
        _mm256_storeu_pd(C+16*i+4*t, Sv[t]);
        Sv[t] = _mm256_add_pd(Sv[t], xt);
        gv[t] = _mm256_fmadd_pd(xt, yy, gv[t]);
      }
    }
    for (int t = 0; t < 4; t++) _mm256_storeu_pd(u+q+4*t, _mm256_sub_pd(gv[t], _mm256_fmadd_pd(kv[t], ALL4(y0), _mm256_mul_pd(lv[t], ALL4(y1)))));
    for (I i = 0; i < nb; i++) {
      __m256d rv[4] = {_mm256_setzero_pd(), _mm256_setzero_pd(), _mm256_setzero_pd(), _mm256_setzero_pd()};
      for (int h = 0; h < 2; h++) {
        I j = h ? j1[i] : j0[i];
        if (j <= a) continue;
        __m256d part = ALL4(1+(h ? part1[i] : part0[i]));
        for (int t = 0; t < 4; t++) {
          __m256d xt = j <= b ? _mm256_fmadd_pd(part, _mm256_loadu_pd(z+16*(j-1)+4*t), _mm256_loadu_pd(C+16*(j-1)+4*t)) : Sv[t];
          rv[t] = h ? _mm256_add_pd(rv[t], xt) : _mm256_sub_pd(rv[t], xt);
        }
      }
      __m256d f0 = ALL4(under[2*i]), f1 = ALL4(under[2*i+1]);
      for (int t = 0; t < 4; t++) _mm256_storeu_pd(R+i*M+q+4*t, _mm256_fnmadd_pd(kv[t], f0, _mm256_fnmadd_pd(lv[t], f1, rv[t])));
    }
    for (I c = 0; c < m; c++) {
      __m256d rv[4] = {_mm256_setzero_pd(), _mm256_setzero_pd(), _mm256_setzero_pd(), _mm256_setzero_pd()}, f0 = ALL4(bottom[2*c]), f1 = ALL4(bottom[2*c+1]);
      for (I k = at[c]; k < at[c+1]; k++) {
        I r = first[c]+k-at[c];
        if (r < a || r >= b) continue;
        __m256d vk = ALL4(val[k]);
        for (int t = 0; t < 4; t++) rv[t] = _mm256_fmadd_pd(vk, _mm256_loadu_pd(z+16*r+4*t), rv[t]);
      }
      for (int t = 0; t < 4; t++) _mm256_storeu_pd(A+c*M+q+4*t, _mm256_fnmadd_pd(kv[t], f0, _mm256_fnmadd_pd(lv[t], f1, rv[t])));
    }
#endif
    for (I c = q; c < e; c++) for (I i = 0; i < at[c+1]-at[c]; i++) in[(first[c]+i)*16+c-q] = 0;
  }
  /* 1 + L'Z = C C'. What the pieces take off a weight is the square of C^-1 r, and off the strength (C^-1 r)' (C^-1 Z'y) */
  for (I c = 0; c < m; c++) A[c*M+c] += 1;
  /* A block of rows against as many finished rows. Keep the same eight partial sums,
     the same horizontal reduction and the same scalar tail as on the diagonal.
     Only independent dot products run side by side. */
  enum { block = HAS_AVX512 ? 4 : 2 };   /* AVX2 has 16 registers, each holding half a sum */
  for (I r = 0; r < m; r += block) {
    I e = r+block <= m ? r+block : m;
    I start = 0;
    if (e == r+block) for (; start < r; start += block) {
      Eight sums[block][block] = {0};
      I k = 0;
      for (; k+8 <= start; k += 8) {
        Eight row[block];
        for (int h = 0; h < block; h++) row[h] = load8(A+(start+h)*M+k);
        for (int l = 0; l < block; l++) {
          Eight x = load8(A+(r+l)*M+k);
          for (int h = 0; h < block; h++) sums[l][h] = product8(x, row[h], sums[l][h]);
        }
      }
      for (int l = 0; l < block; l++) for (int h = 0; h < block; h++) {
        I i = r+l, j = start+h;
        double v = A[i*M+j]-sum8(sums[l][h]);
        for (I q = k; q < j; q++) v -= A[i*M+q]*A[j*M+q];
        A[i*M+j] = v*one[j];
      }
    }
    for (I i = r; i < e; i++) for (I j = start; j <= i; j++) {
      Eight s = {0};
      double v = A[i*M+j];
      I k = 0;
      for (; k+8 <= j; k += 8) s = product8(load8(A+i*M+k), load8(A+j*M+k), s);
      v -= sum8(s);
      for (; k < j; k++) v -= A[i*M+k]*A[j*M+k];
      if (i == j) { A[i*M+i] = sqrt(v); one[i] = 1/A[i*M+i]; } else A[i*M+j] = v*one[j];
    }
  }
  for (I i = 0; i < m; i++) { double s = u[i]; for (I k = 0; k < i; k++) s -= A[i*M+k]*u[k]; u[i] = s*one[i]; }
  for (I q = 0; q < nb; q += 32) {    /* 32 boxes at once */
    I e = nb-q < 32 ? nb-q : 32;
    memset(T, 0, 8*32*m);
    for (I i = 0; i < e; i++) for (I c = 0; c < m; c++) T[c*32+i] = R[(q+i)*M+c];
    double less[32], off[32];
#if HAS_AVX512
    __m512d Q[4], B[4];
    for (int h = 0; h < 4; h++) Q[h] = B[h] = _mm512_setzero_pd();
    /* The same four solved vectors feed four successive rows. Finish their
       lower triangle in order, including the two final sums over pieces. */
    for (I r = 0; r < m; r += 4) {
      I rows = m-r < 4 ? m-r : 4;
      __m512d x[4][4] = {0};
      for (I l = 0; l < rows; l++) for (int h = 0; h < 4; h++) x[l][h] = _mm512_load_pd(T+(r+l)*32+8*h);
      I k = 0;
      if (rows == 4) for (; k < r; k++) {
        __m512d y[4];
        for (int h = 0; h < 4; h++) y[h] = _mm512_load_pd(T+k*32+8*h);
        for (int l = 0; l < 4; l++) for (int h = 0; h < 4; h++) x[l][h] = _mm512_fnmadd_pd(ALL(A[(r+l)*M+k]), y[h], x[l][h]);
      }
      for (I l = 0; l < rows; l++) {
        I c = r+l;
        for (I j = k; j < c; j++) for (int h = 0; h < 4; h++) x[l][h] = _mm512_fnmadd_pd(ALL(A[c*M+j]), _mm512_load_pd(T+j*32+8*h), x[l][h]);
        for (int h = 0; h < 4; h++) {
          __m512d z = _mm512_mul_pd(x[l][h], ALL(one[c]));
          _mm512_store_pd(T+c*32+8*h, z);
          Q[h] = _mm512_fmadd_pd(z, z, Q[h]);
          B[h] = _mm512_fmadd_pd(z, ALL(u[c]), B[h]);
        }
      }
    }
    for (int h = 0; h < 4; h++) { _mm512_storeu_pd(less+8*h, Q[h]); _mm512_storeu_pd(off+8*h, B[h]); }
#else
    /* Eight independent boxes at a time within the same 32-box tile.
       Four rows of two vectors fit in registers. Each box still sees
       k = 0 ... c-1 in order, then contributes to Q and B in row order. */
    for (int col = 0; col < 32; col += 8) {
      __m256d Q[2] = {0}, B[2] = {0};
      for (I r = 0; r < m; r += 4) {
        I rows = m-r < 4 ? m-r : 4;
        __m256d x[4][2];
        for (I l = 0; l < rows; l++) for (int h = 0; h < 2; h++)
          x[l][h] = _mm256_load_pd(T+(r+l)*32+col+4*h);
        I k = 0;
        if (rows == 4) for (; k < r; k++) {
          __m256d y0 = _mm256_load_pd(T+k*32+col), y1 = _mm256_load_pd(T+k*32+col+4);
          for (int l = 0; l < 4; l++) {
            __m256d a = ALL4(A[(r+l)*M+k]);
            x[l][0] = _mm256_fnmadd_pd(a, y0, x[l][0]);
            x[l][1] = _mm256_fnmadd_pd(a, y1, x[l][1]);
          }
        }
        for (I l = 0; l < rows; l++) {
          I c = r+l;
          for (I j = k; j < c; j++) for (int h = 0; h < 2; h++)
            x[l][h] = _mm256_fnmadd_pd(ALL4(A[c*M+j]), _mm256_load_pd(T+j*32+col+4*h), x[l][h]);
          for (int h = 0; h < 2; h++) {
            __m256d z = _mm256_mul_pd(x[l][h], ALL4(one[c]));
            _mm256_store_pd(T+c*32+col+4*h, z);
            Q[h] = _mm256_fmadd_pd(z, z, Q[h]);
            B[h] = _mm256_fmadd_pd(z, ALL4(u[c]), B[h]);
          }
        }
      }
      for (int h = 0; h < 2; h++) {
        _mm256_storeu_pd(less+col+4*h, Q[h]);
        _mm256_storeu_pd(off+col+4*h, B[h]);
      }
    }
#endif
    for (I i = 0; i < e; i++) { double g = G[q+i]-less[i], least = 1e-6*G[q+i]; out[q+i] = g > least ? g : least; depth[q+i] = (depth[q+i]-off[i])/out[q+i]; }
  }
  free(one); free(T); free(work); free(R); free(A); free(u); free(under); free(take); free(bottom); free(in); free(z);
  return 0;
}

/* ================================================================ what the star does: joint.learned */

/* -2 ln L with offset and slope free, as Star.misfit, for eight sets of ln (amplitude, days, white error) at once, by the Kalman filter: it goes through the light once and keeps nothing */
#if HAS_AVX512
static void misfit_8(const double *t, const double *y, I n, double mean, double wide, const double P[3][8], double out[8]) {
  __m512d a2 = power_of_e(_mm512_mul_pd(ALL(2), _mm512_loadu_pd(P[0]))), f = _mm512_mul_pd(ALL(sqrt(3)), power_of_e(_mm512_sub_pd(_mm512_setzero_pd(), _mm512_loadu_pd(P[1])))), s2 = power_of_e(_mm512_mul_pd(ALL(2), _mm512_loadu_pd(P[2])));
  __m512d p = a2, q = _mm512_setzero_pd(), r = a2, m[3][2], S[6], one = ALL(1), fraction = one, power = q;
  for (int c = 0; c < 3; c++) m[c][0] = m[c][1] = q;
  for (int c = 0; c < 6; c++) S[c] = q;
  for (I i = 0; i < n; i++) {
    __m512d F = _mm512_add_pd(p, s2), iF = _mm512_div_pd(one, F), k0 = _mm512_mul_pd(p, iF), k1 = _mm512_mul_pd(q, iF), v[3];
    fraction = _mm512_mul_pd(fraction, F); power = _mm512_add_pd(power, _mm512_getexp_pd(fraction)); fraction = _mm512_getmant_pd(fraction, _MM_MANT_NORM_1_2, _MM_MANT_SIGN_src);
    double seen[3] = {1, (t[i]-mean)/wide, y[i]};
    for (int c = 0; c < 3; c++) v[c] = _mm512_sub_pd(ALL(seen[c]), m[c][0]);
    for (int c = 0, z = 0; c < 3; c++) { __m512d u = _mm512_mul_pd(v[c], iF); for (int d = c; d < 3; d++, z++) S[z] = _mm512_fmadd_pd(u, v[d], S[z]); }
    if (i == n-1) break;
    __m512d x = _mm512_mul_pd(f, ALL(fmax(t[i+1]-t[i], 1e-6))), e, q0, q1, q2;
    one_step(x, &e, &q0, &q1, &q2);
    __m512d A = _mm512_fmadd_pd(e, x, e), B = _mm512_mul_pd(e, x), D = _mm512_fnmadd_pd(e, x, e);    /* the state goes on by ((A, B), (-B, D)) */
    for (int c = 0; c < 3; c++) {
      __m512d g = _mm512_fmadd_pd(k0, v[c], m[c][0]), h = _mm512_fmadd_pd(k1, v[c], m[c][1]);
      m[c][0] = _mm512_fmadd_pd(A, g, _mm512_mul_pd(B, h)); m[c][1] = _mm512_fmsub_pd(D, h, _mm512_mul_pd(B, g));
    }
    __m512d u = _mm512_mul_pd(k0, s2), w = _mm512_mul_pd(k1, s2), l = _mm512_fnmadd_pd(k1, q, r);    /* p-k0 p is k0 s^2: no difference */
    __m512d Au = _mm512_fmadd_pd(A, u, _mm512_mul_pd(B, w)), Aw = _mm512_fmadd_pd(A, w, _mm512_mul_pd(B, l)), Cu = _mm512_fmsub_pd(D, w, _mm512_mul_pd(B, u)), Cw = _mm512_fmsub_pd(D, l, _mm512_mul_pd(B, w));
    p = _mm512_fmadd_pd(a2, q0, _mm512_fmadd_pd(Au, A, _mm512_mul_pd(Aw, B))); q = _mm512_fmadd_pd(a2, q1, _mm512_fmsub_pd(Aw, D, _mm512_mul_pd(Au, B))); r = _mm512_fmadd_pd(a2, q2, _mm512_fmsub_pd(Cw, D, _mm512_mul_pd(Cu, B)));
  }
  double s[6][8], x[8], k[8];
  for (int c = 0; c < 6; c++) _mm512_storeu_pd(s[c], S[c]);
  _mm512_storeu_pd(x, fraction); _mm512_storeu_pd(k, power);
  for (int j = 0; j < 8; j++) { double a = s[0][j], b = s[1][j], c = s[3][j], g = s[2][j], h = s[4][j], det = a*c-b*b; out[j] = s[5][j]-(g*g*c-2*g*h*b+h*h*a)/det+log(x[j])+k[j]*M_LN2+log(det); }
}
#else
static void misfit_4(const double *t, const double *y, I n, double mean, double wide, const double *p0, const double *p1, const double *p2, double out[4]) {
  __m256d a2 = power_of_e4(_mm256_mul_pd(ALL4(2), _mm256_loadu_pd(p0))), f = _mm256_mul_pd(ALL4(sqrt(3)), power_of_e4(_mm256_sub_pd(_mm256_setzero_pd(), _mm256_loadu_pd(p1)))), s2 = power_of_e4(_mm256_mul_pd(ALL4(2), _mm256_loadu_pd(p2)));
  __m256d p = a2, q = _mm256_setzero_pd(), r = a2, m[3][2], S[6], one = ALL4(1), fraction = one, power = q;
  for (int c = 0; c < 3; c++) m[c][0] = m[c][1] = q;
  for (int c = 0; c < 6; c++) S[c] = q;
  for (I i = 0; i < n; i++) {
    __m256d F = _mm256_add_pd(p, s2), iF = _mm256_div_pd(one, F), k0 = _mm256_mul_pd(p, iF), k1 = _mm256_mul_pd(q, iF), v[3], de;
    split_exp_mant4(_mm256_mul_pd(fraction, F), &fraction, &de);
    power = _mm256_add_pd(power, de);
    double seen[3] = {1, (t[i]-mean)/wide, y[i]};
    for (int c = 0; c < 3; c++) v[c] = _mm256_sub_pd(ALL4(seen[c]), m[c][0]);
    for (int c = 0, z = 0; c < 3; c++) { __m256d u = _mm256_mul_pd(v[c], iF); for (int d = c; d < 3; d++, z++) S[z] = _mm256_fmadd_pd(u, v[d], S[z]); }
    if (i == n-1) break;
    __m256d x = _mm256_mul_pd(f, ALL4(fmax(t[i+1]-t[i], 1e-6))), e, q0, q1, q2;
    one_step4(x, &e, &q0, &q1, &q2);
    __m256d A = _mm256_fmadd_pd(e, x, e), B = _mm256_mul_pd(e, x), D = _mm256_fnmadd_pd(e, x, e);
    for (int c = 0; c < 3; c++) {
      __m256d g = _mm256_fmadd_pd(k0, v[c], m[c][0]), h = _mm256_fmadd_pd(k1, v[c], m[c][1]);
      m[c][0] = _mm256_fmadd_pd(A, g, _mm256_mul_pd(B, h)); m[c][1] = _mm256_fmsub_pd(D, h, _mm256_mul_pd(B, g));
    }
    __m256d u = _mm256_mul_pd(k0, s2), w = _mm256_mul_pd(k1, s2), l = _mm256_fnmadd_pd(k1, q, r);
    __m256d Au = _mm256_fmadd_pd(A, u, _mm256_mul_pd(B, w)), Aw = _mm256_fmadd_pd(A, w, _mm256_mul_pd(B, l)), Cu = _mm256_fmsub_pd(D, w, _mm256_mul_pd(B, u)), Cw = _mm256_fmsub_pd(D, l, _mm256_mul_pd(B, w));
    p = _mm256_fmadd_pd(a2, q0, _mm256_fmadd_pd(Au, A, _mm256_mul_pd(Aw, B))); q = _mm256_fmadd_pd(a2, q1, _mm256_fmsub_pd(Aw, D, _mm256_mul_pd(Au, B))); r = _mm256_fmadd_pd(a2, q2, _mm256_fmsub_pd(Cw, D, _mm256_mul_pd(Cu, B)));
  }
  double s[6][4], x[4], k[4];
  for (int c = 0; c < 6; c++) _mm256_storeu_pd(s[c], S[c]);
  _mm256_storeu_pd(x, fraction); _mm256_storeu_pd(k, power);
  for (int j = 0; j < 4; j++) { double a = s[0][j], b = s[1][j], c = s[3][j], g = s[2][j], h = s[4][j], det = a*c-b*b; out[j] = s[5][j]-(g*g*c-2*g*h*b+h*h*a)/det+log(x[j])+k[j]*M_LN2+log(det); }
}
static void misfit_8(const double *t, const double *y, I n, double mean, double wide, const double P[3][8], double out[8]) {
  misfit_4(t, y, n, mean, wide, P[0], P[1], P[2], out);
  misfit_4(t, y, n, mean, wide, P[0]+4, P[1]+4, P[2]+4, out+4);
}
#endif

typedef struct { double x[4][3], f[4]; int step, done; } Simplex;
static void in_order(Simplex *m) {
  for (int i = 1; i < 4; i++) {
    double f = m->f[i], x[3];
    int j = i-1;
    memcpy(x, m->x[i], 24);
    while (j >= 0 && m->f[j] > f) { m->f[j+1] = m->f[j]; memcpy(m->x[j+1], m->x[j], 24); j--; }
    m->f[j+1] = f; memcpy(m->x[j+1], x, 24);
  }
}

typedef struct { const double *t, *y; I n; double mean, wide, white; } Light;
static void costs(const Light *l, double x[8][3], double f[8]) {
  double P[3][8];
  for (int j = 0; j < 8; j++) for (int c = 0; c < 3; c++) P[c][j] = x[j][c];
  misfit_8(l->t, l->y, l->n, l->mean, l->wide, P, f);
  for (int j = 0; j < 8; j++) if (!(-3 < x[j][1] && x[j][1] < 4 && fabs(x[j][2]-l->white) < 1.5 && l->white-7 < x[j][0] && x[j][0] < 3) || !isfinite(f[j])) f[j] = 1e300;
}

/* joint.learned: the search of Nelder and Mead, step by step as scipy.optimize.minimize does it, from two starts beside each other. The four points that a step may ask for are worked out at once, for that costs no more than one */
void learned(const double *t, const double *y, I n, double much, double white, double *best) {
  Light l = {t, y, n, 0, t[n-1]-t[0], log(white)};
  Simplex m[2];
  double x[8][3], f[8], next[8][3];
  for (I i = 0; i < n; i++) l.mean += t[i]-t[0];
  l.mean = l.mean/(double)n+t[0];
  if (!(l.wide > 1e-9)) l.wide = 1e-9;
  for (int k = 0; k < 2; k++) {
    double start[3] = {log(much), log(k ? 3. : .5), log(white)};
    for (int j = 0; j < 4; j++) { memcpy(m[k].x[j], start, 24); if (j) m[k].x[j][j-1] = start[j-1] != 0 ? 1.05*start[j-1] : .00025; memcpy(x[4*k+j], m[k].x[j], 24); }
    m[k].step = 1; m[k].done = 0;
  }
  costs(&l, x, f);
  for (int k = 0; k < 2; k++) { memcpy(m[k].f, f+4*k, 32); in_order(m+k); }
  while (1) {
    for (int k = 0; k < 2; k++) {
      Simplex *s = m+k;
      double dx = 0, df = 0;
      for (int j = 1; j < 4; j++) { df = fmax(df, fabs(s->f[0]-s->f[j])); for (int c = 0; c < 3; c++) dx = fmax(dx, fabs(s->x[j][c]-s->x[0][c])); }
      if (s->step >= 120 || (dx <= .02 && df <= .1)) s->done = 1;
      for (int c = 0; c < 3; c++) {
        double b = (s->x[0][c]+s->x[1][c]+s->x[2][c])/3, z = s->x[3][c];
        next[4*k][c] = 2*b-z; next[4*k+1][c] = 3*b-2*z; next[4*k+2][c] = 1.5*b-.5*z; next[4*k+3][c] = .5*b+.5*z;    /* over to the other side, twice as far, half as far, and back half the way */
      }
    }
    if (m[0].done && m[1].done) break;
    costs(&l, next, f);
    int closer[2] = {0, 0};
    for (int k = 0; k < 2; k++) {
      Simplex *s = m+k;
      const double *g = f+4*k;
      int use = -1;
      if (s->done) continue;
      if (g[0] < s->f[0]) use = g[1] < g[0]; else if (g[0] < s->f[2]) use = 0; else if (g[0] < s->f[3]) { if (g[2] <= g[0]) use = 2; } else if (g[3] < s->f[3]) use = 3;
      if (use >= 0) { memcpy(s->x[3], next[4*k+use], 24); s->f[3] = g[use]; } else closer[k] = 1;
      s->step++;
    }
    if (closer[0] || closer[1]) {
      for (int k = 0; k < 2; k++) for (int j = 0; j < 4; j++) { if (closer[k] && j) for (int c = 0; c < 3; c++) m[k].x[j][c] = m[k].x[0][c]+.5*(m[k].x[j][c]-m[k].x[0][c]); memcpy(x[4*k+j], m[k].x[j], 24); }
      costs(&l, x, f);
      for (int k = 0; k < 2; k++) if (closer[k]) for (int j = 1; j < 4; j++) m[k].f[j] = f[4*k+j];
    }
    for (int k = 0; k < 2; k++) if (!m[k].done) in_order(m+k);
  }
  memcpy(best, m[m[1].f[0] < m[0].f[0]].x[0], 24);
}

/* ================================================================ joint.Weights.__init__ */

/* o = a b, 2x2, also if o is a or b */
static inline void product(double *o, const double *a, const double *b) {
  double o0 = a[0]*b[0]+a[1]*b[2], o1 = a[0]*b[1]+a[1]*b[3], o2 = a[2]*b[0]+a[3]*b[2], o3 = a[2]*b[1]+a[3]*b[3];
  o[0] = o0; o[1] = o1; o[2] = o2; o[3] = o3;
}

/* The same names as there: X, S, P, H, and `many`, the products of the steps in blocks of 2, 4, 8 ... */
void weights(const double *t, I n, const double *pars, double mid, double *X, double *S, double *P, double *H, I size, I levels, double *many) {
  double a2 = pars[0]*pars[0], w2 = pars[2]*pars[2], *b = steps(t, n, pars[1]), *go = ROOM(8*4*n), *out = ROOM(16*n), *f = ROOM(8*n), p = a2, q = 0, r = a2, x[4] = {0, 0, 0, 0};
  memset(S, 0, 32);
  for (I i = 0; i < n; i++) {
    double F = p+w2, k0 = p/F, k1 = q/F, A = 0, B = 0, C = 0, D = 0, u = t[i]-mid, *s = S+4*i;
    f[i] = 1/sqrt(F);
    memcpy(X+4*i, x, 32);
    double g = (1-x[0])*f[i], l = (u-x[1])*f[i];
    out[2*i] = g; out[2*i+1] = l;
    s[4] = s[0]+g*g; s[5] = s[1]+g*l; s[6] = s[2]+l*g; s[7] = s[3]+l*l;
    if (i < n-1) {
      double e = b[i], z = b[(n+8)+i], U = p-k0*p, V = q-k0*q, W = r-k1*q;
      A = e*(1+z); B = e*z; C = -e*z; D = e*(1-z);
      p = A*(A*U+B*V)+B*(A*V+B*W)+a2*b[2*(n+8)+i]; q = A*(C*U+D*V)+B*(C*V+D*W)+a2*b[3*(n+8)+i]; r = C*(C*U+D*V)+D*(C*V+D*W)+a2*b[4*(n+8)+i];
    }
    double c = A*k0+B*k1, d = C*k0+D*k1;
    A -= c; C -= d;
    go[4*i] = A; go[4*i+1] = B; go[4*i+2] = C; go[4*i+3] = D;
    double y[4] = {A*x[0]+B*x[2]+c, A*x[1]+B*x[3]+c*u, C*x[0]+D*x[2]+d, C*x[1]+D*x[3]+d*u};
    memcpy(x, y, 32);
  }
  memcpy(X+4*n, x, 32);
  memset(P+4*n, 0, 32); memset(H+4*n, 0, 32);
  double P0 = 0, P1 = 0, P2 = 0, h[4] = {0, 0, 0, 0};
  for (I i = n-1; i >= 0; i--) {
    double A = go[4*i], B = go[4*i+1], C = go[4*i+2], D = go[4*i+3], w = f[i], g = out[2*i], l = out[2*i+1], m0 = P0*A+P1*C, m1 = P0*B+P1*D, m2 = P1*A+P2*C, m3 = P1*B+P2*D;
    P0 = A*m0+C*m2+w*w; P1 = A*m1+C*m3; P2 = B*m1+D*m3;
    double y[4] = {A*h[0]+C*h[2]+w*g, A*h[1]+C*h[3]+w*l, B*h[0]+D*h[2], B*h[1]+D*h[3]};
    memcpy(h, y, 32); memcpy(H+4*i, h, 32);
    P[4*i] = P0; P[4*i+1] = P[4*i+2] = P1; P[4*i+3] = P2;
  }
  static const double unit[4] = {1, 0, 0, 1};
  double *every = ROOM(32*size);
  for (I i = 0; i < size; i++) memcpy(every+4*i, i < n ? go+4*i : unit, 32);
  for (I level = 0, half = 1; level < levels; level++, half *= 2) for (I s = 0; s < size; s += 2*half) {
    double *g = many+(level*size+s)*4, *e = every+4*s, c[4], d[4];
    memcpy(c, unit, 32); memcpy(d, unit, 32);
    for (I j = half-1; j >= 0; j--) { product(c, c, e+4*j); memcpy(g+4*j, c, 32); }
    for (I j = half; j < 2*half; j++) { memcpy(g+4*j, d, 32); product(d, e+4*j, d); }
  }
  free(b); free(go); free(out); free(f); free(every);
}

/* ================================================================ clocks: explain.Clock, explain.together */

typedef struct { double n; I i; } Hit;
static int by_orbit(const void *a, const void *b) { const Hit *x = a, *y = b; return x->n < y->n ? -1 : x->n > y->n ? 1 : x->i < y->i ? -1 : 1; }

/* seek.fold for the long periods in second.shift. Preserve the multiplication
   by the reciprocal, two separate roundings, and the original point order
   in each bin. A trailing zero bin could win against negative scores, so
   search only through the last occupied bin, exactly as bincount does. */
void peaks(const double *k, const double *vw, const double *w, I n, const double *periods, I count, double *top, double *low, double *out) {
  for (I j = 0; j < count; j++) {
    double p = periods[j], inv = 1/p;
    I size = (I)p+8, end = 0;
    memset(top, 0, sizeof(double)*size);
    memset(low, 0, sizeof(double)*size);
    for (I i = 0; i < n; i++) {
      double phase = k[i]*inv;
      I at = (I)((phase-floor(phase))*p);
      top[at] += vw[i]; low[at] += w[i];
      if (at > end) end = at;
    }
#if HAS_AVX512
    for (I i = 0; i <= end; i += 8) {
      __m512d x = _mm512_loadu_pd(low+i);
      x = _mm512_mask_mov_pd(ALL(INFINITY), _mm512_cmp_pd_mask(x, _mm512_setzero_pd(), _CMP_GT_OQ), x);
      _mm512_storeu_pd(top+i, _mm512_div_pd(_mm512_loadu_pd(top+i), _mm512_sqrt_pd(x)));
    }
#else
    for (I i = 0; i <= end; i += 4) {
      __m256d x = _mm256_loadu_pd(low+i);
      x = _mm256_blendv_pd(ALL4(INFINITY), x, _mm256_cmp_pd(x, _mm256_setzero_pd(), _CMP_GT_OQ));
      _mm256_storeu_pd(top+i, _mm256_div_pd(_mm256_loadu_pd(top+i), _mm256_sqrt_pd(x)));
    }
#endif
    I best = 0;
    for (I i = 1; i <= end; i++) if (top[i] > top[best]) best = i;
    out[2*j] = top[best]; out[2*j+1] = (double)best;
  }
}

/* Which steps of a table lie at the times of a clock, the first one of each orbit, in the order of the orbits. Product and difference are rounded one after the other, as numpy does it, for a step may lie just on the edge */
I hits(const I *k, I m, double zero, double step, double period, double epoch, I *orbit, I *place) {
#define NEAREST (_MM_FROUND_TO_NEAREST_INT|_MM_FROUND_NO_EXC)
  I c = 0, sorted = 1;
#if HAS_AVX512
  __m512d Z = ALL(zero), S = ALL(step), P = ALL(period), E = ALL(epoch), half = ALL(step/2);
  for (I i = 0; i < m; i += 8) {
    __mmask8 q = m-i >= 8 ? 0xff : (1u << (m-i))-1;
    __m512d d = _mm512_sub_pd(_mm512_add_pd(Z, _mm512_mul_round_pd(_mm512_cvtepi64_pd(_mm512_maskz_loadu_epi64(q, k+i)), S, NEAREST)), E), n = _mm512_roundscale_pd(_mm512_div_pd(d, P), NEAREST), x = _mm512_sub_pd(d, _mm512_mul_round_pd(n, P, NEAREST));
    __mmask8 near = _mm512_mask_cmp_pd_mask(q, _mm512_abs_pd(x), half, _CMP_LE_OQ);
    if (!near) continue;
    I o[8];
    _mm512_storeu_si512(o, _mm512_cvtpd_epi64(n));
    while (near) { int j = __builtin_ctz(near); near &= near-1; if (c && o[j] == orbit[c-1]) continue; if (c && o[j] < orbit[c-1]) sorted = 0; orbit[c] = o[j]; place[c++] = i+j; }
  }
#else
  __m256d Z = ALL4(zero), S = ALL4(step), P = ALL4(period), E = ALL4(epoch), half = ALL4(step/2);
  for (I i = 0; i < m; i += 4) {
    int rem = m-i >= 4 ? 4 : (int)(m-i);
    double kd[4] = {0, 0, 0, 0};
    for (int j = 0; j < rem; j++) kd[j] = (double)k[i+j];
    __m256d d = _mm256_sub_pd(_mm256_add_pd(Z, _mm256_mul_pd(_mm256_loadu_pd(kd), S)), E);
    __m256d n = _mm256_round_pd(_mm256_div_pd(d, P), NEAREST);
    __m256d x = _mm256_sub_pd(d, _mm256_mul_pd(n, P));
    unsigned near = (unsigned)_mm256_movemask_pd(_mm256_cmp_pd(abs4_pd(x), half, _CMP_LE_OQ)) & ((1u << rem)-1);
    if (!near) continue;
    double nv[4];
    _mm256_storeu_pd(nv, n);
    while (near) { int j = __builtin_ctz(near); near &= near-1; I oj = (I)nv[j]; if (c && oj == orbit[c-1]) continue; if (c && oj < orbit[c-1]) sorted = 0; orbit[c] = oj; place[c++] = i+j; }
  }
#endif
  if (!sorted) {    /* sectors that overlap */
    Hit *a = malloc(sizeof(Hit)*c);
    I e = 0;
    for (I i = 0; i < c; i++) a[i] = (Hit){(double)orbit[i], place[i]};
    qsort(a, c, sizeof(Hit), by_orbit);
    for (I i = 0; i < c; i++) if (!e || (I)a[i].n != orbit[e-1]) { orbit[e] = (I)a[i].n; place[e++] = a[i].i; }
    c = e;
    free(a);
  }
  return c;
}

/* explain.Clock.fitted: first and last dip moved to each of `ways` places between -days/2 and days/2. Gives the best score and its two places, or -1 if no step is near. ends: the first orbit, and how many orbits to the last one. single: both dips move together */
double fitted(const I *k, const double *v, const double *w, I m, double zero, double step, double period, double epoch, double days, I ways, int single, double *ends) {
  double *n = ROOM(8*4*(m+8)), *off = n+(m+8), *vw = off+(m+8), *ww = vw+(m+8), low = INFINITY, high = -INFINITY, best = -1;
  I c = 0;
#if HAS_AVX512
  __m512d Z = ALL(zero), S = ALL(step), P = ALL(period), E = ALL(epoch), reach = ALL(.5*days+step/2);
  for (I i = 0; i < m; i += 8) {
    __mmask8 q = m-i >= 8 ? 0xff : (1u << (m-i))-1;
    __m512d t = _mm512_add_pd(Z, _mm512_mul_round_pd(_mm512_cvtepi64_pd(_mm512_maskz_loadu_epi64(q, k+i)), S, NEAREST)), d = _mm512_sub_pd(t, E), o = _mm512_roundscale_pd(_mm512_div_pd(d, P), NEAREST), x = _mm512_sub_pd(d, _mm512_mul_round_pd(o, P, NEAREST));
    __mmask8 near = _mm512_mask_cmp_pd_mask(q, _mm512_abs_pd(x), reach, _CMP_LE_OQ);
    if (!near) continue;
    __m512d a = _mm512_maskz_loadu_pd(q, v+i), b = _mm512_maskz_loadu_pd(q, w+i);
    _mm512_storeu_pd(n+c, _mm512_maskz_compress_pd(near, o)); _mm512_storeu_pd(off+c, _mm512_maskz_compress_pd(near, x)); _mm512_storeu_pd(vw+c, _mm512_maskz_compress_pd(near, _mm512_mul_pd(a, b))); _mm512_storeu_pd(ww+c, _mm512_maskz_compress_pd(near, b));
    c += __builtin_popcount(near);
  }
#else
  __m256d Z = ALL4(zero), S = ALL4(step), P = ALL4(period), E = ALL4(epoch), reach = ALL4(.5*days+step/2);
  for (I i = 0; i < m; i += 4) {
    int rem = m-i >= 4 ? 4 : (int)(m-i);
    double kd[4] = {0, 0, 0, 0};
    for (int j = 0; j < rem; j++) kd[j] = (double)k[i+j];
    __m256d t = _mm256_add_pd(Z, _mm256_mul_pd(_mm256_loadu_pd(kd), S)), d = _mm256_sub_pd(t, E);
    __m256d o = _mm256_round_pd(_mm256_div_pd(d, P), NEAREST), x = _mm256_sub_pd(d, _mm256_mul_pd(o, P));
    unsigned near = (unsigned)_mm256_movemask_pd(_mm256_cmp_pd(abs4_pd(x), reach, _CMP_LE_OQ)) & ((1u << rem)-1);
    if (!near) continue;
    double ov[4], xv[4];
    _mm256_storeu_pd(ov, o); _mm256_storeu_pd(xv, x);
    while (near) { int j = __builtin_ctz(near); near &= near-1; n[c] = ov[j]; off[c] = xv[j]; vw[c] = v[i+j]*w[i+j]; ww[c] = w[i+j]; c++; }
  }
#endif
  for (I i = 0; i < c; i++) { if (n[i] < low) low = n[i]; if (n[i] > high) high = n[i]; }
  if (c) {
    double wide = fmax(high-low, 1);
    for (I i = 0; i < c; i++) n[i] = (n[i]-low)/wide;
    ends[0] = low; ends[1] = wide;
#define PLACE(i) (days*(-.5+(double)(i)/(double)(ways-1)))
    for (I j = 0; j < (single ? 1 : ways); j++) for (I i = 0; i < ways; i++) {    /* the first dip moves quickest, as numpy.meshgrid has it */
      double a = PLACE(i), b = single ? a : PLACE(j), top = 0, bottom = 0;
#if HAS_AVX512
      __m512d A = ALL(a), B = ALL(b-a), half = ALL(step/2), s = _mm512_setzero_pd(), z = s;
      for (I l = 0; l < c; l += 8) {
        __mmask8 q = c-l >= 8 ? 0xff : (1u << (c-l))-1;
        __m512d x = _mm512_sub_pd(_mm512_sub_pd(_mm512_loadu_pd(off+l), A), _mm512_mul_round_pd(B, _mm512_loadu_pd(n+l), NEAREST));
        q = _mm512_mask_cmp_pd_mask(q, _mm512_abs_pd(x), half, _CMP_LE_OQ);
        s = _mm512_mask_add_pd(s, q, s, _mm512_loadu_pd(vw+l)); z = _mm512_mask_add_pd(z, q, z, _mm512_loadu_pd(ww+l));
      }
      top = fmax(_mm512_reduce_add_pd(s), 0); bottom = _mm512_reduce_add_pd(z);
#else
      __m256d A = ALL4(a), B = ALL4(b-a), half = ALL4(step/2), s0 = _mm256_setzero_pd(), s1 = s0, z0 = s0, z1 = s0;
      I l = 0;
      for (; l+8 <= c; l += 8) {
        __m256d x0 = _mm256_sub_pd(_mm256_sub_pd(_mm256_loadu_pd(off+l), A), _mm256_mul_pd(B, _mm256_loadu_pd(n+l)));
        __m256d q0 = _mm256_cmp_pd(abs4_pd(x0), half, _CMP_LE_OQ);
        s0 = _mm256_add_pd(s0, _mm256_and_pd(q0, _mm256_loadu_pd(vw+l))); z0 = _mm256_add_pd(z0, _mm256_and_pd(q0, _mm256_loadu_pd(ww+l)));
        __m256d x1 = _mm256_sub_pd(_mm256_sub_pd(_mm256_loadu_pd(off+l+4), A), _mm256_mul_pd(B, _mm256_loadu_pd(n+l+4)));
        __m256d q1 = _mm256_cmp_pd(abs4_pd(x1), half, _CMP_LE_OQ);
        s1 = _mm256_add_pd(s1, _mm256_and_pd(q1, _mm256_loadu_pd(vw+l+4))); z1 = _mm256_add_pd(z1, _mm256_and_pd(q1, _mm256_loadu_pd(ww+l+4)));
      }
      if (l < c) {
        double s_rem[8] = {0}, z_rem[8] = {0};
        for (I r = 0; l+r < c; r++) {
          double x = (off[l+r]-a)-(b-a)*n[l+r];
          if (fabs(x) <= step/2) { s_rem[r] = vw[l+r]; z_rem[r] = ww[l+r]; }
        }
        s0 = _mm256_add_pd(s0, _mm256_loadu_pd(s_rem)); s1 = _mm256_add_pd(s1, _mm256_loadu_pd(s_rem+4));
        z0 = _mm256_add_pd(z0, _mm256_loadu_pd(z_rem)); z1 = _mm256_add_pd(z1, _mm256_loadu_pd(z_rem+4));
      }
      top = fmax(hsum8_pd(s0, s1), 0); bottom = hsum8_pd(z0, z1);
#endif
      double much = bottom > 0 ? top*top/bottom : 0;
      if (much > best) { best = much; ends[2] = a; ends[3] = b; }
    }
  }
  free(n);
  return best;
}

/* explain.together (at most 8 sizes): 2 ln L of one depth for all these places, where each of them may have a glitch, the same against nothing at all, and that depth. sizes, shares: how deep glitches are, and ln of how often each size comes; often: how often a place has one */
/* The logarithm of a product of many factors, of which there is one for each place: a logarithm takes as long as all the rest */
#if HAS_AVX512
typedef struct { __m512d fraction, power; } Factors;
static inline void one_more(Factors *f, __m512d x) {
  __m512d v = _mm512_mul_pd(f->fraction, x);
  f->power = _mm512_add_pd(f->power, _mm512_getexp_pd(v)); f->fraction = _mm512_getmant_pd(v, _MM_MANT_NORM_1_2, _MM_MANT_SIGN_src);
}
static double logarithm_of(Factors f) {
  double x[8], p = _mm512_reduce_add_pd(f.power)*M_LN2, all = 1;
  _mm512_storeu_pd(x, f.fraction);
  for (int i = 0; i < 8; i++) all *= x[i];
  return p+log(all);
}
/* Puts the places that are not as deep as `middle` first (with `equal`, those that are as deep as well), gives how many, and in sum their weight */
static I part_at(double *v, double *w, I n, double middle, int equal, double *room, double *sum) {
  I less = 0, more = 0;
  double *rw = room+n+8;
  __m512d total = _mm512_setzero_pd();
  for (I i = 0; i < n; i += 8) {
    __mmask8 there = n-i >= 8 ? 0xff : (1u << (n-i))-1;
    __m512d a = _mm512_maskz_loadu_pd(there, v+i), b = _mm512_maskz_loadu_pd(there, w+i);
    __mmask8 k = equal ? _mm512_mask_cmp_pd_mask(there, a, ALL(middle), _CMP_LE_OQ) : _mm512_mask_cmp_pd_mask(there, a, ALL(middle), _CMP_LT_OQ), l = there&~k;
    int c = __builtin_popcount(k);
    __mmask8 first = (1u << c)-1;
    _mm512_mask_storeu_pd(v+less, first, _mm512_maskz_compress_pd(k, a)); _mm512_mask_storeu_pd(w+less, first, _mm512_maskz_compress_pd(k, b));
    _mm512_storeu_pd(room+more, _mm512_maskz_compress_pd(l, a)); _mm512_storeu_pd(rw+more, _mm512_maskz_compress_pd(l, b));
    total = _mm512_mask_add_pd(total, k, total, b);
    less += c; more += __builtin_popcount(l);
  }
  memcpy(v+less, room, 8*more); memcpy(w+less, rw, 8*more);
  *sum = _mm512_reduce_add_pd(total);
  return less;
}
#else
typedef struct { __m256d f0, f1, p0, p1; } Factors;
static inline void one_more4(Factors *f, __m256d x0, __m256d x1) {
  __m256d d0, d1;
  split_exp_mant4(_mm256_mul_pd(f->f0, x0), &f->f0, &d0);
  split_exp_mant4(_mm256_mul_pd(f->f1, x1), &f->f1, &d1);
  f->p0 = _mm256_add_pd(f->p0, d0);
  f->p1 = _mm256_add_pd(f->p1, d1);
}
static double logarithm_of(Factors f) {
  double x[8], p = hsum8_pd(f.p0, f.p1)*M_LN2, all = 1;
  _mm256_storeu_pd(x, f.f0); _mm256_storeu_pd(x+4, f.f1);
  for (int i = 0; i < 8; i++) all *= x[i];
  return p+log(all);
}
static I part_at(double *v, double *w, I n, double middle, int equal, double *room, double *sum) {
  I less = 0, more = 0;
  double *rw = room+n+8, total = 0;
  for (I i = 0; i < n; i++) {
    double a = v[i], b = w[i];
    if (equal ? a <= middle : a < middle) { v[less] = a; w[less] = b; total += b; less++; }
    else { room[more] = a; rw[more] = b; more++; }
  }
  memcpy(v+less, room, 8*more); memcpy(w+less, rw, 8*more);
  *sum = total;
  return less;
}
#endif
/* Weighted quantiles: how deep is the place at which the weights, added up from the shallowest place on, reach each of these parts of `all`? The places are split in two again and again, and only sides in which something is asked for are
   looked at: to sort them all took half of the time of together(). before: the weight of all that is shallower. room: 2 n+16 numbers */
static void quantiles(double *v, double *w, I n, double before, double all, const double *part, int from, int to, double *out, double *room) {
  while (from < to) {
    if (n <= 24) {
      for (I i = 1; i < n; i++) { double x = v[i], y = w[i]; I j = i-1; while (j >= 0 && v[j] > x) { v[j+1] = v[j]; w[j+1] = w[j]; j--; } v[j+1] = x; w[j+1] = y; }
      for (I i = 0; i < n; i++) { before += w[i]; while (from < to && before/all >= part[from]) out[from++] = v[i]; }
      while (from < to) out[from++] = v[n-1];
      return;
    }
    double x = v[n/4], y = v[n/2], z = v[3*n/4], middle = x < y ? (y < z ? y : x < z ? z : x) : (x < z ? x : y < z ? z : y), sum;
    I less = part_at(v, w, n, middle, 0, room, &sum);
    if (!less) less = part_at(v, w, n, middle, 1, room, &sum);    /* it is the smallest itself */
    int q = from;
    while (q < to && (before+sum)/all >= part[q]) q++;
    if (less == n) { while (from < to) out[from++] = middle; return; }
    quantiles(v, w, less, before, all, part, from, q, out, room);
    v += less; w += less; n -= less; before += sum; from = q;
  }
}
void together(const double *v, const double *w, I n, const double *sizes, const double *shares, I kinds, double often, double steps_, double *out) {
  I room = (n+7)/8*8;
  double *b = ROOM(8*room*(2+2*kinds)), *W = b+room, *slope = b+2*room, *share = slope+kinds*room, all = 0, strength = 0, some[16];
  for (I i = 0; i < room; i++) { b[i] = i < n ? v[i]*w[i] : 0; W[i] = i < n ? w[i] : 0; all += W[i]; strength += b[i]; }
  /* L(glitch of size s) is share exp(slope r^2). The largest exponent is taken out of each sum, or 100 sigma would run over */
#if HAS_AVX512
  Factors none = {ALL(1), _mm512_setzero_pd()};
  __m512d none_high = _mm512_setzero_pd();
  for (I i = 0; i < room; i += 8) {
    __m512d ww = _mm512_load_pd(W+i), bb = _mm512_load_pd(b+i), r2 = _mm512_mul_pd(bb, bb), high = _mm512_setzero_pd(), sum = high, x[8];
    for (I s = 0; s < kinds; s++) {
      __m512d s2 = ALL(sizes[s]*sizes[s]), one = _mm512_fmadd_pd(ww, s2, ALL(1)), a = _mm512_div_pd(_mm512_mul_pd(ALL(.5), s2), one);
      _mm512_store_pd(slope+s*room+i, a); _mm512_store_pd(share+s*room+i, _mm512_div_pd(ALL(often*exp(shares[s])), _mm512_sqrt_pd(one)));
      x[s] = _mm512_mul_pd(r2, a); high = _mm512_max_pd(high, x[s]);
    }
    sum = _mm512_mul_pd(ALL(1-often), power_of_e(_mm512_sub_pd(_mm512_setzero_pd(), high)));
    for (I s = 0; s < kinds; s++) sum = _mm512_fmadd_pd(_mm512_load_pd(share+s*room+i), power_of_e(_mm512_sub_pd(x[s], high)), sum);
    one_more(&none, sum); none_high = _mm512_add_pd(none_high, high);
  }
  double nothing = logarithm_of(none)+_mm512_reduce_add_pd(none_high);
#else
  Factors none = {ALL4(1), ALL4(1), _mm256_setzero_pd(), _mm256_setzero_pd()};
  __m256d none_h0 = _mm256_setzero_pd(), none_h1 = none_h0;
  for (I i = 0; i < room; i += 8) {
    __m256d sum2[2];
    for (int h = 0; h < 2; h++) {
      I off_i = i+4*h;
      __m256d ww = _mm256_load_pd(W+off_i), bb = _mm256_load_pd(b+off_i), r2 = _mm256_mul_pd(bb, bb), high = _mm256_setzero_pd(), x[8];
      for (I s = 0; s < kinds; s++) {
        __m256d s2 = ALL4(sizes[s]*sizes[s]), one = _mm256_fmadd_pd(ww, s2, ALL4(1)), a = _mm256_div_pd(_mm256_mul_pd(ALL4(.5), s2), one);
        _mm256_store_pd(slope+s*room+off_i, a); _mm256_store_pd(share+s*room+off_i, _mm256_div_pd(ALL4(often*exp(shares[s])), _mm256_sqrt_pd(one)));
        x[s] = _mm256_mul_pd(r2, a); high = _mm256_max_pd(high, x[s]);
      }
      __m256d sm = _mm256_mul_pd(ALL4(1-often), power_of_e4(_mm256_sub_pd(_mm256_setzero_pd(), high)));
      for (I s = 0; s < kinds; s++) sm = _mm256_fmadd_pd(_mm256_load_pd(share+s*room+off_i), power_of_e4(_mm256_sub_pd(x[s], high)), sm);
      sum2[h] = sm;
      if (h == 0) none_h0 = _mm256_add_pd(none_h0, high); else none_h1 = _mm256_add_pd(none_h1, high);
    }
    one_more4(&none, sum2[0], sum2[1]);
  }
  double nothing = logarithm_of(none)+hsum8_pd(none_h0, none_h1);
#endif
  /* where to begin: the mean, some quantiles, and the three strongest places */
  I many = 0, strong[3] = {-1, -1, -1};
  double mean = strength/all, *copy = ROOM(8*4*(n+8));
  static const double parts[7] = {.1, .25, .4, .5, .6, .75, .9};
  some[many++] = mean;
  memcpy(copy, v, 8*n); memcpy(copy+n, w, 8*n);
  quantiles(copy, copy+n, n, 0, all, parts, 0, 7, some+1, copy+2*n);
  many = 8;
  free(copy);
  for (I i = 0; i < n; i++) {
    double z = w[i]*v[i]*fabs(v[i]);
    for (int j = 0; j < 3; j++) if (strong[j] < 0 || z > w[strong[j]]*v[strong[j]]*fabs(v[strong[j]])) { for (int l = 2; l > j; l--) strong[l] = strong[l-1]; strong[j] = i; break; }
  }
  for (int j = 0; j < 3; j++) if (strong[j] >= 0) some[many++] = v[strong[j]];
  I left = 0;
  for (I i = 0; i < many; i++) if (some[i] > 0) { double x = some[i]; I j = left++-1; while (j >= 0 && some[j] > x) { some[j+1] = some[j]; j--; } some[j+1] = x; }
  many = left;
  if (!many) { out[0] = out[1] = 0; out[2] = mean; free(b); return; }
  double d = 0, much = 0, wide = 0;
  for (int round_ = 0; round_ < 3; round_++) {
    double best = -INFINITY, which = 0;
    for (I c = 0; c < many; c++) {
      double x = some[c];
#if HAS_AVX512
      __m512d D = ALL(x), half = ALL(.5*x), blur = ALL(x/steps_*(x/steps_)), half_blur = ALL(.5*(x/steps_)*(x/steps_)), total = _mm512_setzero_pd();
      Factors f = {ALL(1), _mm512_setzero_pd()};
      for (I i = 0; i < room; i += 8) {
        __m512d ww = _mm512_load_pd(W+i), bb = _mm512_load_pd(b+i), r = _mm512_fnmadd_pd(D, ww, bb), r2 = _mm512_mul_pd(r, r), less = one_over_root(_mm512_fmadd_pd(ww, blur, ALL(1))), own = _mm512_mul_pd(_mm512_mul_pd(r2, half_blur), _mm512_mul_pd(less, less)), high = own, sum, y[8];
        for (I s = 0; s < kinds; s++) { y[s] = _mm512_mul_pd(r2, _mm512_load_pd(slope+s*room+i)); high = _mm512_max_pd(high, y[s]); }
        sum = _mm512_mul_pd(_mm512_mul_pd(ALL(1-often), less), power_of_e(_mm512_sub_pd(own, high)));
        for (I s = 0; s < kinds; s++) sum = _mm512_fmadd_pd(_mm512_load_pd(share+s*room+i), power_of_e(_mm512_sub_pd(y[s], high)), sum);
        one_more(&f, sum);
        total = _mm512_add_pd(total, _mm512_fmadd_pd(D, _mm512_fnmadd_pd(half, ww, bb), high));
      }
      double z = 2*(_mm512_reduce_add_pd(total)+logarithm_of(f)-nothing);
#else
      __m256d D = ALL4(x), half = ALL4(.5*x), blur = ALL4(x/steps_*(x/steps_)), half_blur = ALL4(.5*(x/steps_)*(x/steps_)), tot0 = _mm256_setzero_pd(), tot1 = tot0;
      Factors f = {ALL4(1), ALL4(1), _mm256_setzero_pd(), _mm256_setzero_pd()};
      for (I i = 0; i < room; i += 8) {
        __m256d sum2[2];
        for (int h = 0; h < 2; h++) {
          I off_i = i+4*h;
          __m256d ww = _mm256_load_pd(W+off_i), bb = _mm256_load_pd(b+off_i), r = _mm256_fnmadd_pd(D, ww, bb), r2 = _mm256_mul_pd(r, r);
          __m256d less = one_over_root4(_mm256_fmadd_pd(ww, blur, ALL4(1))), own = _mm256_mul_pd(_mm256_mul_pd(r2, half_blur), _mm256_mul_pd(less, less)), high = own, y[8];
          for (I s = 0; s < kinds; s++) { y[s] = _mm256_mul_pd(r2, _mm256_load_pd(slope+s*room+off_i)); high = _mm256_max_pd(high, y[s]); }
          __m256d sm = _mm256_mul_pd(_mm256_mul_pd(ALL4(1-often), less), power_of_e4(_mm256_sub_pd(own, high)));
          for (I s = 0; s < kinds; s++) sm = _mm256_fmadd_pd(_mm256_load_pd(share+s*room+off_i), power_of_e4(_mm256_sub_pd(y[s], high)), sm);
          sum2[h] = sm;
          __m256d add = _mm256_fmadd_pd(D, _mm256_fnmadd_pd(half, ww, bb), high);
          if (h == 0) tot0 = _mm256_add_pd(tot0, add); else tot1 = _mm256_add_pd(tot1, add);
        }
        one_more4(&f, sum2[0], sum2[1]);
      }
      double z = 2*(hsum8_pd(tot0, tot1)+logarithm_of(f)-nothing);
#endif
      if (z > best) { best = z; which = x; }
    }
    d = which; much = best;
    wide = round_ ? wide/4 : fmax(1/sqrt(all), d/50);
    many = 9;
    for (int i = 0; i < 9; i++) some[i] = fmax(d+wide*(-2+.5*i), 1e-9);
  }
  out[0] = fmax(much, 0); out[1] = fmax(much+2*(nothing-n*log1p(-often)), 0); out[2] = d;
  free(b);
}
