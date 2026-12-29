# qcom_lpm_monitor · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom-lpm-monitor-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_lpm_monitor.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom-lpm-monitor-prepared/test/` e `.build/qcom-lpm-monitor-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom-lpm-monitor-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_lpm_monitor.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom-lpm-monitor-prepared/test/` and `.build/qcom-lpm-monitor-prepared/recovery/`. The [preflight](../validation/qcom-lpm-monitor-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom-lpm-monitor-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_lpm_monitor_image.py) · [Sonda / Probe](../tools/probe_qcom_lpm_monitor_trial.py)
