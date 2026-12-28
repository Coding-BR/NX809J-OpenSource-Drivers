# lmh_stats · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](lmh-stats-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `lmh_stats.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/lmh-stats-prepared/test/` e `.build/lmh-stats-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/lmh-stats-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `lmh_stats.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/lmh-stats-prepared/test/` and `.build/lmh-stats-prepared/recovery/`. The [preflight](../validation/lmh-stats-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/lmh-stats-candidate.json) · [Preparador / Preparer](../tools/prepare_lmh_stats_image.py) · [Sonda / Probe](../tools/probe_lmh_stats_trial.py)
