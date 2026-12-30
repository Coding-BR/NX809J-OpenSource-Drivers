# Repetidor eUSB2 · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| `repeater-qti-pmic-eusb2.ko`, local `nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/` | NX809J Android 16, 6.12.23 | GPL, metadata | `9b92e12d865a9289d49a090f3b1f5de2b0899bd6d0f399bb94988d333bba5d41` |
| [Fonte Qualcomm / Qualcomm source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/usb/repeater/repeater-qti-pmic-eusb2.c), [cópia / copy](upstream/repeater-qti-pmic-eusb2.c) | `e3790eee85fb8ebee9df53b6fe198980b5a76467`, blob `673e636919b674362bd23aa9accbac0206a41e64` | GPL-2.0-only | `d72991f74c984abc62e4b414846b26ff2d72dc73a98f2304da246650a47889ce` |
| [Cabeçalho Qualcomm / Qualcomm header](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/usb/repeater.h), [cópia / copy](upstream/repeater.h) | `e3790eee85fb8ebee9df53b6fe198980b5a76467` | GPL-2.0-only | `a5c335c30ae96f7e192ca5a32af290b9f338bed086d4873be2390d47e2517ff2` |
| [Candidata NX809J / NX809J candidate](../../drivers/repeater-qti-pmic-eusb2/repeater-qti-pmic-eusb2.c) | Adaptação local e interface de ajuste inferida / Local adaptation and inferred tuning interface | GPL-2.0-only | `36988e8c85285fc1138baf1147c0ada29ed0e0b5fca11841d3bab2b7c0c42509` |

A fonte Qualcomm e o cabeçalho foram usados como base. O ELF do NX809J orientou a interface de ajuste, a ordem das operações e os campos privados. A [revisão Ghidra](../../validation/repeater-eusb2-ghidra-review.json) registra as funções examinadas. O nome de parâmetro `errt` foi inferido por comparação de CRC e KCFI. A origem exata do nome permanece desconhecida.

The Qualcomm source and header were used as a base. The NX809J ELF informed the tuning interface, operation order and private fields. The parameter name `errt` was inferred through CRC and KCFI comparison. Its original spelling remains unknown.

O módulo local `repeater.ko` forneceu a propriedade dos símbolos `usb_add_repeater_dev` e `usb_remove_repeater_dev`. Os CRCs conferem com o original. / The local `repeater.ko` identifies the provider of those symbols and their CRCs match.


## Revisão dos nomes e exportações / Parameter and export review

Os nomes `rep_data`, `register_repeater` e `tune_register` foram inferidos por comparação de CRC com a assinatura candidata. Não foi localizada uma fonte original que confirme essas grafias. O segundo argumento contém as operações e o terceiro é o dispositivo proprietário. O ELF original coloca as três exportações em `__ksymtab_gpl`. A candidata agora usa `EXPORT_SYMBOL_GPL` nas três. [Verificação](../../validation/repeater-eusb2-repro-export_classes.json).

The parameter spellings were inferred through CRC comparison and remain unconfirmed by an original source. The second argument contains operations and the third is the owning device. The stock ELF places all three exports in `__ksymtab_gpl`.
