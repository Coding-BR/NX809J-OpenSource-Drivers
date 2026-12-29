# sys_pm_vx · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](sys-pm-vx-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `sys_pm_vx.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/sys-pm-vx-prepared/test/` e `.build/sys-pm-vx-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/sys-pm-vx-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `sys_pm_vx.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/sys-pm-vx-prepared/test/` and `.build/sys-pm-vx-prepared/recovery/`. The [preflight](../validation/sys-pm-vx-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/sys-pm-vx-candidate.json) · [Preparador / Preparer](../tools/prepare_sys_pm_vx_image.py) · [Sonda / Probe](../tools/probe_sys_pm_vx_trial.py)
