# btpower · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](btpower-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `btpower.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/btpower-prepared/test/` e `.build/btpower-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/btpower-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `btpower.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/btpower-prepared/test/` and `.build/btpower-prepared/recovery/`. The [preflight](../validation/btpower-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/btpower-candidate.json) · [Preparador / Preparer](../tools/prepare_btpower_image.py) · [Sonda / Probe](../tools/probe_btpower_trial.py)
