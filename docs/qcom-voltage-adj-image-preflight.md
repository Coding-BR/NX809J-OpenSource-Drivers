# qcom_voltage_adj · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-voltage-adj-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_voltage_adj.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-voltage-adj-prepared/test/` e `.build/qcom-voltage-adj-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-voltage-adj-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_voltage_adj.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-voltage-adj-prepared/test/` and `.build/qcom-voltage-adj-prepared/recovery/`. The [preflight](../validation/qcom-voltage-adj-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-voltage-adj-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_voltage_adj_image.py) · [Sonda / Probe](../tools/probe_qcom_voltage_adj_trial.py)
