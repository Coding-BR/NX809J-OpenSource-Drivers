# QTI AMOLED ECM · Fontes / Sources

| Arquivo / File | Origem / Origin | SHA-256 |
|---|---|---|
| `qti_amoled_ecm.c` | [Crisp Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwmon/qti_amoled_ecm.c) | `b6d9c76783a8241943d2b8a1b78c2fd3d76531c7037bd9e5522da34da2e69602` |
| `panel_event_notifier.h` | [Crisp Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/panel_event_notifier.h) | `cdecf0aa8e974b1199e7bb8e1917b289e3b35083f3974f3c57ccdcd5ce12fbb5` |

Licença / License GPL-2.0-only. Revisão / Revision `e3790eee85fb8ebee9df53b6fe198980b5a76467`. [Código local / Local source](../../drivers/qti_amoled_ecm/) · [Alterações / Changes](changes.patch).

O arquivo C usa o cabeçalho público ao lado do código e adapta o retorno de `remove` à API 6.12. A configuração do build habilita o notificador. O cabeçalho do kernel diagnóstico local tem enumerações e estruturas diferentes. / The C file includes the public header beside the source and adapts the `remove` return type for the 6.12 API. The build enables the notifier. The local diagnostic kernel header has different enums and structures.

O [probe de ABI](abi-probe/) compila exportações sintéticas com o cabeçalho público e o mesmo Kbuild diagnóstico. Produziu `0x5d4328dd` para register e `0xdc3bddd1` para unregister. O módulo original importa `0x055dab23` e `0xdc3bddd1`, respectivamente. O primeiro CRC permanece sem correspondência independente. O CRC importado pelo candidato vem da tabela diagnóstica e não prova compatibilidade com o provedor. / The synthetic ABI probe produced the CRCs above using the public header and diagnostic Kbuild. The original imports the latter pair. The register CRC remains unresolved. The candidate imports CRCs from the diagnostic table, which does not establish provider compatibility.

[Resultado do probe / Probe result](../../validation/qti_amoled_ecm-panel-abi.json). Para reproduzir com o mesmo compilador e Kbuild / To reproduce with the same compiler and Kbuild

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_amoled_ecm.ko OUT=/path/new-probe \
bash tools/probe_panel_notifier_abi.sh
~~~

## Outras fontes examinadas / Other sources reviewed

[A pesquisa de cabeçalhos](header-survey.json) registra revisões, hashes e CRCs dos probes sintéticos. Os cabeçalhos LineageOS e Peridot também divergiram. O cabeçalho Nubia usa outra interface e não foi usado no candidato. Nenhuma dessas fontes resolveu a ABI. / The header survey records revisions, hashes and synthetic probe CRCs. LineageOS and Peridot also differed. The Nubia header uses a different interface and was not used in the candidate. None resolved the ABI.

Para testar outro cabeçalho com a mesma declaração do probe, defina `PANEL_HEADER` com o caminho do arquivo. / To test another header with the same probe declaration, set `PANEL_HEADER` to its path.
