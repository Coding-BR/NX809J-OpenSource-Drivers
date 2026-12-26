# Resultado da substituição do driver de sensores

> A assinatura foi atualizada posteriormente para Coding-BR.
> Consulte o [guia e a validação atual](coding-br-signature-and-safe-install.md).

## Português

### Verificação após remoção do Magisk

A variante isolada `nx809j_sensor_probe` foi removida do Magisk e descarregada.
Após reiniciar, ela permaneceu ausente. O módulo completo
`zte_sensor_sensitivity` continuou ativo com a versão de origem e o SHA-256
esperados. O módulo IMEM do Magisk foi preservado.

A assinatura do arquivo ativo foi verificada criptograficamente com o
[certificado público do projeto](../validation/certificates/nx809j-sensor-candidate.pem).
O certificado é autoassinado e tem a impressão SHA-256
`3aa590721fe8a7ad926c956d9747eaa23ea4ef37138722ca3978af8a04ff4f67`.
A assinatura não estabelece confiança pelo fabricante. O Lab recebeu eventos
de ambos os sensores após a remoção. O modo Probe do jogo depende da variante
isolada removida e ficará indisponível até ser adaptado.

[Verificação após reiniciar](../validation/sensor-after-magisk-removal.json)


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

After the isolated Magisk probe was removed and the phone rebooted, the full
driver remained live with the expected source version and file hash. The IMEM
Magisk module was preserved. The active file signature was verified with the
[public project certificate](../validation/certificates/nx809j-sensor-candidate.pem).
It is a self-signed project certificate, without OEM trust. Both sensors
delivered events after removal. The game’s Probe mode requires the removed
isolated module and is unavailable until adapted.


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
