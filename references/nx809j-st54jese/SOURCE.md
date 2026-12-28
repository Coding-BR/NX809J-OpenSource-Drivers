# st54jese · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `st54jese.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J Android 16, kernel 6.12.23 | GPL, conforme metadados / per metadata | `0aa21cab37aa5c45ca339945f881849dcd81c46ce6aa9d7ce9c26898ecb8c0c0` |
| [Google st54spi.c](https://android.googlesource.com/kernel/google-modules/nfc/+/bc086de230162e9fc77bd59f9791d30d7f2c9e47/ese/st54spi.c) | `bc086de230162e9fc77bd59f9791d30d7f2c9e47` | GPL-2.0 | `4e30eb96c9cad56490e3391d6ea7dec3fbdbddc87a27a0fdf774e75b65b70f78` |
| [Google st21nfc.h](https://android.googlesource.com/kernel/google-modules/nfc/+/bc086de230162e9fc77bd59f9791d30d7f2c9e47/st21nfc.h) | Mesmo commit / same commit | GPL-2.0 | `5062235ca35c689a36eec3f828bc4f84c62e6130d73b0b28175dd40fce81b24c` |
| [Código adaptado / Adapted code](../../drivers/st54jese/ese/st54spi.c) | Reconstrução local / local reconstruction | GPL-2.0 | `542646d66c1b643c5b46ff6bc98a7cb4487311dcfc4296254cb63ec9266c4630` |

A fonte Google foi usada como base. Foram adaptados os GPIOs numéricos, a leitura da árvore de dispositivos, a sequência de alimentação, o registro do dispositivo e a interface de controle. Os créditos e avisos de licença foram preservados. Os layouts e caminhos específicos do NX809J foram inferidos do ELF e da análise ARM64 com Ghidra. A [revisão](../../validation/st54jese-ghidra-review.json) identifica as funções examinadas.

The Google source was used as a base. Numeric GPIOs, device-tree parsing, power sequencing, device registration and control interfaces were adapted. Credits and license notices were retained. NX809J-specific layouts and paths were inferred from the ELF and ARM64 analysis with Ghidra. The review identifies the examined functions.
