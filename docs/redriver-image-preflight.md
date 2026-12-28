# redriver · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](redriver-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `redriver.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/redriver-prepared/test/` e `.build/redriver-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/redriver-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `redriver.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/redriver-prepared/test/` and `.build/redriver-prepared/recovery/`. The [preflight](../validation/redriver-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/redriver-candidate.json) · [Preparador / Preparer](../tools/prepare_redriver_image.py) · [Sonda / Probe](../tools/probe_redriver_trial.py)
