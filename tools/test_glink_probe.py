#!/usr/bin/env python3
"""Exercise GLINK notification and transport callbacks with host mocks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/glink_probe/glink_probe.c").read_text()
names = ("glink_probe_ssr_cb", "glink_probe_smem_reg", "glink_probe_smem_unreg",
         "glink_probe_spss_reg", "glink_probe_spss_unreg")
functions = []
for name in names:
    match = re.search(r"^static int " + name + r"\(.*?^\}|^static void " + name + r"\(.*?^\}",
                      source, re.M | re.S)
    if not match:
        raise ValueError("Missing GLINK callback: " + name)
    functions.append(match.group())
prefix = r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
struct notifier_block { int unused; };
struct edge_info {
 void *dev, *node, *glink; const char *glink_label; struct notifier_block nb;
 int (*register_fn)(struct edge_info *); void (*unregister_fn)(struct edge_info *);
};
#define container_of(p,t,m) ((t *)((char *)(p) - offsetof(t,m)))
#define GLINK_INFO(...) ((void)0)
#define GLINK_ERR(dev, ...) ((void)(dev))
#define IS_ERR_OR_NULL(p) (!(p) || (uintptr_t)(p) > (uintptr_t)-4096)
#define QCOM_SSR_AFTER_POWERUP 1
#define QCOM_SSR_AFTER_SHUTDOWN 2
#define NOTIFY_DONE 0
static const char *dev_name(void *dev) { (void)dev; return "test"; }
static void trace_rproc_qcom_event(const char *a, const char *b, const char *c) {
 (void)a; (void)b; (void)c;
}
static int registered, unregistered, starts, smem_unregs, spss_unregs;
static void *result, *last_start;
static void *qcom_glink_smem_register(void *dev, void *node) {
 (void)dev; (void)node; return result;
}
static void *qcom_glink_spss_register(void *dev, void *node) {
 (void)dev; (void)node; return result;
}
static int qcom_glink_smem_start(void *p) { ++starts; last_start = p; return 0; }
static void qcom_glink_smem_unregister(void *p) { assert(p); ++smem_unregs; }
static void qcom_glink_spss_unregister(void *p) { assert(p); ++spss_unregs; }
static int reg_fn(struct edge_info *e) { (void)e; ++registered; return 0; }
static void unreg_fn(struct edge_info *e) { (void)e; ++unregistered; }
"""
suffix = r"""
int main(void) {
 int handle;
 struct edge_info e = {0, 0, 0, "test", {0}, reg_fn, unreg_fn};
 assert(glink_probe_ssr_cb(&e.nb, 1, NULL) == NOTIFY_DONE && registered == 1 && !unregistered);
 assert(glink_probe_ssr_cb(&e.nb, 2, NULL) == NOTIFY_DONE && registered == 1 && unregistered == 1);
 assert(glink_probe_ssr_cb(&e.nb, 3, NULL) == NOTIFY_DONE && registered == 1 && unregistered == 1);
 result = &handle;
 assert(glink_probe_smem_reg(&e) == 0 && e.glink == &handle && starts == 1 && last_start == &handle);
 glink_probe_smem_unreg(&e);
 assert(!e.glink && smem_unregs == 1);
 result = (void *)(uintptr_t)-5;
 assert(glink_probe_smem_reg(&e) == 0 && !e.glink && starts == 2 && !last_start);
 glink_probe_smem_unreg(&e);
 assert(smem_unregs == 1);
 result = &handle;
 assert(glink_probe_spss_reg(&e) == 0 && e.glink == &handle);
 glink_probe_spss_unreg(&e);
 assert(!e.glink && spss_unregs == 1);
 result = NULL;
 assert(glink_probe_spss_reg(&e) == 0 && !e.glink);
 glink_probe_spss_unreg(&e);
 assert(spss_unregs == 1);
 puts("PASS: 11 simulated GLINK notification and transport checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text(prefix + "\n".join(functions) + suffix)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
