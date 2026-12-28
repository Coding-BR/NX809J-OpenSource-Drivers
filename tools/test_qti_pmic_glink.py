#!/usr/bin/env python3
"""Check the original PMIC GLINK restart notification callbacks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qti-pmic-glink/qti_pmic_glink.c").read_text()

def extract(name):
    m = re.search(r"^static (?:int|void) " + name + r"\([^;{}]*\)\s*\{", source, re.M)
    if not m:
        raise ValueError(name)
    start = m.end() - 1
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if not depth:
            return source[m.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
#define atomic_set(p, v) (*(p) = (v))
#define pmic_glink_dbg(...) ((void)0)
enum { QCOM_SSR_BEFORE_SHUTDOWN = 1, QCOM_SSR_AFTER_POWERUP = 2 };
enum { SERVREG_SERVICE_STATE_DOWN = 3, SERVREG_SERVICE_STATE_UP = 4 };
enum { PMIC_GLINK_STATE_DOWN = 5, NOTIFY_DONE = 0 };
struct notifier_block { int unused; };
struct pmic_glink_dev {
    struct notifier_block ssr_nb;
    int prev_state, pdr_state;
    const char *pdr_service_name;
};
static int notifications, last_state, checks;
static void pmic_glink_notify_clients(struct pmic_glink_dev *p, int state) {
    (void)p; notifications++; last_state = state;
}
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    struct pmic_glink_dev dev = {0};
    CHECK(pmic_glink_ssr_notifier_cb(&dev.ssr_nb, QCOM_SSR_BEFORE_SHUTDOWN, NULL) == NOTIFY_DONE);
    CHECK(dev.prev_state == QCOM_SSR_BEFORE_SHUTDOWN && notifications == 1 && last_state == PMIC_GLINK_STATE_DOWN);
    pmic_glink_ssr_notifier_cb(&dev.ssr_nb, QCOM_SSR_AFTER_POWERUP, NULL);
    pmic_glink_ssr_notifier_cb(&dev.ssr_nb, 99, NULL);
    CHECK(notifications == 1);
    pmic_glink_pdr_notifier_cb(SERVREG_SERVICE_STATE_DOWN, NULL, &dev);
    CHECK(dev.pdr_state == SERVREG_SERVICE_STATE_DOWN && notifications == 2);
    pmic_glink_pdr_notifier_cb(SERVREG_SERVICE_STATE_UP, NULL, &dev);
    pmic_glink_pdr_notifier_cb(99, NULL, &dev);
    CHECK(notifications == 2 && dev.pdr_state == SERVREG_SERVICE_STATE_DOWN);
    printf("PASS: %d simulated PMIC GLINK restart checks\n", checks);
    return 0;
}
"""
names = ["pmic_glink_ssr_notifier_cb", "pmic_glink_pdr_notifier_cb"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-Wno-unused-parameter",
                    "-fsanitize=undefined", "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
