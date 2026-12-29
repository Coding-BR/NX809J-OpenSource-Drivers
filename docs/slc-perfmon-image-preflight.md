# slc_perfmon · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](slc-perfmon-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `slc_perfmon.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/slc-perfmon-prepared/test/` e `.build/slc-perfmon-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/slc-perfmon-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `slc_perfmon.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/slc-perfmon-prepared/test/` and `.build/slc-perfmon-prepared/recovery/`. The [preflight](../validation/slc-perfmon-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/slc-perfmon-candidate.json) · [Preparador / Preparer](../tools/prepare_slc_perfmon_image.py) · [Sonda / Probe](../tools/probe_slc_perfmon_trial.py)
