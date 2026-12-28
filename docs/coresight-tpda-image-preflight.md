# coresight-tpda · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](coresight-tpda-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `coresight-tpda.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/coresight-tpda-prepared/test/` e `.build/coresight-tpda-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/coresight-tpda-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `coresight-tpda.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/coresight-tpda-prepared/test/` and `.build/coresight-tpda-prepared/recovery/`. The [preflight](../validation/coresight-tpda-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/coresight-tpda-candidate.json) · [Preparador / Preparer](../tools/prepare_coresight-tpda_image.py) · [Sonda / Probe](../tools/probe_coresight-tpda_trial.py)
