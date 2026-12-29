# phy-msm-m31-eusb2 · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](phy-msm-m31-eusb2-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `phy-msm-m31-eusb2.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/phy-msm-m31-eusb2-prepared/test/` e `.build/phy-msm-m31-eusb2-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/phy-msm-m31-eusb2-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `phy-msm-m31-eusb2.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/phy-msm-m31-eusb2-prepared/test/` and `.build/phy-msm-m31-eusb2-prepared/recovery/`. The [preflight](../validation/phy-msm-m31-eusb2-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/phy-msm-m31-eusb2-candidate.json) · [Preparador / Preparer](../tools/prepare_phy-msm-m31-eusb2_image.py) · [Sonda / Probe](../tools/probe_phy-msm-m31-eusb2_trial.py)
