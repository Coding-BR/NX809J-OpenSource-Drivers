# zte_ramdisk_reboot · revisão offline

A compilação diagnóstica com fontes fixadas conferiu 30/30 CRCs de importação gerados pelo kernel e o CRC da exportação. Oito de 13 corpos coincidiram em bytes brutos e o runtime normalizado continua divergente. O `vermagic` diagnóstico usa a versão local da árvore preparada. A candidata permanece parcial.

A [comparação estendida](../validation/zte-ramdisk-reboot-extended-write-probe.json) executou 5.472 casos ARM64 com serviços do kernel simulados. Foram cobertos todos os valores de byte na escrita, comprimentos inválidos e 256 combinações de falhas de inicialização. Não houve divergências nesse modelo. Concorrência, duração dos recursos e hardware seguem sem comprovação.

Foram compiladas [16 variantes de controle de fluxo](../validation/zte-ramdisk-write-variants.json) da escrita. Todas mantiveram oito corpos brutos coincidentes. Nenhuma igualou os bytes de `zte_ramdisk_reboot_write`. Os testes de comportamento não eliminam diferenças de código e dados. O código principal foi preservado.

A pesquisa por `zte_ramdisk_reboot`, `zte_check_xbl_log_lines` e `zte_get_xbl_log_memory_region` não retornou fontes públicas nas consultas realizadas. A [proveniência utilizada](../references/nx809j-zte-ramdisk-reboot-source-review/SOURCE.md) continua sendo a do candidato local.

[Relatório da compilação](../validation/zte-ramdisk-reboot-prepared-candidate.json) · [Prova das variantes](../validation/zte-ramdisk-write-variants.json)

## Reprodução

Com o ambiente de compilação do projeto e os caminhos `K`, `BASE`, `STOCK`, `PY` e `OUT` definidos, use uma saída nova.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/zte_ramdisk_reboot.ko" --test-python "$PY" --output "$OUT" \
  --module zte_ramdisk_reboot --reference nx809j-zte-ramdisk-reboot-source-review --prepared-kernel
"$PY" tools/test_zte_ramdisk_extended.py --stock "$STOCK/zte_ramdisk_reboot.ko" \
  --candidate "$OUT/module/zte_ramdisk_reboot.ko" --output "$OUT/extended.json"
"$PY" tools/probe_zte_ramdisk_write_variants.py --kernel-source "$K" --kernel-out "$OUT/kernel-out" \
  --stock "$STOCK/zte_ramdisk_reboot.ko" --symvers "$OUT/providers.symvers" --output "$OUT-variants"
```

# English

The source-pinned diagnostic matched all 30 kernel import CRCs and the export CRC. Eight of 13 raw function bodies matched. Normalized runtime still differs and the diagnostic vermagic uses the prepared tree's local version.

The extended ARM64 model passed 5,472 cases covering every write byte, invalid lengths and 256 combinations of initialization failures. Sixteen control-flow variants yielded no additional raw matches. Physical hardware, concurrency and resource lifetime remain unverified. No phone was accessed. Source provenance and reproduction commands are provided above.
