# cdsprm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](cdsprm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `cdsprm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/cdsprm-prepared/test/` e `.build/cdsprm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/cdsprm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `cdsprm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/cdsprm-prepared/test/` and `.build/cdsprm-prepared/recovery/`. The [preflight](../validation/cdsprm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/cdsprm-candidate.json) · [Preparador / Preparer](../tools/prepare_cdsprm_image.py) · [Sonda / Probe](../tools/probe_cdsprm_trial.py)
