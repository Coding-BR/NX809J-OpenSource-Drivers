# thermal_config · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](thermal-config-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `thermal_config.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/thermal-config-prepared/test/` e `.build/thermal-config-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/thermal-config-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `thermal_config.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/thermal-config-prepared/test/` and `.build/thermal-config-prepared/recovery/`. The [preflight](../validation/thermal-config-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/thermal-config-candidate.json) · [Preparador / Preparer](../tools/prepare_thermal_config_image.py) · [Sonda / Probe](../tools/probe_thermal_config_trial.py)
