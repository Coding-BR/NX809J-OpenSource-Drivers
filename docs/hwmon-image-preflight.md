# hwmon · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](hwmon-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `hwmon.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/hwmon-prepared/test/` e `.build/hwmon-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/hwmon-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `hwmon.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/hwmon-prepared/test/` and `.build/hwmon-prepared/recovery/`. The [preflight](../validation/hwmon-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/hwmon-candidate.json) · [Preparador / Preparer](../tools/prepare_hwmon_image.py) · [Sonda / Probe](../tools/probe_hwmon_trial.py)
