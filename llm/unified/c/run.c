// Llama2-architecture inference, f32 or Q8_0 weights, 1 to 64 threads. Greedy decoding from BOS.
// Same algorithm, same order of floating-point operations and same split of the work as the Rust
// and Blood versions beside it. Reads a llama2.c v0 checkpoint or the Q8_0 one quantize.py writes.
//
// usage: run CHECKPOINT STEPS THREADS [START [shared]]
// prints: one line of token ids, then "tok/s <rate> elapsed_ns <ns> steps <n>", then "state <hash>"
//
// Built with -fopenmp the parallel regions are OpenMP's. Built with -DPOOL they run on a persistent
// pthread pool with the same spin barrier as the other two languages. Nothing else differs.
#define _POSIX_C_SOURCE 200112L
#pragma STDC FP_CONTRACT OFF   // only the explicit FMA calls below are fused
#include <immintrin.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef POOL
#include <pthread.h>
#include <stdatomic.h>
#else
#include <omp.h>
#endif

#define MAX_THREADS 64
typedef struct { int dim, hidden, layers, heads, kv_heads, vocab, seq; } Config;

// By default every buffer starts on a 64-byte boundary. With START = N, buffers come from malloc and
// start N floats into the block, as a Rust or Blood vector's do.
static int start_at = -1;
static void *alloc_bytes(size_t bytes) {
    char *p;
    if (start_at >= 0) {
        p = malloc(bytes + 16 * sizeof(float));
        if (p) p += (size_t)start_at * sizeof(float);
    } else {
        p = aligned_alloc(64, (bytes + 63) / 64 * 64);
    }
    if (!p) { fprintf(stderr, "out of memory\n"); exit(1); }
    memset(p, 0, bytes);
    return p;
}
static float *alloc_f(size_t n) { return alloc_bytes(n * sizeof(float)); }

// ---- kernels ----

// ((a0+a4)+(a2+a6)) + ((a1+a5)+(a3+a7))
static inline float reduce(__m256 s) {
    __m128 q = _mm_add_ps(_mm256_castps256_ps128(s), _mm256_extractf128_ps(s, 1));
    __m128 d = _mm_add_ps(q, _mm_movehl_ps(q, q));
    return _mm_cvtss_f32(_mm_add_ss(d, _mm_shuffle_ps(d, d, 1)));
}

// Dot product with four 8-lane FMA accumulators. n is a multiple of 8.
static inline float dot(const float *a, const float *b, int n) {
    __m256 s0 = _mm256_setzero_ps(), s1 = s0, s2 = s0, s3 = s0;
    int i = 0;
    for (; i + 32 <= n; i += 32) {
        s0 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i), _mm256_loadu_ps(b + i), s0);
        s1 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i + 8), _mm256_loadu_ps(b + i + 8), s1);
        s2 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i + 16), _mm256_loadu_ps(b + i + 16), s2);
        s3 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i + 24), _mm256_loadu_ps(b + i + 24), s3);
    }
    for (; i + 8 <= n; i += 8)
        s0 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i), _mm256_loadu_ps(b + i), s0);
    return reduce(_mm256_add_ps(_mm256_add_ps(s0, s1), _mm256_add_ps(s2, s3)));
}

// The 32 products of one block, summed into eight integer lanes.
#ifdef Q8_MADDUBS   // the usual fast AVX2 way. Exact: values are within +-127, so no 16-bit pair overflows.
static inline __m256i block(const int8_t *w, const int8_t *x) {
    __m256i a = _mm256_loadu_si256((const __m256i *)w), b = _mm256_loadu_si256((const __m256i *)x);
    return _mm256_madd_epi16(_mm256_maddubs_epi16(_mm256_sign_epi8(b, b), _mm256_sign_epi8(a, b)), _mm256_set1_epi16(1));
}
#else
static inline __m256i block(const int8_t *w, const int8_t *x) {
    __m256i lo = _mm256_madd_epi16(_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i *)w)),
                                   _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i *)x)));
    __m256i hi = _mm256_madd_epi16(_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i *)(w + 16))),
                                   _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i *)(x + 16))));
    return _mm256_add_epi32(lo, hi);
}
#endif

