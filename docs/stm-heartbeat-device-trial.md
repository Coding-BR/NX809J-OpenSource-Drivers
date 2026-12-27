# stm_heartbeat · Ensaio físico

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O candidato `coding-br-stm-heartbeat-1` está ativo no NX809J com `stm_core` ativo. O hash do arquivo e o Build ID carregado coincidem com o candidato. O Android concluiu o boot com SELinux enforcing.

As fontes `heartbeat.0` a `heartbeat.3` estão registradas e sem vínculo. O intervalo informado é 10 ms. Nenhum vínculo foi ativado durante o ensaio. A temporização e a entrega real de mensagens ainda precisam de teste controlado.

### Gravação

O TWRP `3.7.1_16-ZTE-SM88XX` confirmou slot A, mapeamentos, tamanhos, acesso de escrita e alvos desmontados. O par anterior e as imagens de teste tiveram seus hashes verificados antes da gravação. Os hashes de leitura de `vendor_dlkm_a` e `vbmeta_a` coincidiram com as imagens de teste. O Android iniciou sem restauração.

O par anterior está em `.build/stm-heartbeat-trial-images/recovery/` no computador. [Resultado pós-boot](../validation/stm-heartbeat-device-result.json) · [Relatório das imagens](../validation/stm-heartbeat-trial-images.json) · [Reconstrução](stm-heartbeat-reconstruction.md).

### Consulta somente leitura

~~~sh
su -c 'cat /sys/module/stm_heartbeat/version'
~~~

No computador

~~~sh
python3 tools/probe_stm_heartbeat_trial.py --adb /caminho/para/adb --mode trial
~~~

## English

**Boot and identity passed.** The Coding-BR candidate and `stm_core` are live. The file hash and loaded Build ID match the candidate. Android completed boot with SELinux enforcing.

All four heartbeat sources are registered and unlinked. The reported interval is 10 ms. No source was linked during the trial. Physical timing and message delivery remain untested.

The authorized TWRP write verified the target mappings, sizes, writable and unmounted state, and hashes of both image pairs. Readback matched both test images. Android booted without rollback. The previous pair remains available on the computer for recovery.
