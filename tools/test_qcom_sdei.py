#!/usr/bin/env python3
"""Exercise reconstructed SDEI callbacks using host-only CPU and firmware shims."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qcom_sdei/qcom_sdei.c").read_text()
def extract(name):
    m = re.search(r"^static int " + name + r"\(.*?^\}", source, re.M | re.S)
    if not m:
        raise ValueError(name)
    return m.group(0)

prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;
typedef uint64_t u64;
struct pt_regs { u64 value; };
struct arm_smccc_res { u64 a0; };
static struct pt_regs regs_before_sdei[3];
static u64 cpu_mpidr[] = {10, 20, 30};
static int current_cpu = 1, signals, shown, shown_values[3];
#define smp_processor_id() current_cpu
#define per_cpu(x, n) ((x)[n])
#define for_each_possible_cpu(n) for ((n) = 0; (n) < 3; ++(n))
#define pr_crit(...) ((void)0)
#define SDEI_1_0_FN_SDEI_EVENT_SIGNAL 0xC400002F
static void arm_smccc_1_1_hvc(int fn, int zero, u64 mpidr, struct arm_smccc_res *res)
{
    assert((u32)fn == SDEI_1_0_FN_SDEI_EVENT_SIGNAL && !zero);
    assert(mpidr == cpu_mpidr[signals++]);
    res->a0 = 0;
}
static void show_regs(struct pt_regs *r) { shown_values[shown++] = r->value; }
"""
suffix = r"""
int main(void)
{
    struct pt_regs a = {11}, b = {22}, c = {33};
    current_cpu = 0; assert(sdei_standard_cb(0, &a, NULL) == 0);
    current_cpu = 2; assert(sdei_standard_cb(0, &c, NULL) == 0);
    current_cpu = 1; assert(sdei_wdg_bite_cb(1, &b, NULL) == 0);
    assert(signals == 3 && shown == 3);
    assert(shown_values[0] == 22 && shown_values[1] == 11 && shown_values[2] == 33);
    puts("PASS: 6 simulated SDEI callback checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *(extract(n) for n in
        ("sdei_standard_cb", "sdei_event_signal", "sdei_wdg_bite_cb")), suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