#ifndef Q8_LANES
static inline int32_t block_sum(const int8_t *w, const int8_t *x) {
    __m256i m = block(w, x);
    __m128i a = _mm_add_epi32(_mm256_castsi256_si128(m), _mm256_extracti128_si256(m, 1));
    a = _mm_add_epi32(a, _mm_shuffle_epi32(a, 0xee));
    return _mm_cvtsi128_si32(_mm_add_epi32(a, _mm_shuffle_epi32(a, 0x55)));
}

// Q8_0 dot product. Each block's products are summed exactly, in integers. Eight blocks at a time
// are then scaled and FMA'd into eight float lanes, one lane a block; blocks left over go into one
// scalar. Every language can do this order well, so all three give the same bits.
static inline float dot_q8(const int8_t *w, const float *ws, const int8_t *x, const float *xs, int blocks) {
    __m256 s = _mm256_setzero_ps();
    int b = 0;
    for (; b + 8 <= blocks; b += 8) {
        const int8_t *p = w + 32 * b, *q = x + 32 * b;
        __m256i a = _mm256_hadd_epi32(_mm256_hadd_epi32(block(p, q), block(p + 32, q + 32)),
                                      _mm256_hadd_epi32(block(p + 64, q + 64), block(p + 96, q + 96)));
        __m256i d = _mm256_hadd_epi32(_mm256_hadd_epi32(block(p + 128, q + 128), block(p + 160, q + 160)),
                                      _mm256_hadd_epi32(block(p + 192, q + 192), block(p + 224, q + 224)));
        __m256i n = _mm256_add_epi32(_mm256_permute2x128_si256(a, d, 0x20), _mm256_permute2x128_si256(a, d, 0x31));
        s = _mm256_fmadd_ps(_mm256_cvtepi32_ps(n), _mm256_mul_ps(_mm256_loadu_ps(ws + b), _mm256_loadu_ps(xs + b)), s);
    }
    float rest = 0.0f;
    for (; b < blocks; b++) rest = fmaf((float)block_sum(w + 32 * b, x + 32 * b), ws[b] * xs[b], rest);
    return reduce(s) + rest;
}
#else
// The usual C order: integer lanes to floats block by block, two accumulators. It rounds differently
// from the other engines, so it is only for checking that the shared order does not slow C down.
static inline float dot_q8(const int8_t *w, const float *ws, const int8_t *x, const float *xs, int blocks) {
    __m256 s0 = _mm256_setzero_ps(), s1 = s0;
    int b = 0;
    for (; b + 2 <= blocks; b += 2) {
        s0 = _mm256_fmadd_ps(_mm256_cvtepi32_ps(block(w + 32 * b, x + 32 * b)), _mm256_set1_ps(ws[b] * xs[b]), s0);
        s1 = _mm256_fmadd_ps(_mm256_cvtepi32_ps(block(w + 32 * b + 32, x + 32 * b + 32)), _mm256_set1_ps(ws[b + 1] * xs[b + 1]), s1);
    }
    if (b < blocks) s0 = _mm256_fmadd_ps(_mm256_cvtepi32_ps(block(w + 32 * b, x + 32 * b)), _mm256_set1_ps(ws[b] * xs[b]), s0);
    return reduce(_mm256_add_ps(s0, s1));
}
#endif

