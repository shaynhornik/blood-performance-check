// Times expf over the range the model uses: 50 million calls.
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <time.h>
int main(void) {
    struct timespec a, b;
    clock_gettime(CLOCK_MONOTONIC, &a);
    float acc = 0.0f;
    for (int r = 0; r < 50000; r++)
        for (int i = 0; i < 1000; i++) acc += expf(-12.0f + 0.016f * (float)i);
    clock_gettime(CLOCK_MONOTONIC, &b);
    double ns = (b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec);
    printf("exp ns/call %.2f sum %.6e\n", ns / 5e7, (double)acc);
    return 0;
}
