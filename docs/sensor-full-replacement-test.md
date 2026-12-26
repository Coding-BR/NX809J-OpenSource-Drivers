# Teste do candidato completo de sensores

> **Resultado posterior** · A substituição foi autorizada e testada com sucesso
> no NX809J. Consulte o [resultado pós-boot](sensor-full-replacement-result.md).
> O restante deste documento registra a preparação anterior à gravação.

## Português

### Resultado atual

O fonte atual de `zte_sensor_sensitivity` foi compilado para ARM64 com a versão
do kernel do NX809J. Os 20 CRCs de importação foram comparados com o módulo
isolado que carregou no aparelho. Para isso, a compilação usou uma tabela
diagnóstica com os CRCs observados. A coincidência não garante ABI completa.

Uma cópia de teste do mesmo fonte recebeu nomes distintos de módulo, classe
e dispositivos. Essa cópia assinada carregou no kernel em paralelo ao
original. Os oito atributos passaram em leitura, escrita válida, rejeição de
valor acima do limite e restauração. O módulo temporário foi removido.
O original e a variante Magisk existente permaneceram carregados.

**A substituição integral ainda não foi executada.** O módulo original usa
o nome de classe que o candidato completo precisa criar. A limpeza observada
no binário original remove atributos e libera memória, sem destruir a classe
e os dispositivos. Descarregá-lo ao vivo para carregar o substituto pode
deixar recursos pendentes.

### Imagens de teste offline

Foi preparada uma cópia do sistema de arquivos de `vendor_dlkm` com apenas
`lib/modules/zte_sensor_sensitivity.ko` alterado. A extração de conferência
confirmou conteúdo e permissões dos demais arquivos. A imagem recebeu uma
árvore de integridade nova, sem FEC. O `vbmeta` de teste preserva os outros
23 descritores e usa o novo descritor de `vendor_dlkm`. Sua assinatura foi
verificada offline. Os flags permanecem zero.

A chave raiz do `vbmeta` de teste é local e difere da chave do fabricante.
O aparelho está desbloqueado, mas a aceitação dessa chave pelo bootloader
continua desconhecida. As imagens não foram gravadas no aparelho. Os arquivos
de firmware e as chaves privadas permanecem fora do GitHub.

### Recuperação e autorização

A troca persistente exige testar `vendor_dlkm_a` e `vbmeta_a` modificados,
reiniciar e verificar o boot. Os backups originais dessas partições foram
conferidos por SHA-256 contra as partições ativas. O TWRP já foi acessado
anteriormente, mas a restauração por escrita não foi ensaiada neste teste.
O bootloader pode rejeitar a nova chave e o Android pode não iniciar.

Antes de qualquer gravação, é necessária autorização explícita para alterar
essas duas partições. O plano de recuperação é entrar no TWRP ou no modo
compatível de gravação, restaurar os dois backups originais e conferir os
hashes antes de reiniciar. É preciso confirmar a disponibilidade do modo de
restauração antes de escrever. Nenhuma desativação de AVB foi feita.

[Resumo e hashes](../validation/sensor-full-replacement-preflight.json)

## English

The current full source compiled for ARM64. Its 20 import CRCs match the
already-loaded probe after using an observed-CRC diagnostic symbol table.
This does not establish complete ABI compatibility.

A temporary build from the same source with distinct module, class and device
names loaded, passed eight sysfs attribute tests and unloaded successfully.
The original stayed active. Full replacement has not been tested. Unloading
the original live risks leaving its class and devices behind.

An offline vendor_dlkm filesystem and a test vbmeta were prepared. The
filesystem changes only the candidate module. The new hashtree and test
vbmeta signature were verified offline. FEC is absent in the test hashtree.
The test vbmeta uses a new local root key, whose acceptance by the bootloader
is unknown. No partition was written.

The proposed persistent test changes `vendor_dlkm_a` and `vbmeta_a` and
requires a reboot. Original backups match the active partition hashes. TWRP
was previously reached, but write restoration has not been tested here.
Explicit authorization and a confirmed recovery route are needed before
writing. Restore both originals and verify their hashes if boot fails.

[Summary and hashes](../validation/sensor-full-replacement-preflight.json)
