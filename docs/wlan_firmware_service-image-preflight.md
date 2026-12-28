# wlan_firmware_service · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](wlan_firmware_service-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `wlan_firmware_service.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/wlan_firmware_service-prepared/test/` e `.build/wlan_firmware_service-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/wlan_firmware_service-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `wlan_firmware_service.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/wlan_firmware_service-prepared/test/` and `.build/wlan_firmware_service-prepared/recovery/`. The [preflight](../validation/wlan_firmware_service-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/wlan_firmware_service-candidate.json) · [Preparador / Preparer](../tools/prepare_wlan_firmware_service_image.py) · [Sonda / Probe](../tools/probe_wlan_firmware_service_trial.py)
