# ledtrig-pattern · Ensaio físico / Physical trial

[Português](#português) · [English](#english)

## Português

**Boot, identidade e registro aprovados.** O `ledtrig-pattern` Coding-BR está ativo no NX809J. O Android iniciou com SELinux enforcing e o módulo informa `coding-br-ledtrig-pattern-1`. O hash do arquivo e o Build ID carregado coincidem com o candidato.

O gatilho `pattern` aparece nas listas de gatilhos de onze entradas de LED. A leitura comprova o registro e a disponibilidade do gatilho. A execução física de padrões de brilho permanece sem teste. O ensaio não acionou LEDs.

### Gravação e recuperação

O TWRP 3.7.1_16-ZTE-SM88XX confirmou o slot A, os caminhos dos blocos, os tamanhos, a ausência de montagem dos alvos e os hashes do par anterior. Os arquivos de teste e recuperação foram transferidos para `/tmp` e verificados antes da gravação. Foram gravados apenas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes das duas imagens. O boot terminou sem restauração.

O par anterior permanece no computador em `.build/ledtrig-pattern-trial-images/recovery/`. O [script de gravação](../tools/write_ledtrig_pattern_trial.sh) verifica as pré-condições e tenta restaurar o par anterior se ocorrer falha durante a escrita. O script exige os arquivos em `/tmp/nx809j-ledtrig-pattern-trial-3b7569c/`, não reinicia o aparelho e deve ser usado apenas com autorização específica e recuperação disponível. Uma interrupção de energia pode exigir recuperação manual.

`su -c 'cat /sys/module/ledtrig_pattern/version'` mostra a versão no Termux com root.

[Resultado pós-boot](../validation/ledtrig-pattern-device-result.json) · [Imagens e hashes](../validation/ledtrig-pattern-trial-images.json) · [Reconstrução e limites](ledtrig-pattern-reconstruction.md)

## English

**Boot, identity and registration passed.** The Coding-BR module is live with version `coding-br-ledtrig-pattern-1`. Android completed boot with SELinux enforcing. The file hash and loaded Build ID match the candidate.

The `pattern` trigger appears in eleven LED trigger lists. Physical brightness patterns remain untested. The trial did not activate LEDs.

TWRP checked the slot, block mappings, sizes, mount state and previous image hashes. Only `vendor_dlkm_a` and `vbmeta_a` were written. Readback matched both test images. No rollback was needed. The previous pair is retained locally for recovery. [Post-boot evidence](../validation/ledtrig-pattern-device-result.json).
