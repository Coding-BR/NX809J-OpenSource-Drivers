# coresight-stm · Revisão com provedor STM / STM provider review

## Português

A candidata compilou para ARM64 e coincidiu em 29/29 funções brutas, 26/26 identificadores KCFI, seções normalizadas, relocações e dependências. Foram gerados 54 CRCs de importação das fontes do kernel e dos provedores. Dois desses CRCs pertencem a `stm_core`, conforme a tabela de exportações do objeto `core.c` e o módulo original.

A implementação completa de `stm_core` permanece parcial. Seus dois CRCs coincidentes permitem comparar a candidata `coresight-stm`, mas não demonstram equivalência integral do provedor. O resultado permanece fora do índice estrito até resolver essa dependência. Nenhum módulo foi instalado.

## English

The ARM64 candidate matched 29/29 raw functions, 26/26 KCFI identifiers, normalized sections, relocations and dependencies. The build generated 54 import CRCs from kernel and provider sources. Two belong to `stm_core`, as verified against the compiled `core.c` object and the original module's exports.

The full `stm_core` implementation remains partial. Its two matching CRCs support comparison of the `coresight-stm` candidate and do not establish full provider equivalence. The candidate remains outside the strict index pending that dependency. No module was installed.

## Evidências / Evidence

[Relatório](../validation/coresight-stm-provider-review.json) · [Funções e runtime / Functions and runtime](../validation/coresight-stm-provider-review/) · [Fontes](../references/nx809j-coresight-stm-provider-review/) · [Provedor parcial](stm-core-reconstruction.md) · [Fonte de core.c](../references/nx809j-stm-core/sources.json)
