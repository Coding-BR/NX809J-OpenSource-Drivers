# dmesg_dumper · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](dmesg-dumper-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `dmesg_dumper.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/dmesg-dumper-prepared/test/` e `.build/dmesg-dumper-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/dmesg-dumper-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `dmesg_dumper.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/dmesg-dumper-prepared/test/` and `.build/dmesg-dumper-prepared/recovery/`. The [preflight](../validation/dmesg-dumper-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/dmesg-dumper-candidate.json) · [Preparador / Preparer](../tools/prepare_dmesg_dumper_image.py) · [Sonda / Probe](../tools/probe_dmesg_dumper_trial.py)
