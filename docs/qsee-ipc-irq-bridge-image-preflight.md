# qsee_ipc_irq_bridge · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](qsee-ipc-irq-bridge-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `qsee_ipc_irq_bridge.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/qsee-ipc-irq-bridge-prepared/test/` e `.build/qsee-ipc-irq-bridge-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/qsee-ipc-irq-bridge-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `qsee_ipc_irq_bridge.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/qsee-ipc-irq-bridge-prepared/test/` and `.build/qsee-ipc-irq-bridge-prepared/recovery/`. The [preflight](../validation/qsee-ipc-irq-bridge-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/qsee-ipc-irq-bridge-candidate.json) · [Preparador / Preparer](../tools/prepare_qsee_ipc_irq_bridge_image.py) · [Sonda / Probe](../tools/probe_qsee_ipc_irq_bridge_trial.py)
