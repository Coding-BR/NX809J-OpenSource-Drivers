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

## Recursos e vida útil / Resources and lifetime

A leitura de `zte_touch_probe` em `.text+0x28a8` mostra a gravação de `fw_kobj` no deslocamento 0xc50. Após falha de `sysfs_create_bin_file`, o caminho em 0x2d98 chama `kobject_put` e retorna à inicialização sem zerar o campo. Em `zte_touch_deinit`, 0x7944 lê esse campo e 0x795c libera a referência. A candidata zera o campo após a falha. A diferença evita uma possível utilização após liberação e continua registrada como divergência intencional.

The stock instructions at `.text+0x28a8` store `fw_kobj` at offset 0xc50. After `sysfs_create_bin_file` fails, the path at 0x2d98 calls `kobject_put` and resumes without clearing the field. In `zte_touch_deinit`, 0x7944 reads the field and 0x795c releases the reference. The candidate clears the field after failure. This avoids a possible use after release and remains an intentional difference.

[Configuração / Configuration](../../validation/zte-tpd-probe-dt.json) · [Recursos / Resources](../../validation/zte-tpd-probe-resources.json). The simulated resource comparison checks 100 exact matches and 20 specifically classified lifetime differences. It stops before the first touch reset.

## Agendamento / Scheduling

No original, as chamadas em 0x28c8 e 0x28cc executam UFP e fila em sequência. O retorno de UFP não controla a chamada da fila. A falha da fila retorna -ENOMEM em 0x28d4. No caminho de sucesso, a fila de toque é agendada em 0x2a4c, a inicialização de zlog é incorporada ao código, a segunda fila é agendada em 0x2b10 e a espera de conclusão é inicializada em 0x2b3c.

Stock calls UFP and the workqueue at 0x28c8 and 0x28cc in sequence. The UFP return does not guard the workqueue call. Workqueue failure returns -ENOMEM at 0x28d4. The success path schedules touch work at 0x2a4c, inlines zlog initialization, schedules the second work item at 0x2b10 and initializes the completion wait at 0x2b3c.

A candidata mantém a limpeza explícita e zera os dados do dispositivo quando a fila falha. O original retorna diretamente. [Teste](../../validation/zte-tpd-probe-tail.json) e [regressão anterior](../../validation/zte-tpd-probe-tail-regression.json) registram a diferença. A limpeza e os serviços de fila foram modelados. O corpo compilado de `tpd_zlog_init` da candidata foi executado no emulador.

The candidate retains explicit cleanup and clears driver data on workqueue failure. Stock returns directly. The [test](../../validation/zte-tpd-probe-tail.json) and [previous regression](../../validation/zte-tpd-probe-tail-regression.json) record the difference. Cleanup and queue services were modeled. The candidate's compiled `tpd_zlog_init` body ran in the emulator.
