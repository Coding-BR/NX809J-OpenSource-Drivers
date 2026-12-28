# btfm_slim_codec · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](btfm-slim-codec-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `btfm_slim_codec.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/btfm-slim-codec-prepared/test/` e `.build/btfm-slim-codec-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/btfm-slim-codec-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `btfm_slim_codec.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/btfm-slim-codec-prepared/test/` and `.build/btfm-slim-codec-prepared/recovery/`. The [preflight](../validation/btfm-slim-codec-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/btfm-slim-codec-candidate.json) · [Preparador / Preparer](../tools/prepare_btfm_slim_codec_image.py) · [Sonda / Probe](../tools/probe_btfm_slim_codec_trial.py)
