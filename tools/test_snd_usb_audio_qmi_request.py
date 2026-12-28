#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QMI request dispatch with the stock ARM64 function and mocked services."""
import argparse
import hashlib
import json
from pathlib import Path

from test_snd_usb_audio_qmi_core_emulation import AudioModule, signed32
from test_soc_fan_emulation import MEM, STUB, MASK, arm
from unicorn import UC_HOOK_CODE

(REQ, SQ, TXN, HANDLE, SVC, QDEV, CHIP, STREAM, FORMAT, USB, SIDEBAND,
 INFO, EP_IN, EP_OUT, PREP) = (MEM + n for n in (
    0x1000, 0x1100, 0x1200, 0x1300, 0x1400, 0x1500, 0x2000,
    0x3000, 0x4000, 0x5000, 0x6000, 0x7800, 0x7900, 0x7a00, 0x8000))
PREP = STUB + 0x8000


class RequestModule(AudioModule):
    def install_hooks(self):
        for name in ("enable_audio_stream", "prepare_qmi_response",
                     "disable_audio_stream", "uaudio_dev_intf_cleanup",
                     "uaudio_event_ring_cleanup_free"):
            if name in self.symbols:
                addr = self.symbols[name]
                self.uc.hook_add(UC_HOOK_CODE, self.intercept, name, begin=addr, end=addr)
        self.uc.mem_write(PREP, bytes.fromhex("c0035fd6"))
        self.uc.mem_write(PREP - 4, bytes.fromhex("98d92281"))
        self.uc.hook_add(UC_HOOK_CODE, self.intercept, "prepare_qmi_response",
                         begin=PREP, end=PREP)

    def intercept(self, uc, pc, size, name):
        args = [self.x(i) for i in range(4)]
        result = 0
        if name == "enable_audio_stream":
            self.events.append((name, args[0] - STREAM, *args[1:4]))
            result = -5 if self.case == "enable_fail" else 0
        elif name == "prepare_qmi_response":
            assert args[1] == REQ
            self.events.append((name, args[0] - STREAM, args[3]))
            self.u32(args[2] + 0x18, 123)
            result = -12 if self.case == "prepare_fail" else 0
        elif name == "disable_audio_stream":
            self.events.append((name, args[0] - STREAM))
        elif name == "uaudio_dev_intf_cleanup":
            self.events.append((name, args[0], args[1] - INFO))
        elif name == "uaudio_event_ring_cleanup_free":
            self.events.append((name, args[0] - self.symbols["uadev"]))
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        if name in ("_printk", "ipc_log_string", "ktime_get"):
            result = 0
        elif name in ("mutex_lock", "mutex_unlock"):
            assert a == CHIP + 0xa0
            self.events.append((name,))
            result = 0
        elif name in ("xhci_sideband_stop_endpoint", "xhci_sideband_remove_endpoint"):
            assert a == SIDEBAND and b in (EP_IN, EP_OUT)
            self.events.append((name, b))
            result = 0
        elif name == "__wake_up":
            self.events.append((name, a - self.symbols["uadev"], b, c, d))
            result = 0
        elif name == "qmi_send_response":
            assert (a, b, c, d, self.x(4)) == (HANDLE, SQ, TXN, 1, 202)
            assert self.x(5) == self.symbols["qmi_uaudio_stream_resp_msg_v01_ei"]
            self.events.append((name, bytes(uc.mem_read(self.x(6), self.resp_size)).hex()))
            result = 0
        else:
            raise AssertionError(f"Unexpected request service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, case, stock):
        self.case, self.events = case, []
        uadev = self.symbols["uadev"]
        for addr, n in ((uadev, 0x58 * 32), (REQ, 0x80), (SQ, 0x40), (SVC, 0x40),
                        (CHIP, 0x800), (STREAM, 0x400), (FORMAT, 0x80),
                        (USB, 0x600), (INFO, 0x100)):
            self.put(addr, bytes(n))
        self.u64(self.symbols["uaudio_svc"], SVC)
        self.u64(self.symbols["uaudio_qdev"], QDEV)
        self.u64(SVC, HANDLE)
        self.put(SQ, bytes.fromhex("2a0000001122334455667788"))
        self.byte(REQ, 0 if case.startswith("disable") else 1)
        self.u32(REQ + 4, 0)
        for offset in (8, 16, 24, 32):
            self.byte(REQ + offset, 1)
        for offset, value in ((12, 2), (20, 2), (28, 48000), (36, 4096)):
            self.u32(REQ + offset, value)
        self.u64(uadev, USB)
        self.u64(uadev + 0x38, SIDEBAND)
        self.u32(uadev + 0x40, 1)
        self.u64(uadev + 0x48, INFO)
        self.u64(uadev + 0x50, CHIP)
        self.u32(uadev + 0x18, 1 if case.startswith("disable") else 0)
        self.byte(INFO + 0x48, 1)
        self.byte(FORMAT + 0x28, 1)
        self.byte(INFO + 0x4c, int(case.startswith("disable")))
        self.u64(CHIP + 0x198, FORMAT)
        self.u32(CHIP + 0x158, 1)
        self.u64(CHIP + 0x118, STREAM + 0x1b8)
        self.u64(CHIP + 0x120, STREAM + 0x1b8)
        self.u64(STREAM, CHIP)
        self.u64(STREAM + 8, FORMAT)
        self.u32(STREAM + 0x10, 0)
        self.u64(STREAM + 0x1b8, CHIP + 0x118)
        self.u64(STREAM + 0x1c0, CHIP + 0x118)
        for direction in (0, 1):
            sub = STREAM + 0x18 + direction * 0xd0
            self.u64(sub, STREAM)
            self.u64(sub + 8, USB)
            self.u32(sub + 0x18, direction)
            self.u64(sub + 0x20, FORMAT)
        self.u32(USB + 0x1c, 3)
        self.u64(USB + 0x468 + 8, EP_IN)
        self.u64(USB + 0x4e8 + 8, EP_OUT)
        if case == "invalid_flags":
            self.byte(REQ + 8, 0)
        elif case.startswith("invalid_flag_"):
            self.byte(REQ + int(case.rsplit("_", 1)[1]), 0)
        elif case == "invalid_format":
            self.u32(REQ + 12, 18)
        elif case == "invalid_card":
            self.u32(REQ + 4, 0xff0000)
        elif case == "missing_chip":
            self.u64(uadev + 0x50, 0)
        elif case == "shutdown":
            self.u32(CHIP + 0xd8, 1)
        elif case == "bad_direction":
            self.u32(REQ + 4, 2)
        elif case in ("bad_interval", "disable_bad_interval"):
            self.byte(REQ + 40, 1)
            self.u32(REQ + 44, 126)
        elif case in ("enable_interval", "disable_interval"):
            self.byte(REQ + 40, 1)
            self.u32(REQ + 44, 250)
        elif case == "disable_endpoints":
            self.u32(INFO + 0x38, (1 << 15) | 0x80)
            self.u32(INFO + 0x3c, 1 << 15)
        elif case == "enable_first":
            self.u64(uadev + 0x48, 0)
        elif case == "enable_busy":
            self.byte(INFO + 0x4c, 1)
        elif case == "disable_nonfinal":
            self.u32(uadev + 0x18, 2)
        elif case == "missing_pcm":
            self.u32(REQ + 4, 0x100)
        elif case == "missing_stream":
            self.u64(STREAM + 0x18, 0)
        elif case == "missing_pcm_object":
            self.u64(STREAM + 8, 0)
        elif case == "missing_stream_chip":
            self.u64(STREAM, 0)
        elif case == "connected":
            self.byte(SVC + 0x14, 1)
            self.put(SVC + 8, bytes.fromhex("2a0000000102030405060708"))
        elif case.startswith("format_"):
            _, fmt, _, direction = case.split("_")
            self.u32(REQ + 12, int(fmt))
            self.u32(REQ + 4, int(direction))
        self.invoke("handle_uaudio_stream_req", HANDLE, SQ, TXN, REQ)
        return (self.events, self.read(uadev + 0x18, 4),
                self.read(uadev + 8, 8), self.read(INFO + 0x38, 4),
                self.read(INFO + 0x3c, 4), self.read(SVC + 0x14, 1),
                bytes(self.uc.mem_read(SVC + 8, 12)).hex())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = RequestModule(args.stock), RequestModule(args.candidate)
    size = candidate.read(candidate.symbols["request_layout"] + 8 * 4, 4)
    stock.resp_size = candidate.resp_size = size
    stock.install_hooks()
    candidate.install_hooks()
    cases = ("invalid_flags", "invalid_format", "missing_chip",
             "shutdown", "bad_direction", "bad_interval", "enable_ok", "enable_fail",
             "prepare_fail", "disable_ok", "disable_endpoints", "enable_interval",
             "disable_interval", "disable_bad_interval", "enable_first", "enable_busy",
             "disable_nonfinal", "missing_pcm", "missing_stream", "missing_pcm_object",
             "missing_stream_chip", "connected")
    cases += tuple(f"invalid_flag_{offset}" for offset in (8, 16, 24, 32))
    cases += tuple(f"format_{fmt}_direction_{direction}"
                   for fmt in range(18) for direction in (0, 1))
    for case in cases:
        expected, actual = stock.run_case(case, True), candidate.run_case(case, False)
        assert expected == actual, (case, expected, actual)
    # Stock traps on an out-of-range card index. Check rejection only in the candidate.
    candidate.run_case("invalid_card", False)
    print(json.dumps({"cases": len(cases), "matched": len(cases),
                      "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "candidate_only_invalid_card": 1,
                      "scope": "Request dispatch with mocked stream setup and transport",
                      "hardware": False}, indent=2))


if __name__ == "__main__":
    main()
