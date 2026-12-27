# stm_ftrace · Ensaio físico

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O candidato `coding-br-stm-ftrace-1` está ativo no NX809J, com `stm_core` ativo. O Build ID carregado e o hash do arquivo conferem.

A fonte `ftrace` está registrada em `/sys/class/stm_source/`. A leitura de `stm_source_link` retornou `<none>`. Nenhum vínculo ou rastreamento foi ativado durante o ensaio. A entrega real de eventos STM permanece sem teste.

O [resultado pós-boot](../validation/stm-ftrace-device-result.json) registra os hashes, a versão, a srcversion e o estado. Não foram encontrados erros nos marcadores consultados.

### Gravação e recuperação

Com autorização, o aparelho entrou no TWRP `3.7.1_16-ZTE-SM88XX`. Slot, mapeamentos, tamanhos, permissões, alvos desmontados e hashes foram conferidos. As partições `vendor_dlkm_a` e `vbmeta_a` foram gravadas e seus hashes verificados. O Android iniciou sem necessidade de restauração.

O par anterior está em `.build/stm-ftrace-trial-images/recovery/` no computador. O par de teste está em `.build/stm-ftrace-trial-images/test/`. O [relatório de imagens](../validation/stm-ftrace-trial-images.json) registra as verificações. A [reconstrução](stm-ftrace-reconstruction.md) descreve os testes locais.

### Consulta somente leitura

~~~sh
python3 tools/probe_stm_ftrace_trial.py --adb /caminho/para/adb --mode trial
~~~

No Termux com root

~~~sh
su -c 'cat /sys/module/stm_ftrace/version'
~~~

## English

**Boot and identity passed.** The `coding-br-stm-ftrace-1` candidate is live on the NX809J with `stm_core` live. The loaded Build ID and file hash match.

The `ftrace` STM source is registered. Its link reads `<none>`. No tracing or link was activated during the trial. Actual STM event delivery remains untested.

The authorized TWRP trial wrote `vendor_dlkm_a` and `vbmeta_a` after checking mappings, sizes, mount state and hashes. Both written hashes matched. Android booted with SELinux enforcing. No rollback was needed. The [post-boot report](../validation/stm-ftrace-device-result.json) records the evidence.
