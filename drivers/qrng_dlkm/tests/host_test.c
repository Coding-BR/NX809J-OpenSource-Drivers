#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
typedef unsigned char u8;
struct crypto_rng { int unused; };
struct msm_rng_device { bool suspended; };
struct hwrng { unsigned long priv; };
static int calls;
static int msm_rng_direct_read(struct msm_rng_device *dev,void *data,size_t len) {
    (void)dev; (void)data; calls++; return (int)len;
}
#include "functions.inc"
int main(void) {
    struct msm_rng_device dev={0};
    struct hwrng rng={.priv=(unsigned long)&dev};
    char data[8];
    assert(msm_rng_read(&rng,data,sizeof(data),true)==8 && calls==1);
    dev.suspended=true;
    assert(msm_rng_read(&rng,data,sizeof(data),false)==0 && calls==1);
    assert(qrng_reset(NULL,NULL,0)==0);
    puts("PASS: 3 simulated QRNG control checks");
    return 0;
}
