# qti-ocp-notifier · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti-ocp-notifier-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti-ocp-notifier.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti-ocp-notifier-prepared/test/` e `.build/qti-ocp-notifier-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti-ocp-notifier-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti-ocp-notifier.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti-ocp-notifier-prepared/test/` and `.build/qti-ocp-notifier-prepared/recovery/`. The [preflight](../validation/qti-ocp-notifier-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti-ocp-notifier-candidate.json) · [Preparador / Preparer](../tools/prepare_qti-ocp-notifier_image.py) · [Sonda / Probe](../tools/probe_qti-ocp-notifier_trial.py)
