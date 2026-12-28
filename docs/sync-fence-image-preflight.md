# sync_fence · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](sync-fence-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `sync_fence.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/sync-fence-prepared/test/` e `.build/sync-fence-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/sync-fence-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `sync_fence.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/sync-fence-prepared/test/` and `.build/sync-fence-prepared/recovery/`. The [preflight](../validation/sync-fence-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/sync-fence-candidate.json) · [Preparador / Preparer](../tools/prepare_sync_fence_image.py) · [Sonda / Probe](../tools/probe_sync_fence_trial.py)
