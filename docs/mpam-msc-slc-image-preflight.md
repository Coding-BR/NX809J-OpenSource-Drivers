# mpam_msc_slc · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](mpam-msc-slc-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `mpam_msc_slc.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/mpam-msc-slc-prepared/test/` e `.build/mpam-msc-slc-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/mpam-msc-slc-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `mpam_msc_slc.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/mpam-msc-slc-prepared/test/` and `.build/mpam-msc-slc-prepared/recovery/`. The [preflight](../validation/mpam-msc-slc-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/mpam-msc-slc-candidate.json) · [Preparador / Preparer](../tools/prepare_mpam_msc_slc_image.py) · [Sonda / Probe](../tools/probe_mpam_msc_slc_trial.py)
