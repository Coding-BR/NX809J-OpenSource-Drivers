# gh_arm_drv · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID ativo corresponde à candidata assinada Coding-BR. Os três módulos de memória e `gh_msgq` mantiveram suas identidades. `gh_rm_drv` permanece vinculado ao módulo. A sonda não encontrou os marcadores de erro pesquisados.

O TWRP conferiu os alvos, o slot e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`. Os hashes de leitura conferiram. O par anterior permanece no computador e a restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. A entrega de interrupções físicas, os cenários de saída do hipervisor e a suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active Build ID matches the signed Coding-BR candidate. The three memory modules and `gh_msgq` retained their identities. `gh_rm_drv` remains bound. The probe found no matching error markers.

TWRP verified the targets, slot, test pair and recovery pair. Only `vendor_boot_a` and `vbmeta_a` were written. Readback hashes matched. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Physical interrupt delivery, hypervisor exit scenarios and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/gh-arm-drv-device-result-20270102.json)
- [Revisão offline / Offline review](gh-arm-drv-offline-review.md) · [Par AVB / AVB pair](../validation/gh-arm-drv-boot-trial-20270102.json)
- [TWRP](../tools/gh_arm_drv_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_arm_drv_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-gh-arm-drv-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
