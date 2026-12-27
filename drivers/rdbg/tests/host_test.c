#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
struct smq_block_map { uint32_t index_read, num_blocks; uint8_t *map; };
#include "constants.inc"
#include "functions.inc"
int main(void) {
    uint8_t bits[5] = {0}; uint32_t index = 99;
    struct smq_block_map m = {0, 4, bits};
    assert(smq_blockmap_get(&m,&index,1) == SMQ_SUCCESS && index == 0);
    assert(smq_blockmap_get(&m,&index,2) == SMQ_SUCCESS && index == 1);
    assert(bits[1] == 2 && bits[2] == 1);
    smq_blockmap_put(&m,1); assert(!bits[1] && !bits[2]);
    memset(bits,1,4); assert(smq_blockmap_get(&m,&index,1) == SMQ_ENOMEMORY);
    assert(smq_blockmap_reset(&m) == SMQ_SUCCESS && !m.index_read && !bits[0]);
    m.map = NULL; assert(smq_blockmap_reset(&m) == SMQ_ENOMEMORY);
    puts("PASS: 6 simulated RDBG block map checks");
}
