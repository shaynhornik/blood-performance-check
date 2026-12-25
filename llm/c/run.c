// Llama2-architecture inference, f32, single thread. Greedy decoding from BOS.
// The same algorithm, in the same order of floating-point operations, as the Blood and Rust
// versions beside it. Checkpoint layout: llama2.c v0 (Karpathy).
//
// usage: run CHECKPOINT STEPS [START]
// prints: one line of token ids, then "tok/s <rate> elapsed_ns <ns> steps <n>"
#define _POSIX_C_SOURCE 199309L
#pragma STDC FP_CONTRACT OFF   // only the explicit FMA calls below are fused
#include <immintrin.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct { int dim, hidden, layers, heads, kv_heads, vocab, seq; } Config;

// By default every buffer starts on a 64-byte boundary, so no 32-byte load straddles two cache
// lines. With a third argument N, buffers come from malloc instead and start N floats into the
// block, as a Rust or Blood vector's would: that measures what the starting place costs.
static int start_at = -1;
static float *alloc_f(size_t n) {
    float *p;
    if (start_at >= 0) {
        p = malloc((n + 16) * sizeof(float));
        if (p) p += start_at;
    } else {
        p = aligned_alloc(64, ((n * sizeof(float)) + 63) / 64 * 64);
    }
    if (!p) { fprintf(stderr, "out of memory\n"); exit(1); }
    memset(p, 0, n * sizeof(float));
    return p;
}

// ((a0+a4)+(a2+a6)) + ((a1+a5)+(a3+a7))
static inline float reduce(__m256 s) {
    __m128 q = _mm_add_ps(_mm256_castps256_ps128(s), _mm256_extractf128_ps(s, 1));
    __m128 d = _mm_add_ps(q, _mm_movehl_ps(q, q));
    return _mm_cvtss_f32(_mm_add_ss(d, _mm_shuffle_ps(d, d, 1)));
}

// Dot product with four 8-lane FMA accumulators.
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

// out[r] = w[r] . x, for `rows` rows of length `cols`.
static void matmul(float *out, const float *x, const float *w, int rows, int cols) {
    for (int r = 0; r < rows; r++) out[r] = dot(w + (size_t)r * cols, x, cols);
}

// out = weight * x / rms(x)
static void rmsnorm(float *out, const float *x, const float *weight, int n) {
    float scale = 1.0f / sqrtf(dot(x, x, n) / (float)n + 1e-5f);
    __m256 s = _mm256_set1_ps(scale);
    int i = 0;
    for (; i + 8 <= n; i += 8)
        _mm256_storeu_ps(out + i, _mm256_mul_ps(_mm256_loadu_ps(weight + i), _mm256_mul_ps(s, _mm256_loadu_ps(x + i))));
}

// y += a * x
static inline void axpy(float *y, const float *x, float a, int n) {
    __m256 s = _mm256_set1_ps(a);
    int i = 0;
    for (; i + 8 <= n; i += 8)
        _mm256_storeu_ps(y + i, _mm256_fmadd_ps(s, _mm256_loadu_ps(x + i), _mm256_loadu_ps(y + i)));
}

// y += x
static inline void add(float *y, const float *x, int n) {
    int i = 0;
    for (; i + 8 <= n; i += 8)
        _mm256_storeu_ps(y + i, _mm256_add_ps(_mm256_loadu_ps(y + i), _mm256_loadu_ps(x + i)));
}

static int64_t now_ns(void);
// With -DPHASES the time spent in each part is added up: 0 matrix products, 1 attention, 2 the rest.
#ifdef PHASES
static int64_t phase[3], last_mark;
#define MARK(slot) do { if (last_mark) { int64_t n_ = now_ns(); phase[slot] += n_ - last_mark; last_mark = n_; } } while (0)
#else
#define MARK(slot) do { } while (0)
#endif

static int64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (int64_t)t.tv_sec * 1000000000LL + t.tv_nsec;
}

