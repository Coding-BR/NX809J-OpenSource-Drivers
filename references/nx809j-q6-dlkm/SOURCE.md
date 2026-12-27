# q6_dlkm · Fontes / Sources

## Português

O fonte [msm-audio-event-notify.c](../../drivers/q6_dlkm/msm-audio-event-notify.c) e o [cabeçalho](../../drivers/q6_dlkm/include/dsp/msm-audio-event-notify.h) foram copiados da árvore original local do NX809J e conferidos com a revisão pública `efee6f411184886b0fbdaf63fc9db36b3ed96036` de Coding-BR. Ambos preservam a licença GPL-2.0-only e os avisos originais.

| Arquivo público | Blob Git | SHA-256 |
|---|---|---|
| [Fonte](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/audio-kernel/dsp/msm-audio-event-notify.c) | `06b4d3eaa732976644fb8b992d44b3580792f87f` | `6f4b33fb5c1d62d06d0eb2493b686b56dfd925b36325c0c96b30638995c6b5f4` |
| [Cabeçalho](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/audio-kernel/include/dsp/msm-audio-event-notify.h) | `8c515e2d8a9e086d86e4840e7dacef99cbd9330c` | `dc29416d59889f8bad937312c2f6e0ead44ecf5dd96c85ee8cefd89b98c2028a` |

O [arquivo de entrada](../../drivers/q6_dlkm/q6_dlkm_main.c) foi escrito para reproduzir a inicialização e a saída vazias do binário original, SHA-256 `6d068960d7c7d87098ac1eefc87e4f27b3eaae1cf8e6150eb9c8f9defd75980d`. O Kbuild habilita as declarações do cabeçalho para o módulo isolado.

## English

The source and header were copied from the local original NX809J tree and checked against the pinned public revision above. Their GPL-2.0-only license and original notices are preserved. The entry-point wrapper was written to reproduce the empty initialization and exit of the reference binary. Kbuild enables the header declarations for the isolated module.

[Audit](../../validation/q6-dlkm-candidate.json) · [Export classes](../../validation/q6-dlkm-export-classes.json)
