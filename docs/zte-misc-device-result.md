# zte_misc no NX809J / zte_misc on NX809J

## Português

**Ensaio físico concluído. Os dois módulos Coding-BR estão carregados no aparelho.** O Android concluiu o boot no slot A com SELinux em modo enforcing.

O TWRP foi confirmado antes da gravação. Os destinos estavam desmontados e os hashes e tamanhos correspondiam ao par de recuperação. Após gravar `vendor_dlkm_a` e `vbmeta_a`, a leitura de volta confirmou os hashes de teste. O aparelho reiniciou normalmente. A primeira tentativa de comando foi rejeitada pelo TWRP antes da escrita, e os hashes originais foram conferidos antes da repetição.

O [relatório](../validation/zte-misc-device-result.json) contém duas amostras pós-boot. Os módulos `zte_misc` e `zte_charger_policy` estavam em estado `live`, com versão `coding-br-protected-1`. Os identificadores de origem coincidiram com os módulos locais assinados. O serviço de política estava associado ao dispositivo de plataforma.

Seis leituras de callbacks retornaram valores numéricos. A bateria informou carregamento e saúde boa nas duas amostras. Nenhum marcador de erro de kernel pesquisado apareceu no log disponível. Os hashes das partições e dos módulos corresponderam aos arquivos preparados.

Para consultar a versão no Termux com root

~~~sh
su -c 'cat /sys/module/zte_misc/version'
su -c 'cat /sys/module/zte_charger_policy/version'
~~~

A identificação esperada é `coding-br-protected-1`. As assinaturas CMS locais usam o [certificado Coding-BR](../certificates/coding-br-zte-misc-protected.pem). A confiança desse certificado pelo kernel não foi demonstrada.

### Limites

O teste confirmou carregamento, associação do serviço e leituras de callbacks. Não alteramos limites de carga ou controles físicos para testar transições. O comportamento prolongado de carga e a proteção integral dos consumidores legados continuam pendentes. O par anterior foi preservado no computador para recuperação.

## English

**The physical trial completed. Both Coding-BR modules are loaded on the device.** Android completed boot on slot A with SELinux enforcing. TWRP mapping, sizes and recovery hashes were checked before writing. Readback matched the test images. The initial write command was rejected before any write, and original hashes were rechecked before retrying.

Two post-boot samples confirmed live modules, matching source versions and file hashes, platform binding and six numeric callback reads. Battery status was charging with good health. The available kernel log contained no matching error markers.

Local CMS signatures were verified using the public Coding-BR certificate. Kernel trust in that certificate is unproven. Charging transitions and long-term behavior were not tested. Legacy callback lifetime protection remains incomplete. Recovery images remain on the computer.
