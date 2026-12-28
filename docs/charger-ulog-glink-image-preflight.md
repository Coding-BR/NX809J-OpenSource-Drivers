# charger-ulog-glink · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](charger-ulog-glink-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `charger-ulog-glink.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/charger-ulog-glink-prepared/test/` e `.build/charger-ulog-glink-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/charger-ulog-glink-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `charger-ulog-glink.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/charger-ulog-glink-prepared/test/` and `.build/charger-ulog-glink-prepared/recovery/`. The [preflight](../validation/charger-ulog-glink-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/charger-ulog-glink-candidate.json) · [Preparador / Preparer](../tools/prepare_charger-ulog-glink_image.py) · [Sonda / Probe](../tools/probe_charger-ulog-glink_trial.py)
