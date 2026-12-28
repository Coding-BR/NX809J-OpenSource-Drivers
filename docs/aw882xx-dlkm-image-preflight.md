# aw882xx_dlkm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](aw882xx-dlkm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `aw882xx_dlkm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/aw882xx-dlkm-prepared/test/` e `.build/aw882xx-dlkm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/aw882xx-dlkm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `aw882xx_dlkm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/aw882xx-dlkm-prepared/test/` and `.build/aw882xx-dlkm-prepared/recovery/`. The [preflight](../validation/aw882xx-dlkm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/aw882xx-dlkm-candidate.json) · [Preparador / Preparer](../tools/prepare_aw882xx_dlkm_image.py) · [Sonda / Probe](../tools/probe_aw882xx_dlkm_trial.py)
