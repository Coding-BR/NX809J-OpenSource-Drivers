# mem-prot · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID de `mem_prot` corresponde à candidata assinada Coding-BR. Os nove módulos anteriores mantiveram suas identidades. A sonda confirmou os vínculos com `qcom_scm` e `gh_rm_heap_manager` e não encontrou os marcadores de erro pesquisados.

O TWRP conferiu o slot, os alvos e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`, com hashes de leitura conferidos. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. Transições diretas de proteção de memória e suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active `mem_prot` Build ID matches the signed Coding-BR candidate. The nine previous modules retained their identities. The probe confirmed bindings to `qcom_scm` and `gh_rm_heap_manager` and found no matching error markers.

TWRP verified the targets, slot and test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written, with readback hashes verified. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct memory protection transitions and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/mem-prot-device-result-20270102.json)
- [Revisão offline / Offline review](mem-prot-offline-review.md) · [Par AVB / AVB pair](../validation/mem-prot-boot-trial-20270102.json)
- [TWRP](../tools/mem_prot_boot_trial.sh) · [Sonda / Probe](../tools/probe_mem_prot_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-mem-prot-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
