#!/usr/bin/env bash
# Offline diagnostic build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "28e40855dff54fe21629fcf415b9abc0ae0d6df54f204fec08c2d3b4ab285dd9  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp "$ROOT/drivers/snd-usb-audio-qmi-core/"{Makefile,snd_usb_audio_qmi_core.c,usb_audio_qmi_v01.c,usb_audio_qmi_v01.h} "$OUT/module/"
QMI_PROVIDER=${QMI_PROVIDER:-$(dirname "$STOCK")/qmi_helpers.ko}
test -f "$QMI_PROVIDER"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --provider "qmi_helpers=$QMI_PROVIDER" \
 --inferred ipc_log_context_create=qcom_ipc_logging \
 --inferred ipc_log_context_destroy=qcom_ipc_logging
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/snd-usb-audio-qmi -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/snd-usb-audio-qmi" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/snd-usb-audio-qmi.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || [ "$?" = 1 ]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_snd_usb_audio_qmi_core_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/compare_snd_usb_audio_qmi_descriptors.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/descriptors.json"
"$TEST_PYTHON" "$ROOT/tools/test_snd_usb_audio_qmi_probe.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/probe.json"
"$TEST_PYTHON" "$ROOT/tools/test_snd_usb_audio_qmi_request.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/request.json"
"$TEST_PYTHON" "$ROOT/tools/test_snd_usb_audio_qmi_descriptors.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/usb-descriptors.json"
"$TEST_PYTHON" "$ROOT/tools/test_snd_usb_audio_qmi_resources.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/resources.json"
"$TEST_PYTHON" "$ROOT/tools/compare_snd_usb_audio_qmi_kcfi.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/compare_snd_usb_audio_qmi_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
