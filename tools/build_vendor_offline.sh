#!/usr/bin/env bash
# Documented offline builds and comparisons. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original module}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
case "${1:-}" in
 mem-offline) rel=drivers/soc/qcom; config=CONFIG_QCOM_AOSS_QMP; prefix=../soc-repo/drivers/soc/qcom ;;
 nvmem_qfprom) rel=drivers/nvmem; config=; prefix=../soc-repo/drivers/nvmem ;;
 qti_amoled_ecm) rel=drivers/hwmon; config=CONFIG_QCOM_PANEL_EVENT_NOTIFIER; prefix=../soc-repo/drivers/hwmon ;;
 cnss_prealloc) rel=wlan/platform/cnss_prealloc; config=CONFIG_CNSS_OUT_OF_TREE ;;
 heap_mem_ext_v01) rel=drivers/soc/qcom/memshare; config=; prefix=../soc-repo/drivers/soc/qcom/memshare ;;
 rdbg) rel=drivers/soc/qcom; config=; prefix=../soc-repo/drivers/char ;;
 leds-qpnp-vibrator-ldo) rel=drivers/leds; config=; prefix=../soc-repo/drivers/leds ;;
 qcom-amoled-regulator) rel=drivers/regulator; config=CONFIG_REGULATOR_DEBUG_CONTROL; prefix=../soc-repo/drivers/regulator ;;
 qcom-i2c-pmic) rel=drivers/mfd; config=CONFIG_REGMAP_QTI_DEBUGFS; prefix=../soc-repo/drivers/mfd ;;
 phy-qcom-emu) rel=drivers/usb/phy; config=; prefix=../soc-repo/drivers/usb/phy ;;
 qcom_dynamic_ramoops) rel=drivers/soc/qcom; config=; prefix=../soc-repo/drivers/soc/qcom ;;
 qcom-pmic-ecid) rel=drivers/soc/qcom; config=; prefix=../soc-repo/drivers/soc/qcom ;;
 llcc_heuristics) rel=drivers/soc/qcom; config=; prefix=../soc-repo/drivers/soc/qcom ;;
 msm_sharedmem) rel=drivers/uio/msm_sharedmem; config=; prefix=../soc-repo/drivers/uio/msm_sharedmem ;;
 qti-fixed-regulator) rel=drivers/regulator; config=CONFIG_REGULATOR_PROXY_CONSUMER; prefix=../soc-repo/drivers/regulator ;;
 cdsprm) rel=drivers/soc/qcom; config=; prefix=../soc-repo/drivers/soc/qcom ;;
 qcom_glink_spss) rel=drivers/rpmsg; config=; prefix=../soc-repo/drivers/rpmsg ;;
 qti_cpufreq_cdev) rel=drivers/thermal/qcom; config=; prefix=../soc-repo/drivers/thermal/qcom ;;
 qti_userspace_cdev) rel=drivers/thermal/qcom; config=; prefix=../drivers/thermal/qcom ;;
 cpu_hotplug) rel=drivers/thermal; config=; prefix=../drivers/thermal ;;
 wcd9xxx_dlkm) rel=audio-kernel/asoc/codecs; config= ;;
 hwmon) rel=drivers/hwmon; config=CONFIG_HWMON_MODULE; prefix=../soc-repo/drivers/hwmon ;;
 mbhc_dlkm) rel=audio-kernel/asoc/codecs; config= ;;
 lpass_bt_swr_dlkm|swr_haptics_dlkm) rel=audio-kernel/asoc/codecs; config= ;;
 swr_ctrl_dlkm) rel=audio-kernel/soc; config= ;;
 qmp_dlkm) rel=audio-kernel/asoc/codecs/qmp1000; config= ;;
 simple_amp_dlkm) rel=audio-kernel/asoc/codecs/sdca; config= ;;
 spf_core_dlkm) rel=audio-kernel/dsp; config= ;;
 lpass_cdc_dlkm) rel=audio-kernel/asoc/codecs/lpass-cdc; config= ;;
 lpass_cdc_rx_macro_dlkm) rel=audio-kernel/asoc/codecs/lpass-cdc; config=CONFIG_SND_SOC_LPASS_CDC ;;
 lpass_cdc_tx_macro_dlkm) rel=audio-kernel/asoc/codecs/lpass-cdc; config=CONFIG_SND_SOC_LPASS_CDC ;;
 lpass_cdc_va_macro_dlkm) rel=audio-kernel/asoc/codecs/lpass-cdc; config=CONFIG_SND_SOC_LPASS_CDC ;;
 lpass_cdc_wsa_macro_dlkm) rel=audio-kernel/asoc/codecs/lpass-cdc; config=CONFIG_SND_SOC_LPASS_CDC ;;
 lpass_cdc_wsa2_macro_dlkm) rel=audio-kernel/asoc/codecs/lpass-cdc; config=CONFIG_SND_SOC_LPASS_CDC ;;
 audpkt_ion_dlkm) rel=audio-kernel/dsp; config=CONFIG_SPF_CORE ;;
 wcd939x_dlkm) rel=audio-kernel/asoc/codecs/wcd939x; config=CONFIG_SND_SOC_WCD939X ;;
 wcd938x_dlkm) rel=audio-kernel/asoc/codecs/wcd938x; config=CONFIG_SND_SOC_WCD938X ;;
 wcd9378_dlkm) rel=audio-kernel/asoc/codecs/wcd9378; config=CONFIG_SND_SOC_WCD9378 ;;
 wsa884x_dlkm) rel=audio-kernel/asoc/codecs/wsa884x; config=CONFIG_SND_SOC_WSA884X ;;
 wsa883x_dlkm) rel=audio-kernel/asoc/codecs/wsa883x; config=CONFIG_SND_SOC_WSA883X ;;
 audio_pkt_dlkm) rel=audio-kernel/ipc; config= ;;
 pinctrl_lpi_dlkm) rel=audio-kernel/soc; config= ;;
 q6_notifier_dlkm) rel=audio-kernel/dsp; config= ;;
 audio_prm_dlkm) rel=audio-kernel/dsp; config= ;;
 gpr_dlkm) rel=audio-kernel/ipc; config= ;;
 rmnet_wlan) rel=datarmnet-ext/wlan; config= ;;
 rmnet_shs) rel=datarmnet-ext/shs; config= ;;
 rmnet_mem) rel=datarmnet-ext/mem; config= ;;
 rmnet_aps) rel=datarmnet-ext/aps; config= ;;
 rmnet_offload) rel=datarmnet-ext/offload; config= ;;
 rmnet_perf) rel=datarmnet-ext/perf; config= ;;
 rmnet_perf_tether) rel=datarmnet-ext/perf_tether; config= ;;
 rmnet_sch) rel=datarmnet-ext/sch; config= ;;
 msm-mmrm) rel=mmrm-driver/driver; config=CONFIG_MSM_MMRM ;;
 cnss_plat_ipc_qmi_svc) rel=wlan/platform/cnss_utils; config=CONFIG_CNSS_PLAT_IPC_QMI_SVC ;;
 wlan_firmware_service) rel=wlan/platform/cnss_utils; config= ;;
 smem-mailbox) rel=data-kernel/drivers/smem-mailbox; config= ;;
 cnss_nl) rel=wlan/platform/cnss_genl; config=CONFIG_CNSS_OUT_OF_TREE ;;
 cnss_utils) rel=wlan/platform/cnss_utils; config=CONFIG_CNSS_OUT_OF_TREE ;;
 qbt_handler) rel=fingerprint; config= ;;
 wcd938x_slave_dlkm) rel=audio-kernel/asoc/codecs/wcd938x; config=CONFIG_SND_SOC_WCD938X_SLAVE ;;
 wcd9378_slave_dlkm) rel=audio-kernel/asoc/codecs/wcd9378; config=CONFIG_SND_SOC_WCD9378_SLAVE ;;
 stub_dlkm) rel=audio-kernel/asoc/codecs; config=CONFIG_SND_SOC_MSM_STUB ;;
 redriver) rel=redriver; config=CONFIG_USB_REDRIVER; prefix=../drivers/usb/redriver ;;
 repeater) rel=repeater; config=CONFIG_USB_REPEATER; prefix=../drivers/usb/repeater ;;
 swr_dlkm) rel=audio-kernel/soc; config=CONFIG_SOUNDWIRE ;;
 adsp_loader_dlkm) rel=audio-kernel/dsp; config=CONFIG_MSM_ADSP_LOADER ;;
 snd_event_dlkm) rel=audio-kernel/soc; config=CONFIG_SND_EVENT ;;
 hdmi_dlkm) rel=audio-kernel/asoc/codecs; config=CONFIG_MSM_EXT_DISPLAY ;;
 swr_dmic_dlkm) rel=audio-kernel/asoc/codecs; config=CONFIG_SND_SOC_WCD939X ;;
 q6_pdr_dlkm) rel=audio-kernel/dsp; config=CONFIG_MSM_QDSP6_PDR ;;
 wcd939x_slave_dlkm) rel=audio-kernel/asoc/codecs/wcd939x; config=CONFIG_SND_SOC_WCD939X_SLAVE ;;
 sync_fence) rel=mm-drivers/sync_fence/src; config=CONFIG_QCOM_SPEC_SYNC_MODULE ;;
 sdca_registers_dlkm) rel=audio-kernel/asoc/codecs; config=CONFIG_SND_SOC_SDCA_REGISTERS_MODULE ;;
 smartpa_stat_dlkm) rel=audio-kernel/dsp/sound; config=CONFIG_SMARTPA_STAT_MODULE ;;
 *) echo "Select a documented vendor driver" >&2; exit 1 ;;
