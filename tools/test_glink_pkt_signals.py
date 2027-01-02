#!/usr/bin/env python3
"""Exercise the vendor GLINK packet modem-signal conversion with host stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/offline_qcom_batch/glink_pkt.c").read_text()
match = re.search(r"^static int glink_pkt_tiocmset\(.*?^\}", source, re.M | re.S)
if not match:
    raise ValueError("Missing glink_pkt_tiocmset")
prefix = r"""
#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/ioctl.h>
#define __user
typedef uint32_t u32;
struct rpmsg_device { void *ept; };
struct glink_pkt_device { struct rpmsg_device *rpdev; };
static int read_error, calls;
static u32 last_set, last_clear;
#define get_user(v, p) (read_error ? -EFAULT : ((v) = *(p), 0))
#define GLINK_PKT_INFO(...) ((void)0)
static int qcom_glink_set_signals(void *ept, u32 set, u32 clear) {
 assert(ept); ++calls; last_set = set; last_clear = clear; return 17;
}
"""
suffix = r"""
int main(void) {
 int endpoint, value;
 struct rpmsg_device rp = { &endpoint };
 struct glink_pkt_device gp = { &rp };
 u32 mask = TIOCM_DTR | TIOCM_RTS | TIOCM_CD | TIOCM_RI;
 value = TIOCM_DTR | TIOCM_CTS;
 assert(glink_pkt_tiocmset(&gp, TIOCMBIS, &value) == 17 && last_set == TIOCM_DTR && !last_clear);
 assert(glink_pkt_tiocmset(&gp, TIOCMBIC, &value) == 17 && !last_set && last_clear == TIOCM_DTR);
 assert(glink_pkt_tiocmset(&gp, TIOCMSET, &value) == 17 && last_set == TIOCM_DTR && last_clear == (mask & ~TIOCM_DTR));
 value = -1;
 assert(glink_pkt_tiocmset(&gp, TIOCMSET, &value) == 17 && last_set == mask && !last_clear);
 value = 0;
 assert(glink_pkt_tiocmset(&gp, TIOCMSET, &value) == 17 && !last_set && last_clear == mask);
 read_error = 1;
 assert(glink_pkt_tiocmset(&gp, TIOCMSET, &value) == -EFAULT && calls == 5);
 puts("PASS: 6 simulated GLINK packet signal checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text(prefix + match.group() + suffix)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
