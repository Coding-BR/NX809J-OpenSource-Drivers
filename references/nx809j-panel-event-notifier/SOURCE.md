# panel_event_notifier · Sources / Fontes

## Used / Usadas

| File | Source | License | Git blob | SHA-256 |
|---|---|---|---|---|
| `panel_event_notifier.c` | [Qualcomm Lineage](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/drivers/soc/qcom/panel_event_notifier.c) | GPL-2.0-only | `94591a00501b12bb8f824c5588d3ff86fb21ee34` | `3ce4739d904445520033331ffeaabca59fa350a0bb7dc34a364795761e84f139` |
| `panel_event_notifier.h` | [Qualcomm Lineage](https://github.com/LineageOS/android_kernel_qcom_sm8750/blob/72e3d31ff9df3fab362070468bb2d15961610fb5/include/linux/soc/qcom/panel_event_notifier.h) | GPL-2.0-only | `ad4ecf9bcd87e289b11eeea13b8c06182917c767` | `676d362d82512450943c435b622eb52e87169f8abc5473b68da70ef49611851f` |

The candidate retains the first four client entries of the public header. The stock module has four 32-byte entries and accepts client indices 0–3. The three exported CRCs match the adapted declaration. The source uses a local header and adds Coding-BR metadata.

O candidato mantém os quatro primeiros clientes do cabeçalho público. O módulo original contém quatro entradas de 32 bytes e aceita índices de 0 a 3. Os três CRCs exportados coincidem com a declaração adaptada.

[Candidate](../../drivers/panel_event_notifier/) · [Patch](changes.patch) · [Symbol map](symbol-map.json). Local copies / Cópias locais `references/nx809j-panel-event-notifier/`.
