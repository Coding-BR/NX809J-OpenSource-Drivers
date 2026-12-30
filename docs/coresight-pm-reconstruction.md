# CoreSight replicator and funnel · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência de execução offline.** Os módulos encaminham fluxos de rastreamento CoreSight.

| Módulo | Funções | CRCs de importação |
|---|---:|---:|
| `coresight-replicator` | 19/19 | 54/54 |
| `coresight-funnel` | 22/22 | 59/59 |

As seções e relocações comparadas coincidem com os originais. Os seis símbolos de cada módulo fornecidos por `coresight.ko` tiveram os CRCs conferidos. Os aliases, a licença e a dependência coincidem. Duas compilações limpas de cada módulo produziram arquivos idênticos.

O prefixo de `vermagic` difere. Os candidatos estão sem assinatura. A aceitação pelo kernel e o rastreamento no aparelho permanecem sem teste. Nada foi instalado.

[Fontes](../references/nx809j-coresight-pm/SOURCE.md) · [Código](../drivers/coresight_pm/) · [Replicator](../validation/coresight-replicator-candidate.json) · [Funnel](../validation/coresight-funnel-candidate.json) · [Reprodução](../validation/coresight-pm-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK_DIR`, `TEST_PYTHON` e `OUT` e execute `tools/build_coresight_pm.sh`. A pasta `STOCK_DIR` deve conter os três módulos originais, incluindo `coresight.ko`. Use uma saída nova. O script não acessa o aparelho.

## English

**Offline runtime match.** These modules route CoreSight trace streams.

| Module | Functions | Import CRCs |
|---|---:|---:|
| `coresight-replicator` | 19/19 | 54/54 |
| `coresight-funnel` | 22/22 | 59/59 |

Compared sections and relocations match stock. Six CoreSight provider symbols for each module were checked against the original `coresight.ko`. Aliases, license and dependency match. Two clean builds of each module produced identical files.

The `vermagic` prefix differs. The candidates are unsigned. Kernel acceptance and tracing on the device remain untested. Nothing was installed.

[Sources](../references/nx809j-coresight-pm/SOURCE.md) · [Code](../drivers/coresight_pm/) · [Replicator](../validation/coresight-replicator-candidate.json) · [Funnel](../validation/coresight-funnel-candidate.json) · [Reproducibility](../validation/coresight-pm-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK_DIR`, `TEST_PYTHON` and `OUT`, then run `tools/build_coresight_pm.sh`. `STOCK_DIR` must contain the three original modules, including `coresight.ko`. Use a new output directory. The script does not access the phone.

## Revisão offline adicional / Additional offline review

[Resultados com provedores recompilados / Rebuilt-provider results](strict-provider-upgrades.md). Sem instalação nesta revisão. / No installation in this review.
