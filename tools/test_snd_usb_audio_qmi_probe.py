#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the device phase of the USB audio QMI probe with mocked services."""
import argparse
import hashlib
import json

from test_snd_usb_audio_qmi_core_emulation import AudioModule, signed32
from test_soc_fan_emulation import MEM, MASK, arm

PDEV, QDEV, NODE, DOMAIN, SERVICE, BUS = (MEM + n for n in
                                       (0x1000, 0x3000, 0x4000, 0x5000, 0x6000, 0x7000))
HANDLE, OPS, HANDLERS, LOG = (MEM + n for n in (0x8100, 0x9000, 0x9100, 0x9200))
DRIVER, OWNER = MEM + 0x9400, MEM + 0x9500


class ProbeModule(AudioModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "_dev_err"):
            pass
        elif name in ("__kmalloc_cache_noprof", "__kmalloc_noprof"):
            size = c if name == "__kmalloc_cache_noprof" else a
            index = self.alloc_index
            self.alloc_index += 1
            self.events.append(("allocate", size))
            if self.failure != ("svc_alloc" if index == 0 else "handle_alloc"):
                result = SERVICE if index == 0 else HANDLE
                self.put(result, bytes(size))
        elif name == "qmi_handle_init":
            ops = self.symbols["uaudio_svc_ops_options"] if self.stock_mode else OPS
            handlers = self.symbols["uaudio_stream_req_handlers"] if self.stock_mode else HANDLERS
            assert (a, b, c, d) == (HANDLE, 0x2e, ops, handlers)
            self.events.append((name, b))
            result = -22 if self.failure == "qmi_init" else 0
        elif name == "qmi_add_server":
            assert (a, b, c, d) == (HANDLE, 0x41d, 1, 0)
            self.events.append((name, b, c, d))
            result = -5 if self.failure == "server" else 0
        elif name == "qmi_handle_release":
            assert a == HANDLE
            self.events.append((name,))
        elif name == "kfree":
            assert a in (SERVICE, HANDLE)
            self.events.append((name, "svc" if a == SERVICE else "handle"))
        elif name == "ipc_log_context_create":
            assert a == 10 and self.string(b) == b"usb_audio" and c == 0
            self.events.append((name, a, self.string(b).decode(), c))
            result = LOG
        elif name == "__platform_driver_register":
            driver = self.symbols["uaudio_qmi_driver"] if self.stock_mode else DRIVER
            owner = self.symbols["__this_module"] if self.stock_mode else OWNER
            assert (a, b) == (driver, owner)
            self.events.append((name,))
            result = -16 if self.failure == "register" else 0
        elif name == "platform_driver_unregister":
            driver = self.symbols["uaudio_qmi_driver"] if self.stock_mode else DRIVER
            assert a == driver
            self.events.append((name,))
        elif name == "ipc_log_context_destroy":
            assert a == LOG
            self.events.append((name,))
        elif name == "devm_kmalloc":
            self.events.append(("devm_kmalloc", a - PDEV, b, bool(c & 0x100)))
            if self.failure != "alloc":
                self.put(QDEV, bytes(0x70))
                result = QDEV
        elif name == "of_property_read_variable_u32_array":
            prop = self.string(b).decode()
            assert a == NODE and d == 1 and self.x(4) == 0
            self.events.append((name, prop, c - QDEV))
            if self.failure == prop:
                result = -22
            else:
                self.u32(c, 7 if prop.endswith("stream-id") else 3)
                result = 1
        elif name == "iommu_domain_alloc":
            self.events.append((name, a))
            result = 0 if self.failure == "domain" else DOMAIN
        elif name == "iommu_attach_device":
            self.events.append((name, a, b - PDEV))
            result = -5 if self.failure == "attach" else 0
        elif name == "snd_usb_register_platform_ops":
            ops = tuple(self.read(a + i * 8, 8) for i in range(4))
            assert ops[0] == self.symbols["uaudio_connect"]
            assert ops[1] == self.symbols["uaudio_disconnect"]
            assert ops[2:] == (0, 0)
            self.events.append((name,))
            result = -16 if self.failure == "register" else 0
        elif name == "iommu_detach_device":
            self.events.append((name, a, b - PDEV))
        elif name == "iommu_domain_free":
            self.events.append((name, a))
        else:
            raise AssertionError(f"Unexpected probe service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def setup_device(self, stock):
        self.put(PDEV, bytes(0x500))
        self.put(QDEV, bytes(0x70))
        if stock:
            dev_offset, node_offset, bus_offset = 0x10, 0x2e8, 0x80
        else:
            layout = self.symbols["probe_layout"]
            dev_offset, node_offset, bus_offset, size = (
                self.read(layout + i * 4, 4) for i in range(4))
            assert size == 0x70
        self.u64(PDEV + dev_offset + node_offset, NODE)
        self.u64(PDEV + dev_offset + bus_offset, BUS)

    def probe(self, failure, stock):
        self.failure, self.events = failure, []
        self.stock_mode, self.alloc_index = stock, 0
        self.setup_device(stock)
        self.u64(self.symbols["uaudio_svc"], SERVICE)
        self.u64(self.symbols["uaudio_qdev"], 0)
        function = "uaudio_qmi_plat_probe" if stock else "uaudio_qmi_plat_probe_review"
        result = signed32(self.invoke(function, PDEV, OPS, HANDLERS))
        qdev = self.read(self.symbols["uaudio_qdev"], 8)
        assert qdev == (0 if failure == "alloc" else QDEV)
        state = None
        if qdev:
            state = tuple(self.read(qdev + offset, width) for offset, width in
                          ((0, 8), (8, 4), (12, 4), (24, 8), (48, 8),
                           (56, 8), (80, 8), (88, 8)))
            if not result:
                assert self.read(qdev + 32, 8) == qdev + 32
                assert self.read(qdev + 40, 8) == qdev + 32
                assert self.read(qdev + 64, 8) == qdev + 64
                assert self.read(qdev + 72, 8) == qdev + 64
        return result, self.events, state

    def service_probe(self, failure, stock):
        self.failure, self.events = failure, []
        self.stock_mode, self.alloc_index = stock, 0
        self.setup_device(stock)
        self.u64(self.symbols["uaudio_svc"], 0)
        self.u64(self.symbols["uaudio_qdev"], 0)
        fn = "uaudio_qmi_plat_probe" if stock else "uaudio_qmi_plat_probe_review"
        result = signed32(self.invoke(fn, PDEV, OPS, HANDLERS))
        svc = self.read(self.symbols["uaudio_svc"], 8)
        state = (svc, self.read(svc, 8), self.read(svc + 0x18, 8)) if svc else None
        qdev = self.read(self.symbols["uaudio_qdev"], 8)
        device_state = None
        if qdev:
            device_state = tuple(self.read(qdev + offset, width) for offset, width in
                                 ((0, 8), (8, 4), (12, 4), (24, 8), (48, 8),
                                  (56, 8), (80, 8), (88, 8)))
        return result, self.events, state, device_state

    def lifecycle(self, failure, stock):
        self.failure, self.events, self.stock_mode = failure, [], stock
        fn = "init_module" if stock else "uaudio_platform_register_review"
        args = () if stock else (DRIVER, OWNER)
        result = signed32(self.invoke(fn, *args))
        events = list(self.events)
        self.events = []
        self.u64(self.symbols["uaudio_svc"], SERVICE)
        self.u64(SERVICE, HANDLE)
        self.u64(SERVICE + 0x18, LOG)
        fn = "cleanup_module" if stock else "uaudio_platform_unregister_review"
        self.invoke(fn, *(() if stock else (DRIVER,)))
        assert self.read(self.symbols["uaudio_svc"], 8) == 0
        return result, events, self.events


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    from pathlib import Path
    stock, candidate = ProbeModule(Path(args.stock)), ProbeModule(Path(args.candidate))
    cases = ("ok", "alloc", "qcom,usb-audio-stream-id",
             "qcom,usb-audio-intr-num", "domain", "attach", "register")
    for case in cases:
        expected, actual = stock.probe(case, True), candidate.probe(case, False)
        assert expected == actual, (case, expected, actual)
    service_cases = cases + ("svc_alloc", "handle_alloc", "qmi_init", "server")
    for case in service_cases:
        expected, actual = stock.service_probe(case, True), candidate.service_probe(case, False)
        assert expected == actual, (case, expected, actual)
    lifecycle_cases = ("ok", "register")
    for case in lifecycle_cases:
        expected, actual = stock.lifecycle(case, True), candidate.lifecycle(case, False)
        assert expected == actual, (case, expected, actual)
    candidate.events = []
    candidate.stock_mode = False
    candidate.u64(candidate.symbols["uaudio_svc"], 0)
    candidate.invoke("uaudio_platform_unregister_review", DRIVER)
    assert candidate.events == [("platform_driver_unregister",)]
    print(json.dumps({"cases": len(cases) + len(service_cases) + len(lifecycle_cases),
                      "matched": len(cases) + len(service_cases) + len(lifecycle_cases),
                      "candidate_only_null_service_cleanup": 1,
                      "stock_sha256": hashlib.sha256(Path(args.stock).read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(Path(args.candidate).read_bytes()).hexdigest(),
                      "scope": "QMI service initialization, device probe and platform lifecycle with mocked services",
                      "hardware": False}, indent=2))


if __name__ == "__main__":
    main()
