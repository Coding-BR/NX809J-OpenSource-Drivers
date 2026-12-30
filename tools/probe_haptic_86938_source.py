#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build an experimental AW8693X source object and compare it with NX809J offline."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "references/nx809j-haptic-86938-source-probe"
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def undefined(path):
    result = subprocess.check_output(["nm", "-u", str(path)], text=True)
    return {line.split()[-1] for line in result.splitlines()} - {"__this_module"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if sha(args.stock) != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    entries = json.loads((REFERENCE / "sources.json").read_text())
    for entry in entries:
        if sha(REFERENCE / entry["path"]) != entry["local_sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])
    out = args.output.resolve()
    out.mkdir()
    module = out / "module"
    module.mkdir()
    for entry in entries:
        shutil.copyfile(REFERENCE / entry["path"], module / Path(entry["path"]).name)
    source = module / "haptic_hv.c"
    text = source.read_text()
    changes = (
        ("#include <linux/module.h>\n",
         "#include <linux/module.h>\n#include <linux/pinctrl/consumer.h>\n"),
        ("static int aw_i2c_probe(struct i2c_client *i2c, const struct i2c_device_id *id)",
         "static int aw_i2c_probe(struct i2c_client *i2c)"),
    )
    for old, new in changes:
        if text.count(old) != 1:
            raise SystemExit("Source adaptation did not match exactly once")
        text = text.replace(old, new)
    source.write_text(text)
    (module / "Makefile").write_text(
        "obj-m += haptic_86938.o\nhaptic_86938-y := haptic_hv.o aw8693x.o\n"
        "ccflags-y += -DCONFIG_AW8693X_DRIVER_ENABLE=1\n")
    kernel_out = out / "kernel-out"
    shutil.copytree(args.kernel_out, kernel_out, symlinks=True)
    command = ["make", "-C", str(args.kernel_source.resolve()), "O=" + str(kernel_out),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
               "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(module), "haptic_86938.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "haptic_86938.o"
    with (out / "functions.json").open("w") as stream:
        subprocess.run([str(args.test_python), str(ROOT / "tools/compare_ledtrig_functions.py"),
                        "--stock", str(args.stock.resolve()), "--candidate", str(candidate)],
                       stdout=stream, check=True)
    functions = json.loads((out / "functions.json").read_text())
    def matches(field):
        return sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                        and v["stock"][field] == v["candidate"][field])
                   for v in functions.values())
    old, new = undefined(args.stock), undefined(candidate)
    report = {
        "state": "source_probe_only", "device_test": False, "module_built": False,
        "stock_sha256": sha(args.stock), "candidate_object_sha256": sha(candidate),
        "stock_functions": sum(bool(v["stock"]) for v in functions.values()),
        "candidate_functions": sum(bool(v["candidate"]) for v in functions.values()),
        "raw_matches": matches("raw_sha256"),
        "normalized_function_matches": matches("normalized_internal_calls_sha256"),
        "stock_only_import_names": sorted(old - new),
        "candidate_only_import_names": sorted(new - old),
        "scope": "Object comparison only. No module CRCs or hardware validation.",
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
