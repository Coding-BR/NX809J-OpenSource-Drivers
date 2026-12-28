#!/usr/bin/env python3
"""Exercise the candidate's ioctl size checks on the host."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "drivers/spcom-qualcomm/spcom.c").read_text()
start = source.index("bool is_arg_size_expected(")
end = source.index("static long spcom_device_ioctl(", start)
function = source[start:end]
preamble = r"""
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/ioctl.h>
#define __packed __attribute__((packed))
#include <uapi/linux/spcom.h>
#define spcom_pr_err(...) do { } while (0)
"""
tests = r"""
#define CHECK(cmd, type) do { \
    if (!is_arg_size_expected(cmd, sizeof(struct type)) || \
        is_arg_size_expected(cmd, sizeof(struct type) - 1)) return 1; \
    checks += 2; \
} while (0)
int main(void)
{
    int checks = 0;
    CHECK(SPCOM_POLL_STATE, spcom_poll_param);
    CHECK(SPCOM_IOCTL_STATE_POLL, spcom_ioctl_poll_event);
    CHECK(SPCOM_IOCTL_SEND_MSG, spcom_ioctl_message);
    CHECK(SPCOM_IOCTL_GET_MSG, spcom_ioctl_message);
    CHECK(SPCOM_IOCTL_SEND_MOD_MSG, spcom_ioctl_modified_message);
    CHECK(SPCOM_IOCTL_GET_NEXT_REQ_SZ, spcom_ioctl_next_request_size);
    CHECK(SPCOM_IOCTL_SHARED_CH_CREATE, spcom_ioctl_ch);
    CHECK(SPCOM_IOCTL_CH_REGISTER, spcom_ioctl_ch);
    CHECK(SPCOM_IOCTL_CH_UNREGISTER, spcom_ioctl_ch);
    CHECK(SPCOM_IOCTL_CH_IS_CONNECTED, spcom_ioctl_ch);
    CHECK(SPCOM_IOCTL_DMABUF_LOCK, spcom_ioctl_dmabuf_lock);
    CHECK(SPCOM_IOCTL_DMABUF_UNLOCK, spcom_ioctl_dmabuf_lock);
    if (is_arg_size_expected(0, 0)) return 1;
    printf("PASS: %d simulated SPCOM ioctl size checks\n", checks + 1);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "test.c").write_text(preamble + function + tests)
    subprocess.run([os.environ.get("CC", "cc"), "-Wall", "-Werror",
                    "-I" + str(ROOT / "drivers/spcom-qualcomm/include"),
                    str(path / "test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
