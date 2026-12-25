// What a float array's starting address costs a four-accumulator 8-lane FMA dot product.
// The same program as rust/ and blood/ beside it.
//
// usage: dotbench KERNEL FLOATS REPS ROUNDS SHIFT
//   KERNEL dot: a and b both hold FLOATS floats.   mv: a holds rows of 288 floats, b holds 288.
//   Every pairing of a start for a (0..15 floats) and a start for b (0..15) is timed REPS passes
//   per round. SHIFT moves b by that many more floats (512 = half a page).
// prints: "base A B" (address mod 4096 of each block), "round start_a start_b ns" lines, "sum BITS"
#define _POSIX_C_SOURCE 199309L
#pragma STDC FP_CONTRACT OFF
#include <immintrin.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define COLS 288

static inline float reduce(__m256 s) {
    __m128 q = _mm_add_ps(_mm256_castps256_ps128(s), _mm256_extractf128_ps(s, 1));
    __m128 d = _mm_add_ps(q, _mm_movehl_ps(q, q));
    return _mm_cvtss_f32(_mm_add_ss(d, _mm_shuffle_ps(d, d, 1)));
}
static inline float dot(const float *a, const float *b, size_t n) {
    __m256 s0 = _mm256_setzero_ps(), s1 = s0, s2 = s0, s3 = s0;
    size_t i = 0;
    for (; i + 32 <= n; i += 32) {
        s0 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i), _mm256_loadu_ps(b + i), s0);
        s1 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i + 8), _mm256_loadu_ps(b + i + 8), s1);
        s2 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i + 16), _mm256_loadu_ps(b + i + 16), s2);
        s3 = _mm256_fmadd_ps(_mm256_loadu_ps(a + i + 24), _mm256_loadu_ps(b + i + 24), s3);
    }
    return reduce(_mm256_add_ps(_mm256_add_ps(s0, s1), _mm256_add_ps(s2, s3)));
}
static int64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (int64_t)t.tv_sec * 1000000000LL + t.tv_nsec;
}
static inline size_t hide(size_t v) { __asm__ volatile("" : "+r"(v) : : "memory"); return v; }

// The row length is a run-time value and every row's result is stored, as in the inference
// program. With a constant length and no store, clang and rustc copy b into aligned stack slots
// once and the cost of b's starting place disappears.
__attribute__((noinline)) static float pass(float *out, const float *a, const float *b, size_t n, size_t cols, int mv) {
    if (!mv) return dot(a, b, n);
    size_t rows = n / cols;
    for (size_t r = 0; r < rows; r++) out[r] = dot(a + r * cols, b, cols);
    return out[rows - 1];
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: dotbench KERNEL FLOATS REPS ROUNDS SHIFT\n"); return 2; }
    int mv = !strcmp(argv[1], "mv");
    size_t n = strtoull(argv[2], 0, 10), reps = strtoull(argv[3], 0, 10), rounds = strtoull(argv[4], 0, 10), shift = strtoull(argv[5], 0, 10);
    size_t nb = mv ? COLS : n;
    float *out = malloc((n / COLS + 1024) * sizeof(float));
    float *a = malloc((n + 1040) * sizeof(float)), *b = malloc((nb + 1040) * sizeof(float));
    int64_t *took = malloc(rounds * 256 * sizeof(int64_t));
    if (!a || !b || !took || !out) return 1;
    memset(out, 0, (n / COLS + 1024) * sizeof(float));
    for (size_t i = 0; i < n + 1040; i++) a[i] = ((float)(i % 61) - 30.0f) / 64.0f;
    for (size_t i = 0; i < nb + 1040; i++) b[i] = ((float)(i % 53) - 26.0f) / 64.0f;
    memset(took, 0, rounds * 256 * sizeof(int64_t));
    float acc = 0.0f;
    for (size_t r = 0; r < rounds; r++)
        for (size_t c = 0; c < 256; c++) {
            size_t k = (c * 97 + r * 31) % 256, oa = k / 16, ob = k % 16 + shift;
            acc += pass(out, a + hide(oa), b + hide(ob), n, hide(COLS), mv);          // warm, not timed
            int64_t t = now_ns();
            for (size_t p = 0; p < reps; p++) acc += pass(out, a + hide(oa), b + hide(ob), n, hide(COLS), mv);
            took[r * 256 + k] = now_ns() - t;
        }
    printf("base %d %d\n", (int)((uintptr_t)a % 4096), (int)((uintptr_t)b % 4096));
    for (size_t r = 0; r < rounds; r++)
        for (size_t k = 0; k < 256; k++) printf("%zu %zu %zu %lld\n", r, k / 16, k % 16, (long long)took[r * 256 + k]);
    uint32_t bits; memcpy(&bits, &acc, 4);
    printf("sum %u\n", bits);
    return 0;
}
