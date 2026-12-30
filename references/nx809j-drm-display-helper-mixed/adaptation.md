# Display Helper · candidata parcial / partial candidate

A candidata combina o `drm_dp_helper.c` do Linux v6.11 e o `drm_dp_mst_topology.c` da revisão GUID indicada em [evidence.json](evidence.json) com os demais arquivos da [base 6.12.23](../nx809j-drm-display-helper-source-abi/evidence.json). Os arquivos de origem usam licença MIT.

A rotina de GUID usa a implementação atual de `guid_gen` como referência e mantém a geração aleatória e os bits de versão e variante. A saída de caracteres usa `seq_printf` como na revisão v6.11. Nenhuma verificação KCFI foi desativada.

A revisão histórica foi localizada no [histórico do arquivo](https://github.com/torvalds/linux/commits/33929707b808ba7839c40c15d3e68cbc51070b31/drivers/gpu/drm/display/drm_dp_mst_topology.c). A implementação histórica de GUID não foi adotada. A candidata continua parcial e requer revisão dos caminhos divergentes e das alterações posteriores do Linux antes de qualquer uso.

The mixed candidate retains the current secure GUID generation behavior. Its historical source is experimental and has not passed the full runtime comparison. No device deployment is recommended from this result.

[Relatório](../../validation/drm-display-helper-mixed-partial.json) · [Teste GUID](../../validation/drm-display-helper-mixed-guid-test.json)
