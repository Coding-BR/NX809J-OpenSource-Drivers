# mhi_dev_uci · Sources / Fontes

Public Qualcomm sources at [Crisp e3790eee](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/tree/e3790eee85fb8ebee9df53b6fe198980b5a76467), GPL-2.0 or GPL-2.0-only as marked in each file.

| Local file | Public path | Git blob | SHA-256 |
|---|---|---|---|
| `mhi_uci.c` | [drivers/bus/mhi/devices/mhi_uci.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/bus/mhi/devices/mhi_uci.c) | `fe0844cbb4a75f831ebf66df1ce56e1a0c1eb797` | `f325efc8adeba31d187f4c9b5ec7fa17e788500898fd88175c19107bd0ac3352` |
| `mhi-target.h` | [include/linux/mhi.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/mhi.h) | `2842f1391a7810199958bd5dad02a1fd619dfd4b` | `cad6051e3c1fd3fdc5431bb8027ef273b59297669f97ccc680a3772e0882bc50` |
| `mhi_misc.h` | [include/linux/mhi_misc.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/mhi_misc.h) | `1b1c82e66f731c81346f22ba7e4b787df6f2c76d` | `7c379f95aaf129dae35c13d58cd1ad96efd59cb1d20663b0dfab40793a28050c` |
| `ipc_logging.h` | [include/linux/ipc_logging.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/ipc_logging.h) | `1f2ce20f1992077f3cbde44b4e178e4920c67bd1` | `bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72` |

The public MHI header includes vendor fields absent from the prepared common kernel. The candidate uses it locally as `mhi-target.h`, includes the device table declaration, and adds Coding-BR metadata. Both vendor declarations are enabled for the standalone build. [Code](../../drivers/mhi-dev-uci/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

O cabeçalho MHI público contém campos do fornecedor ausentes na árvore comum preparada. O candidato o utiliza localmente e adiciona a declaração da tabela de dispositivos e os metadados Coding-BR.

Stock SHA-256 `ca615ea688910694836e179e36e9fde7a32bdf4ee433b21a2405429f681d947b`.
