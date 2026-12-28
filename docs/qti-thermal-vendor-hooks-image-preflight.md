# qti_thermal_vendor_hooks · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qti-thermal-vendor-hooks-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qti_thermal_vendor_hooks.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qti-thermal-vendor-hooks-prepared/test/` e `.build/qti-thermal-vendor-hooks-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qti-thermal-vendor-hooks-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qti_thermal_vendor_hooks.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qti-thermal-vendor-hooks-prepared/test/` and `.build/qti-thermal-vendor-hooks-prepared/recovery/`. The [preflight](../validation/qti-thermal-vendor-hooks-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qti-thermal-vendor-hooks-candidate.json) · [Preparador / Preparer](../tools/prepare_qti_thermal_vendor_hooks_image.py) · [Sonda / Probe](../tools/probe_qti_thermal_vendor_hooks_trial.py)
