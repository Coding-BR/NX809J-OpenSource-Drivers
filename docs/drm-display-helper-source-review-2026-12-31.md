# drm_display_helper · revisão offline / offline review

## Português

A candidata usa cinco arquivos C e dois cabeçalhos públicos do kernel SM8850, revisão `efee6f411184886b0fbdaf63fc9db36b3ed96036`. Os arquivos foram copiados sem alterações. A [proveniência](../references/nx809j-drm-display-helper-strict-sources/sources.json) contém URLs, licenças e hashes. O [Kbuild local](../drivers/drm_display_helper/Makefile) reúne os componentes indicados pelos caminhos presentes no módulo original.

**Resultado parcial.** Os cinco componentes compilaram para ARM64. O objeto contém 162 exportações e o original contém 160. A candidata acrescenta `drm_dp_dump_lttpr_desc` e `drm_dp_mst_topology_queue_probe`. As importações adicionais `guid_gen` e `seq_putc` impediram a conclusão do modpost. O [inventário comparativo](../validation/drm-display-helper-unlinked-symbols.json) registra os hashes e as diferenças. Não há comparação estrita de funções ou CRCs aprovada para esta candidata.

Foi consultada também a versão [Linux v6.11](https://github.com/torvalds/linux/blob/v6.11/drivers/gpu/drm/display/drm_dp_mst_topology.c). Ela não usa as duas chamadas adicionais no mesmo arquivo, mas não compila com os tipos dos cabeçalhos atuais. A versão não foi incorporada. O próximo passo é localizar uma fonte pública compatível com os tipos e a interface do módulo original. Nenhum arquivo foi instalado no telefone.

Para repetir a comparação do objeto já compilado, forneça os caminhos do original e do objeto ARM64.

```sh
python3 tools/compare_unlinked_module_symbols.py --stock "$STOCK" \
  --object "$OBJECT" --output "$REPORT"
```

## English

The candidate uses five unmodified C files and two headers from the pinned SM8850 kernel revision. The [source record](../references/nx809j-drm-display-helper-strict-sources/sources.json) lists URLs, licenses and hashes. The local Kbuild assembles components indicated by paths in the stock module.

**Partial result.** All five components compiled for ARM64. The object has 162 exports against 160 in stock. Two extra imports, `guid_gen` and `seq_putc`, prevented modpost from completing. The [symbol inventory](../validation/drm-display-helper-unlinked-symbols.json) records the differences. Strict function and CRC equivalence remains unverified.

The reviewed Linux v6.11 file lacks those calls but does not compile against the current header types. It was not incorporated. A compatible public source remains to be found. No device installation occurred.
