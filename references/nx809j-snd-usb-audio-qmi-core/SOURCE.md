# snd-usb-audio-qmi · Fontes / Sources

## Material utilizado / Material used

| Arquivo / File | Revisão e licença / Revision and license | SHA-256 |
|---|---|---|
| ELF original local `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/snd-usb-audio-qmi.ko` | NX809J Android 16, 6.12.23, GPL v2 nos metadados / in metadata | `28e40855dff54fe21629fcf415b9abc0ae0d6df54f204fec08c2d3b4ab285dd9` |
| [qc_audio_offload.c](https://android.googlesource.com/kernel/common/+/00599aee7ad08fe7b7013384c2bf67a042124cae/sound/usb/qcom/qc_audio_offload.c) · [cópia local / local copy](upstream/qc_audio_offload.c) | Android Common `00599aee7ad08fe7b7013384c2bf67a042124cae`, GPL-2.0 | `7c593a7b2fa0fd7c2ec29b48a19ed6e0ae32859fba8f7a41361d91dccedfa347` |
| [usb_audio_qmi_v01.c](https://android.googlesource.com/kernel/common/+/00599aee7ad08fe7b7013384c2bf67a042124cae/sound/usb/qcom/usb_audio_qmi_v01.c) · [cópia / copy](../../drivers/snd-usb-audio-qmi-core/usb_audio_qmi_v01.c) | Mesmo commit, GPL-2.0 / Same commit, GPL-2.0 | `af317c92fc1fab57d90297c067486301930df8cf525d2f9c4429e3918e1b482c` |
| [usb_audio_qmi_v01.h](https://android.googlesource.com/kernel/common/+/00599aee7ad08fe7b7013384c2bf67a042124cae/sound/usb/qcom/usb_audio_qmi_v01.h) · [cópia / copy](../../drivers/snd-usb-audio-qmi-core/usb_audio_qmi_v01.h) | Mesmo commit, GPL-2.0 / Same commit, GPL-2.0 | `3754f80fe56bdfd73c90ffe483d5bca8dea596300d03b4376b6c388fea285029` |
| [Código local / Local code](../../drivers/snd-usb-audio-qmi-core/snd_usb_audio_qmi_core.c) | Adaptação da base Qualcomm e análise do ELF, GPL-2.0-only / Qualcomm base adapted using ELF analysis | `d6e7980617a9b9a28faf02e56a9c159d386ebbbc32b68e989288552a3f534695` |

A base pública tem diferenças de integração e não é a árvore original da Nubia. Os descritores QMI foram copiados sem alterações e comparados recursivamente com o ELF. A lógica das rotinas selecionadas foi adaptada com base na desmontagem e no Ghidra via REA, evidência `ev_bbbcb0de7ca9969527131129da1be633bfaec463af07336c6ea0d39f11c4b293`. O pseudocódigo é uma interpretação do binário. / The public base differs in integration and is not the original Nubia tree. QMI descriptors were copied unchanged and compared recursively against the ELF. Selected routines were adapted using disassembly and Ghidra analysis through REA.

## Referência consultada / Reference reviewed

[Makefile](https://android.googlesource.com/kernel/common/+/00599aee7ad08fe7b7013384c2bf67a042124cae/sound/usb/qcom/Makefile) · [cópia / copy](upstream/Makefile), mesmo commit / same commit, sem SPDX no arquivo / no file SPDX, SHA-256 `19860b6bf0d126b69916dac09c3b5203f3a3312ac0eb4ef8ce5a793408188a52`. A composição upstream inclui `mixer_usb_offload.o`, que não foi incorporado. / The upstream build includes `mixer_usb_offload.o`, which was not incorporated.

[usb_audio_qmi_svc.c](https://android.googlesource.com/kernel/msm/+/a146b61be94fa822b4ee5eabca828014917a82d1/sound/usb/usb_audio_qmi_svc.c) · [cópia / copy](upstream/usb_audio_qmi_svc_legacy.c), commit `a146b61be94fa822b4ee5eabca828014917a82d1`, GPL-2.0-only, SHA-256 `fe54cce9665f37de3e0b5f03cff72bfa2a401aed28ecf68281bb1856bb54bab5`. Consultada para conferir propriedades de plataforma e sequência de inicialização. Usa uma API QMI antiga e não foi incorporada diretamente. / Reviewed for platform properties and initialization order. It uses an older QMI API and was not copied into the candidate.

[ipc_logging.h](https://android.googlesource.com/kernel/msm/+/3242618979ee08bc3b7fdac5d3950f7d702be0cd/include/linux/ipc_logging.h) · [cópia / copy](upstream/ipc_logging.h), commit `3242618979ee08bc3b7fdac5d3950f7d702be0cd`, GPL-2.0-only, SHA-256 `c95374cb04dc42dc2b9c1d11a24fac62dee8c7362c82c1d4f7c8637b1b83cff9`. Consultado para as assinaturas de criação e destruição do log IPC usadas na candidata. / Reviewed for the IPC log create and destroy signatures used by the candidate.

## Cabeçalhos locais de compilação / Local build headers

Árvore local `/tmp/nx809j-full-build.4aQEXq/kernel`, Linux 6.12.23 preparado. O commit exato da árvore não foi estabelecido. / Prepared local Linux 6.12.23 tree. Its exact commit was not established.

| Caminho relativo / Relative path | Licença / License | SHA-256 |
|---|---|---|
| `sound/usb/card.h` | GPL-2.0 | `69d4b74fdba28e6dc9b58ae732dabc2324605e50ce93d6a05fa618919927903a` |
| `sound/usb/usbaudio.h` | GPL-2.0-or-later | `286905332f904c674fb89efd3897fb025247a9317a91f7eedbd708f63f3cab8a` |
| `sound/usb/pcm.h` | GPL-2.0 | `a9794fcd8a5de72f4811b7eacaf0310d1565df3c094666a979f6766733516aff` |
| `sound/usb/power.h` | GPL-2.0 | `d0dad30f209c6498701d7bde2d4a198c529fc3e86f95993e8e5317f608ab961c` |
| `sound/usb/endpoint.h` | GPL-2.0 | `4b4d5236e893c4745581779917f3fcc3852483d7494fee672ceb8a086088d7da` |
| `include/linux/soc/qcom/qmi.h` | GPL-2.0 | `688f94ee0c076edd5dad6a6d3d5f988fda10d8b12922df711252ad9844566854` |
| `include/linux/usb/xhci-sideband.h` | GPL-2.0 | `d81386cd9e55163813a7fd78d31c3cb07d06bd16defca930abdd24a884a9ea47` |

[Resultados / Results](../../docs/snd-usb-audio-qmi-core-review.md)

## Provedores e cabeçalhos adicionais / Additional providers and headers

O ELF local `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/qmi_helpers.ko` fornece os símbolos QMI conferidos por CRC, SHA-256 `05cfee16fadf0335645b5fc3346782f6c8924eeffb9350301aa45e4834946bff`. A dependência `qcom_ipc_logging` foi atribuída aos dois símbolos de criação e destruição do log por inferência a partir de `modinfo` do original. Não foi localizado o ELF do provedor para confirmação direta. / The local QMI helper ELF supplies the CRC-checked QMI symbols. IPC logging ownership is inferred from stock module metadata and its provider ELF was not available for direct confirmation.

Árvore local preparada `/tmp/nx809j-full-build.4aQEXq/kernel`, revisão exata não estabelecida / Prepared local tree, exact revision unknown.

| Caminho / Path | Licença / License | SHA-256 |
|---|---|---|
| `include/linux/usb/audio.h` | GPL-2.0 | `c87cd03af9f41ea4f8d06c452bb16a27970b50d675cebcdd6dbe37fe3a8fadb8` |
| `include/linux/usb/audio-v3.h` | GPL-2.0-or-later | `ca4967a7d8ad7494fbe9d5237c445018dba1194ac057ad451585799bbb521b95` |
| `include/uapi/linux/usb/audio.h` | GPL-2.0 with Linux-syscall-note | `d00a53ba5f0e75e485d7642bfc9a6a3d355429878804d6818aff217fe9508a2e` |
| `include/linux/unaligned.h` | GPL-2.0 | `877cc68addf72f84834a7da87c09fc54b86cb383d6a3d93f2a97a16e751458ce` |
| `include/linux/dma-mapping.h` | GPL-2.0 | `d959f22cd8a2105585bed0bb8e482299acb9f7a0a859c1b4678cdd234f648221` |
| `include/linux/dma-map-ops.h` | GPL-2.0 | `adc11293323319cf9e82a177b3a32ae38741d57665b67a3745113ab5906c9c3f` |
| `include/linux/of.h` | GPL-2.0-or-later | `0327bce1706869299f93cde91fe48573c694de9db41548a8360fe3952cf2abbc` |
