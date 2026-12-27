# qrtr-smd · Sources / Fontes

## Used / Usadas

All files below come from [Crisp-los/android_kernel_xiaomi_sm8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/tree/e3790eee85fb8ebee9df53b6fe198980b5a76467), commit `e3790eee85fb8ebee9df53b6fe198980b5a76467`. The paths and hashes identify the unmodified upstream files.

| Upstream file | Local file | License | SHA-256 |
|---|---|---|---|
| [net/qrtr/smd.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/net/qrtr/smd.c) | `references/nx809j-qrtr-smd/smd.c` | GPL-2.0-only | `e5474638e17edcdae3a8fbd953e1f5a957ad471ecb3c33855facaee40f46ee0f` |
| [net/qrtr/qrtr.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/net/qrtr/qrtr.h) | `drivers/qrtr_smd/qrtr.h` | GPL-2.0 | `ba009559bc4cbe6974da83779dfb646ec14af0b6efb0e6f2df15595248678c07` |
| [include/linux/rpmsg/qcom_glink.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/rpmsg/qcom_glink.h) | `drivers/qrtr_smd/qcom_glink_vendor.h` | GPL-2.0 | `0f71c0eb7da85a054e3cfa2d8a7bfb019b8a0d10601d3f49194d251e54140170` |
| [net/qrtr/af_qrtr.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/net/qrtr/af_qrtr.c) | `struct qrtr_node` excerpt in `references/nx809j-qrtr-smd/abi-probe/qrtr_abi_probe.c` | GPL-2.0-only | `f842213bf176fdc397eba1a937147899b7fb59153640594f8b6b15fa145360fa` |

The driver changes the glink include to the local header name and adds Coding-BR metadata. [Patch](changes.patch). The build enables `CONFIG_RPMSG_QCOM_GLINK_SMEM_MODULE` for the candidate only. The probe is a standalone type experiment and must never be loaded.

O driver usa o cabeçalho glink local e acrescenta metadados Coding-BR. O build habilita a opção de glink somente nesta unidade. A sondagem é um experimento de tipos e não deve ser carregada.

## Reviewed / Consultadas

[LineageOS QRTR](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/net/qrtr/smd.c) at `72e3d31ff9df3fab362070468bb2d15961610fb5` matched the selected source. [Peridot](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/net/qrtr/smd.c) at `062233df735dd3db2e20aea2f7d3f87c0b1ffde2` differed in threading and logging. The [older Android MSM source](https://android.googlesource.com/kernel/msm/+/c2aee3401467314b48882a22d71906f380a5c17a/net/qrtr/smd.c) lacked the no-wake service list. All are GPL-2.0-only.

The local stock module has SHA-256 `ffb1f9aab9149a38b8a96c250b88c12dd92073aeedde66f6f80f222e5ba9db2c`. The diagnostic table supplied the candidate import CRCs. The separate probe does not establish the live provider ABI.

## Provedores compilados para comparação / Providers compiled for comparison

| Fonte / Source | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| [Crisp af_qrtr.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/net/qrtr/af_qrtr.c) · [local](provider/af_qrtr_crisp.c) | `e3790eee85fb8ebee9df53b6fe198980b5a76467` | GPL-2.0-only | `f842213bf176fdc397eba1a937147899b7fb59153640594f8b6b15fa145360fa` |
| [LineageOS af_qrtr.c](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/net/qrtr/af_qrtr.c) · [local](provider/af_qrtr_lineage.c) | `72e3d31ff9df3fab362070468bb2d15961610fb5` | GPL-2.0-only | `a1b94ea3878231dfbd99e95fb00b2d5c44ffc869dad871b4e8a36da4cf6bfa57` |
| [Crisp UAPI qrtr.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/uapi/linux/qrtr.h) · [local](provider/qrtr_uapi.h) | `e3790eee85fb8ebee9df53b6fe198980b5a76467` | GPL-2.0 com Linux-syscall-note | `ad1d6267d93df023b150e02357382646a14e44c7a2f651581de5e34e01965cb5` |

Os provedores foram compilados apenas para gerar CRCs. As duas fontes produziram o mesmo resultado e só `qrtr_print_wakeup_reason` coincidiu entre os quatro símbolos comparados. O [relatório](../../validation/qrtr-smd-full-provider-comparison.json) registra as diferenças. A compilação usa o cabeçalho QRTR local, o [cabeçalho de IPC logging](../../drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h) e valores de compilação provisórios para o ID e o tempo de despertar. Há importações não resolvidas. Os módulos de sondagem não devem ser carregados.

The two full provider builds produced the same CRCs. One of four compared symbols matched. The probe uses diagnostic values for the node ID and wakeup timeout and has unresolved imports. Never load the probe modules.
