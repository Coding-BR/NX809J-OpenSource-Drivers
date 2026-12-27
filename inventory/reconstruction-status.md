# Reconstrução dos 305 módulos / Reconstruction status

Snapshot do aparelho / Device snapshot `2026-12-27T16:25:40+00:00`.

[CSV](reconstruction-status.csv) · [Estado físico](device-status.md) · [Registro de auditoria](../docs/driver-validation-log.md)

A comparação offline não comprova aceitação pelo kernel ou funcionamento físico. As pistas são heurísticas. / Offline comparison does not establish kernel acceptance or hardware behavior. Leads are heuristic.

| Estado / State | Quantidade / Count |
|---|---:|
| 🟢 Coding-BR ativo no snapshot / live in snapshot | 18 |
| 🟡 Comparação offline aprovada / offline match | 110 |
| 🟠 ABI pendente / ABI review | 6 |
| 🟠 Comparação parcial / scoped comparison | 0 |
| 🟠 Build exploratório divergente / exploratory build differs | 37 |
| 🔴 Build exploratório falhou / exploratory build failed | 59 |
| 🔎 Pista de fonte / source lead | 45 |
| ⚪ Sem pista neste índice / no lead in this index | 30 |

| Módulo / Module | Estado / State | Evidência / Evidence |
|---|---|---|
| `adsp_loader_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/adsp-loader-dlkm-candidate.json) |
| `adsp_sleepmon.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `altmode-glink.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `audio_pkt_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/audio_pkt_dlkm-candidate.json) |
| `audio_prm_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/audio_prm_dlkm-candidate.json) |
| `audpkt_ion_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/audpkt_ion_dlkm-candidate.json) |
| `aw86320.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `aw882xx_dlkm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `aw9620x.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `awp1921.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `bam_dma.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `bcl_pmic5.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `bcl_soc.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `boot_stats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `bt_fm_swr.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `btfm_slim_codec.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/btfm-slim-codec-candidate.json) |
| `btfmcodec.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `btpower.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/btpower-candidate.json) |
| `bwmon.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `camera.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cdsprm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cdsprm-candidate.json) |
| `cfg80211.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `charger-ulog-glink.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `cnss2.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cnss_nl.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cnss_nl-candidate.json) |
| `cnss_plat_ipc_qmi_svc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cnss_plat_ipc_qmi_svc-candidate.json) |
| `cnss_prealloc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cnss_prealloc-candidate.json) |
| `cnss_utils.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cnss_utils-candidate.json) |
| `coresight-csr.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `coresight-cti.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `coresight-dummy.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/coresight-dummy-trial.json) |
| `coresight-funnel.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `coresight-qmi.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `coresight-remote-etm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `coresight-replicator.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `coresight-stm.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/supplemental.json) |
| `coresight-tgu.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `coresight-tmc-sec.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `coresight-tmc.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `coresight-tpda.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `coresight-tpdm.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `coresight-trace-noc.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `coresight-uetm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `coresight.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cpu_hotplug.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cpu_hotplug-candidate.json) |
| `cpu_mpam.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `cpucp_log.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `cpuss_telemetry.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `dcc_v2.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `ddr_cdev.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/ddr-cdev-candidate.json) |
| `debugcc-alor.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `dmesg_dumper.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `drm_display_helper.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `dwc3-msm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `eud.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `f_fs_ipc_log.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `fp_goodix.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `frpc-adsprpc.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `ftmmod.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `gh_ctrl.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `gh_irq_lend.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `gh_panic_notifier.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `gh_rm_booster.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `gh_tlmm_vm_mem_access.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `glink_pkt.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `glink_probe.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `governor_gpubw_mon.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/governor-gpubw-mon-candidate.json) |
| `governor_msm_adreno_ro.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/governor-msm-adreno-ro-candidate.json) |
| `governor_msm_adreno_tz.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/governor-msm-adreno-tz-candidate.json) |
| `gpio_keys_nubia.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `gpr_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/gpr_dlkm-candidate.json) |
| `gsim.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `gunyah_trace.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `haptic_86938.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `hdcp_qseecom_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `hdmi_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/hdmi-dlkm-candidate.json) |
| `heap_mem_ext_v01.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/heap_mem_ext_v01-candidate.json) |
| `hung_task_enh.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `hvc_gunyah.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `hwmon.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/hwmon-candidate.json) |
| `i3c-master-msm-geni.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `icnss2.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `ipam.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `ipanetm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/supplemental.json) |
| `ipclite.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `ipclite_test.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `leds-qcom-flash.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/supplemental.json) |
| `leds-qcom-lpg.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/leds-qcom-lpg-candidate.json) |
| `leds-qpnp-vibrator-ldo.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/leds-qpnp-vibrator-ldo-candidate.json) |
| `ledtrig-pattern.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `llcc_heuristics.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/llcc_heuristics-candidate.json) |
| `lmh_stats.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `lpass_bt_swr_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_bt_swr_dlkm-candidate.json) |
| `lpass_cdc_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_cdc_dlkm-candidate.json) |
| `lpass_cdc_rx_macro_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_cdc_rx_macro_dlkm-candidate.json) |
| `lpass_cdc_tx_macro_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_cdc_tx_macro_dlkm-candidate.json) |
| `lpass_cdc_va_macro_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_cdc_va_macro_dlkm-candidate.json) |
| `lpass_cdc_wsa2_macro_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_cdc_wsa2_macro_dlkm-candidate.json) |
| `lpass_cdc_wsa_macro_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lpass_cdc_wsa_macro_dlkm-candidate.json) |
| `lt9611uxc.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `mac80211.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `machine_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `mbhc_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/mbhc_dlkm-candidate.json) |
| `mem-hooks.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `mem-offline.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/mem-offline-candidate.json) |
| `memlat.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `mhi.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `mhi_dev_satellite.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/mhi-dev-satellite-candidate.json) |
| `mhi_dev_uci.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/mhi-dev-uci-candidate.json) |
| `microdump_collector.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/microdump-collector-candidate.json) |
| `mpam.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `mpam_msc.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `mpam_msc_slc.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `msm-eva.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm-mmrm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/msm-mmrm-candidate.json) |
| `msm_drm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_ext_display.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/msm-ext-display-candidate.json) |
| `msm_geni_serial.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_hfi_core.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_hw_fence.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_kgsl.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_memshare.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `msm_performance.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `msm_sharedmem.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/msm_sharedmem-candidate.json) |
| `msm_show_epoch.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_show_resume_irq.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `msm_sysstats.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_video.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `nb7vpq904m.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `nubia_hw_version.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `nvmem_qfprom.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/nvmem_qfprom-candidate.json) |
| `panel_event_notifier.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/panel-event-notifier-candidate.json) |
| `pci-msm-drv.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `pcie-pdc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/pcie-pdc-candidate.json) |
| `pdr_interface.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/supplemental.json) |
| `phy-generic.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-generic-candidate.json) |
| `phy-msm-m31-eusb2.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `phy-msm-ssusb-qmp.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `phy-qcom-emu.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-qcom-emu-candidate.json) |
| `phy-qcom-eusb2-repeater.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-qcom-eusb2-repeater-candidate.json) |
| `phy-qcom-m31-eusb2.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `phy-qcom-qmp-combo.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/phy-qcom-qmp-combo-trial.json) |
| `pinctrl-spmi-gpio.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/supplemental.json) |
| `pinctrl-spmi-mpp.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/pinctrl-spmi-mpp-candidate.json) |
| `pinctrl_lpi_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/pinctrl_lpi_dlkm-candidate.json) |
| `platform_mpam.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `pm8941-pwrkey.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `pm_debug.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `pmic-glink-debug.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `q6_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/q6-dlkm-candidate.json) |
| `q6_notifier_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/q6_notifier_dlkm-candidate.json) |
| `q6_pdr_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/q6-pdr-dlkm-candidate.json) |
| `qbt_handler.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qbt_handler-candidate.json) |
| `qca_cld3_peach_v2.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `qce50_dlkm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `qcedev-mod_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `qcom-amoled-regulator.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-amoled-regulator-candidate.json) |
| `qcom-i2c-pmic.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-i2c-pmic-candidate.json) |
| `qcom-pmic-ecid.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-pmic-ecid-candidate.json) |
| `qcom-pon.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-pon-candidate.json) |
| `qcom-rng.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-rng-candidate.json) |
| `qcom-spmi-adc5-gen3.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qcom-spmi-temp-alarm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qcom-vadc-common.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `qcom_cache_allocation.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qcom_cpuss_sleep_stats_v4.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `qcom_dynamic_ramoops.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom_dynamic_ramoops-candidate.json) |
| `qcom_edac.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-edac-candidate.json) |
| `qcom_fdcvs.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-fdcvs-candidate.json) |
| `qcom_glink.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `qcom_glink_smem.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/supplemental.json) |
| `qcom_glink_spss.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom_glink_spss-candidate.json) |
| `qcom_lpm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `qcom_lpm_monitor.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qcom_pd_mapper.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-pd-mapper-candidate.json) |
| `qcom_pdr_msg.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-pdr-msg-candidate.json) |
| `qcom_pil_info.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-pil-info-candidate.json) |
| `qcom_q6v5.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `qcom_q6v5_pas.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `qcom_ramdump.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qcom_sdei.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qcom_smd.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-smd-candidate.json) |
| `qcom_spss.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qcom_stats.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `qcom_sysmon.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `qcom_va_minidump.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qcom_voltage_adj.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-voltage-adj-candidate.json) |
| `qcrypto-msm_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcrypto-msm-dlkm-candidate.json) |
| `qmi_helpers.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qmi-helpers-candidate.json) |
| `qmp_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qmp_dlkm-candidate.json) |
| `qpace_drv.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qptf.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `qrng_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qrng-dlkm-candidate.json) |
| `qrtr-gunyah.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qrtr-mhi.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qrtr-mhi-candidate.json) |
| `qrtr-smd.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qrtr-smd-candidate.json) |
| `qsee_ipc_irq_bridge.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qti-fixed-regulator.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-fixed-regulator-candidate.json) |
| `qti-glink-adc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-glink-adc-candidate.json) |
| `qti-ocp-notifier.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-ocp-notifier-candidate.json) |
| `qti_amoled_ecm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qti_amoled_ecm-candidate.json) |
| `qti_battery_charger.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qti_battery_debug.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qti_btl.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qti_cpufreq_cdev.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti_cpufreq_cdev-candidate.json) |
| `qti_devfreq_cdev.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-devfreq-cdev-candidate.json) |
| `qti_dynamic_hw_trip.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-dynamic-hw-trip-candidate.json) |
| `qti_pmic_glink.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qti_power_telemetry.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qti_ptd_share.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `qti_qmi_cdev.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-qmi-cdev-candidate.json) |
| `qti_qmi_sensor_v2.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-qmi-sensor-v2-candidate.json) |
| `qti_thermal_vendor_hooks.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-thermal-vendor-hooks-candidate.json) |
| `qti_userspace_cdev.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti_userspace_cdev-candidate.json) |
| `radio-i2c-rtc6226-qca.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `rdbg.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rdbg-candidate.json) |
| `reboot-mode.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `redriver.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/redriver-candidate.json) |
| `repeater-qti-pmic-eusb2.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `repeater.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/repeater-candidate.json) |
| `rmnet_aps.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_aps-candidate.json) |
| `rmnet_core.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-offline-round-review/results.json) |
| `rmnet_ctl.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `rmnet_mem.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_mem-candidate.json) |
| `rmnet_offload.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_offload-candidate.json) |
| `rmnet_perf.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_perf-candidate.json) |
| `rmnet_perf_tether.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_perf_tether-candidate.json) |
| `rmnet_sch.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_sch-candidate.json) |
| `rmnet_shs.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_shs-candidate.json) |
| `rmnet_wlan.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet_wlan-candidate.json) |
| `rproc_qcom_common.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `sdca_registers_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/sdca-registers-dlkm-candidate.json) |
| `simple_amp_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/simple_amp_dlkm-candidate.json) |
| `slc_mpam.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `slc_perfmon.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `slim-qcom-ngd-ctrl.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `slimbus.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `smartpa_stat_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/smartpa-stat-dlkm-candidate.json) |
| `smcinvoke_dlkm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `smem-mailbox.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/smem-mailbox-candidate.json) |
| `smmu_proxy_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `smp2p.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `smp2p_sleepstate.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/smp2p-sleepstate-candidate.json) |
| `snd-usb-audio-qmi.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `snd_event_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/snd-event-dlkm-candidate.json) |
| `soc_fan.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `spcom.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-legacy-source-review/name-leads.json) |
| `spf_core_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/spf_core_dlkm-candidate.json) |
| `spi-msm-geni.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `spmi-pmic-arb-debug.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `sps_drv.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `spss_utils.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `st54jese.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `st54jnfc.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `stm_console.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_core.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `stm_ftrace.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_heartbeat.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_p_ost.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stub_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/stub_dlkm-candidate.json) |
| `swr_ctrl_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/swr_ctrl_dlkm-candidate.json) |
| `swr_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/swr-dlkm-candidate.json) |
| `swr_dmic_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/swr-dmic-dlkm-candidate.json) |
| `swr_haptics_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/swr_haptics_dlkm-candidate.json) |
| `sync_fence.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/sync-fence-candidate.json) |
| `synx-driver.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `sys_pm_vx.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `sysmon_subsystem_stats.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `thermal_config.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `thermal_pause.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `tmecom-intf_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/tmecom-intf-candidate.json) |
| `tz_log_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `ucsi_qti_glink.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `usb_f_ccid.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `usb_f_cdev.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `usb_f_gsi.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `usb_f_qdss.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `wcd9378_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd9378_dlkm-candidate.json) |
| `wcd9378_slave_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd9378_slave_dlkm-candidate.json) |
| `wcd938x_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd938x_dlkm-candidate.json) |
| `wcd938x_slave_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd938x_slave_dlkm-candidate.json) |
| `wcd939x_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd939x_dlkm-candidate.json) |
| `wcd939x_slave_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd939x-slave-dlkm-candidate.json) |
| `wcd9xxx_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wcd9xxx_dlkm-candidate.json) |
| `wcd_core_dlkm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `wcd_usbss_i2c.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `wlan_firmware_service.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wlan_firmware_service-candidate.json) |
| `wsa883x_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wsa883x_dlkm-candidate.json) |
| `wsa884x_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wsa884x_dlkm-candidate.json) |
| `zlog_common.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_exception.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_test.ko` | ⚪ Sem pista neste índice / no lead in this index | — |
| `zram.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `zsmalloc.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `zte_charger_policy.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_fingerprint.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-zte-reconstruction-review/results.json) |
| `zte_imem_info.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_ir.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_led.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_misc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_power_supply.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_reboot_ext.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-zte-reconstruction-review/results.json) |
| `zte_sensor_sensitivity.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_stats_info.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zte_tpd.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/zte-tpd-trial.json) |
