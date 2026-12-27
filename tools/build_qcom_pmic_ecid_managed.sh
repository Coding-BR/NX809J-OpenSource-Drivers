#!/usr/bin/env bash
# Offline build and audit. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set the prepared kernel source}"
: "${KERNEL_OUT:?Set the prepared kernel output}"
: "${PROVIDERS:?Set the diagnostic symbol versions file}"
: "${STOCK:?Set the original module path}"
: "${SIGN_FILE:?Set the kernel sign-file path}"
: "${KEY:?Set the private signing key path}"
: "${CERT:?Set the public certificate path}"
: "${OUT:?Set a new output directory}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/variants/managed/qcom-pmic-ecid/"{Makefile,qcom-pmic-ecid.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KBUILD_EXTRA_SYMBOLS="$PROVIDERS" modules 2>&1 | tee "$OUT/build.log"
python3 "$ROOT/tools/sign_sensor_candidate.py" \
  --input "$OUT/module/qcom-pmic-ecid.ko" --output "$OUT/qcom-pmic-ecid-signed.ko" \
  --key "$KEY" --cert "$CERT" --sign-file "$SIGN_FILE"
python3 "$ROOT/tools/audit_qcom_pmic_ecid_managed.py" \
  --stock "$STOCK" --unsigned "$OUT/module/qcom-pmic-ecid.ko" \
  --signed "$OUT/qcom-pmic-ecid-signed.ko" --providers "$PROVIDERS" \
  --certificate "$CERT" > "$OUT/audit.json"
echo "Offline audit saved in $OUT/audit.json"
