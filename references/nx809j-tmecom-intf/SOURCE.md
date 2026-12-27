# TMECom · Fontes / Sources

## Português

Os quatro arquivos do driver foram copiados da árvore original local do NX809J e conferidos byte a byte com a revisão pública indicada. Todos preservam os avisos e a licença GPL-2.0-only.

| Arquivo público | Blob Git | SHA-256 |
|---|---|---|
| [tmecom/tmecom.c](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/tmecom/tmecom.c) | `b06d6a4feb01f97a925820d88618f6127b3d6d63` | `ee7a7766d4310c6a5e5a50cfb16f76cf2f9e69cbe6f6d27fa210917f20664da8` |
| [tmecom/tmecom.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/tmecom/tmecom.h) | `dcf80f501a193b3d278cc5184122f5d57569e5d9` | `40b785e10c8af9bee58aecd46e0f6a47b16ee5315cd4329e5e80047e0f03b3d0` |
| [tmecom/tmelog.c](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/tmecom/tmelog.c) | `cf16b8aba0ea6f99a87770082614ad9e755996ba` | `a4eff5db9f89fe450e75eb03905a71e3c146901778ccbe2e334d3526dd0665c9` |
| [include/linux/tmelog.h](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/securemsm-kernel/include/linux/tmelog.h) | `7ad5ea2be340f19d351ffb9c8a60c445d97984c8` | `b74fa6020eb2def56e2b694d201a2b7ce6aa9d82191f1ed9ed66a44243dc8d31` |

O [cabeçalho QMP](../../drivers/tmecom_intf_dlkm/include/linux/mailbox/qmp.h) ausente na árvore original foi obtido do [Android MSM](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/include/linux/mailbox/qmp.h). A revisão fixa é `67e8fd9e7d595f3edbf9a28fc380b083b1cc2953`, licença GPL-2.0-only, blob `1f681e321a6b661403ec28a52506b318769cd9d1` e SHA-256 `e5930d839e715770a48aea7966f4cf4b2682b17b4d13852a72c57ff8503410cc`. A estrutura `qmp_pkt` foi conferida pela comparação binária.

O [Makefile](../../drivers/tmecom_intf_dlkm/Makefile) local habilita QMP para a compilação isolada.

## English

The four driver files were copied from the local original NX809J tree and checked byte for byte against the pinned public revision. The QMP header was obtained from the pinned Android MSM revision. All files retain their GPL-2.0-only notices. The isolated Makefile enables QMP.

[Reconstruction and evidence](../../docs/tmecom-intf-reconstruction.md)
