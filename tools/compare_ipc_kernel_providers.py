#!/usr/bin/env python3
"""Compare source-built generic kernel CRCs with the original IPC logging imports."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import ROOT, read_versions

PROVIDERS = {
    "arch/arm64/lib/memcpy.S": ("memcpy",),
    "arch/arm64/lib/strcmp.S": ("strcmp",),
    "arch/arm64/lib/strnlen.S": ("strnlen",),
    "arch/arm64/mm/init.c": ("memstart_addr",),
    "arch/arm64/mm/mmu.c": ("kimage_voffset",),
    "arch/arm64/kernel/alternative.c": ("alt_cb_patch_nops",),
    "lib/refcount.c": ("refcount_warn_saturate",),
    "fs/debugfs/file.c": ("debugfs_file_get", "debugfs_file_put"),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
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
    imports = read_versions(stock, "--show-modversions")
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    symbols = {}
    for source, requested in PROVIDERS.items():
        path = Path(source)
        suffix = ".gendwarfksyms.o" if path.suffix == ".S" else ".o"
        obj = a.kernel_out / path.with_suffix(suffix)
        proc = subprocess.run([str(generator), "-s", str(obj)],
                              input="\n".join(requested) + "\n", text=True,
                              capture_output=True, check=True)
        found = {}
        for line in proc.stdout.splitlines():
            tag, symbol, crc = line.split()
            if tag != "#SYMVER" or symbol not in requested:
                raise SystemExit("Unexpected generated version: " + line)
            found[symbol] = f"0x{int(crc, 16):08x}"
        if set(found) != set(requested):
            raise SystemExit("Missing generated version: " + source)
        for symbol, crc in found.items():
            if imports.get(symbol) != crc:
                raise SystemExit("Stock CRC mismatch: " + symbol)
            symbols[symbol] = {"compiled_crc": crc, "source": source,
                               "kind": "source_built_kernel"}
    report = {"scope": "Generic source-built CRCs compared with stock IPC logging imports",
              "stock_sha256": digest, "symbols": symbols}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(symbols)} generic kernel CRCs")


if __name__ == "__main__":
    main()
