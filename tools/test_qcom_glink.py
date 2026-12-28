#!/usr/bin/env python3
"""Exercise original GLINK memory mapping and wakeup helpers with host mocks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
mem = (root / "drivers/qcom_glink/qcom_glink_memshare.c").read_text()
native = (root / "drivers/qcom_glink/qcom_glink_native.c").read_text()
patterns = [
    (mem, r"^struct qcom_glink_mem_entry \*\nqcom_glink_mem_entry_init\(.*?^\}"),
    (mem, r"^void qcom_glink_mem_entry_free\(.*?^\}"),
    (mem, r"^void \*qcom_glink_prepare_da_for_cpu\(.*?^\}"),
    (native, r"^bool qcom_glink_is_wakeup\(.*?^\}"),
]
parts = []
for source, pattern in patterns:
    match = re.search(pattern, source, re.M | re.S)
    if not match:
        raise ValueError(pattern)
    parts.append(match.group())
original = (root / "references/nx809j-qcom-glink/upstream-qcom_glink_memshare.c").read_text()
match = re.search(r"^void \*qcom_glink_prepare_da_for_cpu\(.*?^\}", original, re.M | re.S)
if not match:
    raise ValueError("original mapping helper")
parts.append(match.group().replace("qcom_glink_prepare_da_for_cpu", "original_prepare_da_for_cpu", 1))
prefix = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint32_t u32;
typedef uint64_t u64;
typedef uint64_t dma_addr_t;
struct device { int id; };
struct list_head { struct list_head *next, *prev; };
#define LIST_HEAD(n) struct list_head n = { &(n), &(n) }
#define INIT_LIST_HEAD(n) ((n)->next = (n), (n)->prev = (n))
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
#define list_for_each_entry(pos, head, member) \
    for (struct list_head *it = (head)->next; \
         it != (head) && ((pos) = container_of(it, __typeof__(*(pos)), member), 1); it = it->next)
#define list_for_each_entry_safe(pos, tmp, head, member) \
    for (struct list_head *it = (head)->next, *next = it->next; \
         it != (head) && ((pos) = container_of(it, __typeof__(*(pos)), member), \
         (tmp) = next == (head) ? NULL : container_of(next, __typeof__(*(tmp)), member), (void)(tmp), 1); \
         it = next, next = it->next)
static void list_add_tail(struct list_head *n, struct list_head *h) {
    n->prev = h->prev; n->next = h; h->prev->next = n; h->prev = n;
}
static void list_del(struct list_head *n) { n->prev->next = n->next; n->next->prev = n->prev; }
struct qcom_glink_mem_entry {
    struct device *dev; void *va; dma_addr_t dma; size_t len; u32 da; struct list_head node;
};
static LIST_HEAD(qcom_glink_mem_entries);
static int qcom_glink_mem_entry_lock, fail_alloc, sync_count;
static struct device *sync_dev;
static u64 sync_addr;
static size_t sync_len;
static bool glink_resume_pkt;
#define spin_lock_irqsave(lock, flags) ((void)(lock), (flags) = 0)
#define spin_unlock_irqrestore(lock, flags) ((void)(lock), (void)(flags))
#define GFP_KERNEL 0
#define DMA_FROM_DEVICE 1
static void *kzalloc(size_t n, int flags) { (void)flags; return fail_alloc ? NULL : calloc(1, n); }
#define kfree(p) free(p)
static void dma_sync_single_for_cpu(struct device *dev, u64 addr, size_t len, int dir) {
    assert(dir == DMA_FROM_DEVICE); sync_count++; sync_dev = dev; sync_addr = addr; sync_len = len;
}
"""
suffix = r"""
int main(void) {
    struct device dev = {1};
    char data[32] = {0};
    struct qcom_glink_mem_entry *a, *b;
    fail_alloc = 1;
    assert(!qcom_glink_mem_entry_init(&dev, data, 0, 32, 0x1000));
    fail_alloc = 0;
    a = qcom_glink_mem_entry_init(&dev, data, 0x1000, sizeof(data), 0x1000);
    b = qcom_glink_mem_entry_init(&dev, NULL, 0, 8, 0x2000);
    assert(a && b);
    assert(qcom_glink_prepare_da_for_cpu(0x1000, 4) == data);
    assert(sync_count == 1 && sync_dev == &dev && sync_addr == 0x1000 && sync_len == 4);
    assert(qcom_glink_prepare_da_for_cpu(0x101c, 4) == data + 28);
    assert(qcom_glink_prepare_da_for_cpu(0x1020, 0) == data + 32);
    assert(!qcom_glink_prepare_da_for_cpu(0x0fff, 1));
    assert(!qcom_glink_prepare_da_for_cpu(0x101f, 2));
    assert(!qcom_glink_prepare_da_for_cpu(0x2000, 1));
    assert(sync_count == 3);
    /* The original truncates high address bits and permits size_t wrap. */
    assert(original_prepare_da_for_cpu(0x100001000ULL, 1) == data);
    assert(original_prepare_da_for_cpu(0x1001, SIZE_MAX) == data + 1);
    sync_count = 0;
    for (u64 delta = 0; delta <= 40; delta++) {
        for (size_t len = 0; len <= 40; len++) {
            int valid = delta <= sizeof(data) && len <= sizeof(data) - delta;
            int before = sync_count;
            void *ptr = qcom_glink_prepare_da_for_cpu(0x1000 + delta, len);
            assert(ptr == (valid ? data + delta : NULL));
            assert(sync_count == before + valid);
            before = sync_count;
            assert(!qcom_glink_prepare_da_for_cpu(0x100001000ULL + delta, len));
            assert(sync_count == before);
        }
    }
    assert(!qcom_glink_prepare_da_for_cpu(0x0fff, SIZE_MAX));
    assert(!qcom_glink_prepare_da_for_cpu(0x1001, SIZE_MAX));
    assert(!qcom_glink_prepare_da_for_cpu(UINT64_MAX, 1));
    qcom_glink_mem_entry_free(b);
    qcom_glink_mem_entry_free(a);
    assert(!qcom_glink_prepare_da_for_cpu(0x1000, 1));
    assert(!qcom_glink_is_wakeup(false));
    glink_resume_pkt = true;
    assert(qcom_glink_is_wakeup(false) && glink_resume_pkt);
    assert(qcom_glink_is_wakeup(true) && !glink_resume_pkt);
    assert(!qcom_glink_is_wakeup(true));
    puts("PASS: 3362 GLINK mapping boundary checks plus memory and wakeup checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *parts, suffix]))
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
