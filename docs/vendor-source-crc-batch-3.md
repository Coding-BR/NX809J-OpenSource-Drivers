# phy-generic, qptf e qcom_dynamic_ramoops

| Módulo | Funções | CRCs de importação | CRCs de exportação |
| --- | ---: | ---: | ---: |
| phy-generic | 14/14 | 32/32 | 5/5 |
| qptf | 39/39 | 29/29 | 12/12 |
| qcom_dynamic_ramoops | 5/5 | 11/11 | 0 |

As comparações offline de funções, seções, relocações normalizadas, metadados e CRCs passaram. Os CRCs de importação foram gerados de objetos do kernel.

Para `qcom_dynamic_ramoops`, a fonte pública usa o nome de dispositivo `ramoops`. A relocação de `qcom_ramoops_probe` no original aponta para `qcom-ramoops`. A substituição pontual é registrada no manifesto e aplicada apenas à cópia de compilação. A fonte pública permanece intacta.

As candidatas estão sem assinatura. Nenhum módulo foi instalado ou carregado. A aceitação pelo kernel e o funcionamento físico seguem sem teste.

[Fontes e hashes](../references/nx809j-vendor-candidates) · [Resultados](../validation) · [Processo de compilação](vendor-source-crc-batch.md)

## English

All three candidates passed offline function, normalized section and relocation, metadata and CRC comparisons. The ramoops device-name change is recorded in the manifest and applied only to the build copy, based on the original relocation. The candidates remain unsigned and uninstalled. Kernel acceptance and hardware operation remain untested.
