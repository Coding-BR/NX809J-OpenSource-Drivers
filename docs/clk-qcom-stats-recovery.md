# Clocks e estatísticas Qualcomm / Qualcomm clocks and statistics

## Português

`qcom_stats` foi compilado offline com os provedores de importação gerados de fontes. A candidata coincide em 34/34 funções por bytes, 53/53 CRCs de importação, 11/11 exportações e seções e relocações normalizadas. Dos 53 símbolos importados, 48 vieram de objetos do kernel e cinco de módulos compilados de fontes. Dois desses símbolos vêm do provedor parcial `clk-qcom`.

O ensaio completo de compilação de `clk-qcom` usa uma base do OnePlus SM8850 e adaptações dos caminhos de diagnóstico do NX769J. A configuração `CONFIG_QCOM_CRM_V2=1` é necessária para reproduzir os caminhos de clock relacionados ao CRM. A comparação encontrou 404/417 funções com bytes idênticos e 408/417 após normalizar destinos de desvios diretos. Os 141/141 CRCs de exportação coincidem. No ensaio histórico, nove funções continuaram divergentes e as seções completas ainda não coincidem. A lista atual de exportações verificadas do provedor parcial está no [manifesto](../references/nx809j-partial-candidates/clk-qcom.json). Ela inclui funções e objetos de operações verificados por bytes, desvios e relocações. Consulte a [ampliação da cobertura](clock-controller-source-batch.md).

O ensaio de `clk-qcom` usa CRCs de importação diagnósticos extraídos do original. Isso limita o resultado. A comparação de desvios não verifica todas as relocações, dados ou comportamento. `sys_pm_vx` coincide offline em funções, seções normalizadas e CRCs de importação, com dependência transitiva do provedor parcial. As candidatas atuais estão sem assinatura e não foram instaladas nem carregadas no aparelho. O ensaio histórico de `qcom_stats` usou outra compilação.

As revisões, hashes e alterações aplicadas ficam nos [manifestos de clocks](../references/nx809j-partial-candidates/clk-qcom.json) e de [estatísticas](../references/nx809j-boot-candidates/qcom_stats.json). Consulte os [resultados de clocks](../validation/clk-qcom-full-probe.json), os [desvios por função](../validation/clk-qcom-branch-comparison.json), a [candidata de estatísticas](../validation/boot-qcom_stats-candidate.json) e a [candidata sys_pm_vx](../validation/boot-sys_pm_vx-candidate.json).

Para reproduzir, prepare a árvore e a saída Kbuild conforme a [auditoria](kbuild-crc-audit.md). Execute `tools/build_partial_clk_qcom.sh` com `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK` e um novo `OUT`. Use `TEST_PYTHON` com pyelftools. Para as estatísticas, execute `tools/build_boot_candidate.sh qcom_stats` com `VENDOR_BOOT`, `BOOT_MANIFEST`, `VENDOR_DLK` e `KERNEL_OUT` definidos conforme o ambiente de compilação.

## English

The offline `qcom_stats` candidate matches 34/34 function byte sequences, 53/53 import CRCs, 11/11 exports, and normalized sections and relocations. Its imports use 48 kernel symbols and five source-built module exports, including two from the partial `clk-qcom` provider.

The `clk-qcom` build probe uses OnePlus SM8850 sources and NX769J diagnostic adaptations. `CONFIG_QCOM_CRM_V2=1` reproduces the CRM paths. It matches 404/417 functions byte-for-byte and 408/417 after normalizing direct branch targets. All 141 export CRCs match. In that historical probe, nine functions remained unresolved and whole-module sections still differ. The current verified export subset is recorded in the [manifest](../references/nx809j-partial-candidates/clk-qcom.json). It includes functions and operation tables checked by bytes, branches and relocations. See the [expanded coverage](clock-controller-source-batch.md).

The clock probe uses diagnostic import CRCs from the stock module. Branch normalization does not verify all relocations, data or behavior. The offline `sys_pm_vx` candidate matches functions, normalized sections and import CRCs, with a transitive dependency on the partial provider. The current candidates are unsigned and were never installed or loaded. The historical `qcom_stats` device trial used a different build.

The linked manifests and reports above record sources, revisions, hashes and results. The two build scripts reproduce the probes with the prepared Kbuild environment and a fresh output directory.

## Depuração de clocks / Clock debugging

A função `map_debug_bases` do [doador NX769J](../references/nx809j-clk-qcom/nx769j-clk-debug.c) passou na comparação de bytes e desvios após substituir a função da base SM8850. `clk-dummy` e `debugcc-canoe` passaram nas comparações offline com o provedor parcial. [Relatório](clock-debug-source-recovery.md).

The NX769J donor function matched stock bytes and direct branches. Both candidates remain uninstalled.