// Quantizes x per block of 32: scale = max|x| / 127, values rounded to nearest, ties to even.
static void quantize(int8_t *q, float *s, const float *x, int blocks) {
    const __m256 mag = _mm256_castsi256_ps(_mm256_set1_epi32(0x7fffffff));
    const __m256i order = _mm256_setr_epi32(0, 4, 1, 5, 2, 6, 3, 7);
    for (int b = 0; b < blocks; b++) {
        const float *p = x + 32 * b;
        __m256 a0 = _mm256_loadu_ps(p), a1 = _mm256_loadu_ps(p + 8), a2 = _mm256_loadu_ps(p + 16), a3 = _mm256_loadu_ps(p + 24);
        __m256 m = _mm256_max_ps(_mm256_max_ps(_mm256_and_ps(a0, mag), _mm256_and_ps(a1, mag)),
                                 _mm256_max_ps(_mm256_and_ps(a2, mag), _mm256_and_ps(a3, mag)));
        __m128 h = _mm_max_ps(_mm256_castps256_ps128(m), _mm256_extractf128_ps(m, 1));
        h = _mm_max_ps(h, _mm_movehl_ps(h, h));
        float top = _mm_cvtss_f32(_mm_max_ss(h, _mm_shuffle_ps(h, h, 1)));
        float scale = top / 127.0f;
        s[b] = scale;
        __m256 inv = _mm256_set1_ps(scale != 0.0f ? 1.0f / scale : 0.0f);
        __m256i i01 = _mm256_packs_epi32(_mm256_cvtps_epi32(_mm256_mul_ps(a0, inv)), _mm256_cvtps_epi32(_mm256_mul_ps(a1, inv)));
        __m256i i23 = _mm256_packs_epi32(_mm256_cvtps_epi32(_mm256_mul_ps(a2, inv)), _mm256_cvtps_epi32(_mm256_mul_ps(a3, inv)));
        _mm256_storeu_si256((__m256i *)(q + 32 * b), _mm256_permutevar8x32_epi32(_mm256_packs_epi16(i01, i23), order));
    }
}

// ---- shared math ----
// The languages' own exp, sin, cos and pow differ in the last bit. With f32 weights that has not
// changed a token, and each engine uses its library's, as the first engines did. With Q8_0 weights
// one bit can move an activation to the next of 127 steps, so there all three use the code below. A
// fifth argument (any word) makes f32 runs use it too.

static inline float exp_shared(float x) {
    x = x < -87.0f ? -87.0f : x;
    x = x > 88.0f ? 88.0f : x;
    float t = x * 1.44269504f + 12582912.0f;   // the nearest whole number of ln 2s, in the low bits
    float n = t - 12582912.0f;
    float r = fmaf(n, -0.693359375f, x);
    r = fmaf(n, 2.12194440e-4f, r);
    float p = 1.9875691500e-4f;
    p = fmaf(p, r, 1.3981999507e-3f);
    p = fmaf(p, r, 8.3334519073e-3f);
    p = fmaf(p, r, 4.1665795894e-2f);
    p = fmaf(p, r, 1.6666665459e-1f);
    p = fmaf(p, r, 5.0000001201e-1f);
    p = fmaf(p, r, 1.0f);
    p = fmaf(p, r, 1.0f);
    uint32_t bits;
    memcpy(&bits, &t, 4);
    bits = (bits - 0x4b400000u + 127u) << 23;
    memcpy(&t, &bits, 4);
    return p * t;
}

// cos and sin of pos * 10000^(-2j/hs), by series and repeated rotation in double precision.
static void rotation_shared(float *co, float *si, int steps, int half) {
    for (int j = 0; j < half; j++) {
        double y = -9.210340371976184 * (double)j / (double)half / 1024.0, f = 1.0;
        for (int i = 8; i > 0; i--) f = 1.0 + f * y / (double)i;
        for (int i = 0; i < 10; i++) f = f * f;
        double c1 = 1.0, s1 = 1.0;
        for (int i = 11; i > 0; i--) {
            c1 = 1.0 - c1 * f * f / (double)((2 * i - 1) * (2 * i));
            s1 = 1.0 - s1 * f * f / (double)((2 * i) * (2 * i + 1));
        }
        s1 = s1 * f;
        double c = 1.0, s = 0.0;
        for (int p = 0; p < steps; p++) {
            co[p * half + j] = (float)c;
            si[p * half + j] = (float)s;
            double next = c * c1 - s * s1;
            s = s * c1 + c * s1;
            c = next;
        }
    }
}

// out = weight * x / rms(x)
static void rmsnorm(float *out, const float *x, const float *weight, int n) {
    __m256 s = _mm256_set1_ps(1.0f / sqrtf(dot(x, x, n) / (float)n + 1e-5f));
    for (int i = 0; i + 8 <= n; i += 8)
        _mm256_storeu_ps(out + i, _mm256_mul_ps(_mm256_loadu_ps(weight + i), _mm256_mul_ps(s, _mm256_loadu_ps(x + i))));
}

