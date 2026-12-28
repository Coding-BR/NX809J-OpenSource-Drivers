#!/usr/bin/env python3
"""Run selected original Qualcomm M31 PHY callbacks with simulated providers."""
from pathlib import Path
import re
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source_path = Path(os.environ.get("QCOM_M31_SOURCE", root / "drivers/phy-qcom-m31-eusb2/phy-qcom-m31-eusb2.c"))
source = source_path.read_text()
fixed = os.environ.get("QCOM_M31_FIXED") == "1"
names = ["m31eusb2_phy_set_mode", "m31eusb2_phy_clocks", "m31eusb2_phy_power",
         "m31eusb2_phy_repeater_init", "m31eusb2_phy_init", "m31eusb2_phy_exit",
         "m31eusb2_phy_runtime_suspend", "m31eusb2_phy_runtime_resume"]

def extract(name):
    match = re.search(r"^static int " + re.escape(name) + r"\(", source, re.M)
    if not match:
        raise ValueError(name)
    start = source.index("{", match.end())
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if depth == 0:
            return source[match.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#define M31_EUSB_NUM_VREGS 3
#define USB_PHY_HS_PHY_CTRL_COMMON0 1
#define FSEL 7
#define FIELD_PREP(mask, val) ((val) & (mask))
#define dev_err(...) ((void)0)
#define dev_dbg(...) ((void)0)
#define mb() event('M')
#define udelay(n) event('d')
enum phy_mode { MODE_A, MODE_B };
struct m31eusb2_phy;
struct device { struct m31eusb2_phy *data; };
struct phy { struct device dev; struct m31eusb2_phy *data; };
struct clk { char id; };
struct reset_control { int unused; };
struct regulator_bulk_data { int unused; };
struct m31_eusb2_priv_data {
    const void *setup_seq, *override_seq, *reset_seq;
    int setup_seq_nregs, override_seq_nregs, reset_seq_nregs, fsel;
};
struct m31eusb2_phy {
    struct clk *ref_clk_src, *ref_clk;
    struct reset_control *reset;
    struct regulator_bulk_data *vregs;
    struct phy *repeater;
    const struct m31_eusb2_priv_data *data;
    enum phy_mode mode;
    void *base;
    bool clocks_enabled, power_enabled, repeater_enabled;
};
static char events[128], fail; static int count, eud;
static void event(char c) { assert(count < 126); events[count++] = c; events[count] = 0; }
static void reset_events(char failure) { count = 0; events[0] = 0; fail = failure; eud = 0; }
static struct m31eusb2_phy *phy_get_drvdata(struct phy *p) { return p->data; }
static struct m31eusb2_phy *dev_get_drvdata(struct device *d) { return d->data; }
static int phy_set_mode_ext(struct phy *p, enum phy_mode m, int sub) { assert(p && m == MODE_B && sub == 2); event('T'); return 0; }
static int clk_prepare_enable(struct clk *c) { assert(c); event(c->id); return fail == c->id ? -7 : 0; }
static void clk_disable_unprepare(struct clk *c) { assert(c); event(c->id + ('a' - 'A')); }
static int regulator_bulk_enable(int n, struct regulator_bulk_data *v) { assert(n == 3); event('V'); return fail == 'V' ? -7 : 0; }
static void regulator_bulk_disable(int n, struct regulator_bulk_data *v) { assert(n == 3); event('v'); }
static void m31eusb2_phy_update_eud_detect(struct m31eusb2_phy *p, bool on) { event(on ? 'E' : 'e'); }
static bool is_eud_debug_mode_active(struct m31eusb2_phy *p) { return eud; }
static int phy_init(struct phy *p) { assert(p); event('I'); return fail == 'I' ? -7 : 0; }
static void phy_exit(struct phy *p) { assert(p); event('i'); }
static void reset_control_assert(struct reset_control *r) { assert(r); event('['); }
static void reset_control_deassert(struct reset_control *r) { assert(r); event(']'); }
static int m31eusb2_phy_write_sequence(struct m31eusb2_phy *p, const void *seq, int n) { event('S'); return 0; }
static int m31eusb2_phy_write_readback(void *base, int off, int mask, int val) { event('W'); return 0; }
"""
main = r"""
int main(void) {
    struct clk a = {'A'}, b = {'B'};
    struct reset_control rst = {0};
    struct phy repeater = {0}, uphy = {0};
    struct m31_eusb2_priv_data data = {0};
    struct m31eusb2_phy p = { .ref_clk_src = &a, .ref_clk = &b, .reset = &rst,
        .repeater = &repeater, .data = &data };
    uphy.data = &p; uphy.dev.data = &p;
    reset_events(0); assert(!m31eusb2_phy_set_mode(&uphy, MODE_B, 2) && p.mode == MODE_B && !strcmp(events, "T"));
    reset_events(0); assert(!m31eusb2_phy_init(&uphy) && p.power_enabled && p.clocks_enabled && p.repeater_enabled && !strcmp(events, "VEIAB[d]SWSS"));
    reset_events(0); assert(!m31eusb2_phy_exit(&uphy) && !p.power_enabled && !p.clocks_enabled && !p.repeater_enabled && !strcmp(events, "baieMv"));
    reset_events(0); assert(!m31eusb2_phy_runtime_resume(&uphy.dev) && !strcmp(events, "AB"));
    reset_events(0); assert(!m31eusb2_phy_runtime_suspend(&uphy.dev) && !strcmp(events, "ba"));
    reset_events('V'); assert(m31eusb2_phy_init(&uphy) == -7 && !p.power_enabled && !strcmp(events, "V"));
#ifdef TEST_FIXED
    reset_events('I'); assert(m31eusb2_phy_init(&uphy) == -7 && !p.power_enabled && !p.repeater_enabled && !strcmp(events, "VEIeMv"));
    reset_events('A'); assert(m31eusb2_phy_init(&uphy) == -7 && !p.power_enabled && !p.repeater_enabled && !strcmp(events, "VEIAieMv"));
    reset_events('B'); assert(m31eusb2_phy_clocks(&p, true) == -7 && !p.clocks_enabled && !strcmp(events, "ABa"));
    reset_events(0); assert(!m31eusb2_phy_clocks(&p, false) && !strcmp(events, ""));
#else
    reset_events('I'); assert(!m31eusb2_phy_init(&uphy) && !p.power_enabled && !p.repeater_enabled && !strcmp(events, "VEIeMv"));
    reset_events('A'); assert(!m31eusb2_phy_init(&uphy) && !p.power_enabled && !p.repeater_enabled && !strcmp(events, "VEIAieMv"));
    reset_events('B'); assert(!m31eusb2_phy_clocks(&p, true) && p.clocks_enabled && !strcmp(events, "AB"));
    reset_events(0); assert(!m31eusb2_phy_clocks(&p, false) && !strcmp(events, "ba"));
#endif
    reset_events(0); eud = 1; assert(!m31eusb2_phy_init(&uphy) && !strcmp(events, "VEIAB"));
    puts("PASS: 11 simulated Qualcomm M31 PHY checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    *(["-DTEST_FIXED"] if fixed else []),
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
