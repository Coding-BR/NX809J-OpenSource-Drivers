# repeater · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](repeater-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `repeater.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/repeater-prepared/test/` e `.build/repeater-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/repeater-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `repeater.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/repeater-prepared/test/` and `.build/repeater-prepared/recovery/`. The [preflight](../validation/repeater-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/repeater-candidate.json) · [Preparador / Preparer](../tools/prepare_repeater_image.py) · [Sonda / Probe](../tools/probe_repeater_trial.py)