// y += a * x
static inline void axpy(float *y, const float *x, float a, int n) {
    __m256 s = _mm256_set1_ps(a);
    for (int i = 0; i + 8 <= n; i += 8)
        _mm256_storeu_ps(y + i, _mm256_fmadd_ps(s, _mm256_loadu_ps(x + i), _mm256_loadu_ps(y + i)));
}

// y += x
static inline void add(float *y, const float *x, int n) {
    for (int i = 0; i + 8 <= n; i += 8)
        _mm256_storeu_ps(y + i, _mm256_add_ps(_mm256_loadu_ps(y + i), _mm256_loadu_ps(x + i)));
}

// ---- model ----

typedef struct { float *f; int8_t *q; float *s; } Tensor;      // f32: f. Q8_0: q and s.
typedef struct { const float *f; const int8_t *q; const float *s; } Input;   // a vector, both forms

static Config c;
static int q8, shared_math, T, steps, hs;
static Tensor emb, wq, wk, wv, wo, w1, w2, w3, wcls;
static float *rms_att, *rms_ffn, *rms_final, *rot_cos, *rot_sin, inv_sqrt_hs;
static float *x, *xb, *xb2, *q, *k, *v, *hb, *logits, *xs;     // shared by all threads
static int8_t *xq;
typedef struct {                                               // one thread's own part
    float *kc, *vc, *att;
    float best; int best_at;
    char pad[128];
} Own;
static Own own[MAX_THREADS];

// Thread t's rows of n: equal parts, cut at even rows.
static inline int cut(int n, int t) { return t == T ? n : (int)((int64_t)n * t / T) & ~1; }

// out[r] = w[at + r] . in, for rows lo..hi of length cols.
static void matmul(float *restrict out, Input in, Tensor w, size_t at, int lo, int hi, int cols) {
    if (q8) {
        int blocks = cols / 32;
        const int8_t *wr = w.q + (at + lo) * cols;
        const float *sr = w.s + (at + lo) * blocks;
        for (int r = lo; r < hi; r++, wr += cols, sr += blocks) out[r] = dot_q8(wr, sr, in.q, in.s, blocks);
    } else {
        const float *wr = w.f + (at + lo) * cols;
        for (int r = lo; r < hi; r++, wr += cols) out[r] = dot(wr, in.f, cols);
    }
}

static inline float row_dot(Tensor w, size_t row, Input in, int cols) {
    if (q8) return dot_q8(w.q + row * cols, w.s + row * (cols / 32), in.q, in.s, cols / 32);
    return dot(w.f + row * cols, in.f, cols);
}

// The parallel steps. Thread t does its share of one of them.
enum { QKV, ATTENTION, OUT, UP, DOWN, CLASSIFY, STOP };

static void attention(int l, int pos, int t) {
    Own *me = &own[t];
    int h0 = c.heads * t / T, h1 = c.heads * (t + 1) / T, mine = (h1 - h0) * hs;
    float *att = me->att;
    float *keys = me->kc + (size_t)l * steps * mine, *values = me->vc + (size_t)l * steps * mine;
    const float *rc = rot_cos + (size_t)pos * (hs / 2), *rs = rot_sin + (size_t)pos * (hs / 2);
    for (int h = h0; h < h1; h++) {
        float *qh = q + h * hs;
        const float *kh = k + h * hs;
        float *k0 = keys + (h - h0) * hs, *v0 = values + (h - h0) * hs;
        // Rotate this head's query and key, and add the key and value to the cache.
        float *kn = k0 + (size_t)pos * mine;
        for (int j = 0; j < hs / 2; j++) {
            float co = rc[j], si = rs[j];
            float a = qh[2 * j], b = qh[2 * j + 1], d = kh[2 * j], e = kh[2 * j + 1];
            qh[2 * j] = a * co - b * si;  qh[2 * j + 1] = a * si + b * co;
            kn[2 * j] = d * co - e * si;  kn[2 * j + 1] = d * si + e * co;
        }
        memcpy(v0 + (size_t)pos * mine, v + h * hs, sizeof(float) * hs);
        float top = -1e30f;
        for (int i = 0; i <= pos; i++) {
            float a = dot(qh, k0 + (size_t)i * mine, hs) * inv_sqrt_hs;
            att[i] = a;
            if (a > top) top = a;
        }
        float total = 0.0f;
        if (shared_math) for (int i = 0; i <= pos; i++) att[i] = exp_shared(att[i] - top);
        else for (int i = 0; i <= pos; i++) att[i] = expf(att[i] - top);
        for (int i = 0; i <= pos; i++) total += att[i];
        float *o = xb + h * hs;
        memset(o, 0, sizeof(float) * hs);
        for (int i = 0; i <= pos; i++) axpy(o, v0 + (size_t)i * mine, att[i] / total, hs);
    }
}

