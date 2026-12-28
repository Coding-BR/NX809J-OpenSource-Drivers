# wsa883x_dlkm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](wsa883x_dlkm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `wsa883x_dlkm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/wsa883x_dlkm-prepared/test/` e `.build/wsa883x_dlkm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/wsa883x_dlkm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `wsa883x_dlkm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/wsa883x_dlkm-prepared/test/` and `.build/wsa883x_dlkm-prepared/recovery/`. The [preflight](../validation/wsa883x_dlkm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/wsa883x_dlkm-candidate.json) · [Preparador / Preparer](../tools/prepare_wsa883x_dlkm_image.py) · [Sonda / Probe](../tools/probe_wsa883x_dlkm_trial.py)