// Reads `n` floats in 64 KiB pieces.
static void read_f(FILE *f, float *dst, size_t n) {
    size_t done = 0;
    while (done < n) {
        size_t want = n - done < 16384 ? n - done : 16384;
        if (fread(dst + done, sizeof(float), want, f) != want) { fprintf(stderr, "short checkpoint\n"); exit(1); }
        done += want;
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: run CHECKPOINT STEPS\n"); return 2; }
    int steps = atoi(argv[2]);
    if (argc > 3) start_at = atoi(argv[3]) & 15;
    FILE *f = fopen(argv[1], "rb");
    if (!f) { fprintf(stderr, "cannot open %s\n", argv[1]); return 1; }
    Config c;
    if (fread(&c, sizeof(int), 7, f) != 7) { fprintf(stderr, "short header\n"); return 1; }
    int shared = c.vocab > 0;
    if (c.vocab < 0) c.vocab = -c.vocab;
    if (steps > c.seq) steps = c.seq;
    int dim = c.dim, hidden = c.hidden, L = c.layers, H = c.heads, V = c.vocab, hs = dim / H;
    if (dim % 8 || hidden % 8 || hs % 8) { fprintf(stderr, "sizes must be multiples of 8\n"); return 1; }

    float *emb = alloc_f((size_t)V * dim);          read_f(f, emb, (size_t)V * dim);
    float *rms_att = alloc_f((size_t)L * dim);      read_f(f, rms_att, (size_t)L * dim);
    float *wq = alloc_f((size_t)L * dim * dim);     read_f(f, wq, (size_t)L * dim * dim);
    float *wk = alloc_f((size_t)L * dim * dim);     read_f(f, wk, (size_t)L * dim * dim);
    float *wv = alloc_f((size_t)L * dim * dim);     read_f(f, wv, (size_t)L * dim * dim);
    float *wo = alloc_f((size_t)L * dim * dim);     read_f(f, wo, (size_t)L * dim * dim);
    float *rms_ffn = alloc_f((size_t)L * dim);      read_f(f, rms_ffn, (size_t)L * dim);
    float *w1 = alloc_f((size_t)L * hidden * dim);  read_f(f, w1, (size_t)L * hidden * dim);
    float *w2 = alloc_f((size_t)L * dim * hidden);  read_f(f, w2, (size_t)L * dim * hidden);
    float *w3 = alloc_f((size_t)L * hidden * dim);  read_f(f, w3, (size_t)L * hidden * dim);
    float *rms_final = alloc_f(dim);                read_f(f, rms_final, dim);
    float *wcls = emb;
    if (!shared) {
        fseek(f, (long)c.seq * hs * (long)sizeof(float), SEEK_CUR);   // two tables of seq * hs / 2
        wcls = alloc_f((size_t)V * dim);
        read_f(f, wcls, (size_t)V * dim);
    }
    fclose(f);

    // Rotation tables, worked out once: cos and sin of pos * 10000^(-2j/hs).
    float *rot_cos = alloc_f((size_t)steps * (hs / 2)), *rot_sin = alloc_f((size_t)steps * (hs / 2));
    for (int p = 0; p < steps; p++)
        for (int j = 0; j < hs / 2; j++) {
            float freq = 1.0f / powf(10000.0f, (float)(2 * j) / (float)hs);
            float angle = (float)p * freq;
            rot_cos[p * (hs / 2) + j] = cosf(angle);
            rot_sin[p * (hs / 2) + j] = sinf(angle);
        }

    float *x = alloc_f(dim), *xb = alloc_f(dim), *xb2 = alloc_f(dim), *q = alloc_f(dim);
    float *hb = alloc_f(hidden), *hb2 = alloc_f(hidden), *att = alloc_f(steps), *logits = alloc_f(V);
    float *kc = alloc_f((size_t)L * steps * dim), *vc = alloc_f((size_t)L * steps * dim);
    int *out = malloc(sizeof(int) * (size_t)(steps + 1));
    float inv_sqrt_hs = 1.0f / sqrtf((float)hs);

    int token = 1;   // BOS
    int64_t start = 0;
    for (int pos = 0; pos < steps; pos++) {
        if (pos == 1) {
            start = now_ns();
#ifdef PHASES
            last_mark = start;
#endif
        }
        memcpy(x, emb + (size_t)token * dim, sizeof(float) * dim);
        for (int l = 0; l < L; l++) {
            float *k = kc + ((size_t)l * steps + pos) * dim, *v = vc + ((size_t)l * steps + pos) * dim;
            rmsnorm(xb, x, rms_att + (size_t)l * dim, dim);
            MARK(2);
            matmul(q, xb, wq + (size_t)l * dim * dim, dim, dim);
            matmul(k, xb, wk + (size_t)l * dim * dim, dim, dim);
            matmul(v, xb, wv + (size_t)l * dim * dim, dim, dim);
            MARK(0);
            // Rotate each pair of q and of k by this position's angle.
            const float *rc = rot_cos + (size_t)pos * (hs / 2), *rs = rot_sin + (size_t)pos * (hs / 2);
            for (int i = 0; i < dim; i += 2) {
                float co = rc[(i % hs) / 2], si = rs[(i % hs) / 2];
                float q0 = q[i], q1 = q[i + 1], k0 = k[i], k1 = k[i + 1];
                q[i] = q0 * co - q1 * si;  q[i + 1] = q0 * si + q1 * co;
                k[i] = k0 * co - k1 * si;  k[i + 1] = k0 * si + k1 * co;
            }
            MARK(2);
            for (int h = 0; h < H; h++) {
                // This head's query, and its keys and values for position 0.
                const float *qh = q + h * hs;
                const float *k0 = kc + (size_t)l * steps * dim + h * hs, *v0 = vc + (size_t)l * steps * dim + h * hs;
                float top = -1e30f;
                for (int t = 0; t <= pos; t++) {
                    att[t] = dot(qh, k0 + (size_t)t * dim, hs) * inv_sqrt_hs;
                    if (att[t] > top) top = att[t];
                }
                float total = 0.0f;
                for (int t = 0; t <= pos; t++) { att[t] = expf(att[t] - top); total += att[t]; }
                float *o = xb + h * hs;
                memset(o, 0, sizeof(float) * hs);
                for (int t = 0; t <= pos; t++)
                    axpy(o, v0 + (size_t)t * dim, att[t] / total, hs);
            }
            MARK(1);
            matmul(xb2, xb, wo + (size_t)l * dim * dim, dim, dim);
            MARK(0);
            add(x, xb2, dim);
            rmsnorm(xb, x, rms_ffn + (size_t)l * dim, dim);
            MARK(2);
            matmul(hb, xb, w1 + (size_t)l * hidden * dim, hidden, dim);
            matmul(hb2, xb, w3 + (size_t)l * hidden * dim, hidden, dim);
            MARK(0);
            for (int i = 0; i < hidden; i++) hb[i] = hb[i] * (1.0f / (1.0f + expf(-hb[i]))) * hb2[i];
            MARK(2);
            matmul(xb, hb, w2 + (size_t)l * dim * hidden, dim, hidden);
            MARK(0);
            add(x, xb, dim);
        }
        rmsnorm(xb, x, rms_final, dim);
        MARK(2);
        matmul(logits, xb, wcls, V, dim);
        MARK(0);
        int best = 0;
        for (int i = 1; i < V; i++) if (logits[i] > logits[best]) best = i;
        token = best;
        out[pos] = token;
        MARK(2);
    }
    int64_t elapsed = now_ns() - start;
    for (int i = 0; i < steps; i++) printf(i ? " %d" : "%d", out[i]);
    printf("\ntok/s %.3f elapsed_ns %lld steps %d\n", (double)(steps - 1) * 1e9 / (double)elapsed, (long long)elapsed, steps);
#ifdef PHASES
    printf("phases matmul_ns %lld attention_ns %lld other_ns %lld\n", (long long)phase[0], (long long)phase[1], (long long)phase[2]);
#endif
    return 0;
}
