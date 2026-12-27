# Registro de drivers e fontes / Driver and source log

Este registro vincula cada candidato às fontes e ao resultado observado. O painel mostra o estado atual do aparelho. / This log links each candidate to its sources and observed result. The dashboard shows the current device state.

| Driver | Estado / Status | Fontes / Sources | Evidências / Evidence |
|---|---|---|---|
| `rmnet_sch` | 🟡 Offline, 9/9 CRCs e 9/9 funções / Offline | [OnePlus](../references/oneplus-sm8850-rmnet-sch/SOURCE.md) · [Código](../drivers/rmnet_sch/) | [Auditoria](rmnet-sch-reconstruction.md) |
| `rmnet_perf_tether` | 🟡 Offline, 27/27 CRCs e 12/12 funções / Offline | [OnePlus](../references/oneplus-sm8850-rmnet-tether/SOURCE.md) · [Código](../drivers/rmnet_perf_tether/) | [Auditoria](rmnet-perf-tether-reconstruction.md) |
| `msm-mmrm` | 🟡 Offline, 44/44 CRCs, 51/51 funções e 7/7 exportações / Offline | [OnePlus e LineageOS](../references/oneplus-sm8850-mmrm/SOURCE.md) · [Código](../drivers/msm-mmrm/) | [Auditoria](msm-mmrm-reconstruction.md) |
| `cnss_plat_ipc_qmi_svc` | 🟡 Offline, 36/36 CRCs, 16/16 funções e 15/15 exportações / Offline | [LineageOS e Android MSM](../references/lineage-sm8650-cnss-ipc/SOURCE.md) · [Código](../drivers/cnss_plat_ipc_qmi_svc/) | [Auditoria](cnss-plat-ipc-qmi-svc-reconstruction.md) |
| `wlan_firmware_service` | 🟡 Offline, 4/4 CRCs, 1/1 função e 123/123 exportações / Offline | [LineageOS](../references/lineage-sm8750-wlan-firmware/SOURCE.md) · [Código](../drivers/wlan_firmware_service/) | [Auditoria](wlan-firmware-service-reconstruction.md) |
| `smem-mailbox` | 🟡 Offline, 21/21 CRCs, 12/12 funções e 4/4 exportações / Offline | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/smem-mailbox/) | [Auditoria](smem-mailbox-reconstruction.md) |
| `cnss_nl` | 🟡 Offline, 7/7 CRCs, 7/7 funções e 3/3 exportações / Offline | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/cnss_nl/) | [Auditoria](cnss-nl-reconstruction.md) |
| `cnss_utils` | 🟡 Offline, 35/35 CRCs, 21/21 funções e 16/16 exportações / Offline | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/cnss_utils/) | [Auditoria](cnss-utils-reconstruction.md) |
| `qbt_handler` | 🟡 Offline, 68/68 CRCs, 28/28 funções e 0/0 exportações / Offline | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/qbt_handler/) | [Auditoria](qbt-handler-reconstruction.md) |
| `wcd938x_slave_dlkm` | 🟡 Offline, 29/29 CRCs e 12/12 funções / Offline | [SM8850](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/wcd938x_slave_dlkm/) | [Auditoria](wcd938x-slave-dlkm-reconstruction.md) |
| `wcd9378_slave_dlkm` | 🟡 Offline, 30/30 CRCs e 11/11 funções / Offline | [SM8850](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/wcd9378_slave_dlkm/) | [Auditoria](wcd9378-slave-dlkm-reconstruction.md) |
| `stub_dlkm` | 🟡 Offline, 5/5 CRCs e 4/4 funções / Offline | [SM8850](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/stub_dlkm/) | [Auditoria](stub-dlkm-reconstruction.md) |
| `redriver` | 🟡 Offline, 8/8 CRCs, 10/10 funções e 10/10 exportações / Offline | [LineageOS](../references/lineage-sm8650-redriver/SOURCE.md) · [Código](../drivers/redriver/) | [Auditoria](redriver-reconstruction.md) |
| `repeater` | 🟡 Offline, 18/18 CRCs, 8/8 funções e 7/7 exportações / Offline | [LineageOS](../references/lineage-sm8650-repeater/SOURCE.md) · [Código](../drivers/repeater/) | [Auditoria](repeater-reconstruction.md) |
| `swr_dlkm` | 🟡 Offline, 42/42 CRCs, 44/44 funções e 30/30 exportações / Offline | [Fornecedor / Vendor](../references/coding-br-swr/SOURCE.md) · [Código](../drivers/swr_dlkm/) | [Auditoria](swr-dlkm-reconstruction.md) |
| `adsp_loader_dlkm` | 🟡 Offline, 38/38 CRCs e 7/7 funções / Offline | [Fornecedor / Vendor](../references/coding-br-adsp-loader/SOURCE.md) · [Código](../drivers/adsp_loader_dlkm/) | [Auditoria](adsp-loader-dlkm-reconstruction.md) |
| `hdmi_dlkm` | 🟡 Offline, 24/24 CRCs e 16/16 funções / Offline | [Fornecedor / Vendor](../references/coding-br-hdmi/SOURCE.md) · [Código](../drivers/hdmi_dlkm/) | [Auditoria](hdmi-dlkm-reconstruction.md) |
| `swr_dmic_dlkm` | 🟡 Offline, 43/43 CRCs e 15/15 funções / Offline | [Fornecedor / Vendor](../references/coding-br-swr-dmic/SOURCE.md) · [Código](../drivers/swr_dmic_dlkm/) | [Auditoria](swr-dmic-dlkm-reconstruction.md) |
| `qcrypto-msm_dlkm` | 🟡 Offline, 89/89 CRCs e 130/130 funções / Offline | [Fornecedor / Vendor](../references/coding-br-qcrypto/SOURCE.md) · [Código](../drivers/qcrypto-msm_dlkm/) | [Auditoria](qcrypto-msm-dlkm-reconstruction.md) |
| `qrng_dlkm` | 🟡 Offline, 44/44 CRCs e 13/13 funções / Offline | [Fornecedor / Vendor](../references/coding-br-qrng/SOURCE.md) · [Código](../drivers/qrng_dlkm/) | [Auditoria](qrng-dlkm-reconstruction.md) |
| `snd_event_dlkm` | 🟡 Offline, 13/13 CRCs e 8/8 funções / Offline | [Fornecedor / Vendor](../references/coding-br-snd-event/SOURCE.md) · [Código](../drivers/snd_event_dlkm/) | [Auditoria](snd-event-dlkm-reconstruction.md) |
| `q6_pdr_dlkm` | 🟡 Offline, 5/5 CRCs e 4/4 funções / Offline | [Fornecedor / Vendor](../references/coding-br-q6-pdr/SOURCE.md) · [Código](../drivers/q6_pdr_dlkm/) | [Auditoria](q6-pdr-dlkm-reconstruction.md) |
| `wcd939x_slave_dlkm` | 🟡 Offline, 29/29 CRCs e 14/14 funções / Offline | [Fornecedor / Vendor](../references/coding-br-wcd939x-slave/SOURCE.md) · [Código](../drivers/wcd939x_slave_dlkm/) | [Auditoria](wcd939x-slave-dlkm-reconstruction.md) |
| `sync_fence` | 🟡 Offline, 55/55 CRCs e 8/8 funções / Offline | [Fornecedor / Vendor](../references/coding-br-sync-fence/SOURCE.md) · [Código](../drivers/sync_fence/) | [Auditoria](sync-fence-reconstruction.md) |
| `sdca_registers_dlkm` | 🟡 Offline, 18/18 CRCs e 8/8 funções / Offline | [Fornecedor / Vendor](../references/coding-br-sdca-registers/SOURCE.md) · [Código](../drivers/sdca_registers_dlkm/) | [Auditoria](sdca-registers-dlkm-reconstruction.md) |
| `smartpa_stat_dlkm` | 🟡 Offline, 9/9 CRCs e 6/6 funções / Offline | [Fornecedor / Vendor](../references/coding-br-smartpa-stat/SOURCE.md) · [Código](../drivers/smartpa_stat_dlkm/) | [Auditoria](smartpa-stat-dlkm-reconstruction.md) |
| `pinctrl-spmi-mpp` | 🟡 Offline, 39/39 CRCs e 26/26 funções / Offline | [Linux v6.12.23](../references/linux-pinctrl-spmi-mpp/SOURCE.md) · [Código](../drivers/pinctrl_spmi_mpp/) | [Auditoria](pinctrl-spmi-mpp-reconstruction.md) |
| `qcom-pon` | 🟡 Offline, 11/11 CRCs e 4/4 funções / Offline | [Linux v6.12.23](../references/linux-qcom-pon/SOURCE.md) · [Código](../drivers/qcom_pon/) | [Auditoria](qcom-pon-reconstruction.md) |
| `qcom_smd` | 🟡 Offline, 66/66 CRCs e 26/26 funções / Offline | [Linux v6.12.23](../references/linux-qcom-smd/SOURCE.md) · [Código](../drivers/qcom_smd/) | [Auditoria](qcom-smd-reconstruction.md) |
| `leds-qcom-lpg` | 🟠 Offline, 23/24 funções iguais e desenrolamento pendente / Scoped comparison | [Linux v6.15](../references/linux-leds-qcom-lpg/SOURCE.md) · [Código](../drivers/leds_qcom_lpg/) | [Auditoria](leds-qcom-lpg-reconstruction.md) |
| `qcom_pd_mapper` | 🟡 Offline, 31/31 CRCs e 8/8 funções / Offline | [Linux v6.12.23](../references/linux-qcom-pd-mapper/SOURCE.md) · [Código](../drivers/qcom_pd_mapper/) | [Auditoria](qcom-pd-mapper-reconstruction.md) |
| `qcom_pdr_msg` | 🟡 Offline, 12/12 exportações de dados / Offline | [Linux v6.12.23](../references/linux-qcom-pdr-msg/SOURCE.md) · [Código](../drivers/qcom_pdr_msg/) | [Auditoria](qcom-pdr-msg-reconstruction.md) |
| `btpower` | 🟠 Offline, ABI CNSS/pinctrl pendente / CNSS and pinctrl ABI review | [Fontes](../references/coding-br-btpower/SOURCE.md) · [Código](../drivers/btpower/) | [Auditoria](btpower-reconstruction.md) |
| `governor_msm_adreno_tz` | 🟠 Offline, ABI SCM/QTEE pendente / SCM/QTEE ABI review | [Fontes](../references/coding-br-governor-msm-adreno-tz/SOURCE.md) · [Código](../drivers/governor_msm_adreno_tz/) | [Auditoria](governor-msm-adreno-tz-reconstruction.md) |
| `governor_gpubw_mon` | 🟡 Offline, 15/15 CRCs e 9/9 funções / Offline | [NX809J](../references/coding-br-governor-gpubw-mon/SOURCE.md) · [Código](../drivers/governor_gpubw_mon/) | [Auditoria](governor-gpubw-mon-reconstruction.md) |
| `msm_ext_display` | 🟡 Offline, 20/20 CRCs e 4/4 exportações / Offline | [NX809J](../references/coding-br-msm-ext-display/SOURCE.md) · [Código](../drivers/msm_ext_display/) | [Auditoria](msm-ext-display-reconstruction.md) |
| `btfm_slim_codec` | 🟠 Offline, ABI SLIM pendente / SLIM ABI review pending | [Fontes](../references/coding-br-btfm-slim-codec/SOURCE.md) · [Código](../drivers/btfm_slim_codec/) | [Auditoria](btfm-slim-codec-reconstruction.md) |
| `qcom-rng` | 🟡 Offline, 26/26 CRCs e 12/12 funções / Offline | [Linux v6.12.23](../references/linux-qcom-rng/SOURCE.md) · [Código](../drivers/qcom_rng/) | [Auditoria](qcom-rng-reconstruction.md) |
| `phy-qcom-eusb2-repeater` | 🟡 Offline, 21/21 CRCs e 7/7 funções / Offline | [Linux v6.12.23](../references/linux-phy-qcom-eusb2-repeater/SOURCE.md) · [Código](../drivers/phy_qcom_eusb2_repeater/) | [Auditoria](phy-qcom-eusb2-repeater-reconstruction.md) |
| `phy-generic` | 🟡 Offline, 13/14 funções idênticas, emulação parcial / Offline, scoped emulation | [Linux v6.12.23](../references/linux-phy-generic/SOURCE.md) · [Código](../drivers/phy_generic/) | [Auditoria](phy-generic-reconstruction.md) |
| `ledtrig-pattern` | 🟢 Boot, identidade e registro / Boot, identity and registration | [Linux v6.12.23](../references/linux-ledtrig-pattern/SOURCE.md) · [Código](../drivers/ledtrig_pattern/) | [Ensaio](ledtrig-pattern-device-trial.md) · [Testes e limites](ledtrig-pattern-reconstruction.md) |
| `reboot-mode` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-reboot-mode/SOURCE.md) · [Código](../drivers/reboot_mode/) | [Ensaio](reboot-mode-device-trial.md) · [Testes e limites](reboot-mode-reconstruction.md) |
| `stm_p_ost` | 🟢 Boot e identidade / Boot and identity | [Qualcomm v2 e v3, cabeçalho Linux](../references/qualcomm-stm-p-ost/SOURCE.md) · [Código adaptado](../drivers/stm_p_ost/) | [Ensaio](stm-p-ost-device-trial.md) · [Reconstrução](stm-p-ost-reconstruction.md) |
| `stm_heartbeat` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-stm-heartbeat/SOURCE.md) · [Código](../drivers/stm_heartbeat/) | [Ensaio](stm-heartbeat-device-trial.md) |
| `stm_ftrace` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-stm-ftrace/SOURCE.md) · [Código](../drivers/stm_ftrace/) | [Ensaio](stm-ftrace-device-trial.md) |
| `stm_p_ost` entrega / delivery | ⚪ Pendente / Pending | [Plano e limites](stm-p-ost-reconstruction.md) | Nenhum vínculo ativado no ensaio de boot / No source linked during boot trial |

## Atualização contínua / Ongoing updates

Ao encontrar uma nova fonte, registre o endereço, versão ou commit, licença, hash e arquivo local. Indique se foi usada ou apenas consultada. Ao validar um driver, atualize este registro, o README, o painel e o relatório do driver com os resultados, limites e evidências. Preserve o estado pendente de funções ainda não testadas.

When a new source is found, record its URL, version or commit, license, hash and local file. Mark whether it was used or reviewed. After a driver passes validation, update this log, the README, dashboard and driver report with results, limitations and evidence. Keep untested functions marked pending.
