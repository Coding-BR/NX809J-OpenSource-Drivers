#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Generate QRTR Gunyah link symbols from built kernel objects and module exports."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from elftools.elf.elffile import ELFFile


def versions(path, flag):
    result = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in result.splitlines())}


def kernel_exports(obj):
    cmd = obj.with_name("." + obj.name + ".cmd")
    crcs = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-fA-F]+)$", cmd.read_text(), re.M))
    with obj.open("rb") as stream:
        elf = ELFFile(stream)
        section = elf.get_section_by_name(".export_symbol")
        if not section:
            raise ValueError("Missing export section: " + str(obj))
        data = section.data()
        result = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if not sym.name.startswith("__export_symbol_"):
                continue
            if sym["st_shndx"] != elf.get_section_index(".export_symbol"):
                raise ValueError("Export marker in unexpected section: " + sym.name)
            name = sym.name.removeprefix("__export_symbol_")
            pos = sym["st_value"]
            license_end = data.index(b"\0", pos)
            license_name = data[pos:license_end].decode()
            ns_end = data.index(b"\0", license_end + 1)
            namespace = data[license_end + 1:ns_end].decode()
            if license_name not in ("", "GPL"):
                raise ValueError("Unknown export license: " + license_name)
            result[name] = (crcs[name].lower(), "EXPORT_SYMBOL" + ("_GPL" if license_name else ""), namespace)
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "manifest", "stock", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--provider", action="append", default=[], metavar="NAME=KO=REPORT")
    a = p.parse_args()
    wanted = versions(a.stock, "--show-modversions")
    dependencies = subprocess.check_output(["modinfo", "-F", "depends", str(a.stock)], text=True).strip().split(",")
    records = {}
    for source, row in json.loads(a.manifest.read_text()).items():
        path = a.kernel_source / source
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + source)
        for included, item in row.get("included_sources", {}).items():
            if hashlib.sha256((a.kernel_source / included).read_bytes()).hexdigest() != item["sha256"]:
                raise SystemExit("Included kernel source hash mismatch: " + included)
        exports = kernel_exports(a.kernel_out / Path(source).with_suffix(".o"))
        for name in row["symbols"]:
            if name in records or name not in wanted:
                raise SystemExit("Duplicate or unexpected kernel symbol: " + name)
            crc, kind, namespace = exports[name]
            if crc != wanted[name]:
                raise SystemExit("Kernel CRC mismatch: " + name)
            records[name] = dict(crc=crc, owner="vmlinux", kind=kind, namespace=namespace, source=source)
    providers = {}
    for spec in a.provider:
        name, path, report = spec.split("=", 2)
        path, report = Path(path), Path(report)
        evidence = json.loads(report.read_text())
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if evidence["candidate_sha256"] != digest:
            raise SystemExit("Unverified provider build: " + name)
        if name == "qcom_glink":
            proof = evidence.get("verified_exports", {}).get("qcom_glink_is_wakeup", {})
            if evidence.get("state") != "offline_scoped_review" or not proof.get("function_sha256"):
                raise SystemExit("Missing scoped GLINK export proof")
        elif not evidence["normalized_runtime_match"]:
            raise SystemExit("Unverified provider build: " + name)
        elif name == "mhi":
            if (evidence.get("state") != "offline_source_linked_match" or
                    evidence.get("matching_function_bytes") != 215 or
                    evidence.get("source_provider_counts") !=
                    {"vmlinux": 129, "pci-msm-drv": 2, "qcom_ipc_logging": 3}):
                raise SystemExit("Incomplete MHI source-linked proof")
        elif name == "qrtr":
            if evidence.get("state") != "stock_trace_diagnostic_unsafe_to_unload":
                raise SystemExit("Unexpected QRTR diagnostic state")
        elif (evidence.get("matching_function_bytes") != evidence.get("function_count")
              or not evidence.get("function_count")
              or not set(evidence.get("provider_counts", {})) <= {
                  "source_built_kernel", "source_built_module_export"}):
            raise SystemExit("Incomplete source comparison: " + name)
        if name in providers:
            raise SystemExit("Duplicate provider: " + name)
        providers[name] = digest
        for symbol, crc in versions(path, "--show-exports").items():
            if symbol not in wanted:
                continue
            if symbol in records or crc != wanted[symbol]:
                raise SystemExit("Module CRC mismatch or duplicate: " + symbol)
            if name == "qcom_glink":
                proof = evidence["verified_exports"].get(symbol, {})
                if proof.get("crc") != crc or not proof.get("function_sha256"):
                    raise SystemExit("Unverified scoped GLINK export: " + symbol)
            # The ELF module export namespace and license are read from Module.symvers
            # emitted by Kbuild next to the linked provider.
            symvers = path.with_name("Module.symvers")
            rows = [line.split("\t") for line in symvers.read_text().splitlines()]
            entry = [r for r in rows if len(r) >= 4 and r[1] == symbol]
            if len(entry) != 1 or entry[0][0].lower() != crc:
                raise SystemExit("Missing provider export metadata: " + symbol)
            fields = entry[0]
            records[symbol] = dict(crc=crc, owner=name, kind=fields[3],
                                   namespace=fields[4] if len(fields) > 4 else "", source="module")
    if set(providers) != set(dependencies):
        raise SystemExit("Provider set does not match the stock dependency list")
    if set(records) != set(wanted):
        raise SystemExit("Unresolved source symbols: " + ", ".join(sorted(set(wanted) - set(records))))
    with a.output.open("x") as stream:
        for name, row in sorted(records.items()):
            stream.write("\t".join((row["crc"], name, row["owner"], row["kind"], row["namespace"])) + "\n")
    with a.report.open("x") as stream:
        json.dump(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                       providers=providers, symbols=records), stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
