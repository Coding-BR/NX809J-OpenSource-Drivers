# mhi_dev_satellite · Sources / Fontes

Public source files retain their original GPL-2.0-only notices. / Os arquivos públicos preservam as licenças originais.

| Local file | Source | Git blob | SHA-256 |
|---|---|---|---|
| `mhi_satellite.c` | [drivers/bus/mhi/devices/mhi_satellite.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/bus/mhi/devices/mhi_satellite.c) | `2c0acb35a9830345f986243e9c4b350bc4225a2b` | `ed4d4d1af3e47237490dd9f12e95875a2c375db7df720d1e8ff8d940df9df2dc` |
| `mhi.h` | [include/linux/mhi.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/mhi.h) | `2842f1391a7810199958bd5dad02a1fd619dfd4b` | `cad6051e3c1fd3fdc5431bb8027ef273b59297669f97ccc680a3772e0882bc50` |
| `mhi_misc.h` | [include/linux/mhi_misc.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/mhi_misc.h) | `1b1c82e66f731c81346f22ba7e4b787df6f2c76d` | `7c379f95aaf129dae35c13d58cd1ad96efd59cb1d20663b0dfab40793a28050c` |
| `ipc_logging.h` | [include/linux/ipc_logging.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/ipc_logging.h) | `1f2ce20f1992077f3cbde44b4e178e4920c67bd1` | `bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72` |
| `mhi_satellite_peridot.c` | [drivers/bus/mhi/devices/mhi_satellite.c](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/drivers/bus/mhi/devices/mhi_satellite.c) | `c7df2758697c4e8854509a6510f52d53831ce5f0` | `61d736669084dce65a9dcb107074203c83c03afba68640113a437fd7d4ac71e0` |

The candidate uses the Crisp driver, the Peridot completion handling and a target-specific controller header. Stock instruction offsets indicate a controller device pointer at 0x10 and timeout at 0x148. The added leading pointer and omitted 64-byte OEM hash array model those offsets. The leading field name and unused fields are not independently verified. Only the fields used by this driver were compared.

O candidato usa o driver Crisp, o tratamento de conclusão do Peridot e um cabeçalho ajustado ao alvo. As instruções originais indicam o ponteiro do dispositivo em 0x10 e o timeout em 0x148. O ponteiro inicial acrescentado e a remoção do vetor OEM de 64 bytes reproduzem esses offsets. O nome do primeiro campo e os campos não usados não foram verificados independentemente. A comparação cobre os campos usados pelo driver.

[Candidate / Candidato](../../drivers/mhi-dev-satellite/) · [Patch](changes.patch) · [Symbol map](symbol-map.json). The additional Peridot DMA unmap was deliberately excluded because it is absent from the stock behavior. / O unmap DMA adicional do Peridot foi excluído porque não consta no original.

Stock SHA-256 `7aa5c80fb91c8e73b200e1729e99b42b28c009d6d675a9a04f42821ff75b03be`.
