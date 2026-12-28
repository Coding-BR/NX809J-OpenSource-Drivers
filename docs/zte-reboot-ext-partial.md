# zte_reboot_ext · Revisão parcial / Partial review

[Português](#português) · [English](#english)

## Português

**Parcial.** A compilação local passou, assim como os testes simulados de pânico, NVMEM, sysfs e ciclo de vida. Os 32/32 CRCs de importação e a dependência `qcom_q6v5` coincidem. Apenas 8/14 funções coincidem em bytes. A comparação das seções e relocações continua divergente.

A revisão de `entry_panic` corrigiu o tratamento de formato ausente, comprimento e limite do índice de argumento. Ainda precisam de investigação `boot_nvmem_show`, `count_format_args`, `entry_panic`, `fill_nvmem_buf`, `save_panic_buf_data_to_nvmem` e `zte_reboot_ext_probe`. O candidato foi assinado localmente para identificação e a assinatura foi verificada. Não houve teste de hardware nem instalação.

## English

**Partial.** Local compilation and simulated panic, NVMEM, sysfs and lifecycle tests passed. All 32/32 import CRCs and the `qcom_q6v5` dependency match. Only 8/14 functions match byte for byte. Sections and relocations still differ.

The `entry_panic` review corrected missing-format handling, length and argument index limits. The six functions listed above remain under investigation. The candidate was signed locally for identification and its signature was verified. Hardware testing and installation were not performed.

[Fontes / Sources](../references/nx809j-zte-reboot-ext-review/SOURCE.md) · [Código / Code](../drivers/zte_reboot_ext/) · [Resultado / Result](../validation/zte_reboot_ext-partial.json) · [Funções / Functions](../validation/zte_reboot_ext-partial-functions.json) · [Seções / Sections](../validation/zte_reboot_ext-partial-runtime.json) · [Certificado / Certificate](../certificates/coding-br-zte-reboot-ext-partial.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zte_reboot_ext.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zte_reboot_ext_partial.sh
~~~

O script gera um candidato sem assinatura e preserva os relatórios divergentes. / The script produces an unsigned candidate and preserves mismatch reports.
