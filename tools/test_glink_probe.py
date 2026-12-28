#!/usr/bin/env python3
"""Exercise the actual GLINK subsystem notification callback with host mocks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/glink_probe/glink_probe.c").read_text()
match = re.search(r"^static int glink_probe_ssr_cb\(.*?^\}", source, re.M | re.S)
if not match:
    raise ValueError("Missing GLINK callback")
prefix = r"""
#include <assert.h>
#include <stddef.h>
#include <stdio.h>
struct notifier_block { int unused; };
struct edge_info {
 void *dev; const char *glink_label; struct notifier_block nb;
 int (*register_fn)(struct edge_info *); void (*unregister_fn)(struct edge_info *);
};
#define container_of(p,t,m) ((t *)((char *)(p) - offsetof(t,m)))
#define GLINK_INFO(...) ((void)0)
#define QCOM_SSR_AFTER_POWERUP 1
#define QCOM_SSR_AFTER_SHUTDOWN 2
#define NOTIFY_DONE 0
static const char *dev_name(void *dev) { (void)dev; return "test"; }
static void trace_rproc_qcom_event(const char *a, const char *b, const char *c) {
 (void)a; (void)b; (void)c;
}
static int registered, unregistered;
static int reg_fn(struct edge_info *e) { (void)e; ++registered; return 0; }
static void unreg_fn(struct edge_info *e) { (void)e; ++unregistered; }
"""
suffix = r"""
int main(void) {
 struct edge_info e = {0, "test", {0}, reg_fn, unreg_fn};
 assert(glink_probe_ssr_cb(&e.nb, 1, NULL) == NOTIFY_DONE && registered == 1 && !unregistered);
 assert(glink_probe_ssr_cb(&e.nb, 2, NULL) == NOTIFY_DONE && registered == 1 && unregistered == 1);
 assert(glink_probe_ssr_cb(&e.nb, 3, NULL) == NOTIFY_DONE && registered == 1 && unregistered == 1);
 puts("PASS: 3 simulated GLINK notification checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text(prefix + match.group() + suffix)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
