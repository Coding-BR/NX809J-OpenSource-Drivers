#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit PMIC GLINK's source-generated type closure against saved kernel BTF."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_versions(text):
    return dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", text, re.M))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("module-build", "device-btf", "gendwarfksyms", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    build, device, gen, stock, out = (x.resolve() for x in
        (a.module_build, a.device_btf, a.gendwarfksyms, a.stock, a.output))
    report = json.loads((build / "report.json").read_text())
    config = json.loads((ROOT / "references/nx809j-qti-pmic-glink-ssr-source-review/diagnostic.json").read_text())
    ko = build / "module/qti_pmic_glink.ko"
    obj = build / "module/qti_pmic_glink.o"
    symtypes = build / "module/qti_pmic_glink.symtypes"
    if (sha(stock) != config["stock_sha256"] or report["stock_sha256"] != sha(stock)
            or report["candidate_sha256"] != sha(ko)):
        p.error("Stock or candidate hash differs from the pinned build report")
    out.mkdir()
    candidate_btf = out / "candidate.btf"
    subprocess.run(["pahole", "--btf_encode_detached=" + str(candidate_btf), str(obj)], check=True)
    symbols = ("pmic_glink_register_client", "pmic_glink_unregister_client", "pmic_glink_write")
    versions = {}
    for mode, flags in (("stable", ["-s"]), ("unrestricted", [])):
        result = subprocess.run([str(gen), *flags, str(obj)], input="\n".join(symbols) + "\n",
                                text=True, capture_output=True, check=True)
        versions[mode] = parse_versions(result.stdout)
        if set(versions[mode]) != set(symbols):
            raise ValueError("Incomplete generated CRC list")
    stock_text = subprocess.check_output(["modprobe", "--show-exports", str(stock)], text=True)
    stock_versions = {name: crc for crc, name in (line.split() for line in stock_text.splitlines())}
    if versions["stable"] != {n: report["generated_exports"][n] for n in symbols}:
        raise ValueError("Stable CRCs differ from the source-build report")
    closure_path = out / "closure.json"
    subprocess.run([sys.executable, str(ROOT / "tools/compare_btf_symbol_closure.py"),
                    "--symbol", symbols[0], "--symtypes", str(symtypes),
                    "--candidate-btf", str(candidate_btf), "--device-btf", str(device),
                    "--output", str(closure_path)], check=True)
    closure = json.loads(closure_path.read_text())
    result = {
        "stock_exports": stock_versions, "generated_exports": versions,
        "reachable_references": closure["reachable_references"],
        "btf_matching_types": len(closure["matching"]),
        "btf_different_types": [{"type": x["type"], "layout_equal": x["layout_equal"],
                                 "reference_visibility_only": x["reference_visibility_only"]}
                                for x in closure["different"]],
        "device_unobserved": closure["device_unobserved"],
        "candidate_unobserved": closure["candidate_unobserved"],
        "ambiguous": closure["ambiguous"],
        "sha256": {"stock": sha(stock), "candidate_ko": sha(ko), "candidate_object": sha(obj),
                   "symtypes": sha(symtypes), "device_btf": sha(device),
                   "candidate_btf": sha(candidate_btf), "gendwarfksyms": sha(gen)},
        "scope": "BTF layout and visibility comparison. BTF does not establish DWARF CRC equivalence or runtime behavior.",
    }
    (out / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
