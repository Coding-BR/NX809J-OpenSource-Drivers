# leds-qpnp-vibrator-ldo · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](leds-qpnp-vibrator-ldo-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `leds-qpnp-vibrator-ldo.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/leds-qpnp-vibrator-ldo-prepared/test/` e `.build/leds-qpnp-vibrator-ldo-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/leds-qpnp-vibrator-ldo-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `leds-qpnp-vibrator-ldo.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/leds-qpnp-vibrator-ldo-prepared/test/` and `.build/leds-qpnp-vibrator-ldo-prepared/recovery/`. The [preflight](../validation/leds-qpnp-vibrator-ldo-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/leds-qpnp-vibrator-ldo-candidate.json) · [Preparador / Preparer](../tools/prepare_leds-qpnp-vibrator-ldo_image.py) · [Sonda / Probe](../tools/probe_leds-qpnp-vibrator-ldo_trial.py)
