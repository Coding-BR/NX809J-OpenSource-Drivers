# phy-qcom-eusb2-repeater · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](phy-qcom-eusb2-repeater-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `phy-qcom-eusb2-repeater.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/phy-qcom-eusb2-repeater-prepared/test/` e `.build/phy-qcom-eusb2-repeater-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/phy-qcom-eusb2-repeater-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `phy-qcom-eusb2-repeater.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/phy-qcom-eusb2-repeater-prepared/test/` and `.build/phy-qcom-eusb2-repeater-prepared/recovery/`. The [preflight](../validation/phy-qcom-eusb2-repeater-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/phy-qcom-eusb2-repeater-candidate.json) · [Preparador / Preparer](../tools/prepare_phy-qcom-eusb2-repeater_image.py) · [Sonda / Probe](../tools/probe_phy-qcom-eusb2-repeater_trial.py)
