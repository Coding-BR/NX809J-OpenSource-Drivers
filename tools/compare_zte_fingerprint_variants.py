#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the two archived Goodix variants without treating them as interchangeable."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zte", type=Path, required=True)
    p.add_argument("--goodix", type=Path, required=True)
    a = p.parse_args()
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    if (sha(a.zte) != "4ad15396f5c4fa1f6153dbb6e469476a9ec437daee186498dce94bc28f7d8675"
            or sha(a.goodix) != "534bdb87c4612ef6b7fe5663a10203179181cf3da1ce407b602b5e4fa8e67562"):
        p.error("Expected the archived NX809J module hashes")
    def run(tool):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / (tool + ".py")),
                            "--stock", str(a.zte), "--candidate", str(a.goodix)],
                           check=True, capture_output=True, text=True)
        return json.loads(r.stdout)
    functions = run("compare_ledtrig_functions")
    common = {n: v for n, v in functions.items() if v["stock"] and v["candidate"]}
    versions = run("compare_module_versions")
    kcfi = run("compare_fp_goodix_kcfi")
    runtime = run("compare_module_runtime")
    print(json.dumps({
        "zte_sha256": sha(a.zte), "goodix_sha256": sha(a.goodix),
        "shared_function_names": len(common),
        "raw_and_external_matches": [n for n, v in common.items()
            if v["direct_external_branches_match"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]],
        "matching_import_crcs": len(versions["imports"]["matching"]),
        "import_crc_differences": versions["imports"]["crc_differences"],
        "kcfi_tags": len(kcfi["stock"]), "kcfi_match": kcfi["match"],
        "normalized_runtime_match": runtime["object_normalized_match"],
        "different_relocation_sections": [n for n, v in runtime["sections"].items() if not v["match"]],
        "scope": "Raw function bytes omit relocation targets. Runtime differs, including log strings and module metadata."
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
