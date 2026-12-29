# Depuração de clocks / Clock debugging

## Português

[clk-dummy](../references/nx809j-boot-candidates/clk-dummy.json) coincidiu em 9/9 funções, 16/16 CRCs de importação, 1/1 de exportação e layout. [debugcc-canoe](../references/nx809j-boot-candidates/debugcc-canoe.json) coincidiu em 2/2 funções, 12/12 CRCs de importação e layout. Ambos dependem de `clk-qcom` parcial.

A função `map_debug_bases` foi selecionada da [fonte NX769J](../references/nx809j-clk-qcom/nx769j-clk-debug.c) e substituída na fonte SM8850 durante a compilação. Os bytes e desvios diretos coincidiram. O objeto `clk_dummy_ops` foi conferido com seus alvos locais e com `clk_debug_measure_add` do provedor compilado. O [relatório da cadeia](../validation/boot-debugcc-canoe-module-providers.json) registra hashes e CRCs. A implementação completa de `clk-qcom` permanece parcial.

Nenhum módulo foi assinado, instalado ou carregado.

## English

[clk-dummy](../references/nx809j-boot-candidates/clk-dummy.json) matched 9/9 functions, 16/16 import CRCs, 1/1 export CRC and layout. [debugcc-canoe](../references/nx809j-boot-candidates/debugcc-canoe.json) matched 2/2 functions, 12/12 import CRCs and layout. Both depend on partial `clk-qcom`.

The [NX769J source](../references/nx809j-clk-qcom/nx769j-clk-debug.c) supplies `map_debug_bases` during the SM8850 build. Its bytes and direct branches matched. The `clk_dummy_ops` object was checked against its local targets and `clk_debug_measure_add` from the compiled provider. The [chain report](../validation/boot-debugcc-canoe-module-providers.json) records hashes and CRCs. The full `clk-qcom` implementation remains partial.

No module was signed, installed or loaded.
