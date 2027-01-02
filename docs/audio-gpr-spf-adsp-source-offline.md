# Cadeia GPR, SPF e carregador ADSP · revisão offline

As três candidatas foram compiladas duas vezes com ELF idênticos. Os corpos brutos e o runtime normalizado coincidiram. Os CRCs de importação e exportação foram comparados com os originais. O `vermagic` e os metadados selecionados também coincidiram.

| Módulo | Corpos | CRCs de importação | Exportações | KCFI |
|---|---:|---:|---:|---:|
| `gpr_dlkm` | 23/23 | 51/51 | 8/8 | 7/7 funções |
| `spf_core_dlkm` | 15/15 | 36/36 | 5/5 | 5/5 |
| `adsp_loader_dlkm` | 7/7 | 38/38 | 0/0 | sem exportações |

O GPR usa 45 CRCs de fontes do kernel e seis de provedores de módulos. O SPF usa 33 e três do GPR. O carregador usa 37 e um do SPF. O GPR depende do notificador Q6, cuja cadeia Remoteproc permanece parcial. Assim, a cadeia ainda exige revisão. Os testes locais passaram em 13, seis e quatro verificações simuladas, respectivamente. Áudio físico, suspensão e retomada permanecem sem teste nesta etapa. Nenhum smartphone foi acessado.

A primeira comparação do SPF usou um mapa antigo de nomes gerados pelo compilador. Os nomes dos dois ELF já coincidiam. A comparação foi repetida sem aliases e passou. Os fontes permanecem preservados.

## Evidências

[GPR](../validation/gpr-source-review/audit.json) · [SPF](../validation/spf-core-source-review/audit.json) · [ADSP](../validation/adsp-loader-source-review/audit.json)

[Fontes GPR](../references/nx809j-gpr-source-partial/SOURCE.md) · [Fontes SPF](../references/nx809j-spf-core-source-partial/SOURCE.md) · [Fontes ADSP](../references/nx809j-adsp-loader-source-partial/SOURCE.md)

## Reprodução

Prepare o ambiente da [revisão PDR](q6-pdr-source-chain-offline.md#reprodução). Defina `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` conforme aquele guia. Use uma sessão de cache nova. O cache deve conter os provedores de [Q6](q6-notifier-source-offline.md), além do módulo de eventos de áudio.

```bash
for item in \
  q6_notifier_dlkm=nx809j-q6-notifier-source-partial \
  snd_event_dlkm=nx809j-snd-event-dlkm-source-abi \
  gpr_dlkm=nx809j-gpr-source-partial \
  spf_core_dlkm=nx809j-spf-core-source-partial; do
  n=${item%%=*}
  "$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
    --stock "$STOCK/$n.ko" --test-python "$PY" --output "$CACHE/$n" \
    --module "$n" --reference "${item#*=}" --provider-directory "$STOCK" \
    --provider-cache "$CACHE" --prepared-kernel
done
```

Para cada módulo, crie um diagnóstico novo pelo mesmo comando com saída fora do cache. Execute `tools/rebuild_source_linked_preflight.py` com o diagnóstico, o original e os provedores correspondentes dos manifestos. O script recompila duas vezes e confere funções, runtime, CRCs e metadados. Para GPR, confira as sete funções exportadas com `tools/check_zte_misc_kcfi.py` e para SPF use as cinco entradas de `kcfi_symbols` do manifesto. Os testes de controle estão em `tools/test_vendor_offline.py`.

# English

GPR, SPF and the ADSP loader each produced two identical ELF builds. Raw function bodies, normalized runtime, import and export CRCs and selected metadata matched. The Q6 notifier and its Remoteproc dependency remain partial. Local simulated checks passed. Physical audio and suspend/resume remain unverified. No phone was accessed.
