# Notificador de áudio Q6 · revisão offline

O `q6_notifier_dlkm` foi recompilado duas vezes com ELF idêntico e SHA-256 `3ac59b4369ce012798e08362ab763067f6f433ce2eb322b75ed20cf5f10a4a91`. Coincidiram 14/14 corpos brutos, 32/32 CRCs de importação, 5/5 CRCs de exportação, 5/5 marcas KCFI e o runtime normalizado. Foram conferidos `vermagic`, licença, dependências, aliases, firmware, parâmetros e softdeps.

Os 28 CRCs de kernel vieram de objetos recompilados. Os outros quatro vieram das exportações de fontes de `q6_pdr_dlkm` e `rproc_qcom_common`. Ambos os provedores continuam parciais. A cadeia completa, a notificação física e a recuperação do domínio de áudio permanecem sem comprovação. Nenhum telefone foi acessado.

[Fontes](../references/nx809j-q6-notifier-source-partial/SOURCE.md) · [Auditoria](../validation/q6-notifier-source-review/audit.json) · [Funções](../validation/q6-notifier-source-review/functions.json) · [Runtime](../validation/q6-notifier-source-review/runtime.json) · [Provedores](../validation/q6-notifier-source-review/providers.json) · [Revisão PDR](q6-pdr-source-chain-offline.md)

## Reprodução

Use o ambiente e o cache de provedores descritos na [revisão PDR](q6-pdr-source-chain-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos e a sessão do cache ativa, compile os provedores em `CACHE/q6_pdr_dlkm` e `CACHE/rproc_qcom_common` pelos respectivos manifestos. A cadeia PDR cria o provedor Remoteproc no cache.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/q6_pdr_dlkm.ko" --test-python "$PY" --output "$CACHE/q6_pdr_dlkm" \
  --module q6_pdr_dlkm --reference nx809j-q6-pdr-dlkm-source-partial \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/q6_notifier_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module q6_notifier_dlkm --reference nx809j-q6-notifier-source-partial \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_q6_notifier_source_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --pdr-provider "$CACHE/q6_pdr_dlkm" \
  --rproc-provider "$CACHE/rproc_qcom_common" --stock "$STOCK/q6_notifier_dlkm.ko" \
  --output "$OUT/version-correct"
"$PY" tools/test_vendor_offline.py q6_notifier_dlkm
```

# English

Two independent builds of `q6_notifier_dlkm` produced identical ELF hashes. All 14 raw function bodies, 32 import CRCs, five export CRCs, five KCFI tags, normalized runtime and selected metadata matched. The host routing checks passed.

The PDR and Remoteproc providers remain partial. Physical audio notifications and recovery remain unverified. No phone was accessed.
