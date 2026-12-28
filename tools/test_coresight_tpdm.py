#!/usr/bin/env python3
"""Exercise original TPDM enable and disable callbacks with host providers."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/coresight-tpdm/coresight-tpdm.c").read_text()
names = ["tpdm_enable", "tpdm_disable", "static_tpdm_enable", "static_tpdm_disable"]

def extract(name):
    m = re.search(r"^static (?:int|void) " + name + r"\(", source, re.M)
    if not m:
        raise ValueError(name)
    start = source.index("{", m.end())
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if not depth:
            return source[m.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#define dev_dbg(...) ((void)0)
#define dev_err(...) ((void)0)
#define dev_info(...) ((void)0)
enum cs_mode { CS_MODE_DISABLED, CS_MODE_SYSFS, CS_MODE_PERF };
struct device { struct device *parent; void *data; };
struct coresight_device { struct device dev; enum cs_mode mode; };
struct perf_event { int unused; };
struct tpdm_drvdata { struct device *dev; int spinlock, traceid; };
static char events[32]; static int count, atid_result;
static void event(char c) { assert(count < 30); events[count++] = c; events[count] = 0; }
static void reset(void) { count = 0; events[0] = 0; atid_result = 7; }
static void *dev_get_drvdata(struct device *d) { return d->data; }
static bool coresight_take_mode(struct coresight_device *d, enum cs_mode m) {
    event('T'); if (d->mode != CS_MODE_DISABLED) return false; d->mode = m; return true;
}
static enum cs_mode coresight_get_mode(struct coresight_device *d) { return d->mode; }
static void coresight_set_mode(struct coresight_device *d, enum cs_mode m) { d->mode = m; event('M'); }
static int coresight_get_aggre_atid(struct coresight_device *d) { event('A'); return atid_result; }
static int coresight_csr_set_etr_atid(struct coresight_device *d, int id, bool on, void *path) {
    assert(id == 7 && !path); event(on ? 'C' : 'c'); return 0;
}
#define spin_lock(p) (assert(!*(p)), *(p) = 1)
#define spin_unlock(p) (assert(*(p)), *(p) = 0)
static void __tpdm_enable(struct tpdm_drvdata *d) { assert(d->spinlock); event('E'); }
static void __tpdm_disable(struct tpdm_drvdata *d) { assert(d->spinlock); event('D'); }
"""
main = r"""
int main(void) {
    struct device parent = {0}; struct tpdm_drvdata d = { .dev = &parent };
    struct coresight_device cs = { .dev.parent = &parent };
    parent.data = &d;
    reset(); assert(!tpdm_enable(&cs, NULL, CS_MODE_SYSFS) && d.traceid == 7 && !strcmp(events, "TACE"));
    reset(); assert(tpdm_enable(&cs, NULL, CS_MODE_SYSFS) == -EBUSY && !strcmp(events, "T"));
    reset(); tpdm_disable(&cs, NULL);
    assert(cs.mode == CS_MODE_DISABLED && !d.traceid && !strcmp(events, "DcM"));
    reset(); cs.mode = CS_MODE_PERF; tpdm_disable(&cs, NULL); assert(!*events && cs.mode == CS_MODE_PERF);
    reset(); cs.mode = CS_MODE_DISABLED; atid_result = -EIO;
    assert(tpdm_enable(&cs, NULL, CS_MODE_SYSFS) == -EIO && !strcmp(events, "TA") && !d.spinlock);
    reset(); cs.mode = CS_MODE_DISABLED;
    assert(!static_tpdm_enable(&cs, NULL, CS_MODE_SYSFS) && d.traceid == 7 && !strcmp(events, "TAC"));
    reset(); assert(!static_tpdm_enable(&cs, NULL, CS_MODE_SYSFS) && !strcmp(events, "T"));
    reset(); static_tpdm_disable(&cs, NULL);
    assert(cs.mode == CS_MODE_DISABLED && !d.traceid && !strcmp(events, "Mc"));
    puts("PASS: 8 simulated CoreSight TPDM callback checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
