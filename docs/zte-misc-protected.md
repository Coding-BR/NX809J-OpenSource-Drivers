# zte_misc protegido / Protected zte_misc

## Português

A [variante nativa](../variants/protected/) implementa um registro de callbacks com publicação consistente e remoção sincronizada. O código de referência em `drivers/` permanece preservado. O `zte_charger_policy` protegido usa a nova interface e desfaz registros parciais quando a inicialização falha.

O registro serializa escritores com mutex. Cada entrada publicada contém uma cópia dos callbacks, o argumento e o proprietário. Leitores mantêm uma seção SRCU durante a chamada. Para módulos, a chamada tenta obter uma referência com `try_module_get` e a libera com `module_put`. O consumidor remove suas entradas antes de liberar o contexto. A remoção retira a entrada e espera os leitores anteriores terminarem.

O contrato exige que o proprietário permaneça válido até a conclusão do cancelamento. As operações de registro e cancelamento podem dormir. Um callback não pode cancelar uma entrada no mesmo registro, pois isso esperaria pela própria seção SRCU. Consumidores antigos continuam usando a interface legada e não fornecem proprietário ou cancelamento. Eles recebem a publicação consistente, mas precisam ser migrados para proteção completa da duração. O estado interno de cada consumidor ainda exige análise de concorrência.

A política protegida interrompe o trabalho agendado, desregistra callbacks e notificadores, cancela o alarme e o trabalho de tempo limite, remove a fonte de energia e libera as filas. Os testes de falha exercitam cada um dos sete registros e os caminhos de criação de recursos. O registro explícito de `power_supply` permite sua remoção durante a limpeza.

## Resultados e limites

- A compilação ARM64 local dos dois módulos passou. Os três CRCs e prefixos KCFI legados coincidem com a referência.
- Os 37 CRCs importados pelo provedor aparecem em módulos coletados. O consumidor tem 39 importações corroboradas por módulos, três pelo provedor local e três pela imagem de boot correspondente ao aparelho.
- Os CRCs de `alarm_cancel`, `power_supply_register` e `power_supply_unregister` foram extraídos da imagem de boot. Os dois últimos foram corrigidos em relação à tabela diagnóstica anterior. A extração também coincidiu com 337 CRCs de importação independentes.
- Os testes de host passaram, incluindo 100 execuções do teste de registro concorrente e ASan/UBSan. O teste usa uma implementação de SRCU em pthreads. Ele não exercita o SRCU real do kernel.
- A sondagem somente leitura confirmou root, kernel userdebug, SRCU e módulos carregados. O aparelho habilita proteção de símbolos. A aceitação dos módulos e o comportamento físico continuam sem validação. A assinatura CMS foi verificada localmente. Na etapa de compilação nenhum módulo foi instalado ou removido. O ensaio posterior está no [resultado físico](zte-misc-device-result.md).
- O [teste em QEMU ARM64](zte-misc-qemu.md) executou o provedor em um kernel real virtualizado, inclusive com CFI e versões de módulos. Cada configuração passou dez ciclos de teste.

Os dois módulos incluem `reconstruction_owner= Coding-BR` nos metadados e a versão `coding-br-protected-1`. Quando o provedor estiver carregado, a versão pode ser consultada em `/sys/module/zte_misc/version`. Esses campos identificam a reconstrução e não constituem assinatura criptográfica.

Consulte o [relatório de compilação](../validation/zte-misc-protected-build.json), a [auditoria de importações](../validation/zte-misc-protected-import-audit.json), os [CRCs da imagem](../validation/zte-misc-protected-kernel-crcs.json) e a [sondagem](../validation/zte-misc-protected-device-probe.json).

## Reproduzir

Os testes locais não acessam o aparelho.

~~~sh
tools/test_zte_misc_protected.sh
KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/build \
SYMVERS=/path/to/diagnostic.symvers STOCK=/path/to/zte_misc.ko \
OUT=/tmp/zte-protected-new tools/build_zte_misc_protected.sh
~~~

`SYMVERS` deve conter os símbolos necessários. `EXTRA_SYMVERS` pode fornecer entradas ausentes. A tabela principal tem precedência. Use uma saída nova sem espaços. A compilação depende do ambiente Kbuild ARM64 e LLVM.

Para recuperar os CRCs, use uma cópia local autorizada de `boot_a`. Neste aparelho, o SHA-256 da cópia coincidiu com o da partição ativa lida por ADB. A imagem e o ELF recuperado não são publicados. Após extrair o kernel, reconstrua o ELF com `vmlinux-to-elf` 1.4.0.

~~~sh
python3 tools/extract_zte_boot_kernel.py --boot /path/to/boot_a.img --output /tmp/nx-kernel.bin
vmlinux-to-elf /tmp/nx-kernel.bin /tmp/nx-kernel.elf
python3 tools/extract_zte_kernel_export_crcs.py --elf /tmp/nx-kernel.elf \
  --symbol alarm_cancel --symbol power_supply_register \
  --symbol power_supply_unregister --witness-modules /path/to/collected-modules > /tmp/nx-crcs.json
python3 tools/apply_zte_kernel_export_crcs.py --symvers /path/to/diagnostic.symvers \
  --kernel-crcs /tmp/nx-crcs.json --output /tmp/nx-corrected.symvers
~~~

A extração verifica os limites das tabelas PREL32 e os nomes embutidos. A tabela corrigida é gravada em arquivo novo. A compilação usa uma tabela diagnóstica e uma configuração local diferente da do aparelho. Os CRCs coincidentes não garantem aceitação pelo carregador. O próximo passo é planejar teste em kernel controlado com recuperação. A substituição física exige autorização específica. O [resultado físico posterior](zte-misc-device-result.md) registra a instalação e seus limites.

## English

The [native variant](../variants/protected/) publishes complete callback bindings under a writer mutex and keeps them alive through SRCU read sections. Owned registrations include a module owner. Unregister removes the binding and waits for active calls before the consumer frees its context. The protected charger policy uses the new API and rolls back partial registration.

Legacy consumers retain the old interface and lack ownership and unregister support. They require migration for full lifetime protection. Registration and unregister may sleep, and unregister must not be called from a callback in the same SRCU domain. Consumer state still needs its own synchronization review.

Both ARM64 modules compiled locally. Legacy CRC and KCFI checks passed. All imports were matched against collected modules, the local provider, or the matching active boot image. The kernel export extraction also matched 337 independent import CRCs. Host tests and sanitizers passed using a pthread SRCU model. The build uses a diagnostic symbol table and a different local kernel configuration. Loader acceptance and hardware behavior remain unverified. The local CMS signatures were verified. No device changes were made during the build stage. See the [later device result](zte-misc-device-result.md).

Both modules carry the `Coding-BR` reconstruction owner and `coding-br-protected-1` version in module metadata. The [ARM64 QEMU test](zte-misc-qemu.md) verifies the provider version in guest sysfs and exercises the real kernel lifecycle, including with CFI and module versioning enabled. Metadata provides identification and does not constitute a cryptographic signature.

The next step is a controlled kernel test with a recovery plan. Device replacement requires specific authorization. The [later device result](zte-misc-device-result.md) records the installation and its limits.
