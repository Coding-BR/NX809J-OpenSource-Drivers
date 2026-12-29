# rproc_qcom_common · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](rproc-qcom-common-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `rproc_qcom_common.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/rproc-qcom-common-prepared/test/` e `.build/rproc-qcom-common-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/rproc-qcom-common-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `rproc_qcom_common.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/rproc-qcom-common-prepared/test/` and `.build/rproc-qcom-common-prepared/recovery/`. The [preflight](../validation/rproc-qcom-common-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/rproc-qcom-common-candidate.json) · [Preparador / Preparer](../tools/prepare_rproc_qcom_common_image.py) · [Sonda / Probe](../tools/probe_rproc_qcom_common_trial.py)
