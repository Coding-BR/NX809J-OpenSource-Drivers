# qcom_scmi_vendor e cmd-db

As candidatas foram compiladas localmente. A comparação verificou bytes de funções, seções e relocações normalizadas, metadados e versões de símbolos. Os CRCs de importação foram calculados de objetos do kernel compilados a partir das fontes fixadas nos manifestos.

| Módulo | Funções | CRCs de importação | CRCs de exportação |
| --- | --- | --- | --- |
| qcom_scmi_vendor | 7/7 | 7/7 | 0 |
| cmd-db | 11/11 | 18/18 | 6/6 |

Os módulos permanecem sem assinatura. Nenhum foi instalado ou carregado. A aceitação pelo kernel e o funcionamento físico permanecem sem teste.

Fontes e hashes constam nos [manifestos](../references/nx809j-boot-candidates). Os resultados estão em [validation](../validation). O [processo de compilação](boot-qseecom-dma-reconstruction.md) aceita `qcom_scmi_vendor` e `cmd-db` com um diretório OUT novo. A compilação de cmd-db habilita CONFIG_QCOM_COMMAND_DB para selecionar as declarações corretas.

## English

Both candidates match function bytes, normalized sections and relocations, metadata and symbol versions. Import CRCs come from compiled kernel source. Both modules remain unsigned and uninstalled. Kernel acceptance and hardware operation remain untested.
