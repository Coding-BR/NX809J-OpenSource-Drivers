# pmic-glink-debug · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](pmic-glink-debug-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `pmic-glink-debug.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/pmic-glink-debug-prepared/test/` e `.build/pmic-glink-debug-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/pmic-glink-debug-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `pmic-glink-debug.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/pmic-glink-debug-prepared/test/` and `.build/pmic-glink-debug-prepared/recovery/`. The [preflight](../validation/pmic-glink-debug-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/pmic-glink-debug-candidate.json) · [Preparador / Preparer](../tools/prepare_pmic-glink-debug_image.py) · [Sonda / Probe](../tools/probe_pmic-glink-debug_trial.py)
