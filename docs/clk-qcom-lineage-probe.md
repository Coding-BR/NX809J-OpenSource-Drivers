# clk-qcom · reconstrução e ensaios / Reconstruction and source probes

## Resultado atual · 30/12/2026

A candidata estrita de [clk-qcom](../validation/clk-qcom-source-abi-candidate.json) coincidiu em 417/417 funções, nas seções de execução normalizadas, nas dependências e nas 141 exportações. Foram usados 163 CRCs de kernel e 8 importações de módulos gerados de fonte. A validação é offline. A candidata permanece sem assinatura e não foi instalada ou testada no aparelho.

A base OnePlus SM8850 foi ajustada com trechos de depuração do NX769J e alterações inferidas pela comparação binária. O gerador reproduz essas alterações e verifica os hashes. As origens e revisões estão no [manifesto de fontes](../references/nx809j-clk-qcom-source-abi/sources.json), no [manifesto da base](../references/nx809j-partial-candidates/clk-qcom.json) e na [proveniência do lote](../references/offline-provider-source-provenance.json). O código adaptado não é uma cópia comprovada da fonte original do fabricante.

## Current result

The strict offline candidate matched 417/417 functions, normalized runtime sections, dependencies and 141 exports. Its 163 kernel CRCs and 8 module imports were generated from source. It is unsigned, uninstalled and untested on hardware. Source adaptations and inferred changes are reproducible with [the generator](../tools/reconstruct_clk_qcom_strict.py). Run `python3 tools/reconstruct_clk_qcom_strict.py --check` from the repository root to verify the generated files.

## Ensaios anteriores / Earlier probes

No ensaio inicial, a candidata completa continuava parcial. A fonte [LineageOS SM8850](../references/nx809j-clock-lineage-review/sources.json) forneceu a implementação alternativa de `gdsc_toggle_logic`. A chamada de impressão de registradores foi ajustada à assinatura do cabeçalho OnePlus usado no build. O ensaio manteve os CRCs de importação do original exclusivamente para diagnóstico.

| Variante | Funções com bytes iguais | Desvios diretos normalizados | Seções normalizadas |
|---|---:|---:|---|
| [Toggle](../validation/clock-lineage-probe/targeted-toggle-branches.json) | 405/417 | 409/417 | Divergem |
| [Toggle e map_debug_bases](../validation/clock-lineage-probe/targeted-toggle-map-branches.json) | 404/417 | 408/417 | Divergem |

O segundo ensaio também usou `map_debug_bases` do LineageOS e não melhorou o resultado. A troca integral de `common.c` e `gdsc.c` pela versão LineageOS falhou na compilação por diferenças de estruturas e assinaturas. Os arquivos do [outro projeto NX809J](../references/nx809j-clock-lineage-review/external-sources.json) foram revisados e pertencem a uma implementação de clock diferente. Eles não entraram nas candidatas.

Os [resultados completos](../validation/clock-lineage-probe/summary.json) mantêm as funções ainda divergentes. A comparação de desvios não verifica todas as relocações, dados ou comportamento. Nenhuma candidata foi assinada, instalada ou carregada.

Para reproduzir, prepare o ambiente Kbuild descrito na [auditoria](kbuild-crc-audit.md), defina `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK` com o `clk-qcom.ko` original, `TEST_PYTHON` e um novo `OUT`. Execute [build_clk_qcom_lineage_probe.sh](../tools/build_clk_qcom_lineage_probe.sh).

## English

The initial clock candidate remained partial. The targeted LineageOS `gdsc_toggle_logic` adaptation improved the direct-branch comparison by one function. Adding the LineageOS `map_debug_bases` reduced the match count. Both variants retain runtime-section differences and use stock import CRCs for diagnosis. The unrelated NX809J repository sources were reviewed only. No module was installed or loaded.
