# thermal_pause · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](thermal-pause-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `thermal_pause.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/thermal-pause-prepared/test/` e `.build/thermal-pause-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/thermal-pause-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `thermal_pause.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/thermal-pause-prepared/test/` and `.build/thermal-pause-prepared/recovery/`. The [preflight](../validation/thermal-pause-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/thermal-pause-candidate.json) · [Preparador / Preparer](../tools/prepare_thermal_pause_image.py) · [Sonda / Probe](../tools/probe_thermal_pause_trial.py)
