#!/usr/bin/env python3
"""Exercise the original USB cdev modem control callbacks with host stubs."""
from pathlib import Path
import subprocess
import tempfile
import re

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/usb-f-cdev/f_cdev.c").read_text()

def extract(name):
    match = re.search(r"^static int " + name + r"\(", source, re.M)
    if not match:
        raise ValueError(name)
    start = source.index("{", match.end())
    depth = 0
    for pos in range(start, len(source)):
        depth += (source[pos] == "{") - (source[pos] == "}")
        if not depth:
            return source[match.start():pos + 1]
    raise ValueError(name)

preamble = r"""
#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <sys/ioctl.h>
#define pr_err(...) ((void)0)
struct cserial {
    unsigned int serial_state;
    int (*get_dtr)(struct cserial *), (*get_rts)(struct cserial *);
    int (*send_ring_indicator)(struct cserial *, int);
    int (*send_carrier_detect)(struct cserial *, int);
};
struct f_cdev { struct cserial port_usb; };
static int dtr, rts, calls, last, error;
static int get_dtr(struct cserial *p) { (void)p; return dtr; }
static int get_rts(struct cserial *p) { (void)p; return rts; }
static int send_signal(struct cserial *p, int value) {
    (void)p; calls++; last = value; return error;
}
static int checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
"""
tests = r"""
int main(void) {
    struct f_cdev port = {0};
    CHECK(f_cdev_tiocmget(NULL) == -ENODEV);
    CHECK(f_cdev_tiocmset(NULL, 0, 0) == -ENODEV);
    CHECK(f_cdev_tiocmget(&port) == 0);
    port.port_usb.get_dtr = get_dtr;
    port.port_usb.get_rts = get_rts;
    dtr = 1; rts = 1;
    CHECK(f_cdev_tiocmget(&port) == (TIOCM_DTR | TIOCM_RTS));
    port.port_usb.serial_state = TIOCM_CD | TIOCM_RI;
    CHECK(f_cdev_tiocmget(&port) == (TIOCM_DTR | TIOCM_RTS | TIOCM_CD | TIOCM_RI));
    CHECK(f_cdev_tiocmset(&port, 0, TIOCM_CD | TIOCM_RI) == 0);
    CHECK(port.port_usb.serial_state == (TIOCM_CD | TIOCM_RI));
    port.port_usb.serial_state = 0;
    port.port_usb.send_ring_indicator = send_signal;
    port.port_usb.send_carrier_detect = send_signal;
    CHECK(f_cdev_tiocmset(&port, TIOCM_RI, 0) == 0);
    CHECK(calls == 1 && last == 1 && port.port_usb.serial_state == TIOCM_RI);
    CHECK(f_cdev_tiocmset(&port, TIOCM_CD, 0) == 0);
    CHECK(calls == 2 && last == 1 && port.port_usb.serial_state == (TIOCM_RI | TIOCM_CD));
    CHECK(f_cdev_tiocmset(&port, 0, TIOCM_RI) == 0);
    CHECK(calls == 3 && last == 0 && port.port_usb.serial_state == TIOCM_CD);
    error = -EIO;
    CHECK(f_cdev_tiocmset(&port, 0, TIOCM_CD) == -EIO);
    CHECK(calls == 4 && last == 0 && port.port_usb.serial_state == 0);
    CHECK(f_cdev_tiocmset(&port, TIOCM_RI, TIOCM_RI) == -EIO);
    CHECK(calls == 6 && last == 0 && port.port_usb.serial_state == 0);
    CHECK(f_cdev_tiocmget(&port) == (TIOCM_DTR | TIOCM_RTS));
    printf("PASS: %d simulated USB cdev modem control checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + "\n".join(map(extract, ["f_cdev_tiocmget", "f_cdev_tiocmset"])) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined", "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
