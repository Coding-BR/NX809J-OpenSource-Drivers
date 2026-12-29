#!/usr/bin/env python3
"""Build pinned module sources and verify their generated export CRCs.

Only exports are verified here. A partial provider's implementation remains
partial, and unresolved provider imports are deliberately not used as evidence.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "manifest", "boot-manifest", "stock-dir", "kernel-source",
                 "kernel-out", "output-dir", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    root = a.root.resolve()
    config = json.loads(a.manifest.read_text())
    inventory = json.loads(a.boot_manifest.read_text())
    if inventory["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entries = {Path(e["path"]).name: e for e in inventory["entries"]}
    result = {}
    for name, manifest_path in config.get("module_providers", {}).items():
        if not name.replace("_", "").replace("-", "").isalnum():
            raise SystemExit("Invalid provider name")
        manifest = root / manifest_path
        m = json.loads(manifest.read_text())
        if m["module"] != name:
            raise SystemExit("Provider name mismatch")
        stock = a.stock_dir / (name + ".ko")
        expected_hash = entries[stock.name]["sha256"]
        if hashlib.sha256(stock.read_bytes()).hexdigest() != expected_hash:
            raise SystemExit("Provider stock hash mismatch: " + name)
        dest = (a.output_dir / name).resolve()
        dest.mkdir(parents=True)
        for e in m["sources"]:
            source = root / e["local_path"]
            if hashlib.sha256(source.read_bytes()).hexdigest() != e["sha256"]:
                raise SystemExit("Provider source hash mismatch: " + str(source))
            target = dest / e.get("kernel_path", e.get("path"))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        paths = {e.get("kernel_path", e.get("path")) for e in m["sources"]}
        for replacement in m.get("source_replacements", []):
            path = replacement["kernel_path"]
            if path not in paths:
                raise SystemExit("Unknown provider replacement: " + path)
            target = dest / path
            data = target.read_bytes()
            before, after = replacement["before"].encode(), replacement["after"].encode()
            if data.count(before) != 1:
                raise SystemExit("Provider replacement must match once: " + path)
            target.write_bytes(data.replace(before, after))
        shutil.copyfile(root / m["makefile"], dest / "Makefile")
        cmd = ["make", "-C", str(a.kernel_source), "O=" + str(a.kernel_out),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
               "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(dest),
               "KCFLAGS=-fmacro-prefix-map=" + str(dest) + "=../soc-repo",
               "KBUILD_MODPOST_WARN=1", "-j4", "modpost"]
        with (dest / "build.log").open("w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        expected = read_versions(stock, "--show-exports")
        symvers = {}
        for line in (dest / "Module.symvers").read_text().splitlines():
            crc, symbol, _, kind, *namespace = line.split("\t")
            if symbol in symvers:
                raise SystemExit("Duplicate provider export: " + symbol)
            symvers[symbol] = {"compiled_crc": crc, "kind": kind,
                              "namespace": namespace[0] if namespace else ""}
        actual = {k: v["compiled_crc"] for k, v in symvers.items()}
        if not actual or actual != expected:
            raise SystemExit("Provider export CRC mismatch: " + name)
        result[name] = {"manifest": manifest_path, "stock_sha256": expected_hash,
                        "implementation_state": m.get("state", "offline_candidate"),
                        "exports": symvers}
    a.report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
