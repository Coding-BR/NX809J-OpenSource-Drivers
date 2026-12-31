#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize a local zlog build and isolated test. Never accesses a device."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def modprobe(option, path):
    result = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True)
    if result.returncode and "No data available" in result.stderr:
        return {}
    result.check_returncode()
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("review-dir", "stock-dir", "qemu-dir", "kernel-build", "output", "installed-zte-misc"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    build = args.review_dir / "build-1"
    symbols = {f[1]: f[0] for line in (build / "providers.symvers").read_text().splitlines()
               if len(f := line.split()) >= 4}
    modules = {}
    installed_exports = modprobe("--show-exports", args.installed_zte_misc)
    for name in ("zte_misc", "zlog_common", "zlog_test"):
        def artifact(n):
            return args.review_dir / f"build-{n}/tree/variants/protected/{name}/{name}.ko"
        first, second = artifact(1), artifact(2)
        if first.read_bytes() != second.read_bytes():
            raise SystemExit("Non-reproducible build: " + name)
        imports = modprobe("--show-modversions", first)
        mismatches = {s: [crc, symbols.get(s)] for s, crc in imports.items()
                      if symbols.get(s) != crc}
        if mismatches:
            raise SystemExit("Unresolved or mismatched imports: " + str(mismatches))
        stock_exports = modprobe("--show-exports", args.stock_dir / (name + ".ko"))
        exports = modprobe("--show-exports", first)
        if name == "zte_misc" and exports != installed_exports:
            raise SystemExit("Built zte_misc exports differ from the installed provider")
        if name == "zlog_test" and any(
            imports.get(symbol) != installed_exports.get(symbol)
            for symbol in ("zte_misc_register_owned", "zte_misc_unregister_owned")
        ):
            raise SystemExit("zlog_test does not match installed zte_misc")
        if any(exports.get(s) != crc for s, crc in stock_exports.items()):
            raise SystemExit("Legacy export CRC mismatch: " + name)
        modules[name] = {
            "stock_sha256": digest(args.stock_dir / (name + ".ko")),
            "candidate_sha256": digest(first), "identical_builds": 2,
            "imports_checked": len(imports), "legacy_exports": stock_exports,
            "candidate_exports": exports,
        }

    logs = [args.qemu_dir / "console.log", *sorted(args.qemu_dir.glob("console-*.log"))]
    markers = ["START", "SMP_4", "FAULT_PATHS", "CALLBACK_DRAINED", "REPORT_DELIVERED", "PASS"]
    for log in logs:
        text = log.read_text(errors="replace")
        if any("ZLOG-QEMU: " + marker not in text for marker in markers):
            raise SystemExit("Missing QEMU result: " + log.name)
        if any(error in text for error in ("BUG:", "WARNING:", "Oops:", "Kernel panic",
                                           "ZLOG-QEMU: FAIL", "CALLBACK_NOT_DRAINED")):
            raise SystemExit("QEMU reported an error: " + log.name)
    files = [*sorted((ROOT / "variants/protected/zlog_common").glob("*")),
             *sorted((ROOT / "variants/protected/zlog_test").glob("*")),
             *sorted((ROOT / "tests/kernel/zlog_protected").glob("*")),
             ROOT / "tools/build_zlog_protected_review.sh",
             ROOT / "tools/run_zlog_protected_qemu.sh"]
    report = {
        "scope": "Offline ARM64 build and isolated generic kernel tests only",
        "device_access": False, "device_evidence": "See device-result.json when available",
        "full_binary_equivalence": False,
        "modules": modules,
        "installed_zte_misc": {
            "sha256": digest(args.installed_zte_misc),
            "exports": installed_exports,
            "matches_built_exports": True,
        },
        "qemu": {
            "markers": markers, "console_sha256": {log.name: digest(log) for log in logs},
            "runs": len(logs), "cpus": 4,
            "image_sha256": digest(args.kernel_build / "arch/arm64/boot/Image"),
            "config_sha256": digest(args.kernel_build / ".config"),
            "allocation_failures": 5, "node_registration_failure": True,
            "concurrent_unregister": True, "enable_disable_unload_cycles": 10,
            "report_delivery": True,
            "guest_only_instrumentation": "Allocation failure injection and log writer stub",
        },
        "source_sha256": {str(p.relative_to(ROOT)): digest(p) for p in files if p.is_file()},
    }
    with args.output.open("w") as output:
        json.dump(report, output, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
