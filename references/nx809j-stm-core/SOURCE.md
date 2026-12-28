# STM core · Fontes / Sources

Os três arquivos vêm da revisão fixa do [kernel público Nubia SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/hwtracing/stm). Os arquivos baixados coincidem com a árvore local de compilação. Caminhos, licenças e hashes estão em [sources.json](sources.json). O Makefile local reproduz a composição `core.o + policy.o` do [Makefile do kernel](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/hwtracing/stm/Makefile).

The three files come from the pinned Nubia SM8850 kernel revision. Downloaded files match the local build tree. Paths, licenses and hashes are in [sources.json](sources.json). The local Makefile follows the kernel's `core.o + policy.o` composition.

A [documentação oficial STM do Linux 6.12](https://docs.kernel.org/6.12/trace/stm.html) foi consultada para políticas, fontes e canais de rastreamento. / Official Linux 6.12 STM documentation was reviewed for policies, sources and trace channels.
