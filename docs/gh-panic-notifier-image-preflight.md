# gh_panic_notifier · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](gh-panic-notifier-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `gh_panic_notifier.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/gh-panic-notifier-prepared/test/` e `.build/gh-panic-notifier-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/gh-panic-notifier-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `gh_panic_notifier.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/gh-panic-notifier-prepared/test/` and `.build/gh-panic-notifier-prepared/recovery/`. The [preflight](../validation/gh-panic-notifier-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/gh-panic-notifier-candidate.json) · [Preparador / Preparer](../tools/prepare_gh_panic_notifier_image.py) · [Sonda / Probe](../tools/probe_gh_panic_notifier_trial.py)
