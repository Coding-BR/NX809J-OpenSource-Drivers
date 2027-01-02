# Estado dos drivers no NX809J / NX809J driver status

[Contagem do slot ativo / Active-slot count](device-module-counts.md) · A tabela detalhada cobre vendor_dlkm / The detailed table covers vendor_dlkm.

Coleta UTC / Snapshot UTC `2027-01-02T13:38:44+00:00` · Kernel `6.12.23-android16-5-gf1bdb13583da-ab13761046-4k` · Slot `_a`

## Inventário completo do slot ativo / Full active-slot inventory

Coleta abrangente concluída / Full snapshot completed `2026-12-31T03:53:04+00:00`.

**518** nomes únicos / unique names · **510** carregados / loaded · **8** presentes e não carregados / present, not loaded.

744 entradas de arquivos, 713 hashes distintos. [Método e limites / Method and limits](device-module-counts.md).

## Resumo / Summary

| Estado em vendor_dlkm / State in vendor_dlkm | Quantidade / Count |
|---|---:|
| 🟢 Coding-BR ativo, arquivo e identidade conferidos / active | 271 |
| 🟡 Coding-BR instalado, não carregado / installed, not loaded | 2 |
| 🔵 Original ativo, arquivo igual ao inventário / original live | 31 |
| ⚪ Não listado em /proc/modules / not listed | 1 |
| 🟠 Arquivo diferente sem validação correspondente / changed | 0 |
| 🟠 Estado transitório / other state | 0 |
| Total | 305 |

## Variantes fora do inventário / Variants outside the inventory

| Variante / Variant | Estado / State | Evidência / Evidence |
|---|---|---|
| [nx809j_imem_probe](../drivers/nx809j_imem_probe/) | ⚪ Não listado / not listed | [Teste anterior / Previous test](../docs/imem.md) |

## Módulos de boot verificados / Verified boot modules

Estes módulos ficam fora da contagem vendor_dlkm / These modules are outside the vendor_dlkm count.

| Módulo / Module | Estado / State | Evidência / Evidence |
|---|---|---|
| llcc-qcom | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/llcc-qcom-device-trial.md) |
| qcom_llcc_pmu | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/qcom-llcc-pmu-device-trial.md) |
| qcom_scmi_client | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/qcom-scmi-client-device-trial.md) |
| mem_buf | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/mem-buf-device-trial.md) |
| mem_buf_msgq | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/mem-buf-msgq-device-trial.md) |
| mem_buf_dev | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/mem-buf-dev-device-trial.md) |
| gh_msgq | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-msgq-device-trial.md) |
| gh_arm_drv | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-arm-drv-device-trial.md) |
| gh_dbl | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-dbl-device-trial.md) |
| gh_rm_drv | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-rm-drv-device-trial.md) |
| qcom_tzmem | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/qcom-tzmem-device-trial.md) |
| qcom_scm | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/qcom-scm-device-trial.md) |
| mem-prot | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/mem-prot-device-trial.md) |
| gh_rm_heap_manager | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-rm-heap-manager-device-trial.md) |
| gh_mem_notifier | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-mem-notifier-device-trial.md) |
| gh_vcpu_mgr | 🟢 Coding-BR ativo, identidade conferida / active identity verified | [Ensaio / Trial](../docs/gh-vcpu-mgr-device-trial.md) |

## Fontes candidatas / Candidate sources

