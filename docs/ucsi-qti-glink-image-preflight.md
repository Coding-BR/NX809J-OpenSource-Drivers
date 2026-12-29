# ucsi_qti_glink · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](ucsi-qti-glink-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `ucsi_qti_glink.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/ucsi-qti-glink-prepared/test/` e `.build/ucsi-qti-glink-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/ucsi-qti-glink-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `ucsi_qti_glink.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/ucsi-qti-glink-prepared/test/` and `.build/ucsi-qti-glink-prepared/recovery/`. The [preflight](../validation/ucsi-qti-glink-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/ucsi-qti-glink-candidate.json) · [Preparador / Preparer](../tools/prepare_ucsi_qti_glink_image.py) · [Sonda / Probe](../tools/probe_ucsi_qti_glink_trial.py)
