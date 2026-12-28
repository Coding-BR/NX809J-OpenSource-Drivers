# hung_task_enh · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](hung-task-enh-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `hung_task_enh.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/hung-task-enh-prepared/test/` e `.build/hung-task-enh-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/hung-task-enh-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `hung_task_enh.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/hung-task-enh-prepared/test/` and `.build/hung-task-enh-prepared/recovery/`. The [preflight](../validation/hung-task-enh-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/hung-task-enh-candidate.json) · [Preparador / Preparer](../tools/prepare_hung_task_enh_image.py) · [Sonda / Probe](../tools/probe_hung_task_enh_trial.py)
