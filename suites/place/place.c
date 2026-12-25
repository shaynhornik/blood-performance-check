// LD_PRELOAD allocator that decides where every block of PLACE_MIN bytes or more starts, for any
// program that uses the C library's malloc (the C, Rust and Blood engines all do). The program
// itself is untouched.
//
//   PLACE_OFF=N      every such block is its own mapping and starts N bytes past a page boundary
//                    (N a multiple of 16). Without it blocks stay where glibc puts them.
//   PLACE_STAGGER=S  the k-th block starts k*S bytes later still (mod 4096), so that blocks do not
//                    share a page offset. S = 64 keeps the distance to a 64-byte line the same.
//   PLACE_MIN=N      smallest block handled (default 256)
//   PLACE_LOG=1      one line per block on stderr: call, bytes, address mod 4096, mod 64
//
// Build on the desktop: mkdir -p bin && gcc -O2 -shared -fPIC -o bin/place.so place.c -ldl
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <malloc.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

static void *(*r_malloc)(size_t), *(*r_realloc)(void *, size_t), *(*r_calloc)(size_t, size_t), *(*r_aligned)(size_t, size_t);
static int (*r_memalign)(void **, size_t, size_t);
static void (*r_free)(void *);
static char boot[65536];
static size_t boot_used, min_size = 256, stagger;
static long off = -1;
static int logging, ready, starting;

// Live placed blocks. The programs measured here hold a few dozen at a time.
#define SLOTS 8192
static struct { char *user, *map; size_t bytes, span; } live[SLOTS];
static size_t used, serial;
// The table is shared by all threads (Blood's workers allocate their own buffers).
static atomic_flag busy = ATOMIC_FLAG_INIT;
static void lock(void) { while (atomic_flag_test_and_set_explicit(&busy, memory_order_acquire)) { } }
static void unlock(void) { atomic_flag_clear_explicit(&busy, memory_order_release); }

static void start(void) {
    if (ready || starting) return;
    starting = 1;
    r_malloc = dlsym(RTLD_NEXT, "malloc");      r_realloc = dlsym(RTLD_NEXT, "realloc");
    r_calloc = dlsym(RTLD_NEXT, "calloc");      r_free = dlsym(RTLD_NEXT, "free");
    r_aligned = dlsym(RTLD_NEXT, "aligned_alloc"); r_memalign = dlsym(RTLD_NEXT, "posix_memalign");
    char *e;
    if ((e = getenv("PLACE_OFF"))) off = atol(e);
    if ((e = getenv("PLACE_STAGGER"))) stagger = strtoul(e, 0, 10);
    if ((e = getenv("PLACE_MIN"))) min_size = strtoul(e, 0, 10);
    logging = getenv("PLACE_LOG") != 0;
    ready = 1; starting = 0;
}
static void *from_boot(size_t n) {
    char *p = boot + boot_used;
    boot_used += (n + 15) / 16 * 16;
    if (boot_used > sizeof boot) abort();
    return p;
}
static int in_boot(void *p) { return (char *)p >= boot && (char *)p < boot + sizeof boot; }
static void *note(const char *how, void *p, size_t n) {
    if (logging && n >= min_size) {
        char line[128];
        int len = snprintf(line, sizeof line, "%s %zu page %d line %d\n", how, n, (int)((uintptr_t)p % 4096), (int)((uintptr_t)p % 64));
        if (write(2, line, (size_t)len) < 0) { }
    }
    return p;
}
static long find(void *p) {                      // call with the lock held
    for (size_t i = used; i-- > 0;) if (live[i].user == p) return (long)i;
    return -1;
}
static void *place(size_t n) {
    lock();
    size_t at = ((size_t)off + serial * stagger) % 4096;
    size_t span = (n + at + 4095) / 4096 * 4096;
    char *m = used == SLOTS ? MAP_FAILED : mmap(0, span, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (m == MAP_FAILED) { unlock(); errno = ENOMEM; return 0; }
    serial++;
    live[used].user = m + at; live[used].map = m; live[used].bytes = n; live[used].span = span;
    used++;
    unlock();
    return m + at;
}
// Unmaps p and says so if it is one of ours.
static int drop(void *p) {
    lock();
    long i = find(p);
    if (i >= 0) { munmap(live[i].map, live[i].span); live[i] = live[--used]; }
    unlock();
    return i >= 0;
}
static size_t placed_bytes(void *p) {            // 0 if p is not one of ours
    lock();
    long i = find(p);
    size_t n = i >= 0 ? live[i].bytes : 0;
    unlock();
    return n;
}
void *malloc(size_t n) {
    start();
    if (!ready) return from_boot(n);
    return note("malloc", off >= 0 && n >= min_size ? place(n) : r_malloc(n), n);
}
void *calloc(size_t a, size_t b) {
    start();
    if (!ready) return from_boot(a * b);
    size_t n;
    if (__builtin_mul_overflow(a, b, &n)) { errno = ENOMEM; return 0; }
    return note("calloc", off >= 0 && n >= min_size ? place(n) : r_calloc(a, b), n);
}
void free(void *p) {
    if (!p || in_boot(p)) return;
    start();
    if (off < 0 || !drop(p)) r_free(p);
}
void *realloc(void *p, size_t n) {
    start();
    if (!p) return malloc(n);
    if (off < 0 && !in_boot(p)) return note("realloc", r_realloc(p, n), n);
    size_t ours = placed_bytes(p);
    size_t had = ours ? ours : in_boot(p) ? (size_t)(boot + boot_used - (char *)p) : malloc_usable_size(p);
    if (!ours && n < min_size && !in_boot(p)) return r_realloc(p, n);
    void *q = n >= min_size && off >= 0 ? place(n) : r_malloc(n);
    if (!q) return 0;
    memcpy(q, p, had < n ? had : n);
    free(p);
    return note("realloc", q, n);
}
void *aligned_alloc(size_t align, size_t n) { start(); return note("aligned_alloc", r_aligned(align, n), n); }
int posix_memalign(void **out, size_t align, size_t n) {
    start();
    int r = r_memalign(out, align, n);
    if (!r) note("posix_memalign", *out, n);
    return r;
}
