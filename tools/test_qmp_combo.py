#!/usr/bin/env python3
"""Run selected original QMP combo mode and clock callbacks with host mocks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/phy-qcom-qmp-combo"
source = (driver / "phy-qcom-qmp-combo.c").read_text()
names = ["qmp_combo_usb_set_mode", "qmp_combo_configure_dp_mode",
         "qmp_dp_pixel_clk_determine_rate", "qmp_dp_pixel_clk_recalc_rate",
         "qmp_dp_link_clk_determine_rate", "qmp_dp_link_clk_recalc_rate"]

def extract(name):
    m = re.search(r"^static (?:int|bool|unsigned long) " + name + r"\(", source, re.M)
    if not m:
        raise ValueError(name)
    start = source.index("{", m.end())
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if not depth:
            return source[m.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <errno.h>
#include "phy-qcom-qmp-dp-phy.h"
typedef unsigned int u32;
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
enum phy_mode { MODE_A, MODE_B };
enum { TYPEC_ORIENTATION_NORMAL, TYPEC_ORIENTATION_REVERSE };
struct clk_hw { int unused; };
struct clk_rate_request { unsigned long rate; };
struct phy_configure_opts_dp { unsigned int link_rate, lanes; };
struct qmp_combo {
    enum phy_mode mode; int dp_mode, orientation;
    struct phy_configure_opts_dp dp_opts;
    struct clk_hw dp_pixel_hw, dp_link_hw;
    unsigned int registers[16];
    char *dp_dp_phy;
};
struct phy { struct qmp_combo *data; };
static struct qmp_combo *phy_get_drvdata(struct phy *p) { return p->data; }
static void writel(unsigned int v, void *p) { *(unsigned int *)p = v; }
"""
main = r"""
int main(void) {
    struct qmp_combo q = {0}; struct phy phy = { &q };
    struct clk_rate_request req;
    const unsigned int rates[] = {1620, 2700, 5400, 8100};
    const unsigned long pixel[] = {810000000, 1350000000, 1350000000, 1350000000};
    q.dp_dp_phy = (char *)q.registers;
    assert(!qmp_combo_usb_set_mode(&phy, MODE_B, 2) && q.mode == MODE_B && q.dp_mode == 2);
    assert(!qmp_combo_usb_set_mode(&phy, MODE_A, 0) && q.mode == MODE_A && q.dp_mode == 2);
    for (int i = 0; i < 4; i++) {
        q.dp_opts.link_rate = rates[i];
        assert(qmp_dp_pixel_clk_recalc_rate(&q.dp_pixel_hw, 0) == pixel[i]);
        assert(qmp_dp_link_clk_recalc_rate(&q.dp_link_hw, 0) == rates[i] * 100000UL);
    }
    req.rate = 810000000; assert(!qmp_dp_pixel_clk_determine_rate(NULL, &req));
    req.rate = 1; assert(qmp_dp_pixel_clk_determine_rate(NULL, &req) == -EINVAL);
    req.rate = 540000000; assert(!qmp_dp_link_clk_determine_rate(NULL, &req));
    req.rate = 1; assert(qmp_dp_link_clk_determine_rate(NULL, &req) == -EINVAL);
    for (int reverse = 0; reverse < 2; reverse++) {
        for (int lanes = 2; lanes <= 4; lanes += 2) {
            q.orientation = reverse ? TYPEC_ORIENTATION_REVERSE : TYPEC_ORIENTATION_NORMAL;
            q.dp_opts.lanes = lanes;
            assert(qmp_combo_configure_dp_mode(&q) == reverse);
            unsigned int expected = DP_PHY_PD_CTL_PWRDN | DP_PHY_PD_CTL_AUX_PWRDN |
                DP_PHY_PD_CTL_PLL_PWRDN | DP_PHY_PD_CTL_DP_CLAMP_EN |
                ((lanes == 4 || reverse) ? DP_PHY_PD_CTL_LANE_0_1_PWRDN : 0) |
                ((lanes == 4 || !reverse) ? DP_PHY_PD_CTL_LANE_2_3_PWRDN : 0);
            assert(q.registers[QSERDES_DP_PHY_PD_CTL / 4] == expected &&
                   q.registers[QSERDES_DP_PHY_MODE / 4] == (reverse ? 0x4c : 0x5c));
        }
    }
    puts("PASS: 18 simulated QMP combo mode and clock checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-I", str(driver), "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
