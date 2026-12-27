# qti-fixed-regulator · Fontes / Sources

## Português

A base local é `kernel_platform/common/drivers/regulator/fixed.c` do pacote NX809J, GPL-2.0-or-later, SHA-256 `3504ca45851de7348c06743ee7ae441288a049945f4020581a81459bcf443bcc`.

A [revisão Xiaomi Peridot](https://github.com/Peridot-Development/kernel_xiaomi_peridot/tree/062233df735dd3db2e20aea2f7d3f87c0b1ffde2) forneceu o [wrapper](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/drivers/regulator/qti-fixed-regulator.c) `211d82382f03dc3b29b88add921aed1d4bc45b537529721f00682ada84b03368`, os blocos QTI de inicialização e associação e os cabeçalhos GPL-2.0-only [debug-regulator.h](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/include/linux/regulator/debug-regulator.h) `a9510e4a15452c34b0c16457a66fd428f095f37002c32c221b5790d6ab3ab1ad` e [proxy-consumer.h](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/include/linux/regulator/proxy-consumer.h) `130df851f401836afdd8cb79a57710b9f4027af4bc93ac5aeadc381b658a3c3d`.

Os patches [fixed.c](../../drivers/qti-fixed-regulator/reconstruction.patch) e [wrapper](../../drivers/qti-fixed-regulator/wrapper.patch) registram as mudanças. A base mantém o aviso de licença original.

## English

The local base is NX809J `kernel_platform/common/drivers/regulator/fixed.c`, GPL-2.0-or-later, SHA-256 `3504ca45851de7348c06743ee7ae441288a049945f4020581a81459bcf443bcc`.

The [pinned Xiaomi Peridot revision](https://github.com/Peridot-Development/kernel_xiaomi_peridot/tree/062233df735dd3db2e20aea2f7d3f87c0b1ffde2) supplied the wrapper, QTI initialization and matching blocks, and the GPL-2.0-only headers linked above with their hashes. The [fixed.c patch](../../drivers/qti-fixed-regulator/reconstruction.patch) and [wrapper patch](../../drivers/qti-fixed-regulator/wrapper.patch) record the changes. The original base license notice is preserved.
