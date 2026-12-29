# debugcc-alor · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](debugcc-alor-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `debugcc-alor.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/debugcc-alor-prepared/test/` e `.build/debugcc-alor-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/debugcc-alor-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `debugcc-alor.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/debugcc-alor-prepared/test/` and `.build/debugcc-alor-prepared/recovery/`. The [preflight](../validation/debugcc-alor-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/debugcc-alor-candidate.json) · [Preparador / Preparer](../tools/prepare_debugcc-alor_image.py) · [Sonda / Probe](../tools/probe_debugcc-alor_trial.py)
