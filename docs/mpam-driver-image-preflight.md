# mpam · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](mpam-driver-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `mpam.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/mpam-driver-prepared/test/` e `.build/mpam-driver-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/mpam-driver-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `mpam.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/mpam-driver-prepared/test/` and `.build/mpam-driver-prepared/recovery/`. The [preflight](../validation/mpam-driver-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/mpam-driver-candidate.json) · [Preparador / Preparer](../tools/prepare_mpam_image.py) · [Sonda / Probe](../tools/probe_mpam_trial.py)
