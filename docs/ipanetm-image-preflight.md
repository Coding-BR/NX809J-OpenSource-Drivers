# ipanetm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](ipanetm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `ipanetm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/ipanetm-prepared/test/` e `.build/ipanetm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/ipanetm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `ipanetm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/ipanetm-prepared/test/` and `.build/ipanetm-prepared/recovery/`. The [preflight](../validation/ipanetm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/ipanetm-candidate.json) · [Preparador / Preparer](../tools/prepare_ipanetm_image.py) · [Sonda / Probe](../tools/probe_ipanetm_trial.py)
