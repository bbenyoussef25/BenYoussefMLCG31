/* SmallCrush on the prime-modulus MLCG m = 2^31-1, a = 62,089,911 (Listing 1 of the manuscript) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "unif01.h"
#include "bbattery.h"

static const int64_t M = 2147483647;      /* 2^31 - 1 */
static int64_t A0 = 62089911;
static int64_t A;                           /* multiplier in use (a or a^P mod m) */
static int64_t state;

static double mlcg01(void) {               /* Listing 1: returns x/m in (0,1) */
    state = (A * state) % M;
    return (double)state / (double)M;
}
static int64_t powmod(int64_t a, int64_t e) {   /* a^e mod m, square-and-multiply */
    int64_t r = 1; a %= M;
    while (e) { if (e & 1) r = (r * a) % M; a = (a * a) % M; e >>= 1; }
    return r;
}
int main(int argc, char **argv) {
    /* usage: sc <seed y1> <P> <i>   (P = 1: serial generator; else stream i of P under leaping) */
    if (argc > 4) A0 = atoll(argv[4]); int64_t y1 = atoll(argv[1]); int64_t P = atoll(argv[2]); int64_t i = atoll(argv[3]);
    A = powmod(A0, P);                                  /* leap multiplier A = a^P mod m (Eq. 9) */
    state = (powmod(A0, i - 1) * y1) % M;               /* processor seed a^(i-1) y1 mod m (Eq. 10) */
    char name[128]; snprintf(name, sizeof name, "MLCG a=%lld seed=%lld P=%lld i=%lld", (long long)A0, (long long)y1, (long long)P, (long long)i);
    unif01_Gen *gen = unif01_CreateExternGen01(name, mlcg01);
    bbattery_SmallCrush(gen);
    printf("PVALS");
    for (int k = 0; k < bbattery_NTests; k++) printf("\t%s=%.3g", bbattery_TestNames[k], bbattery_pVal[k]);
    printf("\n");
    unif01_DeleteExternGen01(gen);
    return 0;
}
