# altmode-glink · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](altmode-glink-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `altmode-glink.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/altmode-glink-prepared/test/` e `.build/altmode-glink-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/altmode-glink-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `altmode-glink.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/altmode-glink-prepared/test/` and `.build/altmode-glink-prepared/recovery/`. The [preflight](../validation/altmode-glink-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/altmode-glink-candidate.json) · [Preparador / Preparer](../tools/prepare_altmode-glink_image.py) · [Sonda / Probe](../tools/probe_altmode-glink_trial.py)
