# zte_imem_info · Comparação da leitura inline / Inline read comparison

## Português

A variante experimental expande `imem_read_u32` nos chamadores usando `__always_inline`. A fonte principal permanece inalterada. A variante mantém a liberação dos mapeamentos e o tratamento de falhas da candidata.

Dois builds limpos produziram o mesmo ELF. Duas funções coincidem em bytes e chamadas diretas. Os 12 CRCs de importação originais e o CRC de `request_board_id` coincidem. A candidata acrescenta `iounmap`. As 1.896 comparações de leitura e os seis cenários de inicialização passaram dentro do modelo. O runtime normalizado continua divergente, incluindo código, dados e limpeza. O original não tem saída de módulo e retorna zero nas falhas simuladas de registro. A candidata sinaliza essas falhas e oferece limpeza.

O ensaio não foi instalado. O módulo já instalado, de uma compilação anterior, foi observado em modo somente leitura em 31/12/2026. Seu hash e o Build ID em execução coincidem com o registro da implantação Coding-BR. As duas interfaces de placa retornaram 3 e as duas de DDR retornaram `SAMSUNG-NA-NA-16GB-LPDDR5`. A identidade não comprova equivalência integral nem valida a variante experimental.

## English

The experimental variant expands `imem_read_u32` into its callers using `__always_inline`. The main source remains unchanged. The variant retains mapping cleanup and failure handling.

Two clean builds produced identical ELF files. Two functions match in raw bytes and direct calls. All 12 original import CRCs and the `request_board_id` export CRC match. The candidate adds `iounmap`. The 1,896 read comparisons and six initialization scenarios passed within the model. Normalized runtime still differs, including code, data and cleanup. Stock has no module exit and returns zero on simulated registration failures. The candidate reports those failures and provides cleanup.

The experiment was not installed. A read-only observation on 2026-12-31 found the previously deployed module hash and live Build ID matching the Coding-BR deployment record. Both board interfaces returned 3 and both DDR interfaces returned `SAMSUNG-NA-NA-16GB-LPDDR5`. Identity does not prove full equivalence or validate the experimental variant.

## Evidências e reprodução / Evidence and reproduction

- [Variante local / Local patch](../references/nx809j-zte-imem-inline-review/inline.patch) sobre a [fonte do projeto / project source](../drivers/zte_imem_info/zte_imem_info.c), GPL-2.0-only, SHA-256 `a43d410507d184d2527a64ad696f95a8db59f25a4db05561f2032943bec77e97`. O manifesto de origem está em [sources.json](../references/nx809j-zte-imem-info-local-strict-sources/sources.json).
- [Funções](../validation/zte-imem-inline-review/compare_ledtrig_functions.json) · [CRCs](../validation/zte-imem-inline-review/compare_module_versions.json) · [Metadados](../validation/zte-imem-inline-review/compare_module_metadata.json) · [Runtime](../validation/zte-imem-inline-review/compare_module_runtime.json)
- [Leituras](../validation/zte-imem-inline-review/emulation.json) · [Ciclo de vida](../validation/zte-imem-inline-review/lifecycle.json) · [Identidade observada](../validation/zte-imem-info-live-identity.json)
- O modelo simula DT, MMIO e procfs, ignora logs e não testa concorrência, suspensão ou hardware. / The model simulates DT, MMIO and procfs, ignores logs, and does not test concurrency, suspend or hardware.

Com o ambiente de compilação preparado / With the prepared build environment

~~~sh
KERNEL_SOURCE=/path/to/kernel-source KERNEL_OUT=/path/to/kernel-out \
SYMVERS=/path/to/providers.symvers STOCK=/path/to/zte_imem_info.ko \
TEST_PYTHON=/path/to/python3 OUT=/path/to/new-output \
bash tools/build_zte_imem_inline_review.sh
python3 tools/collect_zte_imem_info_identity.py --adb /path/to/adb
~~~
