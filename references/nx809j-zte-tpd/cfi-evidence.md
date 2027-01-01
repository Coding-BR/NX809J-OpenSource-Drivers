# Verificações CFI de callbacks / Callback CFI checks

## Português

O ELF original do NX809J forneceu os valores de tipo e os registradores das instruções BRK. A compilação anterior também inseria verificações KCFI nas chamadas indiretas com protótipos aproximados. Em vários caminhos, o tipo gerado diferia do valor esperado pelo original e impedia a chamada de um callback válido.

Os pontos corrigidos mantêm a verificação explícita do prefixo de tipo e a instrução BRK de arm64. A anotação `__nocfi` evita a verificação automática adicional somente nas funções com essa verificação explícita. Os registradores de destino e tipo são fixados conforme a codificação usada pelo original. O parser de toque usa os três caminhos de callback testados. Os demais testes cobrem suspensão, GPIO, controles sysfs e leitura de flash.

A [comparação anterior](../../validation/zte-tpd-cfi-callbacks-before.json) passou em 258 de 408 cenários. A [comparação corrigida](../../validation/zte-tpd-cfi-callbacks.json) e a [comparação do parser](../../validation/zte-tpd-touch-callbacks.json) usam callbacks simulados. Elas verificam argumentos, resultados e falhas CFI. Não comprovam funcionamento físico.

As referências oficiais do Linux v6.12 estão no [manifesto](sources.json) com revisão, licença e hashes. Foram consultados `arch/arm64/include/asm/brk-imm.h`, `arch/arm64/kernel/traps.c` e `include/linux/compiler-clang.h`. A versão e os valores específicos do dispositivo vêm do ELF original. Os arquivos Linux serviram como referência para interpretar a codificação e a anotação.

## English

The NX809J stock ELF provided the type IDs and BRK register encodings. The previous build also inserted KCFI checks for indirect calls with approximate prototypes. In several paths, the generated type differed from the stock type and prevented valid callbacks from running.

The corrected sites retain the explicit type-prefix check and arm64 BRK instruction. The `__nocfi` annotation prevents an additional automatic check only in functions that perform the explicit check. Target and type registers follow the stock encoding. The touch parser has three tested callback paths. The other tests cover suspend, GPIO, sysfs controls and flash reads.

The [previous comparison](../../validation/zte-tpd-cfi-callbacks-before.json) passed 258 of 408 scenarios. The [corrected comparison](../../validation/zte-tpd-cfi-callbacks.json) and [parser comparison](../../validation/zte-tpd-touch-callbacks.json) use simulated callbacks. They compare arguments, results and CFI failures. Physical operation remains unverified.

The official Linux v6.12 files are listed in the [manifest](sources.json) with revision, license and hashes. The reviewed files were `arch/arm64/include/asm/brk-imm.h`, `arch/arm64/kernel/traps.c` and `include/linux/compiler-clang.h`. Device-specific values come from the stock ELF. The Linux files helped interpret the encoding and annotation.
