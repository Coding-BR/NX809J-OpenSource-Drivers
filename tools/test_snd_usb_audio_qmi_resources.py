#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USB audio resource preparation with mocked kernel services."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from test_snd_usb_audio_qmi_core_emulation import AudioModule, signed32
from test_soc_fan_emulation import MEM, MASK, arm
from unicorn import UC_HOOK_CODE

(SUB, USB, FMT, IFACE, ALT, CTRL, EXTRA, CTRL_EXTRA, EP, AUDIO_EP, RESP,
 REQ, ASSOC, SIDE, QDEV, CHIP, STREAM, SYNC, SYNC_EP, BUS, CONTROLLER,
 PARENT, NODE, SYSDEV, CONFIG, DATA_TABLE, SYNC_TABLE, EVENT_TABLE,
 DATA_SG, SYNC_SG, EVENT_SG, BUF_SG, BUF) = (MEM + n for n in (
    0x1000, 0x2000, 0x3000, 0x4000, 0x5000, 0x5100, 0x6000, 0x6100,
    0x7000, 0x8000, 0xb000, 0xb200, 0xb400, 0xb500, 0xb700, 0xc000,
    0xc800, 0xd000, 0xd100, 0xd200, 0xd300, 0xd400, 0xd800, 0xe000,
    0xe800, 0xe900, 0xea00, 0xeb00, 0xec00, 0xed00, 0xee00, 0xef00, 0xf000))
INFO_BUF = MEM + 0xb800


