# Fonte GPR / GPR source

Revisão / Revision 4c03af1d6d462b9573a7a9f85b983c6bae49497a. Licença / License GPL-2.0-only. Fonte usada / Source used.

| Arquivo local / Local file | Origem / Origin | Git blob | SHA-256 original |
|---|---|---|---|
| drivers/gpr_dlkm/gpr-lite.c | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/ipc/gpr-lite.c) | 5a690d38cd74dd4c2509e6483d9ae7eb2e1d1d5f | 28b309401d64e074223dc19282aea357c74d4a86811cd0aa5b395551319be0ac |
| drivers/gpr_dlkm/include/bindings/qcom,gpr.h | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/include/bindings/qcom,gpr.h) | 7180e927e5cf3abb53f370bb4b11e4f05bf7a392 | 6071cbde9db5820c0c2611b9789a8823725e0d54a9782d40e45bcb8318df8916 |
| drivers/gpr_dlkm/include/dsp/audio_notifier.h | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/include/dsp/audio_notifier.h) | ecc3986f0daaa6a7ecf6ba90b01f3d45e2c5536b | 7cdb87bb857955aed76905d2e267ea9451f5e88139e830e2b1e9d73b49e8c948 |
| drivers/gpr_dlkm/include/ipc/gpr-lite.h | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/include/ipc/gpr-lite.h) | e4b47a300dd1edae6c4eba77b0a4c5c736d63adb | 2f7169f33cb936a49df53f1734ed6ed4468bdd143d1a32b535a8c252aad97710 |
| drivers/gpr_dlkm/include/soc/audio_mod_devicetable.h | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/include/soc/audio_mod_devicetable.h) | 8b8efb4c1ea91c7b274a5b964ca5a18e515497fc | 1b5bd7024846b7744a3dc50a9121ffe2c8b13d80105ddda8fef022a6df26823f |
| drivers/gpr_dlkm/include/soc/snd_event.h | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/include/soc/snd_event.h) | 6561afad45bfd7367027af980fd0e5dbdb80d9c7 | 81cc0b3116c6436874dbc064c573bf70efa7a486b657875776ea73936530fdf4 |

Metadados Coding-BR acrescentados ao C. A compilação habilitou CONFIG_MSM_QDSP6_NOTIFIER e CONFIG_SND_EVENT. / Coding-BR metadata was appended to the C source. The build enabled CONFIG_MSM_QDSP6_NOTIFIER and CONFIG_SND_EVENT.

## Fontes consultadas / Sources reviewed

- [LineageOS SM8650](https://github.com/LineageOS/android_kernel_qcom_sm8650-modules/blob/d6f5ba0552e8a0b2c47a1e8f3c56d67a1820d199/qcom/opensource/audio-kernel/ipc/gpr-lite.c), `d6f5ba0552e8a0b2c47a1e8f3c56d67a1820d199`, GPL-2.0-only, SHA-256 `7c701445758145f88367cd3cade10444d7b7c665d20ee5eb14ba383c4f37dd33`. Compilação exploratória falhou por assinaturas de callbacks incompatíveis com Linux 6.12. / Exploratory build failed on callback signatures incompatible with Linux 6.12.
- [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/audio-kernel/ipc/gpr-lite.c), `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5`, GPL-2.0-only, SHA-256 `0fcb77f9bbc2fb171c988ec32c48e782e687c97772026c9e59e69082b54e318c`. Compilação exploratória falhou por assinaturas de callbacks incompatíveis com Linux 6.12. / Exploratory build failed on callback signatures incompatible with Linux 6.12.

O cabeçalho opcional de feedback OPLUS foi excluído da distribuição. A opção correspondente permanece desabilitada. Linhas vazias finais foram removidas de dois cabeçalhos. / The optional OPLUS feedback header is excluded from distribution. Its option remains disabled. Final blank lines were removed from two headers.
