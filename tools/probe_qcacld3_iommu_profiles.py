#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the QDF memory unit with three flag sets using a saved Kbuild command."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command-file", type=Path, required=True,
                        help="Kbuild .qdf_mem.o.cmd from a local QCACLD3 build")
    parser.add_argument("--kernel-out", type=Path, required=True)
    parser.add_argument("--clang", type=Path, required=True)
    parser.add_argument("--nm", default="nm")
    args = parser.parse_args()
    line = args.command_file.read_text().splitlines()[0]
    command = shlex.split(line.split(" := ", 1)[1])
    if Path(command[0]).name != "clang" or "-c" not in command or "-o" not in command:
        raise ValueError("Expected a saved clang compilation command")
    command[0] = str(args.clang.resolve())
    command = ["-Wp,-MMD,/dev/null" if word.startswith("-Wp,-MMD,") else word
               for word in command]
    macros = ("-DCONFIG_ARM_SMMU=1", "-DCONFIG_QCOM_IOMMU_UTIL=1")
    command = [word for word in command if word not in macros]
    profiles = {"none": [], "smmu_only": [macros[0]], "both": list(macros)}
    results = {}
    with tempfile.TemporaryDirectory(prefix="qcacld3-iommu-") as tmp:
        for name, flags in profiles.items():
            obj = Path(tmp) / (name + ".o")
            cmd = command.copy()
            cmd[cmd.index("-o") + 1] = str(obj)
            pos = cmd.index("-c")
            cmd[pos:pos] = flags
            run = subprocess.run(cmd, cwd=args.kernel_out, capture_output=True, text=True)
            symbols = []
            if run.returncode == 0:
                nm = subprocess.run([args.nm, "-u", str(obj)], capture_output=True,
                                    text=True, check=True)
                symbols = [row.split()[-1] for row in nm.stdout.splitlines()
                           if "iommu" in row.lower()]
            results[name] = {"flags": flags, "exit_code": run.returncode,
                             "iommu_undefined_symbols": symbols,
                             "stderr_excerpt": run.stderr[:1000]}
    print(json.dumps({"scope": "Single QDF memory translation unit, no module link or device access",
                      "profiles": results}, indent=2))


if __name__ == "__main__":
    main()
