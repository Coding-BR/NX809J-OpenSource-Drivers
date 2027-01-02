# GLINK debug · Cadeias de fontes / Source chains

## Português

Dois consumidores foram ligados ao PMIC GLINK recompilado da fonte. Cada um teve duas compilações limpas com ELF idêntico entre si.

| Módulo | Funções coincidentes | CRCs de kernel de fontes | CRCs do PMIC |
|---|---:|---:|---:|
| `pmic-glink-debug` | 12/12 | 25 | 3 |
| `qti_battery_debug` | 21/21 | 29 | 3 |

O runtime normalizado coincide nos dois módulos. Em ambos, `pmic_glink_register_client` usa o CRC da fonte `0xe4412139`. O original espera `0xb0110b62`. Os outros dois CRCs do PMIC coincidem. A cadeia de remoteproc e PDR ainda tem provedores parciais. Os candidatos permanecem parciais e não foram instalados. Esta revisão não testou o comportamento físico ou a concorrência.

## English

Both consumers were linked against the source-built PMIC GLINK. Two clean builds of each produced identical ELF files. Function bodies and normalized runtime match as shown above.

Both use the source-generated registration CRC `0xe4412139`. Stock expects `0xb0110b62`. The other two PMIC CRCs match. The remoteproc and PDR chain still contains partial providers. Both candidates remain partial and were not installed. Physical behavior and concurrency were not tested.

## Evidências / Evidence

- [PMIC debug report](../validation/pmic-glink-debug-source-chain-review/report.json) · [Functions](../validation/pmic-glink-debug-source-chain-review/functions.json) · [Runtime](../validation/pmic-glink-debug-source-chain-review/runtime.json)
- [Battery debug report](../validation/qti-battery-debug-source-chain-review/report.json) · [Functions](../validation/qti-battery-debug-source-chain-review/functions.json) · [Runtime](../validation/qti-battery-debug-source-chain-review/runtime.json)
- [Fontes PMIC debug / Sources](../references/nx809j-pmic-glink-debug-source-review/sources.json) · [Fontes battery debug / Sources](../references/nx809j-qti-battery-debug-source-review/sources.json)
- [Kernel PMIC debug](../references/nx809j-pmic-glink-debug-source-review/kernel-providers.json) · [Kernel battery debug](../references/nx809j-qti-battery-debug-source-review/kernel-providers.json)

## Reprodução / Reproduction

Use Python com pyelftools e Unicorn, o kernel preparado e Clang Android 12833971. Use um cache dedicado e uma saída nova. / Use Python with pyelftools and Unicorn, the prepared kernel and Android Clang 12833971. Use a dedicated cache and a new output directory.

~~~sh
export NX809J_PROVIDER_CACHE_SESSION=debug-local-review
mkdir -p "$PROVIDER_CACHE"
python3 tools/build_qti_glink_consumer_source_chain.py --consumer pmic-debug \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-directory "$STOCK_DIR" --provider-cache "$PROVIDER_CACHE" --output "$NEW_OUTPUT"
~~~

Use `--consumer battery-debug` para o segundo módulo. O modo padrão `adc` também executa a emulação do ADC. / Use `--consumer battery-debug` for the second module. The default `adc` mode also runs ADC emulation.