esac
driver=$1
prefix=${prefix:-../vendor/qcom/opensource/$rel}
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$driver/." "$OUT/module/"
printf 'ccflags-y += -I%s/module/include -I%s/module/include/uapi -I%s/module/include/uapi/audio -I%s/module\n' "$OUT" "$OUT" "$OUT" "$OUT" >> "$OUT/module/Makefile"
python3 - "$SYMVERS" "$STOCK" "$OUT/providers.symvers" <<'PY'
import subprocess, sys
from pathlib import Path
source, stock, dest = map(Path, sys.argv[1:])
r = subprocess.run(["modprobe", "--show-exports", str(stock)], text=True, capture_output=True)
if r.returncode and not (not r.stdout and "No data available" in r.stderr):
    raise SystemExit(r.stderr)
own = {line.split()[1] for line in r.stdout.splitlines()}
dest.write_text("\n".join(line for line in source.read_text().splitlines()
                         if len(line.split()) < 2 or line.split()[1] not in own) + "\n")
PY
extra=()
if [[ -n $config ]]; then extra+=("-D$config=1"); fi
if [[ $driver == qti-fixed-regulator ]]; then extra+=(-DCONFIG_REGULATOR_DEBUG_CONTROL=1); fi
if [[ $driver == wcd9xxx_dlkm ]]; then
 extra+=(-DCONFIG_AUDIO_PRM=1 -DCONFIG_SND_SOC_WCD_MBHC=1 -DCONFIG_SND_SOC_LPASS_CDC=1 -DCONFIG_BOLERO_VER_2P85=1 -DCONFIG_SOUNDWIRE_MSTR_CTRL=1 -DCONFIG_SOUNDWIRE_WCD_CTRL=1 -DCONFIG_SWRM_VER_2P0=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_DIGITAL_CDC_RSC_MGR=1 -DCONFIG_SND_EVENT=1 -DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_SOC_WCD9XXX_V2=1 -DCONFIG_REGMAP_QTI_DEBUGFS=1 -DCONFIG_SPF_CORE=1 -DCONFIG_QCOM_RPROC_COMMON=1)
