# Fontes WLAN QMI / WLAN QMI sources

Fonte usada / Source used

| Arquivo / File | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `wlan_firmware_service_v01.c` | [SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/wlan/platform/cnss_utils/wlan_firmware_service_v01.c) | `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5` | GPL-2.0-only | `222ab3dc8fb0330bd83be1ef757e5db828dee042` | `dae24f76c0e84b59f35c3c16d4e6d556691ead9556305883917545f7056fe07c` |
| `wlan_firmware_service_v01.h` | [SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/wlan/platform/cnss_utils/wlan_firmware_service_v01.h) | `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5` | GPL-2.0-only | `83d05175a4f9423a211a8dd88e1d68c2a5d093e1` | `c7c98fd6897a482590bc41fea2daf9ce0058f1f67c27a29e6e049d1f5834a422` |
| `device_management_service_v01.c` | [SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/wlan/platform/cnss_utils/device_management_service_v01.c) | `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5` | GPL-2.0-only | `729615f77ab57c98d93741fcbcb2dd5c47943790` | `d34c011d7e361a48eba5268235cffd0c52af954a1cc5a13a705d349fa84f014c` |
| `device_management_service_v01.h` | [SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/wlan/platform/cnss_utils/device_management_service_v01.h) | `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5` | GPL-2.0-only | `c89c1046f2aff23edaa9ee8616a883b8879008ac` | `ac37311cdde6a82beba372c5b49300c7eb339e6fce1275e81a7d80c4d99d3c68` |
| `ip_multimedia_subsystem_private_service_v01.c` | [SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/wlan/platform/cnss_utils/ip_multimedia_subsystem_private_service_v01.c) | `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5` | GPL-2.0-only | `21b3b3eded6d61b6617209a302fd966c0a3bd7d2` | `6c811c44179d8a8d85781cc444aaa34280624ff4d9a99aee4472d5d58b03615d` |
| `ip_multimedia_subsystem_private_service_v01.h` | [SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750-modules/blob/19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5/qcom/opensource/wlan/platform/cnss_utils/ip_multimedia_subsystem_private_service_v01.h) | `19aa9e83f713c75d3eac7dcf101ea6acf03fa2f5` | GPL-2.0-only | `f81cd646f2b63dfac660a9be626dd8dd7ac2010d` | `eba383d49d565b47c3f272abf41c2777bc324b85340e62b6e3c6e168f2534e82` |

A adaptação remove cinco descritores ausentes e os TLVs finais adicionais de quatro tabelas, com os campos correspondentes nos cabeçalhos. As tabelas foram comparadas por símbolo e as relocações foram verificadas. Os limites máximos de mensagem dos cabeçalhos públicos permanecem conservados e não foram validados como constantes originais. / The adaptation removes five absent descriptors and trailing extra TLVs from four tables, along with their corresponding header fields. Named data and relocations were compared. Public header maximum-message constants remain unchanged and have not been established as the original constants.

Para reproduzir a adaptação / To reproduce the adaptation

~~~sh
python3 tools/adapt_wlan_firmware.py /path/to/cnss_utils /path/to/new-output
~~~
