# Resultado da substituição do driver de sensores

## Português

O NX809J iniciou no slot A com o candidato reconstruído
`zte_sensor_sensitivity`. A versão de origem carregada foi
`8D2754D43224F18C8707F94`. O hash do arquivo no aparelho conferiu com o
candidato assinado. O módulo permaneceu ativo após a validação.

A comparação no aparelho encontrou 315 arquivos em `vendor_dlkm`, incluindo
305 módulos. **Somente `lib/modules/zte_sensor_sensitivity.ko` mudou.**
Os outros 304 módulos e os demais arquivos mantiveram o conteúdo original.
Nenhum arquivo foi acrescentado ou removido.

Os oito atributos sysfs passaram em leitura, escrita válida e rejeição de
valores inválidos. Os valores foram restaurados para 0/100/100/100 em ambos
os sensores. O Android entregou eventos dos dois sensores. Com ganho X
temporariamente em 150, o conversor AIDL observou X=150 e Y=100 em 420
chamadas. Os valores foram restaurados e a sonda de rastreamento foi removida.

O boot terminou com SELinux Enforcing e verity enforcing. O estado do
verified boot permanece orange. O `vbmeta` instalado usa uma chave local de
teste, diferente da chave do fabricante. A árvore de integridade de
`vendor_dlkm` foi recriada sem FEC. A configuração é experimental e continua
instalada. Os backups originais permanecem disponíveis no computador.

A rotação física controlada, a latência dos eventos e a equivalência completa
de longo prazo ainda precisam de validação. O rastreamento confirmou os
ganhos lidos pelo conversor, sem medir uma resposta física calibrada.

Para retornar ao estado original, entre no TWRP, restaure os backups de
`vendor_dlkm_a` e `vbmeta_a` e confira seus SHA-256 antes de reiniciar. O TWRP
foi acessado por USB e as imagens de teste foram verificadas após a gravação.
Mantenha os backups privados e fora do aparelho.

## English

The NX809J booted from slot A with the reconstructed
`zte_sensor_sensitivity` candidate. The loaded source version and module file
hash matched the candidate. The module remained active after validation.

The on-device comparison found 315 files, including 305 modules, in
`vendor_dlkm`. Only `lib/modules/zte_sensor_sensitivity.ko` changed. All other
file contents matched, with no additions or removals.

All eight sysfs attributes passed read, valid-write and invalid-value checks.
Both sensors delivered Android events. With temporary X gain 150, the AIDL
converter observed X=150 and Y=100 in 420 calls. Settings were restored and
the trace probe was removed.

SELinux and verity were enforcing. Verified boot remains orange. The installed
`vbmeta` uses a local test root key, and the new `vendor_dlkm` hashtree has
no FEC. This experimental configuration remains installed. Original backups
are retained on the computer. Controlled physical rotation, event latency
and long-term equivalence remain unverified.

To restore the original state, use TWRP to restore both original partition
backups and verify their SHA-256 hashes before rebooting.

[Resultado e hashes / Results and hashes](../validation/sensor-full-replacement-result.json)
