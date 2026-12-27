# qti_qmi_cdev · Sources / Fontes

Public Qualcomm source at [Crisp e3790eee](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/tree/e3790eee85fb8ebee9df53b6fe198980b5a76467). Files retain their GPL-2.0-only notices.

| Local file | Public path | Git blob | SHA-256 |
|---|---|---|---|
| `qmi_cooling.c` | [drivers/thermal/qcom/qmi_cooling.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/qmi_cooling.c) | `5b44a7bcb9fee0af4fe93a7e5675585b1fa3df9a` | `a3136fa2e9d1b5842b3a062591ed3ac33d2da5971836a5ea1b97bc81c8be1bb9` |
| `qmi-target.h` | [include/linux/soc/qcom/qmi.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/qmi.h) | `e0d8115a4b2c6394d4f2426eb05739862674aecf` | `04da25600622dd5a760cf130eb04a1361e18ada2c0de65ed98a288e5bc367033` |
| service C | [thermal_mitigation_device_service_v01.c](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/thermal_mitigation_device_service_v01.c) | `192bc449e61b215f853083d81682496b6e9fc9aa` | `f4030b467dec34bc18af1b0649a37c6689ffd535d001d2049459376a04cf342c` |
| service header | [thermal_mitigation_device_service_v01.h](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/thermal_mitigation_device_service_v01.h) | `62a89c20171640447676dfa10d624ab816d4241f` | `c6fe815bb53b676d406f046461db255d786ac5fb43cea99f4dc977b9e0ad7e5d` |

The candidate adapts the platform remove callback, uses the vendor QMI transaction layout, restores two device names observed in the stock table and preserves the observed informational log. [Code](../../drivers/qti-qmi-cdev/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

O candidato adapta a remoção, usa a estrutura de transação QMI do fornecedor, recupera dois nomes da tabela original e preserva o registro informativo observado.

Stock SHA-256 `70f330a49a9e9e1a43792e3cde135e122748c02d2b7d70ecb0d3c83b1dd1d591`.
