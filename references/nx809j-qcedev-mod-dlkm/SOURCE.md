# qcedev-mod_dlkm · Fontes / Sources

[Manifesto de arquivos, URLs fixas, licenças e SHA-256 / File manifest, pinned URLs, licenses and SHA-256](sources.json)

## Português

Os três arquivos C e os cabeçalhos QCE vêm do [projeto público Nubia SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/crypto-qti), conferidos com a árvore NX809J local. Os cabeçalhos UAPI vêm da mesma revisão. Os cabeçalhos de memória e Gunyah vieram do [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/include). Os endereços individuais estão no manifesto.

Foram adicionados apenas os metadados de autoria e versão ao C principal. Foi removido de `qcedev_smmu.h` o include legado de `msm_ion.h`, ausente na árvore consultada e sem uso da API ION nesse cabeçalho. O Makefile local usa a ordem de link observada no módulo original. A [regra original](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/Kbuild#L50-L52) inclui a compatibilidade de 32 bits.

## English

The three C files and QCE headers came from the [public Nubia SM8850 tree](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/crypto-qti), checked against the local NX809J tree. UAPI headers come from the same revision. Memory and Gunyah headers came from [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5/include). Individual URLs are in the manifest.

Only author and version metadata were added to the main C file. The legacy `msm_ion.h` include was removed from `qcedev_smmu.h`. It was absent in the tree and the header uses no ION API. The local Makefile uses the link order observed in the original module. The [original rule](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/Kbuild#L50-L52) includes 32-bit compatibility.
