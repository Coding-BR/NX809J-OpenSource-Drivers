#!/usr/bin/env python3
"""Collect read-only ADB evidence and render the public driver status dashboard."""
import argparse
import csv
import datetime as dt
import json
import os
from collections import Counter
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "validation/device-driver-status.json"
DASHBOARD = ROOT / "inventory/device-status.md"


def norm(name):
    return name.replace("-", "_")


def collect(adb):
    def shell(command):
        return subprocess.check_output([adb, "shell", command], text=True).strip()

    model = shell("getprop ro.product.model")
    if model != "NX809J":
        raise ValueError(f"Expected NX809J, got {model!r}")
    if shell("getprop sys.boot_completed") != "1":
        raise ValueError("Android boot is not complete")
    loaded = {}
    for line in shell("cat /proc/modules").splitlines():
        parts = line.split()
        if len(parts) >= 5:
            loaded[norm(parts[0])] = parts[4]
    hashes = {}
    for line in shell("sha256sum /vendor_dlkm/lib/modules/*.ko").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})\s+(/vendor_dlkm/lib/modules/([^/]+\.ko))", line)
        if not match:
            raise ValueError("Unexpected module hash output")
        hashes[match.group(3)] = match.group(1)
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as f:
        expected = {r["file"] for r in csv.DictReader(f)}
    if set(hashes) != expected:
        raise ValueError("Device module filenames differ from the reference inventory; review before publishing")
    sensor_src = shell("cat /sys/module/zte_sensor_sensitivity/srcversion 2>/dev/null || true")
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/zte_imem_info/notes/.note.gnu.build-id"],
                          capture_output=True).stdout
    imem_id = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/zlog_exception/notes/.note.gnu.build-id"],
                          capture_output=True).stdout
    zlog_id = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/zte_stats_info/notes/.note.gnu.build-id"],
                          capture_output=True).stdout
    stats_id = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/zlog_common/notes/.note.gnu.build-id"],
                          capture_output=True).stdout
    common_id = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/zte_ir/notes/.note.gnu.build-id"],
                          capture_output=True).stdout
    ir_id = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/zte_led/notes/.note.gnu.build-id"],
                          capture_output=True).stdout
    led_id = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    trial_ids = {}
    for name in ("coresight", "gsim", "sps_drv", "slim-qcom-ngd-ctrl", "hdcp_qseecom_dlkm", "i3c-master-msm-geni", "radio-i2c-rtc6226-qca", "boot_stats", "zte_power_supply", "msm_show_epoch", "stm_console", "stm_ftrace", "stm_heartbeat", "stm_p_ost", "reboot_mode", "ledtrig_pattern", "heap_mem_ext_v01", "qcom_pmic_ecid", "stub_dlkm", "qcom_pdr_msg", "governor_msm_adreno_ro", "smartpa_stat_dlkm", "q6_pdr_dlkm", "panel_event_notifier", "q6_dlkm", "snd_event_dlkm", "sdca_registers_dlkm", "cnss_nl", "qcom_pd_mapper", "sync_fence", "governor_gpubw_mon", "cnss_prealloc", "qmi_helpers", "rmnet_sch", "rmnet_perf_tether", "cnss_utils", "rmnet_offload", "rmnet_perf", "rmnet_wlan", "rmnet_mem", "cnss_plat_ipc_qmi_svc", "qrtr-mhi", "mhi_dev_uci", "qbt_handler", "msm_ext_display", "leds-qcom-lpg", "qcom_dynamic_ramoops", "qti_userspace_cdev", "llcc_heuristics", "tmecom-intf_dlkm", "adsp_loader_dlkm", "audio_prm_dlkm", "audpkt_ion_dlkm", "cdsprm", "lpass_bt_swr_dlkm", "lpass_cdc_rx_macro_dlkm", "spf_core_dlkm", "swr_ctrl_dlkm", "wcd9378_slave_dlkm", "wcd938x_slave_dlkm", "wcd939x_slave_dlkm", "audio_pkt_dlkm", "cpu_hotplug", "ddr_cdev", "leds-qpnp-vibrator-ldo", "mbhc_dlkm", "nvmem_qfprom", "pcie-pdc", "phy-qcom-emu", "qcom-amoled-regulator", "qcom-i2c-pmic", "qcom-pon", "qcom-rng", "qcom_edac", "qcom_fdcvs", "qcom_glink_spss", "qcom_smd", "qcom_voltage_adj", "qti-fixed-regulator", "qti-glink-adc", "qti-ocp-notifier", "qti_devfreq_cdev", "qti_dynamic_hw_trip", "qti_thermal_vendor_hooks", "rdbg", "redriver", "repeater", "gpr_dlkm", "hdmi_dlkm", "hwmon", "lpass_cdc_dlkm", "lpass_cdc_tx_macro_dlkm", "lpass_cdc_va_macro_dlkm", "lpass_cdc_wsa2_macro_dlkm", "lpass_cdc_wsa_macro_dlkm", "mem-offline", "mhi_dev_satellite", "microdump_collector", "msm-mmrm", "msm_sharedmem", "phy-qcom-eusb2-repeater", "pinctrl-spmi-mpp", "pinctrl_lpi_dlkm", "q6_notifier_dlkm", "qcrypto-msm_dlkm", "qmp_dlkm", "qrng_dlkm", "qti_cpufreq_cdev", "qti_qmi_cdev", "qti_qmi_sensor_v2", "rmnet_aps", "rmnet_shs", "simple_amp_dlkm", "smem-mailbox", "swr_dlkm", "swr_dmic_dlkm", "swr_haptics_dlkm", "wcd9378_dlkm", "wcd938x_dlkm", "wcd939x_dlkm", "wcd9xxx_dlkm", "wsa883x_dlkm", "wsa884x_dlkm", "bcl_soc", "coresight-csr", "coresight-dummy", "coresight-funnel", "coresight-qmi", "coresight-remote-etm", "coresight-replicator", "coresight-stm", "coresight-tgu", "coresight-tpda", "coresight-trace-noc", "cpu_mpam", "gh_ctrl", "hung_task_enh", "leds-qcom-flash", "lt9611uxc", "mem-hooks", "mpam_msc", "nb7vpq904m", "phy-generic", "pinctrl-spmi-gpio", "platform_mpam", "qcom-spmi-temp-alarm", "qcom-vadc-common", "qcom_cpuss_sleep_stats_v4", "qcom_ramdump", "slc_mpam", "spmi-pmic-arb-debug", "thermal_config", "adsp_sleepmon", "coresight-tmc-sec", "coresight-uetm", "dcc_v2", "eud", "f_fs_ipc_log", "gh_irq_lend", "gh_rm_booster", "glink_pkt", "memlat", "mpam_msc_slc", "msm_performance", "qcom_glink_smem", "qcom_va_minidump", "qsee_ipc_irq_bridge", "smp2p", "spi-msm-geni", "thermal_pause", "qcom_pil_info", "wlan_firmware_service", "coresight-cti", "gunyah_trace", "lmh_stats", "pdr_interface", "phy-msm-ssusb-qmp", "phy-qcom-m31-eusb2", "phy-qcom-qmp-combo", "pmic-glink-debug", "qce50_dlkm", "qcom_cache_allocation", "qcom_sysmon", "qptf", "qti_amoled_ecm", "qti_battery_debug", "rmnet_core", "slimbus", "usb_f_ccid", "usb_f_cdev", "zsmalloc", "btfmcodec", "bt_fm_swr", "btfm_slim_codec", "aw882xx_dlkm", "ipclite", "msm_hfi_core", "spss_utils", "smp2p_sleepstate", "msm_hw_fence", "bam_dma", "bcl_pmic5", "btpower", "bwmon", "charger-ulog-glink", "coresight-tpdm", "cpucp_log", "cpuss_telemetry", "gh_tlmm_vm_mem_access", "glink_probe", "governor_msm_adreno_tz", "hvc_gunyah", "mpam", "msm_geni_serial", "msm_memshare", "msm_sysstats", "qcedev-mod_dlkm", "qcom-spmi-adc5-gen3", "qcom_glink", "qcom_lpm", "qcom_lpm_monitor", "qcom_spss", "qrtr-gunyah", "qti_btl", "qti_power_telemetry", "qti_ptd_share", "slc_perfmon", "smmu_proxy_dlkm", "sys_pm_vx", "sysmon_subsystem_stats", "tz_log_dlkm", "ucsi_qti_glink", "usb_f_gsi", "usb_f_qdss", "wcd_core_dlkm", "dmesg_dumper", "gh_panic_notifier", "phy-msm-m31-eusb2", "qcom_stats", "rproc_qcom_common", "qcom_q6v5_pas", "altmode-glink", "debugcc-alor", "ipanetm", "qcom_sdei", "qrtr-smd", "spcom", "rmnet_ctl", "coresight-tmc", "cnss2", "qca_cld3_peach_v2", "pm_debug", "gpio_keys_nubia", "qpace_drv", "nubia_hw_version", "msm_show_resume_irq", "snd_usb_audio_qmi", "st54jnfc", "pm8941_pwrkey", "wcd_usbss_i2c", "soc_fan"):
        note = subprocess.run([adb, "exec-out", "cat",
                               f"/sys/module/{norm(name)}/notes/.note.gnu.build-id"],
                              capture_output=True).stdout
        trial_ids[norm(name)] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/llcc_qcom/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["llcc_qcom"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/qcom_llcc_pmu/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["qcom_llcc_pmu"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/qcom_scmi_client/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["qcom_scmi_client"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/mem_buf/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["mem_buf"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/mem_buf_msgq/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["mem_buf_msgq"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/mem_buf_dev/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["mem_buf_dev"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_msgq/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_msgq"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_arm_drv/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_arm_drv"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_dbl/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_dbl"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_rm_drv/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_rm_drv"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/qcom_tzmem/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["qcom_tzmem"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/qcom_scm/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["qcom_scm"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/mem_prot/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["mem_prot"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_rm_heap_manager/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_rm_heap_manager"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_mem_notifier/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_mem_notifier"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    note = subprocess.run([adb, "exec-out", "cat",
                           "/sys/module/gh_vcpu_mgr/notes/.note.gnu.build-id"], capture_output=True).stdout
    trial_ids["gh_vcpu_mgr"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    return {
        "collected_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "model": model,
        "kernel": shell("uname -r"),
        "slot": shell("getprop ro.boot.slot_suffix"),
        "boot_completed": True,
        "loaded_modules": dict(sorted(loaded.items())),
        "vendor_module_sha256": dict(sorted(hashes.items())),
        "trial_build_ids": trial_ids,
        "sensor_srcversion": sensor_src,
        "protected_srcversions": {
            name: shell(f"cat /sys/module/{name}/srcversion 2>/dev/null || true")
            for name in ("zte_misc", "zte_charger_policy")
        },
        "protected_zlog_versions": {
            name: shell(f"cat /sys/module/{name}/version 2>/dev/null || true")
            for name in ("zlog_common", "zlog_test")
        },
        "imem_build_id": imem_id,
        "zlog_build_id": zlog_id,
        "zlog_common_build_id": common_id,
        "stats_build_id": stats_id,
        "zte_ir_build_id": ir_id,
        "zte_led_build_id": led_id,
    }


def render(data):
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    signed = json.loads((ROOT / "validation/coding-br-deployment.json").read_text())
    imem = json.loads((ROOT / "validation/imem-deployment.json").read_text())
    zlog = json.loads((ROOT / "validation/zlog-exception-deployment.json").read_text())
    stats = json.loads((ROOT / "validation/zte-stats-info-deployment.json").read_text())
    common = json.loads((ROOT / "validation/zlog-common-deployment.json").read_text())
    ir = json.loads((ROOT / "validation/zte-ir-deployment.json").read_text())
    led = json.loads((ROOT / "validation/zte-led-wake-fix.json").read_text())
    deployment = json.loads((ROOT / "validation/zte-led-deployment-v2.json").read_text())
    protected = json.loads((ROOT / "validation/zte-misc-protected-signature.json").read_text())
    protected_zlog = json.loads((ROOT / "validation/zlog-protected-review/device-result.json").read_text())
    trials = {
        "cnss2": (
            json.loads((ROOT / "validation/cnss2-candidate.json").read_text()),
            json.loads((ROOT / "validation/cnss2-device-result.json").read_text()),
            json.loads((ROOT / "validation/cnss2-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-tmc": (
            json.loads((ROOT / "validation/coresight-tmc-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-tmc-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-tmc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_ctl": (
            json.loads((ROOT / "validation/rmnet-ctl-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet-ctl-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet-ctl-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "spcom": (
            json.loads((ROOT / "validation/spcom-qualcomm-candidate.json").read_text()),
            json.loads((ROOT / "validation/spcom-qualcomm-device-result.json").read_text()),
            json.loads((ROOT / "validation/spcom-qualcomm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qrtr-smd": (
            json.loads((ROOT / "validation/qrtr-smd-candidate.json").read_text()),
            json.loads((ROOT / "validation/qrtr-smd-device-result.json").read_text()),
            json.loads((ROOT / "validation/qrtr-smd-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_sdei": (
            json.loads((ROOT / "validation/qcom-sdei-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-sdei-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-sdei-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "ipanetm": (
            json.loads((ROOT / "validation/ipanetm-candidate.json").read_text()),
            json.loads((ROOT / "validation/ipanetm-device-result.json").read_text()),
            json.loads((ROOT / "validation/ipanetm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "debugcc-alor": (
            json.loads((ROOT / "validation/debugcc-alor-candidate.json").read_text()),
            json.loads((ROOT / "validation/debugcc-alor-device-result.json").read_text()),
            json.loads((ROOT / "validation/debugcc-alor-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "altmode-glink": (
            json.loads((ROOT / "validation/altmode-glink-candidate.json").read_text()),
            json.loads((ROOT / "validation/altmode-glink-device-result.json").read_text()),
            json.loads((ROOT / "validation/altmode-glink-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_q6v5_pas": (
            json.loads((ROOT / "validation/q6v5-pas-candidate.json").read_text()),
            json.loads((ROOT / "validation/q6v5-pas-device-result.json").read_text()),
            json.loads((ROOT / "validation/q6v5-pas-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rproc_qcom_common": (
            json.loads((ROOT / "validation/rproc-qcom-common-candidate.json").read_text()),
            json.loads((ROOT / "validation/rproc-qcom-common-device-result.json").read_text()),
            json.loads((ROOT / "validation/rproc-qcom-common-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_stats": (
            json.loads((ROOT / "validation/qcom-stats-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-stats-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-stats-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-msm-m31-eusb2": (
            json.loads((ROOT / "validation/phy-msm-m31-eusb2-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-msm-m31-eusb2-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-msm-m31-eusb2-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gh_panic_notifier": (
            json.loads((ROOT / "validation/gh-panic-notifier-candidate.json").read_text()),
            json.loads((ROOT / "validation/gh-panic-notifier-device-result.json").read_text()),
            json.loads((ROOT / "validation/gh-panic-notifier-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "dmesg_dumper": (
            json.loads((ROOT / "validation/dmesg-dumper-candidate.json").read_text()),
            json.loads((ROOT / "validation/dmesg-dumper-device-result.json").read_text()),
            json.loads((ROOT / "validation/dmesg-dumper-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd_core_dlkm": (
            json.loads((ROOT / "validation/wcd-core-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd-core-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd-core-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "usb_f_qdss": (
            json.loads((ROOT / "validation/usb-f-qdss-candidate.json").read_text()),
            json.loads((ROOT / "validation/usb-f-qdss-device-result.json").read_text()),
            json.loads((ROOT / "validation/usb-f-qdss-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "usb_f_gsi": (
            json.loads((ROOT / "validation/usb-f-gsi-candidate.json").read_text()),
            json.loads((ROOT / "validation/usb-f-gsi-device-result.json").read_text()),
            json.loads((ROOT / "validation/usb-f-gsi-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "ucsi_qti_glink": (
            json.loads((ROOT / "validation/ucsi-qti-glink-candidate.json").read_text()),
            json.loads((ROOT / "validation/ucsi-qti-glink-device-result.json").read_text()),
            json.loads((ROOT / "validation/ucsi-qti-glink-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "tz_log_dlkm": (
            json.loads((ROOT / "validation/tz-log-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/tz-log-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/tz-log-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "sysmon_subsystem_stats": (
            json.loads((ROOT / "validation/sysmon-subsystem-stats-candidate.json").read_text()),
            json.loads((ROOT / "validation/sysmon-subsystem-stats-device-result.json").read_text()),
            json.loads((ROOT / "validation/sysmon-subsystem-stats-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "sys_pm_vx": (
            json.loads((ROOT / "validation/sys-pm-vx-candidate.json").read_text()),
            json.loads((ROOT / "validation/sys-pm-vx-device-result.json").read_text()),
            json.loads((ROOT / "validation/sys-pm-vx-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "smmu_proxy_dlkm": (
            json.loads((ROOT / "validation/smmu-proxy-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/smmu-proxy-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/smmu-proxy-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "slc_perfmon": (
            json.loads((ROOT / "validation/slc-perfmon-candidate.json").read_text()),
            json.loads((ROOT / "validation/slc-perfmon-device-result.json").read_text()),
            json.loads((ROOT / "validation/slc-perfmon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_ptd_share": (
            json.loads((ROOT / "validation/qti-ptd-share-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-ptd-share-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-ptd-share-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_power_telemetry": (
            json.loads((ROOT / "validation/qti-power-telemetry-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-power-telemetry-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-power-telemetry-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_btl": (
            json.loads((ROOT / "validation/qti-btl-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-btl-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-btl-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qrtr-gunyah": (
            json.loads((ROOT / "validation/qrtr-gunyah-candidate.json").read_text()),
            json.loads((ROOT / "validation/qrtr-gunyah-device-result.json").read_text()),
            json.loads((ROOT / "validation/qrtr-gunyah-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_spss": (
            json.loads((ROOT / "validation/qcom-spss-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-spss-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-spss-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_lpm_monitor": (
            json.loads((ROOT / "validation/qcom-lpm-monitor-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-lpm-monitor-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-lpm-monitor-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_lpm": (
            json.loads((ROOT / "validation/qcom-lpm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-lpm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-lpm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_glink": (
            json.loads((ROOT / "validation/qcom-glink-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-glink-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-glink-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-spmi-adc5-gen3": (
            json.loads((ROOT / "validation/qcom-spmi-adc5-gen3-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-spmi-adc5-gen3-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-spmi-adc5-gen3-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcedev-mod_dlkm": (
            json.loads((ROOT / "validation/qcedev-mod-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcedev-mod-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcedev-mod-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_sysstats": (
            json.loads((ROOT / "validation/msm-sysstats-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-sysstats-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-sysstats-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_memshare": (
            json.loads((ROOT / "validation/msm-memshare-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-memshare-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-memshare-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_geni_serial": (
            json.loads((ROOT / "validation/msm-geni-serial-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-geni-serial-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-geni-serial-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mpam": (
            json.loads((ROOT / "validation/mpam-driver-candidate.json").read_text()),
            json.loads((ROOT / "validation/mpam-driver-device-result.json").read_text()),
            json.loads((ROOT / "validation/mpam-driver-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "hvc_gunyah": (
            json.loads((ROOT / "validation/hvc-gunyah-candidate.json").read_text()),
            json.loads((ROOT / "validation/hvc-gunyah-device-result.json").read_text()),
            json.loads((ROOT / "validation/hvc-gunyah-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "governor_msm_adreno_tz": (
            json.loads((ROOT / "validation/governor-msm-adreno-tz-candidate.json").read_text()),
            json.loads((ROOT / "validation/governor-msm-adreno-tz-device-result.json").read_text()),
            json.loads((ROOT / "validation/governor-msm-adreno-tz-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "glink_probe": (
            json.loads((ROOT / "validation/glink-probe-candidate.json").read_text()),
            json.loads((ROOT / "validation/glink-probe-device-result.json").read_text()),
            json.loads((ROOT / "validation/glink-probe-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gh_tlmm_vm_mem_access": (
            json.loads((ROOT / "validation/gh-tlmm-vm-mem-access-candidate.json").read_text()),
            json.loads((ROOT / "validation/gh-tlmm-vm-mem-access-device-result.json").read_text()),
            json.loads((ROOT / "validation/gh-tlmm-vm-mem-access-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cpuss_telemetry": (
            json.loads((ROOT / "validation/cpuss-telemetry-candidate.json").read_text()),
            json.loads((ROOT / "validation/cpuss-telemetry-device-result.json").read_text()),
            json.loads((ROOT / "validation/cpuss-telemetry-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cpucp_log": (
            json.loads((ROOT / "validation/cpucp-log-candidate.json").read_text()),
            json.loads((ROOT / "validation/cpucp-log-device-result.json").read_text()),
            json.loads((ROOT / "validation/cpucp-log-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-tpdm": (
            json.loads((ROOT / "validation/coresight-tpdm-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-tpdm-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-tpdm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "charger-ulog-glink": (
            json.loads((ROOT / "validation/charger-ulog-glink-candidate.json").read_text()),
            json.loads((ROOT / "validation/charger-ulog-glink-device-result.json").read_text()),
            json.loads((ROOT / "validation/charger-ulog-glink-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "bwmon": (
            json.loads((ROOT / "validation/bwmon-candidate.json").read_text()),
            json.loads((ROOT / "validation/bwmon-device-result.json").read_text()),
            json.loads((ROOT / "validation/bwmon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "btpower": (
            json.loads((ROOT / "validation/btpower-candidate.json").read_text()),
            json.loads((ROOT / "validation/btpower-device-result.json").read_text()),
            json.loads((ROOT / "validation/btpower-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "bcl_pmic5": (
            json.loads((ROOT / "validation/bcl-pmic5-candidate.json").read_text()),
            json.loads((ROOT / "validation/bcl-pmic5-device-result.json").read_text()),
            json.loads((ROOT / "validation/bcl-pmic5-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "bam_dma": (
            json.loads((ROOT / "validation/bam_dma-candidate.json").read_text()),
            json.loads((ROOT / "validation/bam_dma-device-result.json").read_text()),
            json.loads((ROOT / "validation/bam_dma-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_hw_fence": (
            json.loads((ROOT / "validation/msm-hw-fence-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-hw-fence-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-hw-fence-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "smp2p_sleepstate": (
            json.loads((ROOT / "validation/smp2p-sleepstate-candidate.json").read_text()),
            json.loads((ROOT / "validation/smp2p-sleepstate-device-result.json").read_text()),
            json.loads((ROOT / "validation/smp2p-sleepstate-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "spss_utils": (
            json.loads((ROOT / "validation/spss-utils-candidate.json").read_text()),
            json.loads((ROOT / "validation/spss-utils-device-result.json").read_text()),
            json.loads((ROOT / "validation/spss-utils-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_hfi_core": (
            json.loads((ROOT / "validation/msm-hfi-core-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-hfi-core-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-hfi-core-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "ipclite": (
            json.loads((ROOT / "validation/ipclite-candidate.json").read_text()),
            json.loads((ROOT / "validation/ipclite-device-result.json").read_text()),
            json.loads((ROOT / "validation/ipclite-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "aw882xx_dlkm": (
            json.loads((ROOT / "validation/aw882xx-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/aw882xx-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/aw882xx-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "btfm_slim_codec": (
            json.loads((ROOT / "validation/btfm-slim-codec-candidate.json").read_text()),
            json.loads((ROOT / "validation/btfm-slim-codec-device-result.json").read_text()),
            json.loads((ROOT / "validation/btfm-slim-codec-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "bt_fm_swr": (
            json.loads((ROOT / "validation/bt_fm_swr-candidate.json").read_text()),
            json.loads((ROOT / "validation/bt_fm_swr-device-result.json").read_text()),
            json.loads((ROOT / "validation/bt_fm_swr-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "btfmcodec": (
            json.loads((ROOT / "validation/btfmcodec-candidate.json").read_text()),
            json.loads((ROOT / "validation/btfmcodec-device-result.json").read_text()),
            json.loads((ROOT / "validation/btfmcodec-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "zsmalloc": (
            json.loads((ROOT / "validation/zsmalloc-candidate.json").read_text()),
            json.loads((ROOT / "validation/zsmalloc-device-result.json").read_text()),
            json.loads((ROOT / "validation/zsmalloc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "usb_f_cdev": (
            json.loads((ROOT / "validation/usb-f-cdev-candidate.json").read_text()),
            json.loads((ROOT / "validation/usb-f-cdev-device-result.json").read_text()),
            json.loads((ROOT / "validation/usb-f-cdev-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "usb_f_ccid": (
            json.loads((ROOT / "validation/usb-f-ccid-candidate.json").read_text()),
            json.loads((ROOT / "validation/usb-f-ccid-device-result.json").read_text()),
            json.loads((ROOT / "validation/usb-f-ccid-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "slimbus": (
            json.loads((ROOT / "validation/slimbus-candidate.json").read_text()),
            json.loads((ROOT / "validation/slimbus-device-result.json").read_text()),
            json.loads((ROOT / "validation/slimbus-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_core": (
            json.loads((ROOT / "validation/rmnet-core-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet-core-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet-core-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_battery_debug": (
            json.loads((ROOT / "validation/qti-battery-debug-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-battery-debug-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-battery-debug-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_amoled_ecm": (
            json.loads((ROOT / "validation/qti_amoled_ecm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti_amoled_ecm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti_amoled_ecm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qptf": (
            json.loads((ROOT / "validation/qptf-candidate.json").read_text()),
            json.loads((ROOT / "validation/qptf-device-result.json").read_text()),
            json.loads((ROOT / "validation/qptf-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_sysmon": (
            json.loads((ROOT / "validation/qcom-sysmon-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-sysmon-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-sysmon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_cache_allocation": (
            json.loads((ROOT / "validation/qcom-cache-allocation-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-cache-allocation-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-cache-allocation-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qce50_dlkm": (
            json.loads((ROOT / "validation/qce50-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qce50-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qce50-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "pmic-glink-debug": (
            json.loads((ROOT / "validation/pmic-glink-debug-candidate.json").read_text()),
            json.loads((ROOT / "validation/pmic-glink-debug-device-result.json").read_text()),
            json.loads((ROOT / "validation/pmic-glink-debug-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-qcom-qmp-combo": (
            json.loads((ROOT / "validation/phy-qcom-qmp-combo-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-qmp-combo-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-qmp-combo-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-qcom-m31-eusb2": (
            json.loads((ROOT / "validation/phy-qcom-m31-eusb2-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-m31-eusb2-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-m31-eusb2-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-msm-ssusb-qmp": (
            json.loads((ROOT / "validation/phy-msm-ssusb-qmp-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-msm-ssusb-qmp-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-msm-ssusb-qmp-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "pdr_interface": (
            json.loads((ROOT / "validation/pdr-interface-candidate.json").read_text()),
            json.loads((ROOT / "validation/pdr-interface-device-result.json").read_text()),
            json.loads((ROOT / "validation/pdr-interface-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lmh_stats": (
            json.loads((ROOT / "validation/lmh-stats-candidate.json").read_text()),
            json.loads((ROOT / "validation/lmh-stats-device-result.json").read_text()),
            json.loads((ROOT / "validation/lmh-stats-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gunyah_trace": (
            json.loads((ROOT / "validation/gunyah-trace-candidate.json").read_text()),
            json.loads((ROOT / "validation/gunyah-trace-device-result.json").read_text()),
            json.loads((ROOT / "validation/gunyah-trace-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-cti": (
            json.loads((ROOT / "validation/coresight-cti-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-cti-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-cti-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wlan_firmware_service": (
            json.loads((ROOT / "validation/wlan_firmware_service-candidate.json").read_text()),
            json.loads((ROOT / "validation/wlan_firmware_service-device-result.json").read_text()),
            json.loads((ROOT / "validation/wlan_firmware_service-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_pil_info": (
            json.loads((ROOT / "validation/qcom-pil-info-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-pil-info-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-pil-info-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "thermal_pause": (
            json.loads((ROOT / "validation/thermal-pause-candidate.json").read_text()),
            json.loads((ROOT / "validation/thermal-pause-device-result.json").read_text()),
            json.loads((ROOT / "validation/thermal-pause-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "spi-msm-geni": (
            json.loads((ROOT / "validation/spi-msm-geni-candidate.json").read_text()),
            json.loads((ROOT / "validation/spi-msm-geni-device-result.json").read_text()),
            json.loads((ROOT / "validation/spi-msm-geni-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "smp2p": (
            json.loads((ROOT / "validation/smp2p-candidate.json").read_text()),
            json.loads((ROOT / "validation/smp2p-device-result.json").read_text()),
            json.loads((ROOT / "validation/smp2p-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qsee_ipc_irq_bridge": (
            json.loads((ROOT / "validation/qsee-ipc-irq-bridge-candidate.json").read_text()),
            json.loads((ROOT / "validation/qsee-ipc-irq-bridge-device-result.json").read_text()),
            json.loads((ROOT / "validation/qsee-ipc-irq-bridge-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_va_minidump": (
            json.loads((ROOT / "validation/qcom-va-minidump-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-va-minidump-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-va-minidump-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_glink_smem": (
            json.loads((ROOT / "validation/qcom-glink-smem-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-glink-smem-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-glink-smem-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_performance": (
            json.loads((ROOT / "validation/msm-performance-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-performance-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-performance-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mpam_msc_slc": (
            json.loads((ROOT / "validation/mpam-msc-slc-candidate.json").read_text()),
            json.loads((ROOT / "validation/mpam-msc-slc-device-result.json").read_text()),
            json.loads((ROOT / "validation/mpam-msc-slc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "memlat": (
            json.loads((ROOT / "validation/memlat-candidate.json").read_text()),
            json.loads((ROOT / "validation/memlat-device-result.json").read_text()),
            json.loads((ROOT / "validation/memlat-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "glink_pkt": (
            json.loads((ROOT / "validation/glink-pkt-candidate.json").read_text()),
            json.loads((ROOT / "validation/glink-pkt-device-result.json").read_text()),
            json.loads((ROOT / "validation/glink-pkt-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gh_rm_booster": (
            json.loads((ROOT / "validation/gh-rm-booster-candidate.json").read_text()),
            json.loads((ROOT / "validation/gh-rm-booster-device-result.json").read_text()),
            json.loads((ROOT / "validation/gh-rm-booster-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gh_irq_lend": (
            json.loads((ROOT / "validation/gh-irq-lend-candidate.json").read_text()),
            json.loads((ROOT / "validation/gh-irq-lend-device-result.json").read_text()),
            json.loads((ROOT / "validation/gh-irq-lend-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "f_fs_ipc_log": (
            json.loads((ROOT / "validation/f-fs-ipc-log-candidate.json").read_text()),
            json.loads((ROOT / "validation/f-fs-ipc-log-device-result.json").read_text()),
            json.loads((ROOT / "validation/f-fs-ipc-log-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "eud": (
            json.loads((ROOT / "validation/eud-candidate.json").read_text()),
            json.loads((ROOT / "validation/eud-device-result.json").read_text()),
            json.loads((ROOT / "validation/eud-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "dcc_v2": (
            json.loads((ROOT / "validation/dcc-v2-candidate.json").read_text()),
            json.loads((ROOT / "validation/dcc-v2-device-result.json").read_text()),
            json.loads((ROOT / "validation/dcc-v2-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-uetm": (
            json.loads((ROOT / "validation/coresight-uetm-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-uetm-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-uetm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-tmc-sec": (
            json.loads((ROOT / "validation/coresight-tmc-sec-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-tmc-sec-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-tmc-sec-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "adsp_sleepmon": (
            json.loads((ROOT / "validation/adsp-sleepmon-candidate.json").read_text()),
            json.loads((ROOT / "validation/adsp-sleepmon-device-result.json").read_text()),
            json.loads((ROOT / "validation/adsp-sleepmon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "thermal_config": (
            json.loads((ROOT / "validation/thermal-config-candidate.json").read_text()),
            json.loads((ROOT / "validation/thermal-config-device-result.json").read_text()),
            json.loads((ROOT / "validation/thermal-config-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "spmi-pmic-arb-debug": (
            json.loads((ROOT / "validation/spmi-pmic-arb-debug-candidate.json").read_text()),
            json.loads((ROOT / "validation/spmi-pmic-arb-debug-device-result.json").read_text()),
            json.loads((ROOT / "validation/spmi-pmic-arb-debug-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "slc_mpam": (
            json.loads((ROOT / "validation/slc-mpam-candidate.json").read_text()),
            json.loads((ROOT / "validation/slc-mpam-device-result.json").read_text()),
            json.loads((ROOT / "validation/slc-mpam-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_ramdump": (
            json.loads((ROOT / "validation/qcom-ramdump-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-ramdump-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-ramdump-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_cpuss_sleep_stats_v4": (
            json.loads((ROOT / "validation/qcom-cpuss-sleep-stats-v4-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-cpuss-sleep-stats-v4-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-cpuss-sleep-stats-v4-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-vadc-common": (
            json.loads((ROOT / "validation/qcom-vadc-common-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-vadc-common-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-vadc-common-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-spmi-temp-alarm": (
            json.loads((ROOT / "validation/qcom-spmi-temp-alarm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-spmi-temp-alarm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-spmi-temp-alarm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "platform_mpam": (
            json.loads((ROOT / "validation/platform-mpam-candidate.json").read_text()),
            json.loads((ROOT / "validation/platform-mpam-device-result.json").read_text()),
            json.loads((ROOT / "validation/platform-mpam-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "pinctrl-spmi-gpio": (
            json.loads((ROOT / "validation/pinctrl-spmi-gpio-candidate.json").read_text()),
            json.loads((ROOT / "validation/pinctrl-spmi-gpio-device-result.json").read_text()),
            json.loads((ROOT / "validation/pinctrl-spmi-gpio-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-generic": (
            json.loads((ROOT / "validation/phy-generic-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-generic-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-generic-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "nb7vpq904m": (
            json.loads((ROOT / "validation/nb7vpq904m-candidate.json").read_text()),
            json.loads((ROOT / "validation/nb7vpq904m-device-result.json").read_text()),
            json.loads((ROOT / "validation/nb7vpq904m-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mpam_msc": (
            json.loads((ROOT / "validation/mpam-msc-candidate.json").read_text()),
            json.loads((ROOT / "validation/mpam-msc-device-result.json").read_text()),
            json.loads((ROOT / "validation/mpam-msc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mem-hooks": (
            json.loads((ROOT / "validation/mem-hooks-candidate.json").read_text()),
            json.loads((ROOT / "validation/mem-hooks-device-result.json").read_text()),
            json.loads((ROOT / "validation/mem-hooks-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lt9611uxc": (
            json.loads((ROOT / "validation/lt9611uxc-candidate.json").read_text()),
            json.loads((ROOT / "validation/lt9611uxc-device-result.json").read_text()),
            json.loads((ROOT / "validation/lt9611uxc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "leds-qcom-flash": (
            json.loads((ROOT / "validation/leds-qcom-flash-candidate.json").read_text()),
            json.loads((ROOT / "validation/leds-qcom-flash-device-result.json").read_text()),
            json.loads((ROOT / "validation/leds-qcom-flash-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "hung_task_enh": (
            json.loads((ROOT / "validation/hung-task-enh-candidate.json").read_text()),
            json.loads((ROOT / "validation/hung-task-enh-device-result.json").read_text()),
            json.loads((ROOT / "validation/hung-task-enh-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gh_ctrl": (
            json.loads((ROOT / "validation/gh-ctrl-candidate.json").read_text()),
            json.loads((ROOT / "validation/gh-ctrl-device-result.json").read_text()),
            json.loads((ROOT / "validation/gh-ctrl-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cpu_mpam": (
            json.loads((ROOT / "validation/cpu-mpam-candidate.json").read_text()),
            json.loads((ROOT / "validation/cpu-mpam-device-result.json").read_text()),
            json.loads((ROOT / "validation/cpu-mpam-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-trace-noc": (
            json.loads((ROOT / "validation/coresight-trace-noc-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-trace-noc-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-trace-noc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-tpda": (
            json.loads((ROOT / "validation/coresight-tpda-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-tpda-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-tpda-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-tgu": (
            json.loads((ROOT / "validation/coresight-tgu-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-tgu-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-tgu-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-stm": (
            json.loads((ROOT / "validation/coresight-stm-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-stm-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-stm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-replicator": (
            json.loads((ROOT / "validation/coresight-replicator-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-replicator-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-replicator-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-remote-etm": (
            json.loads((ROOT / "validation/coresight-remote-etm-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-remote-etm-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-remote-etm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-qmi": (
            json.loads((ROOT / "validation/coresight-qmi-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-qmi-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-qmi-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-funnel": (
            json.loads((ROOT / "validation/coresight-funnel-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-funnel-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-funnel-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-dummy": (
            json.loads((ROOT / "validation/coresight-dummy-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-dummy-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-dummy-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "coresight-csr": (
            json.loads((ROOT / "validation/coresight-csr-candidate.json").read_text()),
            json.loads((ROOT / "validation/coresight-csr-device-result.json").read_text()),
            json.loads((ROOT / "validation/coresight-csr-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "bcl_soc": (
            json.loads((ROOT / "validation/bcl-soc-candidate.json").read_text()),
            json.loads((ROOT / "validation/bcl-soc-device-result.json").read_text()),
            json.loads((ROOT / "validation/bcl-soc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wsa884x_dlkm": (
            json.loads((ROOT / "validation/wsa884x_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wsa884x_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wsa884x_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wsa883x_dlkm": (
            json.loads((ROOT / "validation/wsa883x_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wsa883x_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wsa883x_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd9xxx_dlkm": (
            json.loads((ROOT / "validation/wcd9xxx_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd9xxx_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd9xxx_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd939x_dlkm": (
            json.loads((ROOT / "validation/wcd939x_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd939x_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd939x_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd938x_dlkm": (
            json.loads((ROOT / "validation/wcd938x_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd938x_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd938x_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd9378_dlkm": (
            json.loads((ROOT / "validation/wcd9378_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd9378_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd9378_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "swr_haptics_dlkm": (
            json.loads((ROOT / "validation/swr_haptics_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/swr_haptics_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/swr_haptics_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "swr_dmic_dlkm": (
            json.loads((ROOT / "validation/swr-dmic-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/swr-dmic-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/swr-dmic-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "swr_dlkm": (
            json.loads((ROOT / "validation/swr-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/swr-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/swr-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "smem-mailbox": (
            json.loads((ROOT / "validation/smem-mailbox-candidate.json").read_text()),
            json.loads((ROOT / "validation/smem-mailbox-device-result.json").read_text()),
            json.loads((ROOT / "validation/smem-mailbox-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "simple_amp_dlkm": (
            json.loads((ROOT / "validation/simple_amp_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/simple_amp_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/simple_amp_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_shs": (
            json.loads((ROOT / "validation/rmnet_shs-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_shs-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_shs-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_aps": (
            json.loads((ROOT / "validation/rmnet_aps-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_aps-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_aps-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_qmi_sensor_v2": (
            json.loads((ROOT / "validation/qti-qmi-sensor-v2-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-qmi-sensor-v2-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-qmi-sensor-v2-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_qmi_cdev": (
            json.loads((ROOT / "validation/qti-qmi-cdev-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-qmi-cdev-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-qmi-cdev-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_cpufreq_cdev": (
            json.loads((ROOT / "validation/qti_cpufreq_cdev-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti_cpufreq_cdev-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti_cpufreq_cdev-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qrng_dlkm": (
            json.loads((ROOT / "validation/qrng-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qrng-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qrng-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qmp_dlkm": (
            json.loads((ROOT / "validation/qmp_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qmp_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qmp_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcrypto-msm_dlkm": (
            json.loads((ROOT / "validation/qcrypto-msm-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcrypto-msm-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcrypto-msm-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "q6_notifier_dlkm": (
            json.loads((ROOT / "validation/q6_notifier_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/q6_notifier_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/q6_notifier_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "pinctrl_lpi_dlkm": (
            json.loads((ROOT / "validation/pinctrl_lpi_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/pinctrl_lpi_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/pinctrl_lpi_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "pinctrl-spmi-mpp": (
            json.loads((ROOT / "validation/pinctrl-spmi-mpp-candidate.json").read_text()),
            json.loads((ROOT / "validation/pinctrl-spmi-mpp-device-result.json").read_text()),
            json.loads((ROOT / "validation/pinctrl-spmi-mpp-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-qcom-eusb2-repeater": (
            json.loads((ROOT / "validation/phy-qcom-eusb2-repeater-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-eusb2-repeater-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-eusb2-repeater-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_sharedmem": (
            json.loads((ROOT / "validation/msm_sharedmem-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm_sharedmem-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm_sharedmem-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm-mmrm": (
            json.loads((ROOT / "validation/msm-mmrm-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-mmrm-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-mmrm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "microdump_collector": (
            json.loads((ROOT / "validation/microdump-collector-candidate.json").read_text()),
            json.loads((ROOT / "validation/microdump-collector-device-result.json").read_text()),
            json.loads((ROOT / "validation/microdump-collector-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mhi_dev_satellite": (
            json.loads((ROOT / "validation/mhi-dev-satellite-candidate.json").read_text()),
            json.loads((ROOT / "validation/mhi-dev-satellite-device-result.json").read_text()),
            json.loads((ROOT / "validation/mhi-dev-satellite-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mem-offline": (
            json.loads((ROOT / "validation/mem-offline-candidate.json").read_text()),
            json.loads((ROOT / "validation/mem-offline-device-result.json").read_text()),
            json.loads((ROOT / "validation/mem-offline-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_cdc_wsa_macro_dlkm": (
            json.loads((ROOT / "validation/lpass_cdc_wsa_macro_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_wsa_macro_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_wsa_macro_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_cdc_wsa2_macro_dlkm": (
            json.loads((ROOT / "validation/lpass_cdc_wsa2_macro_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_wsa2_macro_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_wsa2_macro_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_cdc_va_macro_dlkm": (
            json.loads((ROOT / "validation/lpass_cdc_va_macro_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_va_macro_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_va_macro_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_cdc_tx_macro_dlkm": (
            json.loads((ROOT / "validation/lpass_cdc_tx_macro_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_tx_macro_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_tx_macro_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_cdc_dlkm": (
            json.loads((ROOT / "validation/lpass_cdc_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "hwmon": (
            json.loads((ROOT / "validation/hwmon-candidate.json").read_text()),
            json.loads((ROOT / "validation/hwmon-device-result.json").read_text()),
            json.loads((ROOT / "validation/hwmon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "hdmi_dlkm": (
            json.loads((ROOT / "validation/hdmi-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/hdmi-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/hdmi-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "gpr_dlkm": (
            json.loads((ROOT / "validation/gpr_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/gpr_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/gpr_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "repeater": (
            json.loads((ROOT / "validation/repeater-candidate.json").read_text()),
            json.loads((ROOT / "validation/repeater-device-result.json").read_text()),
            json.loads((ROOT / "validation/repeater-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "redriver": (
            json.loads((ROOT / "validation/redriver-candidate.json").read_text()),
            json.loads((ROOT / "validation/redriver-device-result.json").read_text()),
            json.loads((ROOT / "validation/redriver-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rdbg": (
            json.loads((ROOT / "validation/rdbg-candidate.json").read_text()),
            json.loads((ROOT / "validation/rdbg-device-result.json").read_text()),
            json.loads((ROOT / "validation/rdbg-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_thermal_vendor_hooks": (
            json.loads((ROOT / "validation/qti-thermal-vendor-hooks-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-thermal-vendor-hooks-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-thermal-vendor-hooks-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_dynamic_hw_trip": (
            json.loads((ROOT / "validation/qti-dynamic-hw-trip-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-dynamic-hw-trip-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-dynamic-hw-trip-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_devfreq_cdev": (
            json.loads((ROOT / "validation/qti-devfreq-cdev-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-devfreq-cdev-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-devfreq-cdev-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti-ocp-notifier": (
            json.loads((ROOT / "validation/qti-ocp-notifier-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-ocp-notifier-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-ocp-notifier-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti-glink-adc": (
            json.loads((ROOT / "validation/qti-glink-adc-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-glink-adc-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-glink-adc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti-fixed-regulator": (
            json.loads((ROOT / "validation/qti-fixed-regulator-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti-fixed-regulator-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti-fixed-regulator-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_voltage_adj": (
            json.loads((ROOT / "validation/qcom-voltage-adj-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-voltage-adj-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-voltage-adj-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_smd": (
            json.loads((ROOT / "validation/qcom-smd-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-smd-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-smd-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_glink_spss": (
            json.loads((ROOT / "validation/qcom_glink_spss-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom_glink_spss-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom_glink_spss-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_fdcvs": (
            json.loads((ROOT / "validation/qcom-fdcvs-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-fdcvs-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-fdcvs-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_edac": (
            json.loads((ROOT / "validation/qcom-edac-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-edac-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-edac-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-rng": (
            json.loads((ROOT / "validation/qcom-rng-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-rng-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-rng-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-pon": (
            json.loads((ROOT / "validation/qcom-pon-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-pon-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-pon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-i2c-pmic": (
            json.loads((ROOT / "validation/qcom-i2c-pmic-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-i2c-pmic-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-i2c-pmic-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-amoled-regulator": (
            json.loads((ROOT / "validation/qcom-amoled-regulator-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-amoled-regulator-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-amoled-regulator-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "phy-qcom-emu": (
            json.loads((ROOT / "validation/phy-qcom-emu-candidate.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-emu-device-result.json").read_text()),
            json.loads((ROOT / "validation/phy-qcom-emu-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "pcie-pdc": (
            json.loads((ROOT / "validation/pcie-pdc-candidate.json").read_text()),
            json.loads((ROOT / "validation/pcie-pdc-device-result.json").read_text()),
            json.loads((ROOT / "validation/pcie-pdc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "nvmem_qfprom": (
            json.loads((ROOT / "validation/nvmem_qfprom-candidate.json").read_text()),
            json.loads((ROOT / "validation/nvmem_qfprom-device-result.json").read_text()),
            json.loads((ROOT / "validation/nvmem_qfprom-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mbhc_dlkm": (
            json.loads((ROOT / "validation/mbhc_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/mbhc_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/mbhc_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "leds-qpnp-vibrator-ldo": (
            json.loads((ROOT / "validation/leds-qpnp-vibrator-ldo-candidate.json").read_text()),
            json.loads((ROOT / "validation/leds-qpnp-vibrator-ldo-device-result.json").read_text()),
            json.loads((ROOT / "validation/leds-qpnp-vibrator-ldo-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "ddr_cdev": (
            json.loads((ROOT / "validation/ddr-cdev-candidate.json").read_text()),
            json.loads((ROOT / "validation/ddr-cdev-device-result.json").read_text()),
            json.loads((ROOT / "validation/ddr-cdev-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cpu_hotplug": (
            json.loads((ROOT / "validation/cpu_hotplug-candidate.json").read_text()),
            json.loads((ROOT / "validation/cpu_hotplug-device-result.json").read_text()),
            json.loads((ROOT / "validation/cpu_hotplug-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "audio_pkt_dlkm": (
            json.loads((ROOT / "validation/audio_pkt_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/audio_pkt_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/audio_pkt_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd939x_slave_dlkm": (
            json.loads((ROOT / "validation/wcd939x-slave-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd939x-slave-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd939x-slave-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd938x_slave_dlkm": (
            json.loads((ROOT / "validation/wcd938x_slave_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd938x_slave_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd938x_slave_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "wcd9378_slave_dlkm": (
            json.loads((ROOT / "validation/wcd9378_slave_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/wcd9378_slave_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/wcd9378_slave_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "swr_ctrl_dlkm": (
            json.loads((ROOT / "validation/swr_ctrl_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/swr_ctrl_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/swr_ctrl_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "spf_core_dlkm": (
            json.loads((ROOT / "validation/spf_core_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/spf_core_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/spf_core_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_cdc_rx_macro_dlkm": (
            json.loads((ROOT / "validation/lpass_cdc_rx_macro_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_rx_macro_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_cdc_rx_macro_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "lpass_bt_swr_dlkm": (
            json.loads((ROOT / "validation/lpass_bt_swr_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/lpass_bt_swr_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/lpass_bt_swr_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cdsprm": (
            json.loads((ROOT / "validation/cdsprm-candidate.json").read_text()),
            json.loads((ROOT / "validation/cdsprm-device-result.json").read_text()),
            json.loads((ROOT / "validation/cdsprm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "audpkt_ion_dlkm": (
            json.loads((ROOT / "validation/audpkt_ion_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/audpkt_ion_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/audpkt_ion_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "audio_prm_dlkm": (
            json.loads((ROOT / "validation/audio_prm_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/audio_prm_dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/audio_prm_dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "adsp_loader_dlkm": (
            json.loads((ROOT / "validation/adsp-loader-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/adsp-loader-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/adsp-loader-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "tmecom-intf_dlkm": (
            json.loads((ROOT / "validation/tmecom-intf-candidate.json").read_text()),
            json.loads((ROOT / "validation/tmecom-intf-device-result.json").read_text()),
            json.loads((ROOT / "validation/tmecom-intf-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "llcc_heuristics": (
            json.loads((ROOT / "validation/llcc_heuristics-candidate.json").read_text()),
            json.loads((ROOT / "validation/llcc_heuristics-device-result.json").read_text()),
            json.loads((ROOT / "validation/llcc_heuristics-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qti_userspace_cdev": (
            json.loads((ROOT / "validation/qti_userspace_cdev-candidate.json").read_text()),
            json.loads((ROOT / "validation/qti_userspace_cdev-device-result.json").read_text()),
            json.loads((ROOT / "validation/qti_userspace_cdev-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_dynamic_ramoops": (
            json.loads((ROOT / "validation/qcom_dynamic_ramoops-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom_dynamic_ramoops-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom_dynamic_ramoops-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "leds-qcom-lpg": (
            json.loads((ROOT / "validation/leds-qcom-lpg-candidate.json").read_text()),
            json.loads((ROOT / "validation/leds-qcom-lpg-device-result.json").read_text()),
            json.loads((ROOT / "validation/leds-qcom-lpg-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_ext_display": (
            json.loads((ROOT / "validation/msm-ext-display-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-ext-display-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-ext-display-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qbt_handler": (
            json.loads((ROOT / "validation/qbt_handler-candidate.json").read_text()),
            json.loads((ROOT / "validation/qbt_handler-device-result.json").read_text()),
            json.loads((ROOT / "validation/qbt_handler-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "mhi_dev_uci": (
            json.loads((ROOT / "validation/mhi-dev-uci-candidate.json").read_text()),
            json.loads((ROOT / "validation/mhi-dev-uci-device-result.json").read_text()),
            json.loads((ROOT / "validation/mhi-dev-uci-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qrtr-mhi": (
            json.loads((ROOT / "validation/qrtr-mhi-candidate.json").read_text()),
            json.loads((ROOT / "validation/qrtr-mhi-device-result.json").read_text()),
            json.loads((ROOT / "validation/qrtr-mhi-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cnss_plat_ipc_qmi_svc": (
            json.loads((ROOT / "validation/cnss_plat_ipc_qmi_svc-candidate.json").read_text()),
            json.loads((ROOT / "validation/cnss_plat_ipc_qmi_svc-device-result.json").read_text()),
            json.loads((ROOT / "validation/cnss_plat_ipc_qmi_svc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_mem": (
            json.loads((ROOT / "validation/rmnet_mem-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_mem-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_mem-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_wlan": (
            json.loads((ROOT / "validation/rmnet_wlan-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_wlan-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_wlan-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_perf": (
            json.loads((ROOT / "validation/rmnet_perf-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_perf-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_perf-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_offload": (
            json.loads((ROOT / "validation/rmnet_offload-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_offload-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_offload-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cnss_utils": (
            json.loads((ROOT / "validation/cnss_utils-candidate.json").read_text()),
            json.loads((ROOT / "validation/cnss_utils-device-result.json").read_text()),
            json.loads((ROOT / "validation/cnss_utils-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_perf_tether": (
            json.loads((ROOT / "validation/rmnet_perf_tether-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_perf_tether-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_perf_tether-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "rmnet_sch": (
            json.loads((ROOT / "validation/rmnet_sch-candidate.json").read_text()),
            json.loads((ROOT / "validation/rmnet_sch-device-result.json").read_text()),
            json.loads((ROOT / "validation/rmnet_sch-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qmi_helpers": (
            json.loads((ROOT / "validation/qmi-helpers-candidate.json").read_text()),
            json.loads((ROOT / "validation/qmi-helpers-device-result.json").read_text()),
            json.loads((ROOT / "validation/qmi-helpers-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cnss_prealloc": (
            json.loads((ROOT / "validation/cnss_prealloc-candidate.json").read_text()),
            json.loads((ROOT / "validation/cnss_prealloc-device-result.json").read_text()),
            json.loads((ROOT / "validation/cnss_prealloc-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "governor_gpubw_mon": (
            json.loads((ROOT / "validation/governor-gpubw-mon-candidate.json").read_text()),
            json.loads((ROOT / "validation/governor-gpubw-mon-device-result.json").read_text()),
            json.loads((ROOT / "validation/governor-gpubw-mon-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "sync_fence": (
            json.loads((ROOT / "validation/sync-fence-candidate.json").read_text()),
            json.loads((ROOT / "validation/sync-fence-device-result.json").read_text()),
            json.loads((ROOT / "validation/sync-fence-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_pd_mapper": (
            json.loads((ROOT / "validation/qcom-pd-mapper-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-pd-mapper-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-pd-mapper-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "cnss_nl": (
            json.loads((ROOT / "validation/cnss_nl-candidate.json").read_text()),
            json.loads((ROOT / "validation/cnss_nl-device-result.json").read_text()),
            json.loads((ROOT / "validation/cnss_nl-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "sdca_registers_dlkm": (
            json.loads((ROOT / "validation/sdca-registers-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/sdca-registers-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/sdca-registers-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "snd_event_dlkm": (
            json.loads((ROOT / "validation/snd-event-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/snd-event-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/snd-event-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "q6_dlkm": (
            json.loads((ROOT / "validation/q6-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/q6-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/q6-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "panel_event_notifier": (
            json.loads((ROOT / "validation/panel-event-notifier-candidate.json").read_text()),
            json.loads((ROOT / "validation/panel-event-notifier-device-result.json").read_text()),
            json.loads((ROOT / "validation/panel-event-notifier-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "q6_pdr_dlkm": (
            json.loads((ROOT / "validation/q6-pdr-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/q6-pdr-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/q6-pdr-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "smartpa_stat_dlkm": (
            json.loads((ROOT / "validation/smartpa-stat-dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/smartpa-stat-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/smartpa-stat-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "governor_msm_adreno_ro": (
            json.loads((ROOT / "validation/governor-msm-adreno-ro-candidate.json").read_text()),
            json.loads((ROOT / "validation/governor-msm-adreno-ro-device-result.json").read_text()),
            json.loads((ROOT / "validation/governor-msm-adreno-ro-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "boot_stats": (
            json.loads((ROOT / "validation/boot-stats-candidate.json").read_text()),
            json.loads((ROOT / "validation/boot-stats-device-result.json").read_text()),
            json.loads((ROOT / "validation/boot-stats-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "msm_show_epoch": (
            json.loads((ROOT / "validation/msm-show-epoch-candidate.json").read_text()),
            json.loads((ROOT / "validation/msm-show-epoch-device-result.json").read_text()),
            json.loads((ROOT / "validation/msm-show-epoch-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "stm_console": (
            json.loads((ROOT / "validation/stm-console-candidate.json").read_text()),
            json.loads((ROOT / "validation/stm-console-device-result.json").read_text()),
            json.loads((ROOT / "validation/stm-console-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "stm_ftrace": (
            json.loads((ROOT / "validation/stm-ftrace-candidate.json").read_text()),
            json.loads((ROOT / "validation/stm-ftrace-device-result.json").read_text()),
            json.loads((ROOT / "validation/stm-ftrace-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "stm_heartbeat": (
            json.loads((ROOT / "validation/stm-heartbeat-candidate.json").read_text()),
            json.loads((ROOT / "validation/stm-heartbeat-device-result.json").read_text()),
            json.loads((ROOT / "validation/stm-heartbeat-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "stm_p_ost": (
            json.loads((ROOT / "validation/stm-p-ost-candidate.json").read_text()),
            json.loads((ROOT / "validation/stm-p-ost-device-result.json").read_text()),
            json.loads((ROOT / "validation/stm-p-ost-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "ledtrig-pattern": (
            json.loads((ROOT / "validation/ledtrig-pattern-candidate.json").read_text()),
            json.loads((ROOT / "validation/ledtrig-pattern-device-result.json").read_text()),
            json.loads((ROOT / "validation/ledtrig-pattern-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom_pdr_msg": (
            json.loads((ROOT / "validation/qcom-pdr-msg-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-pdr-msg-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-pdr-msg-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "stub_dlkm": (
            json.loads((ROOT / "validation/stub_dlkm-candidate.json").read_text()),
            json.loads((ROOT / "validation/stub-dlkm-device-result.json").read_text()),
            json.loads((ROOT / "validation/stub-dlkm-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "qcom-pmic-ecid": (
            json.loads((ROOT / "validation/qcom-pmic-ecid-managed-candidate.json").read_text()),
            json.loads((ROOT / "validation/qcom-pmic-ecid-managed-device-result.json").read_text()),
            json.loads((ROOT / "validation/qcom-pmic-ecid-managed-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "heap_mem_ext_v01": (
            json.loads((ROOT / "validation/heap_mem_ext_v01-candidate.json").read_text()),
            json.loads((ROOT / "validation/heap_mem_ext_v01-device-result.json").read_text()),
            json.loads((ROOT / "validation/heap_mem_ext_v01-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "reboot-mode": (
            json.loads((ROOT / "validation/reboot-mode-candidate.json").read_text()),
            json.loads((ROOT / "validation/reboot-mode-device-result.json").read_text()),
            json.loads((ROOT / "validation/reboot-mode-trial-images.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
        "zte_power_supply": (
            json.loads((ROOT / "validation/zte-power-supply-trial-signature.json").read_text()),
            json.loads((ROOT / "validation/zte-power-supply-device-result.json").read_text()),
            json.loads((ROOT / "validation/zte-power-supply-device-result.json").read_text())["candidate_build_id"],
            "candidate_signed_sha256"),
    }
    trials["qca_cld3_peach_v2"] = (
        json.loads((ROOT / "validation/qcacld3-chain-v10-build.json").read_text()),
        json.loads((ROOT / "validation/qcacld3-chain-v10-device-result.json").read_text()),
        json.loads((ROOT / "validation/qcacld3-chain-v10-build.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["pm_debug"] = (
        json.loads((ROOT / "validation/pm-debug-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/pm-debug-device-result.json").read_text()),
        json.loads((ROOT / "validation/pm-debug-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["gpio_keys_nubia"] = (
        json.loads((ROOT / "validation/gpio-keys-nubia-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/gpio-keys-nubia-device-result.json").read_text()),
        json.loads((ROOT / "validation/gpio-keys-nubia-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["qpace_drv"] = (
        json.loads((ROOT / "validation/qpace-drv-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/qpace-drv-device-result.json").read_text()),
        json.loads((ROOT / "validation/qpace-drv-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["nubia_hw_version"] = (
        json.loads((ROOT / "validation/nubia-hw-version-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/nubia-hw-version-device-result.json").read_text()),
        json.loads((ROOT / "validation/nubia-hw-version-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["soc_fan"] = (
        json.loads((ROOT / "validation/soc-fan-signed-owned.json").read_text()),
        json.loads((ROOT / "validation/soc-fan-device-result.json").read_text()),
        json.loads((ROOT / "validation/soc-fan-signed-owned.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["wcd_usbss_i2c"] = (
        json.loads((ROOT / "validation/wcd-usbss-i2c-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/wcd-usbss-i2c-device-result.json").read_text()),
        json.loads((ROOT / "validation/wcd-usbss-i2c-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["pm8941-pwrkey"] = (
        json.loads((ROOT / "validation/pm8941-pwrkey-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/pm8941-pwrkey-device-result.json").read_text()),
        json.loads((ROOT / "validation/pm8941-pwrkey-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["st54jnfc"] = (
        json.loads((ROOT / "validation/st54jnfc-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/st54jnfc-device-result.json").read_text()),
        json.loads((ROOT / "validation/st54jnfc-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["snd-usb-audio-qmi"] = (
        json.loads((ROOT / "validation/snd-usb-audio-qmi-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/snd-usb-audio-qmi-device-result.json").read_text()),
        json.loads((ROOT / "validation/snd-usb-audio-qmi-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["msm_show_resume_irq"] = (
        json.loads((ROOT / "validation/msm-show-resume-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/msm-show-resume-device-result.json").read_text()),
        json.loads((ROOT / "validation/msm-show-resume-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["coresight"] = (
        json.loads((ROOT / "validation/coresight-core-candidate.json").read_text()),
        json.loads((ROOT / "validation/coresight-core-device-result.json").read_text()),
        json.loads((ROOT / "validation/coresight-core-candidate.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["gsim"] = (
        json.loads((ROOT / "validation/gsim-trial-images.json").read_text()),
        json.loads((ROOT / "validation/gsim-device-result.json").read_text()),
        json.loads((ROOT / "validation/gsim-trial-images.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["sps_drv"] = (
        json.loads((ROOT / "validation/sps-drv-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/sps-drv-device-result.json").read_text()),
        json.loads((ROOT / "validation/sps-drv-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["slim-qcom-ngd-ctrl"] = (
        json.loads((ROOT / "validation/slim-ngd-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/slim-ngd-device-result.json").read_text()),
        json.loads((ROOT / "validation/slim-ngd-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["hdcp_qseecom_dlkm"] = (
        json.loads((ROOT / "validation/hdcp-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/hdcp-device-result.json").read_text()),
        json.loads((ROOT / "validation/hdcp-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["i3c-master-msm-geni"] = (
        json.loads((ROOT / "validation/i3c-master-signed-review.json").read_text()),
        json.loads((ROOT / "validation/i3c-master-device-result.json").read_text()),
        json.loads((ROOT / "validation/i3c-master-signed-review.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    trials["radio-i2c-rtc6226-qca"] = (
        json.loads((ROOT / "validation/radio-rtc6226-signed-trial.json").read_text()),
        json.loads((ROOT / "validation/radio-rtc6226-device-result.json").read_text()),
        json.loads((ROOT / "validation/radio-rtc6226-signed-trial.json").read_text())["candidate_build_id"],
        "candidate_signed_sha256",
    )
    loaded = data["loaded_modules"]
    hashes = data["vendor_module_sha256"]
    statuses = Counter()
    table = []
    candidates = []
    for row in rows:
        file = row["file"]
        name = file.removesuffix(".ko")
        state = loaded.get(norm(name))
        same = hashes[file] == row["sha256"]
        sensor_match = (name == signed["driver"] and hashes[file] == signed["module_sha256"]
                        and data["sensor_srcversion"] == signed["srcversion"]
                        and signed["signature_verified_offline"])
        imem_match = (name == imem["driver"] and hashes[file] == imem["module_sha256"]
                      and data.get("imem_build_id") == imem["module_build_id"]
                      and imem["signature_verified_with_project_certificate"])
        zlog_match = (name == zlog["driver"] and hashes[file] == zlog["module_sha256"]
                      and data.get("zlog_build_id") == zlog["module_build_id"]
                      and zlog["signature_verified_with_project_certificate"])
        stats_match = (name == stats["driver"] and hashes[file] == stats["module_sha256"]
                       and data.get("stats_build_id") == stats["module_build_id"]
                       and stats["signature_verified_with_project_certificate"])
        common_match = (name == common["driver"] and hashes[file] == common["module_sha256"]
                        and data.get("zlog_common_build_id") == common["module_build_id"]
                        and common["signature_verified_with_project_certificate"])
        ir_match = (name == ir["driver"] and hashes[file] == ir["module_sha256"]
                    and data.get("zte_ir_build_id") == ir["module_build_id"]
                    and ir["signature_verified_with_project_certificate"])
        led_match = (name == led["driver"] and hashes[file] == led["candidate"]["module_sha256"]
                     and data.get("zte_led_build_id") == led["candidate"]["build_id"]
                     and led["checks"]["cms_verified"]
                     and deployment["device_checks"]["build_id"] == led["candidate"]["build_id"]
                     and deployment["deployment"]["device_module_cms_verified_with_project_certificate"])
        record = protected["modules"].get(name)
        protected_match = (record is not None and protected["cms_verified"]
                           and hashes[file] == record["signed_sha256"]
                           and record["srcversion"]
                           and data.get("protected_srcversions", {}).get(name) == record["srcversion"])
        zlog_record = protected_zlog["modules"].get(name)
        protected_zlog_match = (
            zlog_record is not None and protected_zlog["status"] == "PASS_SCOPED"
            and protected_zlog["cms_verified"] and hashes[file] == zlog_record["signed_sha256"]
            and data.get("protected_zlog_versions", {}).get(name) == protected_zlog["version"]
        )
        trial_match = False
        if name in trials:
            audit, result, build_id, hash_key = trials[name]
            trial_match = (result["status"] in ("PASS", "PASS_IDENTITY_AND_REGISTRATION", "PASS_BOOT_IDENTITY", "PASS_BOOT_IDENTITY_AND_EVENTS", "PASS_BOOT_AND_IDENTITY", "PASS_BOOT_IDENTITY_AND_REGISTRATION", "PASS_BOOT_IDENTITY_AND_ATTRIBUTES", "PASS_BOOT_IDENTITY_AND_BINDING")
                           and hashes[file] == audit[hash_key]
                           and data.get("trial_build_ids", {}).get(norm(name)) == build_id
                           and audit.get("cms_verified", audit.get("cms_verified_locally", audit.get("signature_verified", False))))
        inactive_match = False
        if name == "ipclite_test" and (ROOT / "validation/ipclite-test-device-result.json").exists():
            installed = json.loads((ROOT / "validation/ipclite-test-device-result.json").read_text())
            inactive_match = (not state and installed.get("status") == "PASS"
                              and installed.get("loaded") is False
                              and hashes[file] == installed.get("candidate_file_sha256"))
        if name == "icnss2" and (ROOT / "validation/icnss2-device-result.json").exists():
            installed = json.loads((ROOT / "validation/icnss2-device-result.json").read_text())
            inactive_match = (not state and installed.get("status") == "PASS"
                              and installed.get("loaded") is False
                              and hashes[file] == installed.get("candidate_file_sha256"))
        if inactive_match:
            key = "installed_inactive"
        elif state == "Live" and (led_match or sensor_match or imem_match or zlog_match or stats_match or common_match or ir_match or protected_match or protected_zlog_match or trial_match):
            key = "coding"
        elif not same:
            key = "changed"
        elif state == "Live":
            key = "original_live"
        elif state:
            key = "other_state"
        else:
            key = "not_listed"
        statuses[key] += 1
        source = row["source"]
        link = f"[{name}](../{source}/)" if source != "?" else f"`{name}`"
        labels = {
            "coding": "🟢 Coding-BR · ativo / live",
            "installed_inactive": "🟡 Coding-BR · instalado, não carregado / installed, not loaded",
            "changed": "🟠 Arquivo diferente / changed file",
            "original_live": "🔵 Original · ativo / live",
            "other_state": "🟠 Estado transitório / other state",
            "not_listed": "⚪ Não listado / not listed",
        }
        candidate = ("Parcial / partial" if row["reconstruction"] == "partial"
                     else "Fonte candidata / candidate" if source != "?" else "—")
        if record is not None:
            link = f"[{name}](../variants/protected/{name}/)"
            candidate = "[Ensaio de integração / Integration trial](../docs/zte-misc-device-result.md)"
        if zlog_record is not None:
            link = f"[{name}](../variants/protected/{name}/)"
            candidate = "[Boot e teste funcional limitado / Boot and scoped functional test](../docs/zlog-protected-device-trial.md)"
        if name == "coresight":
            link = "[coresight](../drivers/coresight/)"
            candidate = ("[Boot, identidade e 16 dependentes / Boot, identity and 16 consumers](../docs/coresight-core-preflight.md)"
                         if trial_match and state == "Live" else
                         "[Pré-verificação offline / Offline preflight](../docs/coresight-core-preflight.md)")
        if name == "gsim":
            link = "[gsim](../drivers/gsim/)"
            candidate = ("[Boot, identidade, vínculo e rede Wi-Fi / Boot, identity, binding and Wi-Fi](../docs/gsim-device-preflight.md)"
                         if trial_match and state == "Live" else
                         "[Ensaio preparado / Trial prepared](../docs/gsim-device-preflight.md)")
        if name == "sps_drv":
            link = "[sps_drv](../drivers/sps_drv/)"
            candidate = ("[Boot, vínculo e teste AES / Boot, binding and AES test](../docs/sps-drv-device-preflight.md)"
                         if trial_match and state == "Live" else
                         "[Revisão offline / Offline review](../docs/sps-drv-device-preflight.md)")
        if name == "slim-qcom-ngd-ctrl":
            link = "[slim-qcom-ngd-ctrl](../drivers/slim_qcom_ngd_ctrl/)"
            candidate = ("[Boot e registro, sem controlador vinculado / Boot and registration, no controller bound](../docs/slim-ngd-trial.md)"
                         if trial_match and state == "Live" else
                         "[Revisão offline / Offline review](../docs/slim-ngd-trial.md)")
        if name == "hdcp_qseecom_dlkm":
            link = "[hdcp_qseecom_dlkm](../drivers/hdcp_qseecom_dlkm/)"
            candidate = ("[Boot, vínculo e tela comum / Boot, consumer and ordinary screen](../docs/hdcp-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Revisão offline / Offline review](../docs/hdcp-device-trial.md)")
        if name == "i3c-master-msm-geni":
            link = "[i3c-master-msm-geni](../variants/oneplus-reference/i3c-master-msm-geni/)"
            candidate = "[Boot e registro, sem controlador vinculado / Boot and registration, no controller bound](../docs/i3c-master-review.md)"
        if name == "radio-i2c-rtc6226-qca":
            link = "[radio-i2c-rtc6226-qca](../drivers/radio-i2c-rtc6226-qca/)"
            candidate = "[Boot e registro, sem sintonizador vinculado / Boot and registration, no tuner bound](../docs/radio-rtc6226-trial.md)"
        if name == "soc_fan":
            link = "[soc_fan](../drivers/soc_fan/)"
            candidate = "[Boot, vínculo e rotação confirmada pelo usuário / Boot, binding and user-confirmed rotation](../docs/soc-fan-owned-trial.md)"
        if name == "wcd_usbss_i2c":
            link = "[wcd_usbss_i2c](../drivers/wcd-usbss-i2c/)"
            candidate = "[Boot, identidade e vínculo / Boot, identity and binding](../docs/wcd-usbss-i2c-device-trial.md)"
        if name == "pm8941-pwrkey":
            link = "[pm8941-pwrkey](../drivers/pm8941_pwrkey/)"
            candidate = "[Boot, vínculos e tecla / Boot, bindings and key](../docs/pm8941-pwrkey-device-trial.md)"
        if name == "st54jnfc":
            link = "[st54jnfc](../drivers/st54jnfc/full/)"
            candidate = "[Boot, identidade e vínculo / Boot, identity and binding](../docs/st54jnfc-device-trial.md)"
        if name == "snd-usb-audio-qmi":
            link = "[snd-usb-audio-qmi](../drivers/snd-usb-audio-qmi-core/)"
            candidate = "[Boot, identidade e vínculo / Boot, identity and binding](../docs/snd-usb-audio-qmi-device-trial.md)"
        if name == "msm_show_resume_irq":
            link = "[msm_show_resume_irq](../drivers/msm_show_resume_irq/)"
            candidate = "[Boot, identidade e registro / Boot, identity and registration](../docs/msm-show-resume-device-trial.md)"
        if name == "nubia_hw_version":
            link = "[nubia_hw_version](../drivers/nubia_hw_version/)"
            candidate = "[Boot, identidade e atributos / Boot, identity and attributes](../docs/nubia-hw-version-device-trial.md)"
        if name == "qpace_drv":
            link = "[qpace_drv](../drivers/qpace-drv/)"
            candidate = "[Boot, identidade e vínculo / Boot, identity and binding](../docs/qpace-drv-device-trial.md)"
        if name == "gpio_keys_nubia":
            link = "[gpio_keys_nubia](../drivers/gpio_keys_nubia/)"
            candidate = "[Boot, identidade e chave Game Space / Boot, identity and Game Space switch](../docs/gpio-keys-nubia-device-trial.md)"
        if name == "pm_debug":
            link = "[pm_debug](../drivers/pm_debug/)"
            candidate = "[Boot, identidade e leitura / Boot, identity and reads](../docs/pm-debug-device-trial.md)"
        if name == "qca_cld3_peach_v2":
            link = "[qca_cld3_peach_v2](../docs/qcacld3-chain-mask-v10.md)"
            candidate = "[Boot, identidade e Wi-Fi / Boot, identity and Wi-Fi](../docs/qcacld3-chain-mask-v10.md)"
        if name == "msm_show_epoch":
            link = "[msm_show_epoch](../drivers/msm_show_epoch/)"
            candidate = "[Boot e identidade / Boot and identity](../docs/msm-show-epoch-device-trial.md)"
        if name == "stm_console":
            link = "[stm_console](../drivers/stm_console/)"
            candidate = "[Boot e identidade / Boot and identity](../docs/stm-console-device-trial.md)"
        if name == "stm_ftrace":
            link = "[stm_ftrace](../drivers/stm_ftrace/)"
            candidate = "[Boot e identidade / Boot and identity](../docs/stm-ftrace-device-trial.md)"
        if name == "stm_heartbeat":
            link = "[stm_heartbeat](../drivers/stm_heartbeat/)"
            candidate = "[Boot e identidade / Boot and identity](../docs/stm-heartbeat-device-trial.md)"
        if name == "stm_p_ost":
            link = "[stm_p_ost](../drivers/stm_p_ost/)"
            candidate = "[Boot e identidade / Boot and identity](../docs/stm-p-ost-device-trial.md)"
        if name == "ledtrig-pattern":
            link = "[ledtrig-pattern](../drivers/ledtrig_pattern/)"
            candidate = "[Boot, identidade e registro / Boot, identity and registration](../docs/ledtrig-pattern-device-trial.md)"
        if name == "qcom_pdr_msg":
            link = "[qcom_pdr_msg](../drivers/qcom_pdr_msg/)"
            candidate = "[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pdr-msg-device-trial.md)"
        if name == "stub_dlkm":
            link = "[stub_dlkm](../drivers/stub_dlkm/)"
            candidate = "[Boot, identidade e ALSA / Boot, identity and ALSA](../docs/stub-dlkm-device-trial.md)"
        if name == "qcom-pmic-ecid":
            link = "[qcom-pmic-ecid](../variants/managed/qcom-pmic-ecid/)"
            candidate = "[Boot, identidade e atributos / Boot, identity and attributes](../docs/qcom-pmic-ecid-managed-device-trial.md)"
        if name == "heap_mem_ext_v01":
            link = "[heap_mem_ext_v01](../drivers/heap_mem_ext_v01/)"
            candidate = "[Boot, identidade e consumidor / Boot, identity and consumer](../docs/heap-mem-ext-v01-device-trial.md)"
        if name == "reboot-mode":
            link = "[reboot-mode](../drivers/reboot_mode/)"
            candidate = "[Boot e identidade / Boot and identity](../docs/reboot-mode-device-trial.md)"
        if name == "boot_stats":
            link = "[boot_stats](../drivers/boot_stats/)"
            candidate = "[Ensaio físico / Physical trial](../docs/boot-stats-device-trial.md)"
        if name == "zte_power_supply":
            link = "[zte_power_supply](../variants/u30-reference/zte_power_supply/)"
            candidate = "[Ensaio físico / Physical trial](../docs/zte-power-supply-device-trial.md)"
        if name == "zte_tpd":
            candidate = "[Reconstrução parcial / Partial reconstruction](../docs/zte-tpd-reconstruction.md) · [Identidade no aparelho / Device identity](../validation/zte-tpd-device-readonly-20270101.json)"
        if name == "zte_led":
            candidate = "[Imagem corrigida verificada, ensaio pendente / corrected image verified, device trial pending](../docs/zte-led-wake-image.md)"
        if led_match and state == "Live":
            candidate = "[Vínculo e configurações observados / binding and configuration observed](../docs/zte-led-deployment-v2.md)"
        if ir_match:
            candidate = "[Vínculo e controle testados / binding and control tested](../docs/zte-ir-deployment.md)"
        offline_reports = {
            "qcom-rng": "qcom-rng",
            "governor_gpubw_mon": "governor-gpubw-mon",
            "msm_ext_display": "msm-ext-display",
            "btfm_slim_codec": "btfm-slim-codec",
            "btpower": "btpower",
            "qcom_pd_mapper": "qcom-pd-mapper",
            "leds-qcom-lpg": "leds-qcom-lpg",
            "qcom_edac": "qcom-edac",
            "qcom_voltage_adj": "qcom-voltage-adj",
            "qti_dynamic_hw_trip": "qti-dynamic-hw-trip",
            "tmecom-intf_dlkm": "tmecom-intf",
            "governor_msm_adreno_tz": "governor-msm-adreno-tz",
            "phy-qcom-eusb2-repeater": "phy-qcom-eusb2-repeater",
            "phy-generic": "phy-generic",
        }
        if name in offline_reports:
            report = offline_reports[name]
            if source == "?" and (ROOT / "drivers" / norm(name)).is_dir():
                source = f"drivers/{norm(name)}"
                link = f"[{name}](../{source}/)"
            candidate = f"[Candidato offline, ensaio pendente / Offline candidate, trial pending](../docs/{report}-reconstruction.md)"
        if name == "governor_msm_adreno_ro":
            link = "[governor_msm_adreno_ro](../drivers/governor_msm_adreno_ro/)"
            candidate = ("[Boot e identidade / Boot and identity](../docs/governor-msm-adreno-ro-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada, ensaio pendente / Image verified, trial pending](../docs/governor-msm-adreno-ro-image-preflight.md)")
        if name == "smartpa_stat_dlkm":
            link = "[smartpa_stat_dlkm](../drivers/smartpa_stat_dlkm/)"
            candidate = ("[Boot, identidade e status / Boot, identity and status](../docs/smartpa-stat-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada, ensaio pendente / Image verified, trial pending](../docs/smartpa-stat-dlkm-image-preflight.md)")
        if name == "q6_pdr_dlkm":
            link = "[q6_pdr_dlkm](../drivers/q6_pdr_dlkm/)"
            candidate = ("[Boot, identidade e dependente / Boot, identity and consumer](../docs/q6-pdr-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada, ensaio pendente / Image verified, trial pending](../docs/q6-pdr-dlkm-image-preflight.md)")
        if name == "panel_event_notifier":
            link = "[panel_event_notifier](../drivers/panel_event_notifier/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/panel-event-notifier-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/panel-event-notifier-image-preflight.md)")
        if name == "q6_dlkm":
            link = "[q6_dlkm](../drivers/q6_dlkm/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/q6-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/q6-dlkm-image-preflight.md)")
        if name == "snd_event_dlkm":
            link = "[snd_event_dlkm](../drivers/snd_event_dlkm/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/snd-event-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/snd-event-dlkm-image-preflight.md)")
        if name == "sdca_registers_dlkm":
            link = "[sdca_registers_dlkm](../drivers/sdca_registers_dlkm/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/sdca-registers-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/sdca-registers-dlkm-image-preflight.md)")
        if name == "cnss_nl":
            link = "[cnss_nl](../drivers/cnss_nl/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_nl-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cnss_nl-image-preflight.md)")
        if name == "qcom_pd_mapper":
            link = "[qcom_pd_mapper](../drivers/qcom_pd_mapper/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pd-mapper-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-pd-mapper-image-preflight.md)")
        if name == "sync_fence":
            link = "[sync_fence](../drivers/sync_fence/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/sync-fence-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/sync-fence-image-preflight.md)")
        if name == "governor_gpubw_mon":
            link = "[governor_gpubw_mon](../drivers/governor_gpubw_mon/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/governor-gpubw-mon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/governor-gpubw-mon-image-preflight.md)")
        if name == "cnss_prealloc":
            link = "[cnss_prealloc](../drivers/cnss_prealloc/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_prealloc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cnss_prealloc-image-preflight.md)")
        if name == "qmi_helpers":
            link = "[qmi_helpers](../drivers/qmi-helpers/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qmi-helpers-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qmi-helpers-image-preflight.md)")
        if name == "rmnet_sch":
            link = "[rmnet_sch](../drivers/rmnet_sch/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_sch-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_sch-image-preflight.md)")
        if name == "rmnet_perf_tether":
            link = "[rmnet_perf_tether](../drivers/rmnet_perf_tether/)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_perf_tether-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_perf_tether-image-preflight.md)")
        if name == "cnss_utils":
            link = "[cnss_utils](../docs/cnss-utils-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_utils-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cnss_utils-image-preflight.md)")
        if name == "rmnet_offload":
            link = "[rmnet_offload](../docs/rmnet-offload-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_offload-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_offload-image-preflight.md)")
        if name == "rmnet_perf":
            link = "[rmnet_perf](../docs/rmnet-perf-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_perf-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_perf-image-preflight.md)")
        if name == "rmnet_wlan":
            link = "[rmnet_wlan](../docs/rmnet-wlan-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_wlan-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_wlan-image-preflight.md)")
        if name == "rmnet_mem":
            link = "[rmnet_mem](../docs/rmnet-mem-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_mem-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_mem-image-preflight.md)")
        if name == "cnss_plat_ipc_qmi_svc":
            link = "[cnss_plat_ipc_qmi_svc](../docs/cnss-plat-ipc-qmi-svc-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_plat_ipc_qmi_svc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cnss_plat_ipc_qmi_svc-image-preflight.md)")
        if name == "qrtr-mhi":
            link = "[qrtr-mhi](../docs/qrtr-mhi-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrtr-mhi-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qrtr-mhi-image-preflight.md)")
        if name == "mhi_dev_uci":
            link = "[mhi_dev_uci](../docs/mhi-dev-uci-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mhi-dev-uci-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mhi-dev-uci-image-preflight.md)")
        if name == "qbt_handler":
            link = "[qbt_handler](../docs/qbt-handler-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qbt_handler-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qbt_handler-image-preflight.md)")
        if name == "msm_ext_display":
            link = "[msm_ext_display](../docs/msm-ext-display-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-ext-display-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-ext-display-image-preflight.md)")
        if name == "leds-qcom-lpg":
            link = "[leds-qcom-lpg](../docs/leds-qcom-lpg-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qcom-lpg-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/leds-qcom-lpg-image-preflight.md)")
        if name == "qcom_dynamic_ramoops":
            link = "[qcom_dynamic_ramoops](../docs/qcom-dynamic-ramoops-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom_dynamic_ramoops-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom_dynamic_ramoops-image-preflight.md)")
        if name == "qti_userspace_cdev":
            link = "[qti_userspace_cdev](../docs/qti-userspace-cdev-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti_userspace_cdev-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti_userspace_cdev-image-preflight.md)")
        if name == "llcc_heuristics":
            link = "[llcc_heuristics](../docs/llcc-heuristics-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/llcc_heuristics-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/llcc_heuristics-image-preflight.md)")
        if name == "tmecom-intf_dlkm":
            link = "[tmecom-intf_dlkm](../docs/tmecom-intf-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/tmecom-intf-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/tmecom-intf-image-preflight.md)")
        if name == "adsp_loader_dlkm":
            link = "[adsp_loader_dlkm](../docs/adsp-loader-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/adsp-loader-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/adsp-loader-dlkm-image-preflight.md)")
        if name == "audio_prm_dlkm":
            link = "[audio_prm_dlkm](../docs/audio-prm-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/audio_prm_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/audio_prm_dlkm-image-preflight.md)")
        if name == "audpkt_ion_dlkm":
            link = "[audpkt_ion_dlkm](../docs/audpkt-ion-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/audpkt_ion_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/audpkt_ion_dlkm-image-preflight.md)")
        if name == "cdsprm":
            link = "[cdsprm](../docs/cdsprm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cdsprm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cdsprm-image-preflight.md)")
        if name == "lpass_bt_swr_dlkm":
            link = "[lpass_bt_swr_dlkm](../docs/lpass-bt-swr-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_bt_swr_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_bt_swr_dlkm-image-preflight.md)")
        if name == "lpass_cdc_rx_macro_dlkm":
            link = "[lpass_cdc_rx_macro_dlkm](../docs/lpass-cdc-rx-macro-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_rx_macro_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_cdc_rx_macro_dlkm-image-preflight.md)")
        if name == "spf_core_dlkm":
            link = "[spf_core_dlkm](../docs/spf-core-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/spf_core_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/spf_core_dlkm-image-preflight.md)")
        if name == "swr_ctrl_dlkm":
            link = "[swr_ctrl_dlkm](../docs/swr-ctrl-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr_ctrl_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/swr_ctrl_dlkm-image-preflight.md)")
        if name == "wcd9378_slave_dlkm":
            link = "[wcd9378_slave_dlkm](../docs/wcd9378-slave-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd9378_slave_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd9378_slave_dlkm-image-preflight.md)")
        if name == "wcd938x_slave_dlkm":
            link = "[wcd938x_slave_dlkm](../docs/wcd938x-slave-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd938x_slave_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd938x_slave_dlkm-image-preflight.md)")
        if name == "wcd939x_slave_dlkm":
            link = "[wcd939x_slave_dlkm](../docs/wcd939x-slave-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd939x-slave-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd939x-slave-dlkm-image-preflight.md)")
        if name == "audio_pkt_dlkm":
            link = "[audio_pkt_dlkm](../docs/audio-pkt-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/audio_pkt_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/audio_pkt_dlkm-image-preflight.md)")
        if name == "cpu_hotplug":
            link = "[cpu_hotplug](../docs/cpu-hotplug-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpu_hotplug-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cpu_hotplug-image-preflight.md)")
        if name == "ddr_cdev":
            link = "[ddr_cdev](../docs/ddr-cdev-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/ddr-cdev-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/ddr-cdev-image-preflight.md)")
        if name == "leds-qpnp-vibrator-ldo":
            link = "[leds-qpnp-vibrator-ldo](../docs/leds-qpnp-vibrator-ldo-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qpnp-vibrator-ldo-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/leds-qpnp-vibrator-ldo-image-preflight.md)")
        if name == "mbhc_dlkm":
            link = "[mbhc_dlkm](../docs/mbhc-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mbhc_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mbhc_dlkm-image-preflight.md)")
        if name == "nvmem_qfprom":
            link = "[nvmem_qfprom](../docs/nvmem-qfprom-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/nvmem_qfprom-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/nvmem_qfprom-image-preflight.md)")
        if name == "pcie-pdc":
            link = "[pcie-pdc](../docs/pcie-pdc-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/pcie-pdc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/pcie-pdc-image-preflight.md)")
        if name == "phy-qcom-emu":
            link = "[phy-qcom-emu](../docs/phy-qcom-emu-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-emu-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-qcom-emu-image-preflight.md)")
        if name == "qcom-amoled-regulator":
            link = "[qcom-amoled-regulator](../docs/qcom-amoled-regulator-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-amoled-regulator-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-amoled-regulator-image-preflight.md)")
        if name == "qcom-i2c-pmic":
            link = "[qcom-i2c-pmic](../docs/qcom-i2c-pmic-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-i2c-pmic-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-i2c-pmic-image-preflight.md)")
        if name == "qcom-pon":
            link = "[qcom-pon](../docs/qcom-pon-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-pon-image-preflight.md)")
        if name == "qcom-rng":
            link = "[qcom-rng](../docs/qcom-rng-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-rng-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-rng-image-preflight.md)")
        if name == "qcom_edac":
            link = "[qcom_edac](../docs/qcom-edac-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-edac-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-edac-image-preflight.md)")
        if name == "qcom_fdcvs":
            link = "[qcom_fdcvs](../docs/qcom-fdcvs-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-fdcvs-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-fdcvs-image-preflight.md)")
        if name == "qcom_glink_spss":
            link = "[qcom_glink_spss](../docs/qcom-glink-spss-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom_glink_spss-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom_glink_spss-image-preflight.md)")
        if name == "qcom_smd":
            link = "[qcom_smd](../docs/qcom-smd-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-smd-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-smd-image-preflight.md)")
        if name == "qcom_voltage_adj":
            link = "[qcom_voltage_adj](../docs/qcom-voltage-adj-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-voltage-adj-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-voltage-adj-image-preflight.md)")
        if name == "qti-fixed-regulator":
            link = "[qti-fixed-regulator](../docs/qti-fixed-regulator-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-fixed-regulator-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-fixed-regulator-image-preflight.md)")
        if name == "qti-glink-adc":
            link = "[qti-glink-adc](../docs/qti-glink-adc-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-glink-adc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-glink-adc-image-preflight.md)")
        if name == "qti-ocp-notifier":
            link = "[qti-ocp-notifier](../docs/qti-ocp-notifier-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-ocp-notifier-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-ocp-notifier-image-preflight.md)")
        if name == "qti_devfreq_cdev":
            link = "[qti_devfreq_cdev](../docs/qti-devfreq-cdev-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-devfreq-cdev-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-devfreq-cdev-image-preflight.md)")
        if name == "qti_dynamic_hw_trip":
            link = "[qti_dynamic_hw_trip](../docs/qti-dynamic-hw-trip-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-dynamic-hw-trip-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-dynamic-hw-trip-image-preflight.md)")
        if name == "qti_thermal_vendor_hooks":
            link = "[qti_thermal_vendor_hooks](../docs/qti-thermal-vendor-hooks-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-thermal-vendor-hooks-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-thermal-vendor-hooks-image-preflight.md)")
        if name == "rdbg":
            link = "[rdbg](../docs/rdbg-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rdbg-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rdbg-image-preflight.md)")
        if name == "redriver":
            link = "[redriver](../docs/redriver-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/redriver-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/redriver-image-preflight.md)")
        if name == "repeater":
            link = "[repeater](../docs/repeater-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/repeater-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/repeater-image-preflight.md)")
        if name == "gpr_dlkm":
            link = "[gpr_dlkm](../docs/gpr-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gpr_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gpr_dlkm-image-preflight.md)")
        if name == "hdmi_dlkm":
            link = "[hdmi_dlkm](../docs/hdmi-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/hdmi-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/hdmi-dlkm-image-preflight.md)")
        if name == "hwmon":
            link = "[hwmon](../docs/hwmon-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/hwmon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/hwmon-image-preflight.md)")
        if name == "lpass_cdc_dlkm":
            link = "[lpass_cdc_dlkm](../docs/lpass-cdc-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_cdc_dlkm-image-preflight.md)")
        if name == "lpass_cdc_tx_macro_dlkm":
            link = "[lpass_cdc_tx_macro_dlkm](../docs/lpass-cdc-tx-macro-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_tx_macro_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_cdc_tx_macro_dlkm-image-preflight.md)")
        if name == "lpass_cdc_va_macro_dlkm":
            link = "[lpass_cdc_va_macro_dlkm](../docs/lpass-cdc-va-macro-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_va_macro_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_cdc_va_macro_dlkm-image-preflight.md)")
        if name == "lpass_cdc_wsa2_macro_dlkm":
            link = "[lpass_cdc_wsa2_macro_dlkm](../docs/lpass-cdc-wsa2-macro-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_wsa2_macro_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_cdc_wsa2_macro_dlkm-image-preflight.md)")
        if name == "lpass_cdc_wsa_macro_dlkm":
            link = "[lpass_cdc_wsa_macro_dlkm](../docs/lpass-cdc-wsa-macro-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_wsa_macro_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lpass_cdc_wsa_macro_dlkm-image-preflight.md)")
        if name == "mem-offline":
            link = "[mem-offline](../docs/mem-offline-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mem-offline-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mem-offline-image-preflight.md)")
        if name == "mhi_dev_satellite":
            link = "[mhi_dev_satellite](../docs/mhi-dev-satellite-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mhi-dev-satellite-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mhi-dev-satellite-image-preflight.md)")
        if name == "microdump_collector":
            link = "[microdump_collector](../docs/microdump-collector-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/microdump-collector-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/microdump-collector-image-preflight.md)")
        if name == "msm-mmrm":
            link = "[msm-mmrm](../docs/msm-mmrm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-mmrm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-mmrm-image-preflight.md)")
        if name == "msm_sharedmem":
            link = "[msm_sharedmem](../docs/msm-sharedmem-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm_sharedmem-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm_sharedmem-image-preflight.md)")
        if name == "phy-qcom-eusb2-repeater":
            link = "[phy-qcom-eusb2-repeater](../docs/phy-qcom-eusb2-repeater-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-eusb2-repeater-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-qcom-eusb2-repeater-image-preflight.md)")
        if name == "pinctrl-spmi-mpp":
            link = "[pinctrl-spmi-mpp](../docs/pinctrl-spmi-mpp-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/pinctrl-spmi-mpp-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/pinctrl-spmi-mpp-image-preflight.md)")
        if name == "pinctrl_lpi_dlkm":
            link = "[pinctrl_lpi_dlkm](../docs/pinctrl-lpi-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/pinctrl_lpi_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/pinctrl_lpi_dlkm-image-preflight.md)")
        if name == "q6_notifier_dlkm":
            link = "[q6_notifier_dlkm](../docs/q6-notifier-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/q6_notifier_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/q6_notifier_dlkm-image-preflight.md)")
        if name == "qcrypto-msm_dlkm":
            link = "[qcrypto-msm_dlkm](../docs/qcrypto-msm-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcrypto-msm-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcrypto-msm-dlkm-image-preflight.md)")
        if name == "qmp_dlkm":
            link = "[qmp_dlkm](../docs/qmp-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qmp_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qmp_dlkm-image-preflight.md)")
        if name == "qrng_dlkm":
            link = "[qrng_dlkm](../docs/qrng-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrng-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qrng-dlkm-image-preflight.md)")
        if name == "qti_cpufreq_cdev":
            link = "[qti_cpufreq_cdev](../docs/qti-cpufreq-cdev-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti_cpufreq_cdev-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti_cpufreq_cdev-image-preflight.md)")
        if name == "qti_qmi_cdev":
            link = "[qti_qmi_cdev](../docs/qti-qmi-cdev-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-qmi-cdev-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-qmi-cdev-image-preflight.md)")
        if name == "qti_qmi_sensor_v2":
            link = "[qti_qmi_sensor_v2](../docs/qti-qmi-sensor-v2-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-qmi-sensor-v2-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-qmi-sensor-v2-image-preflight.md)")
        if name == "rmnet_aps":
            link = "[rmnet_aps](../docs/rmnet-aps-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_aps-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_aps-image-preflight.md)")
        if name == "rmnet_shs":
            link = "[rmnet_shs](../docs/rmnet-shs-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_shs-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet_shs-image-preflight.md)")
        if name == "simple_amp_dlkm":
            link = "[simple_amp_dlkm](../docs/simple-amp-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/simple_amp_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/simple_amp_dlkm-image-preflight.md)")
        if name == "smem-mailbox":
            link = "[smem-mailbox](../docs/smem-mailbox-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/smem-mailbox-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/smem-mailbox-image-preflight.md)")
        if name == "swr_dlkm":
            link = "[swr_dlkm](../docs/swr-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/swr-dlkm-image-preflight.md)")
        if name == "swr_dmic_dlkm":
            link = "[swr_dmic_dlkm](../docs/swr-dmic-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr-dmic-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/swr-dmic-dlkm-image-preflight.md)")
        if name == "swr_haptics_dlkm":
            link = "[swr_haptics_dlkm](../docs/swr-haptics-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr_haptics_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/swr_haptics_dlkm-image-preflight.md)")
        if name == "wcd9378_dlkm":
            link = "[wcd9378_dlkm](../docs/wcd9378-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd9378_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd9378_dlkm-image-preflight.md)")
        if name == "wcd938x_dlkm":
            link = "[wcd938x_dlkm](../docs/wcd938x-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd938x_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd938x_dlkm-image-preflight.md)")
        if name == "wcd939x_dlkm":
            link = "[wcd939x_dlkm](../docs/wcd939x-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd939x_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd939x_dlkm-image-preflight.md)")
        if name == "wcd9xxx_dlkm":
            link = "[wcd9xxx_dlkm](../docs/wcd9xxx-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd9xxx_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd9xxx_dlkm-image-preflight.md)")
        if name == "wsa883x_dlkm":
            link = "[wsa883x_dlkm](../docs/wsa883x-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wsa883x_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wsa883x_dlkm-image-preflight.md)")
        if name == "wsa884x_dlkm":
            link = "[wsa884x_dlkm](../docs/wsa884x-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wsa884x_dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wsa884x_dlkm-image-preflight.md)")
        if name == "bcl_soc":
            link = "[bcl_soc](../docs/bcl-soc-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/bcl-soc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/bcl-soc-image-preflight.md)")
        if name == "coresight-csr":
            link = "[coresight-csr](../docs/coresight-csr-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-csr-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-csr-image-preflight.md)")
        if name == "coresight-dummy":
            link = "[coresight-dummy](../docs/coresight-dummy-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-dummy-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-dummy-image-preflight.md)")
        if name == "coresight-funnel":
            link = "[coresight-funnel](../docs/coresight-funnel-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-funnel-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-funnel-image-preflight.md)")
        if name == "coresight-qmi":
            link = "[coresight-qmi](../docs/coresight-qmi-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-qmi-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-qmi-image-preflight.md)")
        if name == "coresight-remote-etm":
            link = "[coresight-remote-etm](../docs/coresight-remote-etm-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-remote-etm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-remote-etm-image-preflight.md)")
        if name == "coresight-replicator":
            link = "[coresight-replicator](../docs/coresight-replicator-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-replicator-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-replicator-image-preflight.md)")
        if name == "coresight-stm":
            link = "[coresight-stm](../docs/coresight-stm-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-stm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-stm-image-preflight.md)")
        if name == "coresight-tgu":
            link = "[coresight-tgu](../docs/coresight-tgu-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tgu-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-tgu-image-preflight.md)")
        if name == "coresight-tpda":
            link = "[coresight-tpda](../docs/coresight-tpda-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tpda-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-tpda-image-preflight.md)")
        if name == "coresight-trace-noc":
            link = "[coresight-trace-noc](../docs/coresight-trace-noc-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-trace-noc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-trace-noc-image-preflight.md)")
        if name == "cpu_mpam":
            link = "[cpu_mpam](../docs/cpu-mpam-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpu-mpam-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cpu-mpam-image-preflight.md)")
        if name == "gh_ctrl":
            link = "[gh_ctrl](../docs/gh-ctrl-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-ctrl-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gh-ctrl-image-preflight.md)")
        if name == "hung_task_enh":
            link = "[hung_task_enh](../docs/hung-task-enh-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/hung-task-enh-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/hung-task-enh-image-preflight.md)")
        if name == "leds-qcom-flash":
            link = "[leds-qcom-flash](../docs/leds-qcom-flash-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qcom-flash-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/leds-qcom-flash-image-preflight.md)")
        if name == "lt9611uxc":
            link = "[lt9611uxc](../docs/lt9611uxc-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lt9611uxc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lt9611uxc-image-preflight.md)")
        if name == "mem-hooks":
            link = "[mem-hooks](../docs/mem-hooks-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mem-hooks-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mem-hooks-image-preflight.md)")
        if name == "mpam_msc":
            link = "[mpam_msc](../docs/mpam-msc-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mpam-msc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mpam-msc-image-preflight.md)")
        if name == "nb7vpq904m":
            link = "[nb7vpq904m](../docs/nb7vpq904m-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/nb7vpq904m-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/nb7vpq904m-image-preflight.md)")
        if name == "phy-generic":
            link = "[phy-generic](../docs/phy-generic-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-generic-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-generic-image-preflight.md)")
        if name == "pinctrl-spmi-gpio":
            link = "[pinctrl-spmi-gpio](../docs/pinctrl-spmi-gpio-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/pinctrl-spmi-gpio-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/pinctrl-spmi-gpio-image-preflight.md)")
        if name == "platform_mpam":
            link = "[platform_mpam](../docs/platform-mpam-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/platform-mpam-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/platform-mpam-image-preflight.md)")
        if name == "qcom-spmi-temp-alarm":
            link = "[qcom-spmi-temp-alarm](../docs/qcom-spmi-temp-alarm-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-spmi-temp-alarm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-spmi-temp-alarm-image-preflight.md)")
        if name == "qcom-vadc-common":
            link = "[qcom-vadc-common](../docs/qcom-vadc-common-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-vadc-common-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-vadc-common-image-preflight.md)")
        if name == "qcom_cpuss_sleep_stats_v4":
            link = "[qcom_cpuss_sleep_stats_v4](../docs/qcom-cpuss-sleep-stats-v4-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-cpuss-sleep-stats-v4-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-cpuss-sleep-stats-v4-image-preflight.md)")
        if name == "qcom_ramdump":
            link = "[qcom_ramdump](../docs/qcom-ramdump-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-ramdump-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-ramdump-image-preflight.md)")
        if name == "slc_mpam":
            link = "[slc_mpam](../docs/slc-mpam-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/slc-mpam-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/slc-mpam-image-preflight.md)")
        if name == "spmi-pmic-arb-debug":
            link = "[spmi-pmic-arb-debug](../docs/spmi-pmic-arb-debug-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/spmi-pmic-arb-debug-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/spmi-pmic-arb-debug-image-preflight.md)")
        if name == "thermal_config":
            link = "[thermal_config](../docs/thermal-config-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/thermal-config-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/thermal-config-image-preflight.md)")
        if name == "adsp_sleepmon":
            link = "[adsp_sleepmon](../docs/adsp-sleepmon-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/adsp-sleepmon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/adsp-sleepmon-image-preflight.md)")
        if name == "coresight-tmc-sec":
            link = "[coresight-tmc-sec](../docs/coresight-tmc-sec-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tmc-sec-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-tmc-sec-image-preflight.md)")
        if name == "coresight-uetm":
            link = "[coresight-uetm](../docs/coresight-uetm-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-uetm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-uetm-image-preflight.md)")
        if name == "dcc_v2":
            link = "[dcc_v2](../docs/dcc-v2-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/dcc-v2-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/dcc-v2-image-preflight.md)")
        if name == "eud":
            link = "[eud](../docs/eud-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/eud-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/eud-image-preflight.md)")
        if name == "f_fs_ipc_log":
            link = "[f_fs_ipc_log](../docs/f-fs-ipc-log-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/f-fs-ipc-log-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/f-fs-ipc-log-image-preflight.md)")
        if name == "gh_irq_lend":
            link = "[gh_irq_lend](../docs/gh-irq-lend-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-irq-lend-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gh-irq-lend-image-preflight.md)")
        if name == "gh_rm_booster":
            link = "[gh_rm_booster](../docs/gh-rm-booster-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-rm-booster-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gh-rm-booster-image-preflight.md)")
        if name == "glink_pkt":
            link = "[glink_pkt](../docs/glink-pkt-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/glink-pkt-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/glink-pkt-image-preflight.md)")
        if name == "memlat":
            link = "[memlat](../docs/memlat-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/memlat-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/memlat-image-preflight.md)")
        if name == "mpam_msc_slc":
            link = "[mpam_msc_slc](../docs/mpam-msc-slc-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mpam-msc-slc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mpam-msc-slc-image-preflight.md)")
        if name == "msm_performance":
            link = "[msm_performance](../docs/msm-performance-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-performance-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-performance-image-preflight.md)")
        if name == "qcom_glink_smem":
            link = "[qcom_glink_smem](../docs/qcom-glink-smem-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-glink-smem-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-glink-smem-image-preflight.md)")
        if name == "qcom_va_minidump":
            link = "[qcom_va_minidump](../docs/qcom-va-minidump-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-va-minidump-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-va-minidump-image-preflight.md)")
        if name == "qsee_ipc_irq_bridge":
            link = "[qsee_ipc_irq_bridge](../docs/qsee-ipc-irq-bridge-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qsee-ipc-irq-bridge-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qsee-ipc-irq-bridge-image-preflight.md)")
        if name == "smp2p":
            link = "[smp2p](../docs/smp2p-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/smp2p-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/smp2p-image-preflight.md)")
        if name == "spi-msm-geni":
            link = "[spi-msm-geni](../docs/spi-msm-geni-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/spi-msm-geni-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/spi-msm-geni-image-preflight.md)")
        if name == "thermal_pause":
            link = "[thermal_pause](../docs/thermal-pause-legacy-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/thermal-pause-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/thermal-pause-image-preflight.md)")
        if name == "qcom_pil_info":
            link = "[qcom_pil_info](../docs/qcom-pil-info-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pil-info-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-pil-info-image-preflight.md)")
        if name == "wlan_firmware_service":
            link = "[wlan_firmware_service](../docs/wlan-firmware-service-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wlan_firmware_service-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wlan_firmware_service-image-preflight.md)")
        if name == "coresight-cti":
            link = "[coresight-cti](../docs/coresight-cti-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-cti-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-cti-image-preflight.md)")
        if name == "gunyah_trace":
            link = "[gunyah_trace](../docs/gunyah-trace-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gunyah-trace-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gunyah-trace-image-preflight.md)")
        if name == "lmh_stats":
            link = "[lmh_stats](../docs/lmh-stats-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/lmh-stats-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/lmh-stats-image-preflight.md)")
        if name == "pdr_interface":
            link = "[pdr_interface](../docs/pdr-interface-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/pdr-interface-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/pdr-interface-image-preflight.md)")
        if name == "phy-msm-ssusb-qmp":
            link = "[phy-msm-ssusb-qmp](../docs/phy-msm-ssusb-qmp-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-msm-ssusb-qmp-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-msm-ssusb-qmp-image-preflight.md)")
        if name == "phy-qcom-m31-eusb2":
            link = "[phy-qcom-m31-eusb2](../docs/phy-qcom-m31-eusb2-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-m31-eusb2-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-qcom-m31-eusb2-image-preflight.md)")
        if name == "phy-qcom-qmp-combo":
            link = "[phy-qcom-qmp-combo](../docs/phy-qcom-qmp-combo-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-qmp-combo-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-qcom-qmp-combo-image-preflight.md)")
        if name == "pmic-glink-debug":
            link = "[pmic-glink-debug](../docs/pmic-glink-debug-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/pmic-glink-debug-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/pmic-glink-debug-image-preflight.md)")
        if name == "qce50_dlkm":
            link = "[qce50_dlkm](../docs/qce50-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qce50-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qce50-dlkm-image-preflight.md)")
        if name == "qcom_cache_allocation":
            link = "[qcom_cache_allocation](../docs/qcom-cache-allocation-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-cache-allocation-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-cache-allocation-image-preflight.md)")
        if name == "qcom_sysmon":
            link = "[qcom_sysmon](../docs/qcom-sysmon-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-sysmon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-sysmon-image-preflight.md)")
        if name == "qptf":
            link = "[qptf](../docs/qptf-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qptf-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qptf-image-preflight.md)")
        if name == "qti_amoled_ecm":
            link = "[qti_amoled_ecm](../docs/qti-amoled-ecm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti_amoled_ecm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti_amoled_ecm-image-preflight.md)")
        if name == "qti_battery_debug":
            link = "[qti_battery_debug](../docs/qti-battery-debug-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-battery-debug-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-battery-debug-image-preflight.md)")
        if name == "rmnet_core":
            link = "[rmnet_core](../docs/rmnet-core-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet-core-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet-core-image-preflight.md)")
        if name == "slimbus":
            link = "[slimbus](../docs/slimbus-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/slimbus-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/slimbus-image-preflight.md)")
        if name == "usb_f_ccid":
            link = "[usb_f_ccid](../docs/usb-f-ccid-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-ccid-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/usb-f-ccid-image-preflight.md)")
        if name == "usb_f_cdev":
            link = "[usb_f_cdev](../docs/usb-f-cdev-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-cdev-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/usb-f-cdev-image-preflight.md)")
        if name == "zsmalloc":
            link = "[zsmalloc](../docs/zsmalloc-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/zsmalloc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/zsmalloc-image-preflight.md)")
        if name == "btfmcodec":
            link = "[btfmcodec](../docs/btfmcodec-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/btfmcodec-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/btfmcodec-image-preflight.md)")
        if name == "bt_fm_swr":
            link = "[bt_fm_swr](../docs/bt-fm-swr-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/bt_fm_swr-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/bt_fm_swr-image-preflight.md)")
        if name == "btfm_slim_codec":
            link = "[btfm_slim_codec](../docs/btfm-slim-codec-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/btfm-slim-codec-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/btfm-slim-codec-image-preflight.md)")
        if name == "aw882xx_dlkm":
            link = "[aw882xx_dlkm](../docs/aw882xx-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/aw882xx-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/aw882xx-dlkm-image-preflight.md)")
        if name == "ipclite":
            link = "[ipclite](../docs/ipclite-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/ipclite-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/ipclite-image-preflight.md)")
        if name == "msm_hfi_core":
            link = "[msm_hfi_core](../docs/msm-hfi-core-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-hfi-core-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-hfi-core-image-preflight.md)")
        if name == "spss_utils":
            link = "[spss_utils](../docs/spss-utils-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/spss-utils-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/spss-utils-image-preflight.md)")
        if name == "smp2p_sleepstate":
            link = "[smp2p_sleepstate](../docs/smp2p-sleepstate-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/smp2p-sleepstate-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/smp2p-sleepstate-image-preflight.md)")
        if name == "msm_hw_fence":
            link = "[msm_hw_fence](../docs/msm-hw-fence-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-hw-fence-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-hw-fence-image-preflight.md)")
        if name == "bam_dma":
            link = "[bam_dma](../docs/bam-dma-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/bam_dma-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/bam_dma-image-preflight.md)")
        if name == "bcl_pmic5":
            link = "[bcl_pmic5](../docs/bcl-pmic5-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/bcl-pmic5-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/bcl-pmic5-image-preflight.md)")
        if name == "btpower":
            link = "[btpower](../docs/btpower-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/btpower-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/btpower-image-preflight.md)")
        if name == "bwmon":
            link = "[bwmon](../docs/bwmon-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/bwmon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/bwmon-image-preflight.md)")
        if name == "charger-ulog-glink":
            link = "[charger-ulog-glink](../docs/charger-ulog-glink-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/charger-ulog-glink-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/charger-ulog-glink-image-preflight.md)")
        if name == "coresight-tpdm":
            link = "[coresight-tpdm](../docs/coresight-tpdm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tpdm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-tpdm-image-preflight.md)")
        if name == "cpucp_log":
            link = "[cpucp_log](../docs/cpucp-log-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpucp-log-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cpucp-log-image-preflight.md)")
        if name == "cpuss_telemetry":
            link = "[cpuss_telemetry](../docs/cpuss-telemetry-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpuss-telemetry-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cpuss-telemetry-image-preflight.md)")
        if name == "gh_tlmm_vm_mem_access":
            link = "[gh_tlmm_vm_mem_access](../docs/gh-tlmm-vm-mem-access-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-tlmm-vm-mem-access-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gh-tlmm-vm-mem-access-image-preflight.md)")
        if name == "glink_probe":
            link = "[glink_probe](../docs/glink-probe-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/glink-probe-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/glink-probe-image-preflight.md)")
        if name == "governor_msm_adreno_tz":
            link = "[governor_msm_adreno_tz](../docs/governor-msm-adreno-tz-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/governor-msm-adreno-tz-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/governor-msm-adreno-tz-image-preflight.md)")
        if name == "hvc_gunyah":
            link = "[hvc_gunyah](../docs/hvc-gunyah-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/hvc-gunyah-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/hvc-gunyah-image-preflight.md)")
        if name == "mpam":
            link = "[mpam](../docs/mpam-driver-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/mpam-driver-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/mpam-driver-image-preflight.md)")
        if name == "msm_geni_serial":
            link = "[msm_geni_serial](../docs/msm-geni-serial-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-geni-serial-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-geni-serial-image-preflight.md)")
        if name == "msm_memshare":
            link = "[msm_memshare](../docs/msm-memshare-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-memshare-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-memshare-image-preflight.md)")
        if name == "msm_sysstats":
            link = "[msm_sysstats](../docs/msm-sysstats-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-sysstats-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/msm-sysstats-image-preflight.md)")
        if name == "qcedev-mod_dlkm":
            link = "[qcedev-mod_dlkm](../docs/qcedev-mod-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcedev-mod-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcedev-mod-dlkm-image-preflight.md)")
        if name == "qcom-spmi-adc5-gen3":
            link = "[qcom-spmi-adc5-gen3](../docs/qcom-spmi-adc5-gen3-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-spmi-adc5-gen3-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-spmi-adc5-gen3-image-preflight.md)")
        if name == "qcom_glink":
            link = "[qcom_glink](../docs/qcom-glink-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-glink-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-glink-image-preflight.md)")
        if name == "qcom_lpm":
            link = "[qcom_lpm](../docs/qcom-lpm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-lpm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-lpm-image-preflight.md)")
        if name == "qcom_lpm_monitor":
            link = "[qcom_lpm_monitor](../docs/qcom-lpm-monitor-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-lpm-monitor-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-lpm-monitor-image-preflight.md)")
        if name == "qcom_spss":
            link = "[qcom_spss](../docs/qcom-spss-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-spss-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-spss-image-preflight.md)")
        if name == "qrtr-gunyah":
            link = "[qrtr-gunyah](../docs/qrtr-gunyah-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrtr-gunyah-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qrtr-gunyah-image-preflight.md)")
        if name == "qti_btl":
            link = "[qti_btl](../docs/qti-btl-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-btl-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-btl-image-preflight.md)")
        if name == "qti_power_telemetry":
            link = "[qti_power_telemetry](../docs/qti-power-telemetry-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-power-telemetry-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-power-telemetry-image-preflight.md)")
        if name == "qti_ptd_share":
            link = "[qti_ptd_share](../docs/qti-ptd-share-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-ptd-share-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qti-ptd-share-image-preflight.md)")
        if name == "slc_perfmon":
            link = "[slc_perfmon](../docs/slc-perfmon-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/slc-perfmon-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/slc-perfmon-image-preflight.md)")
        if name == "smmu_proxy_dlkm":
            link = "[smmu_proxy_dlkm](../docs/smmu-proxy-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/smmu-proxy-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/smmu-proxy-dlkm-image-preflight.md)")
        if name == "sys_pm_vx":
            link = "[sys_pm_vx](../docs/sys-pm-vx-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/sys-pm-vx-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/sys-pm-vx-image-preflight.md)")
        if name == "sysmon_subsystem_stats":
            link = "[sysmon_subsystem_stats](../docs/sysmon-subsystem-stats-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/sysmon-subsystem-stats-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/sysmon-subsystem-stats-image-preflight.md)")
        if name == "tz_log_dlkm":
            link = "[tz_log_dlkm](../docs/tz-log-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/tz-log-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/tz-log-dlkm-image-preflight.md)")
        if name == "ucsi_qti_glink":
            link = "[ucsi_qti_glink](../docs/ucsi-qti-glink-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/ucsi-qti-glink-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/ucsi-qti-glink-image-preflight.md)")
        if name == "usb_f_gsi":
            link = "[usb_f_gsi](../docs/usb-f-gsi-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-gsi-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/usb-f-gsi-image-preflight.md)")
        if name == "usb_f_qdss":
            link = "[usb_f_qdss](../docs/usb-f-qdss-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-qdss-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/usb-f-qdss-image-preflight.md)")
        if name == "wcd_core_dlkm":
            link = "[wcd_core_dlkm](../docs/wcd-core-dlkm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd-core-dlkm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/wcd-core-dlkm-image-preflight.md)")
        if name == "dmesg_dumper":
            link = "[dmesg_dumper](../docs/dmesg-dumper-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/dmesg-dumper-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/dmesg-dumper-image-preflight.md)")
        if name == "gh_panic_notifier":
            link = "[gh_panic_notifier](../docs/gh-panic-notifier-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-panic-notifier-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/gh-panic-notifier-image-preflight.md)")
        if name == "phy-msm-m31-eusb2":
            link = "[phy-msm-m31-eusb2](../docs/phy-msm-m31-eusb2-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-msm-m31-eusb2-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/phy-msm-m31-eusb2-image-preflight.md)")
        if name == "qcom_stats":
            link = "[qcom_stats](../docs/qcom-stats-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-stats-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-stats-image-preflight.md)")
        if name == "rproc_qcom_common":
            link = "[rproc_qcom_common](../docs/rproc-qcom-common-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rproc-qcom-common-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rproc-qcom-common-image-preflight.md)")
        if name == "qcom_q6v5_pas":
            link = "[qcom_q6v5_pas](../docs/q6v5-pas-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/q6v5-pas-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/q6v5-pas-image-preflight.md)")
        if name == "altmode-glink":
            link = "[altmode-glink](../docs/altmode-glink-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/altmode-glink-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/altmode-glink-image-preflight.md)")
        if name == "debugcc-alor":
            link = "[debugcc-alor](../docs/debugcc-alor-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/debugcc-alor-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/debugcc-alor-image-preflight.md)")
        if name == "ipanetm":
            link = "[ipanetm](../docs/ipanetm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/ipanetm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/ipanetm-image-preflight.md)")
        if name == "qcom_sdei":
            link = "[qcom_sdei](../docs/qcom-sdei-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-sdei-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qcom-sdei-image-preflight.md)")
        if name == "qrtr-smd":
            link = "[qrtr-smd](../docs/qrtr-smd-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrtr-smd-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/qrtr-smd-image-preflight.md)")
        if name == "spcom":
            link = "[spcom](../docs/spcom-qualcomm-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/spcom-qualcomm-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/spcom-qualcomm-image-preflight.md)")
        if name == "rmnet_ctl":
            link = "[rmnet_ctl](../docs/rmnet-ctl-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet-ctl-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/rmnet-ctl-image-preflight.md)")
        if name == "ipclite_test" and inactive_match:
            link = "[ipclite_test](../docs/ipclite-test-reconstruction.md)"
            candidate = "[Arquivo instalado, módulo não carregado / File installed, module not loaded](../docs/ipclite-test-device-trial.md)"
        if name == "coresight-tmc":
            link = "[coresight-tmc](../docs/coresight-tmc-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tmc-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/coresight-tmc-image-preflight.md)")
        if name == "icnss2" and inactive_match:
            link = "[icnss2](../docs/icnss2-reconstruction.md)"
            candidate = "[Arquivo instalado, módulo não carregado / File installed, module not loaded](../docs/icnss2-device-trial.md)"
        if name == "cnss2":
            link = "[cnss2](../docs/cnss2-reconstruction.md)"
            candidate = ("[Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss2-device-trial.md)"
                         if trial_match and state == "Live" else
                         "[Imagem verificada / Image verified](../docs/cnss2-image-preflight.md)")
        entry = f"| {link} | {labels[key]} | {candidate} |"
        table.append(entry)
        if source != "?" or name in ("boot_stats", "msm_show_epoch", "stm_console", "stm_ftrace", "stm_heartbeat", "stm_p_ost", "reboot-mode", "ledtrig-pattern", "qcom-pmic-ecid", "stub_dlkm", "qcom_pdr_msg", "governor_msm_adreno_ro", "smartpa_stat_dlkm", "q6_pdr_dlkm"):
            candidates.append(entry)
    probe = loaded.get("nx809j_imem_probe")
    probe_label = ("🟣 Ativo em paralelo / live in parallel"
                   if probe == "Live" and loaded.get("zte_imem_info") == "Live"
                   else "🟣 Ativo / live" if probe == "Live"
                   else "⚪ Não listado / not listed" if not probe else f"🟠 {probe}")
    full_inventory = json.loads((ROOT / "validation/device-module-inventory.json").read_text())
    full_counts = full_inventory["counts"]
    lines = [
        "# Estado dos drivers no NX809J / NX809J driver status", "",
        "[Contagem do slot ativo / Active-slot count](device-module-counts.md) · A tabela detalhada cobre vendor_dlkm / The detailed table covers vendor_dlkm.", "",
        f"Coleta UTC / Snapshot UTC `{data['collected_at_utc']}` · Kernel `{data['kernel']}` · Slot `{data['slot']}`", "",
        "## Inventário completo do slot ativo / Full active-slot inventory", "",
        f"Coleta abrangente concluída / Full snapshot completed `{full_inventory['collection_completed_at_utc']}`.", "",
        f"**{full_counts['unique_module_names']}** nomes únicos / unique names · "
        f"**{full_counts['loaded_module_names']}** carregados / loaded · "
        f"**{full_counts['file_names_not_loaded']}** presentes e não carregados / present, not loaded.", "",
        f"{full_counts['module_file_entries']} entradas de arquivos, {full_counts['unique_file_sha256']} hashes distintos. "
        "[Método e limites / Method and limits](device-module-counts.md).", "",
        "## Resumo / Summary", "",
        "| Estado em vendor_dlkm / State in vendor_dlkm | Quantidade / Count |",
        "|---|---:|",
    ]
    for key, label in [
        ("coding", "🟢 Coding-BR ativo, arquivo e identidade conferidos / active"),
        ("installed_inactive", "🟡 Coding-BR instalado, não carregado / installed, not loaded"),
        ("original_live", "🔵 Original ativo, arquivo igual ao inventário / original live"),
        ("not_listed", "⚪ Não listado em /proc/modules / not listed"),
        ("changed", "🟠 Arquivo diferente sem validação correspondente / changed"),
        ("other_state", "🟠 Estado transitório / other state"),
    ]:
        lines.append(f"| {label} | {statuses[key]} |")
    llcc_record = json.loads((ROOT / "validation/llcc-qcom-candidate-20270102.json").read_text())
    llcc_live = (data["trial_build_ids"].get("llcc_qcom") == llcc_record["candidate_build_id"]
                 and "llcc_qcom" in data["loaded_modules"])
    llcc_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                  if llcc_live else "⚪ Identidade não confirmada / identity unconfirmed")
    pmu_record = json.loads((ROOT / "validation/qcom-llcc-pmu-candidate-20270102.json").read_text())
    pmu_live = (data["trial_build_ids"].get("qcom_llcc_pmu") == pmu_record["candidate_build_id"]
                and "qcom_llcc_pmu" in data["loaded_modules"])
    pmu_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                 if pmu_live else "⚪ Identidade não confirmada / identity unconfirmed")
    scmi_record = json.loads((ROOT / "validation/qcom-scmi-client-candidate-20270102.json").read_text())
    scmi_live = (data["trial_build_ids"].get("qcom_scmi_client") == scmi_record["candidate_build_id"]
                 and "qcom_scmi_client" in data["loaded_modules"])
    scmi_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                  if scmi_live else "⚪ Identidade não confirmada / identity unconfirmed")
    mem_record = json.loads((ROOT / "validation/mem-buf-signed-trial-20270102.json").read_text())
    mem_result = json.loads((ROOT / "validation/mem-buf-device-result-20270102.json").read_text())
    mem_live = (mem_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                and data["trial_build_ids"].get("mem_buf") == mem_record["build_id"]
                and data["loaded_modules"].get("mem_buf") == "Live")
    mem_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                 if mem_live else "⚪ Identidade não confirmada / identity unconfirmed")
    msgq_record = json.loads((ROOT / "validation/mem-buf-msgq-signed-trial-20270102.json").read_text())
    msgq_result = json.loads((ROOT / "validation/mem-buf-msgq-device-result-20270102.json").read_text())
    msgq_live = (msgq_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                 and data["trial_build_ids"].get("mem_buf_msgq") == msgq_record["build_id"]
                 and data["loaded_modules"].get("mem_buf_msgq") == "Live")
    msgq_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                  if msgq_live else "⚪ Identidade não confirmada / identity unconfirmed")
    dev_record = json.loads((ROOT / "validation/mem-buf-dev-signed-trial-20270102.json").read_text())
    dev_result = json.loads((ROOT / "validation/mem-buf-dev-device-result-20270102.json").read_text())
    dev_live = (dev_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                and data["trial_build_ids"].get("mem_buf_dev") == dev_record["build_id"]
                and data["loaded_modules"].get("mem_buf_dev") == "Live")
    dev_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                 if dev_live else "⚪ Identidade não confirmada / identity unconfirmed")
    gh_record = json.loads((ROOT / "validation/gh-msgq-signed-trial-20270102.json").read_text())
    gh_result = json.loads((ROOT / "validation/gh-msgq-device-result-20270102.json").read_text())
    gh_live = (gh_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
               and data["trial_build_ids"].get("gh_msgq") == gh_record["build_id"]
               and data["loaded_modules"].get("gh_msgq") == "Live")
    gh_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                if gh_live else "⚪ Identidade não confirmada / identity unconfirmed")
    arm_record = json.loads((ROOT / "validation/gh-arm-drv-signed-trial-20270102.json").read_text())
    arm_result = json.loads((ROOT / "validation/gh-arm-drv-device-result-20270102.json").read_text())
    arm_live = (arm_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                and data["trial_build_ids"].get("gh_arm_drv") == arm_record["build_id"]
                and data["loaded_modules"].get("gh_arm_drv") == "Live")
    arm_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                 if arm_live else "⚪ Identidade não confirmada / identity unconfirmed")
    dbl_record = json.loads((ROOT / "validation/gh-dbl-signed-trial-20270102.json").read_text())
    dbl_result = json.loads((ROOT / "validation/gh-dbl-device-result-20270102.json").read_text())
    dbl_live = (dbl_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                and data["trial_build_ids"].get("gh_dbl") == dbl_record["build_id"]
                and data["loaded_modules"].get("gh_dbl") == "Live")
    dbl_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                  if dbl_live else "⚪ Identidade não confirmada / identity unconfirmed")
    rm_record = json.loads((ROOT / "validation/gh-rm-drv-signed-trial-20270102.json").read_text())
    rm_result = json.loads((ROOT / "validation/gh-rm-drv-device-result-20270102.json").read_text())
    rm_live = (rm_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
               and data["trial_build_ids"].get("gh_rm_drv") == rm_record["build_id"]
               and data["loaded_modules"].get("gh_rm_drv") == "Live")
    rm_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                if rm_live else "⚪ Identidade não confirmada / identity unconfirmed")
    tz_record = json.loads((ROOT / "validation/qcom-tzmem-signed-trial-20270102.json").read_text())
    tz_result = json.loads((ROOT / "validation/qcom-tzmem-device-result-20270102.json").read_text())
    tz_live = (tz_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
               and data["trial_build_ids"].get("qcom_tzmem") == tz_record["build_id"]
               and data["loaded_modules"].get("qcom_tzmem") == "Live")
    tz_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                if tz_live else "⚪ Identidade não confirmada / identity unconfirmed")
    scm_record = json.loads((ROOT / "validation/qcom-scm-signed-trial-20270102.json").read_text())
    scm_result = json.loads((ROOT / "validation/qcom-scm-device-result-20270102.json").read_text())
    scm_live = (scm_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                and data["trial_build_ids"].get("qcom_scm") == scm_record["build_id"]
                and data["loaded_modules"].get("qcom_scm") == "Live")
    scm_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                 if scm_live else "⚪ Identidade não confirmada / identity unconfirmed")
    mp_record = json.loads((ROOT / "validation/mem-prot-signed-trial-20270102.json").read_text())
    mp_result = json.loads((ROOT / "validation/mem-prot-device-result-20270102.json").read_text())
    mp_live = (mp_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
               and data["trial_build_ids"].get("mem_prot") == mp_record["build_id"]
               and data["loaded_modules"].get("mem_prot") == "Live")
    mp_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                if mp_live else "⚪ Identidade não confirmada / identity unconfirmed")
    heap_record = json.loads((ROOT / "validation/gh-rm-heap-manager-signed-trial-20270102.json").read_text())
    heap_result = json.loads((ROOT / "validation/gh-rm-heap-manager-device-result-20270102.json").read_text())
    heap_live = (heap_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                 and data["trial_build_ids"].get("gh_rm_heap_manager") == heap_record["build_id"]
                 and data["loaded_modules"].get("gh_rm_heap_manager") == "Live")
    heap_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                  if heap_live else "⚪ Identidade não confirmada / identity unconfirmed")
    notifier_record = json.loads((ROOT / "validation/gh-mem-notifier-signed-trial-20270102.json").read_text())
    notifier_result = json.loads((ROOT / "validation/gh-mem-notifier-device-result-20270102.json").read_text())
    notifier_live = (notifier_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                     and data["trial_build_ids"].get("gh_mem_notifier") == notifier_record["build_id"]
                     and data["loaded_modules"].get("gh_mem_notifier") == "Live")
    notifier_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                      if notifier_live else "⚪ Identidade não confirmada / identity unconfirmed")
    vcpu_record = json.loads((ROOT / "validation/gh-vcpu-mgr-signed-trial-20270102.json").read_text())
    vcpu_result = json.loads((ROOT / "validation/gh-vcpu-mgr-device-result-20270102.json").read_text())
    vcpu_live = (vcpu_result["status"] == "PASS_BOOT_IDENTITY_AND_BINDING"
                 and data["trial_build_ids"].get("gh_vcpu_mgr") == vcpu_record["build_id"]
                 and data["loaded_modules"].get("gh_vcpu_mgr") == "Live")
    vcpu_label = ("🟢 Coding-BR ativo, identidade conferida / active identity verified"
                  if vcpu_live else "⚪ Identidade não confirmada / identity unconfirmed")
    lines += [
        f"| Total | {len(rows)} |", "",
        "## Variantes fora do inventário / Variants outside the inventory", "",
        "| Variante / Variant | Estado / State | Evidência / Evidence |",
        "|---|---|---|",
        f"| [nx809j_imem_probe](../drivers/nx809j_imem_probe/) | {probe_label} | [Teste anterior / Previous test](../docs/imem.md) |",
        "", "## Módulos de boot verificados / Verified boot modules", "",
        "Estes módulos ficam fora da contagem vendor_dlkm / These modules are outside the vendor_dlkm count.", "",
        "| Módulo / Module | Estado / State | Evidência / Evidence |", "|---|---|---|",
        f"| llcc-qcom | {llcc_label} | [Ensaio / Trial](../docs/llcc-qcom-device-trial.md) |",
        f"| qcom_llcc_pmu | {pmu_label} | [Ensaio / Trial](../docs/qcom-llcc-pmu-device-trial.md) |",
        f"| qcom_scmi_client | {scmi_label} | [Ensaio / Trial](../docs/qcom-scmi-client-device-trial.md) |",
        f"| mem_buf | {mem_label} | [Ensaio / Trial](../docs/mem-buf-device-trial.md) |",
        f"| mem_buf_msgq | {msgq_label} | [Ensaio / Trial](../docs/mem-buf-msgq-device-trial.md) |",
        f"| mem_buf_dev | {dev_label} | [Ensaio / Trial](../docs/mem-buf-dev-device-trial.md) |",
        f"| gh_msgq | {gh_label} | [Ensaio / Trial](../docs/gh-msgq-device-trial.md) |",
        f"| gh_arm_drv | {arm_label} | [Ensaio / Trial](../docs/gh-arm-drv-device-trial.md) |",
        f"| gh_dbl | {dbl_label} | [Ensaio / Trial](../docs/gh-dbl-device-trial.md) |",
        f"| gh_rm_drv | {rm_label} | [Ensaio / Trial](../docs/gh-rm-drv-device-trial.md) |",
        f"| qcom_tzmem | {tz_label} | [Ensaio / Trial](../docs/qcom-tzmem-device-trial.md) |",
        f"| qcom_scm | {scm_label} | [Ensaio / Trial](../docs/qcom-scm-device-trial.md) |",
        f"| mem-prot | {mp_label} | [Ensaio / Trial](../docs/mem-prot-device-trial.md) |",
        f"| gh_rm_heap_manager | {heap_label} | [Ensaio / Trial](../docs/gh-rm-heap-manager-device-trial.md) |",
        f"| gh_mem_notifier | {notifier_label} | [Ensaio / Trial](../docs/gh-mem-notifier-device-trial.md) |",
        f"| gh_vcpu_mgr | {vcpu_label} | [Ensaio / Trial](../docs/gh-vcpu-mgr-device-trial.md) |",
        "", "## Fontes candidatas / Candidate sources", "",
        "| Driver | Aparelho / Device | Fonte / Source |", "|---|---|---|",
        *candidates, "", "## Todos os módulos vendor_dlkm / All vendor_dlkm modules", "",
        "| Driver | Aparelho / Device | Fonte / Source |", "|---|---|---|",
        *table, "",
        "O estado usa o nome normalizado do arquivo e /proc/modules. O hash compara o arquivo em vendor_dlkm ao inventário original. Para Coding-BR, a assinatura do arquivo foi verificada previamente e a srcversion ou o Build ID ativo corresponde ao registro. Esses dados não medem a memória do kernel nem comprovam todas as funções do driver. Não listado pode significar módulo sob demanda, embutido ou nome interno diferente. Fonte candidata não comprova funcionamento. A coleta não é monitoramento contínuo.", "",
        "State matches normalized filenames against /proc/modules. Hashes compare vendor_dlkm files with the original inventory. For Coding-BR, the file signature was previously verified and the live srcversion or Build ID matches the record. This does not measure kernel memory or prove every driver function. An unlisted module may be on-demand, built in, or internally named differently. Candidate source does not prove functionality. This snapshot is not continuous monitoring.", "",
        "[Dados / Snapshot](../validation/device-driver-status.json) · [Assinatura / Signature](../docs/coding-br-signature-and-safe-install.md) · [Atualização / Refresh](../docs/device-status-refresh.md)",
    ]
    DASHBOARD.write_text("\n".join(lines) + "\n")
    print(dict(statuses))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", action="store_true", help="Read connected NX809J using ADB")
    parser.add_argument("--adb", default=os.environ.get("ADB", "adb"))
    args = parser.parse_args()
    if args.collect:
        data = collect(args.adb)
        SNAPSHOT.write_text(json.dumps(data, indent=2) + "\n")
    else:
        data = json.loads(SNAPSHOT.read_text())
    render(data)


if __name__ == "__main__":
    main()
