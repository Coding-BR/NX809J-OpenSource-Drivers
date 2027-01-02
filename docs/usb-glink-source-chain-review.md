# UCSI e Altmode GLINK · Cadeias de fontes / Source chains

## Português

| Módulo | Funções coincidentes | CRCs de kernel | Imports PMIC | Imports logging |
|---|---:|---:|---:|---:|
| `ucsi_qti_glink` | 17/17 | 33 | 3 | 3 |
| `altmode-glink` | 16/16 | 36 | 3 | 3 |

Cada candidato foi compilado duas vezes com resultados idênticos. O runtime normalizado e as dependências declaradas coincidem. Os CRCs de UCSI do kernel foram recompilados de `drivers/usb/typec/ucsi/ucsi.c`. Ambos usam os provedores PMIC GLINK e IPC logging recompilados.

O CRC de `pmic_glink_register_client` permanece divergente, com `0xe4412139` na fonte e `0xb0110b62` no original. PDR e remoteproc continuam parciais. A simulação ARM64 de Altmode comparou 135 envios e 2.952 callbacks sem divergências no modelo. UCSI passou 12 verificações de layout em host. As simulações usam serviços e hardware simulados. Nenhum candidato foi instalado.

## English

Both candidates built twice to identical ELF files. Function bodies, normalized runtime and declared dependencies match. Kernel UCSI CRCs were generated from the compiled kernel source. PMIC and IPC logging exports came from rebuilt providers.

The PMIC registration CRC differs between source and stock. PDR and remoteproc remain partial. Altmode ARM64 emulation matched 135 send and 2,952 callback cases with mocked services. UCSI passed 12 host layout checks. No device installation or physical testing took place.

## Evidências / Evidence

- [UCSI report](../validation/ucsi-qti-glink-source-chain-review/report.json) · [functions](../validation/ucsi-qti-glink-source-chain-review/functions.json) · [runtime](../validation/ucsi-qti-glink-source-chain-review/runtime.json)
- [Altmode report](../validation/altmode-glink-source-chain-review/report.json) · [functions](../validation/altmode-glink-source-chain-review/functions.json) · [runtime](../validation/altmode-glink-source-chain-review/runtime.json) · [emulation](../validation/altmode-glink-source-chain-review/emulation.json)
- [UCSI sources](../references/nx809j-ucsi-qti-glink-source-review/sources.json) · [kernel](../references/nx809j-ucsi-qti-glink-source-review/kernel-providers.json)
- [Altmode sources](../references/nx809j-altmode-glink-source-review/sources.json) · [kernel](../references/nx809j-altmode-glink-source-review/kernel-providers.json)

## Reprodução / Reproduction

Use o ambiente de [GLINK debug](qti-glink-debug-source-chain-review.md), com o cache de IPC logging da mesma sessão. / Use the [GLINK debug build environment](qti-glink-debug-source-chain-review.md) and the same-session IPC logging cache.

~~~sh
python3 tools/build_qti_glink_consumer_source_chain.py --consumer ucsi \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-directory "$STOCK_DIR" --provider-cache "$PROVIDER_CACHE" --output "$NEW_OUTPUT"
~~~

Use `--consumer altmode` e outra pasta de saída para Altmode. / Use `--consumer altmode` with a new output directory for Altmode.
