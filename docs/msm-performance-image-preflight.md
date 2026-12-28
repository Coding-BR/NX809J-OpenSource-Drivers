# msm_performance · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](msm-performance-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `msm_performance.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/msm-performance-prepared/test/` e `.build/msm-performance-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/msm-performance-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `msm_performance.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/msm-performance-prepared/test/` and `.build/msm-performance-prepared/recovery/`. The [preflight](../validation/msm-performance-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/msm-performance-candidate.json) · [Preparador / Preparer](../tools/prepare_msm_performance_image.py) · [Sonda / Probe](../tools/probe_msm_performance_trial.py)
