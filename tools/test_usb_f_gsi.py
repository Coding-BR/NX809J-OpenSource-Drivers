#!/usr/bin/env python3
"""Check the original GSI packet allocation and alternate-setting logic."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/usb-f-gsi/f_gsi.c").read_text()

def extract(name):
    m = re.search(r"^static (?:struct gsi_ctrl_pkt \*|void |int )" + name + r"\([^;{}]*\)\s*\{", source, re.M)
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
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
typedef int gfp_t;
#define ERR_PTR(e) ((void *)(long)(e))
struct gsi_ctrl_pkt { void *buf; unsigned int len; };
struct usb_function { int unused; };
struct f_gsi { unsigned int ctrl_id, data_id, prot_id, data_interface_up; };
static struct f_gsi gsi;
static struct f_gsi *func_to_gsi(struct usb_function *f) { (void)f; return &gsi; }
enum { IPA_USB_RNDIS = 0, IPA_USB_RMNET = 2, IPA_USB_MBIM = 3, IPA_USB_DIAG = 4 };
static int allocation, fail_at, live, checks;
static void *allocate(size_t size, gfp_t flags) {
    (void)flags;
    if (++allocation == fail_at) return NULL;
    void *p = calloc(1, size ? size : 1);
    if (p) live++;
    return p;
}
static void release(void *p) { if (p) { live--; free(p); } }
#define kzalloc allocate
#define kmalloc allocate
#define kfree release
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    struct usb_function f = {0};
    struct gsi_ctrl_pkt *p;
    fail_at = 1;
    CHECK(gsi_ctrl_pkt_alloc(8, 0) == ERR_PTR(-ENOMEM) && live == 0);
    allocation = 0; fail_at = 2;
    CHECK(gsi_ctrl_pkt_alloc(8, 0) == ERR_PTR(-ENOMEM) && live == 0);
    allocation = 0; fail_at = 0;
    p = gsi_ctrl_pkt_alloc(42, 0);
    CHECK(p && p->buf && p->len == 42 && live == 2);
    gsi_ctrl_pkt_free(p); CHECK(live == 0);
    gsi_ctrl_pkt_free(NULL); CHECK(live == 0);
    gsi.ctrl_id = 2; gsi.data_id = 3; gsi.prot_id = IPA_USB_MBIM;
    CHECK(gsi_get_alt(&f, 2) == 0);
    gsi.data_interface_up = 1;
    CHECK(gsi_get_alt(&f, 3) == 1);
    CHECK(gsi_get_alt(&f, 9) == -EINVAL);
    gsi.prot_id = IPA_USB_RNDIS; CHECK(gsi_get_alt(&f, 9) == 0);
    gsi.prot_id = IPA_USB_RMNET; CHECK(gsi_get_alt(&f, 9) == 0);
    gsi.prot_id = IPA_USB_DIAG; CHECK(gsi_get_alt(&f, 9) == 0);
    printf("PASS: %d simulated USB GSI packet and alternate setting checks\n", checks);
    return 0;
}
"""
names = ["gsi_ctrl_pkt_alloc", "gsi_ctrl_pkt_free", "gsi_get_alt"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
