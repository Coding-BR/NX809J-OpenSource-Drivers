# qti_btl · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti-btl-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti_btl.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti-btl-prepared/test/` e `.build/qti-btl-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti-btl-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti_btl.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti-btl-prepared/test/` and `.build/qti-btl-prepared/recovery/`. The [preflight](../validation/qti-btl-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti-btl-candidate.json) · [Preparador / Preparer](../tools/prepare_qti_btl_image.py) · [Sonda / Probe](../tools/probe_qti_btl_trial.py)
