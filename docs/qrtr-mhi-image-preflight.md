# qrtr-mhi · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qrtr-mhi-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qrtr-mhi.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qrtr-mhi-prepared/test/` e `.build/qrtr-mhi-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qrtr-mhi-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qrtr-mhi.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qrtr-mhi-prepared/test/` and `.build/qrtr-mhi-prepared/recovery/`. The [preflight](../validation/qrtr-mhi-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qrtr-mhi-candidate.json) · [Preparador / Preparer](../tools/prepare_qrtr-mhi_image.py) · [Sonda / Probe](../tools/probe_qrtr-mhi_trial.py)
