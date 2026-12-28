# qcom_sysmon · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-sysmon-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_sysmon.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-sysmon-prepared/test/` e `.build/qcom-sysmon-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-sysmon-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_sysmon.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-sysmon-prepared/test/` and `.build/qcom-sysmon-prepared/recovery/`. The [preflight](../validation/qcom-sysmon-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-sysmon-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_sysmon_image.py) · [Sonda / Probe](../tools/probe_qcom_sysmon_trial.py)
