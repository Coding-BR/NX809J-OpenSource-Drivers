# cnss_prealloc · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](cnss_prealloc-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `cnss_prealloc.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/cnss_prealloc-prepared/test/` e `.build/cnss_prealloc-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/cnss_prealloc-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `cnss_prealloc.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/cnss_prealloc-prepared/test/` and `.build/cnss_prealloc-prepared/recovery/`. The [preflight](../validation/cnss_prealloc-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/cnss_prealloc-candidate.json) · [Preparador / Preparer](../tools/prepare_cnss_prealloc_image.py) · [Sonda / Probe](../tools/probe_cnss_prealloc_trial.py)
