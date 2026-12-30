# Drivers restantes mais difíceis / Hardest remaining drivers

## Português

Coleta somente de leitura em 30/12/2026, por volta de 03:53 UTC. O [painel](../inventory/device-status.md) tinha 263 módulos Coding-BR ativos, 39 originais ativos, dois Coding-BR instalados sem carregamento e um arquivo não listado em `/proc/modules`. Os hashes de todos os arquivos no aparelho coincidiram com a coleta publicada. Os 39 originais continuam ativos. Ter uma candidata local não significa equivalência ou instalação.

A ordem abaixo estima o esforço de reconstrução e validação. Foram considerados a quantidade de símbolos de função no ELF, dependências, diferenças já documentadas e necessidade de hardware. Símbolos podem incluir aliases e funções geradas. As contagens não equivalem a funções únicas. Os arquivos originais foram conferidos contra o SHA-256 do inventário e da coleta do aparelho.

### Maior volume de código

| Ordem | Módulo | Símbolos de função | Dificuldade principal |
|---:|---|---:|---|
| 1 | `msm_drm` | 3.902 | DRM, tela, DisplayPort, SMMU e integração de painéis |
| 2 | `camera` | 2.974 | Pipeline de câmera, sincronização, memória e vários componentes |
| 3 | `msm_kgsl` | 2.715 | GPU, memória, escalonamento e energia |
| 4 | `ipam` | 1.885 | IPA, transporte e interfaces de rede |
| 5 | `cfg80211` | 1.712 | ABI compartilhada do Wi-Fi e integração com os drivers |
| 6 | `mac80211` | 1.625 | MAC 802.11, tabelas, callbacks e layouts internos |
| 7 | `msm_video` | 918 | Codec, buffers, firmware e energia |
| 8 | `msm-eva` | 491 | Processamento de vídeo/visão e serviços do subsistema |
| 9 | `zte_tpd` | 368 | Toque, SPI, interrupções e estruturas privadas |
| 10 | `frpc-adsprpc` | 225 | Comunicação RPC com DSP e memória compartilhada |

### Menor volume com integração ou risco elevados

| Módulo | Símbolos de função | Dificuldade principal |
|---|---:|---|
| `drm_display_helper` | 219 | Infraestrutura compartilhada de vídeo |
| `mhi` | 217 | Transporte de dispositivos, dependências e energia |
| `synx-driver` | 216 | Sincronização entre subsistemas |
| `pci-msm-drv` | 179 | PCIe, interrupções e retomada |
| `dwc3-msm` | 129 | USB, energia e recuperação por conexão |
| `qti_battery_charger` | 127 | Carga e comunicação com o controlador |
| `smcinvoke_dlkm` | 103 | Integração com serviços de execução segura |
| `hdcp_qseecom_dlkm` | 78 | Caminho de vídeo protegido |
| `qcom_q6v5` | 22 | Coordenação de processadores remotos e dependências |
| `repeater-qti-pmic-eusb2` | 19 | USB e alimentação; recuperação independente do USB exigida |
| `awp1921` | 21 | Bomba/controle associado à carga, temporização e hardware |
| `st54jese` | 23 | Elemento seguro SPI e sequências de energia |

Alguns já têm candidatas parciais. Consulte as revisões de [Wi-Fi](wireless-stack-review.md), [MHI](mhi-wifi-review.md), [PCIe](pci-msm-drv-review.md), [Q6V5](qcom-q6v5-source-abi.md), [toque](zte-tpd-reconstruction.md), [AWP1921](awp1921-review.md) e [ST54JESE](st54jese-review.md). O ensaio do repetidor eUSB2 foi interrompido porque a recuperação persistente no TWRP estava inacessível.

`icnss2` e `ipclite_test` estão instalados e não carregados na coleta. `fp_goodix` não aparece em `/proc/modules`. A ausência nessa lista não prova que um módulo precise ser reconstruído novamente.

**Caminho sugerido.** Para reduzir risco, continuar pelas candidatas parciais com revisão offline e recuperação verificável. Para os maiores conjuntos, dividir por componente e validar as interfaces entre módulos. Tela, câmera, GPU, Wi-Fi, carga e USB exigem testes físicos específicos antes de declarar equivalência.

## English

The read-only device check found 263 active Coding-BR modules, 39 active originals, two installed but unloaded Coding-BR modules and one unlisted file. All device file hashes matched the published snapshot. The tables rank reconstruction effort using ELF function-symbol counts, dependencies, documented differences and hardware validation needs. Symbol counts can include aliases and generated functions. They are not unique function counts. Local candidates remain partial until validated. The [device dashboard](../inventory/device-status.md) and [offline progress index](../inventory/offline-progress.csv) track individual states.
