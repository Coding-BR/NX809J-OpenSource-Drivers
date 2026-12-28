# qcom_cache_allocation · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-cache-allocation-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_cache_allocation.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-cache-allocation-prepared/test/` e `.build/qcom-cache-allocation-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-cache-allocation-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_cache_allocation.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-cache-allocation-prepared/test/` and `.build/qcom-cache-allocation-prepared/recovery/`. The [preflight](../validation/qcom-cache-allocation-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-cache-allocation-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_cache_allocation_image.py) · [Sonda / Probe](../tools/probe_qcom_cache_allocation_trial.py)
