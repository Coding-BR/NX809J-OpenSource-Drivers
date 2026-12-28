# qti-glink-adc · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti-glink-adc-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti-glink-adc.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti-glink-adc-prepared/test/` e `.build/qti-glink-adc-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti-glink-adc-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti-glink-adc.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti-glink-adc-prepared/test/` and `.build/qti-glink-adc-prepared/recovery/`. The [preflight](../validation/qti-glink-adc-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti-glink-adc-candidate.json) · [Preparador / Preparer](../tools/prepare_qti-glink-adc_image.py) · [Sonda / Probe](../tools/probe_qti-glink-adc_trial.py)
