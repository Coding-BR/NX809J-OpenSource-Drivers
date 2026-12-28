# cnss_nl · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](cnss_nl-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `cnss_nl.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/cnss_nl-prepared/test/` e `.build/cnss_nl-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/cnss_nl-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `cnss_nl.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/cnss_nl-prepared/test/` and `.build/cnss_nl-prepared/recovery/`. The [preflight](../validation/cnss_nl-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/cnss_nl-candidate.json) · [Preparador / Preparer](../tools/prepare_cnss_nl_image.py) · [Sonda / Probe](../tools/probe_cnss_nl_trial.py)
