# coresight-tpdm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](coresight-tpdm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `coresight-tpdm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/coresight-tpdm-prepared/test/` e `.build/coresight-tpdm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/coresight-tpdm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `coresight-tpdm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/coresight-tpdm-prepared/test/` and `.build/coresight-tpdm-prepared/recovery/`. The [preflight](../validation/coresight-tpdm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/coresight-tpdm-candidate.json) · [Preparador / Preparer](../tools/prepare_coresight-tpdm_image.py) · [Sonda / Probe](../tools/probe_coresight-tpdm_trial.py)
