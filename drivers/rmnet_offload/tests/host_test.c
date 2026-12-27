#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint64_t u64;
enum { RMNET_OFFLOAD_ENGINE_MODE_MIN, RMNET_OFFLOAD_ENGINE_MODE_ALL=0,
       RMNET_OFFLOAD_ENGINE_MODE_TCP, RMNET_OFFLOAD_ENGINE_MODE_UDP,
       RMNET_OFFLOAD_ENGINE_MODE_NONE };
#define RMNET_OFFLOAD_PROTO_TCP 6
#define RMNET_OFFLOAD_PROTO_UDP 17
#define RMNET_OFFLOAD_KNOB_ENGINE_MODE 0
static u64 mode;
static u64 rmnet_offload_knob_get(int knob) { (void)knob; return mode; }
#include "functions.inc"
int main(void) {
    const u8 protocols[] = {6, 17, 1};
    const bool expected[4][3] = {{1,1,1}, {1,0,0}, {0,1,0}, {0,0,0}};
    for (mode=0; mode<4; ++mode)
        for (unsigned int i=0; i<3; ++i)
            assert(rmnet_offload_engine_optimize_protocol(protocols[i]) == expected[mode][i]);
    puts("PASS: 12 simulated RMNET offload protocol checks");
    return 0;
}
