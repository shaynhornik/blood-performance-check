// The vendor's encode test (benches/image/c/main.c) with the speed setting of each library open.
// usage: fair png LEVEL ITERS FILE.rgba    zlib level 1 to 9, libpng's own choice of filters
//        fair pngsub LEVEL ITERS FILE      the same with only the "sub" filter, the cheap choice
//        fair webp LEVEL ITERS FILE        lossless preset 0 (fastest) to 9
//        fair webpdefault 0 ITERS FILE     WebPEncodeLosslessRGBA, what the vendor timed
// FILE is the vendor's raw format: width and height as u32, then RGBA. Opaque pictures are written
// as RGB, as Blood's encoder does. Prints the size on stderr and the last file to OUT if set.
#include <png.h>
#include <setjmp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <webp/encode.h>
typedef struct { uint8_t *p; size_t n, cap; } Buf;
static void put(png_structp s, png_bytep d, size_t n) {
    Buf *b = png_get_io_ptr(s);
    if (b->n + n > b->cap) { b->cap = (b->n + n) * 2; b->p = realloc(b->p, b->cap); if (!b->p) exit(1); }
    memcpy(b->p + b->n, d, n); b->n += n;
}
static void nop(png_structp s) { (void)s; }
static Buf encode_png(const uint8_t *px, uint32_t w, uint32_t h, int level, int sub) {
    Buf b = {0};
    int opaque = 1;
    for (size_t i = 0; i < (size_t)w * h && opaque; i++) opaque = px[i * 4 + 3] == 255;
    png_structp s = png_create_write_struct(PNG_LIBPNG_VER_STRING, 0, 0, 0);
    png_infop info = png_create_info_struct(s);
    if (setjmp(png_jmpbuf(s))) exit(4);
    png_set_write_fn(s, &b, put, nop);
    png_set_compression_level(s, level);
    if (sub) png_set_filter(s, 0, PNG_FILTER_SUB);
    png_set_IHDR(s, info, w, h, 8, opaque ? PNG_COLOR_TYPE_RGB : PNG_COLOR_TYPE_RGBA, PNG_INTERLACE_NONE, PNG_COMPRESSION_TYPE_DEFAULT, PNG_FILTER_TYPE_DEFAULT);
    png_write_info(s, info);
    if (opaque) png_set_filler(s, 0, PNG_FILLER_AFTER);
    for (uint32_t y = 0; y < h; y++) png_write_row(s, px + (size_t)y * w * 4);
    png_write_end(s, 0);
    png_destroy_write_struct(&s, &info);
    return b;
}
static Buf encode_webp(const uint8_t *px, uint32_t w, uint32_t h, int level) {
    Buf b = {0};
    if (level < 0) { b.n = WebPEncodeLosslessRGBA(px, (int)w, (int)h, (int)w * 4, &b.p); return b; }
    WebPConfig c; WebPPicture pic; WebPMemoryWriter mw;
    if (!WebPConfigInit(&c) || !WebPConfigLosslessPreset(&c, level) || !WebPPictureInit(&pic)) exit(4);
    WebPMemoryWriterInit(&mw);
    pic.use_argb = 1; pic.width = (int)w; pic.height = (int)h; pic.writer = WebPMemoryWrite; pic.custom_ptr = &mw;
    if (!WebPPictureImportRGBA(&pic, px, (int)w * 4) || !WebPEncode(&c, &pic)) exit(4);
    WebPPictureFree(&pic);
    b.p = mw.mem; b.n = mw.size;
    return b;
}
int main(int argc, char **argv) {
    if (argc != 5) return 2;
    int level = atoi(argv[2]), iters = atoi(argv[3]);
    FILE *f = fopen(argv[4], "rb");
    uint32_t d[2];
    if (!f || fread(d, 4, 2, f) != 2) return 3;
    size_t n = (size_t)d[0] * d[1] * 4;
    uint8_t *px = malloc(n);
    if (!px || fread(px, 1, n, f) != n) return 3;
    fclose(f);
    Buf b = {0};
    for (int i = 0; i < iters; i++) {
        free(b.p);
        if (!strncmp(argv[1], "png", 3)) b = encode_png(px, d[0], d[1], level, !strcmp(argv[1], "pngsub"));
        else b = encode_webp(px, d[0], d[1], strcmp(argv[1], "webpdefault") ? level : -1);
    }
    if (getenv("OUT")) { f = fopen(getenv("OUT"), "wb"); if (!f || fwrite(b.p, 1, b.n, f) != b.n) return 5; fclose(f); }
    fprintf(stderr, "out=%zu\n", b.n);
    printf("ok w=%u h=%u\n", d[0], d[1]);
    return 0;
}
