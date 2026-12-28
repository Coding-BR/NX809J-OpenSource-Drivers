# q6_pdr_dlkm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](q6-pdr-dlkm-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

[Português](#português) · [English](#english)

## Português

**Estado na pré-verificação. Imagem verificada localmente.** O módulo registra e remove a consulta ao domínio de proteção de áudio do ADSP. As duas funções exportadas usam a infraestrutura PDR.

A auditoria confirmou 4/4 funções, 5/5 entradas de versão e 2/2 exportações. Os testes simulados de IDs válidos e inválidos passaram. A assinatura PKCS#7 Coding-BR foi verificada localmente. O prefixo de release de `vermagic` difere do original.

O NX809J estava no slot A, com boot concluído, SELinux enforcing e atualização sem atividade. O original estava live com `q6_notifier_dlkm` como dependente. O hash e o Build ID coincidiram com o original.

O par de ensaio está em `.build/q6-pdr-dlkm-prepared/test/` e o par anterior em `.build/q6-pdr-dlkm-prepared/recovery/`. O par anterior coincidiu com as partições ativas. Somente `q6_pdr_dlkm.ko` mudou. Os 319 caminhos preservaram seus metadados. AVB e os outros 23 descritores foram verificados. A imagem usa LZ4HC com limite de cluster de 16 KiB.

A aceitação pelo kernel, o vínculo com o consumidor e a recuperação do domínio de áudio permanecem sem teste. Uma falha pode afetar o boot ou o áudio. A confiança do kernel na chave local segue pendente.

A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Antes da gravação, conferir slot, atualização, mapeamentos, tamanhos, montagem e hashes. Manter o par anterior disponível. Após o boot, a sonda confere identidade e dependente sem reiniciar o DSP.

## English

**Preflight state. Local image verification passed.** The module registers and removes the ADSP audio protection-domain lookup. Its two exported functions use the PDR infrastructure.

The audit matched 4/4 functions, 5/5 version entries and 2/2 exports. Valid and invalid ID simulations passed. The local Coding-BR PKCS#7 signature was verified. The vermagic release prefix differs from stock.

The NX809J was on slot A with boot complete, SELinux enforcing and no update in progress. The original was live with `q6_notifier_dlkm` as a holder. Its hash and Build ID matched stock.

The test and previous pairs are in the directories above. The previous pair matched the active partitions. Only `q6_pdr_dlkm.ko` changed. All 319 paths retained metadata. AVB and the other 23 descriptors were verified. The image uses LZ4HC with a 16 KiB cluster limit.

Kernel acceptance, consumer binding and audio-domain recovery remain untested. A failure could affect boot or audio. Kernel trust in the local key remains unproven.

Writing `vendor_dlkm_a` and `vbmeta_a` through TWRP and rebooting require specific authorization. Before writing, check slot, update state, mappings, sizes, mounts and hashes. Keep the previous pair available. After boot, the probe checks identity and the holder without restarting the DSP.

[Hashes e evidências / Hashes and evidence](../validation/q6-pdr-dlkm-image-preflight.json) · [Auditoria / Audit](../validation/q6-pdr-dlkm-candidate.json) · [Fontes / Sources](../references/coding-br-q6-pdr/SOURCE.md) · [Preparador / Preparer](../tools/prepare_q6_pdr_dlkm_image.py) · [Sonda / Probe](../tools/probe_q6_pdr_dlkm_trial.py)
