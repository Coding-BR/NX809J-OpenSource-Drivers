# cpucp_log · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](cpucp-log-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `cpucp_log.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/cpucp-log-prepared/test/` e `.build/cpucp-log-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/cpucp-log-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `cpucp_log.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/cpucp-log-prepared/test/` and `.build/cpucp-log-prepared/recovery/`. The [preflight](../validation/cpucp-log-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/cpucp-log-candidate.json) · [Preparador / Preparer](../tools/prepare_cpucp_log_image.py) · [Sonda / Probe](../tools/probe_cpucp_log_trial.py)
