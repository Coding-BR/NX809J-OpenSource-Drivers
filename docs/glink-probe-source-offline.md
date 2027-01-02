# glink_probe · revisão offline

Duas compilações independentes produziram o mesmo ELF. Coincidiram 9/9 corpos brutos, desvios diretos, 27/27 CRCs de importação e runtime normalizado. Os metadados selecionados coincidiram com a versão do original. O módulo não exporta símbolos. Onze verificações de notificações e transporte passaram com APIs simuladas.

Dos CRCs, 14 vieram de objetos do kernel e 13 de provedores recompilados. Foram comparadas individualmente oito funções importadas dos provedores parciais e dois objetos de dados, incluindo suas relocações. O objeto de tracepoint referencia outros objetos e funções verificados. O provedor `qcom_glink` ainda difere em `qcom_glink_prepare_da_for_cpu`. A cadeia Remoteproc e GLINK permanece parcial. O teste não comprova aceitação pelo kernel, operação física ou retomada. Nenhum smartphone foi acessado.

[Fontes](../references/nx809j-glink-probe-source-abi/SOURCE.md) · [Auditoria](../validation/glink-probe-source-review/audit.json) · [Funções](../validation/glink-probe-source-review/functions.json) · [Runtime](../validation/glink-probe-source-review/runtime.json) · [Teste simulado](../validation/glink-probe-source-review/host.txt)

## Reprodução

Use o ambiente da [revisão GLINK SPSS](qcom-glink-spss-source-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, prepare no cache os provedores listados em [diagnostic.json](../references/nx809j-glink-probe-source-abi/diagnostic.json), com seus próprios provedores. Use caminhos de saída novos.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/glink_probe.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module glink_probe --reference nx809j-glink-probe-source-abi --output "$OUT/repro" \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/glink_probe.ko" \
  --module glink_probe --reference nx809j-glink-probe-source-abi --output "$OUT/repro" \
  --provider "qcom_glink=$CACHE/qcom_glink" --provider "qcom_glink_smem=$CACHE/qcom_glink_smem" \
  --provider "qcom_glink_spss=$CACHE/qcom_glink_spss" \
  --provider "rproc_qcom_common=$CACHE/rproc_qcom_common" \
  --provider "qcom_ipc_logging=$CACHE/qcom_ipc_logging"
"$PY" tools/test_glink_probe.py
```

# English

Two identical ELF builds matched nine raw functions, 27 import CRCs and normalized runtime. Eleven host checks passed. Imported functions and data from partial providers were checked individually. The transitive GLINK and remoteproc chain remains partial. No phone was accessed or physical operation verified.
