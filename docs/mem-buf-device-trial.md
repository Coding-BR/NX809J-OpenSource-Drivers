# mem_buf · ensaio no NX809J / device trial

## Português

O Android iniciou com SELinux Enforcing após o ensaio autorizado de 02/01/2027. O Build ID ativo `7cffbb689793bcbe77c60c509a7dd1594c3f27c6` corresponde à candidata assinada Coding-BR. `mem_buf_dev` e `mem_buf_msgq` conservaram os Build IDs originais e ambos listaram `mem_buf` como dependente. A sonda não encontrou os marcadores de erro pesquisados no log do kernel.

No TWRP, foram conferidos o slot, as partições, os tamanhos, os hashes das imagens de teste e recuperação e a ausência de montagem dos alvos. Foram gravadas somente `vendor_boot_a` e `vbmeta_a`. A leitura após a gravação confirmou os hashes. A pasta do armazenamento interno não estava acessível no TWRP, então as cópias foram transferidas para a memória temporária da recuperação. Os backups externos permanecem no computador. A restauração não foi necessária.

O usuário confirmou a tela normal e a reprodução de um som curto. Transferências diretas de memória compartilhada, todas as rotas de áudio e gráficos e suspensão/retomada continuam sem teste específico.

## English

Android booted with SELinux Enforcing after the authorized trial. The active Build ID matches the signed Coding-BR candidate. The two providers retained their stock Build IDs and both list `mem_buf` as a holder. The probe found no matching kernel error markers.

TWRP verified the targets and both pairs before writing only `vendor_boot_a` and `vbmeta_a`. Readback hashes matched. Since internal storage was unavailable in TWRP, the images were transferred to recovery RAM. External backups remain on the computer. Rollback was unnecessary.

The user confirmed normal display and short audio playback. Direct shared-memory transfers, all graphics and audio paths, and suspend/resume remain untested.

## Evidências / Evidence

- [Resultado no aparelho / Device result](../validation/mem-buf-device-result-20270102.json)
- [Par AVB / AVB pair](../validation/mem-buf-boot-trial-20270102.json) · [Candidata assinada / Signed candidate](../validation/mem-buf-signed-trial-20270102.json)
- [Comparação offline / Offline comparison](mem-buf-offline-review.md) · [Certificado público / Public certificate](../certificates/coding-br-mem-buf-trial.pem)
- [Script TWRP](../tools/mem_buf_boot_trial.sh) · [Sonda somente de leitura / Read-only probe](../tools/probe_mem_buf_boot_trial.py)

A memória temporária do TWRP pode ser perdida ao reiniciar. Para restaurar mediante autorização, transfira novamente os backups verificados para a mesma pasta do script no TWRP e use `--authorized-mem-buf-restore`. Confira os hashes antes de reiniciar. / Recovery RAM may be lost on reboot. Re-transfer verified backups and the script to TWRP for an authorized restore, then verify hashes before rebooting.