| Driver | Aparelho / Device | Fonte / Source |
|---|---|---|
| [boot_stats](../drivers/boot_stats/) | 🟢 Coding-BR · ativo / live | [Ensaio físico / Physical trial](../docs/boot-stats-device-trial.md) |
| [btfm_slim_codec](../docs/btfm-slim-codec-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/btfm-slim-codec-device-trial.md) |
| [btpower](../docs/btpower-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/btpower-device-trial.md) |
| [governor_gpubw_mon](../drivers/governor_gpubw_mon/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/governor-gpubw-mon-device-trial.md) |
| [governor_msm_adreno_ro](../drivers/governor_msm_adreno_ro/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/governor-msm-adreno-ro-device-trial.md) |
| [governor_msm_adreno_tz](../docs/governor-msm-adreno-tz-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/governor-msm-adreno-tz-device-trial.md) |
| [leds-qcom-lpg](../docs/leds-qcom-lpg-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qcom-lpg-device-trial.md) |
| [ledtrig-pattern](../drivers/ledtrig_pattern/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e registro / Boot, identity and registration](../docs/ledtrig-pattern-device-trial.md) |
| [msm_ext_display](../docs/msm-ext-display-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-ext-display-device-trial.md) |
| [msm_show_epoch](../drivers/msm_show_epoch/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/msm-show-epoch-device-trial.md) |
| [phy-generic](../docs/phy-generic-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-generic-device-trial.md) |
| [phy-qcom-eusb2-repeater](../docs/phy-qcom-eusb2-repeater-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-eusb2-repeater-device-trial.md) |
| [q6_pdr_dlkm](../drivers/q6_pdr_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependente / Boot, identity and consumer](../docs/q6-pdr-dlkm-device-trial.md) |
| [qcom-pmic-ecid](../variants/managed/qcom-pmic-ecid/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e atributos / Boot, identity and attributes](../docs/qcom-pmic-ecid-managed-device-trial.md) |
| [qcom-rng](../docs/qcom-rng-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-rng-device-trial.md) |
| [qcom_edac](../docs/qcom-edac-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-edac-device-trial.md) |
| [qcom_pd_mapper](../drivers/qcom_pd_mapper/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pd-mapper-device-trial.md) |
| [qcom_pdr_msg](../drivers/qcom_pdr_msg/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pdr-msg-device-trial.md) |
| [qcom_voltage_adj](../docs/qcom-voltage-adj-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-voltage-adj-device-trial.md) |
| [qti_dynamic_hw_trip](../docs/qti-dynamic-hw-trip-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-dynamic-hw-trip-device-trial.md) |
| [reboot-mode](../drivers/reboot_mode/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/reboot-mode-device-trial.md) |
| [smartpa_stat_dlkm](../drivers/smartpa_stat_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e status / Boot, identity and status](../docs/smartpa-stat-dlkm-device-trial.md) |
| [stm_console](../drivers/stm_console/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-console-device-trial.md) |
| [stm_ftrace](../drivers/stm_ftrace/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-ftrace-device-trial.md) |
| [stm_heartbeat](../drivers/stm_heartbeat/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-heartbeat-device-trial.md) |
| [stm_p_ost](../drivers/stm_p_ost/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-p-ost-device-trial.md) |
| [stub_dlkm](../drivers/stub_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e ALSA / Boot, identity and ALSA](../docs/stub-dlkm-device-trial.md) |
| [tmecom-intf_dlkm](../docs/tmecom-intf-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/tmecom-intf-device-trial.md) |
| [zlog_common](../variants/protected/zlog_common/) | 🟢 Coding-BR · ativo / live | [Boot e teste funcional limitado / Boot and scoped functional test](../docs/zlog-protected-device-trial.md) |
| [zlog_exception](../drivers/zlog_exception/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_charger_policy](../variants/protected/zte_charger_policy/) | 🟢 Coding-BR · ativo / live | [Ensaio de integração / Integration trial](../docs/zte-misc-device-result.md) |
| [zte_fingerprint](../drivers/zte_fingerprint/) | ⚪ Não listado / not listed | Fonte candidata / candidate |
| [zte_imem_info](../drivers/zte_imem_info/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_ir](../drivers/zte_ir/) | 🟢 Coding-BR · ativo / live | [Vínculo e controle testados / binding and control tested](../docs/zte-ir-deployment.md) |
| [zte_led](../drivers/zte_led/) | 🟢 Coding-BR · ativo / live | [Vínculo e configurações observados / binding and configuration observed](../docs/zte-led-deployment-v2.md) |
| [zte_misc](../variants/protected/zte_misc/) | 🟢 Coding-BR · ativo / live | [Ensaio de integração / Integration trial](../docs/zte-misc-device-result.md) |
| [zte_power_supply](../variants/u30-reference/zte_power_supply/) | 🟢 Coding-BR · ativo / live | [Ensaio físico / Physical trial](../docs/zte-power-supply-device-trial.md) |
| [zte_reboot_ext](../drivers/zte_reboot_ext/) | 🔵 Original · ativo / live | Fonte candidata / candidate |
| [zte_sensor_sensitivity](../drivers/zte_sensor_sensitivity/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_stats_info](../drivers/zte_stats_info/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_tpd](../drivers/zte_tpd/) | 🔵 Original · ativo / live | [Reconstrução parcial / Partial reconstruction](../docs/zte-tpd-reconstruction.md) · [Identidade no aparelho / Device identity](../validation/zte-tpd-device-readonly-20270101.json) |

## Todos os módulos vendor_dlkm / All vendor_dlkm modules

