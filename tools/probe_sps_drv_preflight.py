#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check live SPS identity and provider CRCs without changing the device."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from elftools.elf.elffile import ELFFile


def note(path):
    with path.open("rb") as stream:
        section = ELFFile(stream).get_section_by_name(".note.gnu.build-id")
        if section is None:
            raise ValueError("Missing GNU build ID")
        return section.data()


def versions(path, option):
    result = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in result.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("adb", "stock-dir", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    def read(*cmd):
        return subprocess.check_output([str(args.adb), "exec-out", *cmd])

    def value(*cmd):
        return read(*cmd).decode().strip()

    model = value("getprop", "ro.product.model")
    slot = value("getprop", "ro.boot.slot_suffix")
    if (model, slot, value("getprop", "sys.boot_completed")) != ("NX809J", "_a", "1"):
        raise SystemExit("Expected a booted NX809J on slot A")
    stock = args.stock_dir / "sps_drv.ko"
    ipc = args.stock_dir / "qcom_ipc_logging.ko"
    with tempfile.TemporaryDirectory(prefix="nx809j-sps-") as tmp:
        root = Path(tmp)
        live_sps = root / "sps_drv.ko"
        live_sps.write_bytes(read("cat", "/vendor_dlkm/lib/modules/sps_drv.ko"))
        consumer = root / "qce50_dlkm.ko"
        consumer.write_bytes(read("cat", "/vendor_dlkm/lib/modules/qce50_dlkm.ko"))
        if live_sps.read_bytes() != stock.read_bytes():
            raise SystemExit("Installed SPS differs from pinned stock")
        modules = {}
        for name, path in (("sps_drv", stock), ("qcom_ipc_logging", ipc),
                           ("qce50_dlkm", consumer)):
            live_note = read("cat", f"/sys/module/{name}/notes/.note.gnu.build-id")
            if live_note != note(path) or value("cat", f"/sys/module/{name}/initstate") != "live":
                raise SystemExit("Live identity mismatch: " + name)
            modules[name] = {"build_id": live_note[16:].hex(),
                             "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        imported = versions(args.candidate, "--show-modversions")
        stock_versions = versions(stock, "--show-modversions")
        if imported != stock_versions:
            raise SystemExit("Candidate import CRCs differ from stock")
        exports = versions(args.candidate, "--show-exports")
        ipc_exports = versions(ipc, "--show-exports")
        ipc_names = ("ipc_log_context_create", "ipc_log_context_destroy", "ipc_log_string")
        if not all(imported.get(n) == ipc_exports.get(n) and n in imported for n in ipc_names):
            raise SystemExit("IPC provider CRC mismatch")
        consumer_imports = versions(consumer, "--show-modversions")
        used = {n: crc for n, crc in consumer_imports.items() if n in exports}
        if not used or any(exports[n] != crc for n, crc in used.items()):
            raise SystemExit("SPS consumer CRC mismatch")
        holders = value("ls", "/sys/module/sps_drv/holders").splitlines()
        if holders != ["qce50_dlkm"]:
            raise SystemExit("Unexpected SPS holders")
        report = {"collected_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                  "scope": "Read-only identity and symbol-version checks. No hardware test or installation.",
                  "model": model, "slot": slot, "boot_completed": True,
                  "kernel": value("uname", "-r"), "modules": modules, "holders": holders,
                  "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                  "candidate_imports_match_stock": len(imported),
                  "ipc_provider_crc_matches": len(ipc_names),
                  "consumer_sps_crc_matches": len(used)}
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
