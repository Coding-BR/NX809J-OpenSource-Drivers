# qcom_va_minidump · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-va-minidump-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_va_minidump.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-va-minidump-prepared/test/` e `.build/qcom-va-minidump-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-va-minidump-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_va_minidump.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-va-minidump-prepared/test/` and `.build/qcom-va-minidump-prepared/recovery/`. The [preflight](../validation/qcom-va-minidump-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-va-minidump-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_va_minidump_image.py) · [Sonda / Probe](../tools/probe_qcom_va_minidump_trial.py)