static void share(int job, int l, int pos, int t) {
    int dim = c.dim, hidden = c.hidden;
    Input in = { xb, xq, xs };
    switch (job) {
    case QKV: {
        int lo = cut(dim, t), hi = cut(dim, t + 1);
        matmul(q, in, wq, (size_t)l * dim, lo, hi, dim);
        matmul(k, in, wk, (size_t)l * dim, lo, hi, dim);
        matmul(v, in, wv, (size_t)l * dim, lo, hi, dim);
        break;
    }
    case ATTENTION: attention(l, pos, t); break;
    case OUT: matmul(xb2, in, wo, (size_t)l * dim, cut(dim, t), cut(dim, t + 1), dim); break;
    case UP: {
        int hi = cut(hidden, t + 1);
        for (int r = cut(hidden, t); r < hi; r++) {
            float a = row_dot(w1, (size_t)l * hidden + r, in, dim), b = row_dot(w3, (size_t)l * hidden + r, in, dim);
            hb[r] = a * (1.0f / (1.0f + (shared_math ? exp_shared(-a) : expf(-a)))) * b;
        }
        break;
    }
    case DOWN: in.f = hb; matmul(xb2, in, w2, (size_t)l * dim, cut(dim, t), cut(dim, t + 1), hidden); break;
    case CLASSIFY: {
        int lo = cut(c.vocab, t), hi = cut(c.vocab, t + 1);
        matmul(logits, in, wcls, 0, lo, hi, dim);
        int at = lo;
        float best = lo < hi ? logits[lo] : -INFINITY;
        for (int i = lo + 1; i < hi; i++) if (logits[i] > best) { best = logits[i]; at = i; }
        own[t].best = best;
        own[t].best_at = at;
        break;
    }
    }
}

// ---- threads ----

#ifdef POOL
// Blood has no pause instruction that a program can reach, so its spin loops go without. -DNO_PAUSE
// builds this pool the same way.
#ifdef NO_PAUSE
#define RELAX() ((void)0)
#else
#define RELAX() _mm_pause()
#endif

// One word starts a step (its value changes every time), one word per worker ends it, each on its own
// 128 bytes.
static struct { _Alignas(128) _Atomic uint64_t n; int job, layer, pos; } go;
static struct { _Alignas(128) _Atomic uint64_t n; } done[MAX_THREADS];
static pthread_t pool[MAX_THREADS];

static void *worker(void *arg) {
    int t = (int)(intptr_t)arg;
    for (uint64_t turn = 1;; turn++) {
        while (atomic_load_explicit(&go.n, memory_order_acquire) != turn) RELAX();
        int job = go.job;
        if (job == STOP) return NULL;
        share(job, go.layer, go.pos, t);
        atomic_store_explicit(&done[t].n, turn, memory_order_release);
    }
}

