# qti_ptd_share · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti-ptd-share-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti_ptd_share.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti-ptd-share-prepared/test/` e `.build/qti-ptd-share-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti-ptd-share-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti_ptd_share.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti-ptd-share-prepared/test/` and `.build/qti-ptd-share-prepared/recovery/`. The [preflight](../validation/qti-ptd-share-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti-ptd-share-candidate.json) · [Preparador / Preparer](../tools/prepare_qti_ptd_share_image.py) · [Sonda / Probe](../tools/probe_qti_ptd_share_trial.py)
