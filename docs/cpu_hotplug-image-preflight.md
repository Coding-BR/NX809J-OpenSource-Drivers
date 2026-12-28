# cpu_hotplug · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](cpu_hotplug-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `cpu_hotplug.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/cpu_hotplug-prepared/test/` e `.build/cpu_hotplug-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/cpu_hotplug-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `cpu_hotplug.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/cpu_hotplug-prepared/test/` and `.build/cpu_hotplug-prepared/recovery/`. The [preflight](../validation/cpu_hotplug-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/cpu_hotplug-candidate.json) · [Preparador / Preparer](../tools/prepare_cpu_hotplug_image.py) · [Sonda / Probe](../tools/probe_cpu_hotplug_trial.py)
