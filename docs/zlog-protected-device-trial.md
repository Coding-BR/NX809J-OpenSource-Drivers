# Ensaio ZLOG protegido / Protected ZLOG trial

## Resultado / Result

O NX809J iniciou com o provedor `zlog_common` assinado Coding-BR. A versão em sysfs, os hashes da imagem e os consumidores vinculados foram conferidos. O primeiro `zlog_test` não apareceu em `/proc/modules`. O par anterior foi restaurado no TWRP e o Android iniciou. / The provider booted and its identity and holders were checked. The first consumer did not load. The previous pair was restored and Android booted.

A comparação mostrou CRC `0x6af9a6f7` nas importações de `zte_misc_register_owned` e `zte_misc_unregister_owned`, enquanto o provedor instalado exporta `0xd686c194`. Essa incompatibilidade é uma causa provável. O registro capturado não mostrou uma mensagem explícita do carregador. / The CRC mismatch is a probable cause. The captured log did not contain an explicit loader error.

A nova compilação usa os CRCs exportados pelo provedor instalado. As duas compilações independentes coincidiram. Os 11 prefixos KCFI compartilhados e as seções de código do consumidor coincidem com a tentativa anterior. A imagem corrigida passou na verificação local de assinatura, EROFS e AVB. Após autorização, o Android iniciou com os dois módulos Coding-BR vinculados. O teste foi ativado por três segundos e desativado. Os cinco clientes apareceram na varredura do processador e foram retirados. Nenhum erro correspondente apareceu no trecho de kernel capturado. / The corrected image passed local checks. Both modules loaded on the phone. The three-second test enabled and disabled successfully, and all five clients were processed and removed.

## Recuperação / Recovery

O TWRP não conseguiu montar `/data` criptografado. As cópias foram enviadas a uma pasta temporária do TWRP e verificadas contra os arquivos locais antes de cada escrita. A pasta temporária desaparece ao reiniciar. A recuperação posterior depende de acesso USB ao TWRP e das cópias locais verificadas. / TWRP could not mount encrypted `/data`. Verified temporary files were pushed from the host. They do not survive reboot. Subsequent recovery requires TWRP USB access and the verified host copies.

[Pré-verificação e hashes](../validation/zlog-protected-review/image-preflight.json) · [Código e limites](zlog-test-protected-review.md)

## Evidências e limites / Evidence and limits

[Resultado estruturado](../validation/zlog-protected-review/device-result.json) · [Trecho do kernel](../validation/zlog-protected-review/functional-kernel.log)

A fila compartilhada de exceções não foi lida para preservar registros de outros consumidores. A entrega ao espaço de usuário e a descarga física do módulo não foram comprovadas. Os testes isolados cobrem retirada concorrente, falhas de alocação e ciclos de descarga. As variantes alteram o ciclo de vida e a equivalência integral com o original permanece sem comprovação. / Shared exception-queue consumption and physical module unloading were not verified. Isolated tests cover concurrent removal, allocation failures and unload cycles. Full equivalence remains unproven.

A compilação final foi comparada com os módulos instalados. As seções de execução e os 13 prefixos KCFI compartilhados do provedor e 11 do consumidor coincidiram. A alteração posterior à assinatura foi apenas um comentário. / Final rebuilt runtime sections and shared KCFI prefixes matched the deployed modules; only a comment changed after signing.
