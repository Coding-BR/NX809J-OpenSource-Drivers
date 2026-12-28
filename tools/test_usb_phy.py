#!/usr/bin/env python3
"""Exercise selected original USB PHY callbacks with host-side kernel mocks."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
driver = sys.argv[1]
if driver == "phy-msm-m31-eusb2":
    names = ["msm_m31_eusb2_phy_notify_connect", "msm_m31_eusb2_phy_notify_disconnect",
             "msm_m31_eusb2_phy_vbus_draw_work", "msm_m31_eusb2_phy_set_power"]
    preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
#define dev_err(...) ((void)0)
#define dev_dbg(...) ((void)0)
#define dev_info(...) ((void)0)
#define POWER_SUPPLY_PROP_INPUT_CURRENT_LIMIT 1
struct device { int unused; };
struct usb_phy { struct device *dev; };
struct work_struct { int unused; };
struct power_supply { int unused; };
union power_supply_propval { int intval; };
enum usb_device_speed { USB_SPEED_UNKNOWN };
struct m31_eusb2_phy {
    struct usb_phy phy;
    bool cable_connected;
    unsigned int vbus_draw;
    struct work_struct vbus_draw_work;
    struct power_supply *usb_psy;
};
static struct power_supply supply;
static int scheduled, get_calls, set_calls, current, missing, set_result;
static bool schedule_work(struct work_struct *w) { assert(w); scheduled++; return true; }
static struct power_supply *power_supply_get_by_name(const char *name) {
    assert(!strcmp(name, "usb")); get_calls++; return missing ? NULL : &supply;
}
static int power_supply_set_property(struct power_supply *s, int prop, union power_supply_propval *v) {
    assert(s == &supply && prop == POWER_SUPPLY_PROP_INPUT_CURRENT_LIMIT);
    set_calls++; current = v->intval; return set_result;
}
"""
    main = r"""
int main(void) {
    struct m31_eusb2_phy p = {0};
    assert(msm_m31_eusb2_phy_notify_connect(&p.phy, 0) == 0 && p.cable_connected);
    assert(msm_m31_eusb2_phy_set_power(&p.phy, 0) == 0 && !scheduled && !p.vbus_draw);
    assert(msm_m31_eusb2_phy_set_power(&p.phy, 500) == 0 && scheduled == 1 && p.vbus_draw == 500);
    msm_m31_eusb2_phy_vbus_draw_work(&p.vbus_draw_work);
    assert(get_calls == 1 && set_calls == 1 && current == 500000 && p.usb_psy == &supply);
    assert(msm_m31_eusb2_phy_notify_disconnect(&p.phy, 0) == 0 && !p.cable_connected);
    assert(msm_m31_eusb2_phy_set_power(&p.phy, 0) == 0 && scheduled == 2 && !p.vbus_draw);
    set_result = -1; msm_m31_eusb2_phy_vbus_draw_work(&p.vbus_draw_work);
    assert(get_calls == 1 && set_calls == 2 && !current);
    p.usb_psy = NULL; missing = 1; msm_m31_eusb2_phy_vbus_draw_work(&p.vbus_draw_work);
    assert(get_calls == 2 && set_calls == 2);
    puts("PASS: 8 simulated M31 USB PHY checks");
    return 0;
}
"""
elif driver == "phy-msm-ssusb-qmp":
    names = ["msm_ssphy_qmp_notify_connect", "msm_ssphy_qmp_notify_disconnect"]
    preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
#define dev_dbg(...) ((void)0)
#define PHY_HOST_MODE 1
#define PHY_SS_DYNAMIC_POWERDOWN 2
#define GENPD_FLAG_ACTIVE_WAKEUP 1
#define GENPD_FLAG_ALWAYS_ON 2
#define USB3_PHY_POWER_DOWN_CONTROL 0
struct generic_pm_domain { unsigned int flags; };
#define pd_to_genpd(p) (p)
struct device { struct generic_pm_domain *pm_domain; };
struct usb_phy { struct device *dev; unsigned int flags; int notifier; };
struct msm_ssphy_qmp { struct usb_phy phy; bool cable_connected; char *base; unsigned int phy_reg[1]; };
enum usb_device_speed { USB_SPEED_UNKNOWN };
static char events[32]; static int count; static unsigned int written;
static void event(char c) { assert(count < 31); events[count++] = c; events[count] = 0; }
static int pm_runtime_resume(struct device *d) { assert(d); event('R'); return 0; }
static int pm_runtime_suspend(struct device *d) { assert(d); event('S'); return 0; }
static int atomic_notifier_call_chain(int *n, int value, struct usb_phy *p) {
    assert(n == &p->notifier); event(value ? 'C' : 'D'); return 0;
}
static void writel_relaxed(unsigned int value, void *p) { assert(p); written = value; event('W'); }
static unsigned int readl_relaxed(void *p) { assert(p); event('r'); return 0; }
static void reset(void) { count = 0; events[0] = 0; written = 99; }
"""
    main = r"""
int main(void) {
    char register_space[8];
    struct generic_pm_domain domain = {0};
    struct device dev = { &domain };
    struct msm_ssphy_qmp p = { .phy = { &dev, PHY_HOST_MODE, 0 }, .base = register_space };
    reset(); assert(!msm_ssphy_qmp_notify_connect(&p.phy, 0) && p.cable_connected && domain.flags == 3 && !strcmp(events, "C"));
    reset(); assert(!msm_ssphy_qmp_notify_disconnect(&p.phy, 0) && !p.cable_connected && !domain.flags && !written && !strcmp(events, "RDWrS"));
    p.phy.flags = PHY_HOST_MODE | PHY_SS_DYNAMIC_POWERDOWN; domain.flags = 3;
    reset(); assert(!msm_ssphy_qmp_notify_disconnect(&p.phy, 0) && domain.flags == 3 && !strcmp(events, "RDWrS"));
    p.phy.flags = 0; domain.flags = 0;
    reset(); assert(!msm_ssphy_qmp_notify_connect(&p.phy, 0) && p.cable_connected && !domain.flags && !strcmp(events, "C"));
    reset(); assert(!msm_ssphy_qmp_notify_disconnect(&p.phy, 0) && !p.cable_connected && written == 99 && !strcmp(events, "RDS"));
    dev.pm_domain = NULL; p.phy.flags = PHY_HOST_MODE;
    reset(); assert(!msm_ssphy_qmp_notify_connect(&p.phy, 0) && p.cable_connected && !strcmp(events, "C"));
    puts("PASS: 6 simulated QMP USB PHY checks");
    return 0;
}
"""
else:
    raise SystemExit("Unsupported driver")

source = (root / "drivers" / driver / (driver + ".c")).read_text()
def extract(name):
    match = re.search(r"^static (?:int|void) " + re.escape(name) + r"\(", source, re.M)
    if not match:
        raise ValueError("Function not found: " + name)
    start = source.index("{", match.end())
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if depth == 0:
            return source[match.start():pos + 1]
    raise ValueError("Unterminated function: " + name)

with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
