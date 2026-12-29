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
