# nubia_hw_version · Fontes / Sources

## Material usado / Used material

A candidata foi escrita a partir da análise do módulo original local, das relocações ELF e da desmontagem ARM64. Não foi localizada uma árvore pública correspondente nas buscas pelos nomes `nubia_get_rf_band_by_gpio`, `hw_rf_band_gpio_map`, `nubia_hw_gpio_ctrl` e `nubia_get_hw_pcb_version`.

The candidate was written from the local stock module, ELF relocations and ARM64 disassembly. Searches for the identifiers above did not locate a matching public source tree.

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `nubia_hw_version.ko`, coleta local / local collection under `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J, kernel 6.12.23, original local ELF | GPL v2 per module metadata | `b24e66e189267f240d637d826169d1bcb28abda390260a88cf52124dbbabfc6c` |
| [Código reconstruído / Reconstructed code](../../drivers/nubia_hw_version/nubia_hw_version.c) | Local reconstruction | GPL-2.0-only | `a6002704c9d7e797be1ff3ba537182aea1f1a5871f648a1337fa3ebf64015602` |

[Análise / Analysis](../../validation/nubia-hw-version-ghidra-review.json) records the Ghidra findings. The local diagnostic symbol table supplied import CRCs. No public source file was incorporated.

A tabela PCB foi corrigida após uma divergência na emulação. O tipo de exportação de `nubia_get_rf_band_by_gpio` permanece inferido.

The PCB mapping was corrected after an emulation mismatch. The exported type of `nubia_get_rf_band_by_gpio` remains inferred.

## Revisão de tipos / Type review

Os nomes `hw_pcb_gpio_map_str` e `hw_rf_band_gpio_map_str` foram inferidos por busca de assinaturas KCFI e confirmados pela compilação da candidata. As 20 etiquetas comparadas coincidem. O CRC de exportação RF continua diferente e os tipos originais completos não foram recuperados. / The names were inferred through KCFI signature search and checked by compiling the candidate. All 20 compared tags match. The RF export CRC still differs and the complete original types remain unknown.

A documentação [oficial de gendwarfksyms](https://docs.kernel.org/kbuild/gendwarfksyms.html) e a implementação local orientaram a análise de tipos. A implementação local trata definições em arquivos `.c` como privadas. / The official documentation and local implementation informed the type analysis. The local implementation treats definitions in `.c` files as private.

| Arquivo local / Local file | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `/tmp/nx809j-full-build.4aQEXq/kernel/Documentation/kbuild/gendwarfksyms.rst` | Árvore local 6.12.23 / Local 6.12.23 tree | Sem SPDX no arquivo / No file SPDX | `687831f8d9062237c870e335b51666dd088580b2ef4b16e1063e887a47b9d809` |
| `/tmp/nx809j-full-build.4aQEXq/kernel/scripts/gendwarfksyms/dwarf.c` | Árvore local 6.12.23 / Local 6.12.23 tree | GPL-2.0 (SPDX) | `95f83ff9b2bcc0845f00705c472f4ab1ceb454e1e9b3d8c2b6d35002af42139b` |

Esses arquivos foram consultados e não incorporados. / These files were reviewed and were not incorporated.

## Modelo ABI RF · revisão posterior / Later RF ABI model

Os identificadores dos membros e parâmetros foram consultados no artefato local histórico `.build/nubia-nubia_hw_version-retry/nubia_hw_version.h`, SHA-256 `157e59b2db4b482629c05dc54fe18ff10dc40360612762cafcec4740cef8ebb1`. A origem externa desse artefato não foi confirmada. A implementação funcional continua derivada da análise do ELF NX809J. O cabeçalho local foi criado para representar o tipo inferido. / The historical artifact's upstream origin is unconfirmed. Only its type declaration informed this model.

O comportamento do gerador foi conferido em `scripts/gendwarfksyms/dwarf.c` da árvore local, SHA-256 `95f83ff9b2bcc0845f00705c472f4ab1ceb454e1e9b3d8c2b6d35002af42139b`, e na [documentação oficial Linux](https://docs.kernel.org/kbuild/gendwarfksyms.html). O código local gera o CRC RF original com o tipo em cabeçalho e a assinatura inferida. / The local generator produced the original RF CRC with the inferred header and signature.

[Diagnóstico](../../validation/nubia-hw-version-rf-abi-diagnosis.json) · [Cabeçalho](../../drivers/nubia_hw_version/nubia_hw_version_abi.h)
