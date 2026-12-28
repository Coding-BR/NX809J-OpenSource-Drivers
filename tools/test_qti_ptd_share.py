#!/usr/bin/env python3
"""Exercise the source's shared-memory node data callback with mocked providers."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qti_ptd_share/qti_ptd_share.c").read_text()
m = re.search(r"^int qptm_share_node_data_cb\(.*?^\}", source, re.M | re.S)
if not m:
    raise ValueError("callback")
prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <errno.h>
#include <string.h>
typedef uint8_t uint8_t;
struct qptm { int id; };
struct pdt_priv { int unused; };
static char *smem_buffer;
static int qptm_get_node_id(struct qptm *p) { return p->id; }
static int qptm_get_energy_in_uj(struct qptm *p, uint64_t *v) { (void)p; *v=123; return 0; }
static int qptm_get_power_in_uw(struct qptm *p, uint64_t *v) { (void)p; *v=456; return 0; }
#define PDT_DBG_EVENT(p, ...) ((void)(p))
#define PDT_DBG_DATA(p, ...) ((void)(p))
"""
suffix = r"""
int main(void)
{
    _Alignas(8) char buffer[32] = {0};
    struct qptm node = {.id=42};
    struct pdt_priv p = {0};
    uint16_t id; uint64_t energy, power;
    smem_buffer=buffer;
    assert(qptm_share_node_data_cb(NULL, &p) == -EINVAL);
    assert(qptm_share_node_data_cb(&node, NULL) == -EINVAL);
    node.id=-EIO; assert(qptm_share_node_data_cb(&node, &p) == -EIO);
    node.id=42; assert(qptm_share_node_data_cb(&node, &p) == 0);
    memcpy(&id, buffer, 2); memcpy(&energy, buffer+2, 8); memcpy(&power, buffer+10, 8);
    assert(id == 42 && energy == 123 && power == 456 && smem_buffer == buffer+18);
    puts("PASS: 5 simulated PDT shared data checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, m.group(0), suffix]))
    # The matching ARM64 source writes packed fields through typed pointers.
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fno-strict-aliasing",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
