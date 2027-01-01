#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inspect module version provenance without altering a kernel or module."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "references/android-kleaf-build-review/sources.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("kernel-source", "kernel-out", "kleaf-cache", "output"):
        p.add_argument("--" + n, type=Path, required=True)
    p.add_argument("--pair", nargs=3, action="append", metavar=("NAME", "STOCK", "CANDIDATE"), required=True)
    a = p.parse_args()
    manifest = json.loads(SOURCES.read_text())
    for entry in manifest["sources"]:
        path = a.kleaf_cache / entry["cache_path"].removeprefix("kleaf/")
        if sha(path) != entry["sha256"]:
            raise SystemExit("Kleaf source hash mismatch: " + entry["cache_path"])
    source, out = a.kernel_source.resolve(), a.kernel_out.resolve()
    makefile = (source / "Makefile").read_text()
    fields = {k: re.search(r"^" + k + r"[ \t]*=[ \t]*([^\n]*)", makefile, re.M).group(1).strip()
              for k in ("VERSION", "PATCHLEVEL", "SUBLEVEL", "EXTRAVERSION")}
    version = ".".join(fields[k] for k in ("VERSION", "PATCHLEVEL", "SUBLEVEL")) + fields["EXTRAVERSION"]
    env = dict(os.environ, KERNELVERSION=version, GIT_OPTIONAL_LOCKS="0")
    generated = subprocess.check_output([str(source / "scripts/setlocalversion"), str(source)],
                                        cwd=out, env=env, text=True).strip()
    config = (out / ".config").read_text().splitlines()
    local = [line for line in config if line.startswith(("CONFIG_LOCALVERSION=", "CONFIG_LOCALVERSION_AUTO=",
                                                         "# CONFIG_LOCALVERSION_AUTO "))]
    # Exercise the historical kernel's exact pure comparison function on the host.
    version_source = source / "kernel/module/version.c"
    text = version_source.read_text()
    start = text.index("int same_magic(")
    end = text.index("\n}", start) + 2
    function = text[start:end]
    with tempfile.TemporaryDirectory(prefix="nx809j-vermagic-") as tmp:
        tmp = Path(tmp)
        program = tmp / "same_magic.c"
        exe = tmp / "same_magic"
        program.write_text("#include <stdbool.h>\n#include <string.h>\n#include <stdio.h>\n" + function +
                           '\nint main(int argc, char **argv) { if (argc != 4) return 2; '
                           'printf("%d\\n", same_magic(argv[1], argv[2], argv[3][0] == 49)); return 0; }\n')
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(program), "-o", str(exe)], check=True)
        def same(a, b, has_crcs):
            return subprocess.check_output([str(exe), a, b, str(int(has_crcs))], text=True).strip() == "1"
        modules = {}
        for name, stock, candidate in a.pair:
            item = {}
            for label, path in (("stock", Path(stock)), ("candidate", Path(candidate))):
                magic = subprocess.check_output(["modinfo", "-F", "vermagic", str(path)], text=True).strip()
                versions = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
                item[label] = {"sha256": sha(path), "vermagic": magic,
                               "version_entries": len(versions.splitlines())}
            old, new = item["stock"]["vermagic"], item["candidate"]["vermagic"]
            item["historical_same_magic_with_crcs"] = same(old, new, True)
            item["historical_same_magic_without_crcs"] = same(old, new, False)
            item["historical_same_magic_changed_suffix"] = same(old, new + " changed", True)
            modules[name] = item
    report = {
        "kernel_config_sha256": sha(out / ".config"),
        "kernel_source_version": version, "localversion_config": local,
        "setlocalversion_sha256": sha(source / "scripts/setlocalversion"),
        "historical_version_c_sha256": sha(version_source),
        "vermagic_header_sha256": sha(source / "include/linux/vermagic.h"),
        "setlocalversion_result": generated,
        "prepared_kernel_release": (out / "include/config/kernel.release").read_text().strip(),
        "kleaf_revision": manifest["sources"][0]["revision"],
        "kleaf_reviewed_hashes_verified": True, "modules": modules,
        "scope": "Kleaf non-stamp fallback is a possible explanation. OEM build settings and exact release provenance remain unknown. The host test uses the historical same_magic function. Device kernel implementation is unverified.",
    }
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
