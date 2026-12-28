# smp2p · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](smp2p-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `smp2p.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/smp2p-prepared/test/` e `.build/smp2p-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/smp2p-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `smp2p.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/smp2p-prepared/test/` and `.build/smp2p-prepared/recovery/`. The [preflight](../validation/smp2p-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/smp2p-candidate.json) · [Preparador / Preparer](../tools/prepare_smp2p_image.py) · [Sonda / Probe](../tools/probe_smp2p_trial.py)
