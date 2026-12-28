# coresight-remote-etm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](coresight-remote-etm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `coresight-remote-etm.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/coresight-remote-etm-prepared/test/` e `.build/coresight-remote-etm-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/coresight-remote-etm-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `coresight-remote-etm.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/coresight-remote-etm-prepared/test/` and `.build/coresight-remote-etm-prepared/recovery/`. The [preflight](../validation/coresight-remote-etm-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/coresight-remote-etm-candidate.json) · [Preparador / Preparer](../tools/prepare_coresight-remote-etm_image.py) · [Sonda / Probe](../tools/probe_coresight-remote-etm_trial.py)
