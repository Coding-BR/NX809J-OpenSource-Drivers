# Teste do ciclo de vida em ARM64 / ARM64 lifecycle test

## Português

O teste executa o código nativo de `zte_misc` em um kernel Linux ARM64 dentro do QEMU. A máquina virtual não acessa o smartphone. O módulo de teste registra um callback com proprietário, verifica rejeições de registro duplicado e cancelamento por proprietário incorreto, bloqueia uma chamada em outra thread e verifica que o cancelamento aguarda sua conclusão. Também confere a ausência do callback após a remoção.

O initramfs confere a versão do provedor em sysfs e carrega e descarrega o módulo de teste dez vezes. Ao final, descarrega o provedor. A execução exige os marcadores de sucesso e rejeita avisos e falhas do kernel. O [relatório](../validation/zte-misc-qemu.json) registra os resultados e hashes dos artefatos.

### Reproduzir

São necessários a árvore de kernel ARM64 usada no projeto, LLVM, QEMU ARM64, ferramentas de compilação do kernel e `aarch64-linux-gnu-gcc` com libc estática. Os diretórios de saída devem ser novos e não podem conter espaços.

~~~sh
export KERNEL_SOURCE=/path/to/android-kernel
OUT=/tmp/nx-qemu-kernel HARDENED=1 JOBS=8 tools/build_zte_qemu_kernel.sh
export KERNEL_OUT=/tmp/nx-qemu-kernel/kernel-build
OUT=/tmp/nx-qemu-test tools/run_zte_misc_qemu.sh
~~~

Sem `HARDENED=1`, o kernel de teste não habilita CFI nem versões de módulos. Com essa opção, habilita CFI do Clang, normalização de inteiros e versões via genksyms. O script usa cópias locais dos fontes para compilar os módulos.

### Limites

O kernel virtual é uma configuração mínima e difere do kernel do NX809J. Mesmo na execução com CFI e versões, o método de CRC usa genksyms, enquanto o aparelho usa gendwarfksyms. KASAN de hardware, políticas de assinatura e proteção de símbolos do aparelho não foram exercitados. A política de carregamento não é executada no QEMU porque depende do wrapper ZTE com layout específico do aparelho. Seus testes de host e compilação ARM64 estão documentados em [zte-misc-protected.md](zte-misc-protected.md).

O teste não valida hardware, compatibilidade integral ou migração dos consumidores legados. Qualquer teste no telefone exige autorização específica e planejamento de recuperação.

## English

The native `zte_misc` code runs in an isolated ARM64 Linux QEMU guest. The test registers an owned callback, checks duplicate and wrong-owner rejection, blocks a reader, and verifies unregister waits for it to finish. It checks the callback is absent after removal. The initramfs repeats test module load and unload ten times, then unloads the provider.

The commands above build a minimal guest and run the test without accessing the phone. The hardened option enables Clang CFI, integer normalization and genksyms module versioning. The device uses gendwarfksyms and additional hardware and security settings that this guest does not reproduce. The charger policy is excluded from the guest because its ZTE power supply wrapper has device-specific layout requirements. Hardware behavior and device loader acceptance remain unverified.
