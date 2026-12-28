# hvc_gunyah · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](hvc-gunyah-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `hvc_gunyah.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/hvc-gunyah-prepared/test/` e `.build/hvc-gunyah-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/hvc-gunyah-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `hvc_gunyah.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/hvc-gunyah-prepared/test/` and `.build/hvc-gunyah-prepared/recovery/`. The [preflight](../validation/hvc-gunyah-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/hvc-gunyah-candidate.json) · [Preparador / Preparer](../tools/prepare_hvc_gunyah_image.py) · [Sonda / Probe](../tools/probe_hvc_gunyah_trial.py)
