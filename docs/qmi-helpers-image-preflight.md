# qmi_helpers · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qmi-helpers-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qmi_helpers.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qmi-helpers-prepared/test/` e `.build/qmi-helpers-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qmi-helpers-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qmi_helpers.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qmi-helpers-prepared/test/` and `.build/qmi-helpers-prepared/recovery/`. The [preflight](../validation/qmi-helpers-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qmi-helpers-candidate.json) · [Preparador / Preparer](../tools/prepare_qmi_helpers_image.py) · [Sonda / Probe](../tools/probe_qmi_helpers_trial.py)
