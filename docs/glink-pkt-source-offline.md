# glink_pkt · revisão offline

Duas compilações produziram o mesmo ELF. Coincidiram 30/30 corpos brutos, desvios diretos, 98/98 CRCs de importação, metadados selecionados e runtime normalizado. O módulo não exporta símbolos. Seis verificações simuladas cobriram a conversão de sinais de modem, máscaras e falha de leitura.

Dos CRCs, 91 vieram de 41 objetos do kernel e sete de provedores recompilados. As cinco funções importadas de `qcom_glink` coincidiram individualmente. A função `qcom_glink_prepare_da_for_cpu` do provedor mantém diferença documentada. O teste de sinais usa uma implementação simulada do provedor. A aceitação pelo kernel e a operação física não foram verificadas nesta revisão. Nenhum smartphone foi acessado.

[Fontes](../references/nx809j-glink-pkt-source-abi/SOURCE.md) · [Auditoria](../validation/glink-pkt-source-review/audit.json) · [Funções](../validation/glink-pkt-source-review/functions.json) · [Runtime](../validation/glink-pkt-source-review/runtime.json) · [Teste simulado](../validation/glink-pkt-source-review/host.txt) · [Ensaio histórico](glink-pkt-device-trial.md)

## Reprodução

Prepare o ambiente da [revisão GLINK SPSS](qcom-glink-spss-source-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, prepare no cache `qcom_glink` e `qcom_ipc_logging` pelos manifestos da [configuração](../references/nx809j-glink-pkt-source-abi/diagnostic.json). Use saídas novas.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/glink_pkt.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module glink_pkt --reference nx809j-glink-pkt-source-abi \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/glink_pkt.ko" \
  --module glink_pkt --reference nx809j-glink-pkt-source-abi --output "$OUT/repro" \
  --provider "qcom_glink=$CACHE/qcom_glink" --provider "qcom_ipc_logging=$CACHE/qcom_ipc_logging"
"$PY" tools/test_glink_pkt_signals.py
```

# English

Two identical ELF builds matched 30 raw functions, 98 import CRCs and normalized runtime. Six simulated signal checks passed. Five imported GLINK functions match individually, while the transitive provider remains partial. This review did not access the phone or verify kernel acceptance and physical operation.
