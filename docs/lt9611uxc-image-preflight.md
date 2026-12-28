# lt9611uxc · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](lt9611uxc-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `lt9611uxc.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/lt9611uxc-prepared/test/` e `.build/lt9611uxc-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/lt9611uxc-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `lt9611uxc.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/lt9611uxc-prepared/test/` and `.build/lt9611uxc-prepared/recovery/`. The [preflight](../validation/lt9611uxc-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/lt9611uxc-candidate.json) · [Preparador / Preparer](../tools/prepare_lt9611uxc_image.py) · [Sonda / Probe](../tools/probe_lt9611uxc_trial.py)
