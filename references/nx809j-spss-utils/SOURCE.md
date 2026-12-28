# spss_utils · Fontes / Sources

O código e o cabeçalho de interface de usuário vieram sem alterações da [árvore pública OnePlus SM8850 SPU](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/spu-kernel). Os cabeçalhos `qcom_spss.h` e `secure_buffer.h` vieram do [kernel OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/include). Os avisos de licença foram preservados. [URLs e hashes](sources.json).

O Makefile e os testes são locais. A compilação habilita `CONFIG_QCOM_SPSS_MODULE` e `CONFIG_QCOM_RPROC_COMMON_MODULE` para incluir as chamadas presentes no original. Sem a segunda opção, duas importações de notificação desaparecem e as funções de inicialização e remoção divergem. Os provedores foram conferidos nos módulos originais.

The driver and user interface header came unchanged from the public [OnePlus SM8850 SPU tree](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/spu-kernel). `qcom_spss.h` and `secure_buffer.h` came from the [OnePlus SM8850 kernel](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/include). License notices were preserved. [URLs and hashes](sources.json).

The Makefile and tests are local. The build enables `CONFIG_QCOM_SPSS_MODULE` and `CONFIG_QCOM_RPROC_COMMON_MODULE` to include calls present in stock. Without the latter, two notifier imports disappear and initialization and removal functions differ. Providers were checked against the original modules.
