#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
#include "functions.inc"
int main(void) {
    assert(free_bytes(0,0,64)==64);
    assert(free_bytes(16,0,64)==48);
    assert(free_bytes(63,1,64)==2);
    assert(free_bytes(0,16,64)==16);
    assert(free_bytes(16,63,64)==47);
    assert(free_bytes(63,63,64)==64);
    puts("PASS: 6 simulated SMEM ring space checks");
    return 0;
}
