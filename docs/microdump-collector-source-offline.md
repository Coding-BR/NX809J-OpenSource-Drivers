# Coletor microdump · revisão offline

Duas compilações independentes de `microdump_collector` produziram o mesmo ELF, SHA-256 `1266e5702931b6b96cade063c9465d5dfdb702b652312e7e71c1d5c8a80ec065`. Os 4/4 corpos de função brutos, 14/14 CRCs de importação e o runtime normalizado coincidiram. O módulo original não exporta símbolos. Foram conferidos `vermagic`, licença, dependências, aliases, firmware, parâmetros e softdeps. Os 15 cenários ARM64 simulados passaram.

Os CRCs vieram de 10 símbolos do kernel recompilado e quatro exportações dos provedores Ramdump, SMEM e Remoteproc. O Remoteproc permanece parcial. O processo de coleta após falha real do modem e a equivalência integral da cadeia continuam sem comprovação. Nenhum telefone foi acessado.

A compilação de comparação usa a grafia `MODULE_LICENSE("GPL")` no lugar de `GPL v2`, como no original. Ambas são aceitas pelo kernel como GPL. A transformação é limitada à cópia de compilação e registrada na auditoria. O código-fonte e seu identificador SPDX permanecem preservados.

[Origem](../references/nx809j-microdump-collector-source-partial/SOURCE.md) · [Auditoria](../validation/microdump-source-review/audit.json) · [Funções](../validation/microdump-source-review/functions.json) · [Runtime](../validation/microdump-source-review/runtime.json) · [Provedores](../validation/microdump-source-review/providers.json) · [Simulação](../validation/microdump-source-review/emulation.json)

## Reprodução

Prepare o ambiente descrito na [revisão PDR](q6-pdr-source-chain-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, compile os provedores `qcom_ramdump`, `rproc_qcom_common` e `smem` pelos manifestos correspondentes usando `build_source_diagnostic.py --prepared-kernel`. Use uma pasta de saída nova, sem espaços.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/microdump_collector.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module microdump_collector --reference nx809j-microdump-collector-source-partial \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/microdump_collector.ko" \
  --module microdump_collector --reference nx809j-microdump-collector-source-partial \
  --provider "qcom_ramdump=$CACHE/qcom_ramdump" \
  --provider "rproc_qcom_common=$CACHE/rproc_qcom_common" --provider "smem=$CACHE/smem" \
  --output "$OUT/version-correct"
"$PY" tools/test_microdump_collector_emulation.py --stock "$STOCK/microdump_collector.ko" \
  --candidate "$OUT/version-correct/a/module/microdump_collector.ko"
```

# English

Two independent builds produced identical ELF files. All four raw function bodies, 14 import CRCs and normalized runtime matched. Fifteen simulated ARM64 cases passed. The Remoteproc provider remains partial and real modem crash collection remains unverified. The license tag spelling was normalized in the build copy only. No phone was accessed.
