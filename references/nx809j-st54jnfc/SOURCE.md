# st54jnfc · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `st54jnfc.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J Android 16, kernel 6.12.23 | GPL, conforme metadados / per metadata | `d07884f1bb01aecf30be9d7351000d5066de6b15845b5cab617cdbe89a02c068` |
| [Rotina diagnóstica / Diagnostic routine](../../drivers/st54jnfc/st54jnfc_ping_review.c) | Reconstrução local / local reconstruction | GPL-2.0-only | `826619ef1fb728fddd1bf9f6b9b47709e67a0081797987ec09e09aa0db8fc6d5` |
| [Google st21nfc.c](https://android.googlesource.com/kernel/google-modules/nfc/+/bc086de230162e9fc77bd59f9791d30d7f2c9e47/st21nfc.c) | `bc086de230162e9fc77bd59f9791d30d7f2c9e47` | GPL-2.0 | `af65b15a90fdf66c043580f3e1d3b6bf00d1fae4c0ecbfa6ae0e0ea504e76a41` |

A rotina foi inferida do ELF original, com Ghidra e conferência das instruções ARM64. A [revisão](../../validation/st54jnfc-ghidra-review.json) lista as funções examinadas. A fonte Google foi consultada para contexto e não contém a mesma rotina `st21nfc_ping`. Nenhum código dessa fonte foi incorporado à rotina diagnóstica.

The routine was inferred from the stock ELF using Ghidra and ARM64 instruction review. The Google source was consulted for context and lacks the same `st21nfc_ping` routine. No code from it was incorporated into the diagnostic routine.
