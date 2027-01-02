# gh_mem_notifier · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID ativo de `gh_mem_notifier` corresponde à candidata assinada Coding-BR. Os onze módulos anteriores mantiveram suas identidades. A sonda conferiu os vínculos com `gh_rm_drv` e os consumidores `gh_tlmm_vm_mem_access`, `mem_buf_dev` e `msm_drm`.

O TWRP conferiu o slot, os alvos e os pares de teste e recuperação. Somente `vendor_boot_a` e `vbmeta_a` foram gravadas, com hashes de leitura conferidos. A restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. Notificações diretas de memória, suspensão/retomada e todos os caminhos gráficos e de áudio seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active Build ID matches the signed Coding-BR candidate. The eleven earlier modules retained their identities. The probe checked the `gh_rm_drv` dependency and the `gh_tlmm_vm_mem_access`, `mem_buf_dev` and `msm_drm` consumers.

TWRP checked the slot, targets, test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written, with readback hashes verified. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct memory notifications, suspend/resume and all graphics and audio paths remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/gh-mem-notifier-device-result-20270102.json)
- [Revisão offline / Offline review](gh-mem-notifier-offline-review.md) · [Par AVB / AVB pair](../validation/gh-mem-notifier-boot-trial-20270102.json)
- [TWRP](../tools/gh_mem_notifier_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_mem_notifier_boot_trial.py)

Para restauração autorizada, transfira os backups verificados e o script ao TWRP, execute `--authorized-gh-mem-notifier-restore` e confira os hashes antes de reiniciar. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
