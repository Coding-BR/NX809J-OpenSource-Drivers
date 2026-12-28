# st54jese · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `st54jese.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J Android 16, kernel 6.12.23 | GPL, conforme metadados / per metadata | `0aa21cab37aa5c45ca339945f881849dcd81c46ce6aa9d7ce9c26898ecb8c0c0` |
| [Google st54spi.c](https://android.googlesource.com/kernel/google-modules/nfc/+/bc086de230162e9fc77bd59f9791d30d7f2c9e47/ese/st54spi.c) | `bc086de230162e9fc77bd59f9791d30d7f2c9e47` | GPL-2.0 | `4e30eb96c9cad56490e3391d6ea7dec3fbdbddc87a27a0fdf774e75b65b70f78` |
| [Google st21nfc.h](https://android.googlesource.com/kernel/google-modules/nfc/+/bc086de230162e9fc77bd59f9791d30d7f2c9e47/st21nfc.h) | Mesmo commit / same commit | GPL-2.0 | `5062235ca35c689a36eec3f828bc4f84c62e6130d73b0b28175dd40fce81b24c` |
| [Código adaptado / Adapted code](../../drivers/st54jese/ese/st54spi.c) | Reconstrução local / local reconstruction | GPL-2.0 | `584a2c18ddc1f6bc199eba9836ea90e41e005eb447d93e8af8f7f2706ca7a7bb` |

A fonte Google foi usada como base. Foram adaptados os GPIOs numéricos, a leitura da árvore de dispositivos, a sequência de alimentação, o registro do dispositivo e a interface de controle. Os créditos e avisos de licença foram preservados. Os layouts e caminhos específicos do NX809J foram inferidos do ELF e da análise ARM64 com Ghidra. A [revisão](../../validation/st54jese-ghidra-review.json) identifica as funções examinadas.

The Google source was used as a base. Numeric GPIOs, device-tree parsing, power sequencing, device registration and control interfaces were adapted. Credits and license notices were retained. NX809J-specific layouts and paths were inferred from the ELF and ARM64 analysis with Ghidra. The review identifies the examined functions.

## SPI e layouts consultados / SPI and layout references reviewed

- Árvore local de compilação `/tmp/nx809j-full-build.4aQEXq/kernel/include/linux/spi/spi.h`, GPL-2.0-or-later, SHA-256 `1958588fe0caaa48e9badd11b7dd1f9b837e48237e39e8e49cbc342fc8bdf7fa`. O objeto de sondagem local confere os offsets usados na emulação.
- `/tmp/nx809j-full-build.4aQEXq/kernel/include/uapi/linux/spi/spidev.h`, GPL-2.0+ com Linux-syscall-note, SHA-256 `c2ab0ce5101b50a2bbdf669b7b51c2c188d47257e163af78283562986c37a124`. Usado para o formato de comandos e transferências.
- [API SPI do Linux 6.12](https://docs.kernel.org/6.12/driver-api/spi.html) e [API de espaço de usuário](https://docs.kernel.org/6.12/spi/spidev.html) foram consultadas como documentação. O commit da árvore local não foi estabelecido. Nenhum arquivo externo foi copiado para o driver. / The official documentation was reviewed. The local tree commit is unconfirmed. No external file was copied into the driver.
- /tmp/nx809j-full-build.4aQEXq/kernel/include/linux/fs.h, GPL-2.0, SHA-256 010074aa2459a568d2ddc021e5f195eb6373f40e42058a6fb1a6ced9af88ddf8. Consultado para o offset de file.private_data. / Reviewed for the file private-data offset.
- /tmp/nx809j-full-build.4aQEXq/kernel/include/linux/gpio.h, GPL-2.0, SHA-256 336caf6fab45f863814963d09b9d5d0983fdbb0e389121e9d472aaa748f21688. Consultado para a liberação de GPIO. / Reviewed for GPIO release.
- [GPIO legado do Linux 6.10](https://docs.kernel.org/6.10/driver-api/gpio/legacy.html) e [API SPI 6.12](https://docs.kernel.org/6.12/driver-api/spi.html) consultados para propriedade de GPIO e temporização. / Reviewed for GPIO ownership and timing.