fi
if [[ $driver == mbhc_dlkm ]]; then
 extra+=(-DCONFIG_QCOM_WCD_USBSS_I2C=1 -DCONFIG_SND_SOC_WCD_MBHC_ADC=1 -DCONFIG_SND_SOC_LPASS_CDC=1 -DCONFIG_BOLERO_VER_2P85=1 -DCONFIG_SOUNDWIRE_MSTR_CTRL=1 -DCONFIG_SOUNDWIRE_WCD_CTRL=1 -DCONFIG_SWRM_VER_2P0=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_DIGITAL_CDC_RSC_MGR=1 -DCONFIG_SND_EVENT=1 -DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_SOC_WCD_MBHC=1 -DCONFIG_SND_SOC_WCD9XXX_V2=1 -DCONFIG_REGMAP_QTI_DEBUGFS=1 -DCONFIG_SPF_CORE=1 -DCONFIG_QCOM_RPROC_COMMON=1)
fi
if [[ $driver == lpass_bt_swr_dlkm || $driver == swr_haptics_dlkm || $driver == swr_ctrl_dlkm ]]; then
 extra+=(-DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QTI_BATTERY_CHARGER=1 -DCONFIG_SOUNDWIRE_MSTR_CTRL=1 -DCONFIG_SOUNDWIRE_WCD_CTRL=1 -DCONFIG_SWRM_VER_2P0=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_DIGITAL_CDC_RSC_MGR=1 -DCONFIG_SND_EVENT=1 -DCONFIG_MSM_QDSP6_NOTIFIER=1)
