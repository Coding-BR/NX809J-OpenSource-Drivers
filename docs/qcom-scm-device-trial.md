# qcom-scm · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID de `qcom_scm` corresponde à candidata assinada Coding-BR. Os oito módulos anteriores mantiveram suas identidades. Os 41 vínculos observados antes do teste permaneceram presentes. A sonda não encontrou os marcadores de erro pesquisados.

O TWRP conferiu o slot, os alvos e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`, com hashes de leitura conferidos. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou tela normal, áudio curto e prévia da câmera. Câmera e vídeo protegidos, todas as operações do mundo seguro e suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active `qcom_scm` Build ID matches the signed Coding-BR candidate. The eight previous modules retained their identities. All 41 holders observed before the trial remained present. The probe found no matching error markers.

TWRP verified the targets, slot and test and recovery pairs. Only `vendor_boot_a` and `vbmeta_a` were written, with readback hashes verified. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display, short audio playback and camera preview. Protected camera and video, all secure-world operations, and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/qcom-scm-device-result-20270102.json)
- [Revisão offline / Offline review](qcom-scm-offline-review.md) · [Par AVB / AVB pair](../validation/qcom-scm-boot-trial-20270102.json)
- [TWRP](../tools/qcom_scm_boot_trial.sh) · [Sonda / Probe](../tools/probe_qcom_scm_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-qcom-scm-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
