# nb7vpq904m · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](nb7vpq904m-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `nb7vpq904m.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/nb7vpq904m-prepared/test/` e `.build/nb7vpq904m-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/nb7vpq904m-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `nb7vpq904m.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/nb7vpq904m-prepared/test/` and `.build/nb7vpq904m-prepared/recovery/`. The [preflight](../validation/nb7vpq904m-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/nb7vpq904m-candidate.json) · [Preparador / Preparer](../tools/prepare_nb7vpq904m_image.py) · [Sonda / Probe](../tools/probe_nb7vpq904m_trial.py)
