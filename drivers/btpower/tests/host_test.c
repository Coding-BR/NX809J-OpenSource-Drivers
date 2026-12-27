/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#define DEFAULT_INVALID_VALUE (-1)
#define BT_POWER_SRC_SIZE 4
#define pr_err(...) ((void)0)
enum { BT_CORE, UWB_CORE, PLATFORM_CORE };
struct regulator { int voltage; };
struct vreg_data {
    struct regulator *reg;
    const char *name;
    bool is_enabled;
    struct { int crash; } indx;
};
static struct {
    int platform_state[BT_POWER_SRC_SIZE];
    int bt_state[BT_POWER_SRC_SIZE];
    int uwb_state[BT_POWER_SRC_SIZE];
} power_src;
static int reads;
static int regulator_get_voltage(struct regulator *r) { reads++; return r->voltage; }
#include "functions.inc"
int main(void) {
    struct regulator r = { 1800000 };
    struct vreg_data v = { &r, "test", true, { 2 } };
    set_pwr_srcs_status(NULL, BT_CORE);
    assert(reads == 0);
    set_pwr_srcs_status(&v, BT_CORE);
    assert(reads == 1 && power_src.bt_state[2] == 1800000);
    set_pwr_srcs_status(&v, UWB_CORE);
    assert(reads == 2 && power_src.uwb_state[2] == 1800000);
    set_pwr_srcs_status(&v, PLATFORM_CORE);
    assert(reads == 3 && power_src.platform_state[2] == 1800000);
    v.is_enabled = false;
    set_pwr_srcs_status(&v, BT_CORE);
    assert(reads == 3 && power_src.bt_state[2] == -1);
    v.is_enabled = true; r.voltage = -5;
    set_pwr_srcs_status(&v, UWB_CORE);
    assert(reads == 4 && power_src.uwb_state[2] == -5);
    set_pwr_srcs_status(&v, 99);
    assert(reads == 5 && power_src.platform_state[2] == 1800000);
    puts("PASS: 7 simulated Bluetooth regulator status checks");
    return 0;
}
