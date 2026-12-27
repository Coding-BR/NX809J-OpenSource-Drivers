# pinctrl-spmi-gpio · Fontes / Sources

- [OnePlus SM8850 driver](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/pinctrl/qcom/pinctrl-spmi-gpio.c), revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`, GPL-2.0-only.
- [Nubia core.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/pinctrl/core.h) and [pinctrl-utils.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/pinctrl/pinctrl-utils.h), revision `efee6f411184886b0fbdaf63fc9db36b3ed96036`, GPL-2.0-only. The local original headers match these Git blobs.
- [Sony Xperia variant](https://github.com/sonyxperiadev/kernel/blob/2d08939d0666e0a1b3e77340f0b0a2efc7dadd5e/drivers/pinctrl/qcom/pinctrl-spmi-gpio.c) was reviewed. Its trial build encountered an incompatible callback type with the working kernel headers.
- [Manifest](sources.json) records file paths, revisions, Git blobs and SHA-256 hashes.

O driver e os dois cabeçalhos selecionados foram preservados sem alterações. O diretório de inclusão local fornece os cabeçalhos privados durante a compilação. / The selected driver and both private headers are unmodified. The local include directory supplies the private headers during the build.

[Relatório / Report](../../docs/pinctrl-spmi-gpio-reconstruction.md)
