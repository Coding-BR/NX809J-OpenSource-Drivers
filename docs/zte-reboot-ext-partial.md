# zte_reboot_ext · Revisão parcial / Partial review

[Português](#português) · [English](#english)

## Português

**Parcial.** Os relatórios de assinatura anteriores são históricos. A candidata atual permanece sem assinatura. A compilação local passou, assim como os testes simulados de pânico, NVMEM, sysfs e ciclo de vida. Os 32/32 CRCs de importação e a dependência `qcom_q6v5` coincidem. Apenas 11/14 funções coincidem em bytes. A comparação das seções e relocações continua divergente.

A revisão do laço de `count_format_args` e da inicialização do buffer de `boot_nvmem_show` recuperou duas funções adicionais com bytes idênticos. A análise da desmontagem indicou um buffer local de 64 bytes zerado. Permanecem divergentes `entry_panic`, `save_panic_buf_data_to_nvmem` e `zte_reboot_ext_probe`. A assinatura da candidata anterior foi verificada localmente. Não houve teste de hardware nem instalação.

A revisão de `fill_nvmem_buf` recuperou uma função adicional idêntica em bytes. A comparação também verifica as chamadas de cópia e de preenchimento. Uma nova comparação ARM64 passou em 3.673 cenários de entrada de pânico, contagem de formatos, preenchimento, decisões de escrita NVMEM e inicialização. Os serviços foram simulados. As strings e a ordem dos logs coincidiram, com argumentos de formatação sem comparação. Os CRCs do provedor qcom_q6v5 vieram do módulo original coletado. O runtime normalizado ainda diverge. Duas compilações limpas geraram o mesmo binário sem assinatura. [Emulação](../validation/zte-reboot-ext-offline-emulation.json) · [Revisão](../validation/zte-reboot-ext-offline-review.json) · [Ghidra](../validation/zte-reboot-ext-ghidra-review.json).

## English

**Partial.** Earlier signature reports are historical. The current candidate is unsigned. Local compilation and simulated panic, NVMEM, sysfs and lifecycle tests passed. All 32/32 import CRCs and the `qcom_q6v5` dependency match. Only 11/14 functions match byte for byte. Sections and relocations still differ.

Review of the `count_format_args` loop and `boot_nvmem_show` buffer initialization recovered two additional byte-identical functions. Disassembly indicated a zero-initialized 64-byte local buffer. `entry_panic`, `save_panic_buf_data_to_nvmem` and `zte_reboot_ext_probe` still differ. The earlier candidate signature was verified. Hardware testing and installation were not performed.

[Fontes / Sources](../references/nx809j-zte-reboot-ext-review/SOURCE.md) · [Código / Code](../drivers/zte_reboot_ext/) · [Resultado / Result](../validation/zte_reboot_ext-partial.json) · [Funções / Functions](../validation/zte-reboot-ext-offline-functions.json) · [Seções / Sections](../validation/zte-reboot-ext-offline-runtime.json) · [Certificado / Certificate](../certificates/coding-br-zte-reboot-ext-review.pem)

The `fill_nvmem_buf` revision recovered one additional byte-identical function. The comparison also checks copy and zeroing calls. A new ARM64 comparison passed 3,673 panic entry, format counting, buffer, NVMEM write decision and probe scenarios. Kernel services were mocked. Log format strings and order matched, with formatted arguments unverified. The qcom_q6v5 provider CRCs came from the collected stock module. Normalized runtime sections still differ. Two clean builds produced the same unsigned binary. [Emulation](../validation/zte-reboot-ext-offline-emulation.json) · [Review](../validation/zte-reboot-ext-offline-review.json).

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zte_reboot_ext.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zte_reboot_ext_partial.sh
~~~

O script gera um candidato sem assinatura e preserva os relatórios divergentes. / The script produces an unsigned candidate and preserves mismatch reports.

[CRCs](../validation/zte_reboot_ext-partial-versions.json). A comparação de seções continua divergente. / Section comparison still differs.

A reprodução exige Python com pyelftools e Unicorn para a emulação ARM64. / ARM64 emulation requires Python with pyelftools and Unicorn.
