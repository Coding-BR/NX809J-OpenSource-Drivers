#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Diagnostic build only. Never load, package, sign or install this partial driver.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${STOCK:?Set STOCK to the original zte_tpd.ko}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
[[ -r "$STOCK" && -r "$SYMVERS" ]] || { echo "Missing module or symbol table" >&2; exit 1; }
mkdir -p "$OUT/module/include/linux/soc/qcom"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/zte_tpd/"*.{c,h} "$ROOT/drivers/zte_tpd/Makefile" "$OUT/module/"
cp "$ROOT/drivers/panel_event_notifier/panel_event_notifier.h" "$OUT/module/include/linux/soc/qcom/"
# Restore the owners observed on the phone. Do not supply this driver's exports.
awk 'BEGIN { FS=OFS="\t" }
     $2 ~ /^(tpd_clean_all_event|tpd_touch_press|tpd_touch_release|ufp_report_lcd_state|ufp_notifier_cb)$/ { next }
     $2 == "zte_get_boot_mode" { $3="kmparam" }
     $2 ~ /^panel_event_notifier_(un)?register$/ { $3="panel_event_notifier" }
     $2 ~ /^zlog_(register_client|client_record|client_notify)$/ { $3="zlog_common" }
     $2 ~ /^power_supply_(unreg_notifier|reg_notifier|get_property|get_by_name|put)$/ { $4="EXPORT_SYMBOL_GPL" }
     { print }' "$SYMVERS" > "$OUT/resolved.symvers"
make -j"${JOBS:-8}" -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/input/touchscreen/zte -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/input/touchscreen/zte" \
  KBUILD_EXTRA_SYMBOLS="$OUT/resolved.symvers" modules 2>&1 | tee "$OUT/build.log"
for suite in resets workers edge gestures charger queues; do
  "$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_$suite.py" --stock "$STOCK" \
    --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-$suite.json"
done
for suite in spi-layout spi-power spi-probe spi-transfer v1-read v1-write v1-read-message v1-limits; do
  "$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_${suite//-/_}.py" --stock "$STOCK" \
    --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-$suite.json"
done
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_tcm_reset.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-tcm-reset.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_ioctls.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-ioctls.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_tcm_command.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-tcm-command.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_reports.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-reports.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_disconnect.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-disconnect.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_dev_probe.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-dev-probe.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_power.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-power.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_raw_read.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-raw-read.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_raw_write.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-raw-write.json"
for index in 1 2; do
  suffix=buffer-copy
  if [[ "$index" == 2 ]]; then suffix=buffer-copy-second; fi
  "$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_buffer_copy.py" --stock "$STOCK" \
    --candidate "$OUT/module/zte_tpd.ko" --stock-index 3 --candidate-index "$index" \
    > "$OUT/zte-tpd-$suffix.json"
done
for entry in 'legacy:0:syna_tcm_buf_copy' 'legacy-zero:1:syna_tcm_buf_copy_0' 'legacy-one:2:syna_tcm_buf_copy_1'; do
  IFS=: read -r suffix stock_index symbol <<< "$entry"
  "$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_buffer_copy.py" --stock "$STOCK" \
    --candidate "$OUT/module/zte_tpd.ko" --stock-index "$stock_index" \
    --candidate-index 0 --candidate-symbol "$symbol" --ignore-return \
    > "$OUT/zte-tpd-buffer-copy-$suffix.json"
done
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_buffer_alloc.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-buffer-alloc.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_buffer_alloc.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" --fixed > "$OUT/zte-tpd-buffer-alloc-fixed.json"
for operation in lock unlock unlock-second; do
  "$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_buffer_lock.py" --stock "$STOCK" \
    --candidate "$OUT/module/zte_tpd.ko" --operation "$operation" \
    > "$OUT/zte-tpd-buffer-$operation.json"
done
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_static_config.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-static-config.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_set_static_config.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-set-static-config.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_dynamic_config.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-dynamic-config.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_play_game.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-play-game.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_report_rate.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-report-rate.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_touch_levels.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-touch-levels.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_display_rotation.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-display-rotation.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_set_touch_report.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-set-touch-report.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_tpd_clear_command.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" > "$OUT/zte-tpd-clear-command.json"
"$TEST_PYTHON" "$ROOT/tools/compare_zte_tpd_functions.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" --report-only > "$OUT/zte-tpd-functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_compare_zte_tpd_functions.py" --stock "$STOCK" \
  > "$OUT/zte-tpd-function-comparator-test.json"
"$TEST_PYTHON" "$ROOT/tools/audit_zte_tpd_partial.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_tpd.ko" --reports "$OUT" > "$OUT/zte-tpd-trial.json"
echo "REVIEW_REQUIRED. Offline tests completed. Not approved for device use."
