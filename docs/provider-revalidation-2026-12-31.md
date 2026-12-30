# Provedores adicionais · Additional providers

## Português

Os nove módulos abaixo passaram na comparação estrita offline com fontes e CRCs gerados. Eles já estavam incluídos no total de 264/416 do inventário. Os novos registros fortalecem a evidência e permitem usá-los como provedores em compilações dependentes.

| Módulo | Funções | CRCs kernel + módulos | Exportações | Evidência |
|---|---:|---:|---:|---|
| qmi_helpers | 21 | 38 + 0 | 13 | [Relatório](../validation/qmi-helpers-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qmi-helpers-source-abi/evidence.json) |
| crm-v2 | 45 | 63 + 2 | 8 | [Relatório](../validation/crm-v2-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-crm-v2-source-abi/evidence.json) |
| qcom_aoss | 34 | 72 + 2 | 3 | [Relatório](../validation/qcom-aoss-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qcom-aoss-source-abi/evidence.json) |
| cmd-db | 11 | 18 + 0 | 6 | [Relatório](../validation/cmd-db-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-cmd-db-source-abi/evidence.json) |
| proxy-consumer | 10 | 24 + 0 | 5 | [Relatório](../validation/proxy-consumer-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-proxy-consumer-source-abi/evidence.json) |
| icc-clk | 6 | 19 + 0 | 3 | [Relatório](../validation/icc-clk-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-icc-clk-source-abi/evidence.json) |
| panel_event_notifier | 5 | 4 + 0 | 3 | [Relatório](../validation/panel-event-notifier-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-panel-event-notifier-source-abi/evidence.json) |
| qcom_scmi_client | 5 | 6 + 0 | 2 | [Relatório](../validation/qcom-scmi-client-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qcom-scmi-client-source-abi/evidence.json) |
| qcom_pil_info | 5 | 17 + 0 | 2 | [Relatório](../validation/qcom-pil-info-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qcom-pil-info-source-abi/evidence.json) |

Nenhum módulo foi instalado ou testado fisicamente nesta rodada. A comparação não comprova funcionamento integral no aparelho.

## English

All nine modules passed strict offline source and CRC comparisons. They were already counted in the 264/416 inventory. The additional records support their use as providers for dependent builds. No device installation or physical test occurred.
