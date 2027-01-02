# mem_buf_msgq · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing. O Build ID ativo corresponde à candidata assinada Coding-BR. O `mem_buf` previamente validado permaneceu ativo. `mem_buf_dev` e `gh_msgq` mantiveram suas identidades originais e listaram `mem_buf_msgq` como dependente. O módulo também foi listado entre os dependentes de `mem_buf`. A sonda não encontrou os marcadores de erro pesquisados.

O TWRP conferiu as imagens de teste e recuperação, os alvos e o slot. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`. A leitura confirmou os hashes. O par anterior permanece no computador. A restauração não foi necessária.

O usuário confirmou a tela e a reprodução de áudio curto. A troca direta de mensagens e a suspensão/retomada continuam sem teste específico.

## English

Android booted with SELinux Enforcing. The live Build ID matches the signed Coding-BR candidate. The previously validated `mem_buf` remained active. The stock providers `mem_buf_dev` and `gh_msgq` both list the new module as a holder. `mem_buf` also holds the new module. The probe found no matching kernel error markers.

TWRP verified the test and recovery images, targets and slot. Only `vendor_boot_a` and `vbmeta_a` were written. Readback hashes matched. The previous pair remains on the computer. Rollback was unnecessary.

The user confirmed the display and short audio playback. Direct message exchange and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado no aparelho / Device result](../validation/mem-buf-msgq-device-result-20270102.json)
- [Revisão offline / Offline review](mem-buf-msgq-offline-review.md) · [Par AVB / AVB pair](../validation/mem-buf-msgq-boot-trial-20270102.json)
- [Script TWRP](../tools/mem_buf_msgq_boot_trial.sh) · [Sonda / Probe](../tools/probe_mem_buf_msgq_boot_trial.py)

A memória temporária do TWRP pode ser perdida ao reiniciar. A restauração autorizada exige transferir novamente os backups verificados e o script, executar `--authorized-mem-buf-msgq-restore` e conferir os hashes antes de reiniciar. / Re-transfer verified backups and the script for an authorized restore, then check hashes before rebooting.
