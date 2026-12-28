# qti_amoled_ecm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti_amoled_ecm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti_amoled_ecm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti_amoled_ecm-prepared/test/` e `.build/qti_amoled_ecm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti_amoled_ecm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti_amoled_ecm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti_amoled_ecm-prepared/test/` and `.build/qti_amoled_ecm-prepared/recovery/`. The [preflight](../validation/qti_amoled_ecm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti_amoled_ecm-candidate.json) · [Preparador / Preparer](../tools/prepare_qti_amoled_ecm_image.py) · [Sonda / Probe](../tools/probe_qti_amoled_ecm_trial.py)
