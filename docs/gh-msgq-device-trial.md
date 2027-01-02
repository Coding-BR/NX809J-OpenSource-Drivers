# gh_msgq · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID de `gh_msgq` corresponde à candidata assinada Coding-BR. Os três módulos de memória anteriores mantiveram suas identidades. A sonda confirmou os vínculos e não encontrou os marcadores de erro pesquisados.

O TWRP verificou o slot, os alvos e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`, com hashes de leitura conferidos. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. Transferências diretas da fila, todos os caminhos gráficos e de áudio e suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active `gh_msgq` Build ID matches the signed Coding-BR candidate. The three previous memory modules retained their identities. The probe confirmed bindings and found no matching error markers.

TWRP verified the slot, targets and test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written, with readback hashes verified. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct queue transfers, all graphics and audio paths, and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/gh-msgq-device-result-20270102.json)
- [Revisão offline / Offline review](gh-msgq-offline-review.md) · [Par AVB / AVB pair](../validation/gh-msgq-boot-trial-20270102.json)
- [TWRP](../tools/gh_msgq_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_msgq_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-gh-msgq-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
