# zte_reboot_ext · Revisão parcial / Partial review

[Português](#português) · [English](#english)

## Português

**Parcial.** A compilação local passou, assim como os testes simulados de pânico, NVMEM, sysfs e ciclo de vida. Os 32/32 CRCs de importação e a dependência `qcom_q6v5` coincidem. Apenas 10/14 funções coincidem em bytes. A comparação das seções e relocações continua divergente.

A revisão do laço de `count_format_args` e da inicialização do buffer de `boot_nvmem_show` recuperou duas funções adicionais com bytes idênticos. A análise da desmontagem indicou um buffer local de 64 bytes zerado. Permanecem divergentes `entry_panic`, `fill_nvmem_buf`, `save_panic_buf_data_to_nvmem` e `zte_reboot_ext_probe`. A assinatura foi verificada localmente. Não houve teste de hardware nem instalação.

## English

**Partial.** Local compilation and simulated panic, NVMEM, sysfs and lifecycle tests passed. All 32/32 import CRCs and the `qcom_q6v5` dependency match. Only 10/14 functions match byte for byte. Sections and relocations still differ.

Review of the `count_format_args` loop and `boot_nvmem_show` buffer initialization recovered two additional byte-identical functions. Disassembly indicated a zero-initialized 64-byte local buffer. `entry_panic`, `fill_nvmem_buf`, `save_panic_buf_data_to_nvmem` and `zte_reboot_ext_probe` still differ. The local signature was verified. Hardware testing and installation were not performed.

[Fontes / Sources](../references/nx809j-zte-reboot-ext-review/SOURCE.md) · [Código / Code](../drivers/zte_reboot_ext/) · [Resultado / Result](../validation/zte_reboot_ext-partial.json) · [Funções / Functions](../validation/zte_reboot_ext-partial-functions.json) · [Seções / Sections](../validation/zte_reboot_ext-partial-runtime.json) · [Certificado / Certificate](../certificates/coding-br-zte-reboot-ext-review.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zte_reboot_ext.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zte_reboot_ext_partial.sh
~~~

O script gera um candidato sem assinatura e preserva os relatórios divergentes. / The script produces an unsigned candidate and preserves mismatch reports.

[CRCs](../validation/zte_reboot_ext-partial-versions.json). A comparação de seções continua divergente. / Section comparison still differs.
