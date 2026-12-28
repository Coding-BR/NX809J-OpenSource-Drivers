# coresight-tmc-sec · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](coresight-tmc-sec-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `coresight-tmc-sec.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/coresight-tmc-sec-prepared/test/` e `.build/coresight-tmc-sec-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/coresight-tmc-sec-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `coresight-tmc-sec.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/coresight-tmc-sec-prepared/test/` and `.build/coresight-tmc-sec-prepared/recovery/`. The [preflight](../validation/coresight-tmc-sec-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/coresight-tmc-sec-candidate.json) · [Preparador / Preparer](../tools/prepare_coresight-tmc-sec_image.py) · [Sonda / Probe](../tools/probe_coresight-tmc-sec_trial.py)
