# coresight-qmi · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](coresight-qmi-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `coresight-qmi.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/coresight-qmi-prepared/test/` e `.build/coresight-qmi-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/coresight-qmi-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `coresight-qmi.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/coresight-qmi-prepared/test/` and `.build/coresight-qmi-prepared/recovery/`. The [preflight](../validation/coresight-qmi-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/coresight-qmi-candidate.json) · [Preparador / Preparer](../tools/prepare_coresight-qmi_image.py) · [Sonda / Probe](../tools/probe_coresight-qmi_trial.py)
