# microdump_collector · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](microdump-collector-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `microdump_collector.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/microdump-collector-prepared/test/` e `.build/microdump-collector-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/microdump-collector-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `microdump_collector.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/microdump-collector-prepared/test/` and `.build/microdump-collector-prepared/recovery/`. The [preflight](../validation/microdump-collector-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/microdump-collector-candidate.json) · [Preparador / Preparer](../tools/prepare_microdump_collector_image.py) · [Sonda / Probe](../tools/probe_microdump_collector_trial.py)
