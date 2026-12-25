// LD_PRELOAD shim: reports where each large allocation lands relative to a 64-byte boundary.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static void *(*real_malloc)(size_t);
static void *(*real_realloc)(void *, size_t);
static int (*real_memalign)(void **, size_t, size_t);
static char boot[65536];
static size_t boot_used;
static int inside;

static void note(const char *how, void *p, size_t n) {
    if (n < 1000000 || inside) return;
    inside = 1;
    char line[128];
    int len = snprintf(line, sizeof line, "%s %zu bytes -> address mod 64 = %d\n", how, n, (int)((uintptr_t)p % 64));
    if (write(2, line, (size_t)len) < 0) { }
    inside = 0;
}
void *malloc(size_t n) {
    if (!real_malloc) {
        if (inside) { void *p = boot + boot_used; boot_used += (n + 15) / 16 * 16; return p; }
        inside = 1; real_malloc = dlsym(RTLD_NEXT, "malloc"); inside = 0;
    }
    void *p = real_malloc(n); note("malloc", p, n); return p;
}
void *realloc(void *old, size_t n) {
    if (!real_realloc) real_realloc = dlsym(RTLD_NEXT, "realloc");
    void *p = real_realloc(old, n); note("realloc", p, n); return p;
}
int posix_memalign(void **out, size_t align, size_t n) {
    if (!real_memalign) real_memalign = dlsym(RTLD_NEXT, "posix_memalign");
    int r = real_memalign(out, align, n);
    if (n >= 1000000 && !inside) { inside = 1; char line[128]; int len = snprintf(line, sizeof line, "posix_memalign(align %zu) %zu bytes -> address mod 64 = %d\n", align, n, (int)((uintptr_t)*out % 64)); if (write(2, line, (size_t)len) < 0) { } inside = 0; }
    return r;
}
