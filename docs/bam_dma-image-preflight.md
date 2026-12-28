# bam_dma · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](bam_dma-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `bam_dma.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/bam_dma-prepared/test/` e `.build/bam_dma-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/bam_dma-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `bam_dma.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/bam_dma-prepared/test/` and `.build/bam_dma-prepared/recovery/`. The [preflight](../validation/bam_dma-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/bam_dma-candidate.json) · [Preparador / Preparer](../tools/prepare_bam_dma_image.py) · [Sonda / Probe](../tools/probe_bam_dma_trial.py)
