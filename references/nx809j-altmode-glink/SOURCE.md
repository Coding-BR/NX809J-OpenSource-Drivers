# altmode-glink · Fontes / Sources

[URLs, licenças e hashes / URLs, licenses and hashes](sources.json)

## Português

A base e os cabeçalhos vieram do [LineageOS SM8750, revisão fixada](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/). A [base preservada](upstream-altmode-glink.c) e o [patch](changes.patch) registram as adaptações para Linux 6.12.

## English

The source and headers came from [LineageOS SM8750 at a pinned revision](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/). The [preserved base](upstream-altmode-glink.c) and [patch](changes.patch) record the Linux 6.12 adaptations.

## Evidência adicional de logging / Additional logging evidence

A [saída filtrada](live-logging-ownership.txt) de `/proc/kallsyms` foi observada por ADB com leitura via root no NX809J. Contém somente nomes e o módulo proprietário, sem endereços. SHA-256 `facff3ea61fc38748dacd32d3d035da90a373c8b7241dd44acef030849d7140a`. Os marcadores de CRC indicam presença, sem leitura dos valores. [Registro](../../validation/qcom-ipc-logging-live-ownership.json).

The filtered root ADB snapshot contains names and module ownership without addresses. CRC markers establish presence only. The [local consumer audit](../../validation/qcom-ipc-logging-consumers.json) records hashes and import CRCs for 40 original modules. The provider binary remains unverified.