class ResourceModule(AudioModule):
    def install_hooks(self):
        for name in ("uaudio_iommu_map", "uaudio_iommu_unmap"):
            addr = self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.intercept, name, begin=addr, end=addr)
        self.put(self.externals["memstart_addr"], struct.pack("<Q", 0x80000000))

    def intercept(self, uc, pc, size, name):
        a, b, c, d, e = (self.x(i) for i in range(5))
        if name == "uaudio_iommu_map":
            self.events.append(("map", a, b, c, d, bool(e)))
            key = {0: "event", 1: "sync" if self.maps.get(1) else "data", 2: "buffer"}[a]
            self.maps[a] = True
            result = 0 if self.case == "map_" + key else {
                "event": 0x1000, "data": 0x22000, "sync": 0x23000, "buffer": 0x422000}[key]
        else:
            self.events.append(("unmap", a, b, c, d))
            if a == 0:
                self.byte(QDEV + 0x68, 0)
            result = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d, e, f = (self.x(i) for i in range(6))
        result = 0
        if name in ("_printk", "_dev_err", "ipc_log_string"):
            pass
        elif name == "usb_ifnum_to_if":
            assert (a, b) == (USB, 1)
            result = IFACE
        elif name == "xhci_sideband_add_endpoint":
            assert a == SIDE and b in (EP, SYNC_EP)
            self.events.append(("add", b))
            result = -5 if self.case == ("add_data" if b == EP else "add_sync") else 0
        elif name == "xhci_sideband_get_endpoint_buffer":
            assert a == SIDE and b in (EP, SYNC_EP)
            self.events.append(("get_ring", b))
            result = 0 if self.case == ("get_data" if b == EP else "get_sync") else (
                DATA_TABLE if b == EP else SYNC_TABLE)
        elif name == "xhci_sideband_create_interrupter":
            assert (a, b, c, d, e) == (SIDE, 1, 0, 0, 3)
            self.events.append(("create_event",))
            result = -12 if self.case == "create_event" else 0
        elif name == "xhci_sideband_get_event_buffer":
            assert a == SIDE
            self.events.append(("get_event",))
            result = 0 if self.case == "get_event" else EVENT_TABLE
        elif name in ("xhci_sideband_remove_endpoint", "xhci_sideband_remove_interrupter"):
            assert a == SIDE
            self.events.append((name, b) if name.endswith("endpoint") else (name,))
        elif name == "sg_free_table":
            kind = {DATA_TABLE: "data", SYNC_TABLE: "sync", EVENT_TABLE: "event"}.get(a, "buffer")
            self.events.append(("free_sg", kind))
        elif name == "of_alias_get_id":
            assert a == NODE and self.string(b) == b"xhci"
            self.events.append(("alias",))
            result = -1 if self.case == "no_alias" else 2
        elif name == "usb_alloc_coherent":
            assert a == USB
            self.events.append(("alloc_buf", b))
            if self.case != "alloc_buf":
                self.u64(d, 0xabcdef)
                result = BUF
        elif name == "dma_get_sgtable_attrs":
            assert (a, c, d, f) == (SYSDEV, BUF, 0xabcdef, 0)
            self.events.append(("get_buf_sg", e))
            if self.case == "get_buf_sg":
                result = -5
            else:
                self.u64(b, BUF_SG)
                self.u32(b + 8, 1)
                self.u32(b + 12, 1)
        elif name == "usb_free_coherent":
            if a == USB and c == 0:
                self.events.append(("free_null", b))
                uc.reg_write(arm.UC_ARM64_REG_X0, 0)
                return
            assert (a, c, d) == (USB, BUF, 0xabcdef)
            self.events.append(("free_buf", b))
        elif name == "__init_waitqueue_head":
            self.events.append(("init_wait", a - self.symbols["uadev"]))
        elif name in ("__kmalloc_noprof", "__kmalloc_cache_noprof"):
            size = a if name == "__kmalloc_noprof" else c
            self.events.append(("alloc_info", size))
            if self.case != "alloc_info":
                self.put(INFO_BUF, bytes(size))
                result = INFO_BUF
        elif name in ("mutex_lock", "mutex_unlock"):
            assert a == CHIP + 0xa0
            self.events.append((name,))
        else:
            raise AssertionError(f"Unexpected resource service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, case, stock):
        self.case, self.events, self.maps = case, [], {}
        for addr, size in ((SUB, 0x100), (USB, 0x800), (FMT, 0x80), (IFACE, 0x80),
                           (ALT, 0x28), (CTRL, 0x28), (EXTRA, 0x80), (CTRL_EXTRA, 0x80),
                           (EP, 0x80), (AUDIO_EP, 0x1600), (RESP, 0x200), (REQ, 0x80),
                           (QDEV, 0x70), (CHIP, 0x800), (STREAM, 0x400), (SYNC, 0x1600),
                           (SYNC_EP, 0x80), (BUS, 0x100), (CONTROLLER, 0x400),
                           (PARENT, 0x400), (CONFIG, 0x80)):
            self.put(addr, bytes(size))
        dev = self.symbols["uadev"]
        self.put(dev, bytes(0x58 * 32))
        self.u64(self.symbols["uaudio_svc"], MEM + 0xb600)
        self.u64(self.symbols["uaudio_qdev"], QDEV)
        self.u32(QDEV + 8, 7)
        self.u32(QDEV + 12, 3)
        self.u64(dev + 8, CTRL)
        self.u64(dev + 0x38, SIDE)
        self.u64(dev + 0x50, CHIP)
        self.u32(dev + 0x18, 1)
        self.u64(SUB, STREAM)
        self.u64(SUB + 8, USB)
        self.u64(SUB + 0x20, FMT)
        self.u64(SUB + 0x68, AUDIO_EP)
        self.u64(STREAM, CHIP)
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
        self.put(SYNC_EP, bytes((9, 5, 0x02, 1, 0x60, 0, 1, 0, 0)))
        self.u32(USB + 0x5d0, 7)
        self.u32(USB + 0x1c, 3 if case != "speed" else 4)
        self.u64(USB + 0x50, BUS)
        self.u64(BUS, CONTROLLER)
        self.u64(BUS + 8, SYSDEV)
        self.u64(CONTROLLER + 8, PARENT)
        self.u64(PARENT + 0x2e8, NODE)
        self.u64(USB + 0x458, CONFIG)
        self.byte(CONFIG + 4, 2)
        self.u32(AUDIO_EP + 0x15d0, (1 << 15) | 0x80)
        self.u64(USB + 0x468 + 8, EP)
        self.u64(USB + 0x4e8 + 16, SYNC_EP)
        if case != "no_sync":
            self.u64(SUB + 0x70, SYNC)
            self.u32(SYNC + 0x15d0, (2 << 15))
        self.u32(REQ + 36, 4097)
        if case == "cap":
            self.u32(REQ + 36, 0x20000)
        if case == "zero":
            self.u32(REQ + 36, 0)
        if case == "implicit_sync":
            self.u64(USB + 0x4e8 + 16, 0)
        if case == "no_controller":
            self.u64(CONTROLLER + 8, 0)
        if case == "existing":
            self.u32(dev + 0x18, 2)
            self.u32(dev + 0x40, 2)
            self.u64(dev + 0x48, INFO_BUF)
            self.put(INFO_BUF, bytes(0xa0))
        if case.startswith("speed_"):
            self.u32(USB + 0x1c, int(case.split("_")[1]))
        for table, sg, page, dma in ((DATA_TABLE, DATA_SG, 1, 0x111000),
                                     (SYNC_TABLE, SYNC_SG, 2, 0x222000),
                                     (EVENT_TABLE, EVENT_SG, 3, 0x333000),
                                     (BUF_SG, BUF_SG + 0x40, 4, 0x444000)):
            self.u64(table, sg)
            self.u64(sg, 0xfffffffe00000000 + page * 0x40)
            self.u64(sg + 0x10, dma)
        ret = signed32(self.invoke("prepare_qmi_response", SUB, REQ, RESP, 0))
        info = self.read(dev + 0x48, 8)
        info_data = bytes(self.uc.mem_read(info, 0x50)).hex() if info else None
        # Queue initialization and pointer values are compared separately.
        state = (self.read(dev + 0x18, 4), self.read(dev + 0x40, 4),
                 self.read(dev + 0x10, 8), self.read(QDEV + 0x60, 8),
                 self.read(QDEV + 0x68, 1), info_data)
        return ret, self.events, bytes(self.uc.mem_read(RESP, self.resp_size)).hex(), state


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    args = p.parse_args()
    stock, candidate = ResourceModule(args.stock), ResourceModule(args.candidate)
    stock.resp_size = candidate.resp_size = candidate.read(candidate.symbols["request_layout"] + 32, 4)
    stock.install_hooks()
    candidate.install_hooks()
    cases = ("ok", "no_sync", "implicit_sync", "existing", "cap", "zero",
             "no_alias", "no_controller", "add_data", "get_data",
             "add_sync", "get_sync", "create_event", "get_event", "map_event", "speed",
             "map_data", "map_sync", "alloc_buf", "map_buffer", "alloc_info")
    cases += tuple(f"speed_{speed}" for speed in (1, 2, 3, 5, 6))
    for case in cases:
        expected, actual = stock.run_case(case, True), candidate.run_case(case, False)
        # The candidate avoids a null free and releases resources left behind
        # by stock on these failure paths.
        if case == "alloc_buf":
            assert ("free_null", 8192) in expected[1]
            expected[1].remove(("free_null", 8192))
        if case == "map_buffer":
            assert ("free_sg", "buffer") in actual[1]
            actual[1].remove(("free_sg", "buffer"))
        if case == "alloc_info":
            extra = ("unmap", 2, 0x422000, 8192, 8192)
            assert extra in actual[1]
            actual[1].remove(extra)
        assert expected == actual, (case, expected, actual)
    ret, events, _, _ = candidate.run_case("get_buf_sg", False)
    assert ret == -12 and ("free_buf", 8192) in events
    print(json.dumps({"cases": len(cases), "matched": len(cases) - 3,
                      "documented_cleanup_differences": 3, "candidate_only_sg_failure": 1,
                      "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "scope": "Resource preparation and failure cleanup with mocked kernel services",
                      "hardware": False}, indent=2))


if __name__ == "__main__":
    main()
