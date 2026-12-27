# Memória de áudio · Audio memory sources

NX809J `efee6f411184886b0fbdaf63fc9db36b3ed96036` · GPL-2.0-only.

| Arquivo local / Local file | Origem / Origin | Git blob | SHA-256 original |
|---|---|---|---|
| drivers/audpkt_ion_dlkm/msm_audio_ion.c | [NX809J](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/audio-kernel/dsp/msm_audio_ion.c) | 17e94a0a6be97d9b1307b9819b94ea3248858d4b | 3f090f0bbd58813c879fac496650724b1d7fc7effc9be2bf699326a676e7fe4c |
| drivers/audpkt_ion_dlkm/include/dsp/msm_audio_ion.h | [NX809J](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/audio-kernel/include/dsp/msm_audio_ion.h) | 8d1c7c2e663f86ef0c94f959c308162b85541e93 | d4488ce6a916fa0d3fb6c26d1a393530a4d2dee6f6dc80867acf4a4d4d156a9a |
| drivers/audpkt_ion_dlkm/include/uapi/audio/linux/msm_audio.h | [NX809J](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/audio-kernel/include/uapi/audio/linux/msm_audio.h) | 96cdc6908e5f38e8b45a4f406412f1c9ffab2857 | 2a4734576a3697e1540e59c409c1d5dde615fbcbf428a40b12c01a1ad7c97c66 |
| drivers/audpkt_ion_dlkm/include/soc/qcom/secure_buffer.h | [Android MSM](https://android.googlesource.com/kernel/msm.git/+/48497677f223bd018ce409aaeb4124df6ebcb07d/include/soc/qcom/secure_buffer.h) | 8b99c165677a76f9fd63ca90a6197286aafcd8ef | 90a822111c2306aa98c21282bb2c0a562ebdc2b5e9b99f82ce4a0ed3546b8c61 |

Linhas vazias finais removidas de alguns arquivos para padronização. / Trailing blank lines were removed from some files for formatting. O include não utilizado de msm_ion.h foi removido. O cabeçalho secure_buffer.h veio do Android MSM. A compilação habilitou SPF_CORE conforme as referências do binário original. / The unused msm_ion.h include was removed. secure_buffer.h came from Android MSM. The build enabled SPF_CORE to match the stock binary references.
