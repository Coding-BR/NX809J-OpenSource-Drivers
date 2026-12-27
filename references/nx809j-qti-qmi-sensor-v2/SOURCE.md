# qti_qmi_sensor_v2 · Sources / Fontes

Original files retain their GPL notices. / Os arquivos preservam as licenças originais.

| Local file | Source | Git blob | SHA-256 |
|---|---|---|---|
| `qmi_sensors_v2.c` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/qmi_sensors_v2.c) | `e0779ed11c3ece19454e7547259f7fe3248119b3` | `29bb2baaf167080ece67d1fa1b1b5f3e54cab575661e49d26ba886b09eafdd24` |
| `qmi_sensors.h` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/qmi_sensors.h) | `c6c66fcac5af699b5ca6e6ad4c2977d8de24e036` | `a6149f75211e968bbbb3c68b25a3a869ec3349bd1498d34f667cbac8f430d6cf` |
| `thermal_sensor_service_v02.c` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/thermal_sensor_service_v02.c) | `1fc3fcaab2320115885e047ea39ca4d5bb08caad` | `dbc8b29b3cbc9b56b423182bc4168d24100cf7b43ced0c051db53886bb808dd1` |
| `thermal_sensor_service_v02.h` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/thermal_sensor_service_v02.h) | `ede9e9a2d0ff086d9b994e7d911d58343d51edab` | `75d8bb4cd4aece0faa59fceb530e85b35dfc10e09b4b706c764ed10ffa6d0c8a` |
| `thermal_zone_internal.h` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/thermal_zone_internal.h) | `7c38f3339b539e36438ef46e33d55d1218752d3f` | `55d366024ba99f0a44cf17745b9503c0a0da985fdb45f49c1e9fb7f2a6fb0f45` |
| `thermal_core.h` | [Public source](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/thermal/thermal_core.h) | `223e1975993e7d000903bf5940aa0c59d62b0eb4` | `c594ce51d8fe183899576f5b33415df83e14139ddbd434ba0776ea70cc98879e` |
| `thermal_netlink.h` | [Public source](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/thermal/thermal_netlink.h) | `075e9ae85f3d0884351e4c3244339a6614f79622` | `fcf463943558fec85a1be1091f09be0143d8dfb4a9b77c35af774d1bb689edf6` |
| `qmi.h` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/qmi.h) | `e0d8115a4b2c6394d4f2426eb05739862674aecf` | `04da25600622dd5a760cf130eb04a1361e18ada2c0de65ed98a288e5bc367033` |
| `thermal_thresholds.h` | [Public source](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/thermal/thermal_thresholds.h) | `cb372659a20d648e92d7800628d29f4343f4137b` | `4efa914e6be3f6166a79a7eed027889d96a91fd731b703323eb7f121d610c7e9` |
| `thermal_debugfs.h` | [Public source](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/thermal/thermal_debugfs.h) | `1c957ce2ec8fe32808f1584864dc2ca2b2cafa93` | `f2e9627aa8e09e671af13600c9b3047fe794364c4fc8ecc15150e7eb1c103a17` |

The candidate uses the prepared kernel thermal core layout and iterates the trip-specific cooling lists. The private layout is supported by the matching stock instructions and the public core header. The driver omits the unsupported hysteresis callback and four trailing sensor names absent from the original table. The platform remove callback uses the target kernel signature. The vendor QMI transaction header is retained.

O candidato usa a estrutura térmica do kernel preparado e percorre as listas de refrigeração de cada trip. A disposição privada é sustentada pelas instruções coincidentes e pelo cabeçalho público. O callback de histerese ausente no alvo e quatro nomes finais de sensores ausentes da tabela original foram removidos. O callback de remoção usa a assinatura do kernel alvo. O cabeçalho QMI do fornecedor foi mantido.

[Candidate / Candidato](../../drivers/qti-qmi-sensor-v2/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

Stock SHA-256 `0b29d631ce4c9f4d8446406cf4401e1009235507f95b603c024a3f60721ed9ad`.
