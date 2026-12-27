# qti_dynamic_hw_trip · Fontes / Sources

## Português

O [candidato](../../drivers/qti_dynamic_hw_trip/) foi escrito a partir da análise do módulo original NX809J, SHA-256 `56b0bbd669d5648d4c251853d6917ed09d23187de0d4ab88ea5ccdb7b50d24b5`. A análise usou Ghidra via REA, símbolos ELF, relocações e instruções ARM64. Não foi localizado um fonte público correspondente nas consultas realizadas. O candidato declara GPL-2.0-only.

O layout privado foi inferido pelos acessos aos campos. O dispositivo SCMI fica em `0x18`, o dispositivo Linux em `0x20`, os callbacks em `0x28`, o handle em `0x30`, a zona térmica em `0x38`, o cluster em `0x40` e o contexto de log em `0x48`. Os tipos dos callbacks do protocolo de fornecedor foram inferidos dos registradores e dos identificadores KCFI `43a31ae8` e `678af2b7`. A coincidência dos identificadores não prova os tipos de origem nem o comportamento do firmware.

O cabeçalho [ipc_logging.h](../../drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h) vem de [Crisp-los](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/ipc_logging.h), revisão `e3790eee85fb8ebee9df53b6fe198980b5a76467`, blob `1f2ce20f1992077f3cbde44b4e178e4920c67bd1`, SHA-256 `bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72`. Os avisos de licença originais foram preservados. O cabeçalho SCMI vem da árvore de kernel preparada, em `include/linux/scmi_protocol.h`, SHA-256 `d9bf071e769375407b3b3bdbfdc4452860f953e1d51936123bc251c2ad4e0aa8`. A [versão Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/include/linux/scmi_protocol.h) foi consultada para comparação e tem SHA-256 `ae6a7c69d29b5e2238143553a13ed37302d7a1e42f74372662c11190012bc237`. A árvore preparada contém reservas Android KABI adicionais.

## English

The candidate was written from analysis of the original NX809J module identified above. Ghidra through REA, ELF symbols, relocations and ARM64 instructions were used. No matching public source was found in the searches performed. The candidate declares GPL-2.0-only.

The private layout and vendor SCMI callback types were inferred from field accesses, registers and the two KCFI identifiers above. Matching identifiers do not establish original source types or firmware behavior.

The IPC logging header is from the pinned Crisp-los revision above with its original license notices. The SCMI header comes from the prepared kernel tree with the hash above. Linux v6.12 was reviewed for comparison and lacks the additional Android KABI reservations in the prepared tree.

[Symbol map](symbol-map.json) · [Anonymous read-only data mapping](anonymous-rodata.json) · [Audit](../../validation/qti-dynamic-hw-trip-candidate.json)
