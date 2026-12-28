# rmnet_shs · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](rmnet_shs-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `rmnet_shs.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/rmnet_shs-prepared/test/` e `.build/rmnet_shs-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/rmnet_shs-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `rmnet_shs.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/rmnet_shs-prepared/test/` and `.build/rmnet_shs-prepared/recovery/`. The [preflight](../validation/rmnet_shs-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/rmnet_shs-candidate.json) · [Preparador / Preparer](../tools/prepare_rmnet_shs_image.py) · [Sonda / Probe](../tools/probe_rmnet_shs_trial.py)
