# zte_stats_info · Máscaras de CPU / CPU masks

## Português

A candidata experimental corrige a diferença de retorno de `zte_parse` para índices de CPU entre 32 e 63. O original usa o número de CPUs possíveis na análise. A interface de ouvintes ainda usa apenas os 32 bits inferiores.

Para até 64 CPUs, a variante usa a palavra fornecida pelo chamador. Acima disso, aloca um bitmap temporário, copia a primeira palavra e libera a memória. A falha dessa alocação retorna `-ENOMEM`. O original não reserva espaço adicional para o chamador observado, por isso a variante evita ultrapassar sua palavra de memória.

Dois builds ARM64 limpos produziram o mesmo ELF. Os 45 CRCs de importação coincidem. Passaram 224 comparações com o original para até 64 CPUs, 160 casos da variante com 65 a 512 CPUs, 2.029 casos adicionais de análise e os testes locais com sanitizadores. O modelo verifica o limite de memória e falhas de alocação. Não executamos o original acima de 64 CPUs nesse modelo de uma palavra.

O NX809J informou oito CPUs possíveis na coleta de 31/12/2026. A variante não foi instalada. O módulo anteriormente instalado permanece separado deste ensaio. Concorrência, notificações de saída de tarefas, pressão de memória e equivalência integral continuam sem comprovação.

## English

The experimental candidate corrects the `zte_parse` return difference for CPU indices 32 through 63. Stock parses against the possible CPU count. The listener interface still uses the low 32 bits.

For up to 64 CPUs, the variant uses the caller's word. Above that, it allocates a temporary bitmap, copies the first word and frees the allocation. Allocation failure returns `-ENOMEM`. The observed stock caller provides a single word, so the variant avoids writing past it.

Two clean ARM64 builds produced the same ELF. All 45 import CRCs match. The model passed 224 stock comparisons up to 64 CPUs, 160 wide-candidate cases, 2,029 additional parser cases and local sanitizer tests. It checks the memory boundary and allocation failures. Stock was not run above 64 CPUs with this single-word caller model.

The NX809J reported eight possible CPUs on 2026-12-31. The variant was not installed. The previously deployed module is separate from this experiment. Concurrency, task-exit notifications, memory pressure and full equivalence remain unproven.

## Referências e reprodução / References and reproduction

- [Patch e fontes / Patch and sources](../references/nx809j-zte-stats-wide-mask/sources.json) · [Patch](../references/nx809j-zte-stats-wide-mask/wide-mask.patch)
- [Linux bitmap parser](https://github.com/gregkh/linux/blob/v6.12.23/lib/bitmap-str.c) · [Linux kcalloc](https://github.com/gregkh/linux/blob/v6.12.23/include/linux/slab.h)
- [CRC](../validation/zte-stats-wide-mask/versions.json) · [Comparação ARM64](../validation/zte-stats-wide-mask/binary.json) · [Máscaras amplas](../validation/zte-stats-wide-mask/wide-emulation.json) · [Sanitizadores](../validation/zte-stats-wide-mask/host-test.txt)

Prepare os provedores com `tools/build_source_diagnostic.py` e a referência `nx809j-zte-stats-info-source-abi`. A comparação estrita do módulo original termina com erro esperado de correspondência de fonte após gerar `kernel-out` e `providers.symvers`. Confira o log e os artefatos antes de usá-los. / Prepare the providers with the source diagnostic and inspect its outputs. Its strict source-match check fails after building the partial baseline.

~~~sh
KERNEL_SOURCE=/path/to/kernel-source KERNEL_OUT=/path/to/baseline/kernel-out \
SYMVERS=/path/to/baseline/providers.symvers STOCK=/path/to/zte_stats_info.ko \
TEST_PYTHON=/path/to/python3 OUT=/path/to/new-output \
bash tools/build_zte_stats_wide_review.sh
~~~
