# leds-qcom-flash · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](leds-qcom-flash-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `leds-qcom-flash.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/leds-qcom-flash-prepared/test/` e `.build/leds-qcom-flash-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/leds-qcom-flash-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `leds-qcom-flash.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/leds-qcom-flash-prepared/test/` and `.build/leds-qcom-flash-prepared/recovery/`. The [preflight](../validation/leds-qcom-flash-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/leds-qcom-flash-candidate.json) · [Preparador / Preparer](../tools/prepare_leds-qcom-flash_image.py) · [Sonda / Probe](../tools/probe_leds-qcom-flash_trial.py)