static void run(int job, int l, int pos) {
    if (T == 1) { share(job, l, pos, 0); return; }
    uint64_t turn = atomic_load_explicit(&go.n, memory_order_relaxed) + 1;
    go.job = job;  go.layer = l;  go.pos = pos;
    atomic_store_explicit(&go.n, turn, memory_order_release);
    if (job == STOP) return;
    share(job, l, pos, 0);
    for (int t = 1; t < T; t++)
        while (atomic_load_explicit(&done[t].n, memory_order_acquire) != turn) RELAX();
}
static void pool_start(void) {
    for (int t = 1; t < T; t++)
        if (pthread_create(&pool[t], NULL, worker, (void *)(intptr_t)t)) { fprintf(stderr, "cannot start a thread\n"); exit(1); }
}
static void pool_stop(void) {
    if (T > 1) run(STOP, 0, 0);
    for (int t = 1; t < T; t++) pthread_join(pool[t], NULL);
}
#else
static void run(int job, int l, int pos) {
    if (T == 1) { share(job, l, pos, 0); return; }
    #pragma omp parallel num_threads(T)
    share(job, l, pos, omp_get_thread_num());
}
static void pool_start(void) {
    omp_set_dynamic(0);
    int got = 1;
    #pragma omp parallel num_threads(T)
    {
        #pragma omp single
        got = omp_get_num_threads();
    }
    if (got != T) { fprintf(stderr, "OpenMP gave %d threads, not %d\n", got, T); exit(1); }
}
static void pool_stop(void) {}
#endif

// ---- loading ----

// Reads in 64 KiB pieces.
static void read_bytes(FILE *f, void *dst, size_t bytes) {
    char *p = dst;
    while (bytes) {
        size_t want = bytes < 65536 ? bytes : 65536;
        if (fread(p, 1, want, f) != want) { fprintf(stderr, "short checkpoint\n"); exit(1); }
        p += want;  bytes -= want;
    }
}
static float *load_f(FILE *f, size_t n) {
    float *p = alloc_f(n);
    read_bytes(f, p, n * sizeof(float));
    return p;
}
static Tensor load(FILE *f, size_t n) {
    Tensor w = {0};
    if (!q8) { w.f = load_f(f, n); return w; }
    w.s = load_f(f, n / 32);
    w.q = alloc_bytes(n);
    read_bytes(f, w.q, n);
    return w;
}

