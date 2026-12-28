# zte_reboot_ext · Fontes / Sources

A reconstrução parcial existente em [drivers/zte_reboot_ext](../../drivers/zte_reboot_ext/) foi revisada com o [código público Coding-BR](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/zte-drivers/zte_reboot_ext/zte_reboot_ext.c), GPL-2.0-only, SHA-256 `adffe308be475521c9b37221d9b819ed8326c0b79d099a850356978d57a50f82`. O [pseudocódigo de referência](decompilation.json) e a desmontagem do ELF original orientaram a revisão de `entry_panic`. O candidato agora registra o marcador mesmo sem formato, respeita o limite de comprimento e usa os argumentos de registro até o índice 7.

The existing partial reconstruction was reviewed against the linked GPL-2.0-only Coding-BR source, the [reference pseudocode](decompilation.json) and disassembly of the stock ELF. The `entry_panic` revision records the marker even without a format, respects the length limit and uses register arguments through index 7.

A atribuição de `get_ss_panic_buf_byte` foi corrigida para o provedor `qcom_q6v5`, confirmado pela exportação do módulo original. O pseudocódigo é usado como referência de análise. A licença dos arquivos de código publicados consta nos próprios arquivos.

The `get_ss_panic_buf_byte` provider was corrected to `qcom_q6v5`, confirmed by its stock export. The pseudocode is an analysis reference. Published source files retain their license notices.

**Revisão adicional / Additional review.** A desmontagem do ELF original orientou a forma do laço de `count_format_args` e o buffer zerado de 64 bytes de `boot_nvmem_show`. Ambas as funções agora coincidem em bytes. / Stock ELF disassembly guided the `count_format_args` loop and the zero-initialized 64-byte `boot_nvmem_show` buffer. Both functions now match byte for byte.

## Verificação offline adicional / Additional offline review

The pinned GPL source was retrieved again and checked. Git blob `efef75f600fb0c25e5e727e0ab66852fdcb28cda`, SHA-256 `adffe308be475521c9b37221d9b819ed8326c0b79d099a850356978d57a50f82`, local review copy `/tmp/nx-zte-reboot-public.c`. The candidate retains the stock entry-handler registration and one-byte panic buffer limit. [Ghidra findings](../../validation/zte-reboot-ext-ghidra-review.json) and [emulation](../../validation/zte-reboot-ext-offline-emulation.json) record the scope.

A revisão de `fill_nvmem_buf` acrescentou o retorno após preencher a capacidade do destino, conforme a desmontagem do ELF. A candidata atual em `drivers/zte_reboot_ext/zte_reboot_ext.c` tem SHA-256 `65952d11f341243e91261874e71c54c944ca81bf42264a69ff67c5b19451c803`. / The current candidate returns after filling the destination, following stock disassembly.
