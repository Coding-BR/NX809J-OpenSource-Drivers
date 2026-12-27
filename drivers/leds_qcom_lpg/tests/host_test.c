/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdint.h>
#include <limits.h>
#include <stdio.h>
#include <errno.h>
typedef uint64_t u64;
struct lpg_channel {
    unsigned int subtype, clk_sel, pre_div_sel, pre_div_exp, pwm_resolution_sel;
    u64 period;
};
#define BIT(n) (1UL << (n))
#define ARRAY_SIZE(a) (sizeof(a) / sizeof((a)[0]))
#define NSEC_PER_SEC 1000000000ULL
#define div64_u64(a,b) ((a)/(b))
#define DIV_ROUND_UP_ULL(a,b) (((a)+(b)-1)/(b))
#define ilog2(n) (63U - __builtin_clzll(n))
#include "functions.inc"
int main(void) {
    struct lpg_channel c = {0};
    assert(lpg_calc_freq(&c, 0) == -EINVAL);
    assert(lpg_calc_freq(&c, 1) == -EINVAL);
    assert(lpg_calc_freq(&c, 1000000) == 0 && c.period <= 1000000 && c.clk_sel > 0);
    assert(lpg_calc_freq(&c, 1000000000) == 0 && c.period <= 1000000000 && c.pre_div_exp <= LPG_MAX_M);
    assert(c.pwm_resolution_sel < 2);
    c.subtype = LPG_SUBTYPE_HI_RES_PWM;
    assert(lpg_calc_freq(&c, 1000000) == 0 && c.period <= 1000000 && c.clk_sel > 0);
    assert(c.pwm_resolution_sel < 8);
    assert(lpg_calc_freq(&c, UINT64_MAX) == 0 && c.pre_div_exp <= LPG_MAX_M);
    puts("PASS: 8 simulated LPG frequency checks");
    return 0;
}
