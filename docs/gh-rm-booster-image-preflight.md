# gh_rm_booster · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](gh-rm-booster-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `gh_rm_booster.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/gh-rm-booster-prepared/test/` e `.build/gh-rm-booster-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/gh-rm-booster-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `gh_rm_booster.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/gh-rm-booster-prepared/test/` and `.build/gh-rm-booster-prepared/recovery/`. The [preflight](../validation/gh-rm-booster-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/gh-rm-booster-candidate.json) · [Preparador / Preparer](../tools/prepare_gh_rm_booster_image.py) · [Sonda / Probe](../tools/probe_gh_rm_booster_trial.py)
