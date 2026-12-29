# TCSR clock controller, Canoe

## Português

O [tcsrcc-canoe](../references/nx809j-boot-candidates/tcsrcc-canoe.json) coincidiu offline em 4/4 funções, 9/9 CRCs de importação e no layout selecionado. Cinco CRCs vieram do kernel compilado e quatro do `clk-qcom`. O [relatório](../validation/boot-tcsrcc-canoe-candidate.json) registra a dependência parcial.

A fonte principal e os cabeçalhos vêm do OnePlus SM8850 na revisão indicada no manifesto. O provedor `clk-qcom` continua parcial. Foram verificados os CRCs dos símbolos necessários, os bytes e desvios diretos das funções usadas e os 216 bytes e dez relocações de `clk_branch2_ops`. As dez funções apontadas também passaram pela comparação de bytes e desvios. O [relatório do provedor](../validation/boot-tcsrcc-canoe-module-providers.json) contém os hashes e os alvos. A verificação não cobre toda a implementação do provedor nem o comportamento do hardware.

Nenhum módulo foi assinado, instalado ou carregado.

## English

The [tcsrcc-canoe](../references/nx809j-boot-candidates/tcsrcc-canoe.json) candidate matched 4/4 function byte sequences, 9/9 import CRCs and the selected layout offline. Five CRCs came from the compiled kernel and four from `clk-qcom`. The [report](../validation/boot-tcsrcc-canoe-candidate.json) records the partial dependency.

The main source and headers come from the pinned OnePlus SM8850 revision in the manifest. The `clk-qcom` provider remains partial. The checks cover the required symbol CRCs, function bytes and direct branches, and the 216 bytes and ten relocations of `clk_branch2_ops`. Its ten target functions also passed byte and branch comparisons. The [provider report](../validation/boot-tcsrcc-canoe-module-providers.json) records hashes and targets. The full provider implementation and hardware behavior remain unverified.

No module was signed, installed or loaded.
