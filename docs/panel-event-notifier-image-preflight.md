# panel_event_notifier · Pré-verificação / Image preflight

[Português](#português) · [English](#english)

> [Ensaio posterior / Subsequent trial](panel-event-notifier-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

**Imagem verificada localmente. O original permanece ativo.** A auditoria confirmou 5/5 funções, 4/4 CRCs de importação e 3/3 exportações. Doze cenários emulados passaram. A assinatura PKCS#7 Coding-BR foi verificada. O prefixo de release de vermagic difere do original.

O aparelho estava no slot A, com boot concluído e SELinux enforcing. Os cinco dependentes estavam presentes, assim como o hash e Build ID originais. Não havia atualização em andamento.

O par de teste está em `.build/panel-event-notifier-prepared/test/` e o anterior em `.build/panel-event-notifier-prepared/recovery/`. O par anterior coincidiu com as partições ativas. Somente o módulo selecionado mudou. Os 319 caminhos preservaram metadados. AVB e os outros 23 descritores foram verificados.

A aceitação pelo kernel e a entrega real de eventos permanecem sem teste. Uma falha pode afetar tela, toque, carregamento ou biometria e impedir o boot. A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Conferir slot, mapeamentos, montagem, tamanhos e hashes antes de gravar. Preservar o par de recuperação.

## English

**Local image verified. The original remains live.** The audit matched 5/5 functions, 4/4 import CRCs and 3/3 exports. Twelve emulated cases passed. The Coding-BR PKCS#7 signature was verified. The vermagic release prefix differs from stock.

The device was on slot A with boot complete and SELinux enforcing. All five holders were present, and the stock hash and Build ID matched. No update was in progress.

The test and previous pairs are in the directories above. The previous pair matched the active partitions. Only the selected module changed. All 319 paths retained metadata. AVB and the other 23 descriptors were verified.

Kernel acceptance and real event delivery remain untested. Failure could affect display, touch, charging or biometrics and prevent boot. Writing `vendor_dlkm_a` and `vbmeta_a` through TWRP and rebooting require specific authorization. Check slot, mappings, mounts, sizes and hashes before writing. Preserve the recovery pair.

[Evidence](../validation/panel-event-notifier-image-preflight.json) · [Audit](../validation/panel-event-notifier-candidate.json) · [Sources](../references/nx809j-panel-event-notifier/SOURCE.md) · [Preparer](../tools/prepare_panel_event_notifier_image.py) · [Read-only probe](../tools/probe_panel_event_notifier_trial.py)