fi
if [[ $driver == qmp_dlkm || $driver == simple_amp_dlkm || $driver == spf_core_dlkm || $driver == lpass_cdc_dlkm ]]; then
 extra+=(-DCONFIG_SND_SOC_LPASS_CDC=1 -DCONFIG_BOLERO_VER_2P85=1 -DCONFIG_SOUNDWIRE_MSTR_CTRL=1 -DCONFIG_SOUNDWIRE_WCD_CTRL=1 -DCONFIG_SWRM_VER_2P0=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_DIGITAL_CDC_RSC_MGR=1 -DCONFIG_SND_EVENT=1 -DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_SOC_WCD_MBHC=1 -DCONFIG_SND_SOC_WCD9XXX_V2=1 -DCONFIG_REGMAP_QTI_DEBUGFS=1 -DCONFIG_SPF_CORE=1 -DCONFIG_QCOM_RPROC_COMMON=1)
fi
if [[ $driver == lpass_cdc_*_macro_dlkm ]]; then extra+=(-DCONFIG_BOLERO_VER_2P85=1 -DCONFIG_SOUNDWIRE_MSTR_CTRL=1 -DCONFIG_SOUNDWIRE_WCD_CTRL=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_REGMAP_QTI_DEBUGFS=1 -DCONFIG_SND_SOC_WCD9XXX_V2=1); fi
if [[ $driver == wcd939x_dlkm ]]; then extra+=(-DCONFIG_QCOM_WCD_USBSS_I2C=1); fi
if [[ $driver == wcd939x_dlkm || $driver == wcd938x_dlkm || $driver == wcd9378_dlkm ]]; then extra+=(-DCONFIG_SND_SOC_WCD_MBHC=1 -DCONFIG_SND_SOC_SDCA_REGISTERS=1 -DCONFIG_SND_SOC_WCD9XXX_V2=1 -DCONFIG_WCD9XXX_CODEC_CORE=1 -DCONFIG_WCD9XXX_CODEC_CORE_V2=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_REGMAP_QTI_DEBUGFS=1); fi
if [[ $driver == wsa884x_dlkm || $driver == wsa883x_dlkm ]]; then extra+=(-DCONFIG_WCD9XXX_CODEC_CORE=1 -DCONFIG_MSM_CDC_PINCTRL=1 -DCONFIG_REGMAP_QTI_DEBUGFS=1); fi
if [[ $driver == audio_pkt_dlkm ]]; then extra+=(-DCONFIG_IPC_LOGGING=1 -DCONFIG_AUDIO_PKT=1 -DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_EVENT=1); fi
if [[ $driver == pinctrl_lpi_dlkm ]]; then extra+=(-DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_EVENT=1 -DCONFIG_PINCTRL_LPI=1 -DCONFIG_DIGITAL_CDC_RSC_MGR=1); fi
if [[ $driver == q6_notifier_dlkm ]]; then extra+=(-DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_MSM_QDSP6_SSR=1 -DCONFIG_MSM_QDSP6_PDR=1 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_SND_EVENT=1); fi
if [[ $driver == audio_prm_dlkm ]]; then extra+=(-DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_EVENT=1 -DCONFIG_AUDIO_PRM=1 -DCONFIG_AUDIO_PKT_ION=1 -DCONFIG_PINCTRL_LPI=1); fi
if [[ $driver == gpr_dlkm ]]; then extra+=(-DCONFIG_MSM_QDSP6_NOTIFIER=1 -DCONFIG_SND_EVENT=1); fi
if [[ $driver == rmnet_shs ]]; then extra+=(-DCONFIG_SCHED_WALT=1); fi
if [[ $driver == cnss_utils ]]; then extra+=(-DCONFIG_FEATURE_SMEM_MAILBOX=1); fi
if [[ $driver == cnss_plat_ipc_qmi_svc ]]; then extra+=(-DCONFIG_IPC_LOGGING=1); fi
if [[ $driver == hdmi_dlkm || $driver == swr_dmic_dlkm ]]; then
 extra+=(-DCONFIG_MSM_CDC_PINCTRL=1)
fi
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=$prefix ${extra[*]}" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$driver.ko"
python3 "$ROOT/tools/test_vendor_offline.py" "$driver" | tee "$OUT/host-test.txt"
compare_args=()
if [[ -f "$ROOT/drivers/$driver/symbol-map.json" ]]; then
 compare_args+=(--symbol-map "$ROOT/drivers/$driver/symbol-map.json")
fi
if [[ -f "$ROOT/drivers/$driver/anonymous-rodata.json" ]]; then compare_args+=(--anonymous-rodata-map "$ROOT/drivers/$driver/anonymous-rodata.json"); fi
if [[ $driver == hdmi_dlkm ]]; then compare_args+=(--rodata-suffix-bytes 8); fi
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines \
 "${compare_args[@]}" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$CANDIDATE" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/"{stock,candidate}-versions.txt
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
PY
echo "Offline checks passed."
