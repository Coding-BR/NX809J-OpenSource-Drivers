# qcom_tzmem · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID de `qcom_tzmem` corresponde à candidata assinada Coding-BR. Os sete módulos anteriores mantiveram suas identidades. A sonda confirmou o vínculo com `qcom_scm` original e não encontrou os marcadores de erro pesquisados.

O TWRP conferiu o slot, os alvos e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`, com hashes de leitura conferidos. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. Operações diretas do mundo seguro e suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active `qcom_tzmem` Build ID matches the signed Coding-BR candidate. The seven previous modules retained their identities. The probe confirmed binding to stock `qcom_scm` and found no matching error markers.

TWRP verified the targets, slot and test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written, with readback hashes verified. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct secure-world operations and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/qcom-tzmem-device-result-20270102.json)
- [Revisão offline / Offline review](qcom-tzmem-offline-review.md) · [Par AVB / AVB pair](../validation/qcom-tzmem-boot-trial-20270102.json)
- [TWRP](../tools/qcom_tzmem_boot_trial.sh) · [Sonda / Probe](../tools/probe_qcom_tzmem_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-qcom-tzmem-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
