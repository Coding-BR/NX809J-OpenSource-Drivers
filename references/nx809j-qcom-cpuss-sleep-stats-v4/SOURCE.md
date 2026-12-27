# CPUSS sleep statistics v4 · Fontes / Sources

- [OnePlus SM8850 source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/qcom_cpuss_sleep_stats_v4.c), revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`, GPL-2.0-only. Local [source](../../drivers/qcom_cpuss_sleep_stats_v4/qcom_cpuss_sleep_stats_v4.c).
- [Telemetry header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/soc/qcom/cpuss_telemetry.h), same revision and license. Local [header](../../drivers/qcom_cpuss_sleep_stats_v4/include/soc/qcom/cpuss_telemetry.h).
- [Sony Xperia Development variant](https://github.com/sonyxperiadev/kernel/blob/2d08939d0666e0a1b3e77340f0b0a2efc7dadd5e/drivers/soc/qcom/qcom_cpuss_sleep_stats_v4.c) was reviewed. It lacks the selected version's core and cluster telemetry paths.
- [Manifest](sources.json) contains individual Git blobs, SHA-256 hashes and local paths.

Os dois arquivos selecionados foram preservados sem alterações. O build habilita `CONFIG_QCOM_CPUSS_TELEMETRY` localmente para usar a interface do provedor. A tabela diagnóstica atribui o símbolo a `cpuss_telemetry` depois de conferir o CRC na exportação do módulo original. / The build enables the telemetry interface locally and verifies the provider CRC before assigning its module name for modpost.

[Relatório / Report](../../docs/qcom-cpuss-sleep-stats-v4-reconstruction.md)
