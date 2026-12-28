# governor_gpubw_mon · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](governor-gpubw-mon-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `governor_gpubw_mon.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/governor-gpubw-mon-prepared/test/` e `.build/governor-gpubw-mon-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/governor-gpubw-mon-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `governor_gpubw_mon.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/governor-gpubw-mon-prepared/test/` and `.build/governor-gpubw-mon-prepared/recovery/`. The [preflight](../validation/governor-gpubw-mon-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/governor-gpubw-mon-candidate.json) · [Preparador / Preparer](../tools/prepare_governor_gpubw_mon_image.py) · [Sonda / Probe](../tools/probe_governor_gpubw_mon_trial.py)
