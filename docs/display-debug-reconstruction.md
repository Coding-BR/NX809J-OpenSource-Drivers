# Display, thermal and debug · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

| Módulo | Funções idênticas | CRCs de importação | Estado |
|---|---:|---:|---|
| `lt9611uxc` | 39/39 | 97/97 | Correspondência offline |
| `spmi-pmic-arb-debug` | 9/9 | 33/33 | Correspondência offline |
| `thermal_config` | 5/5 | 23/23 | Correspondência offline |
| `eud` | 27/27 | 60/60 | Revisão de ABI pendente |

As seções de execução, relocações, metadados e etiquetas comparados coincidem. Os três primeiros não declaram dependências de outros módulos. Para EUD, os dois símbolos de `qcom-scm` foram atribuídos pelos nomes das APIs e pela dependência declarada. O binário desse provedor não estava na coleta local.

Cada candidata foi compilada duas vezes com arquivos idênticos. O prefixo de `vermagic` difere. As candidatas estão sem assinatura e não foram instaladas. Aceitação pelo kernel e funcionamento físico continuam sem teste.

[Fontes](../references/nx809j-display-debug/SOURCE.md) · [LT9611UXC](../validation/lt9611uxc-candidate.json) · [SPMI](../validation/spmi-pmic-arb-debug-candidate.json) · [Térmica](../validation/thermal-config-candidate.json) · [EUD](../validation/eud-candidate.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Execute `tools/build_display_debug_candidate.sh NOME` com o nome da tabela e uma saída nova.

## English

| Module | Identical functions | Import CRCs | Status |
|---|---:|---:|---|
| `lt9611uxc` | 39/39 | 97/97 | Offline match |
| `spmi-pmic-arb-debug` | 9/9 | 33/33 | Offline match |
| `thermal_config` | 5/5 | 23/23 | Offline match |
| `eud` | 27/27 | 60/60 | ABI review pending |

Compared runtime sections, relocations, metadata and tags match. The first three declare no module dependencies. For EUD, the two `qcom-scm` symbols were assigned from API names and the stock dependency. Its provider binary was absent from the local collection.

Each candidate was built twice with identical files. The `vermagic` prefix differs. The candidates are unsigned and were not installed. Kernel acceptance and physical behavior remain untested.

[Sources](../references/nx809j-display-debug/SOURCE.md) · [LT9611UXC](../validation/lt9611uxc-candidate.json) · [SPMI](../validation/spmi-pmic-arb-debug-candidate.json) · [Thermal](../validation/thermal-config-candidate.json) · [EUD](../validation/eud-candidate.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. Run `tools/build_display_debug_candidate.sh NAME` with a module name from the table and a new output directory.
