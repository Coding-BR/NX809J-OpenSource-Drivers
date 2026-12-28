# qcom_glink_spss · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qcom_glink_spss-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qcom_glink_spss.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qcom_glink_spss-prepared/test/` e `.build/qcom_glink_spss-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qcom_glink_spss-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qcom_glink_spss.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qcom_glink_spss-prepared/test/` and `.build/qcom_glink_spss-prepared/recovery/`. The [preflight](../validation/qcom_glink_spss-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qcom_glink_spss-candidate.json) · [Preparador / Preparer](../tools/prepare_qcom_glink_spss_image.py) · [Sonda / Probe](../tools/probe_qcom_glink_spss_trial.py)
