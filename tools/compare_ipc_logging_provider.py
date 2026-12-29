#!/usr/bin/env python3
"""Compare both compiled IPC logging objects with the original vendor_boot module."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-out", type=Path, required=True)
    p.add_argument("--kernel-out", type=Path, required=True)
    p.add_argument("--vendor-boot", type=Path, required=True)
    p.add_argument("--boot-manifest", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads(a.boot_manifest.read_text())
    if manifest["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entry = next(e for e in manifest["entries"] if Path(e["path"]).name == "qcom_ipc_logging.ko")
    stock = a.vendor_boot / "qcom_ipc_logging.ko"
    digest = hashlib.sha256(stock.read_bytes()).hexdigest()
    if digest != entry["sha256"]:
        raise SystemExit("Stock IPC logging hash mismatch")
    expected = read_versions(stock, "--show-exports")
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    actual = {}
    for source in ("kernel/trace/ipc_logging", "kernel/trace/ipc_logging_debug"):
        obj = a.source_out / (source + ".o")
        nm = subprocess.check_output(["nm", "--defined-only", str(obj)], text=True)
        exports = sorted({line.split()[-1].removeprefix("__export_symbol_")
                          for line in nm.splitlines() if line.split() and
                          line.split()[-1].startswith("__export_symbol_")})
        proc = subprocess.run([str(generator), "-s", str(obj)],
                              input="\n".join(exports) + "\n", text=True,
                              capture_output=True, check=True)
        for line in proc.stdout.splitlines():
            tag, symbol, crc = line.split()
            if tag != "#SYMVER" or symbol not in exports or symbol in actual:
                raise SystemExit("Unexpected generated version: " + line)
            actual[symbol] = {"crc": f"0x{int(crc, 16):08x}", "source": source + ".c"}
    if set(actual) != set(expected):
        raise SystemExit("Export name sets differ")
    for symbol, crc in expected.items():
        if actual[symbol]["crc"] != crc:
            raise SystemExit("Export CRC mismatch: " + symbol)
    report = {"scope": "Static export CRC comparison of two source objects with stock IPC logging",
              "stock_sha256": digest, "matching_exports": len(actual), "exports": actual,
              "configuration": {"IPC_LOGGING": 1, "QCOM_MINIDUMP": 1,
                                "IPC_LOG_MINIDUMP_BUFFERS": 16}}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(actual)} IPC logging exports")


if __name__ == "__main__":
    main()
