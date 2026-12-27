#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint32_t u32;
#define APS_MAX_PRIO 5
#define RMNET_APS_MAJOR 0x9B6DU
#define RMNET_APS_LLC_MASK 0x0100
#define RMNET_APS_LLB_MASK 0x0200
static u8 aps2linux_prio_map[APS_MAX_PRIO] = {0, 6, 7, 8, 9};
struct rmnet_aps_flow {
    struct { unsigned int aps_prio; } info;
    int use_llc, use_llb;
    u32 skb_prio;
};
#include "functions.inc"
int main(void) {
    const unsigned int expected[] = {0, 6, 7, 8, 9, 0};
    for (unsigned int p = 0; p < 6; ++p)
        for (unsigned int flags = 0; flags < 4; ++flags) {
            struct rmnet_aps_flow f = {.info.aps_prio=p, .use_llc=flags&1, .use_llb=flags&2};
            rmnet_aps_cal_skb_prio(&f);
            u32 want = (RMNET_APS_MAJOR << 16) | expected[p];
            if (flags & 1) want |= RMNET_APS_LLC_MASK;
            if (flags & 2) want |= RMNET_APS_LLB_MASK;
            assert(f.skb_prio == want);
        }
    puts("PASS: 24 simulated RMNET priority checks");
    return 0;
}
