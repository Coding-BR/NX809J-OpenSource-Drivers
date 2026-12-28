# pdr_interface · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](pdr-interface-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `pdr_interface.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/pdr-interface-prepared/test/` e `.build/pdr-interface-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/pdr-interface-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `pdr_interface.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/pdr-interface-prepared/test/` and `.build/pdr-interface-prepared/recovery/`. The [preflight](../validation/pdr-interface-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/pdr-interface-candidate.json) · [Preparador / Preparer](../tools/prepare_pdr_interface_image.py) · [Sonda / Probe](../tools/probe_pdr_interface_trial.py)
