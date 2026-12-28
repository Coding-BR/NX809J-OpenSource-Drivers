# mhi_dev_uci · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](mhi-dev-uci-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `mhi_dev_uci.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/mhi-dev-uci-prepared/test/` e `.build/mhi-dev-uci-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/mhi-dev-uci-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `mhi_dev_uci.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/mhi-dev-uci-prepared/test/` and `.build/mhi-dev-uci-prepared/recovery/`. The [preflight](../validation/mhi-dev-uci-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/mhi-dev-uci-candidate.json) · [Preparador / Preparer](../tools/prepare_mhi_dev_uci_image.py) · [Sonda / Probe](../tools/probe_mhi_dev_uci_trial.py)
