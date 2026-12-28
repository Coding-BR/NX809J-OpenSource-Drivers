# qcom_sysmon · Fontes / Sources

[Manifesto com URLs, licenças e hashes / URLs, licenses and hashes](sources.json)

## Português

A base veio do [LineageOS SM8750, revisão fixada](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5). O código anterior disponível correspondia a apenas 4 das 21 funções. A nova base contém o suporte a identificador de transação e os temporizadores de notificação.

A [base original](upstream-qcom_sysmon.c) e o [patch](changes.patch) permitem revisar as adaptações. O módulo do aparelho não contém o caminho de repetição SSCTL legado. O comprimento do nome da mensagem usa um byte no binário original. O cabeçalho QMI do projeto, já validado com `qmi_helpers`, é idêntico ao da revisão LineageOS utilizada. Os arquivos mantêm seus avisos de licença.

## English

The base came from [LineageOS SM8750 at a pinned revision](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5). The earlier available source matched only 4 of 21 functions. The new base includes transaction IDs and notification timers.

The [upstream base](upstream-qcom_sysmon.c) and [patch](changes.patch) document the adaptations. The device module has no legacy SSCTL retry path. Its message name length occupies one byte. The project's QMI header, already checked with `qmi_helpers`, is byte-identical to the pinned LineageOS header. Source license notices are preserved.
