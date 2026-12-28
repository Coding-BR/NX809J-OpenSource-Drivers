# smartpa_stat_dlkm · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](smartpa-stat-dlkm-device-trial.md) confirmou boot, identidade e status. / Boot, identity and status passed.

[Português](#português) · [English](#english)

## Português

**Estado na pré-verificação. Imagem verificada localmente.** O módulo mantém contadores SmartPA, exporta duas funções e cria `/proc/driver/smarttest`. A leitura informa se os contadores são positivos e iguais.

A auditoria confirmou 6/6 funções, 9/9 entradas de versão, 2/2 exportações e seções e relocações selecionadas coincidentes. Quatro cenários simulados passaram. A assinatura PKCS#7 Coding-BR foi verificada localmente. O prefixo de release de `vermagic` difere do original.

O NX809J estava no slot A, com boot concluído, SELinux enforcing e atualização sem atividade. O original estava live com `aw882xx_dlkm` como dependente. O hash e o Build ID coincidiram com o original. A leitura de smarttest retornou `1`.

O par de ensaio está em `.build/smartpa-stat-dlkm-prepared/test/` e o par anterior em `.build/smartpa-stat-dlkm-prepared/recovery/`. O par anterior coincidiu com as partições ativas. Somente `smartpa_stat_dlkm.ko` mudou. Os 319 caminhos preservaram seus metadados. AVB e os outros 23 descritores foram verificados. A imagem usa LZ4HC com limite de cluster de 16 KiB.

A aceitação pelo kernel, a ligação com o consumidor e a saída de áudio física permanecem sem teste. Uma falha pode afetar o boot ou o áudio. A confiança do kernel na chave local segue pendente.

A gravação de `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e a reinicialização exigem autorização específica. Antes da gravação, conferir slot, atualização, mapeamentos, tamanhos, montagem e hashes. Manter o par anterior disponível. Após o boot, a sonda confere identidade, dependente e smarttest sem reproduzir áudio.

## English

**Preflight state. Local image verification passed.** The module maintains SmartPA counters, exports two functions and creates `/proc/driver/smarttest`. Reading it reports whether the counters are positive and equal.

The audit matched 6/6 functions, 9/9 version entries, 2/2 exports and selected sections and relocations. Four simulated scenarios passed. The Coding-BR PKCS#7 signature was verified locally. The vermagic release prefix differs from the original.

The NX809J was on slot A with boot complete, SELinux enforcing and no update in progress. The original was live with `aw882xx_dlkm` as a holder. Its hash and Build ID matched the original. Reading smarttest returned `1`.

The test pair is in `.build/smartpa-stat-dlkm-prepared/test/` and the previous pair is in `.build/smartpa-stat-dlkm-prepared/recovery/`. The previous pair matched the active partitions. Only `smartpa_stat_dlkm.ko` changed. All 319 paths retained metadata. AVB and the other 23 descriptors were verified. The image uses LZ4HC with a 16 KiB cluster limit.

Kernel acceptance, consumer binding and physical audio output remain untested. A failure could affect boot or audio. Kernel trust in the local key remains unproven.

Writing `vendor_dlkm_a` and `vbmeta_a` through TWRP and rebooting require specific authorization. Before writing, check the slot, update state, mappings, sizes, mounts and hashes. Keep the previous pair available. After boot, the probe checks identity, the holder and smarttest without playing audio.

[Hashes e evidências / Hashes and evidence](../validation/smartpa-stat-dlkm-image-preflight.json) · [Auditoria / Audit](../validation/smartpa-stat-dlkm-candidate.json) · [Fontes / Sources](../references/coding-br-smartpa-stat/SOURCE.md) · [Preparador / Preparer](../tools/prepare_smartpa_stat_dlkm_image.py) · [Sonda / Probe](../tools/probe_smartpa_stat_dlkm_trial.py)
