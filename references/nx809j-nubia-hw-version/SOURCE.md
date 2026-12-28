# nubia_hw_version · Fontes / Sources

## Material usado / Used material

A candidata foi escrita a partir da análise do módulo original local, das relocações ELF e da desmontagem ARM64. Não foi localizada uma árvore pública correspondente nas buscas pelos nomes `nubia_get_rf_band_by_gpio`, `hw_rf_band_gpio_map`, `nubia_hw_gpio_ctrl` e `nubia_get_hw_pcb_version`.

The candidate was written from the local stock module, ELF relocations and ARM64 disassembly. Searches for the identifiers above did not locate a matching public source tree.

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `nubia_hw_version.ko`, coleta local / local collection under `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J, kernel 6.12.23, original local ELF | GPL v2 per module metadata | `b24e66e189267f240d637d826169d1bcb28abda390260a88cf52124dbbabfc6c` |
| [Código reconstruído / Reconstructed code](../../drivers/nubia_hw_version/nubia_hw_version.c) | Local reconstruction | GPL-2.0-only | `2745b70f131f05d8410094b986e2706028a82b07c73ec0363764cb6eeb3c944b` |

[Análise / Analysis](../../validation/nubia-hw-version-ghidra-review.json) records the Ghidra findings. The local diagnostic symbol table supplied import CRCs. No public source file was incorporated.

A tabela PCB foi corrigida após uma divergência na emulação. O tipo de exportação de `nubia_get_rf_band_by_gpio` permanece inferido.

The PCB mapping was corrected after an emulation mismatch. The exported type of `nubia_get_rf_band_by_gpio` remains inferred.
