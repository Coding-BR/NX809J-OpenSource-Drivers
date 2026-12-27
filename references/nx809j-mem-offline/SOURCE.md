# mem-offline · Fontes / Sources

A base utilizada é [Crisp Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/mem-offline.c), revisão `e3790eee85fb8ebee9df53b6fe198980b5a76467`, GPL-2.0-only, SHA-256 `4d36a6b241978371d8759a1f13b0c2bcff8afd1e45a8da384547f755ac10eed8`. O [patch local](changes.patch) remove o temporizador de timeout e seus vínculos, ausentes nas funções e importações do original NX809J. O build habilita `CONFIG_QCOM_AOSS_QMP` para preservar as chamadas QMP. / The public base is Crisp Xiaomi SM8750. The local patch removes the timeout timer and its references, absent from the original NX809J functions and imports. The build enables QMP to retain QMP calls.

[Revisão das fontes / Source review](source-review.json) · [Código / Code](../../drivers/mem-offline/).

A comparação resultou em 21/21 funções e seções normalizadas coincidentes. A origem das tabelas e estados específicos do hardware é o código público indicado. Nenhuma operação de memória foi executada no smartphone. / The result matched 21/21 functions and normalized sections. Hardware-specific tables and states come from the public source. No memory operation was performed on the phone.
