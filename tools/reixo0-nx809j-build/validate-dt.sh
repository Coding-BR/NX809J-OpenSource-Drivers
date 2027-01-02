#!/usr/bin/env bash
# Validate only the NX809J DTB. Diagnostics require review even if dt-validate exits 0.
set -euo pipefail
root=/work/project
report=/work/reports/dt-schema-v1
test ! -e "$report"
mkdir -p "$report"
dt-validate --version > "$report/version.txt"
dt-mk-schema -j -o "$report/processed-schema.json" "$root/linux/Documentation/devicetree/bindings" \
  > "$report/dt-mk-schema.log" 2>&1
set +e
dt-validate -s "$report/processed-schema.json" \
  "$root/out/kernel/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb" \
  > "$report/dt-validate.log" 2>&1
status=$?
set -e
echo "$status" > "$report/dt-validate.status"
if [ "$status" -ne 0 ] || [ -s "$report/dt-validate.log" ]; then
  echo "DTB diagnostics require review: $report/dt-validate.log" >&2
  exit 1
fi
echo "No DTB diagnostics reported."
