# qti_dynamic_hw_trip · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti-dynamic-hw-trip-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti_dynamic_hw_trip.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti-dynamic-hw-trip-prepared/test/` e `.build/qti-dynamic-hw-trip-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti-dynamic-hw-trip-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti_dynamic_hw_trip.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti-dynamic-hw-trip-prepared/test/` and `.build/qti-dynamic-hw-trip-prepared/recovery/`. The [preflight](../validation/qti-dynamic-hw-trip-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti-dynamic-hw-trip-candidate.json) · [Preparador / Preparer](../tools/prepare_qti_dynamic_hw_trip_image.py) · [Sonda / Probe](../tools/probe_qti_dynamic_hw_trip_trial.py)
