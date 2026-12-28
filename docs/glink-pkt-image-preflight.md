# glink_pkt · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](glink-pkt-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `glink_pkt.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/glink-pkt-prepared/test/` e `.build/glink-pkt-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/glink-pkt-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `glink_pkt.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/glink-pkt-prepared/test/` and `.build/glink-pkt-prepared/recovery/`. The [preflight](../validation/glink-pkt-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/glink-pkt-candidate.json) · [Preparador / Preparer](../tools/prepare_glink_pkt_image.py) · [Sonda / Probe](../tools/probe_glink_pkt_trial.py)
