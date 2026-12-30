# QRTR · Fontes / Sources

Fonte Qualcomm da [revisão OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/net/qrtr). O código Nubia comum não tinha a integração IPC e foi descartado como candidato. Os hashes estão no manifesto ABI.

Qualcomm source from the pinned OnePlus SM8850 revision. The Nubia common source lacked IPC integration and was rejected. The ABI manifest records hashes.

## Estado / Status

A compilação do objeto ainda falha na ligação do módulo por importações adicionais. Os valores de configuração 1 e 0 seguem os padrões do Kconfig da fonte e não foram confirmados no aparelho. Veja [a tentativa](../../validation/qrtr-source-abi-attempt.json). / The object compiles, but module linking fails on additional imports. The configuration values 1 and 0 follow source Kconfig defaults and are unconfirmed on the device.
