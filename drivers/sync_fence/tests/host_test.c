#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
typedef unsigned int u32;
struct dma_fence_array { struct { unsigned long flags; } base; };
static struct { int wait_queue; } sync_dev;
static int bind_on_wait, waits;
#define SPEC_FENCE_FLAG_FENCE_ARRAY 16
#define SPEC_FENCE_FLAG_FENCE_ARRAY_BOUND 17
#define pr_err(...) ((void)0)
static bool test_bit(int bit, const unsigned long *flags) { return (*flags >> bit) & 1; }
static unsigned msecs_to_jiffies(u32 ms) { return ms; }
#define wait_event_timeout(queue, condition, ticks) ({ \
    (void)(queue); (void)(ticks); waits++; \
    if (bind_on_wait) fence_array->base.flags |= 1UL << SPEC_FENCE_FLAG_FENCE_ARRAY_BOUND; \
    (condition) ? 1 : 0; })
#include "functions.inc"
int main(void) {
    struct dma_fence_array f={0};
    assert(spec_sync_wait_bind_array(NULL,10)==-EINVAL);
    assert(spec_sync_wait_bind_array(&f,10)==-EINVAL);
    f.base.flags=1UL<<16;
    assert(spec_sync_wait_bind_array(&f,10)==-ETIMEDOUT && waits==1);
    bind_on_wait=1;
    assert(spec_sync_wait_bind_array(&f,10)==0 && waits==2);
    assert(spec_sync_wait_bind_array(&f,10)==0 && waits==2);
    puts("PASS: 5 simulated speculative fence checks");
    return 0;
}
