# spmi-pmic-arb-debug · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](spmi-pmic-arb-debug-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `spmi-pmic-arb-debug.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/spmi-pmic-arb-debug-prepared/test/` e `.build/spmi-pmic-arb-debug-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/spmi-pmic-arb-debug-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `spmi-pmic-arb-debug.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/spmi-pmic-arb-debug-prepared/test/` and `.build/spmi-pmic-arb-debug-prepared/recovery/`. The [preflight](../validation/spmi-pmic-arb-debug-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/spmi-pmic-arb-debug-candidate.json) · [Preparador / Preparer](../tools/prepare_spmi-pmic-arb-debug_image.py) · [Sonda / Probe](../tools/probe_spmi-pmic-arb-debug_trial.py)
