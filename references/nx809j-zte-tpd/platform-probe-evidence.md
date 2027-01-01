# Entrada de plataforma / Platform probe entry

A referência é o `zte_tpd.ko` original coletado do NX809J. O [registro do aparelho](device.json) identifica o arquivo e o Build ID. O SHA-256 é `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A análise usou as instruções ARM64 e as relocações ELF do arquivo original, com LLVM e leitura das tabelas de símbolos.

The reference is the original `zte_tpd.ko` collected from the NX809J. The [device record](device.json) identifies the file and Build ID. Its SHA-256 is `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. Analysis used ARM64 instructions and ELF relocations with LLVM and symbol-table inspection.

## Observações / Observations

- Em `.text+0x1f5c`, a entrada registra `tpd: enter %s, %d`, com `zte_touch_probe` e 2858. A chamada a `_printk` está em `0x1f98`. A alocação `devm_kmalloc` ocorre em `0x1fa8`, com tamanho 4104 e flags 0xdc0.
- A chamada a `zte_touch_pdev_register` está em `0x1fd4`. O retorno não controla um desvio antes da consulta de propriedade em `0x1ff0`.
- At `.text+0x1f5c`, the entry logs `tpd: enter %s, %d` with `zte_touch_probe` and 2858. The `_printk` call is at `0x1f98`. The `devm_kmalloc` call is at `0x1fa8`, with size 4104 and flags 0xdc0.
- The `zte_touch_pdev_register` call is at `0x1fd4`. Its return does not control a branch before the property query at `0x1ff0`.

A candidata anterior verificava o nome da plataforma e retornava em caso de falha do registro. A entrada foi corrigida conforme a sequência observada. [Dez cenários ARM64](../../validation/zte-tpd-platform-probe.json) com serviços simulados conferem a alocação, o resultado do registro e a primeira consulta. A simulação termina nessa consulta. O restante da inicialização e o hardware continuam pendentes.

The previous candidate checked the platform name and returned on registration failure. The entry now follows the observed sequence. [Ten ARM64 scenarios](../../validation/zte-tpd-platform-probe.json) with modeled services check allocation, registration results and the first query. Emulation stops at that query. The remaining initialization and hardware remain unverified.
