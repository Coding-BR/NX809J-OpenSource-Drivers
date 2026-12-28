# ipclite_test · Fontes / Sources

Os quatro arquivos vieram sem alterações da [árvore pública OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/synx-kernel/msm/synx). Os avisos de licença foram preservados. [URLs e hashes](sources.json).

O Makefile e os testes locais foram criados para esta reconstrução. A opção de compilação `CONFIG_EXTENSIBLE_GLCOREDATA=1` reproduz o tamanho de 252 KiB observado no objeto `global_partition_hdr` do módulo original. Sem a opção, a fonte gera 124 KiB e a comparação dos dados falha. A opção foi inferida desse objeto e precisa de confirmação na configuração original de compilação.

The four files came unchanged from the [public OnePlus SM8850 tree](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/synx-kernel/msm/synx). License notices were preserved. [URLs and hashes](sources.json).

The Makefile and local tests were created for this reconstruction. The build option `CONFIG_EXTENSIBLE_GLCOREDATA=1` reproduces the 252 KiB size in stock `global_partition_hdr`. Without it the source produces 124 KiB and the data comparison fails. This option was inferred from the object and needs confirmation against the original build configuration.
