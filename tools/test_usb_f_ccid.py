#!/usr/bin/env python3
"""Exercise the original CCID control ioctl with host USB and copy stubs."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/usb-f-ccid/f_ccid.c").read_text()
start = source.index("static long\nccid_ctrl_ioctl(")
body = source.index("{", start)
depth = 0
for end in range(body, len(source)):
    depth += (source[end] == "{") - (source[end] == "}")
    if not depth:
        function = source[start:end + 1]
        break
else:
    raise ValueError("Unclosed function")

preamble = r"""
#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/ioctl.h>
#define __user
#define GFP_KERNEL 0
#define pr_err(...) ((void)0)
typedef unsigned long u_long;
struct usb_ccid_notification { unsigned char buf[4]; };
#define CCID_NOTIFY_CARD _IOW('C', 1, struct usb_ccid_notification)
#define CCID_NOTIFY_HWERROR _IOW('C', 2, struct usb_ccid_notification)
#define CCID_READ_DTR _IOR('C', 3, int)
struct usb_request { void *buf; int length; };
struct f_ccid { struct usb_request *notify_req; void *notify; int dtr_state; };
struct file { void *private_data; };
static int copy_fail, queue_result, queued, checks;
static int copy_from_user(void *to, const void *from, size_t n) {
    if (copy_fail) return 1;
    memcpy(to, from, n); return 0;
}
static int copy_to_user(void *to, const void *from, size_t n) {
    return copy_from_user(to, from, n);
}
static int usb_ep_queue(void *ep, struct usb_request *req, int flags) {
    (void)ep; (void)req; (void)flags; queued++; return queue_result;
}
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    struct usb_ccid_notification data = {{1, 2, 3, 4}}, input = {{4, 3, 2, 1}};
    struct usb_request req = { &data, 0 };
    struct f_ccid dev = { &req, NULL, 7 };
    struct file file = { &dev };
    int dtr = 0;
    CHECK(ccid_ctrl_ioctl(&file, CCID_NOTIFY_CARD, (u_long)&input) == 0);
    CHECK(req.length == 2 && queued == 1 && !memcmp(&data, &input, sizeof(data)));
    CHECK(ccid_ctrl_ioctl(&file, CCID_NOTIFY_HWERROR, (u_long)&input) == 0);
    CHECK(req.length == 4 && queued == 2);
    CHECK(ccid_ctrl_ioctl(&file, CCID_READ_DTR, (u_long)&dtr) == 0);
    CHECK(dtr == 7 && queued == 2);
    copy_fail = 1;
    CHECK(ccid_ctrl_ioctl(&file, CCID_NOTIFY_CARD, (u_long)&input) == -EFAULT);
    CHECK(ccid_ctrl_ioctl(&file, CCID_NOTIFY_HWERROR, (u_long)&input) == -EFAULT);
    CHECK(ccid_ctrl_ioctl(&file, CCID_READ_DTR, (u_long)&dtr) == -EFAULT);
    CHECK(queued == 2);
    copy_fail = 0; queue_result = -EIO;
    CHECK(ccid_ctrl_ioctl(&file, CCID_NOTIFY_CARD, (u_long)&input) == -EIO);
    CHECK(queued == 3);
    printf("PASS: %d simulated USB CCID control checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + function + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
