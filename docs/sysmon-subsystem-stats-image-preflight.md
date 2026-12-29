# sysmon_subsystem_stats · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](sysmon-subsystem-stats-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `sysmon_subsystem_stats.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/sysmon-subsystem-stats-prepared/test/` e `.build/sysmon-subsystem-stats-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/sysmon-subsystem-stats-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `sysmon_subsystem_stats.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/sysmon-subsystem-stats-prepared/test/` and `.build/sysmon-subsystem-stats-prepared/recovery/`. The [preflight](../validation/sysmon-subsystem-stats-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/sysmon-subsystem-stats-candidate.json) · [Preparador / Preparer](../tools/prepare_sysmon_subsystem_stats_image.py) · [Sonda / Probe](../tools/probe_sysmon_subsystem_stats_trial.py)
