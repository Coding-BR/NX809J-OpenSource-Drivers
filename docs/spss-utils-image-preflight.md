# spss_utils · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](spss-utils-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `spss_utils.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/spss-utils-prepared/test/` e `.build/spss-utils-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/spss-utils-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `spss_utils.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/spss-utils-prepared/test/` and `.build/spss-utils-prepared/recovery/`. The [preflight](../validation/spss-utils-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/spss-utils-candidate.json) · [Preparador / Preparer](../tools/prepare_spss_utils_image.py) · [Sonda / Probe](../tools/probe_spss_utils_trial.py)
