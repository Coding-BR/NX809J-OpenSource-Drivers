# rmnet_core · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](rmnet-core-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `rmnet_core.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/rmnet-core-prepared/test/` e `.build/rmnet-core-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/rmnet-core-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `rmnet_core.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/rmnet-core-prepared/test/` and `.build/rmnet-core-prepared/recovery/`. The [preflight](../validation/rmnet-core-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/rmnet-core-candidate.json) · [Preparador / Preparer](../tools/prepare_rmnet_core_image.py) · [Sonda / Probe](../tools/probe_rmnet_core_trial.py)
