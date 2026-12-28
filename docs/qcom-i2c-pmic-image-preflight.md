# qcom-i2c-pmic · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-i2c-pmic-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom-i2c-pmic.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-i2c-pmic-prepared/test/` e `.build/qcom-i2c-pmic-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-i2c-pmic-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom-i2c-pmic.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-i2c-pmic-prepared/test/` and `.build/qcom-i2c-pmic-prepared/recovery/`. The [preflight](../validation/qcom-i2c-pmic-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-i2c-pmic-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom-i2c-pmic_image.py) · [Sonda / Probe](../tools/probe_qcom-i2c-pmic_trial.py)
