#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Try a strict local module build and record the supplied symbol coverage."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "module", "providers", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    a = parser.parse_args()
    obj = a.module / "haptic_86938.o"
    before = sha(obj)
    undefined = {line.split()[-1] for line in subprocess.check_output(
        ["nm", "-u", str(obj)], text=True).splitlines()} - {"__this_module"}
    providers = {line.split()[1] for line in a.providers.read_text().splitlines()
                 if len(line.split()) >= 3}
    command = ["make", "-C", str(a.kernel_source.resolve()),
               "O=" + str(a.kernel_out.resolve()), "ARCH=arm64", "LLVM=1",
               "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
               "M=" + str(a.module.resolve()),
               "KBUILD_EXTRA_SYMBOLS=" + str(a.providers.resolve()), "-j4", "modules"]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, check=False)
    report = {
        "scope": "Local strict modpost attempt. Missing kernel symbol versions limit interpretation.",
        "candidate_object_sha256_before": before,
        "candidate_object_sha256_after": sha(obj),
        "provider_file_sha256": sha(a.providers),
        "provider_symbol_count": len(providers),
        "kernel_module_symvers_present": (a.kernel_out / "Module.symvers").exists(),
        "undefined_symbol_count": len(undefined),
        "symbols_not_in_supplied_providers": sorted(undefined - providers),
        "modpost_reported_undefined": sorted(set(re.findall(
            r'ERROR: modpost: "([^"]+)"', result.stdout))),
        "build_exit_code": result.returncode,
        "module_built": result.returncode == 0 and (a.module / "haptic_86938.ko").exists(),
        "device_test": False,
    }
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("build_exit_code", "module_built",
          "undefined_symbol_count", "kernel_module_symvers_present")}))


if __name__ == "__main__":
    main()
