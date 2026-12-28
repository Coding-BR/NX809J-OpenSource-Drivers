# glink_probe · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](glink-probe-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `glink_probe.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/glink-probe-prepared/test/` e `.build/glink-probe-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/glink-probe-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `glink_probe.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/glink-probe-prepared/test/` and `.build/glink-probe-prepared/recovery/`. The [preflight](../validation/glink-probe-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/glink-probe-candidate.json) · [Preparador / Preparer](../tools/prepare_glink_probe_image.py) · [Sonda / Probe](../tools/probe_glink_probe_trial.py)
