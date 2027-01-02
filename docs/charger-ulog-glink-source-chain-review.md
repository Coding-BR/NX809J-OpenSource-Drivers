# charger-ulog-glink · Cadeia de fontes / Source chain

## Português

Duas compilações independentes produziram o mesmo ELF. As 18 funções e o runtime normalizado coincidem com o original. As dependências declaradas também coincidem. Os 28 CRCs de kernel foram obtidos de objetos compilados, e os três símbolos de logging e três do PMIC GLINK vieram dos provedores recompilados.

O CRC de `pmic_glink_register_client` continua divergente. A fonte gera `0xe4412139` e o original exige `0xb0110b62`. Os provedores transitivos PDR e remoteproc permanecem parciais. O candidato é diagnóstico e não foi instalado. Nenhum teste físico foi realizado.

## English

Two independent builds produced identical ELF files. All 18 functions and normalized runtime match stock. Declared dependencies also match. The 28 kernel CRCs came from compiled objects. Three logging and three PMIC GLINK imports came from source-built providers.

The registration CRC remains different. Source generates `0xe4412139` while stock expects `0xb0110b62`. Transitive PDR and remoteproc providers remain partial. This diagnostic candidate was not installed or physically tested.

## Evidências / Evidence

- [Relatório / Report](../validation/charger-ulog-glink-source-chain-review/report.json)
- [Funções / Functions](../validation/charger-ulog-glink-source-chain-review/functions.json)
- [Runtime](../validation/charger-ulog-glink-source-chain-review/runtime.json)
- [Fontes / Sources](../references/nx809j-charger-ulog-glink-source-review/sources.json)
- [Kernel providers](../references/nx809j-charger-ulog-glink-source-review/kernel-providers.json)
- [PMIC source chain](qti-glink-adc-source-chain-review.md)

## Reprodução / Reproduction

Use o ambiente de compilação descrito em [GLINK debug](qti-glink-debug-source-chain-review.md). O cache de provedores deve pertencer à mesma sessão de compilação e conter `qcom_ipc_logging`. / Use the build environment described in [GLINK debug](qti-glink-debug-source-chain-review.md). The provider cache must belong to the same build session and contain `qcom_ipc_logging`.

```sh
python3 tools/build_qti_glink_consumer_source_chain.py --consumer charger \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-directory "$STOCK_DIR" --provider-cache "$PROVIDER_CACHE" --output "$NEW_OUTPUT"
python3 tools/test_charger_ulog_glink.py
```