| Driver | Aparelho / Device | Fonte / Source |
|---|---|---|
| [adsp_loader_dlkm](../docs/adsp-loader-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/adsp-loader-dlkm-device-trial.md) |
| [adsp_sleepmon](../docs/adsp-sleepmon-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/adsp-sleepmon-device-trial.md) |
| [altmode-glink](../docs/altmode-glink-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/altmode-glink-device-trial.md) |
| [audio_pkt_dlkm](../docs/audio-pkt-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/audio_pkt_dlkm-device-trial.md) |
| [audio_prm_dlkm](../docs/audio-prm-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/audio_prm_dlkm-device-trial.md) |
| [audpkt_ion_dlkm](../docs/audpkt-ion-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/audpkt_ion_dlkm-device-trial.md) |
| `aw86320` | 🔵 Original · ativo / live | — |
| [aw882xx_dlkm](../docs/aw882xx-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/aw882xx-dlkm-device-trial.md) |
| `aw9620x` | 🔵 Original · ativo / live | — |
| `awp1921` | 🔵 Original · ativo / live | — |
| [bam_dma](../docs/bam-dma-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/bam_dma-device-trial.md) |
| [bcl_pmic5](../docs/bcl-pmic5-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/bcl-pmic5-device-trial.md) |
| [bcl_soc](../docs/bcl-soc-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/bcl-soc-device-trial.md) |
| [boot_stats](../drivers/boot_stats/) | 🟢 Coding-BR · ativo / live | [Ensaio físico / Physical trial](../docs/boot-stats-device-trial.md) |
| [bt_fm_swr](../docs/bt-fm-swr-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/bt_fm_swr-device-trial.md) |
| [btfm_slim_codec](../docs/btfm-slim-codec-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/btfm-slim-codec-device-trial.md) |
| [btfmcodec](../docs/btfmcodec-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/btfmcodec-device-trial.md) |
| [btpower](../docs/btpower-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/btpower-device-trial.md) |
| [bwmon](../docs/bwmon-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/bwmon-device-trial.md) |
| `camera` | 🔵 Original · ativo / live | — |
| [cdsprm](../docs/cdsprm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cdsprm-device-trial.md) |
| `cfg80211` | 🔵 Original · ativo / live | — |
| [charger-ulog-glink](../docs/charger-ulog-glink-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/charger-ulog-glink-device-trial.md) |
| [cnss2](../docs/cnss2-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss2-device-trial.md) |
| [cnss_nl](../drivers/cnss_nl/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_nl-device-trial.md) |
| [cnss_plat_ipc_qmi_svc](../docs/cnss-plat-ipc-qmi-svc-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_plat_ipc_qmi_svc-device-trial.md) |
| [cnss_prealloc](../drivers/cnss_prealloc/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_prealloc-device-trial.md) |
| [cnss_utils](../docs/cnss-utils-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cnss_utils-device-trial.md) |
| [coresight-csr](../docs/coresight-csr-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-csr-device-trial.md) |
| [coresight-cti](../docs/coresight-cti-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-cti-device-trial.md) |
| [coresight-dummy](../docs/coresight-dummy-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-dummy-device-trial.md) |
| [coresight-funnel](../docs/coresight-funnel-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-funnel-device-trial.md) |
| [coresight-qmi](../docs/coresight-qmi-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-qmi-device-trial.md) |
| [coresight-remote-etm](../docs/coresight-remote-etm-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-remote-etm-device-trial.md) |
| [coresight-replicator](../docs/coresight-replicator-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-replicator-device-trial.md) |
| [coresight-stm](../docs/coresight-stm-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-stm-device-trial.md) |
| [coresight-tgu](../docs/coresight-tgu-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tgu-device-trial.md) |
| [coresight-tmc-sec](../docs/coresight-tmc-sec-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tmc-sec-device-trial.md) |
| [coresight-tmc](../docs/coresight-tmc-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tmc-device-trial.md) |
| [coresight-tpda](../docs/coresight-tpda-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tpda-device-trial.md) |
| [coresight-tpdm](../docs/coresight-tpdm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-tpdm-device-trial.md) |
| [coresight-trace-noc](../docs/coresight-trace-noc-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-trace-noc-device-trial.md) |
| [coresight-uetm](../docs/coresight-uetm-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/coresight-uetm-device-trial.md) |
| [coresight](../drivers/coresight/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e 16 dependentes / Boot, identity and 16 consumers](../docs/coresight-core-preflight.md) |
| [cpu_hotplug](../docs/cpu-hotplug-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpu_hotplug-device-trial.md) |
| [cpu_mpam](../docs/cpu-mpam-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpu-mpam-device-trial.md) |
| [cpucp_log](../docs/cpucp-log-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpucp-log-device-trial.md) |
| [cpuss_telemetry](../docs/cpuss-telemetry-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/cpuss-telemetry-device-trial.md) |
| [dcc_v2](../docs/dcc-v2-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/dcc-v2-device-trial.md) |
| [ddr_cdev](../docs/ddr-cdev-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/ddr-cdev-device-trial.md) |
| [debugcc-alor](../docs/debugcc-alor-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/debugcc-alor-device-trial.md) |
| [dmesg_dumper](../docs/dmesg-dumper-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/dmesg-dumper-device-trial.md) |
| `drm_display_helper` | 🔵 Original · ativo / live | — |
| `dwc3-msm` | 🔵 Original · ativo / live | — |
| [eud](../docs/eud-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/eud-device-trial.md) |
| [f_fs_ipc_log](../docs/f-fs-ipc-log-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/f-fs-ipc-log-device-trial.md) |
| `fp_goodix` | 🔵 Original · ativo / live | — |
| `frpc-adsprpc` | 🔵 Original · ativo / live | — |
| `ftmmod` | 🔵 Original · ativo / live | — |
| [gh_ctrl](../docs/gh-ctrl-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-ctrl-device-trial.md) |
| [gh_irq_lend](../docs/gh-irq-lend-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-irq-lend-device-trial.md) |
| [gh_panic_notifier](../docs/gh-panic-notifier-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-panic-notifier-device-trial.md) |
| [gh_rm_booster](../docs/gh-rm-booster-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-rm-booster-device-trial.md) |
| [gh_tlmm_vm_mem_access](../docs/gh-tlmm-vm-mem-access-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gh-tlmm-vm-mem-access-device-trial.md) |
| [glink_pkt](../docs/glink-pkt-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/glink-pkt-device-trial.md) |
| [glink_probe](../docs/glink-probe-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/glink-probe-device-trial.md) |
| [governor_gpubw_mon](../drivers/governor_gpubw_mon/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/governor-gpubw-mon-device-trial.md) |
| [governor_msm_adreno_ro](../drivers/governor_msm_adreno_ro/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/governor-msm-adreno-ro-device-trial.md) |
| [governor_msm_adreno_tz](../docs/governor-msm-adreno-tz-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/governor-msm-adreno-tz-device-trial.md) |
| [gpio_keys_nubia](../drivers/gpio_keys_nubia/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e chave Game Space / Boot, identity and Game Space switch](../docs/gpio-keys-nubia-device-trial.md) |
| [gpr_dlkm](../docs/gpr-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gpr_dlkm-device-trial.md) |
| [gsim](../drivers/gsim/) | 🟢 Coding-BR · ativo / live | [Boot, identidade, vínculo e rede Wi-Fi / Boot, identity, binding and Wi-Fi](../docs/gsim-device-preflight.md) |
| [gunyah_trace](../docs/gunyah-trace-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/gunyah-trace-device-trial.md) |
| `haptic_86938` | 🔵 Original · ativo / live | — |
| [hdcp_qseecom_dlkm](../drivers/hdcp_qseecom_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, vínculo e tela comum / Boot, consumer and ordinary screen](../docs/hdcp-device-trial.md) |
| [hdmi_dlkm](../docs/hdmi-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/hdmi-dlkm-device-trial.md) |
| [heap_mem_ext_v01](../drivers/heap_mem_ext_v01/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e consumidor / Boot, identity and consumer](../docs/heap-mem-ext-v01-device-trial.md) |
| [hung_task_enh](../docs/hung-task-enh-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/hung-task-enh-device-trial.md) |
| [hvc_gunyah](../docs/hvc-gunyah-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/hvc-gunyah-device-trial.md) |
| [hwmon](../docs/hwmon-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/hwmon-device-trial.md) |
| [i3c-master-msm-geni](../variants/oneplus-reference/i3c-master-msm-geni/) | 🟢 Coding-BR · ativo / live | [Boot e registro, sem controlador vinculado / Boot and registration, no controller bound](../docs/i3c-master-review.md) |
| [icnss2](../docs/icnss2-reconstruction.md) | 🟡 Coding-BR · instalado, não carregado / installed, not loaded | [Arquivo instalado, módulo não carregado / File installed, module not loaded](../docs/icnss2-device-trial.md) |
| `ipam` | 🔵 Original · ativo / live | — |
| [ipanetm](../docs/ipanetm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/ipanetm-device-trial.md) |
| [ipclite](../docs/ipclite-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/ipclite-device-trial.md) |
| [ipclite_test](../docs/ipclite-test-reconstruction.md) | 🟡 Coding-BR · instalado, não carregado / installed, not loaded | [Arquivo instalado, módulo não carregado / File installed, module not loaded](../docs/ipclite-test-device-trial.md) |
| [leds-qcom-flash](../docs/leds-qcom-flash-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qcom-flash-device-trial.md) |
| [leds-qcom-lpg](../docs/leds-qcom-lpg-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qcom-lpg-device-trial.md) |
| [leds-qpnp-vibrator-ldo](../docs/leds-qpnp-vibrator-ldo-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/leds-qpnp-vibrator-ldo-device-trial.md) |
| [ledtrig-pattern](../drivers/ledtrig_pattern/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e registro / Boot, identity and registration](../docs/ledtrig-pattern-device-trial.md) |
| [llcc_heuristics](../docs/llcc-heuristics-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/llcc_heuristics-device-trial.md) |
| [lmh_stats](../docs/lmh-stats-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lmh-stats-device-trial.md) |
| [lpass_bt_swr_dlkm](../docs/lpass-bt-swr-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_bt_swr_dlkm-device-trial.md) |
| [lpass_cdc_dlkm](../docs/lpass-cdc-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_dlkm-device-trial.md) |
| [lpass_cdc_rx_macro_dlkm](../docs/lpass-cdc-rx-macro-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_rx_macro_dlkm-device-trial.md) |
| [lpass_cdc_tx_macro_dlkm](../docs/lpass-cdc-tx-macro-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_tx_macro_dlkm-device-trial.md) |
| [lpass_cdc_va_macro_dlkm](../docs/lpass-cdc-va-macro-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_va_macro_dlkm-device-trial.md) |
| [lpass_cdc_wsa2_macro_dlkm](../docs/lpass-cdc-wsa2-macro-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_wsa2_macro_dlkm-device-trial.md) |
| [lpass_cdc_wsa_macro_dlkm](../docs/lpass-cdc-wsa-macro-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lpass_cdc_wsa_macro_dlkm-device-trial.md) |
| [lt9611uxc](../docs/lt9611uxc-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/lt9611uxc-device-trial.md) |
| `mac80211` | 🔵 Original · ativo / live | — |
| `machine_dlkm` | 🔵 Original · ativo / live | — |
| [mbhc_dlkm](../docs/mbhc-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mbhc_dlkm-device-trial.md) |
| [mem-hooks](../docs/mem-hooks-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mem-hooks-device-trial.md) |
| [mem-offline](../docs/mem-offline-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mem-offline-device-trial.md) |
| [memlat](../docs/memlat-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/memlat-device-trial.md) |
| `mhi` | 🔵 Original · ativo / live | — |
| [mhi_dev_satellite](../docs/mhi-dev-satellite-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mhi-dev-satellite-device-trial.md) |
| [mhi_dev_uci](../docs/mhi-dev-uci-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mhi-dev-uci-device-trial.md) |
| [microdump_collector](../docs/microdump-collector-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/microdump-collector-device-trial.md) |
| [mpam](../docs/mpam-driver-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mpam-driver-device-trial.md) |
| [mpam_msc](../docs/mpam-msc-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mpam-msc-device-trial.md) |
| [mpam_msc_slc](../docs/mpam-msc-slc-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/mpam-msc-slc-device-trial.md) |
| `msm-eva` | 🔵 Original · ativo / live | — |
| [msm-mmrm](../docs/msm-mmrm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-mmrm-device-trial.md) |
| `msm_drm` | 🔵 Original · ativo / live | — |
| [msm_ext_display](../docs/msm-ext-display-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-ext-display-device-trial.md) |
| [msm_geni_serial](../docs/msm-geni-serial-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-geni-serial-device-trial.md) |
| [msm_hfi_core](../docs/msm-hfi-core-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-hfi-core-device-trial.md) |
| [msm_hw_fence](../docs/msm-hw-fence-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-hw-fence-device-trial.md) |
| `msm_kgsl` | 🔵 Original · ativo / live | — |
| [msm_memshare](../docs/msm-memshare-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-memshare-device-trial.md) |
| [msm_performance](../docs/msm-performance-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-performance-device-trial.md) |
| [msm_sharedmem](../docs/msm-sharedmem-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm_sharedmem-device-trial.md) |
| [msm_show_epoch](../drivers/msm_show_epoch/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/msm-show-epoch-device-trial.md) |
| [msm_show_resume_irq](../drivers/msm_show_resume_irq/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e registro / Boot, identity and registration](../docs/msm-show-resume-device-trial.md) |
| [msm_sysstats](../docs/msm-sysstats-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/msm-sysstats-device-trial.md) |
| `msm_video` | 🔵 Original · ativo / live | — |
| [nb7vpq904m](../docs/nb7vpq904m-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/nb7vpq904m-device-trial.md) |
| [nubia_hw_version](../drivers/nubia_hw_version/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e atributos / Boot, identity and attributes](../docs/nubia-hw-version-device-trial.md) |
| [nvmem_qfprom](../docs/nvmem-qfprom-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/nvmem_qfprom-device-trial.md) |
| [panel_event_notifier](../drivers/panel_event_notifier/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/panel-event-notifier-device-trial.md) |
| `pci-msm-drv` | 🔵 Original · ativo / live | — |
| [pcie-pdc](../docs/pcie-pdc-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/pcie-pdc-device-trial.md) |
| [pdr_interface](../docs/pdr-interface-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/pdr-interface-device-trial.md) |
| [phy-generic](../docs/phy-generic-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-generic-device-trial.md) |
| [phy-msm-m31-eusb2](../docs/phy-msm-m31-eusb2-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-msm-m31-eusb2-device-trial.md) |
| [phy-msm-ssusb-qmp](../docs/phy-msm-ssusb-qmp-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-msm-ssusb-qmp-device-trial.md) |
| [phy-qcom-emu](../docs/phy-qcom-emu-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-emu-device-trial.md) |
| [phy-qcom-eusb2-repeater](../docs/phy-qcom-eusb2-repeater-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-eusb2-repeater-device-trial.md) |
| [phy-qcom-m31-eusb2](../docs/phy-qcom-m31-eusb2-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-m31-eusb2-device-trial.md) |
| [phy-qcom-qmp-combo](../docs/phy-qcom-qmp-combo-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/phy-qcom-qmp-combo-device-trial.md) |
| [pinctrl-spmi-gpio](../docs/pinctrl-spmi-gpio-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/pinctrl-spmi-gpio-device-trial.md) |
| [pinctrl-spmi-mpp](../docs/pinctrl-spmi-mpp-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/pinctrl-spmi-mpp-device-trial.md) |
| [pinctrl_lpi_dlkm](../docs/pinctrl-lpi-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/pinctrl_lpi_dlkm-device-trial.md) |
| [platform_mpam](../docs/platform-mpam-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/platform-mpam-device-trial.md) |
| [pm8941-pwrkey](../drivers/pm8941_pwrkey/) | 🟢 Coding-BR · ativo / live | [Boot, vínculos e tecla / Boot, bindings and key](../docs/pm8941-pwrkey-device-trial.md) |
| [pm_debug](../drivers/pm_debug/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e leitura / Boot, identity and reads](../docs/pm-debug-device-trial.md) |
| [pmic-glink-debug](../docs/pmic-glink-debug-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/pmic-glink-debug-device-trial.md) |
| [q6_dlkm](../drivers/q6_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/q6-dlkm-device-trial.md) |
| [q6_notifier_dlkm](../docs/q6-notifier-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/q6_notifier_dlkm-device-trial.md) |
| [q6_pdr_dlkm](../drivers/q6_pdr_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependente / Boot, identity and consumer](../docs/q6-pdr-dlkm-device-trial.md) |
| [qbt_handler](../docs/qbt-handler-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qbt_handler-device-trial.md) |
| [qca_cld3_peach_v2](../docs/qcacld3-chain-mask-v10.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e Wi-Fi / Boot, identity and Wi-Fi](../docs/qcacld3-chain-mask-v10.md) |
| [qce50_dlkm](../docs/qce50-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qce50-dlkm-device-trial.md) |
| [qcedev-mod_dlkm](../docs/qcedev-mod-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcedev-mod-dlkm-device-trial.md) |
| [qcom-amoled-regulator](../docs/qcom-amoled-regulator-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-amoled-regulator-device-trial.md) |
| [qcom-i2c-pmic](../docs/qcom-i2c-pmic-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-i2c-pmic-device-trial.md) |
| [qcom-pmic-ecid](../variants/managed/qcom-pmic-ecid/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e atributos / Boot, identity and attributes](../docs/qcom-pmic-ecid-managed-device-trial.md) |
| [qcom-pon](../docs/qcom-pon-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pon-device-trial.md) |
| [qcom-rng](../docs/qcom-rng-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-rng-device-trial.md) |
| [qcom-spmi-adc5-gen3](../docs/qcom-spmi-adc5-gen3-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-spmi-adc5-gen3-device-trial.md) |
| [qcom-spmi-temp-alarm](../docs/qcom-spmi-temp-alarm-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-spmi-temp-alarm-device-trial.md) |
| [qcom-vadc-common](../docs/qcom-vadc-common-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-vadc-common-device-trial.md) |
| [qcom_cache_allocation](../docs/qcom-cache-allocation-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-cache-allocation-device-trial.md) |
| [qcom_cpuss_sleep_stats_v4](../docs/qcom-cpuss-sleep-stats-v4-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-cpuss-sleep-stats-v4-device-trial.md) |
| [qcom_dynamic_ramoops](../docs/qcom-dynamic-ramoops-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom_dynamic_ramoops-device-trial.md) |
| [qcom_edac](../docs/qcom-edac-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-edac-device-trial.md) |
| [qcom_fdcvs](../docs/qcom-fdcvs-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-fdcvs-device-trial.md) |
| [qcom_glink](../docs/qcom-glink-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-glink-device-trial.md) |
| [qcom_glink_smem](../docs/qcom-glink-smem-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-glink-smem-device-trial.md) |
| [qcom_glink_spss](../docs/qcom-glink-spss-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom_glink_spss-device-trial.md) |
| [qcom_lpm](../docs/qcom-lpm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-lpm-device-trial.md) |
| [qcom_lpm_monitor](../docs/qcom-lpm-monitor-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-lpm-monitor-device-trial.md) |
| [qcom_pd_mapper](../drivers/qcom_pd_mapper/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pd-mapper-device-trial.md) |
| [qcom_pdr_msg](../drivers/qcom_pdr_msg/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pdr-msg-device-trial.md) |
| [qcom_pil_info](../docs/qcom-pil-info-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-pil-info-device-trial.md) |
| `qcom_q6v5` | 🔵 Original · ativo / live | — |
| [qcom_q6v5_pas](../docs/q6v5-pas-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/q6v5-pas-device-trial.md) |
| [qcom_ramdump](../docs/qcom-ramdump-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-ramdump-device-trial.md) |
| [qcom_sdei](../docs/qcom-sdei-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-sdei-device-trial.md) |
| [qcom_smd](../docs/qcom-smd-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-smd-device-trial.md) |
| [qcom_spss](../docs/qcom-spss-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-spss-device-trial.md) |
| [qcom_stats](../docs/qcom-stats-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-stats-device-trial.md) |
| [qcom_sysmon](../docs/qcom-sysmon-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-sysmon-device-trial.md) |
| [qcom_va_minidump](../docs/qcom-va-minidump-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-va-minidump-device-trial.md) |
| [qcom_voltage_adj](../docs/qcom-voltage-adj-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcom-voltage-adj-device-trial.md) |
| [qcrypto-msm_dlkm](../docs/qcrypto-msm-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qcrypto-msm-dlkm-device-trial.md) |
| [qmi_helpers](../drivers/qmi-helpers/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qmi-helpers-device-trial.md) |
| [qmp_dlkm](../docs/qmp-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qmp_dlkm-device-trial.md) |
| [qpace_drv](../drivers/qpace-drv/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e vínculo / Boot, identity and binding](../docs/qpace-drv-device-trial.md) |
| [qptf](../docs/qptf-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qptf-device-trial.md) |
| [qrng_dlkm](../docs/qrng-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrng-dlkm-device-trial.md) |
| [qrtr-gunyah](../docs/qrtr-gunyah-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrtr-gunyah-device-trial.md) |
| [qrtr-mhi](../docs/qrtr-mhi-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrtr-mhi-device-trial.md) |
| [qrtr-smd](../docs/qrtr-smd-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qrtr-smd-device-trial.md) |
| [qsee_ipc_irq_bridge](../docs/qsee-ipc-irq-bridge-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qsee-ipc-irq-bridge-device-trial.md) |
| [qti-fixed-regulator](../docs/qti-fixed-regulator-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-fixed-regulator-device-trial.md) |
| [qti-glink-adc](../docs/qti-glink-adc-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-glink-adc-device-trial.md) |
| [qti-ocp-notifier](../docs/qti-ocp-notifier-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-ocp-notifier-device-trial.md) |
| [qti_amoled_ecm](../docs/qti-amoled-ecm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti_amoled_ecm-device-trial.md) |
| `qti_battery_charger` | 🔵 Original · ativo / live | — |
| [qti_battery_debug](../docs/qti-battery-debug-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-battery-debug-device-trial.md) |
| [qti_btl](../docs/qti-btl-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-btl-device-trial.md) |
| [qti_cpufreq_cdev](../docs/qti-cpufreq-cdev-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti_cpufreq_cdev-device-trial.md) |
| [qti_devfreq_cdev](../docs/qti-devfreq-cdev-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-devfreq-cdev-device-trial.md) |
| [qti_dynamic_hw_trip](../docs/qti-dynamic-hw-trip-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-dynamic-hw-trip-device-trial.md) |
| `qti_pmic_glink` | 🔵 Original · ativo / live | — |
| [qti_power_telemetry](../docs/qti-power-telemetry-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-power-telemetry-device-trial.md) |
| [qti_ptd_share](../docs/qti-ptd-share-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-ptd-share-device-trial.md) |
| [qti_qmi_cdev](../docs/qti-qmi-cdev-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-qmi-cdev-device-trial.md) |
| [qti_qmi_sensor_v2](../docs/qti-qmi-sensor-v2-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-qmi-sensor-v2-device-trial.md) |
| [qti_thermal_vendor_hooks](../docs/qti-thermal-vendor-hooks-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti-thermal-vendor-hooks-device-trial.md) |
| [qti_userspace_cdev](../docs/qti-userspace-cdev-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/qti_userspace_cdev-device-trial.md) |
| [radio-i2c-rtc6226-qca](../drivers/radio-i2c-rtc6226-qca/) | 🟢 Coding-BR · ativo / live | [Boot e registro, sem sintonizador vinculado / Boot and registration, no tuner bound](../docs/radio-rtc6226-trial.md) |
| [rdbg](../docs/rdbg-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rdbg-device-trial.md) |
| [reboot-mode](../drivers/reboot_mode/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/reboot-mode-device-trial.md) |
| [redriver](../docs/redriver-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/redriver-device-trial.md) |
| `repeater-qti-pmic-eusb2` | 🔵 Original · ativo / live | — |
| [repeater](../docs/repeater-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/repeater-device-trial.md) |
| [rmnet_aps](../docs/rmnet-aps-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_aps-device-trial.md) |
| [rmnet_core](../docs/rmnet-core-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet-core-device-trial.md) |
| [rmnet_ctl](../docs/rmnet-ctl-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet-ctl-device-trial.md) |
| [rmnet_mem](../docs/rmnet-mem-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_mem-device-trial.md) |
| [rmnet_offload](../docs/rmnet-offload-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_offload-device-trial.md) |
| [rmnet_perf](../docs/rmnet-perf-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_perf-device-trial.md) |
| [rmnet_perf_tether](../drivers/rmnet_perf_tether/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_perf_tether-device-trial.md) |
| [rmnet_sch](../drivers/rmnet_sch/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_sch-device-trial.md) |
| [rmnet_shs](../docs/rmnet-shs-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_shs-device-trial.md) |
| [rmnet_wlan](../docs/rmnet-wlan-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rmnet_wlan-device-trial.md) |
| [rproc_qcom_common](../docs/rproc-qcom-common-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/rproc-qcom-common-device-trial.md) |
| [sdca_registers_dlkm](../drivers/sdca_registers_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/sdca-registers-dlkm-device-trial.md) |
| [simple_amp_dlkm](../docs/simple-amp-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/simple_amp_dlkm-device-trial.md) |
| [slc_mpam](../docs/slc-mpam-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/slc-mpam-device-trial.md) |
| [slc_perfmon](../docs/slc-perfmon-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/slc-perfmon-device-trial.md) |
| [slim-qcom-ngd-ctrl](../drivers/slim_qcom_ngd_ctrl/) | 🟢 Coding-BR · ativo / live | [Boot e registro, sem controlador vinculado / Boot and registration, no controller bound](../docs/slim-ngd-trial.md) |
| [slimbus](../docs/slimbus-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/slimbus-device-trial.md) |
| [smartpa_stat_dlkm](../drivers/smartpa_stat_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e status / Boot, identity and status](../docs/smartpa-stat-dlkm-device-trial.md) |
| `smcinvoke_dlkm` | 🔵 Original · ativo / live | — |
| [smem-mailbox](../docs/smem-mailbox-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/smem-mailbox-device-trial.md) |
| [smmu_proxy_dlkm](../docs/smmu-proxy-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/smmu-proxy-dlkm-device-trial.md) |
| [smp2p](../docs/smp2p-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/smp2p-device-trial.md) |
| [smp2p_sleepstate](../docs/smp2p-sleepstate-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/smp2p-sleepstate-device-trial.md) |
| [snd-usb-audio-qmi](../drivers/snd-usb-audio-qmi-core/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e vínculo / Boot, identity and binding](../docs/snd-usb-audio-qmi-device-trial.md) |
| [snd_event_dlkm](../drivers/snd_event_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/snd-event-dlkm-device-trial.md) |
| [soc_fan](../drivers/soc_fan/) | 🟢 Coding-BR · ativo / live | [Boot, vínculo e rotação confirmada pelo usuário / Boot, binding and user-confirmed rotation](../docs/soc-fan-owned-trial.md) |
| [spcom](../docs/spcom-qualcomm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/spcom-qualcomm-device-trial.md) |
| [spf_core_dlkm](../docs/spf-core-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/spf_core_dlkm-device-trial.md) |
| [spi-msm-geni](../docs/spi-msm-geni-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/spi-msm-geni-device-trial.md) |
| [spmi-pmic-arb-debug](../docs/spmi-pmic-arb-debug-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/spmi-pmic-arb-debug-device-trial.md) |
| [sps_drv](../drivers/sps_drv/) | 🟢 Coding-BR · ativo / live | [Boot, vínculo e teste AES / Boot, binding and AES test](../docs/sps-drv-device-preflight.md) |
| [spss_utils](../docs/spss-utils-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/spss-utils-device-trial.md) |
| `st54jese` | 🔵 Original · ativo / live | — |
| [st54jnfc](../drivers/st54jnfc/full/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e vínculo / Boot, identity and binding](../docs/st54jnfc-device-trial.md) |
| [stm_console](../drivers/stm_console/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-console-device-trial.md) |
| `stm_core` | 🔵 Original · ativo / live | — |
| [stm_ftrace](../drivers/stm_ftrace/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-ftrace-device-trial.md) |
| [stm_heartbeat](../drivers/stm_heartbeat/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-heartbeat-device-trial.md) |
| [stm_p_ost](../drivers/stm_p_ost/) | 🟢 Coding-BR · ativo / live | [Boot e identidade / Boot and identity](../docs/stm-p-ost-device-trial.md) |
| [stub_dlkm](../drivers/stub_dlkm/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e ALSA / Boot, identity and ALSA](../docs/stub-dlkm-device-trial.md) |
| [swr_ctrl_dlkm](../docs/swr-ctrl-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr_ctrl_dlkm-device-trial.md) |
| [swr_dlkm](../docs/swr-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr-dlkm-device-trial.md) |
| [swr_dmic_dlkm](../docs/swr-dmic-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr-dmic-dlkm-device-trial.md) |
| [swr_haptics_dlkm](../docs/swr-haptics-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/swr_haptics_dlkm-device-trial.md) |
| [sync_fence](../drivers/sync_fence/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/sync-fence-device-trial.md) |
| `synx-driver` | 🔵 Original · ativo / live | — |
| [sys_pm_vx](../docs/sys-pm-vx-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/sys-pm-vx-device-trial.md) |
| [sysmon_subsystem_stats](../docs/sysmon-subsystem-stats-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/sysmon-subsystem-stats-device-trial.md) |
| [thermal_config](../docs/thermal-config-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/thermal-config-device-trial.md) |
| [thermal_pause](../docs/thermal-pause-legacy-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/thermal-pause-device-trial.md) |
| [tmecom-intf_dlkm](../docs/tmecom-intf-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/tmecom-intf-device-trial.md) |
| [tz_log_dlkm](../docs/tz-log-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/tz-log-dlkm-device-trial.md) |
| [ucsi_qti_glink](../docs/ucsi-qti-glink-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/ucsi-qti-glink-device-trial.md) |
| [usb_f_ccid](../docs/usb-f-ccid-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-ccid-device-trial.md) |
| [usb_f_cdev](../docs/usb-f-cdev-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-cdev-device-trial.md) |
| [usb_f_gsi](../docs/usb-f-gsi-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-gsi-device-trial.md) |
| [usb_f_qdss](../docs/usb-f-qdss-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/usb-f-qdss-device-trial.md) |
| [wcd9378_dlkm](../docs/wcd9378-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd9378_dlkm-device-trial.md) |
| [wcd9378_slave_dlkm](../docs/wcd9378-slave-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd9378_slave_dlkm-device-trial.md) |
| [wcd938x_dlkm](../docs/wcd938x-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd938x_dlkm-device-trial.md) |
| [wcd938x_slave_dlkm](../docs/wcd938x-slave-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd938x_slave_dlkm-device-trial.md) |
| [wcd939x_dlkm](../docs/wcd939x-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd939x_dlkm-device-trial.md) |
| [wcd939x_slave_dlkm](../docs/wcd939x-slave-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd939x-slave-dlkm-device-trial.md) |
| [wcd9xxx_dlkm](../docs/wcd9xxx-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd9xxx_dlkm-device-trial.md) |
| [wcd_core_dlkm](../docs/wcd-core-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wcd-core-dlkm-device-trial.md) |
| [wcd_usbss_i2c](../drivers/wcd-usbss-i2c/) | 🟢 Coding-BR · ativo / live | [Boot, identidade e vínculo / Boot, identity and binding](../docs/wcd-usbss-i2c-device-trial.md) |
| [wlan_firmware_service](../docs/wlan-firmware-service-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wlan_firmware_service-device-trial.md) |
| [wsa883x_dlkm](../docs/wsa883x-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wsa883x_dlkm-device-trial.md) |
| [wsa884x_dlkm](../docs/wsa884x-dlkm-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/wsa884x_dlkm-device-trial.md) |
| [zlog_common](../variants/protected/zlog_common/) | 🟢 Coding-BR · ativo / live | [Boot e teste funcional limitado / Boot and scoped functional test](../docs/zlog-protected-device-trial.md) |
| [zlog_exception](../drivers/zlog_exception/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zlog_test](../variants/protected/zlog_test/) | 🟢 Coding-BR · ativo / live | [Boot e teste funcional limitado / Boot and scoped functional test](../docs/zlog-protected-device-trial.md) |
| `zram` | 🔵 Original · ativo / live | — |
| [zsmalloc](../docs/zsmalloc-reconstruction.md) | 🟢 Coding-BR · ativo / live | [Boot, identidade e dependentes / Boot, identity and consumers](../docs/zsmalloc-device-trial.md) |
| [zte_charger_policy](../variants/protected/zte_charger_policy/) | 🟢 Coding-BR · ativo / live | [Ensaio de integração / Integration trial](../docs/zte-misc-device-result.md) |
| [zte_fingerprint](../drivers/zte_fingerprint/) | ⚪ Não listado / not listed | Fonte candidata / candidate |
| [zte_imem_info](../drivers/zte_imem_info/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_ir](../drivers/zte_ir/) | 🟢 Coding-BR · ativo / live | [Vínculo e controle testados / binding and control tested](../docs/zte-ir-deployment.md) |
| [zte_led](../drivers/zte_led/) | 🟢 Coding-BR · ativo / live | [Vínculo e configurações observados / binding and configuration observed](../docs/zte-led-deployment-v2.md) |
| [zte_misc](../variants/protected/zte_misc/) | 🟢 Coding-BR · ativo / live | [Ensaio de integração / Integration trial](../docs/zte-misc-device-result.md) |
| [zte_power_supply](../variants/u30-reference/zte_power_supply/) | 🟢 Coding-BR · ativo / live | [Ensaio físico / Physical trial](../docs/zte-power-supply-device-trial.md) |
| [zte_reboot_ext](../drivers/zte_reboot_ext/) | 🔵 Original · ativo / live | Fonte candidata / candidate |
| [zte_sensor_sensitivity](../drivers/zte_sensor_sensitivity/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_stats_info](../drivers/zte_stats_info/) | 🟢 Coding-BR · ativo / live | Fonte candidata / candidate |
| [zte_tpd](../drivers/zte_tpd/) | 🔵 Original · ativo / live | [Reconstrução parcial / Partial reconstruction](../docs/zte-tpd-reconstruction.md) · [Identidade no aparelho / Device identity](../validation/zte-tpd-device-readonly-20270101.json) |

O estado usa o nome normalizado do arquivo e /proc/modules. O hash compara o arquivo em vendor_dlkm ao inventário original. Para Coding-BR, a assinatura do arquivo foi verificada previamente e a srcversion ou o Build ID ativo corresponde ao registro. Esses dados não medem a memória do kernel nem comprovam todas as funções do driver. Não listado pode significar módulo sob demanda, embutido ou nome interno diferente. Fonte candidata não comprova funcionamento. A coleta não é monitoramento contínuo.

State matches normalized filenames against /proc/modules. Hashes compare vendor_dlkm files with the original inventory. For Coding-BR, the file signature was previously verified and the live srcversion or Build ID matches the record. This does not measure kernel memory or prove every driver function. An unlisted module may be on-demand, built in, or internally named differently. Candidate source does not prove functionality. This snapshot is not continuous monitoring.

[Dados / Snapshot](../validation/device-driver-status.json) · [Assinatura / Signature](../docs/coding-br-signature-and-safe-install.md) · [Atualização / Refresh](../docs/device-status-refresh.md)
