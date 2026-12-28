# phy-generic · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](phy-generic-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `phy-generic.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/phy-generic-prepared/test/` e `.build/phy-generic-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/phy-generic-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `phy-generic.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/phy-generic-prepared/test/` and `.build/phy-generic-prepared/recovery/`. The [preflight](../validation/phy-generic-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/phy-generic-candidate.json) · [Preparador / Preparer](../tools/prepare_phy-generic_image.py) · [Sonda / Probe](../tools/probe_phy-generic_trial.py)
