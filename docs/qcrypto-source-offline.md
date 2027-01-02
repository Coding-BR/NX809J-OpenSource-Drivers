# qcrypto-msm_dlkm · revisão offline

Duas compilações produziram o mesmo ELF. Coincidiram 130/130 corpos brutos, desvios diretos, runtime normalizado, 89/89 CRCs de importação e 12/12 exportações com KCFI. A simulação executou 17 verificações de conversão de bytes. O provedor QCE foi recompilado de fonte.

Nesta compilação os nomes gerados pelo compilador coincidiram diretamente. O mapa histórico de nomes não foi aplicado porque introduzia diferenças na comparação atual. O código inclui metadados locais de autor e versão. A aceitação pelo kernel e a operação física do acelerador não foram testadas nesta revisão. Nenhum smartphone foi acessado.

[Fontes](../references/nx809j-qcrypto-msm-dlkm-source-abi/SOURCE.md) · [Auditoria](../validation/qcrypto-source-review/audit.json) · [Funções](../validation/qcrypto-source-review/functions.json) · [KCFI](../validation/qcrypto-source-review/kcfi.json) · [Runtime](../validation/qcrypto-source-review/runtime.json) · [Simulação](../validation/qcrypto-source-review/host.txt)

## Reprodução

Use o ambiente da [revisão QCE50](qce50-source-offline.md#reprodução). Prepare `qce50_dlkm` no cache. Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, use saídas novas.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/qcrypto-msm_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module qcrypto-msm_dlkm --reference nx809j-qcrypto-msm-dlkm-source-abi \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/qcrypto-msm_dlkm.ko" \
  --module qcrypto-msm_dlkm --reference nx809j-qcrypto-msm-dlkm-source-abi \
  --provider "qce50_dlkm=$CACHE/qce50_dlkm" --output "$OUT/repro"
"$PY" tools/test_vendor_offline.py qcrypto-msm_dlkm
```

# English

Two identical ELF builds matched 130 raw functions, 89 import CRCs and 12 exports with KCFI. Seventeen simulated byte-conversion checks passed. The older symbol map was unnecessary for this build. Hardware operation and kernel acceptance remain unverified in this review.
