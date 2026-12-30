#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the pinned SCM source provider and compare the ICE import interfaces offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from audit_stock_provider_abis import read_versions

ROOT = Path(__file__).resolve().parents[1]
SYMBOLS = (
    "qcom_scm_clear_ice_key", "qcom_scm_config_set_ice_key",
    "qcom_scm_derive_sw_secret", "qcom_scm_ice_available",
    "qcom_scm_ice_set_key", "qcom_scm_is_available",
    "qtee_shmbridge_allocate_shm", "qtee_shmbridge_flush_shm_buf",
    "qtee_shmbridge_free_shm", "qtee_shmbridge_inv_shm_buf",
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "boot-manifest", "boot-directory",
                 "stock-ice", "candidate-ice", "test-python", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    a = parser.parse_args()
    out = a.output.resolve()
    out.mkdir()
    build = out / "kernel-out"
    shutil.copytree(a.kernel_out, build, symlinks=True)
    manifest = out / "provider-config.json"
    manifest.write_text(json.dumps({"module_providers": {
        "qcom-scm": "references/nx809j-boot-candidates/qcom-scm.json"
    }}, indent=2) + "\n")
    env = os.environ.copy()
    env["TEST_PYTHON"] = str(a.test_python.resolve())
    command = [str(a.test_python), str(ROOT / "tools/build_module_export_providers.py"),
               "--root", str(ROOT), "--manifest", str(manifest),
               "--boot-manifest", str(a.boot_manifest.resolve()),
               "--stock-dir", str(a.boot_directory.resolve()),
               "--kernel-source", str(a.kernel_source.resolve()), "--kernel-out", str(build),
               "--output-dir", str(out / "providers"), "--report", str(out / "providers.json")]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=env, check=True)
    exports = json.loads((out / "providers.json").read_text())["qcom-scm"]["exports"]
    stock = read_versions(a.stock_ice, "--show-modversions")
    candidate = read_versions(a.candidate_ice, "--show-modversions")
    stock_provider = read_versions(a.boot_directory / "qcom-scm.ko", "--show-exports")
    checks = {}
    for name in SYMBOLS:
        compiled = exports.get(name, {}).get("compiled_crc")
        if not compiled or not (compiled == stock.get(name) == candidate.get(name) == stock_provider.get(name)):
            raise SystemExit("SCM/ICE CRC mismatch: " + name)
        checks[name] = compiled
    functions = json.loads(subprocess.check_output([
        str(a.test_python), str(ROOT / "tools/compare_ledtrig_functions.py"),
        "--stock", str(a.boot_directory / "qcom-scm.ko"),
        "--candidate", str(out / "providers/qcom-scm/qcom-scm.o")
    ], text=True))
    matches = {}
    normalized = {}
    for name in SYMBOLS:
        item = functions.get(name, {})
        s, c = item.get("stock"), item.get("candidate")
        matches[name] = bool(s and c and s["raw_sha256"] == c["raw_sha256"]
                             and item.get("direct_external_branches_match"))
        normalized[name] = bool(s and c
            and s["normalized_internal_calls_sha256"] == c["normalized_internal_calls_sha256"]
            and item.get("direct_external_branches_match"))
    report = {
        "stock_sha256": sha(a.stock_ice), "candidate_sha256": sha(a.candidate_ice),
        "provider_stock_sha256": sha(a.boot_directory / "qcom-scm.ko"),
        "provider_manifest_sha256": sha(ROOT / "references/nx809j-boot-candidates/qcom-scm.json"),
        "source_export_crcs": checks, "provider_function_byte_matches": matches,
        "provider_normalized_internal_call_matches": normalized,
        "scope": "SCM/QTEE export CRCs generated from pinned source. Provider code is partial; "
                 "matching CRCs do not establish functional equivalence. No device test.",
        "device_test": False, "signed": False,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"source_export_count": len(checks),
                      "matching_provider_functions": sum(matches.values()),
                      "normalized_provider_functions": sum(normalized.values())}, sort_keys=True))


if __name__ == "__main__":
    main()
