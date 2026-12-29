# Reconstrução dos 305 módulos / Reconstruction status

Snapshot do aparelho / Device snapshot `2026-12-29T09:55:08+00:00`.

[CSV](reconstruction-status.csv) · [Estado físico](device-status.md) · [Registro de auditoria](../docs/driver-validation-log.md)

A comparação offline não comprova aceitação pelo kernel ou funcionamento físico. As pistas são heurísticas. / Offline comparison does not establish kernel acceptance or hardware behavior. Leads are heuristic.

| Estado / State | Quantidade / Count |
|---|---:|
| 🟢 Coding-BR ativo no snapshot / live in snapshot | 250 |
| 🟡 Coding-BR instalado, não carregado / installed, not loaded | 1 |
| 🟡 Comparação offline aprovada / offline match | 3 |
| 🟠 ABI pendente / ABI review | 4 |
| 🟠 Comparação parcial / scoped comparison | 1 |
| 🟠 Build exploratório divergente / exploratory build differs | 21 |
| 🔴 Build exploratório falhou / exploratory build failed | 9 |
| 🔎 Pista de fonte / source lead | 16 |
| ⚪ Sem pista neste índice / no lead in this index | 0 |

| Módulo / Module | Estado / State | Evidência / Evidence |
|---|---|---|
| `adsp_loader_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `adsp_sleepmon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `altmode-glink.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `audio_pkt_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `audio_prm_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `audpkt_ion_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `aw86320.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/aw86320-core-trial.json) |
| `aw882xx_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `aw9620x.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `awp1921.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/awp1921-trial.json) |
| `bam_dma.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `bcl_pmic5.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `bcl_soc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `boot_stats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `bt_fm_swr.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `btfm_slim_codec.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `btfmcodec.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `btpower.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `bwmon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `camera.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cdsprm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cfg80211.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `charger-ulog-glink.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss2.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cnss2-candidate.json) |
| `cnss_nl.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss_plat_ipc_qmi_svc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss_prealloc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss_utils.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-csr.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-cti.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-dummy.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-funnel.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-qmi.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-remote-etm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-replicator.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-stm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-tgu.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-tmc-sec.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-tmc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/coresight-tmc-offline-review.json) |
| `coresight-tpda.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-tpdm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-trace-noc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-uetm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cpu_hotplug.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cpu_mpam.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cpucp_log.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cpuss_telemetry.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `dcc_v2.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `ddr_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `debugcc-alor.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `dmesg_dumper.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `drm_display_helper.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `dwc3-msm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `eud.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `f_fs_ipc_log.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `fp_goodix.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/fp-goodix-candidate.json) |
| `frpc-adsprpc.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `ftmmod.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/ftmmod-trial.json) |
| `gh_ctrl.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gh_irq_lend.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gh_panic_notifier.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gh_rm_booster.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gh_tlmm_vm_mem_access.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `glink_pkt.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `glink_probe.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `governor_gpubw_mon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `governor_msm_adreno_ro.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `governor_msm_adreno_tz.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gpio_keys_nubia.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/gpio-keys-nubia-review-summary.json) |
| `gpr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gsim.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `gunyah_trace.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `haptic_86938.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `hdcp_qseecom_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `hdmi_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `heap_mem_ext_v01.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `hung_task_enh.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `hvc_gunyah.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `hwmon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `i3c-master-msm-geni.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `icnss2.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/icnss2-candidate.json) |
| `ipam.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `ipanetm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `ipclite.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `ipclite_test.ko` | 🟡 Coding-BR instalado, não carregado / installed, not loaded | [Registro / Record](../docs/ipclite-test-device-trial.md) |
| `leds-qcom-flash.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `leds-qcom-lpg.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `leds-qpnp-vibrator-ldo.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `ledtrig-pattern.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `llcc_heuristics.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lmh_stats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_bt_swr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_rx_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_tx_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_va_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_wsa2_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_wsa_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lt9611uxc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mac80211.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `machine_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `mbhc_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mem-hooks.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mem-offline.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `memlat.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mhi.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `mhi_dev_satellite.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mhi_dev_uci.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `microdump_collector.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mpam.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mpam_msc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mpam_msc_slc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm-eva.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm-mmrm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_drm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_ext_display.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_geni_serial.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_hfi_core.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_hw_fence.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_kgsl.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_memshare.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_performance.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_sharedmem.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_show_epoch.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_show_resume_irq.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/msm-show-resume-irq-trial.json) |
| `msm_sysstats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_video.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `nb7vpq904m.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `nubia_hw_version.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/nubia-hw-version-trial.json) |
| `nvmem_qfprom.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `panel_event_notifier.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pci-msm-drv.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/pci-msm-drv-candidate.json) |
| `pcie-pdc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pdr_interface.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-generic.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-msm-m31-eusb2.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-msm-ssusb-qmp.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-qcom-emu.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-qcom-eusb2-repeater.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-qcom-m31-eusb2.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-qcom-qmp-combo.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pinctrl-spmi-gpio.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pinctrl-spmi-mpp.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pinctrl_lpi_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `platform_mpam.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pm8941-pwrkey.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/pm8941-pwrkey-trial.json) |
| `pm_debug.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/pm-debug-candidate.json) |
| `pmic-glink-debug.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `q6_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `q6_notifier_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `q6_pdr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qbt_handler.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qca_cld3_peach_v2.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/qcacld3-qmi-oneplus-baseline.json) |
| `qce50_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcedev-mod_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-amoled-regulator.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-i2c-pmic.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-pmic-ecid.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-pon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-rng.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-spmi-adc5-gen3.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-spmi-temp-alarm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-vadc-common.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_cache_allocation.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_cpuss_sleep_stats_v4.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_dynamic_ramoops.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_edac.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_fdcvs.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_glink.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_glink_smem.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_glink_spss.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_lpm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_lpm_monitor.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_pd_mapper.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_pdr_msg.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_pil_info.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_q6v5.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/qcom-q6v5-oneplus-trial.json) |
| `qcom_q6v5_pas.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_ramdump.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_sdei.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_smd.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_spss.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_stats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_sysmon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_va_minidump.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_voltage_adj.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcrypto-msm_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qmi_helpers.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qmp_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qpace_drv.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/qpace-drv-trial.json) |
| `qptf.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qrng_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qrtr-gunyah.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qrtr-mhi.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qrtr-smd.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qsee_ipc_irq_bridge.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti-fixed-regulator.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti-glink-adc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti-ocp-notifier.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_amoled_ecm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_battery_charger.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qti_battery_debug.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_btl.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_cpufreq_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_devfreq_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_dynamic_hw_trip.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_pmic_glink.ko` | 🟠 Comparação parcial / scoped comparison | [Registro / Record](../validation/qti-pmic-glink-candidate.json) |
| `qti_power_telemetry.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_ptd_share.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_qmi_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_qmi_sensor_v2.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_thermal_vendor_hooks.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_userspace_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `radio-i2c-rtc6226-qca.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `rdbg.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `reboot-mode.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `redriver.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `repeater-qti-pmic-eusb2.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/repeater-qti-pmic-eusb2-trial.json) |
| `repeater.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_aps.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_core.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_ctl.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_mem.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_offload.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_perf.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_perf_tether.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_sch.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_shs.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_wlan.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rproc_qcom_common.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `sdca_registers_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `simple_amp_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `slc_mpam.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `slc_perfmon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `slim-qcom-ngd-ctrl.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `slimbus.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smartpa_stat_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smcinvoke_dlkm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `smem-mailbox.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smmu_proxy_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smp2p.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smp2p_sleepstate.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `snd-usb-audio-qmi.ko` | 🟠 Candidata offline, 22/22 funções nomeadas, 64/67 CRCs, hardware e carregamento pendentes / offline candidate, hardware and loading pending | [Registro / Record](../validation/snd-usb-audio-qmi-core-trial.json) |
| `snd_event_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `soc_fan.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/soc-fan-trial.json) |
| `spcom.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `spf_core_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `spi-msm-geni.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `spmi-pmic-arb-debug.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `sps_drv.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `spss_utils.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `st54jese.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/st54jese-trial.json) |
| `st54jnfc.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/st54jnfc-trial.json) |
| `stm_console.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_core.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/stm-core-offline-review.json) |
| `stm_ftrace.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_heartbeat.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_p_ost.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stub_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `swr_ctrl_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `swr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `swr_dmic_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `swr_haptics_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `sync_fence.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `synx-driver.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/synx-driver-partial-trial.json) |
| `sys_pm_vx.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `sysmon_subsystem_stats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `thermal_config.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `thermal_pause.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `tmecom-intf_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `tz_log_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `ucsi_qti_glink.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `usb_f_ccid.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `usb_f_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `usb_f_gsi.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `usb_f_qdss.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd9378_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd9378_slave_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd938x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd938x_slave_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd939x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd939x_slave_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd9xxx_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd_core_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd_usbss_i2c.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/wcd-usbss-i2c-trial.json) |
| `wlan_firmware_service.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wsa883x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wsa884x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_common.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_exception.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_test.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/zlog-test-trial.json) |
| `zram.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `zsmalloc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_charger_policy.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_fingerprint.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-zte-reconstruction-review/results.json) |
| `zte_imem_info.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_ir.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_led.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_misc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_power_supply.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_reboot_ext.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/zte-reboot-ext-offline-review.json) |
| `zte_sensor_sensitivity.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_stats_info.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_tpd.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/zte-tpd-trial.json) |
