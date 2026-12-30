# Comparações offline de áudio e rede · Offline audio and network comparisons

As candidatas abaixo passaram na comparação estrita de fontes, funções, CRCs gerados, dependências e runtime normalizado. Os resultados são offline. Nenhuma instalação ou teste físico ocorreu nesta rodada. / The candidates below passed strict offline comparison. No device installation or physical testing occurred in this round.

| Módulo | Funções | CRCs kernel + módulos | Exportações | Evidências |
|---|---:|---:|---:|---|
| qrng_dlkm | 13 | 44 + 0 | 0 | [Relatório](../validation/qrng-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qrng-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/qrng-dlkm/) |
| msm_ext_display | 10 | 20 + 0 | 4 | [Relatório](../validation/msm-ext-display-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-msm-ext-display-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/msm-ext-display/) |
| pinctrl-msm | 104 | 111 + 2 | 15 | [Relatório](../validation/pinctrl-msm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-pinctrl-msm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/pinctrl-msm/) |
| qti-regmap-debugfs | 13 | 37 + 0 | 4 | [Relatório](../validation/qti-regmap-debugfs-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qti-regmap-debugfs-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/qti-regmap-debugfs/) |
| smem-mailbox | 12 | 20 + 1 | 4 | [Relatório](../validation/smem-mailbox-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-smem-mailbox-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/smem-mailbox/) |
| wcd_core_dlkm | 53 | 56 + 1 | 27 | [Relatório](../validation/wcd-core-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-wcd-core-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wcd-core-dlkm/) |
| wlan_firmware_service | 1 | 3 + 1 | 123 | [Relatório](../validation/wlan-firmware-service-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-wlan-firmware-service-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wlan-firmware-service/) |
| qmp_dlkm | 32 | 45 + 10 | 4 | [Relatório](../validation/qmp-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qmp-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/qmp-dlkm/) |
| simple_amp_dlkm | 47 | 64 + 11 | 0 | [Relatório](../validation/simple-amp-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-simple-amp-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/simple-amp-dlkm/) |
| cnss_plat_ipc_qmi_svc | 16 | 27 + 9 | 15 | [Relatório](../validation/cnss-plat-ipc-qmi-svc-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-cnss-plat-ipc-qmi-svc-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/cnss-plat-ipc-qmi-svc/) |
| hdmi_dlkm | 16 | 22 + 2 | 0 | [Relatório](../validation/hdmi-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-hdmi-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/hdmi-dlkm/) |
| audpkt_ion_dlkm | 18 | 41 + 1 | 3 | [Relatório](../validation/audpkt-ion-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-audpkt-ion-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/audpkt-ion-dlkm/) |
| wsa883x_dlkm | 56 | 64 + 27 | 3 | [Relatório](../validation/wsa883x-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-wsa883x-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wsa883x-dlkm/) |
| wsa884x_dlkm | 61 | 69 + 26 | 3 | [Relatório](../validation/wsa884x-dlkm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-wsa884x-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wsa884x-dlkm/) |
| cnss_utils | 21 | 32 + 3 | 16 | [Relatório](../validation/cnss-utils-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-cnss-utils-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/cnss-utils/) |
| ipclite_test | 24 | 36 + 9 | 0 | [Relatório](../validation/ipclite-test-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-ipclite-test-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/ipclite-test/) |
| repeater | 8 | 18 + 0 | 7 | [Relatório](../validation/repeater-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-repeater-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/repeater/) |

## Configuração e procedência / Configuration and provenance

Os manifestos em `references/*-local-strict-sources/` identificam a revisão do projeto da qual cada arquivo existente foi obtido. As referências originais dos fornecedores permanecem nas páginas de origem, incluindo [QRNG](../references/coding-br-qrng/SOURCE.md), [IPCLite](../references/nx809j-ipclite-test/SOURCE.md), [HDMI](../references/coding-br-hdmi/SOURCE.md) e [QPaCE](../references/oneplus-sm8845-qpace/SOURCE.md). Os manifestos de kernel registram hashes e revisões. / Project revisions and upstream provenance are recorded separately.

As opções SPF, display, regmap, codec, CNSS e IPCLite foram inferidas pelos imports, cabeçalhos e dados originais. Para HDMI e WSA883x, a comparação direta passou após retirar o mapa antigo de símbolos da configuração, mantendo o arquivo histórico. IPCLite também exigiu corrigir o prefixo de caminho de compilação e ativar `CONFIG_EXTENSIBLE_GLCOREDATA`. Essas opções reproduzem os objetos comparados e ainda precisam de confirmação na configuração original. / Build options were inferred from stock objects and remain subject to original configuration confirmation.

## Pendências / Remaining differences

[Tentativas parciais](../validation/strict-attempts-20261231/index.json) registram diferenças de funções, importações e compilação. `wcd_usbss_i2c` adiciona uma chamada de desativação de regulador ausente no original. `qcom_glink_spss` depende de GLINK, cuja revisão estrita permanece pendente. As alterações de segurança das candidatas foram preservadas. / Safety changes were retained.

Os testes de boot históricos permanecem no painel do aparelho. Equivalência física integral exige validação própria. / Historical device trials remain in the device dashboard. Full physical equivalence requires separate validation.
