#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run independent offline ARM64 comparisons with bounded concurrency."""
import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import subprocess
import sys

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "reports"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--resume", action="store_true",
                   help="Reuse passing reports for the same stock and candidate hashes")
    a = p.parse_args()
    root = Path(__file__).resolve().parent
    suites = """resets workers edge gestures charger queues spi-layout spi-power spi-probe
    spi-transfer v1-read v1-write v1-read-message v1-limits tcm-reset ioctls tcm-command cdev-open cdev-release cdev-remove cdev-read-write cdev-create uevent test-cmd fwupgrade-store trx-selftest frame-bounds frame-selftests fw-image-parser fw-update-decision preserve-config delta-show cdev-mutex-layout
    touch-edges touch-events touch-parser touch-callbacks cfi-callbacks active-objects flash-chunks ioctl-app-buffer ioctl-queue ioctl-send ioctl-wait cdev-clear process-reports reports disconnect dev-probe power raw-read raw-write buffer-alloc buffer-lock buffer-unlock
    buffer-unlock-second static-config set-static-config dynamic-config play-game report-rate
    touch-levels display-rotation set-touch-report clear-command bounds partition-names predict-charger config-id config-flow device-id build-id app-info info-queries identify rw-size parse-idinfo terminate pal-memory frame-data trx-bits trx-array lowpwr-gesture startup-work helper-work remove shutdown input-setup ufp-queue connect app-fw connect-queue-failure probe-state tcm-remove tcm-allocate v1-detect sysfs-debug sysfs-reset game-recovery suspend wait-report flash-access panel-register panel-select flash-caller flash-readers flash-area-caller flash-erase flash-update-mtp flash-update-lockdown flash-firmware flash-update-cs flash-check-block flash-write flash-read-boot update-block flash-mtp-config flash-boot-cs-config read-area flash-data-readers""".split()
    suites.extend(("report-special", "report-global-fields", "report-fields", "report-bits", "read-boot-layout", "read-flash", "touch-boundaries", "resume-state", "isr", "lcd-state", "platform-probe", "probe-dt", "probe-resources", "probe-tail", "gesture-settings", "open-settings", "level-wrappers", "level-reads", "setting-writes", "gesture-writes", "game-partition-write", "display-setting", "finger-lock", "shared-gesture", "free-input-flags", "ufp-events", "cover-writes", "cover-reads", "state-reads", "headset-write", "module-info", "self-test-io", "bbat", "protocol-state", "edge-limit-read", "edge-limit-write", "misc-sysfs", "game-init", "zlog-check", "zlog-notify", "zlog-register", "zlog-work", "zlog-debug"))
    suites.extend(("report-counted-loops", "limit-area", "ghost-area", "touch-rotation", "touch-press-state", "touch-release-state", "ghost-check", "ghost-work", "syna-ghost-reset", "typed-getters", "typed-setters", "level-setters", "reflash", "panel-callback", "frame-ioctl", "open-release", "sysfs-info", "sysfs-power", "sysfs-irq", "sysfs-fw-update", "sysfs-dirs", "testing-dirs", "gesture-readers", "typed-level-readers", "state-readers", "state-writes", "number-writes", "suspend-command", "noise", "cached-reads", "fw-buffer", "fw-sysfs", "gpio", "shutdown-frame", "probe-status", "sensitivity-command", "power-wrappers", "ghost-debug-read", "ghost-debug-write", "legacy-ioctl", "modern-irq", "hw-reset-ioctl", "info-buffer", "config-reply", "config-apply", "config-buffer", "queue-wait", "frame-consume", "send-response", "send-buffer", "send-message", "ioctl-packet", "get-frame", "frame-copy"))
    special = {"buffer-lock": ("buffer_lock", ["--operation", "lock"]),
               "buffer-unlock": ("buffer_lock", ["--operation", "unlock"]),
               "buffer-unlock-second": ("buffer_lock", ["--operation", "unlock-second"]),
               "test-cmd": ("test_cmd_store", []),
               "trx-selftest": ("trx_selftest", []),
               "cdev-mutex-layout": ("cdev_mutex_layout", []),
               "delta-show": ("delta_show", []),
               "preserve-config": ("preserve_config", []),
               "fw-image-parser": ("fw_image_parser", []),
               "fw-update-decision": ("fw_update_decision", []),
               "frame-bounds": ("frame_bounds", []),
               "frame-selftests": ("frame_selftests", []),
               "fwupgrade-store": ("fwupgrade_store", []),
               "buffer-alloc-fixed": ("buffer_alloc", ["--fixed"]),
               "cdev-release": ("cdev_open", ["--operation", "release"])}
    for i, suffix in enumerate(("", "-second", "-legacy", "-legacy-zero", "-legacy-one")):
        if i < 2:
            args = ["--stock-index", "3", "--candidate-index", str(i + 1)]
        else:
            symbol = ("syna_tcm_buf_copy", "syna_tcm_buf_copy_0", "syna_tcm_buf_copy_1")[i-2]
            args = ["--stock-index", str(i-2), "--candidate-index", "0",
                    "--candidate-symbol", symbol, "--ignore-return"]
        special["buffer-copy" + suffix] = ("buffer_copy", args)
    names = sorted(set(suites) | special.keys())
    a.reports.mkdir(parents=True, exist_ok=True)
    def run(name):
        stem, extra = special.get(name, (name.replace("-", "_"), []))
        cmd = [sys.executable, str(root / ("test_zte_tpd_" + stem + ".py")),
               "--stock", str(a.stock), "--candidate", str(a.candidate), *extra]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"{name}: {result.stderr}\n{result.stdout[:1000]}")
        (a.reports / ("zte-tpd-" + name + ".json")).write_text(result.stdout)
        return name
    pending = names
    if a.resume:
        def digest(path):
            h = hashlib.sha256()
            with path.open("rb") as f:
                for chunk in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(chunk)
            return h.hexdigest()
        stock_hash, candidate_hash = digest(a.stock), digest(a.candidate)
        pending = []
        for name in names:
            try:
                report = json.loads((a.reports / ("zte-tpd-" + name + ".json")).read_text())
                valid = (report.get("stock_sha256") == stock_hash
                         and report.get("candidate_sha256") == candidate_hash
                         and report.get("device_access") is False
                         and isinstance(report.get("case_count"), int)
                         and report.get("passed") == report["case_count"])
            except (OSError, ValueError, TypeError):
                valid = False
            if valid:
                print("REUSE", name, flush=True)
            else:
                pending.append(name)
    with ThreadPoolExecutor(max_workers=max(1, min(a.jobs, 8))) as pool:
        for future in as_completed([pool.submit(run, n) for n in pending]):
            print("PASS", future.result(), flush=True)
if __name__ == "__main__":
    main()
