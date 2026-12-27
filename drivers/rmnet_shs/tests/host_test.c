#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
#define MAX_CPUS 8
#define INVALID_CPU -1
#include "functions.inc"
int main(void) {
    for (unsigned int mask=0; mask<256; ++mask) {
        unsigned int count=0;
        for (unsigned int cpu=0; cpu<8; ++cpu) {
            int expected=(mask & (1u<<cpu)) ? (int)count : INVALID_CPU;
            assert(rmnet_shs_idx_from_cpu(cpu,mask)==expected);
            if (expected!=INVALID_CPU) ++count;
        }
        assert(rmnet_shs_get_mask_len(mask)==(int)count);
    }
    puts("PASS: 2304 simulated RMNET CPU mask checks");
    return 0;
}
