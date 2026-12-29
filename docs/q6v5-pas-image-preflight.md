# qcom_q6v5_pas · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](q6v5-pas-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_q6v5_pas.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/q6v5-pas-prepared/test/` e `.build/q6v5-pas-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/q6v5-pas-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_q6v5_pas.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/q6v5-pas-prepared/test/` and `.build/q6v5-pas-prepared/recovery/`. The [preflight](../validation/q6v5-pas-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/q6v5-pas-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_q6v5_pas_image.py) · [Sonda / Probe](../tools/probe_qcom_q6v5_pas_trial.py)