static int64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (int64_t)t.tv_sec * 1000000000LL + t.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: run CHECKPOINT STEPS THREADS [START [shared]]\n"); return 2; }
    steps = atoi(argv[2]);
    T = atoi(argv[3]);
    if (T < 1 || T > MAX_THREADS) { fprintf(stderr, "THREADS must be 1 to %d\n", MAX_THREADS); return 2; }
    if (argc > 4) start_at = atoi(argv[4]) & 15;
    FILE *f = fopen(argv[1], "rb");
    if (!f) { fprintf(stderr, "cannot open %s\n", argv[1]); return 1; }
    int32_t version;
    if (fread(&c, 4, 1, f) != 1) { fprintf(stderr, "short header\n"); return 1; }
    q8 = memcmp(&c, "BQ80", 4) == 0;
    shared_math = q8 || argc > 5;
    if (q8) { if (fread(&version, 4, 1, f) != 1 || version != 1) { fprintf(stderr, "unknown Q8_0 version\n"); return 1; } }
    else rewind(f);
    if (fread(&c, 4, 7, f) != 7) { fprintf(stderr, "short header\n"); return 1; }
    int shared = c.vocab > 0;
    if (c.vocab < 0) c.vocab = -c.vocab;
    if (steps > c.seq) steps = c.seq;
    int dim = c.dim, hidden = c.hidden, H = c.heads, unit = q8 ? 32 : 8;
    hs = dim / H;
    if (dim % unit || hidden % unit || hs % 8) { fprintf(stderr, "sizes must be multiples of %d\n", unit); return 1; }
    size_t L = c.layers, V = c.vocab;

    emb = load(f, V * dim);
    rms_att = load_f(f, L * dim);
    wq = load(f, L * dim * dim);
    wk = load(f, L * dim * dim);
    wv = load(f, L * dim * dim);
    wo = load(f, L * dim * dim);
    rms_ffn = load_f(f, L * dim);
    w1 = load(f, L * hidden * dim);
    w2 = load(f, L * dim * hidden);
    w3 = load(f, L * hidden * dim);
    rms_final = load_f(f, dim);
    wcls = emb;
    if (!shared) {
        if (!q8) fseek(f, (long)c.seq * hs * 4, SEEK_CUR);   // two rotation tables of seq * hs / 2
        wcls = load(f, V * dim);
    }
    fclose(f);

    // Rotation tables, worked out once: cos and sin of pos * 10000^(-2j/hs).
    int half = hs / 2;
    rot_cos = alloc_f((size_t)steps * half);
    rot_sin = alloc_f((size_t)steps * half);
    if (shared_math) rotation_shared(rot_cos, rot_sin, steps, half);
    else for (int p = 0; p < steps; p++)
        for (int j = 0; j < half; j++) {
            float freq = 1.0f / powf(10000.0f, (float)(2 * j) / (float)hs);
            float angle = (float)p * freq;
            rot_cos[p * half + j] = cosf(angle);
            rot_sin[p * half + j] = sinf(angle);
        }
    inv_sqrt_hs = 1.0f / sqrtf((float)hs);

    x = alloc_f(dim);  xb = alloc_f(dim);  xb2 = alloc_f(dim);
    q = alloc_f(dim);  k = alloc_f(dim);   v = alloc_f(dim);
    hb = alloc_f(hidden);  logits = alloc_f(V);
    int widest = dim > hidden ? dim : hidden;
    xq = alloc_bytes(widest);  xs = alloc_f(widest / 32 + 1);
    for (int t = 0; t < T; t++) {
        size_t mine = (size_t)(H * (t + 1) / T - H * t / T) * hs;
        own[t].kc = alloc_f(L * steps * mine);
        own[t].vc = alloc_f(L * steps * mine);
        own[t].att = alloc_f(steps);
    }
    int *out = calloc((size_t)steps + 1, sizeof(int));
    pool_start();

    int token = 1;   // BOS
    int64_t start = 0;
    for (int pos = 0; pos < steps; pos++) {
        if (pos == 1) start = now_ns();
        if (q8) {
            const int8_t *e = emb.q + (size_t)token * dim;
            const float *es = emb.s + (size_t)token * (dim / 32);
            for (int i = 0; i < dim; i++) x[i] = (float)e[i] * es[i / 32];
        } else memcpy(x, emb.f + (size_t)token * dim, sizeof(float) * dim);
        for (int l = 0; l < (int)L; l++) {
            rmsnorm(xb, x, rms_att + (size_t)l * dim, dim);
            if (q8) quantize(xq, xs, xb, dim / 32);
            run(QKV, l, pos);
            run(ATTENTION, l, pos);
            if (q8) quantize(xq, xs, xb, dim / 32);
            run(OUT, l, pos);
            add(x, xb2, dim);
            rmsnorm(xb, x, rms_ffn + (size_t)l * dim, dim);
            if (q8) quantize(xq, xs, xb, dim / 32);
            run(UP, l, pos);
            if (q8) quantize(xq, xs, hb, hidden / 32);
            run(DOWN, l, pos);
            add(x, xb2, dim);
        }
        rmsnorm(xb, x, rms_final, dim);
        if (q8) quantize(xq, xs, xb, dim / 32);
        run(CLASSIFY, 0, pos);
        int t = 0;
        for (int i = 1; i < T; i++) if (own[i].best > own[t].best) t = i;
        token = own[t].best_at;
        out[pos] = token;
    }
    int64_t elapsed = now_ns() - start;
    pool_stop();
    for (int i = 0; i < steps; i++) printf(i ? " %d" : "%d", out[i]);
    printf("\ntok/s %.3f elapsed_ns %lld steps %d\n", (double)(steps - 1) * 1e9 / (double)elapsed, (long long)elapsed, steps);
    // FNV-1a over the bits of the last hidden state, worked out after the clock stopped. Tokens alone
    // are a weak check: a random model with shared output weights just repeats its input.
    uint32_t hash = 2166136261u, bits;
    for (int i = 0; i < dim; i++) { memcpy(&bits, x + i, 4); hash = (hash ^ bits) * 16777619u; }
    printf("state %08x\n", hash);
    return 0;
}
