#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the three QCACLD3 imports from remoteproc and WALT source objects."""
import argparse
import hashlib
import json
from pathlib import Path

from assemble_source_module_symvers import module_exports, versions
from audit_qcacld3_ipa_objects import functions, references
from compare_module_kcfi import inspect as kcfi
from prepare_qrtr_gunyah_source_link import kernel_exports

ROOT = Path(__file__).resolve().parents[1]
SPECS = {
    "rproc_qcom_common": ("rproc/qcom_common.o",
                          ("qcom_register_ssr_notifier", "qcom_unregister_ssr_notifier")),
    "sched-walt": ("walt-source/kernel/sched/walt/walt.o", ("walt_get_cpus_taken",)),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(stock_dir, build):
    qca = stock_dir / "qca_cld3_peach_v2.ko"
    if sha(qca) != "e3c69b594beddb512a73f3e79df21f3f59a8b4037ebab7af013f9b5923c207c2":
        raise ValueError("Unexpected QCACLD3 baseline")
    wanted = versions(qca, "--show-modversions")
    rproc = json.loads((ROOT / "references/nx809j-rproc-qcom-common-source-abi/sources.json").read_text())
    candidate = json.loads((ROOT / "references/nx809j-rproc-qcom-common-ssr-order/sources.json").read_text())
    for row in rproc:
        source = ROOT / row["path"]
        if sha(source) != row["sha256"]:
            raise ValueError("Remoteproc source changed: " + row["path"])
        staged = build / "rproc" / row["target"]
        if row["target"] == "Makefile":
            expected = sha(ROOT / "drivers/rproc_qcom_common/Makefile")
        else:
            expected = candidate["candidate_sha256"] if row["target"] == "qcom_common.c" else row["sha256"]
        if sha(staged) != expected:
            raise ValueError("Staged remoteproc source changed: " + row["target"])
    if sha(ROOT / candidate["candidate_path"]) != candidate["candidate_sha256"]:
        raise ValueError("Remoteproc variant changed")
    manifest = ROOT / "references/nx809j-sched-walt-source-review/source-manifest.json"
    for row in json.loads(manifest.read_text())["files"]:
        if sha(ROOT / row["local_path"]) != row["sha256"] or sha(build / "walt-source" / row["path"]) != row["sha256"]:
            raise ValueError("WALT source changed: " + row["path"])
    providers, symbols = {}, {}
    for owner, (rel, names) in SPECS.items():
        stock, obj = stock_dir / (owner + ".ko"), build / rel
        expected = ("81284f669a26acc0ea1c9e931a5f6761760bf70e11774b21f00e6bc90a139686"
                    if owner == "rproc_qcom_common" else
                    "3303f532b1635e3997406699f65abd4e69e51e0865e1b0884995c0596d4ee81d")
        if sha(stock) != expected:
            raise ValueError("Unexpected provider baseline: " + owner)
        command = obj.with_name("." + obj.name + ".cmd").read_text()
        source = obj.with_suffix(".c").resolve()
        if str(source) not in command:
            raise ValueError("Object was built from another source: " + owner)
        cmd = command.splitlines()[0]
        for flag in ("-DMODULE", "-fsanitize=kcfi", "-fsanitize=array-bounds", "-fsanitize=local-bounds"):
            if flag not in cmd:
                raise ValueError("Missing module build flag: " + flag)
        old, new = functions(stock), functions(obj)
        old_tags, new_tags = kcfi(stock), kcfi(obj)
        old_refs, new_refs = references(stock, set(names)), references(obj, set(names))
        exports = {n: (c, k, ns) for n, c, k, ns in module_exports(stock)}
        built_exports = kernel_exports(obj)
        providers[owner] = dict(stock_sha256=sha(stock), object_sha256=sha(obj), object=rel)
        for name in names:
            if (name not in wanted or built_exports.get(name) != exports.get(name)
                    or built_exports[name][0] != wanted[name] or len(old.get(name, [])) != 1
                    or len(new.get(name, [])) != 1):
                raise ValueError("Provider export mismatch: " + name)
            refs = old_refs[name]
            resolved = not any(dst[0] == "unresolved" for _, _, dst in refs + new_refs[name])
            crc, kind, ns = built_exports[name]
            symbols[name] = dict(owner=owner, crc=crc, kind=kind, namespace=ns,
                                 raw_match=old[name] == new[name],
                                 kcfi_match=bool(old_tags.get(name) and old_tags.get(name) == new_tags.get(name)),
                                 direct_references_match=resolved and refs == new_refs[name],
                                 reference_counts=[len(refs), len(new_refs[name])])
    return dict(state="offline_partial_object_audit", qca_sha256=sha(qca),
                full_module_built=False, hardware_tested=False, providers=providers, symbols=symbols)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock-dir", "build", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = audit(a.stock_dir, a.build)
    if not all(r["raw_match"] and r["kcfi_match"] and r["direct_references_match"]
               for r in result["symbols"].values()):
        raise SystemExit("Scoped provider comparison failed")
    with a.output.open("x") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    print("Verified scoped symbols:", len(result["symbols"]))


if __name__ == "__main__":
    main()
