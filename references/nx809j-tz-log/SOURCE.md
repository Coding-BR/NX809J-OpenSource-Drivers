# tz_log_dlkm · Fontes / Sources

[Manifesto com URLs, licenças e SHA-256 / Manifest with URLs, licenses and SHA-256](sources.json)

## Português

O C veio do [Nubia SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/tz_log/tz_log.c), com a troca do include legado de ION por declarações SCM e a adição de metadados. A troca preserva a numeração de linhas usada pelas tags de alocação. `tmelog.h` veio da mesma revisão. Os cabeçalhos de ponte e memória segura vieram do [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/include).

As declarações SCM foram extraídas do [cabeçalho público](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/include/linux/firmware/qcom/qcom_scm.h). Os nomes dos parâmetros de `qcom_scm_request_encrypted_log` seguem a [definição do provedor](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/drivers/firmware/qcom_scm.c). A declaração de `qcom_scm_query_tz_time` foi inferida da chamada local. A sondagem de tipos reproduziu os sete CRCs importados do original.

## English

The C source came from [Nubia SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/tz_log/tz_log.c). The legacy ION include was replaced with SCM declarations and metadata was added. The replacement preserves allocation-tag line numbers. `tmelog.h` came from the same revision. Bridge and secure-memory headers came from [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/include).

SCM declarations were taken from the [public header](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/include/linux/firmware/qcom/qcom_scm.h). Parameter names for `qcom_scm_request_encrypted_log` follow the [provider definition](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/drivers/firmware/qcom_scm.c). The `qcom_scm_query_tz_time` declaration was inferred from the local call. A type probe reproduced all seven stock import CRCs.
