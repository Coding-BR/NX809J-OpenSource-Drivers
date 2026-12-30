# zte_imem_info · Revisão offline / Offline review

## Português

A candidata ARM64 foi compilada com os 12 CRCs originais gerados das fontes do kernel. Os imports adicionais `iounmap` e `__stack_chk_fail` também foram gerados de fonte. A exportação `request_board_id` coincide com o CRC original.

A emulação comparou 33 cenários de leitura do ID da placa e das informações DDR, com valores variados e falhas de mapeamento. Saídas e chamadas de busca e mapeamento coincidiram nos cenários testados. A candidata também libera cada mapeamento bem-sucedido. Os serviços de árvore de dispositivos, MMIO e formatação foram modelados e os logs foram ignorados.

Duas de oito funções coincidem em bytes e chamadas externas diretas. A comparação normalizada de runtime diverge. Os testes locais com sanitizadores passaram, incluindo falhas de inicialização e limpeza. A interação com o hardware permanece sem validação. Sem assinatura ou instalação.

## English

The ARM64 candidate was built with all 12 original import CRCs generated from kernel source. The additional `iounmap` and `__stack_chk_fail` imports were also source-generated. The `request_board_id` export matches the stock CRC.

Emulation compared 33 board-ID and DDR read scenarios, including varied values and mapping failures. Outputs and lookup and mapping calls matched in the tested scenarios. The candidate also releases each successful mapping. Device-tree, MMIO and formatting services were modeled, and logs were ignored.

Two of eight functions match in raw bytes and direct external calls. Normalized runtime comparison differs. Sanitized host tests passed, including initialization failures and cleanup. Hardware interaction remains unvalidated. Unsigned and uninstalled.

[Relatório / Report](../validation/zte-imem-info-source-abi-candidate.json) · [Funções / Functions](../validation/zte-imem-info-source-abi-functions.json) · [Runtime](../validation/zte-imem-info-source-abi-runtime.json) · [Emulação / Emulation](../validation/zte-imem-info-source-abi-emulation.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-imem-info/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zte-imem-info/sources.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_imem_info \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_imem_info.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-imem-info-source-review
~~~

Use uma pasta de saída nova e o ambiente de compilação preparado. / Use a new output directory and the prepared build environment.

## Cobertura ampliada / Expanded coverage

A [emulação ampliada](../validation/zte-imem-info-extended-emulation.json) comparou 1.896 execuções das três rotinas de leitura. Foram testados todos os 256 valores de um byte para fabricante e tipo DDR, limites de 32 bits para ID e tamanho e as 81 combinações de nós presentes, ausentes ou com falha de mapeamento. As saídas e chamadas observadas coincidiram. A candidata também liberou os mapeamentos realizados.

A comparação modela árvore de dispositivos, MMIO e formatação. Logs, inicialização completa, concorrência e hardware permanecem fora desta comparação. O runtime normalizado continua divergente e a candidata permanece parcial.

The [expanded emulation](../validation/zte-imem-info-extended-emulation.json) compared 1,896 executions of the three read routines. It covered all 256 byte values for manufacturer and DDR type, 32-bit ID and size boundaries, and all 81 combinations of present, absent and failed-mapping nodes. Observed outputs and calls matched. The candidate also unmapped successful mappings.

Device-tree, MMIO and formatting services are modeled. Logging, full initialization, concurrency and hardware remain outside this comparison. Normalized runtime still differs and the candidate remains partial.

~~~sh
"$TEST_PYTHON" tools/test_zte_imem_info_emulation.py --extended \
  --stock /path/originals/zte_imem_info.ko \
  --candidate /path/build/module/zte_imem_info.ko \
  --output /path/extended.json
~~~

## Inicialização e limpeza / Initialization and cleanup

A [comparação de ciclo de vida](../validation/zte-imem-info-lifecycle-emulation.json) executou os dois módulos em seis cenários de procfs. Os nomes, permissões, callbacks e chamadas de remoção durante a reversão coincidiram. O original retorna zero inclusive nas cinco falhas simuladas. A candidata retorna `-EIO` nessas falhas e oferece limpeza no descarregamento, ausente no original. Essas diferenças foram preservadas para sinalizar falhas e liberar recursos. O teste usa serviços simulados e não valida o aparelho.

The [lifecycle comparison](../validation/zte-imem-info-lifecycle-emulation.json) ran both modules in six procfs scenarios. Names, permissions, callbacks and rollback calls matched. The original returns zero even in the five simulated failures. The candidate returns `-EIO` for those failures and provides unload cleanup, which the original lacks. These differences were retained to report failures and release resources. The test models services and does not validate the device.

~~~sh
"$TEST_PYTHON" tools/test_zte_imem_info_lifecycle.py \
  --stock /path/originals/zte_imem_info.ko \
  --candidate /path/build/module/zte_imem_info.ko \
  --output /path/lifecycle.json
~~~
