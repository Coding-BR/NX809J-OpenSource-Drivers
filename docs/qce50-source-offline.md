# qce50_dlkm · revisão offline

Duas compilações produziram o mesmo ELF. Coincidiram 59/59 corpos brutos, desvios diretos, runtime normalizado, 78/78 CRCs de importação e 19/19 exportações. Foram verificadas 18 marcas KCFI e a tabela `qce_pm_table`, com duas relocações para funções correspondentes. Quinze verificações de capacidades passaram em simulação.

Dos CRCs de importação, 65 vieram de objetos do kernel e 13 do `sps_drv` recompilado. O SPS e seu provedor IPC têm correspondência de fonte e ABI no ensaio offline. Os metadados locais de autor e versão Coding-BR permanecem no código. A aceitação pelo kernel e o funcionamento do hardware criptográfico não foram testados nesta revisão. Nenhum smartphone foi acessado.

[Fontes](../references/nx809j-qce50-dlkm-source-abi/SOURCE.md) · [Auditoria](../validation/qce50-source-review/audit.json) · [Funções](../validation/qce50-source-review/functions.json) · [KCFI](../validation/qce50-source-review/kcfi.json) · [Tabela de dados](../validation/qce50-source-review/data-exports.json) · [Runtime](../validation/qce50-source-review/runtime.json) · [Simulação](../validation/qce50-source-review/host.txt)

## Reprodução

Use o ambiente da [revisão GLINK SPSS](qcom-glink-spss-source-offline.md#reprodução). Prepare `qcom_ipc_logging` e `sps_drv` no cache pelos manifestos `nx809j-qcom-ipc-logging-source-abi` e `nx809j-sps-drv-source-abi`. Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, use saídas novas.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/qce50_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module qce50_dlkm --reference nx809j-qce50-dlkm-source-abi \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/qce50_dlkm.ko" \
  --module qce50_dlkm --reference nx809j-qce50-dlkm-source-abi \
  --provider "sps_drv=$CACHE/sps_drv" --output "$OUT/repro"
"$PY" tools/test_qce50_dlkm.py
```

# English

Two identical ELF builds matched 59 raw functions, 78 import CRCs and 19 exports. Eighteen KCFI tags and the data table matched. Fifteen simulated checks passed. The SPS provider was rebuilt from source. Hardware operation and kernel acceptance remain unverified in this review.
