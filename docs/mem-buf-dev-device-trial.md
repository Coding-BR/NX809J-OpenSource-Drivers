# mem_buf_dev · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID ativo corresponde à candidata assinada Coding-BR. `mem_buf` e `mem_buf_msgq` conservaram suas identidades verificadas. Os quatro provedores mantiveram seus Build IDs originais e listaram `mem_buf_dev` como dependente. Os vínculos de `mem_buf` e `mem_buf_msgq` ao novo módulo foram confirmados. A sonda não encontrou os marcadores de erro pesquisados.

O TWRP conferiu os alvos, o slot e os pares de teste e recuperação. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`. A leitura confirmou os hashes. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou tela normal e reprodução de áudio curto. Transferências diretas de memória, todas as rotas gráficas e de áudio e suspensão/retomada seguem sem teste específico.

## English

Android booted with SELinux Enforcing. The active Build ID matches the signed Coding-BR candidate. The prior `mem_buf` and `mem_buf_msgq` identities were preserved. Four stock providers listed `mem_buf_dev` as a holder. The probe confirmed the downstream bindings and found no matching kernel error markers.

TWRP verified the targets, slot, test pair and recovery pair. Only `vendor_boot_a` and `vbmeta_a` were written. Readback hashes matched. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct memory transfers, all graphics and audio paths, and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado / Device result](../validation/mem-buf-dev-device-result-20270102.json)
- [Revisão offline / Offline review](mem-buf-dev-offline-review.md) · [Par AVB / AVB pair](../validation/mem-buf-dev-boot-trial-20270102.json)
- [TWRP](../tools/mem_buf_dev_boot_trial.sh) · [Sonda / Probe](../tools/probe_mem_buf_dev_boot_trial.py)

Para restauração autorizada, transfira novamente os backups verificados e o script ao TWRP, execute `--authorized-mem-buf-dev-restore` e confira os hashes antes de reiniciar. A memória temporária pode ser perdida no reinício. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
