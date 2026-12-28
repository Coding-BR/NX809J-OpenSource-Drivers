# wcd9378_slave_dlkm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](wcd9378_slave_dlkm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `wcd9378_slave_dlkm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/wcd9378_slave_dlkm-prepared/test/` e `.build/wcd9378_slave_dlkm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/wcd9378_slave_dlkm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `wcd9378_slave_dlkm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/wcd9378_slave_dlkm-prepared/test/` and `.build/wcd9378_slave_dlkm-prepared/recovery/`. The [preflight](../validation/wcd9378_slave_dlkm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/wcd9378_slave_dlkm-candidate.json) · [Preparador / Preparer](../tools/prepare_wcd9378_slave_dlkm_image.py) · [Sonda / Probe](../tools/probe_wcd9378_slave_dlkm_trial.py)
