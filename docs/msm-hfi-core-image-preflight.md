# msm_hfi_core · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](msm-hfi-core-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `msm_hfi_core.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/msm-hfi-core-prepared/test/` e `.build/msm-hfi-core-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/msm-hfi-core-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `msm_hfi_core.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/msm-hfi-core-prepared/test/` and `.build/msm-hfi-core-prepared/recovery/`. The [preflight](../validation/msm-hfi-core-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/msm-hfi-core-candidate.json) · [Preparador / Preparer](../tools/prepare_msm_hfi_core_image.py) · [Sonda / Probe](../tools/probe_msm_hfi_core_trial.py)
