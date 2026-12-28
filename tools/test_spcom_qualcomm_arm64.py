#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare SPCOM ioctl size validation in stock and candidate ARM64 code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from test_soc_fan_emulation import Module, MASK, arm

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = (
    ("SPCOM_POLL_STATE", "spcom_poll_param"),
    ("SPCOM_IOCTL_STATE_POLL", "spcom_ioctl_poll_event"),
    ("SPCOM_IOCTL_SEND_MSG", "spcom_ioctl_message"),
    ("SPCOM_IOCTL_GET_MSG", "spcom_ioctl_message"),
    ("SPCOM_IOCTL_SEND_MOD_MSG", "spcom_ioctl_modified_message"),
    ("SPCOM_IOCTL_GET_NEXT_REQ_SZ", "spcom_ioctl_next_request_size"),
    ("SPCOM_IOCTL_SHARED_CH_CREATE", "spcom_ioctl_ch"),
    ("SPCOM_IOCTL_CH_REGISTER", "spcom_ioctl_ch"),
    ("SPCOM_IOCTL_CH_UNREGISTER", "spcom_ioctl_ch"),
    ("SPCOM_IOCTL_CH_IS_CONNECTED", "spcom_ioctl_ch"),
    ("SPCOM_IOCTL_DMABUF_LOCK", "spcom_ioctl_dmabuf_lock"),
    ("SPCOM_IOCTL_DMABUF_UNLOCK", "spcom_ioctl_dmabuf_lock"),
)


def command_sizes():
    rows = "\n".join(f'printf("%u %zu\\n", (unsigned){cmd}, sizeof(struct {typ}));'
                     for cmd, typ in COMMANDS)
    source = ('#include <stdio.h>\n#include <sys/ioctl.h>\n'
              '#define __packed __attribute__((packed))\n'
              '#include <uapi/linux/spcom.h>\nint main(void) {\n' + rows + '\nreturn 0;\n}\n')
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "sizes.c").write_text(source)
        subprocess.run([os.environ.get("CC", "cc"), "-Wall", "-Werror",
                        "-I" + str(ROOT / "drivers/spcom-qualcomm/include"),
                        str(path / "sizes.c"), "-o", str(path / "sizes")], check=True)
        return [tuple(map(int, row.split())) for row in
                subprocess.check_output([str(path / "sizes")], text=True).splitlines()]


class SpcomModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "_printk":
            self.logs.append((name, self.string(self.x(0))))
        elif name == "ipc_log_string":
            self.logs.append((name, self.string(self.x(1))))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def check(self, command, size):
        self.logs = []
        result = self.invoke("is_arg_size_expected", command, size) & 0xff
        return result, self.logs[:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = SpcomModule(args.stock, large_sections=True), SpcomModule(args.candidate, large_sections=True)
    sizes = command_sizes()
    cases = {(cmd, size) for cmd, expected in sizes
             for size in (*range(129), expected, max(0, expected - 1), expected + 1, 0xffffffff)}
    commands = {cmd for cmd, _ in sizes}
    unknown = {0, 1, 0xffffffff} | {cmd ^ (1 << bit) for cmd in commands for bit in range(32)}
    cases |= {(cmd, size) for cmd in unknown - commands for size in (0, 1, 32, 0xffffffff)}
    for command, size in sorted(cases):
        a, b = stock.check(command, size), candidate.check(command, size)
        assert a == b, (hex(command), size, a, b)
        expected = any(command == cmd and size == length for cmd, length in sizes)
        assert bool(a[0]) == expected, (hex(command), size, a)
    print(json.dumps({
        "scope": "ARM64 ioctl size validation and log format order",
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "recognized_commands": len(sizes), "cases": len(cases), "mismatches": 0,
        "limitations": ["Logging services are mocked and formatted arguments are not compared",
                        "Actual ioctl dispatch, firmware and kernel integration are untested"]
    }, indent=2))


if __name__ == "__main__":
    main()
