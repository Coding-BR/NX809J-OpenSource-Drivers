#!/usr/bin/env python3
"""Exercise the source's 40-bit decoder and powerzone getters on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qti_power_telemetry/qti_power_telemetry.c").read_text()
def extract(name):
    m = re.search(r"^static u64 " + name + r"\(.*?^\}", source, re.M | re.S)
    if not m:
        raise ValueError(name)
    return m.group(0)

prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint64_t u64;
struct qpt_device { int lock; u64 total_energy_uj, pavg; };
struct powerzone { void *devdata; };
static int held;
static void mutex_lock(int *lock) { (void)lock; assert(!held); held = 1; }
static void mutex_unlock(int *lock) { (void)lock; assert(held); held = 0; }
"""
suffix = r"""
int main(void)
{
    u8 bytes[5] = {0x12,0x34,0x56,0x78,0x9a};
    struct qpt_device d = {.total_energy_uj=123456789, .pavg=987654321};
    struct powerzone p = {.devdata=&d};
    assert(get_unaligned_le40(bytes) == UINT64_C(0x9a78563412));
    for (int i=0; i<5; ++i) bytes[i]=0;
    assert(get_unaligned_le40(bytes) == 0);
    for (int i=0; i<5; ++i) bytes[i]=255;
    assert(get_unaligned_le40(bytes) == UINT64_C(0xffffffffff));
    assert(qti_qpt_get_energy(&p) == d.total_energy_uj && !held);
    assert(qti_qpt_get_power(&p) == d.pavg && !held);
    puts("PASS: 5 simulated QPT decoding and getter checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *(extract(n) for n in
        ("get_unaligned_le40", "qti_qpt_get_energy", "qti_qpt_get_power")), suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
