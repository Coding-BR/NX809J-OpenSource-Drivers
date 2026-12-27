# System helpers · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

| Módulo | Funções idênticas | CRCs de importação | Exportações |
|---|---:|---:|---:|
| `hung_task_enh` | 6/6 | 22/22 | 0 |
| `qcom_ramdump` | 8/8 | 35/35 | 6/6 |

As seções de execução, relocações e metadados comparados coincidem. O primeiro módulo participa dos pontos de rastreamento de tarefas bloqueadas e usa o layout WALT do cabeçalho fixado. O segundo fornece recursos de coleta de memória para diagnóstico.

Cada candidata foi compilada duas vezes em diretórios limpos com arquivos idênticos. O prefixo de `vermagic` difere. As candidatas estão sem assinatura e não foram instaladas. A aceitação pelo kernel e o comportamento no aparelho continuam sem teste.

[Fontes](../references/nx809j-system-helpers/SOURCE.md) · [Hung task](../drivers/hung_task_enh/) · [RAM dump](../drivers/qcom_ramdump/) · [Auditoria hung task](../validation/hung-task-enh-candidate.json) · [Auditoria RAM dump](../validation/qcom-ramdump-candidate.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Execute `tools/build_system_helper_candidate.sh hung_task_enh` ou `tools/build_system_helper_candidate.sh qcom_ramdump` com uma saída nova.

## English

| Module | Identical functions | Import CRCs | Exports |
|---|---:|---:|---:|
| `hung_task_enh` | 6/6 | 22/22 | 0 |
| `qcom_ramdump` | 8/8 | 35/35 | 6/6 |

Compared runtime sections, relocations and metadata match. The first module uses hung-task trace hooks and the pinned WALT layout. The second provides memory collection for diagnostics.

Each candidate was built twice in clean directories with identical files. The `vermagic` prefix differs. Both candidates are unsigned and were not installed. Kernel acceptance and device behavior remain untested.

[Sources](../references/nx809j-system-helpers/SOURCE.md) · [Hung task](../drivers/hung_task_enh/) · [RAM dump](../drivers/qcom_ramdump/) · [Hung task audit](../validation/hung-task-enh-candidate.json) · [RAM dump audit](../validation/qcom-ramdump-candidate.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. Run `tools/build_system_helper_candidate.sh hung_task_enh` or `tools/build_system_helper_candidate.sh qcom_ramdump` with a new output directory.
