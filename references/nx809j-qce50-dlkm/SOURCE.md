# qce50_dlkm · Fontes / Sources

[Manifesto com URLs fixas, licenças e SHA-256 / Pinned URLs, licenses and SHA-256](sources.json)

## Português

O código C e os cabeçalhos QCE foram copiados do projeto público Coding-BR/Nubia, commit `efee6f411184886b0fbdaf63fc9db36b3ed96036`, e conferidos byte a byte com a árvore original local do NX809J. O manifesto identifica cada arquivo. O C recebeu somente os metadados de autor e versão. A regra original está no [Kbuild](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/Kbuild#L47-L48).

O cabeçalho SPS veio do [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/include/linux/msm-sps.h), pois estava ausente na árvore local consultada. As 13 importações SPS foram comparadas com as exportações do `sps_drv` original. A compilação normalizada também coincide com o binário original. O cabeçalho de encaminhamento de socinfo e o Makefile são adaptações locais de compilação.

## English

QCE C and headers came from the public Coding-BR/Nubia tree at commit `efee6f411184886b0fbdaf63fc9db36b3ed96036` and were checked byte for byte against the local NX809J source tree. The manifest identifies each file. Only author and version metadata were added to the C file. The original rule is in the [Kbuild](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/Kbuild#L47-L48).

The [LineageOS SM8750 SPS header](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/include/linux/msm-sps.h) supplied the header missing from the local tree. All 13 SPS imports were compared with the original `sps_drv` exports. The normalized build also matches the original binary. The socinfo forwarding header and Makefile are local build adaptations.
