#!/usr/bin/env python3
"""Run selected vendor source functions against host-side kernel API stubs."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "mem-offline": ("mem-offline.c", ("get_memblk_bits", "get_segment_addr_to_idx")),
    "nvmem_qfprom": ("qfprom.c", ("qfprom_reg_read",)),
    "qti_amoled_ecm": ("qti_amoled_ecm.c", ("panel_event_notifier_callback",)),
    "cnss_prealloc": ("cnss_prealloc.c", ("cnss_pool_alloc_threshold", "wcnss_find_pool_table_slot", "wcnss_free_pool_table_slot")),
    "heap_mem_ext_v01": ("heap_mem_ext_v01.c", ()),
    "rdbg": ("rdbg.c", ("smq_blockmap_get", "smq_blockmap_put", "smq_blockmap_reset")),
    "leds-qpnp-vibrator-ldo": ("leds-qpnp-vibrator-ldo.c", ("qpnp_vib_ldo_set_voltage",)),
    "qcom-amoled-regulator": ("qcom-amoled-regulator.c", ("is_spur_mitigation_supported",)),
    "qcom-i2c-pmic": ("qcom-i2c-pmic.c", ("i2c_pmic_irq_set_type",)),
    "phy-qcom-emu": ('phy-qcom-emu.c', ('qcusb_emu_phy_init',)),
    "qcom_dynamic_ramoops": ('qcom_dynamic_ramoops.c', ('ramoops_parse_dt_u32',)),
    "qcom-pmic-ecid": ('qcom-pmic-ecid.c', ('store_ecid_info',)),
    "llcc_heuristics": ('llcc_heuristics.c', ('qcom_llcc_set_params', 'qcom_llcc_set_params_v2')),
    "msm_sharedmem": ('msm_sharedmem.c', ('uio_get_mem_index',)),
    "qti-fixed-regulator": ("fixed.c", ("reg_clock_enable", "reg_clock_disable", "reg_domain_enable", "reg_domain_disable", "reg_is_enabled")),
    "cdsprm": ("cdsprm.c", ("dcvs_clients_show",)),
    "qcom_glink_spss": ("qcom_glink_spss.c", ("glink_spss_rx_avail", "glink_spss_rx_advance", "glink_spss_tx_avail", "glink_spss_tx_write_one")),
    "qti_cpufreq_cdev": ("qti_cpufreq_cdev.c", ("state_to_cpufreq", "cpufreq_cdev_set_state", "cpufreq_cdev_get_state", "cpufreq_cdev_get_max_state")),
    "qti_userspace_cdev": ("qti_userspace_cdev.c", ("userspace_get_max_state", "userspace_get_cur_state", "userspace_set_cur_state")),
    "cpu_hotplug": ("cpu_hotplug.c", ("cpu_hot_get_max_state", "cpu_hot_get_cur_state", "cpu_hot_set_cur_state")),
    "lpass_cdc_rx_macro_dlkm": ("lpass-cdc-rx-macro.c", ("lpass_cdc_rx_macro_get_ear_mode", "lpass_cdc_rx_macro_put_ear_mode")),
    "hwmon": ("hwmon.c", ("hwmon_attr_base",)),
    "wcd9xxx_dlkm": ("wcdcal-hwdep.c", ("wcdcal_get_fw_cal",)),
    "mbhc_dlkm": ("wcd-mbhc-v2.c", ("wcd_mbhc_get_button_mask",)),
    "lpass_bt_swr_dlkm": ("lpass-bt-swr.c", ("lpass_bt_swr_check_core_votes", "lpass_bt_swr_core_vote")),
    "swr_haptics_dlkm": ("swr-haptics.c", ("swr_hap_volatile_register", "swr_hap_readable_register", "swr_hap_writeable_register")),
    "swr_ctrl_dlkm": ("swr-mstr-ctrl.c", ("swrm_get_clk_div",)),
    "qmp_dlkm": ("qmp-dmic.c", ("qmp_get_function_number", "dai_id_to_port_id")),
    "simple_amp_dlkm": ("simple-amp.c", ("get_id_by_label",)),
    "spf_core_dlkm": ("digital-cdc-rsc-mgr.c", ("digital_cdc_rsc_mgr_hw_vote_enable", "digital_cdc_rsc_mgr_hw_vote_disable", "digital_cdc_rsc_mgr_hw_vote_reset")),
    "lpass_cdc_dlkm": ("lpass-cdc.c", ("lpass_cdc_is_valid_child_dev", "lpass_cdc_is_valid_codec_dev")),
    "lpass_cdc_tx_macro_dlkm": ("lpass-cdc-tx-macro.c", ("lpass_cdc_tx_macro_path_get",)),
    "lpass_cdc_va_macro_dlkm": ("lpass-cdc-va-macro.c", ("lpass_cdc_va_macro_path_get",)),
    "lpass_cdc_wsa_macro_dlkm": ("lpass-cdc-wsa-macro.c", ("lpass_cdc_wsa_macro_interp_get_primary_reg",)),
    "lpass_cdc_wsa2_macro_dlkm": ("lpass-cdc-wsa2-macro.c", ("lpass_cdc_wsa2_macro_interp_get_primary_reg",)),

    "audpkt_ion_dlkm": ("msm_audio_ion.c", ("msm_audio_get_phy_addr", "msm_audio_set_hyp_assign", "msm_audio_get_handle_from_phy_addr")),
    "wcd939x_dlkm": ("wcd939x.c", ("wcd939x_get_clk_rate",)),
    "wcd938x_dlkm": ("wcd938x.c", ("wcd938x_get_clk_rate",)),
    "wcd9378_dlkm": ("wcd9378.c", ("wcd9378_get_clk_rate",)),
    "wsa884x_dlkm": ("wsa884x.c", ("is_swr_slave_reg_readable",)),
    "wsa883x_dlkm": ("wsa883x.c", ("is_swr_slave_reg_readable",)),
    "audio_pkt_dlkm": ("audio-pkt.c", ("audpkt_chk_and_update_handle",)),
    "pinctrl_lpi_dlkm": ("pinctrl-lpi.c", ("lpi_drive_to_regval", "lpi_regval_to_drive")),
    "q6_notifier_dlkm": ("audio_notifier.c", ("audio_notifier_get_default_service", "audio_notifier_is_service_enabled")),
    "audio_prm_dlkm": ("audio_prm.c", ("audio_prm_set_lpi_logging_status", "audio_prm_set_vote_against_sleep")),
    "gpr_dlkm": ("gpr-lite.c", ("gpr_get_q6_state", "gpr_get_modem_state", "gpr_set_modem_state", "gpr_set_q6_state")),
    "rmnet_wlan": ("rmnet_wlan_fragment.c", ("rmnet_wlan_fragment_match",)),
    "rmnet_shs": ("rmnet_shs_common.c", ("rmnet_shs_get_mask_len", "rmnet_shs_idx_from_cpu")),
    "rmnet_mem": ("rmnet_mem_main.c", ("rmnet_mem_get_pool_size",)),
    "rmnet_aps": ("rmnet_aps_main.c", ("rmnet_aps_cal_skb_prio",)),
    "rmnet_offload": ("rmnet_offload_engine.c", ("rmnet_offload_engine_optimize_protocol",)),
    "rmnet_perf": ("rmnet_perf_main.c", ("rmnet_perf_is_quic_packet",)),
    "rmnet_perf_tether": ("rmnet_perf_tether_main.c", ("rmnet_perf_mangle_syn_ack",)),
    "rmnet_sch": ("rmnet_sch_main.c", ("rmnet_sch_next_to_drop", "rmnet_sch_set_quota", "rmnet_sch_set_qlen", "rmnet_sch_next_to_dequeue")),
    "msm-mmrm": ("src/mmrm_clk_rsrc_mgr_sw.c", ("mmrm_sw_get_req_level",)),
    "cnss_plat_ipc_qmi_svc": ("cnss_plat_ipc_qmi.c", ("cnss_plat_ipc_init_file_data", "cnss_plat_ipc_deinit_file_data")),
    "wlan_firmware_service": ("wlan_firmware_service_v01.c", ()),
    "smem-mailbox": ("smem-mailbox.c", ("free_bytes",)),
    "cnss_nl": ("cnss_nl.c", ("register_cld_cmd_cb", "deregister_cld_cmd_cb")),
    "cnss_utils": ("cnss_utils.c", ("cnss_utils_increment_driver_load_cnt", "cnss_utils_get_driver_load_cnt", "cnss_utils_set_cc_source", "cnss_utils_get_cc_source")),
    "qbt_handler": ("qbt_handler.c", ("qbt_touch_filter_aoi_region",)),
    "wcd938x_slave_dlkm": ("wcd938x-slave.c", ("is_swr_slv_reg_readable",)),
    "wcd9378_slave_dlkm": ("wcd9378-slave.c", ("is_swr_slv_reg_readable",)),
    "stub_dlkm": ("msm_stub.c", ("msm_stub_dev_probe",)),
    "redriver": ("redriver.c", ("usb_redriver_release_lanes", "usb_redriver_notify_connect", "usb_redriver_notify_disconnect", "usb_redriver_gadget_pullup_enter", "usb_redriver_gadget_pullup_exit", "usb_redriver_host_powercycle")),
    "repeater": ("repeater.c", ("usb_put_repeater",)),
    "swr_dlkm": ("soundwire.c", ("swr_read", "swr_write", "swr_bulk_write")),
    "adsp_loader_dlkm": ("adsp-loader.c", ("adsp_boot_store",)),
    "hdmi_dlkm": ("msm_hdmi_codec_rx.c", ("msm_ext_disp_device_ctl_info",)),
    "swr_dmic_dlkm": ("swr-dmic.c", ("swr_dmic_tx_master_port_get",)),
    "qcrypto-msm_dlkm": ("qcrypto.c", ("_byte_stream_to_words", "_words_to_byte_stream")),
    "qrng_dlkm": ("msm_rng.c", ("msm_rng_read", "qrng_reset")),
    "snd_event_dlkm": ("snd_event.c", ("find_snd_event_client",)),
    "q6_pdr_dlkm": ("audio_pdr.c", ("audio_pdr_service_register", "audio_pdr_service_deregister")),
    "wcd939x_slave_dlkm": ("wcd939x-slave.c", ("wcd939x_slave_register_notify",)),
    "sync_fence": ("qcom_sync_file.c", ("spec_sync_wait_bind_array",)),
    "sdca_registers_dlkm": ("sdca-registers-api.c", ("codec_debug_address_write",)),
    "smartpa_stat_dlkm": ("smartpa_stat.c", ("smartpa_count_add_t", "smartpa_stat_update_t", "smartpa_stat_t_show")),
}


def extract(source, name):
    pattern = r"(?m)^(?:static )?[A-Za-z_][^\n;{}]*\b" + re.escape(name) + r"\("
    for match in re.finditer(pattern, source):
        opening = source.find("{", match.end())
        semicolon = source.find(";", match.end())
        if opening >= 0 and (semicolon < 0 or opening < semicolon):
            break
    else:
        raise ValueError(name)
    depth = 0
    for i in range(opening, len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if not depth:
            return source[match.start():i + 1]
    raise ValueError(name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("driver", choices=CASES)
    args = p.parse_args()
    base = ROOT / "drivers" / args.driver
    if args.driver == "heap_mem_ext_v01":
        subprocess.run(["python3", str(base / "tests/schema_test.py")], check=True)
        return
    if args.driver == "wlan_firmware_service":
        subprocess.run(["python3", str(base / "tests/schema_test.py")], check=True)
        return
    filename, names = CASES[args.driver]
    source = (base / filename).read_text()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        if args.driver == "qti_amoled_ecm":
            header = (base / "panel_event_notifier.h").read_text()
            enum = re.findall(r"enum panel_event_(?:notifier_tag|notification_type) \{[^}]+\};", header)
            if not enum:
                raise ValueError("panel event enum")
            (out / "constants.inc").write_text("\n".join(enum) + "\n")
        if args.driver == "qcom-amoled-regulator":
            enums = re.findall(r"enum (?:ibb_subtype|ibb_rev4) \{[^}]+\};", source)
            if len(enums) != 2:
                raise ValueError("AMOLED subtype enums")
            (out / "constants.inc").write_text("\n".join(enums) + "\n")
        if args.driver == "rdbg":
            enum = re.search(r"enum SMQ_STATUS \{[^}]+\};", source)
            if not enum:
                raise ValueError("SMQ status enum")
            (out / "constants.inc").write_text(enum.group() + "\n")
        if args.driver == "leds-qpnp-vibrator-ldo":
            lines = re.findall(r"^#define (?:QPNP_VIB_LDO_VOLT_STEP_UV|QPNP_VIB_LDO_REG_VSET_LB)\b[^\n]*", source, re.M)
            (out / "constants.inc").write_text("\n".join(lines) + "\n")
        if args.driver == "phy-qcom-emu":
            lines = re.findall(r"^#define (?:HS_PHY_CTRL_REG|SW_SESSVLD_SEL|HS2_LOCAL_RESET_REG_ADDR|HS2_CLK_STATUS_ADDR|HS2_CLK_STATUS_SEL_ADDR|HS2_USB30_CTRL_ADDR|HS2_USB30_PHY_POWER_OFF)\b[^\n]*", source, re.M)
            (out / "constants.inc").write_text("\n".join(lines) + "\n")
        if args.driver == "swr_haptics_dlkm":
            macro_names = "SWR_HAP_ACCESS_BASE|FIFO_WR_READY_REG|NUM_PAT_SMPL_REG|SWR_WR_ACCESS_REG|CAL_TLRA_STATUS_MSB_REG|CAL_TLRA_STATUS_LSB_REG|AUTO_RES_CAL_DONE_REG|SWR_READ_DATA_REG|SWR_PLAY_REG|SWR_VMAX_REG"
            lines = re.findall(r"^#define (?:" + macro_names + r")\b[^\n]*", source, re.M)
            (out / "constants.inc").write_text("\n".join(lines) + "\n")
        if args.driver == "qmp_dlkm":
            enums = re.findall(r"enum \{\s*QMP_(?:SDCA_NORMAL_PORT|DAI_NORMAL),[^}]+\};", source)
            header = (base / "qmp-dmic.h").read_text()
            defines = re.findall(r"^#define FUNC_NUM_SMP_MIC[12]\b[^\n]*", header, re.M)
            (out / "constants.inc").write_text("\n".join(enums + defines) + "\n")
        if args.driver == "simple_amp_dlkm":
            enums = re.search(r"enum entity_indices \{[^}]+\};", source)
            table = re.search(r"static const struct entity_idx_table entity_idx_table\[\]\s*=\s*\{.*?\};", source, re.S)
            if not enums or not table:
                raise ValueError("entity table")
            (out / "constants.inc").write_text(enums.group() + "\n" + table.group() + "\n")
        if args.driver in ("lpass_cdc_wsa_macro_dlkm", "lpass_cdc_wsa2_macro_dlkm"):
            kind = "WSA2" if "wsa2" in args.driver else "WSA"
            header = (base / "lpass-cdc-registers.h").read_text()
            lines = [line for line in header.splitlines() if re.match(
                r"#define (?:WSA2?_START_OFFSET|LPASS_CDC_" + kind + r"_RX[01]_RX_PATH_(?:CTL|MIX_CTL))\b", line)]
            (out / "constants.inc").write_text("\n".join(lines) + "\n")
        if args.driver in ("wcd939x_dlkm", "wcd938x_dlkm", "wcd9378_dlkm"):
            enum = re.search(r"enum \{\s*ADC_MODE_INVALID\s*=\s*0,[^}]+\};", source)
            if not enum:
                raise ValueError("ADC mode enum")
            header = (base / "include/soc/soundwire.h").read_text()
            rates = re.findall(r"^#define SWR_CLK_RATE_(?:0P6|1P2|4P8|9P6)MHZ\s+\d+", header, re.M)
            (out / "constants.inc").write_text(enum.group() + "\n" + "\n".join(rates) + "\n")
        if args.driver == "rmnet_sch":
            arrays = []
            for name in ("bytes_limit", "pkts_limit", "qlen_ratio"):
                match = re.search(r"static const int " + name + r"\[[^\]]+\]\s*=\s*\{[^}]+\};", source)
                if not match:
                    raise ValueError(name)
                arrays.append(match.group())
            (out / "arrays.inc").write_text("\n".join(arrays))
        if args.driver == "msm-mmrm":
            header = (base / "src/mmrm_clk_rsrc_mgr.h").read_text()
            levels = header[header.index("enum mmrm_sw_vdd_levels {"):
                            header.index("#define MMRM_SW_CLIENTS_NUM_MAX")]
            (out / "levels.inc").write_text(levels)
        (out / "functions.inc").write_text("\n\n".join(extract(source, n) for n in names))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
                        "-fsanitize=undefined", "-I", tmp, str(base / "tests/host_test.c"),
                        "-o", str(out / "test")], check=True)
        subprocess.run([str(out / "test")], check=True)


if __name__ == "__main__":
    main()
