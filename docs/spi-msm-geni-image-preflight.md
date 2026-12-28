# spi-msm-geni · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](spi-msm-geni-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `spi-msm-geni.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/spi-msm-geni-prepared/test/` e `.build/spi-msm-geni-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/spi-msm-geni-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `spi-msm-geni.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/spi-msm-geni-prepared/test/` and `.build/spi-msm-geni-prepared/recovery/`. The [preflight](../validation/spi-msm-geni-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/spi-msm-geni-candidate.json) · [Preparador / Preparer](../tools/prepare_spi-msm-geni_image.py) · [Sonda / Probe](../tools/probe_spi-msm-geni_trial.py)
