# EVA e provedores no aparelho / Live EVA and providers

## Português

A consulta ADB de 01/01/2027 foi somente de leitura. O NX809J iniciou no slot informado no [relatório](../validation/eva-live-providers-20270101.json). Os quatro módulos constavam em `/proc/modules`.

| Módulo | Identidade observada | Local no inventário anterior |
| --- | --- | --- |
| gh_msgq | Build ID coincide com o original | vendor_boot |
| llcc-qcom | Build ID coincide com o original | vendor_boot |
| msm-eva | Build ID coincide com o original | vendor_dlkm |
| msm-mmrm | srcversion coincide com a candidata local e com a fonte já usada em teste | vendor_boot e vendor_dlkm |

Os arquivos montados de `msm-eva` e `msm-mmrm` coincidiram com a coleta atual do painel. A coincidência de srcversion do MMRM não distingue compilações da mesma fonte. Os IDs de compilação de `gh_msgq` e `llcc-qcom` coincidiram com os arquivos originais disponíveis. A localização em `vendor_boot` vem do inventário anterior. A partição não foi relida nesta consulta.

As candidatas desta rodada permanecem locais. Para `gh_msgq` e `llcc-qcom`, trocar somente um arquivo em `vendor_dlkm` não comprovaria a substituição dos módulos carregados pelo ramdisk. MMRM exige atenção à duplicação. O EVA ainda tem uma exportação divergente. Nenhuma gravação ou carregamento foi realizado. Uma futura preparação deve considerar a origem do carregamento, a cadeia de integridade, o backup e a recuperação específica de cada partição.

A consulta usa `tools/audit_eva_live_providers.py` com ADB, inventário e pares de arquivos locais. Ela lê identidades expostas em sysfs e hashes de arquivos montados. Não mede o conteúdo da memória do kernel.

## English

The 2027-01-01 ADB check was read-only. All four modules were listed as loaded. The live build IDs for `gh_msgq`, `llcc-qcom` and `msm-eva` matched the available stock files. MMRM's live srcversion matched the candidate source. Srcversion cannot distinguish builds from the same source.

Mounted EVA and MMRM file hashes matched the refreshed dashboard. The prior inventory places Gunyah msgq and LLCC in vendor_boot and MMRM in both vendor_boot and vendor_dlkm. This check did not reread vendor_boot. The new candidates were not installed or loaded. Future trials need partition-specific recovery and integrity checks. EVA still has an export mismatch.
