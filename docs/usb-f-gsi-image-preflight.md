# usb_f_gsi · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](usb-f-gsi-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `usb_f_gsi.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/usb-f-gsi-prepared/test/` e `.build/usb-f-gsi-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/usb-f-gsi-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `usb_f_gsi.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/usb-f-gsi-prepared/test/` and `.build/usb-f-gsi-prepared/recovery/`. The [preflight](../validation/usb-f-gsi-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/usb-f-gsi-candidate.json) · [Preparador / Preparer](../tools/prepare_usb_f_gsi_image.py) · [Sonda / Probe](../tools/probe_usb_f_gsi_trial.py)
