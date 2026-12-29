# Controladores de clock Qualcomm / Qualcomm clock controllers

## Português

As nove candidatas abaixo coincidiram offline em bytes de funções, CRCs de importação e layout selecionado. Todas dependem do provedor parcial `clk-qcom`. Os arquivos de cada candidata e os cabeçalhos estão identificados por revisão, licença e SHA-256 nos manifestos.

| Módulo | Funções | CRCs de importação |
| --- | ---: | ---: |
| [gcc-canoe](../references/nx809j-boot-candidates/gcc-canoe.json) | 4/4 | 19/19 |
| [gcc-alor](../references/nx809j-boot-candidates/gcc-alor.json) | 4/4 | 20/20 |
| [cambistmclkcc-canoe](../references/nx809j-boot-candidates/cambistmclkcc-canoe.json) | 4/4 | 25/25 |
| [gpucc-canoe](../references/nx809j-boot-candidates/gpucc-canoe.json) | 6/6 | 25/25 |
| [videocc-canoe](../references/nx809j-boot-candidates/videocc-canoe.json) | 4/4 | 26/26 |
| [evacc-canoe](../references/nx809j-boot-candidates/evacc-canoe.json) | 4/4 | 27/27 |
| [camcc-alor](../references/nx809j-boot-candidates/camcc-alor.json) | 4/4 | 29/29 |
| [camcc-canoe](../references/nx809j-boot-candidates/camcc-canoe.json) | 4/4 | 29/29 |
| [dispcc-canoe](../references/nx809j-boot-candidates/dispcc-canoe.json) | 6/6 | 38/38 |

As candidatas não têm exportações próprias. O [manifesto do provedor parcial](../references/nx809j-partial-candidates/clk-qcom.json) permite somente 41 exportações verificadas. Foram comparados bytes e desvios diretos de 106 funções e os dados e relocações de 24 objetos. Dois alvos externos de relocação têm CRC gerado pelo Kbuild a partir de `drivers/clk/clk.c`. O [relatório de exemplo](../validation/boot-dispcc-canoe-module-providers.json) registra as verificações. O restante do provedor ainda diverge do original.

A auditoria Kbuild cobre 139 relatórios e 251 objetos sem divergência de CRC nos símbolos de kernel auditados. Nenhum módulo foi assinado, instalado ou carregado. A operação elétrica dos clocks permanece sem teste.

## English

The nine candidates above matched function bytes, import CRCs and selected layout checks offline. All depend on the partial `clk-qcom` provider. The manifests record source revisions, licenses and SHA-256 hashes.

The candidates have no exports. The [partial provider manifest](../references/nx809j-partial-candidates/clk-qcom.json) allows only 41 verified exports. Byte and direct-branch comparisons cover 106 functions, while data and relocation comparisons cover 24 objects. Two external relocation targets have Kbuild-generated CRCs from `drivers/clk/clk.c`. The [example report](../validation/boot-dispcc-canoe-module-providers.json) records the checks. The remaining provider implementation still differs from stock.

The Kbuild audit covers 139 reports and 251 objects with no mismatched audited kernel CRCs. No module was signed, installed or loaded. Electrical clock behavior remains untested.
