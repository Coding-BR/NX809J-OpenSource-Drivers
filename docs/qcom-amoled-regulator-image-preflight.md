# qcom-amoled-regulator · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-amoled-regulator-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom-amoled-regulator.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-amoled-regulator-prepared/test/` e `.build/qcom-amoled-regulator-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-amoled-regulator-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom-amoled-regulator.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-amoled-regulator-prepared/test/` and `.build/qcom-amoled-regulator-prepared/recovery/`. The [preflight](../validation/qcom-amoled-regulator-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-amoled-regulator-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom-amoled-regulator_image.py) · [Sonda / Probe](../tools/probe_qcom-amoled-regulator_trial.py)
