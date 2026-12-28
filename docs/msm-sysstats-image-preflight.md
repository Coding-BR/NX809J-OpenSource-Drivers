# msm_sysstats · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](msm-sysstats-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `msm_sysstats.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/msm-sysstats-prepared/test/` e `.build/msm-sysstats-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/msm-sysstats-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `msm_sysstats.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/msm-sysstats-prepared/test/` and `.build/msm-sysstats-prepared/recovery/`. The [preflight](../validation/msm-sysstats-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/msm-sysstats-candidate.json) · [Preparador / Preparer](../tools/prepare_msm_sysstats_image.py) · [Sonda / Probe](../tools/probe_msm_sysstats_trial.py)
