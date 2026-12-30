# CoreSight e MPAM · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

| Módulo | Funções idênticas | CRCs de importação | Exportações |
|---|---:|---:|---:|
| `coresight-remote-etm` | 8/8 | 34/34 | 0 |
| `coresight-tmc-sec` | 14/14 | 57/57 | 0 |
| `coresight-trace-noc` | 19/19 | 24/24 | 0 |
| `mpam_msc` | 19/19 | 8/8 | 15/15 |
| `slc_mpam` | 13/13 | 35/35 | 0 |

As seções de execução, relocações e metadados comparados coincidem. Os provedores CoreSight e MPAM disponíveis foram conferidos pelos CRCs dos módulos originais. Para TMC, a origem de `qcom_scm_assign_mem` foi inferida como `qcom-scm`. O binário desse provedor não estava na coleta local. TMC permanece com revisão de ABI pendente.

Cada candidata foi compilada duas vezes em diretórios limpos com arquivos idênticos. O prefixo de `vermagic` difere. As candidatas estão sem assinatura e não foram instaladas. A aceitação pelo kernel e o funcionamento físico continuam sem teste.

[Fontes](../references/nx809j-extended/SOURCE.md) · [CoreSight](../drivers/coresight_extended/) · [MPAM](../drivers/mpam_extended/)

As auditorias ficam em [remote ETM](../validation/coresight-remote-etm-candidate.json), [TMC](../validation/coresight-tmc-sec-candidate.json), [NOC](../validation/coresight-trace-noc-candidate.json), [MSC](../validation/mpam-msc-candidate.json) e [SLC](../validation/slc-mpam-candidate.json).

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Para módulos com provedores, defina `PROVIDER_DIR` com a pasta dos módulos originais. Execute `tools/build_extended_candidate.sh NOME` com uma saída nova.

## English

| Module | Identical functions | Import CRCs | Exports |
|---|---:|---:|---:|
| `coresight-remote-etm` | 8/8 | 34/34 | 0 |
| `coresight-tmc-sec` | 14/14 | 57/57 | 0 |
| `coresight-trace-noc` | 19/19 | 24/24 | 0 |
| `mpam_msc` | 19/19 | 8/8 | 15/15 |
| `slc_mpam` | 13/13 | 35/35 | 0 |

Compared runtime sections, relocations and metadata match. Available CoreSight and MPAM providers were checked against original module CRCs. For TMC, `qcom_scm_assign_mem` was inferred to belong to `qcom-scm`. Its provider binary was absent from the local collection. TMC remains under ABI review.

Each candidate was built twice in clean directories with identical files. The `vermagic` prefix differs. The candidates are unsigned and were not installed. Kernel acceptance and physical behavior remain untested.

[Sources](../references/nx809j-extended/SOURCE.md) · [CoreSight](../drivers/coresight_extended/) · [MPAM](../drivers/mpam_extended/)

Audits are available for [remote ETM](../validation/coresight-remote-etm-candidate.json), [TMC](../validation/coresight-tmc-sec-candidate.json), [NOC](../validation/coresight-trace-noc-candidate.json), [MSC](../validation/mpam-msc-candidate.json) and [SLC](../validation/slc-mpam-candidate.json).

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. For modules with providers, set `PROVIDER_DIR` to the original module directory. Run `tools/build_extended_candidate.sh NAME` with a new output directory.

## Revisão offline adicional / Additional offline review

[Resultados com provedores recompilados / Rebuilt-provider results](strict-provider-upgrades.md). Sem instalação nesta revisão. / No installation in this review.
