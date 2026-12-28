#!/usr/bin/env python3
"""Check the original QDSS hardware endpoint setup with host stubs."""
from pathlib import Path
import subprocess
import tempfile
import re

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/usb-f-qdss/u_qdss.c").read_text()

def extract(name):
    m = re.search(r"^(?:static )?int " + name + r"\(", source, re.M)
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
#include <stdio.h>
#define GFP_ATOMIC 0
#define NUM_EBC_IN_BUF 2
#define EBC_TRB_SIZE 16384
#define pr_debug(...) ((void)0)
#define pr_err(...) ((void)0)
struct device { struct device *parent; };
struct usb_gadget { struct device dev; };
struct usb_request { int length; };
struct usb_ep { void *driver_data; };
struct f_qdss {
    struct { struct usb_ep *data; } port;
    struct usb_gadget *gadget;
    struct usb_request *endless_req;
    struct { int ch_type; } ch;
};
static struct usb_request request;
static int alloc_fail, result, configs, unconfigs, checks;
static struct usb_request *usb_ep_alloc_request(struct usb_ep *ep, int flags) {
    (void)ep; (void)flags; return alloc_fail ? NULL : &request;
}
static int msm_ep_config(struct usb_ep *ep, struct usb_request *req, int mode) {
    assert(ep && req == &request && mode == 1); configs++; return result;
}
static int msm_ep_unconfig(struct usb_ep *ep) {
    assert(ep); unconfigs++; return result;
}
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    struct usb_gadget gadget = {0};
    struct f_qdss qdss = {0};
    struct usb_ep ep = { &qdss };
    qdss.gadget = &gadget; qdss.port.data = &ep;
    alloc_fail = 1;
    CHECK(alloc_hw_req(&ep) == -ENOMEM && !qdss.endless_req);
    alloc_fail = 0;
    CHECK(alloc_hw_req(&ep) == 0);
    CHECK(qdss.endless_req == &request && request.length == 32768);
    CHECK(set_qdss_data_connection(NULL, 1) == -EINVAL);
    CHECK(set_qdss_data_connection(&qdss, 1) == 0 && configs == 1);
    result = -EIO;
    CHECK(set_qdss_data_connection(&qdss, 1) == -EIO && configs == 2);
    CHECK(set_qdss_data_connection(&qdss, 0) == -EIO && unconfigs == 1);
    result = 0;
    CHECK(set_qdss_data_connection(&qdss, 0) == 0 && unconfigs == 2);
    printf("PASS: %d simulated USB QDSS endpoint checks\n", checks);
    return 0;
}
"""
names = ["alloc_hw_req", "enable_qdss_ebc_data_connection", "set_qdss_data_connection"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, names)) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-Wno-unused-but-set-variable",
                    "-fsanitize=undefined", "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
