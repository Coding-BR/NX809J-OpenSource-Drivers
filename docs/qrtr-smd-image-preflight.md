# qrtr-smd · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qrtr-smd-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qrtr-smd.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qrtr-smd-prepared/test/` e `.build/qrtr-smd-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qrtr-smd-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qrtr-smd.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qrtr-smd-prepared/test/` and `.build/qrtr-smd-prepared/recovery/`. The [preflight](../validation/qrtr-smd-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qrtr-smd-candidate.json) · [Preparador / Preparer](../tools/prepare_qrtr-smd_image.py) · [Sonda / Probe](../tools/probe_qrtr-smd_trial.py)
