#!/usr/bin/env python3
"""Exercise original CoreSight CTI channel operations with host registers."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/coresight-cti"
source = (driver / "coresight-cti-core.c").read_text()
header = (driver / "coresight-cti.h").read_text()

def extract(text, name):
    m = re.search(r"^(?:static inline bool|int) " + name + r"\(", text, re.M)
    if not m:
        raise ValueError(name)
    start = text.index("{", m.end())
    depth = 0
    for pos in range(start, len(text)):
        depth += (text[pos] == "{") - (text[pos] == "}")
        if not depth:
            return text[m.start():pos + 1]
    raise ValueError(name)

constants = "\n".join(line for line in header.splitlines()
                      if re.match(r"#define (CTIGATE|CTIAPPSET|CTIAPPCLEAR|CTIAPPPULSE)(?:_EXTENDED)?\s", line))
preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
typedef unsigned int u32;
#define BIT(n) (1U << (n))
#define spin_lock(p) (assert(!*(p)), *(p) = 1)
#define spin_unlock(p) (assert(*(p)), *(p) = 0)
enum cti_chan_gate_op { CTI_GATE_CHAN_ENABLE, CTI_GATE_CHAN_DISABLE };
enum cti_chan_set_op { CTI_CHAN_SET, CTI_CHAN_CLR, CTI_CHAN_PULSE };
struct cti_config { u32 nr_ctm_channels, ctigate, ctiappset; bool hw_powered, hw_enabled; };
struct cti_drvdata { struct cti_config config; int spinlock; bool extended_cti; };
struct device { struct device *parent; struct cti_drvdata *data; };
static struct cti_drvdata *dev_get_drvdata(struct device *d) { return d->data; }
static int writes, offset; static u32 value;
static void cti_write_single_reg(struct cti_drvdata *d, int o, u32 v) {
    assert(d->spinlock); writes++; offset = o; value = v;
}
"""
main = r"""
int main(void) {
    struct cti_drvdata d = { .config.nr_ctm_channels = 4 };
    struct device parent = { .data = &d }, dev = { .parent = &parent };
    assert(cti_channel_gate_op(&dev, CTI_GATE_CHAN_ENABLE, 4) == -EINVAL && !writes);
    assert(!cti_channel_gate_op(&dev, CTI_GATE_CHAN_ENABLE, 1) && d.config.ctigate == 2 && !writes);
    d.config.hw_powered = d.config.hw_enabled = true;
    assert(!cti_channel_gate_op(&dev, CTI_GATE_CHAN_ENABLE, 2) && value == 6 && offset == CTIGATE);
    assert(!cti_channel_gate_op(&dev, CTI_GATE_CHAN_DISABLE, 1) && value == 4);
    assert(cti_channel_gate_op(&dev, 99, 0) == -EINVAL && d.config.ctigate == 4);
    d.extended_cti = true;
    assert(!cti_channel_gate_op(&dev, CTI_GATE_CHAN_ENABLE, 0) && offset == CTIGATE_EXTENDED);
    assert(!cti_channel_setop(&dev, CTI_CHAN_SET, 3) && value == 8 && offset == CTIAPPSET_EXTENDED);
    assert(!cti_channel_setop(&dev, CTI_CHAN_SET, 1) && value == 10 && d.config.ctiappset == 10);
    assert(!cti_channel_setop(&dev, CTI_CHAN_CLR, 3) && value == 8 && d.config.ctiappset == 2 && offset == CTIAPPCLEAR_EXTENDED);
    assert(!cti_channel_setop(&dev, CTI_CHAN_PULSE, 1) && value == 2 && !d.config.ctiappset && offset == CTIAPPPULSE_EXTENDED);
    assert(cti_channel_setop(&dev, CTI_CHAN_SET, 4) == -EINVAL);
    assert(cti_channel_setop(&dev, 99, 0) == -EINVAL && !d.spinlock);
    puts("PASS: 12 simulated CoreSight CTI channel checks");
    return 0;
}
"""
functions = extract(header, "cti_active") + "\n" + "\n".join(
    extract(source, n) for n in ["cti_channel_gate_op", "cti_channel_setop"])
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + constants + "\n" + functions + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
