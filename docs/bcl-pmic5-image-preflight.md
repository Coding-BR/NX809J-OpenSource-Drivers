# bcl_pmic5 · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](bcl-pmic5-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `bcl_pmic5.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/bcl-pmic5-prepared/test/` e `.build/bcl-pmic5-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/bcl-pmic5-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `bcl_pmic5.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/bcl-pmic5-prepared/test/` and `.build/bcl-pmic5-prepared/recovery/`. The [preflight](../validation/bcl-pmic5-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/bcl-pmic5-candidate.json) · [Preparador / Preparer](../tools/prepare_bcl_pmic5_image.py) · [Sonda / Probe](../tools/probe_bcl_pmic5_trial.py)
