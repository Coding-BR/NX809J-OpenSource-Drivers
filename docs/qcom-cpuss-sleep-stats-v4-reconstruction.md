# qcom_cpuss_sleep_stats_v4 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência de execução offline.** O driver expõe estatísticas de tempo e contagem de estados de repouso do CPUSS.

- A fonte OnePlus SM8850 e o cabeçalho de telemetria coincidem em 17/17 funções e nas seções e relocações de execução comparadas.
- Os 22 CRCs de importação coincidem. O CRC de `get_telemetry_counter_value` foi conferido na exportação do módulo original `cpuss_telemetry`. A dependência resultante também coincide.
- Três compilações limpas produziram o SHA-256 `6e21366571ef133b94337d33e26bbf966d747656556333030c38da4a380d3e19`.
- O prefixo de `vermagic` difere. A candidata está sem assinatura e a aceitação pelo kernel e a leitura no aparelho permanecem sem teste. Nada foi instalado.

[Fontes](../references/nx809j-qcom-cpuss-sleep-stats-v4/SOURCE.md) · [Código](../drivers/qcom_cpuss_sleep_stats_v4/) · [Auditoria](../validation/qcom-cpuss-sleep-stats-v4-candidate.json) · [Relocações](../validation/qcom-cpuss-sleep-stats-v4-runtime.json) · [Reprodução](../validation/qcom-cpuss-sleep-stats-v4-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER`, `TEST_PYTHON` e `OUT`, depois execute `tools/build_qcom_cpuss_sleep_stats_v4.sh`. Use uma pasta de saída nova. `PROVIDER` deve apontar para o módulo original `cpuss_telemetry.ko` da coleta local. O script não acessa o smartphone.

## English

**Offline runtime match.** This driver exposes CPUSS sleep-state counts and residency statistics.

- The OnePlus SM8850 source and telemetry header match 17/17 functions and the compared runtime sections and relocations.
- All 22 import CRCs match. The CRC of `get_telemetry_counter_value` was checked against the original `cpuss_telemetry` export. The resulting dependency also matches.
- Three clean builds produced SHA-256 `6e21366571ef133b94337d33e26bbf966d747656556333030c38da4a380d3e19`.
- The `vermagic` prefix differs. The candidate is unsigned. Kernel acceptance and device readings remain untested. Nothing was installed.

[Sources](../references/nx809j-qcom-cpuss-sleep-stats-v4/SOURCE.md) · [Code](../drivers/qcom_cpuss_sleep_stats_v4/) · [Audit](../validation/qcom-cpuss-sleep-stats-v4-candidate.json) · [Relocations](../validation/qcom-cpuss-sleep-stats-v4-runtime.json) · [Reproducibility](../validation/qcom-cpuss-sleep-stats-v4-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER`, `TEST_PYTHON` and `OUT`, then run `tools/build_qcom_cpuss_sleep_stats_v4.sh` with a new output directory. `PROVIDER` must point to the original local `cpuss_telemetry.ko`. The script does not access the phone.
