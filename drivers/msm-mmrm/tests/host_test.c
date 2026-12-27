#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
#include "../include/dt-bindings/regulator/qcom,rpmh-regulator-levels.h"
#include "levels.inc"
struct clk { int voltage; };
struct mmrm_sw_clk_client_tbl_entry { struct clk *clk; u32 clk_src_id; };
static long clk_round_rate(struct clk *c, unsigned long rate) { return rate; }
static int qcom_clk_get_voltage(struct clk *c, unsigned long rate) { return c->voltage; }
#define d_mpr_e(...) ((void)0)
#define d_mpr_h(...) ((void)0)
#include "functions.inc"
int main(void) {
    struct clk clock = {0};
    struct mmrm_sw_clk_client_tbl_entry entry = { &clock, 1 };
    u32 level;
    for (unsigned i=0; i<MMRM_VDD_LEVEL_MAX; i++) {
        clock.voltage=mmrm_sw_vdd_corner[i];
        assert(mmrm_sw_get_req_level(&entry,100,&level)==0 &&
               level==(i==MMRM_VDD_LEVEL_LOW_SVS_D1 ? MMRM_VDD_LEVEL_LOW_SVS : i));
    }
    clock.voltage=0;
    assert(mmrm_sw_get_req_level(&entry,100,&level)==0 && level==MMRM_VDD_LEVEL_LOW_SVS);
    clock.voltage=-1;
    assert(mmrm_sw_get_req_level(&entry,100,&level)==-1);
    clock.voltage=65;
    assert(mmrm_sw_get_req_level(&entry,100,&level)==-EINVAL);
    clock.voltage=417;
    assert(mmrm_sw_get_req_level(&entry,100,&level)==417);
    puts("PASS: 13 simulated MMRM voltage level checks");
    return 0;
}
