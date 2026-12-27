# CoreSight TPDA, TGU e alarme térmico / CoreSight TPDA, TGU and thermal alarm

[Português](#português) · [English](#english)

## Português

Três implementações foram reconstruídas e comparadas offline.

| Módulo | Funções idênticas | CRCs de importação | Dependências de módulos |
|---|---:|---:|---|
| `coresight-tpda` | 29/29 | 34/34 | 6 `coresight` |
| `coresight-tgu` | 9/9 | 17/17 | 3 símbolos de `coresight` conferidos no original |
| `qcom-spmi-temp-alarm` | 20/20 | 27/27 | Nenhuma declarada |

As seções de execução, relocações, metadados e exportações comparados coincidem. Cada candidata foi compilada duas vezes em diretórios limpos, com resultados idênticos. O prefixo de `vermagic` difere do original. As candidatas estão sem assinatura. A aceitação pelo kernel e o funcionamento no hardware continuam sem teste. Nada foi instalado.

[Fontes](../references/nx809j-core-thermal/SOURCE.md) · [TPDA](../drivers/coresight_tpda/) · [Auditoria TPDA](../validation/coresight-tpda-candidate.json) · [TGU](../drivers/coresight_tgu/) · [Alarme](../drivers/qcom_spmi_temp_alarm/) · [Auditoria TGU](../validation/coresight-tgu-candidate.json) · [Auditoria alarme](../validation/qcom-spmi-temp-alarm-candidate.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Para os módulos CoreSight, defina também `PROVIDER` com o módulo original `coresight.ko`. Execute `tools/build_core_thermal_candidate.sh coresight-tpda`, `tools/build_core_thermal_candidate.sh coresight-tgu` ou `tools/build_core_thermal_candidate.sh qcom-spmi-temp-alarm`. Use uma saída nova para cada execução.

## English

Three implementations were reconstructed and compared offline.

| Module | Identical functions | Import CRCs | Module dependencies |
|---|---:|---:|---|
| `coresight-tpda` | 29/29 | 34/34 | 6 `coresight` |
| `coresight-tgu` | 9/9 | 17/17 | 3 `coresight` symbols checked against the original |
| `qcom-spmi-temp-alarm` | 20/20 | 27/27 | None declared |

Compared runtime sections, relocations, metadata and exports match. Each candidate was built twice in clean directories with identical results. The `vermagic` prefix differs from stock. Both candidates are unsigned. Kernel acceptance and hardware behavior remain untested. Nothing was installed.

[Sources](../references/nx809j-core-thermal/SOURCE.md) · [TPDA](../drivers/coresight_tpda/) · [TPDA audit](../validation/coresight-tpda-candidate.json) · [TGU](../drivers/coresight_tgu/) · [Alarm](../drivers/qcom_spmi_temp_alarm/) · [TGU audit](../validation/coresight-tgu-candidate.json) · [Alarm audit](../validation/qcom-spmi-temp-alarm-candidate.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. For CoreSight modules, also set `PROVIDER` to the original `coresight.ko`. Run `tools/build_core_thermal_candidate.sh coresight-tpda`, `tools/build_core_thermal_candidate.sh coresight-tgu` or `tools/build_core_thermal_candidate.sh qcom-spmi-temp-alarm`. Use a new output directory for each run.
