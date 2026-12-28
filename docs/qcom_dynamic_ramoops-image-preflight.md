# qcom_dynamic_ramoops · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom_dynamic_ramoops-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_dynamic_ramoops.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom_dynamic_ramoops-prepared/test/` e `.build/qcom_dynamic_ramoops-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom_dynamic_ramoops-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_dynamic_ramoops.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom_dynamic_ramoops-prepared/test/` and `.build/qcom_dynamic_ramoops-prepared/recovery/`. The [preflight](../validation/qcom_dynamic_ramoops-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom_dynamic_ramoops-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_dynamic_ramoops_image.py) · [Sonda / Probe](../tools/probe_qcom_dynamic_ramoops_trial.py)
