# soc_fan · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `soc_fan.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J Android 16, kernel 6.12.23, ELF original da coleta / stock ELF from project collection | GPL v2, conforme metadados / per metadata | `4da6fb10051f99abf84552f6f0dd7ef2dc21f331871ec9988ce2e922e0012793` |
| [Código / Code](../../drivers/soc_fan/soc_fan.c) | Reconstrução local / local reconstruction | GPL-2.0-only | `1004cb725eedd769afe91272ad41ba3a7ccd9dac786650aaa358f25c15dfd1db` |
| `include/linux/pwm.h` | Árvore local de compilação 6.12.23 / local build tree | GPL-2.0, conforme cabeçalho / per header | `529a69177e180d7a4f7056a0c1aa277408cbd80b94f35dfed83a32cdb9af1c6a` |
| `include/linux/hrtimer.h` | Mesma árvore local / same local tree | GPL-2.0, conforme cabeçalho / per header | `83769c398674e6d8ff453dad4a2dc6f162fc33f818cad9c013e05eaa6cbab8e3` |
| `include/linux/regulator/consumer.h` | Mesma árvore local / same local tree | GPL-2.0-only, conforme cabeçalho / per header | `15a558c1e7494c1b49a6fb21a645408171bc173eea95685a209a8cc95ce89d7d` |

Os cabeçalhos estão na árvore local `/tmp/nx809j-full-build.4aQEXq/kernel/` usada na compilação diagnóstica. Os hashes identificam os arquivos disponíveis. O commit exato dessa árvore não foi estabelecido. O código foi inferido a partir do ELF, das relocações e da análise ARM64 com Ghidra. A [revisão](../../validation/soc-fan-ghidra-review.json) lista as funções examinadas. A busca por uma fonte pública correspondente não encontrou uma cópia confirmada.

The headers are in the local diagnostic build tree above. Hashes identify the available files. The exact tree commit was not established. The code was inferred from the ELF, relocations and ARM64 analysis with Ghidra. The review lists the examined functions. No confirmed matching public source was found.

## Referência externa consultada / External reference reviewed

[Documentação PWM do Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/Documentation/driver-api/pwm.rst) · Licença da árvore Linux, sem identificador no arquivo / Linux tree license, no file-level identifier · SHA-256 `5f45bf12a2cdfe563a41be9f2098ab5be59998f69cccd857d1ee893df01b5c33`. A [versão publicada](https://docs.kernel.org/6.12/driver-api/pwm.html) foi consultada para a API. Nenhum código foi incorporado. / The published documentation was reviewed for the API. No code was incorporated.

## Ciclo de vida / Resource lifetime

As referências abaixo foram consultadas para revisar a liberação de recursos. Nenhum código foi copiado. / The following references were reviewed for resource release. No code was copied.

- [Linux v6.12 devres](https://github.com/torvalds/linux/blob/v6.12/Documentation/driver-api/driver-model/devres.rst), Git blob `5f2ee8d717b1deafb43a60b03dbc5d5bc6b4875a`, SHA-256 `5c1cfcdb1aecf80a62817b56c001fe941a54dcbcb565c80c52d597856cf4ab80`, local `/tmp/nx-fan-v612-devres.rst`. Documentação sem cabeçalho de licença próprio / Documentation without a file-level license header.
- [Regulator core](https://github.com/torvalds/linux/blob/v6.12/drivers/regulator/core.c), GPL-2.0-or-later, Git blob `1179766811f58365c32577ad4f6474fb3ac6362f`, SHA-256 `c0ff27a5537fb75f37e39c2bb1dd213a33907f55a0b102c6dccb653f8d042753`, local `/tmp/nx-fan-v612-core.c`. Revisão da contagem de habilitações / Enable-count review.
- [High-resolution timers](https://github.com/torvalds/linux/blob/v6.12/kernel/time/hrtimer.c), GPL-2.0, Git blob `cddcd08ea827f9d9b4f3dec52f94472035baf363`, SHA-256 `ea0dadccd9a97c82a03b498cd7595a5f87715fb0e90d92b7aaf2507a0c12f2dd`, local `/tmp/nx-fan-v612-hrtimer.c`.
- [IRQ management](https://github.com/torvalds/linux/blob/v6.12/kernel/irq/manage.c), GPL-2.0, Git blob `f0803d6bd2969820443f25b5b508ec553f4cb9a2`, SHA-256 `764415dc7e1732033e3b6dce8227190287546055a75c4fd5122293e0c710e96a`, local `/tmp/nx-fan-v612-manage.c`.
