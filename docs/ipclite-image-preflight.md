# ipclite · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](ipclite-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `ipclite.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/ipclite-prepared/test/` e `.build/ipclite-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/ipclite-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `ipclite.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/ipclite-prepared/test/` and `.build/ipclite-prepared/recovery/`. The [preflight](../validation/ipclite-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/ipclite-candidate.json) · [Preparador / Preparer](../tools/prepare_ipclite_image.py) · [Sonda / Probe](../tools/probe_ipclite_trial.py)
