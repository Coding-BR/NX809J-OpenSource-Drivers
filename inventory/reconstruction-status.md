# Reconstrução dos 305 módulos / Reconstruction status

Snapshot do aparelho / Device snapshot `2026-12-28T10:55:53+00:00`.

[CSV](reconstruction-status.csv) · [Estado físico](device-status.md) · [Registro de auditoria](../docs/driver-validation-log.md)

A comparação offline não comprova aceitação pelo kernel ou funcionamento físico. As pistas são heurísticas. / Offline comparison does not establish kernel acceptance or hardware behavior. Leads are heuristic.

| Estado / State | Quantidade / Count |
|---|---:|
| 🟢 Coding-BR ativo no snapshot / live in snapshot | 134 |
| 🟡 Comparação offline aprovada / offline match | 51 |
| 🟠 ABI pendente / ABI review | 69 |
| 🟠 Comparação parcial / scoped comparison | 2 |
| 🟠 Build exploratório divergente / exploratory build differs | 20 |
| 🔴 Build exploratório falhou / exploratory build failed | 11 |
| 🔎 Pista de fonte / source lead | 18 |
| ⚪ Sem pista neste índice / no lead in this index | 0 |

| Módulo / Module | Estado / State | Evidência / Evidence |
|---|---|---|
| `adsp_loader_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `adsp_sleepmon.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/adsp-sleepmon-candidate.json) |
| `altmode-glink.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/altmode-glink-candidate.json) |
| `audio_pkt_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `audio_prm_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `audpkt_ion_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `aw86320.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/aw86320-core-trial.json) |
| `aw882xx_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/aw882xx-dlkm-candidate.json) |
| `aw9620x.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `awp1921.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/awp1921-trial.json) |
| `bam_dma.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/bam_dma-candidate.json) |
| `bcl_pmic5.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/bcl-pmic5-candidate.json) |
| `bcl_soc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `boot_stats.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `bt_fm_swr.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/bt_fm_swr-candidate.json) |
| `btfm_slim_codec.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/btfm-slim-codec-candidate.json) |
| `btfmcodec.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/btfmcodec-candidate.json) |
| `btpower.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/btpower-candidate.json) |
| `bwmon.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/bwmon-candidate.json) |
| `camera.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cdsprm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cfg80211.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `charger-ulog-glink.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/charger-ulog-glink-candidate.json) |
| `cnss2.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cnss_nl.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss_plat_ipc_qmi_svc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss_prealloc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cnss_utils.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-csr.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-cti.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/coresight-cti-candidate.json) |
| `coresight-dummy.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-funnel.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-qmi.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-remote-etm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-replicator.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-stm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-tgu.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `coresight-tmc-sec.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/coresight-tmc-sec-candidate.json) |
| `coresight-tmc.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `coresight-tpda.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/coresight-tpda-candidate.json) |
| `coresight-tpdm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/coresight-tpdm-candidate.json) |
| `coresight-trace-noc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/coresight-trace-noc-candidate.json) |
| `coresight-uetm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/coresight-uetm-candidate.json) |
| `coresight.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `cpu_hotplug.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `cpu_mpam.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/cpu-mpam-candidate.json) |
| `cpucp_log.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/cpucp-log-candidate.json) |
| `cpuss_telemetry.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/cpuss-telemetry-candidate.json) |
| `dcc_v2.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/dcc-v2-candidate.json) |
| `ddr_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `debugcc-alor.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/debugcc-alor-candidate.json) |
| `dmesg_dumper.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/dmesg-dumper-candidate.json) |
| `drm_display_helper.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `dwc3-msm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `eud.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/eud-candidate.json) |
| `f_fs_ipc_log.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/f-fs-ipc-log-candidate.json) |
| `fp_goodix.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/fp-goodix-candidate.json) |
| `frpc-adsprpc.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `ftmmod.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/ftmmod-trial.json) |
| `gh_ctrl.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/gh-ctrl-candidate.json) |
| `gh_irq_lend.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/gh-irq-lend-candidate.json) |
| `gh_panic_notifier.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/gh-panic-notifier-candidate.json) |
| `gh_rm_booster.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/gh-rm-booster-candidate.json) |
| `gh_tlmm_vm_mem_access.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/gh-tlmm-vm-mem-access-candidate.json) |
| `glink_pkt.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/glink-pkt-candidate.json) |
| `glink_probe.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/glink-probe-candidate.json) |
| `governor_gpubw_mon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `governor_msm_adreno_ro.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `governor_msm_adreno_tz.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/governor-msm-adreno-tz-candidate.json) |
| `gpio_keys_nubia.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/gpio-keys-nubia-trial.json) |
| `gpr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `gsim.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `gunyah_trace.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/gunyah-trace-candidate.json) |
| `haptic_86938.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `hdcp_qseecom_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `hdmi_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `heap_mem_ext_v01.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `hung_task_enh.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/hung-task-enh-candidate.json) |
| `hvc_gunyah.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/hvc-gunyah-candidate.json) |
| `hwmon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `i3c-master-msm-geni.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-public-tree-review/trials.json) |
| `icnss2.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/icnss2-candidate.json) |
| `ipam.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `ipanetm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/ipanetm-candidate.json) |
| `ipclite.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/ipclite-candidate.json) |
| `ipclite_test.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/ipclite-test-candidate.json) |
| `leds-qcom-flash.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/leds-qcom-flash-candidate.json) |
| `leds-qcom-lpg.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `leds-qpnp-vibrator-ldo.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `ledtrig-pattern.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `llcc_heuristics.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lmh_stats.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lmh-stats-candidate.json) |
| `lpass_bt_swr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_rx_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_tx_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_va_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_wsa2_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lpass_cdc_wsa_macro_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `lt9611uxc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/lt9611uxc-candidate.json) |
| `mac80211.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `machine_dlkm.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `mbhc_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mem-hooks.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/mem-hooks-candidate.json) |
| `mem-offline.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `memlat.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/memlat-candidate.json) |
| `mhi.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `mhi_dev_satellite.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mhi_dev_uci.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `microdump_collector.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `mpam.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/mpam-driver-candidate.json) |
| `mpam_msc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/mpam-msc-candidate.json) |
| `mpam_msc_slc.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/mpam-msc-slc-candidate.json) |
| `msm-eva.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm-mmrm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_drm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_ext_display.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_geni_serial.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/msm-geni-serial-candidate.json) |
| `msm_hfi_core.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/msm-hfi-core-candidate.json) |
| `msm_hw_fence.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/msm-hw-fence-candidate.json) |
| `msm_kgsl.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `msm_memshare.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/msm-memshare-candidate.json) |
| `msm_performance.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/msm-performance-candidate.json) |
| `msm_sharedmem.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_show_epoch.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `msm_show_resume_irq.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/msm-show-resume-irq-trial.json) |
| `msm_sysstats.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/msm-sysstats-candidate.json) |
| `msm_video.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `nb7vpq904m.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/nb7vpq904m-candidate.json) |
| `nubia_hw_version.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/nubia-hw-version-trial.json) |
| `nvmem_qfprom.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `panel_event_notifier.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pci-msm-drv.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/pci-msm-drv-candidate.json) |
| `pcie-pdc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pdr_interface.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/pdr-interface-candidate.json) |
| `phy-generic.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-generic-candidate.json) |
| `phy-msm-m31-eusb2.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/phy-msm-m31-eusb2-candidate.json) |
| `phy-msm-ssusb-qmp.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-msm-ssusb-qmp-candidate.json) |
| `phy-qcom-emu.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-qcom-eusb2-repeater.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `phy-qcom-m31-eusb2.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-qcom-m31-eusb2-candidate.json) |
| `phy-qcom-qmp-combo.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/phy-qcom-qmp-combo-candidate.json) |
| `pinctrl-spmi-gpio.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/pinctrl-spmi-gpio-candidate.json) |
| `pinctrl-spmi-mpp.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `pinctrl_lpi_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `platform_mpam.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/platform-mpam-candidate.json) |
| `pm8941-pwrkey.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/pm8941-pwrkey-trial.json) |
| `pm_debug.ko` | 🟠 Comparação parcial / scoped comparison | [Registro / Record](../validation/pm-debug-candidate.json) |
| `pmic-glink-debug.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/pmic-glink-debug-candidate.json) |
| `q6_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `q6_notifier_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `q6_pdr_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qbt_handler.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qca_cld3_peach_v2.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `qce50_dlkm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qce50-dlkm-candidate.json) |
| `qcedev-mod_dlkm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcedev-mod-dlkm-candidate.json) |
| `qcom-amoled-regulator.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-i2c-pmic.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-pmic-ecid.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-pon.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-rng.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom-spmi-adc5-gen3.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-spmi-adc5-gen3-candidate.json) |
| `qcom-spmi-temp-alarm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-spmi-temp-alarm-candidate.json) |
| `qcom-vadc-common.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-vadc-common-candidate.json) |
| `qcom_cache_allocation.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-cache-allocation-candidate.json) |
| `qcom_cpuss_sleep_stats_v4.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-cpuss-sleep-stats-v4-candidate.json) |
| `qcom_dynamic_ramoops.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_edac.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_fdcvs.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_glink.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-glink-candidate.json) |
| `qcom_glink_smem.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-glink-smem-candidate.json) |
| `qcom_glink_spss.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_lpm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-lpm-candidate.json) |
| `qcom_lpm_monitor.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-lpm-monitor-candidate.json) |
| `qcom_pd_mapper.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_pdr_msg.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_pil_info.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-pil-info-candidate.json) |
| `qcom_q6v5.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/qcom-q6v5-oneplus-trial.json) |
| `qcom_q6v5_pas.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/q6v5-pas-candidate.json) |
| `qcom_ramdump.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-ramdump-candidate.json) |
| `qcom_sdei.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-sdei-candidate.json) |
| `qcom_smd.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcom_spss.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-spss-candidate.json) |
| `qcom_stats.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-stats-candidate.json) |
| `qcom_sysmon.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qcom-sysmon-candidate.json) |
| `qcom_va_minidump.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qcom-va-minidump-candidate.json) |
| `qcom_voltage_adj.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qcrypto-msm_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qmi_helpers.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qmp_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qpace_drv.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/qpace-drv-trial.json) |
| `qptf.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qptf-candidate.json) |
| `qrng_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qrtr-gunyah.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qrtr-gunyah-candidate.json) |
| `qrtr-mhi.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qrtr-smd.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qrtr-smd-candidate.json) |
| `qsee_ipc_irq_bridge.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qsee-ipc-irq-bridge-candidate.json) |
| `qti-fixed-regulator.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti-glink-adc.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti-ocp-notifier.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_amoled_ecm.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti_amoled_ecm-candidate.json) |
| `qti_battery_charger.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-legacy-source-review/trials.json) |
| `qti_battery_debug.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/qti-battery-debug-candidate.json) |
| `qti_btl.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qti-btl-candidate.json) |
| `qti_cpufreq_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_devfreq_cdev.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_dynamic_hw_trip.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `qti_pmic_glink.ko` | 🟠 Comparação parcial / scoped comparison | [Registro / Record](../validation/qti-pmic-glink-candidate.json) |
| `qti_power_telemetry.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qti-power-telemetry-candidate.json) |
| `qti_ptd_share.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/qti-ptd-share-candidate.json) |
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
| `rmnet_core.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/rmnet-core-candidate.json) |
| `rmnet_ctl.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/rmnet-ctl-candidate.json) |
| `rmnet_mem.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_offload.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_perf.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_perf_tether.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_sch.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_shs.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rmnet_wlan.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `rproc_qcom_common.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/rproc-qcom-common-candidate.json) |
| `sdca_registers_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `simple_amp_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `slc_mpam.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/slc-mpam-candidate.json) |
| `slc_perfmon.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/slc-perfmon-candidate.json) |
| `slim-qcom-ngd-ctrl.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `slimbus.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/slimbus-candidate.json) |
| `smartpa_stat_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smcinvoke_dlkm.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `smem-mailbox.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `smmu_proxy_dlkm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/smmu-proxy-dlkm-candidate.json) |
| `smp2p.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/smp2p-candidate.json) |
| `smp2p_sleepstate.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/smp2p-sleepstate-candidate.json) |
| `snd-usb-audio-qmi.ko` | 🟠 Candidata offline, 22/22 funções nomeadas, 64/67 CRCs, hardware e carregamento pendentes / offline candidate, hardware and loading pending | [Registro / Record](../validation/snd-usb-audio-qmi-core-trial.json) |
| `snd_event_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `soc_fan.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/soc-fan-trial.json) |
| `spcom.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/spcom-qualcomm-candidate.json) |
| `spf_core_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `spi-msm-geni.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/spi-msm-geni-candidate.json) |
| `spmi-pmic-arb-debug.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/spmi-pmic-arb-debug-candidate.json) |
| `sps_drv.ko` | 🔎 Pista de fonte / source lead | [Registro / Record](../references/nx809j-function-index/index.json) |
| `spss_utils.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/spss-utils-candidate.json) |
| `st54jese.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/st54jese-trial.json) |
| `st54jnfc.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/st54jnfc-trial.json) |
| `stm_console.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `stm_core.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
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
| `sys_pm_vx.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/sys-pm-vx-candidate.json) |
| `sysmon_subsystem_stats.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/sysmon-subsystem-stats-candidate.json) |
| `thermal_config.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/thermal-config-candidate.json) |
| `thermal_pause.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/thermal-pause-candidate.json) |
| `tmecom-intf_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `tz_log_dlkm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/tz-log-dlkm-candidate.json) |
| `ucsi_qti_glink.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/ucsi-qti-glink-candidate.json) |
| `usb_f_ccid.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/usb-f-ccid-candidate.json) |
| `usb_f_cdev.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/usb-f-cdev-candidate.json) |
| `usb_f_gsi.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/usb-f-gsi-candidate.json) |
| `usb_f_qdss.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/usb-f-qdss-candidate.json) |
| `wcd9378_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd9378_slave_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd938x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd938x_slave_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd939x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd939x_slave_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd9xxx_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wcd_core_dlkm.ko` | 🟠 ABI pendente / ABI review | [Registro / Record](../validation/wcd-core-dlkm-candidate.json) |
| `wcd_usbss_i2c.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/wcd-usbss-i2c-trial.json) |
| `wlan_firmware_service.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/wlan_firmware_service-candidate.json) |
| `wsa883x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `wsa884x_dlkm.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_common.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_exception.ko` | 🟢 Coding-BR ativo no snapshot / live in snapshot | [Registro / Record](../inventory/device-status.md) |
| `zlog_test.ko` | 🟠 Build exploratório divergente / exploratory build differs | [Registro / Record](../validation/zlog-test-trial.json) |
| `zram.ko` | 🔴 Build exploratório falhou / exploratory build failed | [Registro / Record](../references/nx809j-batch-review/results.json) |
| `zsmalloc.ko` | 🟡 Comparação offline aprovada / offline match | [Registro / Record](../validation/zsmalloc-candidate.json) |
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
