# msm_hw_fence · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](msm-hw-fence-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `msm_hw_fence.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/msm-hw-fence-prepared/test/` e `.build/msm-hw-fence-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/msm-hw-fence-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `msm_hw_fence.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/msm-hw-fence-prepared/test/` and `.build/msm-hw-fence-prepared/recovery/`. The [preflight](../validation/msm-hw-fence-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/msm-hw-fence-candidate.json) · [Preparador / Preparer](../tools/prepare_msm_hw_fence_image.py) · [Sonda / Probe](../tools/probe_msm_hw_fence_trial.py)
