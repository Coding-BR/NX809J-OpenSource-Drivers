# mpam_msc · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](mpam-msc-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `mpam_msc.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/mpam-msc-prepared/test/` e `.build/mpam-msc-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/mpam-msc-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `mpam_msc.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/mpam-msc-prepared/test/` and `.build/mpam-msc-prepared/recovery/`. The [preflight](../validation/mpam-msc-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/mpam-msc-candidate.json) · [Preparador / Preparer](../tools/prepare_mpam_msc_image.py) · [Sonda / Probe](../tools/probe_mpam_msc_trial.py)
