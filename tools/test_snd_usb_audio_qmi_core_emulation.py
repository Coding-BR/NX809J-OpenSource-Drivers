#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected USB audio helpers with mocked ARM64 kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random

from test_soc_fan_emulation import Module, MEM, MASK, arm

HEAD, CURR, REMAIN, SUBS, DEV, SVC = (MEM + n for n in
                                    (0x1000, 0x1100, 0x1200, 0x1300, 0x1400, 0x1500))
POOL = MEM + 0x2000
QDEV, DOMAIN, INFO, UDEV, STREAM, CHIP = (MEM + n for n in
                                         (0x1600, 0x1700, 0x1800, 0x1900, 0x1a00, 0x1b00))
CARD, DEV, SIDEBAND = MEM + 0x1d00, MEM + 0x1e00, MEM + 0x1f00
PAGE = 4096


def signed32(value):
    value &= 0xffffffff
    return value - 0x100000000 if value & 0x80000000 else value


class AudioModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name in ("_printk", "ipc_log_string"):
            result = 0
        elif name in ("__kmalloc_cache_noprof", "__kmalloc_noprof"):
            if self.fail:
                result = 0
            else:
                result = POOL + self.allocations * 0x40
                self.allocations += 1
                assert self.allocations <= 64
                self.put(result, bytes(0x40))
        elif name == "iommu_unmap":
            a, b, c = (self.x(i) for i in range(3))
            self.events.append((name, a, b, c))
            result = c if not self.short_unmap else 0
        elif name == "iommu_map":
            self.events.append((name, *(self.x(i) for i in range(6))))
            result = -5 if self.map_fail == self.map_calls else 0
            self.map_calls += 1
        elif name == "sg_next":
            a = self.x(0)
            self.events.append((name, a))
            result = 0 if a == self.sg_last else a + 0x40
        elif name == "usb_free_coherent":
            self.events.append((name, *(self.x(i) for i in range(4))))
            result = 0
        elif name in ("snd_usb_hw_free", "snd_usb_autosuspend"):
            self.events.append((name, self.x(0)))
            result = 0
        elif name == "xhci_sideband_register":
            self.events.append((name, self.x(0), self.x(1), self.x(2)))
            result = 0 if self.register_fail else SIDEBAND
        elif name in ("xhci_sideband_remove_interrupter", "kfree"):
            self.events.append((name, self.x(0)))
            result = 0
        elif name == "xhci_sideband_remove_endpoint":
            self.events.append((name, self.x(0), self.x(1)))
            result = 0
        elif name == "snd_usb_unregister_platform_ops":
            self.events.append((name,))
            result = 0
        elif name == "iommu_detach_device":
            self.events.append((name, self.x(0), self.x(1)))
            result = 0
        elif name == "iommu_domain_free":
            self.events.append((name, self.x(0)))
            result = 0
        elif name == "memset":
            a, b, c = (self.x(i) for i in range(3))
            assert c <= 4096
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name in ("pm_runtime_barrier", "snd_usb_autoresume",
                      "snd_usb_lock_shutdown", "snd_usb_unlock_shutdown"):
            self.events.append((name, self.x(0)))
            result = self.options["lock"] if name == "snd_usb_lock_shutdown" else 0
        elif name == "snd_usb_hw_params":
            self.events.append((name, self.x(0), bytes(uc.mem_read(self.x(1), 0x260)).hex()))
            result = self.options["hw"]
        elif name == "snd_usb_endpoint_prepare":
            self.events.append((name, self.x(0), self.x(1)))
            result = self.options["sync"] if self.x(1) == MEM + 0xa100 else self.options["data"]
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name, self.x(0)))
            result = 0
        elif name == "qmi_send_indication":
            handle, addr, msg, length, descriptor, payload = (self.x(i) for i in range(6))
            assert descriptor == self.symbols["qmi_uaudio_stream_ind_msg_v01_ei"]
            self.events.append((name, handle, bytes(uc.mem_read(addr, 12)).hex(),
                                msg, length, bytes(uc.mem_read(payload, 188)).hex()))
            return_value = -5 if self.wait_mode == "send_failure" else 0
            result = return_value
        elif name == "init_wait_entry":
            self.events.append((name,))
            result = 0
        elif name == "prepare_to_wait_event":
            self.events.append((name, self.x(0) - self.wait_slot, self.x(2)))
            result = -512 if self.wait_mode == "signal" else 0
        elif name == "schedule_timeout":
            self.events.append((name, self.x(0)))
            if self.wait_mode in ("done", "send_failure"):
                self.u32(self.wait_slot + 0x18, 0)
                result = 1
            else:
                result = 0
        elif name == "finish_wait":
            self.events.append((name, self.x(0) - self.wait_slot))
            result = 0
        elif name == "xhci_sideband_unregister":
            self.events.append((name, self.x(0)))
            result = 0
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def reset(self, capacity):
        self.allocations, self.fail = 0, False
        self.u64(HEAD, HEAD)
        self.u64(HEAD + 8, HEAD)
        self.u64(CURR, 0x10000)
        self.u64(REMAIN, capacity)
        if "uaudio_svc" in self.symbols:
            self.u64(self.symbols["uaudio_svc"], SVC)
            self.u64(SVC + 0x18, 0)

    def snapshot(self):
        nodes = []
        p = self.read(HEAD, 8)
        previous = HEAD
        while p != HEAD:
            assert POOL <= p < POOL + 64 * 0x40 and len(nodes) < 64
            assert self.read(p + 8, 8) == previous
            nodes.append((self.read(p + 16, 8), self.read(p + 24, 8),
                          self.read(p + 32, 1)))
            previous, p = p, self.read(p, 8)
        assert self.read(HEAD + 8, 8) == previous
        return (self.read(CURR, 8), self.read(REMAIN, 8), nodes)

    def interval(self, speed, interval):
        self.u64(SUBS + 8, DEV)
        self.u32(DEV + 0x1c, speed)
        return signed32(self.invoke("get_data_interval_from_si", SUBS, interval))

    def get(self, size, fail=False):
        self.fail = fail
        return self.invoke("uaudio_get_iova", CURR, REMAIN, HEAD, size)

    def put_iova(self, address, size):
        self.invoke("uaudio_put_iova", address, size, HEAD, REMAIN)

    def reset_qdev(self, event_mapped=False, short_unmap=False):
        self.reset(0)
        self.events = []
        self.short_unmap = short_unmap
        self.map_fail, self.map_calls, self.sg_last = -1, 0, 0
        if "memstart_addr" in self.externals:
            self.u64(self.externals["memstart_addr"], 0)
        self.put(QDEV, bytes(0x70))
        self.u64(self.symbols["uaudio_qdev"], QDEV)
        self.u64(QDEV + 0x18, DOMAIN)
        for offset, base in ((0x20, 0x10000), (0x40, 0x30000)):
            head = QDEV + offset
            self.u64(head, head)
            self.u64(head + 8, head)
            self.u64(head + 0x10, 0x10000)
            self.u64(head + 0x18, base)
            for size in (PAGE, 2 * PAGE):
                self.invoke("uaudio_get_iova", head + 0x18, head + 0x10, head, size)
        self.byte(QDEV + 0x68, int(event_mapped))
        self.events = []

    def qsnapshot(self):
        lists = []
        for offset in (0x20, 0x40):
            head = QDEV + offset
            p, nodes = self.read(head, 8), []
            while p != head:
                assert len(nodes) < 64
                nodes.append((self.read(p + 16, 8), self.read(p + 24, 8),
                              self.read(p + 32, 1)))
                p = self.read(p, 8)
            lists.append((self.read(head + 16, 8), self.read(head + 24, 8), nodes))
        return (lists, self.read(QDEV + 0x68, 1), list(self.events))

    def unmap_case(self, kind, iova, size, mapped, short):
        self.reset_qdev(True, short)
        self.invoke("uaudio_iommu_unmap", kind, iova, size, mapped)
        return self.qsnapshot()

    def cleanup_case(self, flags, short):
        self.reset_qdev(True, short)
        self.put(INFO, bytes(0x50))
        for offset, value in ((0, 0x10000), (8, PAGE), (16, 0x11000),
                              (24, 2 * PAGE), (32, 0x30000), (40, PAGE),
                              (48, 0x1234000), (64, UDEV)):
            if flags & 1 or offset >= 48:
                self.u64(INFO + offset, value)
        self.byte(INFO + 0x4c, int(bool(flags & 2)))
        self.invoke("uaudio_dev_intf_cleanup", UDEV, INFO if flags & 4 else 0)
        return (bytes(self.uc.mem_read(INFO, 0x50)).hex(), self.qsnapshot())

    def disable_case(self):
        self.events = []
        self.u64(SUBS, STREAM)
        self.u64(STREAM, CHIP)
        self.invoke("disable_audio_stream", SUBS)
        return self.events

    def connect_case(self, card, count, fail):
        self.events = []
        self.register_fail = fail
        self.put(CHIP, bytes(0x120))
        self.u64(CHIP + 0x10, CARD)
        self.u32(CARD, card)
        self.u32(CHIP + 0x100, count)
        for i in range(16):
            self.u64(CHIP + 0x18 + 8 * i, UDEV + 8 * i)
        self.invoke("uaudio_connect", CHIP)
        result = []
        for i in range(32):
            addr = self.symbols["uadev"] + i * 0x58
            result.append((self.read(addr + 0x38, 8), self.read(addr + 0x50, 8)))
        return (self.events, result)

    def device_cleanup_case(self, card, mask, active, present, short):
        self.reset_qdev(True, short)
        self.u64(QDEV + 0x60, mask)
        self.put(CHIP, bytes(0x120))
        self.u64(CHIP + 0x10, CARD)
        self.u32(CARD, card)
        self.put(DEV, bytes(0x58))
        self.u64(DEV, UDEV if present else 0)
        self.u32(DEV + 0x10, card)
        self.u32(DEV + 0x40, 2)
        self.u64(DEV + 0x48, INFO)
        self.u64(DEV + 0x50, CHIP)
        slot = self.symbols["uadev"] + card * 0x58
        self.u64(slot + 0x38, SIDEBAND)
        for i in range(2):
            self.put(INFO + i * 0x50, bytes(0x50))
            self.byte(INFO + i * 0x50 + 0x4c, (active >> i) & 1)
        self.invoke("uaudio_dev_cleanup", DEV)
        return (bytes(self.uc.mem_read(DEV, 0x58)).hex(),
                bytes(self.uc.mem_read(INFO, 0xa0)).hex(),
                self.read(QDEV + 0x60, 8), self.qsnapshot())

    def remove_case(self):
        self.reset_qdev()
        self.invoke("uaudio_qmi_plat_remove", MEM + 0x9000)
        return self.read(QDEV + 0x18, 8), self.events

    def enable_case(self, fmt, channels, rate, sync, shutdown, present, hw, lock, sync_ret, data):
        self.reset(0)
        self.events = []
        self.options = dict(hw=hw, lock=lock, sync=sync_ret, data=data)
        self.put(SUBS, bytes(0x100))
        self.put(CHIP, bytes(0x120))
        self.u64(SUBS, STREAM)
        self.u64(SUBS + 8, DEV)
        self.u32(DEV + 0x1c, 3)
        self.u64(SUBS + 0x20, MEM + 0xa300)
        self.put(MEM + 0xa300, bytes(0x80))
        self.u64(STREAM, CHIP)
        self.u64(SUBS + 0x68, MEM + 0xa200)
        self.u64(SUBS + 0x70, MEM + 0xa100 if sync else 0)
        self.u64(CHIP + 0x18, MEM + 0xa000 if present else 0)
        self.u32(CHIP + 0xd8, shutdown)
        result = signed32(self.invoke("enable_audio_stream", SUBS, fmt, channels, rate))
        return result, self.events

    def map_case(self, kind, coherent, size, lengths, fail, mapped):
        self.reset_qdev(mapped)
        self.map_fail = fail
        table, sg = MEM + 0xb000, MEM + 0xb100
        self.put(table, bytes(0x400))
        if lengths is not None:
            self.u64(table, sg)
            self.u32(table + 8, len(lengths))
            self.sg_last = sg + max(0, len(lengths) - 1) * 0x40
            for i, (offset, length) in enumerate(lengths):
                entry = sg + i * 0x40
                self.u64(entry, 0xfffffffe00000000 + i * 0x1000)
                self.u32(entry + 8, offset)
                self.u32(entry + 12, length)
        result = self.invoke("uaudio_iommu_map", kind, coherent, 0x12345000,
                             size, table if lengths is not None else 0)
        return result, self.qsnapshot()

    def disconnect_case(self, callback, match, active, shutdown, direction, pipes):
        self.reset_qdev(True)
        slots = self.symbols["uadev"]
        self.put(slots, bytes(32 * 0x58))
        chip, stream, usb = MEM + 0xc000, MEM + 0xc800, MEM + 0xd000
        self.put(chip, bytes(0x400))
        self.put(stream, bytes(0x200))
        self.put(usb, bytes(0x800))
        self.put(INFO, bytes(0x50))
        self.put(SVC, bytes(0x20))
        self.u64(self.symbols["uaudio_svc"], SVC)
        self.u64(SVC, MEM + 0xe000)
        self.u32(SVC + 0xc, 12)
        self.u32(SVC + 0x10, 34)
        self.byte(SVC + 0x14, 1)
        self.u64(QDEV + 0x60, 1)
        self.u64(slots, usb)
        self.u32(slots + 0x10, 0)
        self.u32(slots + 0x14, 3)
        self.u32(slots + 0x18, 1)
        self.u64(slots + 0x38, SIDEBAND)
        self.u32(slots + 0x40, 1)
        self.u64(slots + 0x48, INFO)
        self.u64(slots + 0x50, chip)
        self.u64(chip + 0x10, CARD)
        self.u32(CARD, 0)
        self.u32(chip + 0xd8, shutdown)
        self.u32(chip + 0x158, 2)
        head, link = chip + 0x118, stream + 0x1b8
        self.u64(head, link)
        self.u64(head + 8, link)
        self.u64(link, head)
        self.u64(link + 8, head)
        self.u64(stream, chip)
        self.u32(stream + 0x10, 1)
        self.u64(stream + 0x18, stream)
        self.u64(stream + 0x18 + 0xd0, stream)
        self.byte(INFO + 0x49, 0)
        self.byte(INFO + 0x4a, 1 if match else 0)
        self.byte(INFO + 0x4b, direction)
        self.byte(INFO + 0x4c, active)
        self.u32(INFO + 0x38, 0x80 if pipes & 1 else 0)
        self.u32(INFO + 0x3c, 1 if pipes & 2 else 0)
        self.u64(usb + 0x468, MEM + 0xe100)
        self.u64(usb + 0x4e8 + 8, MEM + 0xe200)
        if callback == "direct":
            self.invoke("uaudio_qmi_disconnect")
        elif callback == "bye":
            self.invoke("uaudio_qmi_bye_cb", MEM + 0xe000, 12)
        elif callback == "wrong_bye":
            self.invoke("uaudio_qmi_bye_cb", MEM + 0xe000, 13)
        elif callback == "client":
            self.invoke("uaudio_qmi_svc_disconnect_cb", MEM + 0xe000, 12, 34)
        else:
            self.invoke("uaudio_qmi_svc_disconnect_cb", MEM + 0xe000, 12, 35)
        return (bytes(self.uc.mem_read(slots, 0x58)).hex(),
                bytes(self.uc.mem_read(INFO, 0x50)).hex(),
                bytes(self.uc.mem_read(SVC, 0x20)).hex(), self.qsnapshot())

    def unplug_case(self, mode, active, present, sideband):
        self.reset_qdev(True)
        slots = self.symbols["uadev"]
        self.put(slots, bytes(32 * 0x58))
        chip, usb = MEM + 0xc000, MEM + 0xd000
        self.put(chip, bytes(0x400))
        self.put(usb, bytes(0x800))
        self.put(SVC, bytes(0x20))
        self.u64(self.symbols["uaudio_svc"], SVC)
        self.u64(SVC, MEM + 0xe000)
        self.u64(chip + 0x10, CARD)
        self.u32(CARD, 0)
        self.u32(usb + 0x5d0, 7)
        self.u64(slots, usb if present else 0)
        self.u32(slots + 0x10, 0)
        self.u32(slots + 0x18, active)
        self.u64(slots + 0x38, SIDEBAND if sideband else 0)
        self.u64(slots + 0x50, chip)
        self.u64(QDEV + 0x60, 1)
        self.wait_mode, self.wait_slot = mode, slots
        self.invoke("uaudio_disconnect", chip)
        return bytes(self.uc.mem_read(slots, 0x58)).hex(), self.qsnapshot()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = AudioModule(args.stock), AudioModule(args.candidate)
    # Fixtures use the stock offsets. Fail if the candidate kernel layout changes.
    expected_layout = (0x10, 0x18, 0x100, 0xd8, 0x50, 0x68, 0x70, 0x118,
                       0x158, 0x1b8, 0x10, 0x18, 0xd0, 0x468, 0x4e8)
    layout = candidate.symbols["review_layout"]
    assert tuple(candidate.read(layout + 4 * i, 4)
                 for i in range(len(expected_layout))) == expected_layout
    cases, differences = 0, []

    def compare(case, left, right):
        nonlocal cases
        cases += 1
        if left != right:
            differences.append(dict(case=case, stock=left, candidate=right))
            if len(differences) >= 8:
                raise RuntimeError(json.dumps(differences))

    for fmt in list(range(256)) + [0x7fffffff, 0x80000000, 0xffffffff]:
        compare(["format", fmt], signed32(stock.invoke("map_pcm_format", fmt)),
                signed32(candidate.invoke("map_pcm_format", fmt)))
    intervals = set(range(0, 2100, 7)) | {0, 1, 124, 125, 126, 999, 1000, 1001, 0xffffffff}
    for unit in (125, 1000):
        for power in range(19):
            for delta in (-1, 0, 1):
                intervals.add((unit * (1 << power) + delta) & 0xffffffff)
    for speed, interval in itertools.product(range(9), sorted(intervals)):
        compare(["interval", speed, interval], stock.interval(speed, interval),
                candidate.interval(speed, interval))

    rng = random.Random(809)
    for scenario in range(150):
        capacity = rng.choice([0, PAGE, 4 * PAGE, 16 * PAGE, 32 * PAGE])
        for module in (stock, candidate):
            module.reset(capacity)
        live = []
        for step in range(30):
            if live and rng.randrange(3) == 0:
                i = rng.randrange(len(live))
                addr, size = live.pop(i)
                for module in (stock, candidate):
                    module.put_iova(addr, size)
                compare(["put", scenario, step], stock.snapshot(), candidate.snapshot())
            else:
                size = rng.choice([0, 1, PAGE - 1, PAGE, 2 * PAGE, 3 * PAGE, 8 * PAGE])
                fail = rng.randrange(8) == 0
                a, b = stock.get(size, fail), candidate.get(size, fail)
                compare(["get", scenario, step, size, fail],
                        (a, stock.snapshot()), (b, candidate.snapshot()))
                if a and size:
                    live.append((a, size))
    for kind, iova, size, mapped, short in itertools.product(
            range(4), (0, 0x1000, 0x10000, 0x11000, 0x30000, 0x31000),
            (0, PAGE, 2 * PAGE), (0, PAGE, 2 * PAGE), (False, True)):
        case = (kind, iova, size, mapped, short)
        compare(["unmap", *case], stock.unmap_case(*case), candidate.unmap_case(*case))
    for flags, short in itertools.product(range(8), (False, True)):
        compare(["cleanup", flags, short], stock.cleanup_case(flags, short),
                candidate.cleanup_case(flags, short))
    compare(["disable"], stock.disable_case(), candidate.disable_case())
    for card, count, fail in itertools.product((0, 1, 31, 32), (1, 2, 16), (False, True)):
        case = (card, count, fail)
        compare(["connect", *case], stock.connect_case(*case), candidate.connect_case(*case))
    for card, mask, active, present, short in itertools.product(
            (0, 1, 31), (1, 2, 3, 1 << 31, (1 << 31) | 1), range(4),
            (False, True), (False, True)):
        case = (card, mask, active, present, short)
        compare(["device_cleanup", *case], stock.device_cleanup_case(*case),
                candidate.device_cleanup_case(*case))
    compare(["platform_remove"], stock.remove_case(), candidate.remove_case())
    for kind, coherent, size, lengths, fail, mapped in itertools.product(
            range(4), (False, True), (0, PAGE, 2 * PAGE, 3 * PAGE, PAGE + 1),
            (None, (), ((0, PAGE),), ((10, PAGE), (0, PAGE))),
            (-1, 0, 1), (False, True)):
        case = (kind, coherent, size, lengths, fail, mapped)
        compare(["map", *case], stock.map_case(*case), candidate.map_case(*case))
    for callback, match, active, shutdown, direction, pipes in itertools.product(
            ("direct", "bye", "wrong_bye", "client", "wrong_client"),
            (False, True), (False, True), (0, 1), (0, 1, 2), range(4)):
        case = (callback, match, active, shutdown, direction, pipes)
        compare(["disconnect", *case], stock.disconnect_case(*case),
                candidate.disconnect_case(*case))
    for case in itertools.product(("done", "timeout", "signal", "send_failure"),
                                  (0, 1), (False, True), (False, True)):
        compare(["unplug", *case], stock.unplug_case(*case), candidate.unplug_case(*case))
    for fmt, channels, rate, sync, shutdown, present, failures in itertools.product(
            (0, 1, 2, 10, 32, 35, 63), (1, 2, 8), (8000, 44100, 192000),
            (False, True), (False, True), (False, True),
            ((0, 0, 0, 0), (-5, 0, 0, 0), (0, -16, 0, 0),
             (0, 0, -5, 0), (0, 0, 0, -22))):
        case = (fmt, channels, rate, sync, shutdown, present, *failures)
        compare(["enable", *case], stock.enable_case(*case), candidate.enable_case(*case))
    safety_cases = 0
    for fmt in (64, 255, 0xffffffff):
        result, events = candidate.enable_case(fmt, 2, 48000, False, False, True,
                                               0, 0, 0, 0)
        assert result == -22 and not events
        safety_cases += 1
    for count in (0, 17):
        events, _ = candidate.connect_case(0, count, False)
        assert not events
        safety_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, differences=differences,
                          candidate_only_safety_cases=safety_cases,
                          limitations=["Allocation, logging, USB and IOMMU services are mocked",
                                       "Only selected helper routines are compared",
                                       "No QMI, USB, DSP or hardware integration is tested"]), indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
