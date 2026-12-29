# Interconexão e RPMh / Interconnect and RPMh

## Português

As fontes públicas do OnePlus SM8850 permitiram reconstruir offline a cadeia de interconexão abaixo. Os manifestos registram os arquivos, revisões, hashes e as fontes do kernel usadas nos CRCs. As comparações cobrem as funções, os CRCs de importação e exportação e as seções selecionadas. Nenhuma candidata desta rodada foi assinada, instalada ou carregada no NX809J.

| Módulo | Funções em bytes iguais | CRCs de importação | Exportações |
|---|---:|---:|---:|
| [qcom_rpmh](../references/nx809j-boot-candidates/qcom_rpmh.json) | 78/78 | 93/93 | 12/12 |
| [icc-bcm-voter](../references/nx809j-boot-candidates/icc-bcm-voter.json) | 14/14 | 37/37 | 3/3 |
| [icc-rpmh](../references/nx809j-boot-candidates/icc-rpmh.json) | 14/14 | 44/44 | 10/10 |
| [qnoc-canoe](../references/nx809j-boot-candidates/qnoc-canoe.json) | 2/2 | 9/9 | 0 |
| [qnoc-alor](../references/nx809j-boot-candidates/qnoc-alor.json) | 2/2 | 9/9 | 0 |

Em `qcom_rpmh`, a configuração de CRM V2 recuperou as chamadas de diagnóstico ausentes. A comparação direta de algumas seções ainda diverge por ordem de funções, strings e registros de desenrolamento. A [comparação de layout](../validation/boot-qcom_rpmh-layout.json) verifica bytes das funções e prefixos, intervalos executáveis, strings, registros de desenrolamento e relocações normalizadas. O [relatório de seções original](../validation/boot-qcom_rpmh-runtime.json) permanece disponível. O teste negativo com alteração de um byte de código falhou como esperado.

Os relatórios usam CRCs de provedores compilados de fontes. Os provedores `qcom_rpmh`, `icc-bcm-voter`, `icc-rpmh` e `qnoc-qos` formam a cadeia usada pelas topologias. A operação no hardware e a aceitação pelo kernel em execução continuam sem teste nesta rodada.

Prepare o ambiente descrito na [auditoria Kbuild](kbuild-crc-audit.md). Com `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `BOOT_MANIFEST`, `VENDOR_DLK` e `TEST_PYTHON` definidos, execute `tools/build_boot_candidate.sh NOME` com um novo `OUT`. Para uma comparação diagnóstica isolada, `tools/build_provider_probe.sh` recebe `MANIFEST`, `STOCK` e `OUT` e usa CRCs de importação do original apenas nesse ensaio.

## English

The public OnePlus SM8850 sources reproduce the interconnect chain in offline comparisons. The manifests record files, revisions, hashes and kernel sources used for CRCs. The table above covers function bytes, import and export CRCs, and selected runtime sections. All candidates in this round remain unsigned and uninstalled.

For `qcom_rpmh`, the CRM V2 configuration restored missing diagnostic calls. Direct section comparison still differs due to function, string and unwind record ordering. The [layout comparison](../validation/boot-qcom_rpmh-layout.json) checks function bytes and prefixes, executable gaps, strings, unwind records and normalized relocations. The [original section report](../validation/boot-qcom_rpmh-runtime.json) remains available. A one-byte code mutation was detected in a negative test.

The builds use source-generated provider CRCs. The hardware behavior and running kernel acceptance remain untested in this round. The build commands and environment variables are described above and in the [Kbuild audit](kbuild-crc-audit.md).
