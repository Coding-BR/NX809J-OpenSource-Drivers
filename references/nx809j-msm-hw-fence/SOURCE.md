# msm_hw_fence · Fontes / Sources

Os oito arquivos C e os sete cabeçalhos do driver vieram da árvore pública [Coding-BR SM8850](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/mm-drivers/hw_fence). A configuração multimídia e os cabeçalhos Synx vieram da mesma árvore. Os cabeçalhos Gunyah e secure buffer vieram do [kernel OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/include). Os avisos de licença originais foram preservados. [Endereços e hashes](sources.json).

O arquivo local `ext/linux/qcom_scm.h` encaminha a inclusão para `linux/firmware/qcom/qcom_scm.h` do kernel 6.12.23. O Makefile local reproduz a lista de objetos do Kbuild do fabricante. Os nomes de alguns provedores foram inferidos pelas dependências do módulo original.

The eight C files and seven driver headers came from the public [Coding-BR SM8850 tree](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/mm-drivers/hw_fence). Multimedia configuration and Synx headers came from the same tree. Gunyah and secure-buffer headers came from the [OnePlus SM8850 kernel](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/include). Original license notices were retained. [URLs and hashes](sources.json).

The local `ext/linux/qcom_scm.h` forwards to the 6.12.23 kernel's `linux/firmware/qcom/qcom_scm.h`. The local Makefile reproduces the vendor Kbuild object list. Some provider names were inferred from the stock module dependencies.
