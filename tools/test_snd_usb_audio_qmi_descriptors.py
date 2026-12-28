#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USB descriptor preparation up to sideband registration."""
import argparse
import hashlib
import json
from pathlib import Path

from test_snd_usb_audio_qmi_core_emulation import AudioModule, signed32
from test_soc_fan_emulation import MEM, MASK, arm

(SUB, USB, FMT, IFACE, ALT, CTRL, EXTRA, CTRL_EXTRA, EP, AUDIO_EP,
 RESP, REQ, ASSOC, SIDEBAND) = (MEM + n for n in (
    0x1000, 0x2000, 0x3000, 0x4000, 0x5000, 0x5100, 0x6000,
    0x6100, 0x7000, 0x8000, 0xb000, 0xb200, 0xb400, 0xb500))


class DescriptorModule(AudioModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name in ("_printk", "_dev_err", "ipc_log_string"):
            pass
        elif name == "usb_ifnum_to_if":
            assert (a, b) == (USB, 1)
            self.events.append((name,))
            result = 0 if self.case == "no_interface" else IFACE
        elif name == "xhci_sideband_add_endpoint":
            assert (a, b) == (SIDEBAND, EP)
            self.events.append((name,))
            result = -5  # Stop stock execution before resource allocation.
        else:
            raise AssertionError(f"Unexpected descriptor service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, case, stock, resp_size):
        self.case, self.events = case, []
        for addr, length in ((SUB, 0x100), (USB, 0x800), (FMT, 0x80),
                             (IFACE, 0x80), (ALT, 0x28), (CTRL, 0x28),
                             (EXTRA, 0x80), (CTRL_EXTRA, 0x80), (EP, 0x80),
                             (AUDIO_EP, 0x1600), (RESP, 0x200), (REQ, 0x80),
                             (ASSOC, 0x40)):
            self.put(addr, bytes(length))
        dev = self.symbols["uadev"]
        self.put(dev, bytes(0x58))
        self.u64(self.symbols["uaudio_svc"], MEM + 0xb600)
        self.u64(self.symbols["uaudio_qdev"], MEM + 0xb700)
        self.u64(dev + 8, CTRL)
        self.u64(dev + 0x38, SIDEBAND)
        self.u64(SUB + 8, USB)
        self.u64(SUB + 0x20, FMT)
        self.u64(SUB + 0x68, AUDIO_EP)
        self.byte(FMT + 0x28, 1)
        self.u64(IFACE, ALT)
        self.u32(IFACE + 0x10, 1)
        self.u64(IFACE + 0x18, ASSOC)
        self.byte(ASSOC + 5, 2)
        self.put(ALT, bytes((9, 4, 1, 1, 1, 1, 2, 0, 0)))
        self.u32(ALT + 0xc, 13)
        self.u64(ALT + 0x10, EXTRA)
        self.u64(ALT + 0x18, EP)
        self.u32(CTRL + 0xc, 5)
        self.u64(CTRL + 0x10, CTRL_EXTRA)
        self.put(CTRL_EXTRA, bytes((5, 0x24, 1, 0, 2)))
        self.put(EXTRA, bytes((6, 0x24, 2, 1, 2, 3, 7, 0x24, 1, 1, 9, 0, 0)))
        self.put(EP, bytes((9, 5, 0x81, 1, 0x60, 0, 1, 0, 0)))
        self.u32(USB + 0x5d0, 7)
        self.u32(AUDIO_EP + 0x15d0, (1 << 15) | 0x80)
        self.u64(USB + 0x468 + 8, EP)
        if case == "no_interface":
            pass
        elif case == "no_ctrl":
            self.u64(dev + 8, 0)
        elif case == "no_format":
            self.u32(ALT + 0xc, 0)
        elif case == "no_header":
            self.u32(CTRL + 0xc, 0)
        elif case == "no_general":
            self.u32(ALT + 0xc, 6)
        elif case == "no_endpoint":
            self.u64(SUB + 0x68, AUDIO_EP)
            self.u64(USB + 0x468 + 8, 0)
        elif case == "uac2":
            self.byte(ALT + 7, 0x20)
        elif case.startswith("uac3_"):
            self.byte(ALT + 7, 0x30)
            packet = int(case.split("_")[1], 16)
            self.put(EP + 4, packet.to_bytes(2, "little"))
        elif case == "unknown_protocol":
            self.byte(ALT + 7, 0x40)
        elif case == "truncated_format":
            self.put(EXTRA, bytes((2, 0x24, 0, 0, 0, 0)))
        if stock:
            ret = signed32(self.invoke("prepare_qmi_response", SUB, REQ, RESP, 0))
            ready = ("xhci_sideband_add_endpoint",) in self.events
            if ready:
                assert ret == -19
        else:
            ret = signed32(self.invoke("uaudio_descriptor_stage_review", SUB, 0, RESP))
            ready = ret == 0
        return (ready, 0 if ready else ret, bytes(self.uc.mem_read(RESP, resp_size)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = DescriptorModule(args.stock), DescriptorModule(args.candidate)
    size = candidate.read(candidate.symbols["request_layout"] + 32, 4)
    cases = ("uac1", "uac2", "no_interface", "no_ctrl", "no_format", "no_header",
             "no_general", "no_endpoint", "unknown_protocol", "truncated_format")
    cases += tuple(f"uac3_{n:x}" for n in (0x60, 0x62, 0xc0, 0xc4, 0x90, 0x93,
                                            0x120, 0x126, 0x55))
    for case in cases:
        expected, actual = stock.run_case(case, True, size), candidate.run_case(case, False, size)
        assert expected == actual, (case, expected[:2], actual[:2],
                                    expected[2].hex(), actual[2].hex())
    print(json.dumps({"cases": len(cases), "matched": len(cases),
                      "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "scope": "Descriptor phase before sideband allocation",
                      "hardware": False}, indent=2))


if __name__ == "__main__":
    main()
