# Audio PRM · revisão offline

Duas compilações de `audio_prm_dlkm` produziram ELF idênticos. Coincidiram 14/14 corpos brutos, 26/26 CRCs de importação, 5/5 exportações, 5/5 marcas KCFI e o runtime normalizado. Os metadados selecionados foram conferidos. Seis verificações locais de controle passaram em simulação.

Os 18 CRCs do kernel foram gerados de fontes. Outros oito vieram das exportações recompiladas de GPR, SPF e Q6. A cadeia desses provedores ainda contém componentes parciais. O funcionamento físico do áudio e a retomada continuam sem comprovação. Nenhum telefone foi acessado.

[Origem](../references/nx809j-audio-prm-source-partial/SOURCE.md) · [Auditoria](../validation/audio-prm-source-review/audit.json) · [Funções](../validation/audio-prm-source-review/functions.json) · [Runtime](../validation/audio-prm-source-review/runtime.json) · [KCFI](../validation/audio-prm-source-review/kcfi.json) · [Provedores](../validation/audio-prm-source-review/providers.json)

## Reprodução

Prepare as ferramentas e o cache descritos na [cadeia GPR, SPF e ADSP](audio-gpr-spf-adsp-source-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, execute em uma pasta de saída nova.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/audio_prm_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module audio_prm_dlkm --reference nx809j-audio-prm-source-partial \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/audio_prm_dlkm.ko" \
  --module audio_prm_dlkm --reference nx809j-audio-prm-source-partial \
  --provider "gpr_dlkm=$CACHE/gpr_dlkm" --provider "spf_core_dlkm=$CACHE/spf_core_dlkm" \
  --provider "q6_notifier_dlkm=$CACHE/q6_notifier_dlkm" --output "$OUT/version-correct"
"$PY" tools/test_vendor_offline.py audio_prm_dlkm
```

# English

Two identical builds matched 14 raw functions, 26 import CRCs, five exports, five KCFI tags and normalized runtime. Six simulated control checks passed. The transitive provider chain remains partial. Physical audio and resume remain unverified. No phone was accessed.
