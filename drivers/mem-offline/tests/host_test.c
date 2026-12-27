#include <assert.h>
#include <errno.h>
#include <stdio.h>
struct segment_info { signed long start_addr; unsigned long seg_size; };
static struct segment_info segments[] = { { 0x1000, 0x4000 }, { 0x5000, 0x2000 } };
static struct segment_info *segment_infos = segments;
static int num_segments = 2;
static unsigned long memory_block_size_bytes(void) { return 0x1000; }
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wsign-compare"
#include "functions.inc"
#pragma GCC diagnostic pop
int main(void)
{
    assert(get_segment_addr_to_idx(0x1000) == 0);
    assert(get_segment_addr_to_idx(0x4fff) == 0);
    assert(get_segment_addr_to_idx(0x5000) == 1);
    assert(get_segment_addr_to_idx(0x7000) == -EINVAL);
    assert(get_memblk_bits(-1, 0x1000) == -EINVAL);
    assert(get_memblk_bits(0, 0x1000) == 1);
    assert(get_memblk_bits(0, 0x3000) == 4);
    assert(get_memblk_bits(1, 0x7001) == -EINVAL);
    puts("PASS: 8 simulated memory segment checks");
}
