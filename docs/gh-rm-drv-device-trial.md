# gh_rm_drv · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID de `gh_rm_drv` corresponde à candidata assinada Coding-BR. Os seis módulos anteriores mantiveram suas identidades. A sonda confirmou os vínculos dos três provedores e dos consumidores esperados. Não encontrou os marcadores de erro pesquisados.

O TWRP conferiu o slot, os alvos e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`, com hashes de leitura conferidos. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. Operações diretas do gerenciador, todos os caminhos gráficos e de áudio e suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active `gh_rm_drv` Build ID matches the signed Coding-BR candidate. The six previous modules retained their identities. The probe confirmed the three providers and expected consumers remained bound. It found no matching error markers.

TWRP verified the slot, targets and test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written. Readback hashes matched. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct resource-manager operations, all graphics and audio paths, and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/gh-rm-drv-device-result-20270102.json)
- [Revisão offline / Offline review](gh-rm-drv-offline-review.md) · [Par AVB / AVB pair](../validation/gh-rm-drv-boot-trial-20270102.json)
- [TWRP](../tools/gh_rm_drv_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_rm_drv_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-gh-rm-drv-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
