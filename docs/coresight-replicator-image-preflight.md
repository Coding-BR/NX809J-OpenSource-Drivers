# coresight-replicator · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](coresight-replicator-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `coresight-replicator.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/coresight-replicator-prepared/test/` e `.build/coresight-replicator-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/coresight-replicator-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `coresight-replicator.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/coresight-replicator-prepared/test/` and `.build/coresight-replicator-prepared/recovery/`. The [preflight](../validation/coresight-replicator-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/coresight-replicator-candidate.json) · [Preparador / Preparer](../tools/prepare_coresight-replicator_image.py) · [Sonda / Probe](../tools/probe_coresight-replicator_trial.py)
