# QCACLD3 152V · fontes consultadas

Referência pública de comparação, não incorporada à candidata. A revisão é
`f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322` do projeto LineageOS.
Os arquivos mantêm avisos permissivos do tipo ISC. Os hashes públicos foram
calculados durante a consulta. Os arquivos remotos não foram copiados ao repositório.
Os hashes locais e as diferenças estão no [relatório](../../validation/qcacld3-public-152v-source-comparison.json).
A base utilizada para compilar continua sendo a [OnePlus 137C](../oneplus-sm8850-qcacld3-137c/SOURCE.md).

| Arquivo consultado | SHA-256 público | Caminho da base local |
| --- | --- | --- |
| [components/dp/core/src/wlan_dp_main.c](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_main.c) | `59c84ad041839caffbdf56bf6e6d70c719316abc24a4d3592e08c129a040eb1e` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_main.c` |
| [components/dp/core/src/wlan_dp_rx_fst.c](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_rx_fst.c) | `8d03e629f6c5e4ffa3ff5a24c88a09569d74b2f5baab0a0e32be2ee08000a401` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_rx_fst.c` |
| [components/dp/core/src/wlan_dp_fisa_rx.c](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_fisa_rx.c) | `3046ae711a6d981d472a627f7dc37c21bf5ae7d3e3d36c36f53f02e2ed315b76` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_fisa_rx.c` |
| [components/dp/core/src/wlan_dp_bus_bandwidth.c](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_bus_bandwidth.c) | `0a49d07a62eba035ab38f5af3a5812cf519452366c6d2353a61b828335bd7231` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_bus_bandwidth.c` |
| [core/hdd/src/wlan_hdd_cfg80211.c](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/core/hdd/src/wlan_hdd_cfg80211.c) | `81a123621937305763b2ed254d088616f931d9f5f5fa0930befde7bbf90d5f8b` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/core/hdd/src/wlan_hdd_cfg80211.c` |
| [components/dp/core/inc/wlan_dp_priv.h](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/components/dp/core/inc/wlan_dp_priv.h) | `2f80052d591783bd0db5c9e67e2a40f36ac595e3c133a42ac8e4117ec406909a` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/inc/wlan_dp_priv.h` |
| [core/mac/inc/qwlan_version.h](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0/core/mac/inc/qwlan_version.h) | `c13eb1536cf43e282ba596be7ffc195f7a06ffe1afbc70338d33630c9c508f49` | `.build/wifi-qca-testmode-review/source/vendor/qcom/opensource/wlan/qcacld-3.0/core/mac/inc/qwlan_version.h` |

## Consulta adicional Oppo

O cabeçalho foi consultado somente para conferir a origem do layout.
[Oppo SM8850, revisão 9c00d760](https://raw.githubusercontent.com/oppo-source/android_kernel_modules_and_devicetree_oppo_sm8850/9c00d76025550b3e60b25ea1e210cf3160540f6c/vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/inc/wlan_dp_priv.h)
tem SHA-256 `7172946bcd1b47be25569c2c8f1058cbd2db63beb38d6b48f8fb78ec091b0df8`,
igual ao cabeçalho local OnePlus consultado. O aviso é permissivo do tipo ISC.
O caminho local correspondente é o mesmo da tabela, em
`components/dp/core/inc/wlan_dp_priv.h`. Nenhum código Oppo foi incorporado.
