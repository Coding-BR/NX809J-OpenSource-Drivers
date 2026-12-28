# pinctrl-spmi-gpio · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](pinctrl-spmi-gpio-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `pinctrl-spmi-gpio.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/pinctrl-spmi-gpio-prepared/test/` e `.build/pinctrl-spmi-gpio-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/pinctrl-spmi-gpio-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `pinctrl-spmi-gpio.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/pinctrl-spmi-gpio-prepared/test/` and `.build/pinctrl-spmi-gpio-prepared/recovery/`. The [preflight](../validation/pinctrl-spmi-gpio-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/pinctrl-spmi-gpio-candidate.json) · [Preparador / Preparer](../tools/prepare_pinctrl-spmi-gpio_image.py) · [Sonda / Probe](../tools/probe_pinctrl-spmi-gpio_trial.py)
