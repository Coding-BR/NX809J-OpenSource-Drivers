#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Register pinned local legacy candidates for strict source-provider builds."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def versions(path, flag):
    result = subprocess.run(["modprobe", flag, str(path)], text=True, capture_output=True)
    if result.returncode and "No data available" not in result.stderr:
        raise RuntimeError(result.stderr)
    return {s: c for c, s in (line.split() for line in result.stdout.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--stock-directory", type=Path, required=True)
    parser.add_argument("modules", nargs="+")
    args = parser.parse_args()
    specs = read("references/strict-legacy-build-specs.json")
    kernel = args.kernel_source.resolve()
    stock_dir = args.stock_directory.resolve()
    symbols, providers = defaultdict(list), defaultdict(list)
    fallback = read("references/strict-legacy-kernel-sources.json")
    for path in sorted((ROOT / "references").glob("nx809j-*-source-abi/diagnostic.json")):
        config = json.loads(path.read_text())
        if config.get("require_source_match"):
            providers[config["stock_sha256"]].append(path.parent.name)
    for path in sorted((ROOT / "references").glob("nx809j-*/kernel-providers.json")):
        for item in json.loads(path.read_text()):
            for symbol, crc in item.get("symbols", {}).items():
                symbols[symbol, crc].append((item["kernel_path"], item["sha256"]))
    for name in args.modules:
        spec = specs[name]
        ref = ROOT / "references" / ("nx809j-" + name.replace("_", "-") + "-source-abi")
        if ref.exists():
            raise SystemExit("Reference already exists: " + str(ref))
        stock = stock_dir / (name + ".ko")
        imports = versions(stock, "--show-modversions")
        deps = list(filter(None, subprocess.check_output(
            ["modinfo", "-F", "depends", str(stock)], text=True).strip().split(",")))
        owners, references = {}, {}
        for dep in deps:
            dep_stock = stock_dir / (dep + ".ko")
            choices = providers.get(sha(dep_stock), [])
            if len(choices) != 1:
                raise SystemExit("Ambiguous or missing strict provider: " + dep)
            references[dep] = choices[0]
            for symbol, crc in versions(dep_stock, "--show-exports").items():
                if symbol in imports and imports[symbol] == crc:
                    if symbol in owners:
                        raise SystemExit("Duplicate provider: " + symbol)
                    owners[symbol] = dep
        groups = defaultdict(dict)
        for symbol, crc in imports.items():
            if symbol in owners:
                continue
            matches = sorted(set(symbols.get((symbol, crc), [])))
            if not matches and symbol in fallback:
                item = fallback[symbol]
                matches = [(item["kernel_path"], item["sha256"])]
            if not matches:
                raise SystemExit("Missing pinned kernel source for " + symbol)
            path, digest = matches[0]
            if sha(kernel / path) != digest:
                raise SystemExit("Kernel hash mismatch: " + path)
            groups[path, digest][symbol] = crc
        source_dir = ROOT / spec["directory"]
        sources = [{"path": str(p.relative_to(ROOT)), "target": str(p.relative_to(source_dir)), "sha256": sha(p)}
                   for p in sorted(source_dir.rglob("*"))
                   if p.is_file() and "tests" not in p.relative_to(source_dir).parts]
        manifest = read(spec["source_manifest"])
        by_path = {x["path"]: x for x in manifest}
        evidence = []
        for item in sources:
            origin = by_path.get(item["path"], {})
            if not origin and item["target"] != "Makefile":
                raise SystemExit("Missing source provenance: " + item["path"])
            if origin and origin.get("local_sha256", origin.get("sha256")) != item["sha256"]:
                raise SystemExit("Source hash mismatch: " + item["path"])
            evidence.append({**item, "source_url": origin.get("source_url"),
                             "revision": origin.get("revision"),
                             "source_sha256": origin.get("source_sha256", origin.get("sha256")),
                             "basis": origin.get("basis"),
                             "license": origin.get("license"),
                             "generated_kbuild": item["target"] == "Makefile"})
        functions, data = [], []
        with stock.open("rb") as stream:
            table = ELFFile(stream).get_section_by_name(".symtab")
            for symbol in versions(stock, "--show-exports"):
                found = table.get_symbol_by_name(symbol)
                if not found or len(found) != 1:
                    raise SystemExit("Ambiguous export: " + symbol)
                (data if found[0]["st_info"]["type"] == "STT_OBJECT" else functions).append(symbol)
        config = {"stock_sha256": sha(stock), "macro_prefix": spec["macro_prefix"],
                  "config_defines": spec.get("defines", []), "kernel_include_dirs": spec.get("kernel_includes", []),
                  "module_include_dirs": spec.get("module_include_dirs", ["."] + (["include"] if (source_dir / "include").is_dir() else [])),
                  "extra_imports": [], "kcfi_symbols": sorted(functions), "data_exports": sorted(data),
                  "report_exports": True, "verify_dependencies": True, "require_source_match": True,
                  "required_clang_build": "12833971", "provider_symbols": owners,
                  "source_providers": [{"module": dep, "reference": references[dep]} for dep in sorted(deps)],
                  "scope": "Pinned legacy source with source-generated kernel and module CRCs. Offline only."}
        if spec.get("module_prefix_maps"):
            config["module_prefix_maps"] = spec["module_prefix_maps"]
        if spec.get("anonymous_rodata_map"):
            config["anonymous_rodata_map"] = spec["anonymous_rodata_map"]
        if spec.get("symbol_map"):
            config["symbol_map"] = spec["symbol_map"]
        if spec.get("module_forced_includes"):
            config["module_forced_includes"] = spec["module_forced_includes"]
        if spec.get("source_replacements"):
            config["source_replacements"] = spec["source_replacements"]
        ref.mkdir()
        write(ref / "diagnostic.json", config)
        write(ref / "sources.json", sources)
        write(ref / "kernel-providers.json", [
            {"kernel_path": path, "sha256": digest, "build_target": str(Path(path).with_suffix(".o")), "symbols": values}
            for (path, digest), values in sorted(groups.items())])
        write(ref / "evidence.json", {"source_manifest": spec["source_manifest"], "sources": evidence,
                                     "stock_module": stock.name, "stock_sha256": sha(stock)})
        print(name, len(sources), len(imports), len(functions), len(data))


if __name__ == "__main__":
    main()
