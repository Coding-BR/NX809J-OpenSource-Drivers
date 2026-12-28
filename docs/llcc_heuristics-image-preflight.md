# llcc_heuristics · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](llcc_heuristics-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `llcc_heuristics.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/llcc_heuristics-prepared/test/` e `.build/llcc_heuristics-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/llcc_heuristics-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `llcc_heuristics.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/llcc_heuristics-prepared/test/` and `.build/llcc_heuristics-prepared/recovery/`. The [preflight](../validation/llcc_heuristics-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/llcc_heuristics-candidate.json) · [Preparador / Preparer](../tools/prepare_llcc_heuristics_image.py) · [Sonda / Probe](../tools/probe_llcc_heuristics_trial.py)
