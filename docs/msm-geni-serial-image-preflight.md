# msm_geni_serial · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](msm-geni-serial-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `msm_geni_serial.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/msm-geni-serial-prepared/test/` e `.build/msm-geni-serial-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/msm-geni-serial-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `msm_geni_serial.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/msm-geni-serial-prepared/test/` and `.build/msm-geni-serial-prepared/recovery/`. The [preflight](../validation/msm-geni-serial-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/msm-geni-serial-candidate.json) · [Preparador / Preparer](../tools/prepare_msm_geni_serial_image.py) · [Sonda / Probe](../tools/probe_msm_geni_serial_trial.py)
