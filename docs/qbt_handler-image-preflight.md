# qbt_handler · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qbt_handler-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qbt_handler.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qbt_handler-prepared/test/` e `.build/qbt_handler-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qbt_handler-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qbt_handler.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qbt_handler-prepared/test/` and `.build/qbt_handler-prepared/recovery/`. The [preflight](../validation/qbt_handler-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qbt_handler-candidate.json) · [Preparador / Preparer](../tools/prepare_qbt_handler_image.py) · [Sonda / Probe](../tools/probe_qbt_handler_trial.py)
