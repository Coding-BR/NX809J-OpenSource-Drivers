#!/usr/bin/env python3
"""Exercise original BAM DMA configuration and PM callbacks with host mocks."""
from pathlib import Path
import argparse
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source", type=Path, default=root / "drivers/bam_dma/bam_dma.c")
source = parser.parse_args().source.read_text()
names = ["bam_slave_config", "bam_pause", "bam_resume", "bam_apply_new_config"]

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
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
typedef unsigned int u32;
enum dma_transfer_direction { DMA_DEV_TO_MEM, DMA_MEM_TO_DEV };
#define DMA_BAM_DBG(...) ((void)0)
#define BAM_P_HALT 1
#define BAM_DESC_CNT_TRSHLD 2
struct device { int unused; };
struct bam_device { struct device *dev; void *ipc_log_dma; bool controlled_remotely; u32 regs[4][3]; };
struct dma_slave_config { unsigned int src_maxburst, dst_maxburst, width; };
struct bam_chan {
    struct bam_device *bdev; struct { int lock; } vc;
    struct dma_slave_config slave; int reconfigure, paused, id;
};
struct dma_chan { struct bam_chan *owner; };
#define to_bam_chan(c) ((c)->owner)
#define spin_lock_irqsave(l, f) (assert(!*(l)), *(l) = 1, (f) = 0)
#define spin_unlock_irqrestore(l, f) (assert(*(l)), *(l) = 0, (void)(f))
static char events[32]; static int count, pm_error;
static void event(char c) { assert(count < 30); events[count++] = c; events[count] = 0; }
static __attribute__((unused)) int pm_runtime_resume_and_get(struct device *d) { assert(d); event('G'); return pm_error; }
static __attribute__((unused)) int pm_runtime_get_sync(struct device *d) { assert(d); event('G'); return pm_error; }
static void pm_runtime_mark_last_busy(struct device *d) { assert(d); event('B'); }
static void pm_runtime_put_autosuspend(struct device *d) { assert(d); event('P'); }
static u32 *bam_addr(struct bam_device *b, int id, int reg) { assert(id < 4 && reg < 3); return &b->regs[id][reg]; }
static void writel_relaxed(u32 v, u32 *addr) { *addr = v; event('W'); }
static void reset_events(void) { count = 0; events[0] = 0; pm_error = 0; }
"""
main = r"""
int main(void) {
    struct device dev = {0}; struct bam_device b = { .dev = &dev };
    struct bam_chan c = { .bdev = &b, .id = 2 }; struct dma_chan chan = { &c };
    struct dma_slave_config cfg = { 4, 8, 16 };
    reset_events(); assert(!bam_slave_config(&chan, &cfg) && c.reconfigure && c.slave.width == 16 && !c.vc.lock);
    reset_events(); pm_error = -EIO; assert(bam_pause(&chan) == -EIO && !c.paused && !strcmp(events, "G"));
    reset_events(); assert(!bam_pause(&chan) && c.paused && b.regs[2][BAM_P_HALT] == 1 && !strcmp(events, "GWBP"));
    reset_events(); pm_error = -EIO; assert(bam_resume(&chan) == -EIO && c.paused && !strcmp(events, "G"));
    reset_events(); assert(!bam_resume(&chan) && !c.paused && !b.regs[2][BAM_P_HALT] && !strcmp(events, "GWBP"));
    reset_events(); bam_apply_new_config(&c, DMA_DEV_TO_MEM);
    assert(!c.reconfigure && b.regs[0][BAM_DESC_CNT_TRSHLD] == 4 && !strcmp(events, "W"));
    reset_events(); c.reconfigure = 1; bam_apply_new_config(&c, DMA_MEM_TO_DEV);
    assert(!c.reconfigure && b.regs[0][BAM_DESC_CNT_TRSHLD] == 8 && !strcmp(events, "W"));
    reset_events(); b.controlled_remotely = true; c.reconfigure = 1;
    bam_apply_new_config(&c, DMA_DEV_TO_MEM);
    assert(!c.reconfigure && b.regs[0][BAM_DESC_CNT_TRSHLD] == 8 && !*events);
    puts("PASS: 8 simulated BAM DMA callback checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + main)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
