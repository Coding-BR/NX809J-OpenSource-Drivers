# rmnet_core · Fontes / Sources

Os arquivos vieram da [revisão fixa dos módulos OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a), sem alterações. O Makefile local organiza os 16 objetos na ordem observada no módulo original. Os quatro cabeçalhos IPA necessários foram incluídos com seus avisos de licença. [sources.json](sources.json) registra caminhos e hashes.

A compilação usa o cabeçalho QMI de [pdr_interface](../nx809j-pdr-interface/SOURCE.md) e o cabeçalho de [rmnet_mem](../../drivers/rmnet_mem/). As opções IPA3 e LA foram conferidas pela comparação do código compilado. [build-dependencies.json](build-dependencies.json) fixa os hashes dos cabeçalhos locais compartilhados.

The files come unchanged from the [pinned OnePlus SM8850 modules revision](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a). The local Makefile orders the 16 objects as observed in the original module. Four required IPA headers are included with their license notices. [sources.json](sources.json) records paths and hashes.

The build uses the QMI header from [pdr_interface](../nx809j-pdr-interface/SOURCE.md) and the [rmnet_mem](../../drivers/rmnet_mem/) header. IPA3 and LA options were checked through compiled-code comparison. [build-dependencies.json](build-dependencies.json) pins hashes of shared local headers.
