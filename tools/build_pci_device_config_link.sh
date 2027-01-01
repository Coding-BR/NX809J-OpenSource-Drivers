#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build two diagnostic .ko files using the prepared device config. No installation.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
export KERNEL_SOURCE KERNEL_OUT SYMVERS STOCK PROVIDER_DIR TEST_PYTHON
"$TEST_PYTHON" - "$ROOT" "$KERNEL_OUT" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

root, out = map(Path, sys.argv[1:])
config = json.loads((root / "validation/kernel-config-device-review-20270101.json").read_text())
rule = json.loads((root / "references/nx809j-gki-protected-list-source.json").read_text())
for path, expected in [(out / ".config", config["inputs"]["prepared"]["text_sha256"]),
                       (out / "protected_module_names_list", rule["generated_sha256"])]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit("Unexpected prepared input: " + str(path))
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for label in first second; do
  OUT="$OUT/$label" bash "$ROOT/tools/build_pci_msm_review.sh" > "$OUT/$label.log" 2>&1
done
cmp "$OUT/first/module/pci-msm-drv.ko" "$OUT/second/module/pci-msm-drv.ko"
"$TEST_PYTHON" - "$OUT" "$SYMVERS" "$STOCK" "$KERNEL_OUT" <<'PY'
import hashlib
import json
from pathlib import Path
import subprocess
import sys

out, symvers, stock, kernel = map(Path, sys.argv[1:])
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
versions = json.loads((out / "first/versions.json").read_text())
runtime = json.loads((out / "first/normalized-runtime.json").read_text())
functions = json.loads((out / "first/functions.json").read_text())
report = dict(scope="Diagnostic linked module. No installation or hardware test.",
              stock_sha256=sha(stock), config_sha256=sha(kernel / ".config"),
              protected_list_sha256=sha(kernel / "protected_module_names_list"),
              diagnostic_symvers_sha256=sha(symvers),
              first_sha256=sha(out / "first/module/pci-msm-drv.ko"),
              second_sha256=sha(out / "second/module/pci-msm-drv.ko"),
              imports_matching=len(versions["imports"]["matching"]),
              exports_matching=len(versions["exports"]["matching"]),
              raw_function_names_matching=functions["raw_byte_identical_names"],
              normalized_checks_passed=sum(runtime["checks"].values()),
              normalized_checks_total=len(runtime["checks"]),
              stock_vermagic=subprocess.check_output(["modinfo", "-F", "vermagic", str(stock)], text=True).strip(),
              candidate_vermagic=subprocess.check_output(
                  ["modinfo", "-F", "vermagic", str(out / "first/module/pci-msm-drv.ko")], text=True).strip(),
              emulation=json.loads((out / "first/emulation.json").read_text()),
              hardware_tested=False)
(out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print("Reproducible diagnostic module:", report["first_sha256"])
PY
