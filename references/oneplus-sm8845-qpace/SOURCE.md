# qpace_drv · Fontes / Sources

## Base utilizada / Base used

[OnePlusOSS sm8845, revisão fixa / fixed revision](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8845/tree/ecfc67b9e933937140df7a1cf39060de8dbd11be/drivers/soc/qcom/qpace) contém código Qualcomm com licença SPDX GPL-2.0-only. As cópias originais estão em [source](source/). A base pertence a outra árvore de dispositivo. A candidata foi ajustada após comparação com o ELF do NX809J. / The source comes from a different device tree. The candidate was adjusted against the NX809J ELF.

| Arquivo local / Local file | SHA-256 |
|---|---|
| [qpace.c](source/drivers/soc/qcom/qpace/qpace.c) | `50b280ceb21900b5e4ca9c6608cd9ee571c67d99b8cf26179f3f22d119417489` |
| [qpace.h](source/drivers/soc/qcom/qpace/qpace.h) | `326ce62f81d7810e95907320d47aeec47e7f030502dcea3c186ca75018a1affd` |
| [qpace-constants.h](source/drivers/soc/qcom/qpace/qpace-constants.h) | `cc52ec54a33ff061173672ef6db4540c230c17253daf1579973f9c183337e796` |
| [qpace-reg-accessors.h](source/drivers/soc/qcom/qpace/qpace-reg-accessors.h) | `210685d12ec3df77d94280e0288625fd7ad700b7775d33b7f6c7b5bd1766fcbc` |
| [Trace header](source/include/trace/events/qpace.h) | `56f3540b1e72b8333eb2148fe21b38e1f40eecb8e0d8bae10ebc2fcb1b3f1170` |

O cabeçalho de trace foi consultado. A candidata remove a instrumentação de trace adicional do OnePlus, pois ela não aparece no ELF do NX809J. Os cabeçalhos de implementação foram copiados da base, com remoção de uma linha vazia final em qpace-constants.h. O [código local](../../drivers/qpace-drv/qpace.c) tem SHA-256 `ddc06da166e7f903122b809014546592dd099b58db4c043bbd76797df857b35a`. A tentativa urgente adicional com quatro escritas de 32 bits foi adaptada da sequência observada no ELF. / The implementation headers were copied from the base, with a trailing blank line removed from qpace-constants.h. The candidate removes extra trace instrumentation and adds the observed four-write retry path.

O ELF original local é `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/qpace_drv.ko`, da imagem NX809J Android 16, kernel 6.12.23. SHA-256 `fc7cb7e75899d1a3d8c405b46c6b6eeda29042ccf2947a1b9209377bf2a6f2fe`. Licença declarada GPL. / Stock ELF declares GPL.

## Fonte consultada / Source reviewed

[Proposta Linux QPaCE, patch 2/6](https://lkml.iu.edu/hypermail/linux/kernel/2609.3/16323.html), mensagem `20260930145215.3380977-3-georgi.djakov@oss.qualcomm.com`. Os três arquivos GPL-2.0-only extraídos foram preservados em [linux-qpace-patch-v1](../linux-qpace-patch-v1/SOURCE.md). Essa proposta usa uma interface diferente e não foi incorporada. / The proposal uses a different interface and was not incorporated.
