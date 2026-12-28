# soc_fan · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `soc_fan.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J Android 16, kernel 6.12.23, ELF original da coleta / stock ELF from project collection | GPL v2, conforme metadados / per metadata | `4da6fb10051f99abf84552f6f0dd7ef2dc21f331871ec9988ce2e922e0012793` |
| [Código / Code](../../drivers/soc_fan/soc_fan.c) | Reconstrução local / local reconstruction | GPL-2.0-only | `e563b311ed651adc924287423e95268655792cea429352d224a5569287330f01` |
| `include/linux/pwm.h` | Árvore local de compilação 6.12.23 / local build tree | GPL-2.0, conforme cabeçalho / per header | `529a69177e180d7a4f7056a0c1aa277408cbd80b94f35dfed83a32cdb9af1c6a` |
| `include/linux/hrtimer.h` | Mesma árvore local / same local tree | GPL-2.0, conforme cabeçalho / per header | `83769c398674e6d8ff453dad4a2dc6f162fc33f818cad9c013e05eaa6cbab8e3` |
| `include/linux/regulator/consumer.h` | Mesma árvore local / same local tree | GPL-2.0-only, conforme cabeçalho / per header | `15a558c1e7494c1b49a6fb21a645408171bc173eea95685a209a8cc95ce89d7d` |

Os cabeçalhos estão na árvore local `/tmp/nx809j-full-build.4aQEXq/kernel/` usada na compilação diagnóstica. Os hashes identificam os arquivos disponíveis. O commit exato dessa árvore não foi estabelecido. O código foi inferido a partir do ELF, das relocações e da análise ARM64 com Ghidra. A [revisão](../../validation/soc-fan-ghidra-review.json) lista as funções examinadas. A busca por uma fonte pública correspondente não encontrou uma cópia confirmada.

The headers are in the local diagnostic build tree above. Hashes identify the available files. The exact tree commit was not established. The code was inferred from the ELF, relocations and ARM64 analysis with Ghidra. The review lists the examined functions. No confirmed matching public source was found.

## Referência externa consultada / External reference reviewed

[Documentação PWM do Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/Documentation/driver-api/pwm.rst) · Licença da árvore Linux, sem identificador no arquivo / Linux tree license, no file-level identifier · SHA-256 `5f45bf12a2cdfe563a41be9f2098ab5be59998f69cccd857d1ee893df01b5c33`. A [versão publicada](https://docs.kernel.org/6.12/driver-api/pwm.html) foi consultada para a API. Nenhum código foi incorporado. / The published documentation was reviewed for the API. No code was incorporated.
