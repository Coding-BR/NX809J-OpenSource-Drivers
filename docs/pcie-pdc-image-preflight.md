# pcie-pdc · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](pcie-pdc-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `pcie-pdc.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/pcie-pdc-prepared/test/` e `.build/pcie-pdc-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/pcie-pdc-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `pcie-pdc.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/pcie-pdc-prepared/test/` and `.build/pcie-pdc-prepared/recovery/`. The [preflight](../validation/pcie-pdc-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/pcie-pdc-candidate.json) · [Preparador / Preparer](../tools/prepare_pcie-pdc_image.py) · [Sonda / Probe](../tools/probe_pcie-pdc_trial.py)
