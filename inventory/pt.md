# NX809J · vendor_dlkm

[Contagem do slot ativo / Active-slot count](device-module-counts.md)

[Guia / Guide](README.md) · [CSV](vendor_dlkm.csv) · 305 .ko

Módulo|Função declarada ou estimada|Base|Fonte|Reconstrução|PC|Aparelho|Prioridade|Dependências diretas
---|---|---|---|---|---|---|---|---
adsp_loader_dlkm.ko|ADSP Loader module|modinfo|?|?|?|?|P3|spf_core_dlkm
adsp_sleepmon.ko|ADSP sleep monitoring|estimativa|?|?|?|?|P3|rproc_qcom_common, qcom_q6v5_pas, smem
altmode-glink.ko|QTI Type-C Alt Mode over GLINK|modinfo|?|?|?|?|P2|qti_pmic_glink, qcom_ipc_logging
audio_pkt_dlkm.ko|MSM Audio Packet Driver|modinfo|?|?|?|?|P3|qcom_ipc_logging, spf_core_dlkm, audpkt_ion_dlkm, gpr_dlkm
audio_prm_dlkm.ko|audio prm|modinfo|?|?|?|?|P2|gpr_dlkm, spf_core_dlkm, q6_notifier_dlkm
audpkt_ion_dlkm.ko|MSM Audio ION module|modinfo|?|?|?|?|P2|qcom-scm
aw86320.ko|AWINIC Haptic Driver|modinfo|?|?|?|?|P3|—
aw882xx_dlkm.ko|ASoC AW882XX Smart PA Driver|modinfo|?|?|?|?|P3|smartpa_stat_dlkm
aw9620x.ko|aw9620x SAR Driver|modinfo|?|?|?|?|P3|—
awp1921.ko|AWP1921 Driver|modinfo|?|?|?|?|P3|—
bam_dma.ko|QCOM BAM DMA engine driver|modinfo|?|?|?|?|P3|qcom_ipc_logging
bcl_pmic5.ko|PMIC battery current limits|estimativa|?|?|?|?|P3|qcom_ipc_logging
bcl_soc.ko|Battery current limits and state of charge|estimativa|?|?|?|?|P3|—
boot_stats.ko|MSM boot stats info driver|modinfo|?|?|?|?|P3|—
bt_fm_swr.ko|BTFM SoundWire Slave driver BTFM SoundWire Codec driver|modinfo|?|?|?|?|P3|btpower, swr_dlkm, btfmcodec
btfm_slim_codec.ko|BTFM Slimbus Slave driver BTFM Slimbus driver|modinfo|[C](../drivers/btfm_slim_codec/)|candidato|?|?|P1|slimbus, btpower, btfmcodec
btfmcodec.ko|MSM Bluetooth FM CODEC driver|modinfo|?|?|?|?|P2|rproc_qcom_common
btpower.ko|MSM Bluetooth power control driver|modinfo|[C](../drivers/btpower/)|candidato|?|?|P1|cnss_utils, qcom_aoss, pinctrl-msm, rfkill
bwmon.ko|QCOM BWMON driver|modinfo|?|?|?|?|P3|qcom-dcvs, sched-walt
camera.ko|Camera Request Manager MSM Camera SMMU driver Camera sync driver MSM CPAS driver MSM Camera CDM Intf driver MSM Camera HW CDM driver Spectra camera driver CAM IFE_CSID driver CAM IFE_CSID_LITE driver CAM SFE driver CAM VFE driver MSM ISP driver CAM IPE driver CAM ICP_V1 driver Camera ICP_V2 driver CAM BPS driver CAM OFE driver MSM ICP driver CAM JPEG_ENC driver CAM JPEG_DMA driver MSM JPEG driver cam_actuator_driver MSM CCI driver CAM TPG driver CAM CSIPHY driver CAM EEPROM driver CAM OIS driver cam_sensor_driver Camera resource manager driver CAM FLASH VI530X FlightSense TOF sensor Driver|modinfo|?|?|?|?|P3|mem_buf_dev, crm-v2, msm-mmrm, clk-qcom, qcom_va_minidump, qcom_rpmh, smmu_proxy_dlkm, qcom-scm, smcinvoke_dlkm, qcom_iommu_util, socinfo, llcc-qcom, synx-driver, mdt_loader, leds-qcom-flash
cdsprm.ko|Compute DSP resource management|estimativa|?|?|?|?|P3|—
cfg80211.ko|wireless configuration support|modinfo|?|?|?|?|P2|rfkill
charger-ulog-glink.ko|QTI charger ulog glink driver|modinfo|?|?|?|?|P3|qti_pmic_glink, qcom_ipc_logging
cnss2.ko|CNSS2 Platform Driver|modinfo|?|?|?|?|P2|qcom_ipc_logging, qcom_ramdump, memory_dump_v2, minidump, smem, cnss_utils, cnss_prealloc, cnss_plat_ipc_qmi_svc, mhi, pinctrl-msm, cmd-db, qcom_aoss, wlan_firmware_service, qmi_helpers, pci-msm-drv
cnss_nl.ko|CNSS generic netlink module|modinfo|?|?|?|?|P2|—
cnss_plat_ipc_qmi_svc.ko|CNSS Platform IPC QMI Service WLAN FW QMI service|modinfo|?|?|?|?|P2|qmi_helpers, qcom_ipc_logging
cnss_prealloc.ko|CNSS prealloc driver|modinfo|?|?|?|?|P2|—
cnss_utils.ko|CNSS Utilities Driver|modinfo|?|?|?|?|P2|smem-mailbox
coresight-csr.ko|CoreSight CSR driver|modinfo|?|?|?|?|P2|coresight
coresight-cti.ko|Arm CoreSight CTI Driver|modinfo|?|?|?|?|P3|coresight
coresight-dummy.ko|CoreSight dummy driver|modinfo|?|?|?|?|P3|coresight, coresight-qmi, coresight-csr
coresight-funnel.ko|Arm CoreSight Funnel Driver|modinfo|?|?|?|?|P3|coresight
coresight-qmi.ko|CoreSight QMI driver|modinfo|?|?|?|?|P2|qmi_helpers, coresight
coresight-remote-etm.ko|CoreSight Remote ETM driver|modinfo|?|?|?|?|P3|coresight, coresight-qmi, coresight-csr
coresight-replicator.ko|Arm CoreSight Replicator Driver|modinfo|?|?|?|?|P3|coresight
coresight-stm.ko|Arm CoreSight System Trace Macrocell driver|modinfo|?|?|?|?|P3|coresight, stm_core, coresight-csr
coresight-tgu.ko|CoreSight TGU driver|modinfo|?|?|?|?|P3|coresight
coresight-tmc-sec.ko|CoreSight Secure ETR driver|modinfo|?|?|?|?|P3|qcom-scm, coresight-qmi, coresight, coresight-csr
coresight-tmc.ko|Arm CoreSight Trace Memory Controller driver|modinfo|?|?|?|?|P3|coresight-csr, coresight, qcom_iommu_util, usb_f_qdss
coresight-tpda.ko|Trace, Profiling &amp; Diagnostic Aggregator driver|modinfo|?|?|?|?|P3|coresight
coresight-tpdm.ko|Trace, Profiling &amp; Diagnostic Monitor driver|modinfo|?|?|?|?|P3|coresight, coresight-csr, qcom-scm
coresight-trace-noc.ko|Trace NOC driver|modinfo|?|?|?|?|P3|coresight
coresight-uetm.ko|CoreSight tracing|estimativa|?|?|?|?|P3|qcom_scmi_client, coresight, coresight-csr
coresight.ko|Arm CoreSight tracer driver|modinfo|?|?|?|?|P2|—
cpu_hotplug.ko|CPU Hotplug cooling device driver|modinfo|?|?|?|?|P3|—
cpu_mpam.ko|QCOM CPU MPAM driver|modinfo|?|?|?|?|P3|mpam
cpucp_log.ko|CPU coprocessor logging|estimativa|?|?|?|?|P3|qcom_scmi_client
cpuss_telemetry.ko|QTI SCMI CPUSS Telemetry Driver|modinfo|?|?|?|?|P2|—
dcc_v2.ko|MSM data capture and compare engine|modinfo|?|?|?|?|P3|minidump
ddr_cdev.ko|DDR character device|estimativa|?|?|?|?|P3|—
debugcc-alor.ko|QTI DEBUG CC ALOR Driver|modinfo|?|?|?|?|P3|clk-qcom, clk-dummy
dmesg_dumper.ko|QTI Virtual Machine dmesg log buffer dumper|modinfo|?|?|?|?|P3|gh_ctrl, gh_panic_notifier, gh_dbl, gh_rm_drv, minidump, qcom-scm
drm_display_helper.ko|DRM display adapter helper|modinfo|?|?|?|?|P2|—
dwc3-msm.ko|DesignWare USB3 MSM Glue Layer|modinfo|?|?|?|?|P2|qcom_ipc_logging, redriver, clk-qcom, repeater, wcd_usbss_i2c
eud.ko|QTI EUD driver|modinfo|?|?|?|?|P3|qcom-scm
f_fs_ipc_log.ko|FunctionFS IPC logging|estimativa|?|?|?|?|P3|qcom_ipc_logging
fp_goodix.ko|goodix fingerprint sensor device driver|modinfo|?|?|?|?|P3|zlog_common, panel_event_notifier
frpc-adsprpc.ko|DSP remote procedure calls|estimativa|?|?|?|?|P2|qcom-scm, mem_buf_dev, pdr_interface, qcom_glink
ftmmod.ko|ZTE FTM Driver Ver %s1.0|modinfo|?|?|?|?|P3|kmparam, qcom-scm
gh_ctrl.ko|Qualcomm Technologies, Inc. Gunyah Hypervisor Control Driver|modinfo|?|?|?|?|P2|—
gh_irq_lend.ko|Qualcomm Technologies, Inc. Gunyah IRQ Lending Library|modinfo|?|?|?|?|P2|gh_rm_drv
gh_panic_notifier.ko|Qualcomm Technologies, Inc. Gunyah Panic Notifier Driver|modinfo|?|?|?|?|P2|gh_dbl, gh_rm_drv, qcom-scm, gh_vcpu_mgr
gh_rm_booster.ko|Qualcomm Technologies, Inc. Gunyah RM booster Driver|modinfo|?|?|?|?|P3|gh_rm_drv
gh_tlmm_vm_mem_access.ko|Qualcomm Technologies, Inc. TLMM VM Memory Access Driver|modinfo|?|?|?|?|P3|gh_rm_drv, gh_mem_notifier, pinctrl-msm
glink_pkt.ko|MSM G-Link Packet Port|modinfo|?|?|?|?|P3|qcom_ipc_logging, qcom_glink
glink_probe.ko|Qualcomm Technologies, Inc. GLINK probe helper driver|modinfo|?|?|?|?|P3|qcom_ipc_logging, rproc_qcom_common, qcom_glink_smem, qcom_glink_spss, qcom_glink
governor_gpubw_mon.ko|GPU bus bandwidth voting driver. Uses VBIF counters|modinfo|[C](../drivers/governor_gpubw_mon/)|candidato|?|?|P1|—
governor_msm_adreno_ro.ko|Adreno GPU frequency governor|estimativa|?|?|?|?|P3|—
governor_msm_adreno_tz.ko|Adreno GPU frequency governor|modinfo|[C](../drivers/governor_msm_adreno_tz/)|candidato|?|?|P1|qcom-scm
gpio_keys_nubia.ko|Keyboard driver for GPIOs|modinfo|?|?|?|?|P3|—
gpr_dlkm.ko|QTI GPR Bus|modinfo|?|?|?|?|P2|q6_notifier_dlkm, snd_event_dlkm
gsim.ko|Generic Software Interface (GSI)|modinfo|?|?|?|?|P2|—
gunyah_trace.ko|Gunyah Trace Driver|modinfo|?|?|?|?|P3|—
haptic_86938.ko|AWINIC Haptic Driver|modinfo|?|?|?|?|P3|—
hdcp_qseecom_dlkm.ko|HDCP driver|modinfo|?|?|?|?|P2|qseecom_proxy, smcinvoke_dlkm, qcom-scm
hdmi_dlkm.ko|MSM External Display Audio CODEC Driver|modinfo|?|?|?|?|P3|msm_ext_display
heap_mem_ext_v01.ko|Heap memory extension interface|estimativa|?|?|?|?|P2|qmi_helpers
hung_task_enh.ko|QCOM Hung Task Enhancement|modinfo|?|?|?|?|P3|—
hvc_gunyah.ko|Qualcomm Technologies, Inc. Gunyah Hypervisor Console Driver|modinfo|?|?|?|?|P3|gh_rm_drv
hwmon.ko|hardware monitoring sysfs/class support|modinfo|?|?|?|?|P2|—
i3c-master-msm-geni.ko|GENI I3C controller|estimativa|?|?|?|?|P3|qcom_ipc_logging, msm_gpi, pinctrl-msm
icnss2.ko|iWCN CORE platform driver|modinfo|?|?|?|?|P3|qcom_ipc_logging, qcom_ramdump, socinfo, pdr_interface, cnss_prealloc, rproc_qcom_common, pinctrl-msm, qcom_aoss, wlan_firmware_service, qmi_helpers
ipam.ko|IPA HW device driver IPA MHI driver Tethering bridge driver ipa gsb driver IPA MHI client driver RNDIS_IPA network interface|modinfo|?|?|?|?|P2|qcom_ipc_logging, gsim, qcom-scm, qcom_va_minidump, qcom_iommu_util, smem, mdt_loader, qcom_ramdump, rmnet_mem, qmi_helpers, rproc_qcom_common, usb_f_gsi
ipanetm.ko|IPA late init module|modinfo|?|?|?|?|P3|ipam, qcom_ipc_logging
ipclite.ko|IPCLite Driver|modinfo|?|?|?|?|P2|—
ipclite_test.ko|IPC Lite tests|estimativa|?|?|?|?|P3|ipclite
leds-qcom-flash.ko|QCOM Flash LED driver|modinfo|?|?|?|?|P2|qti_battery_charger
leds-qcom-lpg.ko|Qualcomm LPG LED driver|modinfo|[C](../drivers/leds_qcom_lpg/)|candidato|?|?|P1|—
leds-qpnp-vibrator-ldo.ko|QPNP Vibrator-LDO driver|modinfo|?|?|?|?|P3|—
ledtrig-pattern.ko|LED Pattern trigger|modinfo|?|?|?|?|P3|—
llcc_heuristics.ko|QCOM HEURISTICS SCID driver|modinfo|?|?|?|?|P3|qcom_scmi_client
lmh_stats.ko|QCOM LMH Stats Driver|modinfo|?|?|?|?|P3|—
lpass_bt_swr_dlkm.ko|LPASS BT SWR driver|modinfo|?|?|?|?|P3|spf_core_dlkm, wcd_core_dlkm, snd_event_dlkm, swr_ctrl_dlkm
lpass_cdc_dlkm.ko|LPASS Codec driver LPASS codec clock resource manager driver|modinfo|?|?|?|?|P2|spf_core_dlkm, snd_event_dlkm, qti-regmap-debugfs
lpass_cdc_rx_macro_dlkm.ko|RX macro driver|modinfo|?|?|?|?|P2|lpass_cdc_dlkm, wcd_core_dlkm, swr_ctrl_dlkm
lpass_cdc_tx_macro_dlkm.ko|TX macro driver|modinfo|?|?|?|?|P3|lpass_cdc_dlkm
lpass_cdc_va_macro_dlkm.ko|LPASS codec VA macro driver|modinfo|?|?|?|?|P3|wcd_core_dlkm, lpass_cdc_dlkm, swr_ctrl_dlkm
lpass_cdc_wsa2_macro_dlkm.ko|WSA2 macro driver|modinfo|?|?|?|?|P3|lpass_cdc_dlkm, wcd_core_dlkm, swr_ctrl_dlkm
lpass_cdc_wsa_macro_dlkm.ko|WSA macro driver|modinfo|?|?|?|?|P3|lpass_cdc_dlkm, wcd_core_dlkm, swr_ctrl_dlkm
lt9611uxc.ko|Display bridge|estimativa|?|?|?|?|P3|—
mac80211.ko|IEEE 802.11 subsystem|modinfo|?|?|?|?|P3|cfg80211, libarc4
machine_dlkm.ko|ALSA SoC msm|modinfo|?|?|?|?|P3|spf_core_dlkm, audio_prm_dlkm, wcd_core_dlkm, socinfo, snd_event_dlkm, wcd_usbss_i2c, wcd9378_dlkm, wcd939x_dlkm, lpass_cdc_dlkm, lpass_cdc_rx_macro_dlkm, wsa883x_dlkm, wsa884x_dlkm
mbhc_dlkm.ko|wcd MBHC v2 module|modinfo|?|?|?|?|P2|wcd_usbss_i2c
mem-hooks.ko|Qualcomm Technologies, Inc. Memory Trace Hook Call-Back Registration|modinfo|?|?|?|?|P3|—
mem-offline.ko|Qualcomm Technologies, Inc. Memory Offlining Driver|modinfo|?|?|?|?|P3|qcom_aoss
memlat.ko|QCOM MEMLAT Driver|modinfo|?|?|?|?|P3|qcom_scmi_client, qcom-dcvs, qcom-pmu-lib
mhi.ko|Modem Host Interface|modinfo|?|?|?|?|P2|qcom_ipc_logging, pci-msm-drv
mhi_dev_satellite.ko|MHI SATELLITE DRIVER|modinfo|?|?|?|?|P3|qcom_ipc_logging, mhi
mhi_dev_uci.ko|MHI UCI Driver|modinfo|?|?|?|?|P3|mhi, qcom_ipc_logging
microdump_collector.ko|Qualcomm Technologies, Inc. Microdump Collector|modinfo|?|?|?|?|P3|rproc_qcom_common, smem, qcom_ramdump
mpam.ko|QCOM MPAM driver|modinfo|?|?|?|?|P2|qcom_scmi_client
mpam_msc.ko|QCOM MPAM MSC driver|modinfo|?|?|?|?|P2|—
mpam_msc_slc.ko|QCOM MPAM MSC SLC driver|modinfo|?|?|?|?|P3|qcom_scmi_client, mpam_msc
msm-eva.ko|EVA vision acceleration|estimativa|?|?|?|?|P3|mdt_loader, qcom-scm, llcc-qcom, synx-driver, mem_buf_dev, msm-mmrm, frpc-adsprpc, gh_rm_drv, gh_msgq
msm-mmrm.ko|QTI MMRM Driver|modinfo|?|?|?|?|P2|clk-qcom
msm_drm.ko|Nubia DisplayPort Nubia DisplayPort MSM DRM Driver MSM SMMU driver|modinfo|?|?|?|?|P3|qcom_ipc_logging, drm_display_helper, hdcp_qseecom_dlkm, gh_rm_drv, gh_irq_lend, gh_mem_notifier, gh_msgq, altmode-glink, dwc3-msm, wcd_usbss_i2c, msm_ext_display, msm_hfi_core, sync_fence, msm_hw_fence, llcc-qcom, panel_event_notifier, qcom-scm, qcom_va_minidump, pinctrl-msm, spmi-pmic-arb, socinfo, synx-driver, clk-qcom, crm-v2, mem_buf_dev, qcom_iommu_util, msm_dma_iommu_mapping
msm_ext_display.ko|MSM External Display|modinfo|[C](../drivers/msm_ext_display/)|candidato|?|?|P1|—
msm_geni_serial.ko|Serial driver for GENI based QTI serial cores|modinfo|?|?|?|?|P3|qcom_ipc_logging
msm_hfi_core.ko|QTI HFI Core Driver|modinfo|?|?|?|?|P2|—
msm_hw_fence.ko|QTI HW Fence Driver|modinfo|?|?|?|?|P2|gh_dbl, rproc_qcom_common, gh_rm_drv, qcom-scm
msm_kgsl.ko|3D Graphics driver|modinfo|?|?|?|?|P3|socinfo, llcc-qcom, qcom-dcvs, qcom-scm, cmd-db, msm_performance, qcom_aoss, msm_sysstats, ifas_inner, mem_buf_dev, qcom_iommu_util, clk-qcom, secure_buffer, mdt_loader, minidump, qcom_va_minidump, coresight, synx-driver
msm_memshare.ko|Mem Share QMI Service Driver|modinfo|?|?|?|?|P3|rproc_qcom_common, qmi_helpers, qcom-scm, heap_mem_ext_v01, qcom_glink
msm_performance.ko|Performance management|estimativa|?|?|?|?|P2|qcom-pmu-lib, sched-walt
msm_sharedmem.ko|Shared memory|estimativa|?|?|?|?|P3|qcom-scm
msm_show_epoch.ko|Qualcomm Technologies, Inc. show epoch values driver|modinfo|?|?|?|?|P3|—
msm_show_resume_irq.ko|Qualcomm Technologies, Inc. MSM Show resume IRQ|modinfo|?|?|?|?|P3|—
msm_sysstats.ko|System statistics|estimativa|?|?|?|?|P2|qcom_dma_heaps
msm_video.ko|Video processing|estimativa|?|?|?|?|P3|socinfo, qcom-scm, mdt_loader, qcom_va_minidump, minidump, mem_buf_dev, msm-mmrm, msm_dma_iommu_mapping, synx-driver, llcc-qcom, clk-qcom
nb7vpq904m.ko|USB Super Speed Linear Re-Driver|modinfo|?|?|?|?|P3|redriver
nubia_hw_version.ko|nubia_hw_version driver|modinfo|?|?|?|?|P1|—
nvmem_qfprom.ko|Qualcomm QFPROM driver|modinfo|?|?|?|?|P3|—
panel_event_notifier.ko|Qualcomm Technologies, Inc. Panel event notifier|modinfo|?|?|?|?|P2|—
pci-msm-drv.ko|Qualcomm Technologies, Inc. PCIe RC driver|modinfo|?|?|?|?|P2|qcom_ipc_logging, clk-qcom, crm-v2, pinctrl-msm, pcie-pdc, rproc_qcom_common
pcie-pdc.ko|Qualcomm Technologies, Inc. Power Domain Controller for PCIe|modinfo|?|?|?|?|P2|—
pdr_interface.ko|Qualcomm Protection Domain Restart helpers|modinfo|?|?|?|?|P2|qcom_pdr_msg, qmi_helpers, rproc_qcom_common
phy-generic.ko|NOP USB Transceiver driver|modinfo|[C](../drivers/phy_generic/)|candidato|?|?|P1|—
phy-msm-m31-eusb2.ko|MSM USB M31 eUSB2 PHY driver|modinfo|?|?|?|?|P3|repeater, qcom-scm
phy-msm-ssusb-qmp.ko|MSM USB SS QMP PHY driver|modinfo|?|?|?|?|P3|—
phy-qcom-emu.ko|Qualcomm Technologies, Inc. USB Emulation PHY driver|modinfo|?|?|?|?|P3|—
phy-qcom-eusb2-repeater.ko|Qualcomm PMIC eUSB2 Repeater driver|modinfo|[C](../drivers/phy_qcom_eusb2_repeater/)|candidato|?|?|P1|—
phy-qcom-m31-eusb2.ko|eUSB2 Qualcomm M31 HSPHY driver|modinfo|?|?|?|?|P3|—
phy-qcom-qmp-combo.ko|Qualcomm QMP USB+DP combo PHY driver|modinfo|?|?|?|?|P3|—
pinctrl-spmi-gpio.ko|Qualcomm SPMI PMIC GPIO pin control driver|modinfo|?|?|?|?|P3|—
pinctrl-spmi-mpp.ko|Qualcomm SPMI PMIC MPP pin control driver|modinfo|?|?|?|?|P3|—
pinctrl_lpi_dlkm.ko|QTI LPI GPIO pin control driver|modinfo|?|?|?|?|P3|spf_core_dlkm, q6_notifier_dlkm, snd_event_dlkm
platform_mpam.ko|QCOM Platform MPAM driver|modinfo|?|?|?|?|P2|mpam
pm8941-pwrkey.ko|PM8941 Power Key driver|modinfo|?|?|?|?|P3|kmparam
pm_debug.ko|pm sleep wake time for zte|modinfo|?|?|?|?|P3|smem
pmic-glink-debug.ko|PMIC Glink Debug Driver|modinfo|?|?|?|?|P3|qti_pmic_glink
q6_dlkm.ko|Q6 module|modinfo|?|?|?|?|P3|—
q6_notifier_dlkm.ko|Audio notifier driver|modinfo|?|?|?|?|P2|q6_pdr_dlkm, rproc_qcom_common
q6_pdr_dlkm.ko|PDR framework driver|modinfo|?|?|?|?|P2|pdr_interface
qbt_handler.ko|Qualcomm Technologies, Inc. QBT HANDLER|modinfo|?|?|?|?|P3|—
qca_cld3_peach_v2.ko|WLAN HOST DEVICE DRIVER|modinfo|?|?|?|?|P3|cfg80211, cnss_prealloc, qcom_iommu_util, ipam, sched-walt, qcom_va_minidump, cnss_nl, cnss_utils, cnss2, rproc_qcom_common, qmi_helpers
qce50_dlkm.ko|Crypto Engine driver|modinfo|?|?|?|?|P2|sps_drv
qcedev-mod_dlkm.ko|QTI DEV Crypto driver|modinfo|?|?|?|?|P3|qce50_dlkm, mem_buf_dev
qcom-amoled-regulator.ko|Qualcomm Technologies, Inc. AMOLED regulator driver|modinfo|?|?|?|?|P3|debug-regulator
qcom-i2c-pmic.ko|PMIC I2C interface|estimativa|?|?|?|?|P3|qti-regmap-debugfs
qcom-pmic-ecid.ko|QTI PMIC ECID driver|modinfo|?|?|?|?|P3|—
qcom-pon.ko|pm8916 Power On driver|modinfo|?|?|?|?|P3|reboot-mode
qcom-rng.ko|Qualcomm random number generator driver|modinfo|[C](../drivers/qcom_rng/)|candidato|?|?|P1|—
qcom-spmi-adc5-gen3.ko|Qualcomm Technologies Inc. PMIC5 Gen3 ADC driver|modinfo|?|?|?|?|P3|qcom-vadc-common, qcom_ipc_logging
qcom-spmi-temp-alarm.ko|QPNP PMIC Temperature Alarm driver|modinfo|?|?|?|?|P3|—
qcom-vadc-common.ko|Qualcomm ADC common functionality|modinfo|?|?|?|?|P2|—
qcom_cache_allocation.ko|Qualcomm Technologies, Inc. (QTI) cache allocation driver|modinfo|?|?|?|?|P3|mpam, mpam_msc
qcom_cpuss_sleep_stats_v4.ko|Qualcomm Technologies, Inc. (QTI) CPUSS sleep stats v4 driver|modinfo|?|?|?|?|P3|cpuss_telemetry
qcom_dynamic_ramoops.ko|Qualcomm Technologies, Inc. dynamic ramoops platform device driver support|modinfo|?|?|?|?|P3|—
qcom_edac.ko|QCOM EDAC driver|modinfo|?|?|?|?|P3|—
qcom_fdcvs.ko|Qualcomm Technologies, Inc. (QTI) FDCVS driver|modinfo|?|?|?|?|P3|qcom_aoss
qcom_glink.ko|Qualcomm GLINK driver|modinfo|?|?|?|?|P2|qcom_ipc_logging
qcom_glink_smem.ko|Qualcomm GLINK SMEM driver|modinfo|?|?|?|?|P2|smem, qcom_glink, qcom_ipc_logging
qcom_glink_spss.ko|QTI GLINK SPSS driver|modinfo|?|?|?|?|P2|smem, qcom_glink
qcom_lpm.ko|Qualcomm Technologies, Inc. cpuidle LPM governor|modinfo|?|?|?|?|P3|sched-walt
qcom_lpm_monitor.ko|Qualcomm Technologies, Inc. (QTI) QLPMM driver|modinfo|?|?|?|?|P3|qmi_helpers
qcom_pd_mapper.ko|Qualcomm Protection Domain Mapper|modinfo|[C](../drivers/qcom_pd_mapper/)|candidato|?|?|P1|qmi_helpers, qcom_pdr_msg
qcom_pdr_msg.ko|Qualcomm Protection Domain messages data|modinfo|[C](../drivers/qcom_pdr_msg/)|candidato|?|?|P1|qmi_helpers
qcom_pil_info.ko|Qualcomm PIL relocation info|modinfo|?|?|?|?|P2|—
qcom_q6v5.ko|Qualcomm Peripheral Image Loader for Q6V5|modinfo|?|?|?|?|P2|qcom_aoss, qcom_sysmon, zlog_common, smem, rproc_qcom_common
qcom_q6v5_pas.ko|Qualcomm Hexagon v5 Peripheral Authentication Service driver|modinfo|?|?|?|?|P2|qcom-scm, qcom_q6v5, rproc_qcom_common, qcom_sysmon, qcom_ramdump, mdt_loader, qcom_pil_info, smem
qcom_ramdump.ko|Qualcomm Technologies, Inc. Ramdump driver|modinfo|?|?|?|?|P2|—
qcom_sdei.ko|Qualcomm Technologies, Inc. SDEI driver|modinfo|?|?|?|?|P3|—
qcom_smd.ko|Qualcomm Shared Memory Driver|modinfo|?|?|?|?|P2|smem
qcom_spss.ko|QTI Peripheral Image Loader for Secure Subsystem|modinfo|?|?|?|?|P2|qcom_aoss, qcom-scm, rproc_qcom_common, qcom_sysmon, mdt_loader, qcom_glink_spss, qcom_glink
qcom_stats.ko|Qualcomm Technologies, Inc. (QTI) Stats driver|modinfo|?|?|?|?|P2|qcom_aoss, smem, clk-qcom
qcom_sysmon.ko|Qualcomm sysmon driver|modinfo|?|?|?|?|P2|qmi_helpers, rproc_qcom_common
qcom_va_minidump.ko|Qcom VA Minidump Driver|modinfo|?|?|?|?|P2|minidump
qcom_voltage_adj.ko|Qualcomm Technologies, Inc. (QTI) QVADJ driver|modinfo|?|?|?|?|P3|—
qcrypto-msm_dlkm.ko|QTI Crypto driver|modinfo|?|?|?|?|P3|qce50_dlkm
qmi_helpers.ko|QMI encoder/decoder helper|modinfo|?|?|?|?|P2|—
qmp_dlkm.ko|ASoC QMP SDCA DMIC driver|modinfo|?|?|?|?|P3|swr_dlkm, qti-regmap-debugfs
qpace_drv.ko|QPACE interface|estimativa|?|?|?|?|P2|—
qptf.ko|Qcom Power Telemetry framework driver|modinfo|?|?|?|?|P2|—
qrng_dlkm.ko|QTI MSM Random Number Driver|modinfo|?|?|?|?|P3|—
qrtr-gunyah.ko|QTI IPC-Router Gunyah interface driver|modinfo|?|?|?|?|P3|gh_dbl, qrtr, gh_rm_drv, qcom-scm
qrtr-mhi.ko|Qualcomm IPC-Router MHI interface driver|modinfo|?|?|?|?|P3|mhi, qrtr
qrtr-smd.ko|Qualcomm IPC-Router SMD interface driver|modinfo|?|?|?|?|P3|qrtr, qcom_glink
qsee_ipc_irq_bridge.ko|QSEE IPC interrupt bridge|modinfo|?|?|?|?|P3|qcom_ipc_logging, rproc_qcom_common
qti-fixed-regulator.ko|Fixed voltage regulator|modinfo|?|?|?|?|P3|proxy-consumer, debug-regulator
qti-glink-adc.ko|Glink ADC Driver|modinfo|?|?|?|?|P3|qti_pmic_glink
qti-ocp-notifier.ko|QTI Regulator OCP Notifier Driver|modinfo|?|?|?|?|P3|qcom_ipc_logging
qti_amoled_ecm.ko|QTI AMOLED ECM driver|modinfo|?|?|?|?|P3|hwmon, panel_event_notifier
qti_battery_charger.ko|QTI Glink battery charger driver|modinfo|?|?|?|?|P2|qti_pmic_glink, zlog_common, nubia_hw_version, zte_power_supply, zte_misc, panel_event_notifier
qti_battery_debug.ko|QTI Glink battery debug driver|modinfo|?|?|?|?|P3|qti_pmic_glink
qti_btl.ko|QTI Battery Temperature Logging driver|modinfo|?|?|?|?|P3|hwmon
qti_cpufreq_cdev.ko|Qualcomm Technologies, Inc. cpufreq cooling driver|modinfo|?|?|?|?|P3|—
qti_devfreq_cdev.ko|Qualcomm Technologies, Inc. devfreq cooling device driver|modinfo|?|?|?|?|P3|—
qti_dynamic_hw_trip.ko|QCOM Dynamic Hardware Thermal Trip Setting Driver|modinfo|?|?|?|?|P3|qcom_scmi_client, qcom_ipc_logging
qti_pmic_glink.ko|QTI PMIC Glink driver|modinfo|?|?|?|?|P2|qcom_ipc_logging, rproc_qcom_common, pdr_interface
qti_power_telemetry.ko|Qualcomm Technologies, Inc. Power Telemetry driver|modinfo|?|?|?|?|P3|qcom_ipc_logging, qptf
qti_ptd_share.ko|Qualcomm Power Telemetry data share module|modinfo|?|?|?|?|P3|qptf, qcom_ipc_logging, smem
qti_qmi_cdev.ko|QTI QMI cooling device driver|modinfo|?|?|?|?|P3|qmi_helpers
qti_qmi_sensor_v2.ko|QMI sensor interface|estimativa|?|?|?|?|P3|qmi_helpers
qti_thermal_vendor_hooks.ko|QCOM Thermal Vendor Hooks Driver|modinfo|?|?|?|?|P3|—
qti_userspace_cdev.ko|Userspace cooling device driver|modinfo|?|?|?|?|P3|—
radio-i2c-rtc6226-qca.ko|I2C radio driver for rtc6226 FM Tuner|modinfo|?|?|?|?|P3|—
rdbg.ko|rdbg module|modinfo|?|?|?|?|P3|smem
reboot-mode.ko|System reboot mode core library|modinfo|?|?|?|?|P2|—
redriver.ko|USB Super Speed (Plus) redriver core module|modinfo|?|?|?|?|P2|—
repeater-qti-pmic-eusb2.ko|QTI PMIC eUSB2 repeater driver eUSB2 Repeater Register Tune Framework|modinfo|?|?|?|?|P3|repeater
repeater.ko|USB repeater framework|modinfo|?|?|?|?|P2|—
rmnet_aps.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|rmnet_core
rmnet_core.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P2|ipam, rmnet_mem, rmnet_ctl, qmi_helpers
rmnet_ctl.ko|RmNet control IPA Driver|modinfo|?|?|?|?|P2|ipam, qcom_ipc_logging
rmnet_mem.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P2|—
rmnet_offload.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|rmnet_core
rmnet_perf.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|rmnet_core
rmnet_perf_tether.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|rmnet_core
rmnet_sch.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|—
rmnet_shs.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|rmnet_core, sched-walt
rmnet_wlan.ko|RMNET network component / Rede RMNET|estimativa|?|?|?|?|P3|rmnet_core
rproc_qcom_common.ko|Qualcomm Remoteproc helper driver|modinfo|?|?|?|?|P2|smem, qcom_glink_smem, qcom_glink, qcom_smd
sdca_registers_dlkm.ko|SDCA audio registers|estimativa|?|?|?|?|P2|—
simple_amp_dlkm.ko|ASoC SDCA simple speaker amp driver|modinfo|?|?|?|?|P3|swr_dlkm, qti-regmap-debugfs
slc_mpam.ko|QCOM SLC MPAM driver|modinfo|?|?|?|?|P3|platform_mpam, mpam_msc
slc_perfmon.ko|QCOM SLC PERFMON|modinfo|?|?|?|?|P3|qcom_scmi_client
slim-qcom-ngd-ctrl.ko|Qualcomm SLIMBus NGD controller|modinfo|?|?|?|?|P3|qcom_ipc_logging, rproc_qcom_common, pdr_interface, slimbus, qmi_helpers
slimbus.ko|SLIMbus core|modinfo|?|?|?|?|P2|—
smartpa_stat_dlkm.ko|ZTE smartpa board test|modinfo|?|?|?|?|P2|—
smcinvoke_dlkm.ko|smcinvoke driver|modinfo|?|?|?|?|P2|qseecom_proxy, qcom-scm, si_core_module, mem_object
smem-mailbox.ko|QCOM SMEM Mailbox Driver|modinfo|?|?|?|?|P2|smem
smmu_proxy_dlkm.ko|SMMU proxy|estimativa|?|?|?|?|P2|smcinvoke_dlkm, mem_buf_dev, gh_msgq, qcom_dma_heaps
smp2p.ko|Qualcomm Shared Memory Point to Point driver|modinfo|?|?|?|?|P3|qcom_ipc_logging, smem
smp2p_sleepstate.ko|SMP2P SLEEP STATE|modinfo|?|?|?|?|P3|smem
snd-usb-audio-qmi.ko|USB AUDIO QMI Service Driver|modinfo|?|?|?|?|P3|qmi_helpers, qcom_ipc_logging
snd_event_dlkm.ko|SND event module|modinfo|?|?|?|?|P2|—
soc_fan.ko|NUBIA FAN driver|modinfo|?|?|?|?|P3|—
spcom.ko|Secure Processor Communication|modinfo|?|?|?|?|P3|qcom_ipc_logging
spf_core_dlkm.ko|q6 core|modinfo|?|?|?|?|P2|gpr_dlkm
spi-msm-geni.ko|GENI SPI controller|estimativa|?|?|?|?|P3|qcom_ipc_logging
spmi-pmic-arb-debug.ko|SPMI PMIC arbiter diagnostics|estimativa|?|?|?|?|P3|—
sps_drv.ko|Smart Peripheral Switch (SPS)|modinfo|?|?|?|?|P2|qcom_ipc_logging
spss_utils.ko|Secure Processor Utilities|modinfo|?|?|?|?|P3|qcom_spss, rproc_qcom_common
st54jese.ko|User mode SPI device interface|modinfo|?|?|?|?|P3|—
st54jnfc.ko|NFC ST21NFC driver|modinfo|?|?|?|?|P3|zlog_common
stm_console.ko|stm_console driver|modinfo|?|?|?|?|P3|stm_core
stm_core.ko|System Trace Module device class|modinfo|?|?|?|?|P2|—
stm_ftrace.ko|stm_ftrace driver|modinfo|?|?|?|?|P3|stm_core
stm_heartbeat.ko|stm_heartbeat driver|modinfo|?|?|?|?|P3|stm_core
stm_p_ost.ko|MIPI Open System Trace STM framing protocol driver|modinfo|?|?|?|?|P3|stm_core
stub_dlkm.ko|Generic MSM CODEC driver|modinfo|?|?|?|?|P3|—
swr_ctrl_dlkm.ko|SoundWire Master Controller|modinfo|?|?|?|?|P2|swr_dlkm, spf_core_dlkm
swr_dlkm.ko|Soundwire module|modinfo|?|?|?|?|P2|—
swr_dmic_dlkm.ko|SWR DMIC driver|modinfo|?|?|?|?|P3|swr_dlkm, wcd939x_dlkm
swr_haptics_dlkm.ko|SWR haptics driver|modinfo|?|?|?|?|P3|swr_dlkm, qti_battery_charger, rproc_qcom_common
sync_fence.ko|QCOM Speculative Sync Driver|modinfo|?|?|?|?|P2|—
synx-driver.ko|Global Synx Driver|modinfo|?|?|?|?|P2|rproc_qcom_common, msm_hw_fence, ipclite
sys_pm_vx.ko|Qualcomm Technologies, Inc. (QTI) System PM Violators driver|modinfo|?|?|?|?|P3|qcom_aoss, qcom_stats
sysmon_subsystem_stats.ko|Qualcomm Technologies, Inc. Sysmon subsystem Stats driver|modinfo|?|?|?|?|P3|smem
thermal_config.ko|Thermal Zone config debug driver|modinfo|?|?|?|?|P3|—
thermal_pause.ko|Thermal management|estimativa|?|?|?|?|P3|sched-walt
tmecom-intf_dlkm.ko|MSM TMECom QTI mailbox protocol client|modinfo|?|?|?|?|P2|—
tz_log_dlkm.ko|TZ Log driver|modinfo|?|?|?|?|P3|tmecom-intf_dlkm, qcom-scm
ucsi_qti_glink.ko|QTI UCSI Glink driver|modinfo|?|?|?|?|P3|qti_pmic_glink, qcom_ipc_logging
usb_f_ccid.ko|USB CCID function Driver|modinfo|?|?|?|?|P3|—
usb_f_cdev.ko|USB Serial Character Driver|modinfo|?|?|?|?|P3|—
usb_f_gsi.ko|GSI function driver|modinfo|?|?|?|?|P2|qcom_ipc_logging, dwc3-msm
usb_f_qdss.ko|USB QDSS Function Driver|modinfo|?|?|?|?|P2|qcom_ipc_logging, dwc3-msm
wcd9378_dlkm.ko|WCD9378 Codec driver|modinfo|?|?|?|?|P2|wcd_core_dlkm, swr_dlkm, qti-regmap-debugfs, wcd9xxx_dlkm, sdca_registers_dlkm, mbhc_dlkm
wcd9378_slave_dlkm.ko|WCD9378 Swr Slave driver|modinfo|?|?|?|?|P3|swr_dlkm
wcd938x_dlkm.ko|WCD938X Codec driver|modinfo|?|?|?|?|P3|swr_dlkm, wcd_core_dlkm, qti-regmap-debugfs, wcd9xxx_dlkm, mbhc_dlkm
wcd938x_slave_dlkm.ko|WCD938X Swr Slave driver|modinfo|?|?|?|?|P3|swr_dlkm
wcd939x_dlkm.ko|WCD939X Codec driver|modinfo|?|?|?|?|P2|swr_dlkm, wcd_core_dlkm, wcd_usbss_i2c, wcd939x_slave_dlkm, qti-regmap-debugfs, wcd9xxx_dlkm, mbhc_dlkm
wcd939x_slave_dlkm.ko|WCD939X Swr Slave driver|modinfo|?|?|?|?|P2|swr_dlkm
wcd9xxx_dlkm.ko|WCD9XXX CODEC soc init driver Audio Ref Up Clock module platform driver WCD Class-H Driver|modinfo|?|?|?|?|P2|audio_prm_dlkm
wcd_core_dlkm.ko|WCD9XXX CODEC core init driver MSM CODEC pin control platform driver|modinfo|?|?|?|?|P2|pinctrl-msm
wcd_usbss_i2c.ko|WCD USBSS I2C driver|modinfo|?|?|?|?|P2|qti-regmap-debugfs
wlan_firmware_service.ko|WLAN FW QMI service|modinfo|?|?|?|?|P2|qmi_helpers
wsa883x_dlkm.ko|WSA883x codec driver|modinfo|?|?|?|?|P2|swr_dlkm, wcd_core_dlkm, qti-regmap-debugfs
wsa884x_dlkm.ko|WSA884x codec driver|modinfo|?|?|?|?|P2|swr_dlkm, wcd_core_dlkm, qti-regmap-debugfs
zlog_common.ko|zlog common|modinfo|[C](../drivers/zlog_common/)|candidato|PASS|?|P1|zlog_exception
zlog_exception.ko|ZLOG exception reporting / Registro de exceções ZLOG|fonte|[C](../drivers/zlog_exception/)|candidato|PASS|?|P1|—
zlog_test.ko|zlog test|modinfo|?|?|?|?|P1|zlog_common, zte_misc
zram.ko|Compressed RAM Block Device|modinfo|?|?|?|?|P3|qpace_drv, zsmalloc
zsmalloc.ko|zsmalloc memory allocator|modinfo|?|?|?|?|P2|—
zte_charger_policy.ko|Charge policy Service Driver|modinfo|[C](../drivers/zte_charger_policy/)|candidato|PASS|?|P1|zte_power_supply, zte_misc
zte_fingerprint.ko|goodix fingerprint sensor device driver|modinfo|[C](../drivers/zte_fingerprint/)|candidato|PASS|?|P1|zlog_common, panel_event_notifier
zte_imem_info.ko|Board ID and DDR information / Placa e memória DDR|IMEM|[C](../drivers/zte_imem_info/)|candidato|PASS|só variante|P1|—
zte_ir.ko|PWM IR Transmitter|modinfo|[C](../drivers/zte_ir/)|candidato|PASS|?|P1|—
zte_led.ko|AW22XXX LED Driver|modinfo|[C](../drivers/zte_led/)|candidato|PASS|?|P1|zlog_common
zte_misc.ko|Misc driver for zte|modinfo|[C](../drivers/zte_misc/)|candidato|PASS|?|P1|—
zte_power_supply.ko|ZTE Universal power supply monitor class|modinfo|[C](../drivers/zte_power_supply/)|candidato|PASS|?|P1|—
zte_reboot_ext.ko|ZTE Reboot Ext Driver|modinfo|[C](../drivers/zte_reboot_ext/)|candidato|PASS|?|P1|qcom_q6v5
zte_sensor_sensitivity.ko|Sensors sensitivity driver.|modinfo|[C](../drivers/zte_sensor_sensitivity/)|candidato|PASS|?|P1|—
zte_stats_info.ko|zte stats info driver|modinfo|[C](../drivers/zte_stats_info/)|candidato|PASS|?|P1|—
zte_tpd.ko|zte tp Synaptics TouchComm Touch Driver Synaptics TouchCom SPI Bus Module|modinfo|[C](../drivers/zte_tpd/)|parcial|sem suíte|?|P1|zlog_common, kmparam, panel_event_notifier
