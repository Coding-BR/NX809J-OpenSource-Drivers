#!/usr/bin/env python3
"""Run the original low-power gate against simulated CPU and scheduler state."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qcom_lpm/qcom-lpm.c").read_text()
functions = []
for name in ("check_cpu_isactive", "lpm_disallowed"):
    match = re.search(r"^static (?:inline )?bool " + name + r"\(.*?^\}", source, re.M | re.S)
    if not match:
        raise ValueError(name)
    functions.append(match.group())
prefix = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef int64_t s64;
typedef uint64_t u64;
#define CONFIG_SCHED_WALT 1
#define IS_ENABLED(x) (x)
struct lpm_cpu { int last_idx; uint64_t bias; };
static struct lpm_cpu lpm_cpu_data[2];
#define per_cpu_ptr(p, cpu) (&(*(p))[cpu])
static bool suspend_in_progress, sleep_disabled, active, allowed;
static int calls;
static bool cpu_active(int cpu) { assert(cpu == 1); return active; }
static bool sched_lpm_disallowed_time(int cpu, uint64_t *bias) {
    assert(cpu == 1); calls++; *bias = 42; return allowed;
}
"""
suffix = r"""
int main(void) {
    struct lpm_cpu *p = &lpm_cpu_data[1];
    suspend_in_progress = true;
    assert(lpm_disallowed(1, 1) && calls == 0);
    suspend_in_progress = false;
    assert(!lpm_disallowed(-1, 1) && calls == 0);
    active = true; sleep_disabled = true;
    assert(lpm_disallowed(1, 1) && calls == 0);
    sleep_disabled = false;
    assert(lpm_disallowed(-1, 1) && calls == 0);
    p->last_idx = 3; allowed = false;
    assert(lpm_disallowed(100, 1) && calls == 1 && p->last_idx == 0 && p->bias == 42);
    p->last_idx = 4; allowed = true;
    assert(!lpm_disallowed(100, 1) && calls == 2 && p->last_idx == 4);
    puts("PASS: 6 simulated QCOM LPM gate checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *functions, suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
