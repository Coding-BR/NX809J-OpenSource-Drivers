#!/usr/bin/env python3
"""Test the source's recursive energy and power aggregation on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qptf/qptf.c").read_text()
def extract(name):
    m = re.search(r"^static int " + name + r"\(.*?^\}", source, re.M | re.S)
    if not m:
        raise ValueError(name)
    return m.group(0)

prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint64_t u64;
struct qptm;
struct ops { u64 (*get_qptm_energy_uj)(struct qptm *); u64 (*get_qptm_power_uw)(struct qptm *); };
struct children_list { struct qptm *first; };
struct qptm { struct ops *ops; struct children_list children; struct qptm *sibling; u64 energy, power; };
#define list_for_each_entry(child, head, member) for ((child)=(head)->first; (child); (child)=(child)->member)
static u64 energy(struct qptm *q) { return q->energy; }
static u64 power(struct qptm *q) { return q->power; }
static struct ops callbacks = {energy, power};
"""
suffix = r"""
int main(void)
{
    struct qptm a = {.ops=&callbacks, .energy=10, .power=20};
    struct qptm b = {.ops=&callbacks, .energy=30, .power=40};
    struct qptm c = {.ops=&callbacks, .energy=7, .power=9};
    struct qptm branch = {.children={&a}, .sibling=&c};
    struct qptm root = {.children={&branch}};
    struct qptm empty = {0};
    u64 v = 0;
    a.sibling=&b;
    assert(__get_energy_uj(&root, &v) == 0 && v == 47);
    assert(__get_power_uw(&root, &v) == 0 && v == 69);
    assert(__get_energy_uj(&a, &v) == 0 && v == 10);
    assert(__get_power_uw(&b, &v) == 0 && v == 40);
    assert(__get_energy_uj(&empty, &v) == 0 && v == 0);
    assert(__get_power_uw(&empty, &v) == 0 && v == 0);
    puts("PASS: 6 simulated QPTF aggregation checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, extract("__get_energy_uj"), extract("__get_power_uw"), suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
