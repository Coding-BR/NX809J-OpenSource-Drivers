# smmu_proxy_dlkm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](smmu-proxy-dlkm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `smmu_proxy_dlkm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/smmu-proxy-dlkm-prepared/test/` e `.build/smmu-proxy-dlkm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/smmu-proxy-dlkm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `smmu_proxy_dlkm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/smmu-proxy-dlkm-prepared/test/` and `.build/smmu-proxy-dlkm-prepared/recovery/`. The [preflight](../validation/smmu-proxy-dlkm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/smmu-proxy-dlkm-candidate.json) · [Preparador / Preparer](../tools/prepare_smmu_proxy_dlkm_image.py) · [Sonda / Probe](../tools/probe_smmu_proxy_dlkm_trial.py)
