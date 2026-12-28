# smmu_proxy_dlkm · Fontes / Sources

[Manifesto de arquivos e hashes / File and hash manifest](sources.json)

## Português

O código PVM e os cabeçalhos de interface vieram do [Nubia SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel). Os cabeçalhos Gunyah, memória e IOMMU ausentes na árvore local vieram do [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/include). Os arquivos individuais, licenças e alterações estão no manifesto.

O cabeçalho externo atribui outro valor à fila SMMU. A chamada `gh_msgq_register` no binário original recebe `0x10a`, conforme a instrução ARM64 verificada. A adaptação local fixa somente esse identificador e preserva os valores seguintes. A comparação compilada confirma os bytes da função. O código comum recebeu metadados de autoria e versão.

## English

PVM code and interface headers came from [Nubia SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel). Missing Gunyah, memory and IOMMU headers came from [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/include). The manifest lists individual files, licenses and changes.

The external header assigns a different value to the SMMU queue. The original binary passes `0x10a` to `gh_msgq_register`, as verified in the ARM64 instruction. The local adaptation sets this identifier and preserves the following values. The compiled function bytes match. Author and version metadata were added to the common source.
