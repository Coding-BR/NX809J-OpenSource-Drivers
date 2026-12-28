# nvmem_qfprom · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](nvmem_qfprom-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `nvmem_qfprom.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/nvmem_qfprom-prepared/test/` e `.build/nvmem_qfprom-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/nvmem_qfprom-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `nvmem_qfprom.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/nvmem_qfprom-prepared/test/` and `.build/nvmem_qfprom-prepared/recovery/`. The [preflight](../validation/nvmem_qfprom-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/nvmem_qfprom-candidate.json) · [Preparador / Preparer](../tools/prepare_nvmem_qfprom_image.py) · [Sonda / Probe](../tools/probe_nvmem_qfprom_trial.py)
