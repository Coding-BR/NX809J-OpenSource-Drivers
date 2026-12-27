/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
#define BIT(n) (1U << (n))
#define max_t(t, a, b) ((t)(a) > (t)(b) ? (t)(a) : (t)(b))
#define min_t(t, a, b) ((t)(a) < (t)(b) ? (t)(a) : (t)(b))
struct devfreq_msm_adreno_tz_data {
    bool fast_bus_hint;
    struct {
        uint64_t total_time, ram_time, ram_wait, gpu_time;
        u32 num, max, *up, *down;
        int32_t *p_up, *p_down;
        bool floating;
    } bus;
};
#include "functions.inc"
int main(void) {
    u32 up[3] = {0}, down[3] = {0};
    int32_t p_up[3] = {20, 50, 80}, p_down[3] = {0, 10, 30};
    struct devfreq_msm_adreno_tz_data p = {
        .bus = {.total_time = 100, .ram_time = 10000, .gpu_time = 90,
                .num = 3, .up = up, .down = down, .p_up = p_up, .p_down = p_down}
    };
    _update_cutoff(&p, 300);
    assert(p.bus.max == 300 && up[0] == 60 && up[2] == 240 && down[2] == 90);
    assert(generate_hint(&p, 0, 100, 50) == BUSMON_FLAG_FAST_HINT);
    assert(generate_hint(&p, 1, 100, 50) == 0);
    p.bus.gpu_time = 70;
    assert(generate_hint(&p, 0, 100, 50) == 0);
    p.bus.ram_time = 2000;
    assert(generate_hint(&p, 2, 100, 50) == BUSMON_FLAG_SLOW_HINT);
    assert(generate_hint(&p, 99, 100, 50) == BUSMON_FLAG_SLOW_HINT);
    p.fast_bus_hint = true; p.bus.ram_wait = 1920;
    assert(generate_hint(&p, 1, 100, 100) == BUSMON_FLAG_SUPER_FAST_HINT);
    p.bus.ram_wait = 1800;
    assert(generate_hint(&p, 1, 100, 100) == BUSMON_FLAG_FAST_HINT);
    p.bus.floating = true; p.bus.ram_time = 40000;
    assert(generate_hint(&p, 1, 100, 50) == BUSMON_FLAG_FAST_HINT && p.bus.max == 400);
    puts("PASS: 8 simulated GPU bandwidth hint checks");
    return 0;
}
