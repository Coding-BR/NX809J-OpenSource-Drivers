# bt_fm_swr · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](bt_fm_swr-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `bt_fm_swr.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/bt_fm_swr-prepared/test/` e `.build/bt_fm_swr-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/bt_fm_swr-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `bt_fm_swr.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/bt_fm_swr-prepared/test/` and `.build/bt_fm_swr-prepared/recovery/`. The [preflight](../validation/bt_fm_swr-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/bt_fm_swr-candidate.json) · [Preparador / Preparer](../tools/prepare_bt_fm_swr_image.py) · [Sonda / Probe](../tools/probe_bt_fm_swr_trial.py)
