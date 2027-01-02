# qcedev-mod_dlkm · revisão offline

Duas compilações produziram o mesmo ELF. Coincidiram 46/46 corpos brutos, desvios diretos, 91/91 CRCs de importação, runtime normalizado e metadados selecionados. O módulo não exporta símbolos. Dos CRCs, 79 vieram de objetos do kernel e 12 de provedores recompilados. O `qce50_dlkm` e o `mem_buf_dev` passaram na comparação offline de fontes e ABI.

O código inclui metadados locais de autor e versão. O cabeçalho local remove uma inclusão ION legada sem uso. A aceitação pelo kernel e a operação física não foram testadas nesta revisão. Nenhum smartphone foi acessado.

[Fontes](../references/nx809j-qcedev-mod-dlkm-source-abi/SOURCE.md) · [Auditoria](../validation/qcedev-source-review/audit.json) · [Funções](../validation/qcedev-source-review/functions.json) · [Runtime](../validation/qcedev-source-review/runtime.json) · [Simulação](../validation/qcedev-source-review/host.txt)

## Reprodução

Use o ambiente da [revisão QCE50](qce50-source-offline.md#reprodução). Prepare `qce50_dlkm` e `mem_buf_dev` no cache pelos manifestos `nx809j-qce50-dlkm-source-abi` e `nx809j-mem-buf-dev-source-abi`. Use saídas novas.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/qcedev-mod_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module qcedev-mod_dlkm --reference nx809j-qcedev-mod-dlkm-source-abi \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/qcedev-mod_dlkm.ko" \
  --module qcedev-mod_dlkm --reference nx809j-qcedev-mod-dlkm-source-abi \
  --provider "qce50_dlkm=$CACHE/qce50_dlkm" --provider "mem_buf_dev=$CACHE/mem_buf_dev" --output "$OUT/repro"
"$PY" tools/test_qcedev_mod_dlkm.py
```

# English

Two identical ELF builds matched 46 raw functions and 91 import CRCs. QCE and memory providers were rebuilt from source. Physical operation and kernel acceptance remain untested in this review.
