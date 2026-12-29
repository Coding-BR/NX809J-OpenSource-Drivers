# QCACLD3 MiCode 137C · fonte experimental

Fonte pública [MiCode/vendor_qcom_opensource_wlan](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0), revisão `36df473046706a5259942e1bf7222108dbbb860f`.
O cabeçalho de versão declara `5.2.1.137C`. Os arquivos abaixo conservam
o aviso permissivo da Qualcomm nos próprios arquivos. Os hashes foram
calculados sobre os bytes obtidos da revisão fixada.

| Arquivo | SHA-256 |
| --- | --- |
| [components/dp/core/inc/wlan_dp_priv.h](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/inc/wlan_dp_priv.h) | `9c35924b0f69e56e2d33ef2a7216c851c62c2fb3ef9d6f6234d4873e55abc6d7` |
| [components/dp/core/src/wlan_dp_stc.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/src/wlan_dp_stc.c) | `704efbaeb7f4a20d5a9e7c92b92de58d3d4d723b3d9d0f173f88255106041e4c` |
| [components/dp/core/src/wlan_dp_rx_fst.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/src/wlan_dp_rx_fst.c) | `4809714ea776dca082ebcf8caaa72092cfdd2c3aed66577ade1336e993e8c380` |
| [components/dp/core/src/wlan_dp_fisa_rx.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/src/wlan_dp_fisa_rx.c) | `e6ea935196ea124fd8904706b0ea564d508d5d74aae32d8ad1e369a01f6575cb` |
| [components/dp/core/src/wlan_dp_main.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/src/wlan_dp_main.c) | `bba5839efdac50c4ed3bb40bf62e50a4830000316f509bbdb520a40789c434f7` |
| [components/dp/dispatcher/inc/wlan_dp_cfg.h](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/dispatcher/inc/wlan_dp_cfg.h) | `d6bd27a44207a8ee90d49fc470f1a406ce7357c6c37b4a61cbce46382d5f4dc1` |
| [core/mac/inc/qwlan_version.h](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/core/mac/inc/qwlan_version.h) | `209d776adf8f3274cbafa95e2ad945f42d8597ab44e469b9dc7011f8681cb091` |
| [components/dp/core/src/wlan_dp_nud_tracking.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/src/wlan_dp_nud_tracking.c) | `a0d25142477e8c2967fdfb3b91246edc4d47f75c01ad4c3e1c9e6a48eaf2d5cd` |
| [components/dp/core/src/wlan_dp_nud_tracking.h](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/core/src/wlan_dp_nud_tracking.h) | `6f96bfff80bb8746da5e2277e8136998dc39d7618d4192506c4c7644c073f3a3` |
| [components/dp/dispatcher/src/wlan_dp_ucfg_api.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qcacld-3.0/components/dp/dispatcher/src/wlan_dp_ucfg_api.c) | `747937e4965dec757301e90dd93b3a1c68deb83640f68648d92f969df1ad691b` |

Os arquivos de rastreamento NUD foram consultados e coincidem com a base local.

A [primeira variante](../nx809j-qcacld3/micode-dp-layout-with-nud-diagnostic.patch)
incluiu seis arquivos. A inclusão da chave NUD deslocou os índices de
configuração em quatro bytes em relação ao original, causando falhas nos
testes de FISA e STC. A revisão abaixo preserva a ordem de configuração da base.

A [variante experimental](../nx809j-qcacld3/micode-dp-layout-experimental.patch)
aplica quatro arquivos à base OnePlus usada na candidata. O cabeçalho e o
código de FISA/STC vêm da referência MiCode. Os arquivos de configuração e
inicialização NUD permanecem na base OnePlus.
O cabeçalho de versão foi consultado e não alterado. O patch integra a candidata experimental preferida para análise offline. A correspondência de versão não identifica
esta árvore como a fonte exata da ZTE.

Também foi consultado
[qca-wifi-host-cmn/umac/mlme/connection_mgr/core/src/wlan_cm_bss_scoring.c](https://raw.githubusercontent.com/MiCode/vendor_qcom_opensource_wlan/36df473046706a5259942e1bf7222108dbbb860f/qca-wifi-host-cmn/umac/mlme/connection_mgr/core/src/wlan_cm_bss_scoring.c).
O SHA-256 é `4f46bb40bf7dfec094b4aabcda42c1cb0c8477fbf5cecebd491e32c0e9f94648`.
A variante MiCode consulta uma configuração adicional de criptografia EHT
que não aparece nas chamadas diretas da função ZTE analisada. Essa alteração
não foi incorporada.

Os arquivos consultados contêm o aviso permissivo ISC da Qualcomm.

O arquivo de pré-alocação foi consultado como comparação. A repetição
observada no original ZTE não aparece nessa referência. O
[patch de repetição](../nx809j-qcacld3/prealloc-retry.patch) foi inferido
da desmontagem do módulo original e conferido com emulação de chamadas.
