# gh_vcpu_mgr · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID ativo de `gh_vcpu_mgr` corresponde à candidata assinada Coding-BR. Os 12 módulos anteriores mantiveram suas identidades. A sonda conferiu o vínculo com `gh_rm_drv` e o consumidor `gh_panic_notifier`.

O TWRP conferiu o slot, os alvos e os pares de teste e recuperação. Somente `vendor_boot_a` e `vbmeta_a` foram gravadas, com hashes de leitura conferidos. A restauração não foi necessária.

O usuário confirmou tela normal e áudio curto. Operações diretas de vCPU, suspensão/retomada e todos os caminhos gráficos e de áudio seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active Build ID matches the signed Coding-BR candidate. The 12 earlier modules retained their identities. The probe checked the `gh_rm_drv` dependency and the `gh_panic_notifier` consumer.

TWRP checked the slot, targets, test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written, with readback hashes verified. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct vCPU operations, suspend/resume and all graphics and audio paths remain untested.

## Evidências / Evidence

- [Registro de gravação / Write log](../validation/gh-vcpu-mgr-twrp-write-20270102.txt)
- [Resultado / Device result](../validation/gh-vcpu-mgr-device-result-20270102.json)
- [Revisão offline / Offline review](gh-vcpu-mgr-offline-review.md) · [Par AVB / AVB pair](../validation/gh-vcpu-mgr-boot-trial-20270102.json)
- [TWRP](../tools/gh_vcpu_mgr_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_vcpu_mgr_boot_trial.py)

Para restauração autorizada, transfira os backups verificados e o script ao TWRP, execute `--authorized-gh-vcpu-mgr-restore` e confira os hashes antes de reiniciar. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
