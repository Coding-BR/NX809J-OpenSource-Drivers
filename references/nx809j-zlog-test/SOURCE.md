# zlog_test · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `zlog_test.ko` local, `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J 6.12.23 stock ELF | GPL v2, module metadata | `e595c91cb5ef517c620d362c82eb05bca98cd5726757b9a6cb7cb96a788747e1` |
| `zte_misc.ko` no mesmo diretório / in the same directory | NX809J stock provider, used for diagnostic CRC only | GPL v2, module metadata | `d3812e4c1f236995669fceda1ad720b6a0b7d1800f7073ebdb8bbeab0125b765` |
| [Código / Code](../../drivers/zlog_test/zlog_test.c) | Local reconstruction | GPL-2.0-only | `9360e26068c2a6813238ec05848c8e8d6efd8d5e65802d96e6b28ea5ec3d868b` |

A candidata foi escrita a partir do ELF local, das relocações e da análise ARM64 com Ghidra. A [revisão](../../validation/zlog-test-ghidra-review.json) registra os símbolos analisados. As buscas por `zlog_enable_test_set`, `zlog_test1_workqueue` e `zlog_client_record` não localizaram uma árvore pública correspondente. Os cabeçalhos locais de [zlog_common](../../drivers/zlog_common/zlog_common.h) e [zte_misc](../../drivers/zte_misc/zte_misc.h) são reconstruídos e contêm tipos inferidos.

The candidate was written from the local ELF, relocations and ARM64 Ghidra analysis. The review records analyzed symbols. Searches did not locate a matching public source tree. The local dependency headers are reconstructed and contain inferred types.

A [documentação oficial de workqueues do Linux 6.12](https://docs.kernel.org/6.12/core-api/workqueue.html), revisão `v6.12`, foi consultada para interpretar filas e cancelamento. Nenhum código foi copiado dela. / Linux 6.12 workqueue documentation was consulted for queue and cancellation semantics. No code was copied from it.

Arquivo consultado / Reviewed file · [Documentation/core-api/workqueue.rst](https://github.com/torvalds/linux/blob/v6.12/Documentation/core-api/workqueue.rst) · SHA-256 `c406ea880503a459a44d5152f13f058f31ccd55f70cbd59cc772d7d812cb8145` · sem identificador SPDX no arquivo / no SPDX identifier in file.
