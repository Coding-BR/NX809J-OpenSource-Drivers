#!/usr/bin/env python3
"""Build pinned module sources and verify their generated export CRCs.

Only exports are verified here. A partial provider's implementation remains
partial, and unresolved provider imports are deliberately not used as evidence.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "manifest", "boot-manifest", "stock-dir", "kernel-source",
                 "kernel-out", "output-dir", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--vendor-dir", type=Path)
    p.add_argument("--vendor-inventory", type=Path)
    a = p.parse_args()
    if bool(a.vendor_dir) != bool(a.vendor_inventory):
        p.error("--vendor-dir and --vendor-inventory must be provided together")
    root = a.root.resolve()
    config = json.loads(a.manifest.read_text())
    inventory = json.loads(a.boot_manifest.read_text())
    if inventory["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entries = {Path(e["path"]).name: e for e in inventory["entries"]}
    vendor_entries = {}
    if a.vendor_inventory:
        with a.vendor_inventory.open(newline="") as stream:
            vendor_entries = {e["file"]: e for e in csv.DictReader(stream)}
    result = {}
    for name, manifest_path in config.get("module_providers", {}).items():
        if not name.replace("_", "").replace("-", "").isalnum():
            raise SystemExit("Invalid provider name")
        manifest = root / manifest_path
        m = json.loads(manifest.read_text())
        if m["module"] != name:
            raise SystemExit("Provider name mismatch")
        stock_name = name + ".ko"
        vendor_manifest = manifest_path.startswith("references/nx809j-vendor-candidates/")
        if vendor_manifest or stock_name not in entries:
            if not a.vendor_dir or stock_name not in vendor_entries:
                raise SystemExit("Missing vendor provider stock: " + name)
            stock = a.vendor_dir / stock_name
            expected_hash = vendor_entries[stock_name]["sha256"]
        else:
            stock = a.stock_dir / stock_name
            expected_hash = entries[stock_name]["sha256"]
        if m.get("stock_sha256", expected_hash) != expected_hash:
            raise SystemExit("Provider manifest stock hash mismatch: " + name)
        if hashlib.sha256(stock.read_bytes()).hexdigest() != expected_hash:
            raise SystemExit("Provider stock hash mismatch: " + name)
        dest = (a.output_dir / name).resolve()
        dest.mkdir(parents=True)
        for e in m.get("donor_sources", []):
            source = root / e["local_path"]
            if hashlib.sha256(source.read_bytes()).hexdigest() != e["sha256"]:
                raise SystemExit("Provider donor source hash mismatch: " + str(source))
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
               "KBUILD_MODPOST_WARN=1", "-j4",
               "modules" if m.get("layout_comparison") else "modpost"]
        if m.get("layout_comparison"):
            # This link is used for static layout comparison only. The provider's
            # imports are verified independently by its boot-candidate build.
            diagnostic = dest / "diagnostic-imports.symvers"
            diagnostic.write_text("".join(
                f"{crc}\t{symbol}\tvmlinux\tEXPORT_SYMBOL\t\n"
                for symbol, crc in read_versions(stock, "--show-modversions").items()))
            cmd.insert(-1, "KBUILD_EXTRA_SYMBOLS=" + str(diagnostic))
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
        subset = m.get("verified_export_subset")
        if subset is not None:
            if m.get("state") != "partial_diagnostic" or not subset or len(set(subset)) != len(subset):
                raise SystemExit("Invalid partial export declaration: " + name)
            if any(k not in expected or actual.get(k) != expected[k] for k in subset):
                raise SystemExit("Partial provider export CRC mismatch: " + name)
            symvers = {k: symvers[k] for k in subset}
        elif not actual or actual != expected:
            raise SystemExit("Provider export CRC mismatch: " + name)
        function_exports = m.get("verified_function_exports", [])
        support_functions = m.get("verified_support_functions", [])
        object_exports = m.get("verified_object_exports", [])
        function_hashes = {}
        object_proofs = {}
        kernel_proofs = {}
        module_proofs = {}
        for item in m.get("verified_module_targets", []):
            symbol, provider = item["symbol"], item["provider"]
            previous = result.get(provider, {})
            exported = previous.get("exports", {}).get(symbol, {})
            digest = previous.get("verified_function_sha256", {}).get(symbol)
            stock_imports = read_versions(stock, "--show-modversions")
            if (not digest or not exported or symbol not in stock_imports
                    or int(exported["compiled_crc"], 16) != int(stock_imports[symbol], 16)):
                raise SystemExit("Unverified or out-of-order module target: " + symbol)
            module_proofs[symbol] = {"provider": provider, "sha256": digest,
                                     "crc": exported["compiled_crc"]}
        for item in m.get("verified_kernel_targets", []):
            symbol, path = item["symbol"], item["kernel_path"]
            if hashlib.sha256((a.kernel_source / path).read_bytes()).hexdigest() != item["sha256"]:
                raise SystemExit("Provider kernel source hash mismatch: " + path)
            obj = a.kernel_out / Path(path).with_suffix(".o")
            command = obj.with_name("." + obj.name + ".cmd")
            versions = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-fA-F]+)$",
                                       command.read_text(), re.MULTILINE))
            stock_imports = read_versions(stock, "--show-modversions")
            if symbol not in versions or int(versions[symbol], 16) != int(stock_imports.get(symbol, "0"), 16):
                raise SystemExit("Provider kernel target CRC mismatch: " + symbol)
            kernel_proofs[symbol] = {"source": path, "crc": versions[symbol], "sha256": item["sha256"]}
        if function_exports or support_functions or object_exports:
            allowed_exports = set(subset) if subset is not None else set(symvers)
            if (not set(function_exports) <= allowed_exports
                    or not set(object_exports) <= allowed_exports
                    or set(function_exports) & set(object_exports)):
                raise SystemExit("Invalid function export declaration: " + name)
            comparison = subprocess.check_output([
                os.environ.get("TEST_PYTHON", "python3"),
                str(root / "tools/compare_ledtrig_functions.py"),
                "--stock", str(stock), "--candidate", str(dest / (name + ".o"))
            ], text=True)
            functions = json.loads(comparison)
            for symbol in sorted(set(function_exports) | set(support_functions)):
                item = functions.get(symbol, {})
                original, compiled = item.get("stock"), item.get("candidate")
                if not original or not compiled or original["raw_sha256"] != compiled["raw_sha256"] or not item["direct_external_branches_match"]:
                    raise SystemExit("Partial provider function mismatch: " + symbol)
                function_hashes[symbol] = compiled["raw_sha256"]
            if object_exports:
                proof = subprocess.check_output([
                    os.environ.get("TEST_PYTHON", "python3"),
                    str(root / "tools/compare_export_objects.py"),
                    "--stock", str(stock), "--candidate", str(dest / (name + ".o")),
                    "--object", *object_exports, "--verified-functions",
                    *sorted(set(function_hashes) | set(kernel_proofs) | set(module_proofs))
                ], text=True)
                object_proofs = json.loads(proof)
        result[name] = {"manifest": manifest_path, "stock_sha256": expected_hash,
                        "implementation_state": m.get("state", "offline_candidate"),
                        "exports": symvers}
        if function_hashes:
            result[name]["verified_function_sha256"] = function_hashes
        if object_proofs:
            result[name]["verified_object_exports"] = object_proofs
        if kernel_proofs:
            result[name]["verified_kernel_targets"] = kernel_proofs
        if module_proofs:
            result[name]["verified_module_targets"] = module_proofs
        if m.get("layout_comparison"):
            comparison = json.loads(subprocess.check_output([
                os.environ.get("TEST_PYTHON", "python3"),
                str(root / "tools/compare_aarch64_module_layout.py"),
                "--stock", str(stock), "--candidate", str(dest / (name + ".ko"))
            ], text=True))
            if not comparison["layout_match"]:
                raise SystemExit("Provider static layout mismatch: " + name)
            result[name]["layout_normalized_match"] = True
    a.report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
