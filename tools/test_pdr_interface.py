#!/usr/bin/env python3
"""Exercise the original PDR listener registration with a simulated QMI transport."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/pdr_interface/pdr_interface.c").read_text()
match = re.search(r"^static int pdr_register_listener\(.*?^\}", source, re.M | re.S)
if not match:
    raise ValueError("pdr_register_listener")
prefix = r"""
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#define HZ 250
#define QMI_RESULT_SUCCESS_V01 0
#define SERVREG_REGISTER_LISTENER_REQ 0x20
#define SERVREG_REGISTER_LISTENER_REQ_LEN 71
#define servreg_register_listener_resp_ei 1
#define servreg_register_listener_req_ei 2
#define pr_err(...) ((void)0)
struct servreg_register_listener_resp { struct { int result, error; } resp; int curr_state; };
struct servreg_register_listener_req { unsigned char enable; char service_path[65]; };
struct qmi_txn { struct servreg_register_listener_resp *resp; };
struct pdr_handle { int notifier_hdl; };
struct pdr_service { int addr, state; char service_path[65]; };
static int init_result, send_result, wait_result, response_result, cancels, sends;
static char sent_path[65];
static int sent_enable;
static int strscpy(char *dst, const char *src, size_t n) {
    size_t len = strlen(src); assert(len < n); memcpy(dst, src, len + 1); return (int)len;
}
static int qmi_txn_init(int *h, struct qmi_txn *t, int ei, void *resp) {
    (void)h; assert(ei == 1); t->resp = resp; return init_result;
}
static int qmi_send_request(int *h, int *addr, struct qmi_txn *t, int id,
                            int len, int ei, struct servreg_register_listener_req *req) {
    (void)h; (void)addr; (void)t; assert(id == 0x20 && len == 71 && ei == 2);
    strcpy(sent_path, req->service_path); sent_enable = req->enable; sends++;
    return send_result;
}
static int qmi_txn_wait(struct qmi_txn *t, int timeout) {
    assert(timeout == 5 * HZ); t->resp->resp.result = response_result;
    t->resp->resp.error = 1; return wait_result;
}
static void qmi_txn_cancel(struct qmi_txn *t) { (void)t; cancels++; }
"""
suffix = r"""
int main(void) {
    struct pdr_handle p = {0}; struct pdr_service s = {.service_path = "domain/service"};
    assert(pdr_register_listener(&p, &s, true) == 0);
    assert(sends == 1 && sent_enable == 1 && !strcmp(sent_path, s.service_path));
    init_result = -ENOMEM;
    assert(pdr_register_listener(&p, &s, false) == -ENOMEM && sends == 1);
    init_result = 0; send_result = -EIO;
    assert(pdr_register_listener(&p, &s, false) == -EIO && cancels == 1);
    send_result = 0; wait_result = -ETIMEDOUT;
    assert(pdr_register_listener(&p, &s, false) == -ETIMEDOUT);
    wait_result = 0; response_result = 1;
    assert(pdr_register_listener(&p, &s, false) == -EREMOTEIO && sent_enable == 0);
    puts("PASS: 5 simulated PDR listener checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, match.group(), suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
