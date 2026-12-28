# qti_userspace_cdev · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti_userspace_cdev-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti_userspace_cdev.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti_userspace_cdev-prepared/test/` e `.build/qti_userspace_cdev-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti_userspace_cdev-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti_userspace_cdev.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti_userspace_cdev-prepared/test/` and `.build/qti_userspace_cdev-prepared/recovery/`. The [preflight](../validation/qti_userspace_cdev-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti_userspace_cdev-candidate.json) · [Preparador / Preparer](../tools/prepare_qti_userspace_cdev_image.py) · [Sonda / Probe](../tools/probe_qti_userspace_cdev_trial.py)
