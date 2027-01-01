#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check device-config IPC source CRCs used by the PCIe diagnostic build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from collect_qcom_logging_ownership import load_ownership_evidence, SYMBOLS
from compare_module_runtime import compare_contents, inspect

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-sm8850-vendor-providers/sources.json"
NEEDED = {
    "kernel/trace/ipc_logging.c", "kernel/trace/ipc_logging_debug.c",
    "kernel/trace/ipc_logging_private.h", "include/linux/ipc_logging.h",
    "include/soc/qcom/minidump.h",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verify-sources", action="store_true")
    p.add_argument("--first", type=Path)
    p.add_argument("--second", type=Path)
    p.add_argument("--pci", type=Path)
    p.add_argument("--logging", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    sources = [s for s in json.loads(MANIFEST.read_text()) if s["kernel_path"] in NEEDED]
    if {s["kernel_path"] for s in sources} != NEEDED or len(sources) != len(NEEDED):
        raise SystemExit("Incomplete source manifest")
    for source in sources:
        if sha(ROOT / source["local_path"]) != source["sha256"]:
            raise SystemExit("Source hash mismatch: " + source["local_path"])
    if a.verify_sources:
        return
    if not all((a.first, a.second, a.pci, a.logging, a.output)):
        p.error("Provide both builds, stock modules and output")
    ownership_path = ROOT / "validation/pci-ipc-live-ownership-20270101.json"
    ownership = load_ownership_evidence(ownership_path)
    expected_pci = json.loads((ROOT / "validation/pci-msm-device-config-linked-20270101.json").read_text())
    if sha(a.pci) != expected_pci["stock_sha256"]:
        raise SystemExit("Unexpected stock PCIe module")
    logging_report = json.loads((ROOT / "validation/qcom-ipc-logging-strict-upgrade-candidate.json").read_text())
    if sha(a.logging) != logging_report["stock_sha256"]:
        raise SystemExit("Unexpected stock logging module")
    pci_imports = versions(a.pci, "--show-modversions")
    stock_exports = versions(a.logging, "--show-exports")
    builds = []
    for directory in (a.first, a.second):
        generator = directory / "kernel-out/scripts/gendwarfksyms/gendwarfksyms"
        generated = {}
        objects = {}
        for name in ("ipc_logging", "ipc_logging_debug"):
            obj = directory / ("module/kernel/trace/" + name + ".o")
            nm = subprocess.check_output(["nm", "--defined-only", str(obj)], text=True)
            exports = sorted({line.split()[-1].removeprefix("__export_symbol_")
                              for line in nm.splitlines() if line.split()
                              and line.split()[-1].startswith("__export_symbol_")})
            if not exports:
                raise SystemExit("No exports in " + str(obj))
            proc = subprocess.run([str(generator), "-s", str(obj)],
                                  input="\n".join(exports) + "\n", text=True,
                                  capture_output=True, check=True)
            for line in proc.stdout.splitlines():
                tag, symbol, crc = line.split()
                if tag != "#SYMVER" or symbol not in exports or symbol in generated:
                    raise SystemExit("Unexpected generated version: " + line)
                generated[symbol] = f"0x{int(crc, 16):08x}"
            objects[name] = sha(obj)
        if generated != stock_exports:
            raise SystemExit("Source-generated logging export versions differ from stock")
        if any(generated[s] != pci_imports.get(s) for s in SYMBOLS):
            raise SystemExit("PCIe import CRC differs from source-generated logging export")
        builds.append({"objects_sha256": objects, "exports": generated})
    runtime = {}
    for name in ("ipc_logging", "ipc_logging_debug"):
        first, second = (directory / ("module/kernel/trace/" + name + ".o")
                         for directory in (a.first, a.second))
        contents = compare_contents(first, second)
        runtime[name] = {"sections": contents, "relocations_match": inspect(first) == inspect(second)}
        if not all(contents.values()) or not runtime[name]["relocations_match"]:
            raise SystemExit("Repeated runtime sections or relocations differ: " + name)
    if builds[0]["exports"] != builds[1]["exports"]:
        raise SystemExit("Repeated export generation differs")
    report = {
        "scope": "Device-config source-generated CRCs and read-only observed logging ownership. "
                 "No module installed or hardware tested.",
        "stock_pci_sha256": sha(a.pci), "stock_logging_sha256": sha(a.logging),
        "live_ownership_sha256": sha(ownership_path),
        "sources_manifest_sha256": sha(MANIFEST),
        "config_sha256": sha(a.first / "kernel-out/.config"),
        "second_config_sha256": sha(a.second / "kernel-out/.config"),
        "builds": builds, "runtime_repeat": runtime, "observed_ownership": ownership["symbols"],
        "pci_logging_imports": {s: pci_imports[s] for s in SYMBOLS},
        "matching_logging_exports": len(stock_exports),
        "object_bytes_identical": builds[0]["objects_sha256"] == builds[1]["objects_sha256"],
        "hardware_tested": False,
    }
    if report["config_sha256"] != report["second_config_sha256"]:
        raise SystemExit("Configuration differs between builds")
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(SYMBOLS)} PCIe logging imports and {len(stock_exports)} logging exports")


if __name__ == "__main__":
    main()
