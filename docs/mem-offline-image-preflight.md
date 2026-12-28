# mem-offline · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](mem-offline-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `mem-offline.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/mem-offline-prepared/test/` e `.build/mem-offline-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/mem-offline-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `mem-offline.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/mem-offline-prepared/test/` and `.build/mem-offline-prepared/recovery/`. The [preflight](../validation/mem-offline-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/mem-offline-candidate.json) · [Preparador / Preparer](../tools/prepare_mem-offline_image.py) · [Sonda / Probe](../tools/probe_mem-offline_trial.py)
