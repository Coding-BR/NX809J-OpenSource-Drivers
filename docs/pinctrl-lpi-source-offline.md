# Pinctrl LPI · revisão offline

Duas compilações de `pinctrl_lpi_dlkm` produziram ELF idênticos. Coincidiram 30/30 corpos brutos, 49/49 CRCs de importação e o runtime normalizado. O original não exporta símbolos. Os metadados selecionados coincidiram. Passaram 29 verificações locais simuladas de força de acionamento.

Os 40 CRCs do kernel foram gerados de fontes. Os outros nove vieram das exportações recompiladas de SPF, Q6 e eventos de áudio. Os provedores transitivos de SPF e Q6 permanecem parciais. O controle físico dos pinos e a retomada seguem sem teste nesta etapa. Nenhum telefone foi acessado.

O mapa antigo de nomes do compilador produzia divergências artificiais em relocações. A comparação com nomes originais, conferidos nos ELF, passou. O código-fonte permanece inalterado.

[Origem](../references/nx809j-pinctrl-lpi-source-partial/SOURCE.md) · [Auditoria](../validation/pinctrl-lpi-source-review/audit.json) · [Funções](../validation/pinctrl-lpi-source-review/functions.json) · [Runtime](../validation/pinctrl-lpi-source-review/runtime.json) · [Provedores](../validation/pinctrl-lpi-source-review/providers.json)

## Reprodução

Prepare o cache conforme a [cadeia de áudio](audio-gpr-spf-adsp-source-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, use uma saída nova.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/pinctrl_lpi_dlkm.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module pinctrl_lpi_dlkm --reference nx809j-pinctrl-lpi-source-partial \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/pinctrl_lpi_dlkm.ko" \
  --module pinctrl_lpi_dlkm --reference nx809j-pinctrl-lpi-source-partial \
  --provider "spf_core_dlkm=$CACHE/spf_core_dlkm" \
  --provider "q6_notifier_dlkm=$CACHE/q6_notifier_dlkm" \
  --provider "snd_event_dlkm=$CACHE/snd_event_dlkm" --output "$OUT/version-correct"
"$PY" tools/test_vendor_offline.py pinctrl_lpi_dlkm
```

# English

Two identical builds matched all 30 raw functions, 49 import CRCs and normalized runtime. Twenty-nine simulated drive-strength checks passed. Transitive providers remain partial. Physical pin control and resume remain unverified. No phone was accessed.
