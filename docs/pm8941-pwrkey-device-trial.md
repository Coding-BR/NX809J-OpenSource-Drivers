# pm8941-pwrkey · Ensaio no aparelho / Device trial

## Português

A candidata Coding-BR foi instalada no NX809J após autorização específica. Pelo TWRP, conferimos os arquivos de recuperação via USB, o slot `_a` e os hashes antes de gravar somente `vendor_dlkm_a` e `vbmeta_a`. O Android iniciou com SELinux enforcing. O hash do módulo assinado e o Build ID corresponderam à candidata. Os vínculos de plataforma `pwrkey` e `resin` estavam presentes.

O usuário confirmou uma pressão breve. A leitura de `pmic_pwrkey` registrou eventos `KEY_POWER` de pressionar e soltar. A captura incluiu dois pares completos e um evento final sem soltura registrada. Pressão longa, desligamento forçado, suspensão e retomada física permanecem sem teste. A diferença no tratamento do temporizador e as importações adicionais impedem afirmar equivalência integral.

## English

The Coding-BR candidate was installed on the NX809J with specific authorization. TWRP recovery files over USB, slot `_a` and hashes were checked before writing only `vendor_dlkm_a` and `vbmeta_a`. Android booted with SELinux enforcing. The signed module hash and Build ID matched the candidate. Both `pwrkey` and `resin` platform bindings were present.

The user confirmed a brief press. Read-only capture from `pmic_pwrkey` recorded `KEY_POWER` down and up events. The capture contained two complete pairs and a final down without a recorded up. Long presses, forced shutdown and physical suspend/resume remain untested. Timer handling and additional imports differ, so full equivalence remains unproven.

## Evidências / Evidence

[Resultado no aparelho / Device result](../validation/pm8941-pwrkey-device-result.json) · [Evento da tecla / Key event](../validation/pm8941-pwrkey-key-event.json) · [Revisão / Review](pm8941-pwrkey-reconstruction.md) · [Assinatura / Signature](../validation/pm8941-pwrkey-signed-trial.json) · [Imagens / Images](../validation/pm8941-pwrkey-image-preflight.json) · [Preparação / Preparation](../tools/prepare_pm8941_pwrkey_trial_image.py) · [Gravação / Write](../tools/write_pm8941_pwrkey_trial.sh) · [Restauração / Recovery](../tools/restore_pm8941_pwrkey_trial.sh) · [Leitura / Read-only probe](../tools/probe_pm8941_pwrkey_device.py)
