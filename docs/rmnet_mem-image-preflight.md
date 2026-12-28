# rmnet_mem · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](rmnet_mem-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `rmnet_mem.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/rmnet_mem-prepared/test/` e `.build/rmnet_mem-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/rmnet_mem-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `rmnet_mem.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/rmnet_mem-prepared/test/` and `.build/rmnet_mem-prepared/recovery/`. The [preflight](../validation/rmnet_mem-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/rmnet_mem-candidate.json) · [Preparador / Preparer](../tools/prepare_rmnet_mem_image.py) · [Sonda / Probe](../tools/probe_rmnet_mem_trial.py)
