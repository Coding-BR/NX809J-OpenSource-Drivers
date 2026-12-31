# QCACLD3 · Revisão de diferenças / Difference review

## Português

A compilação offline passou a mapear os caminhos de origem usados em mensagens de diagnóstico. Três cabeçalhos compartilhados também foram mapeados para os caminhos registrados no original. A auditoria das seções de strings não encontrou o diretório exato da árvore de compilação. Informações de depuração e outras seções não entraram nessa verificação.

O comparador direto passou de 18.291 para 18.416 nomes coincidentes. Restam 800 nomes divergentes ou sem resolução. Os 595 CRCs de importação e os 792 casos sintéticos de máscara de cadeia coincidem. A candidata ainda não tem equivalência integral demonstrada e não foi instalada.

| Classificação dos 800 nomes | Quantidade |
|---|---:|
| Posições de dados anônimos em `.rodata` | 361 |
| Bytes de instruções normalizados diferentes | 375 |
| Outros destinos anônimos | 32 |
| Referências com destinos diferentes | 1 |
| Referências iguais com destinos sem resolução | 29 |
| Nomes ausentes ou ambíguos | 2 |

Os números classificam o resultado do comparador. Uma posição diferente pode apontar para dados iguais ou diferentes. Nas instruções divergentes, a triagem encontrou 543 alterações de imediato e 17 de destino de desvio nas funções de tamanho comparável. A função e o uso de cada valor ainda exigem revisão.

Em 89 funções, as diferenças de bytes mascarados se limitaram a argumentos de linha de origem antes de chamadas QDF conhecidas. Essa análise não compara as demais referências. A revisão simbólica dos desvios coincidiu em nove das 11 funções selecionadas. A revisão adicional de WMM verificou a tabela de 208 entradas e o argumento de linha de alocação em `hdd_wmm_addts`. A revisão de SoftAP relacionou o objeto local BSS de oito bytes em três referências. As demais diferenças continuam em análise.

### Evidências e reprodução

- [Comparação básica](../validation/qcacld3-header-map-baseline.json) · [Referências](../validation/qcacld3-header-map-relocations.json) · [Testes sintéticos](../validation/qcacld3-header-map-chain-mask.json)
- [Triagem por nome](../validation/qcacld3-header-map-triage.json) · [Desvios](../validation/qcacld3-header-map-branches.json) · [Argumentos de linha](../validation/qcacld3-header-map-line-arguments.json)
- [WMM](../validation/qcacld3-header-map-wmm-table.json) · [BSS local](../validation/qcacld3-header-map-numbered-bss.json) · [Caminhos](../validation/qcacld3-header-map-paths.json)
- [Auditoria do IPA](qcacld3-ipa-source-audit.md) · [Reprodução da tabela de ligação](../validation/qcacld3-ipa-link-table-reproduction.json)

O candidato analisado tem SHA-256 `ec9f7659400216a608e2a4dc0dcd65c97988f150385de4ca63b2a24330108066`. A tabela de ligação usada para compilá-lo foi gerada novamente com o IPA corrigido e permaneceu idêntica. Para repetir a revisão detalhada, siga [a ligação offline](qcacld3-source-link.md) e [a preparação do IPA](qcacld3-ipa-source-audit.md). Defina `NX_QCACLD_DEEP_AUDIT=1` antes de executar `tools/build_qcacld3_source_link.sh`.

## English

The offline build maps source paths in diagnostic strings, including three shared headers. The exact build source root was absent from the checked string sections. Debug information and other sections were outside that check.

Direct comparisons improved from 18,291 to 18,416 matching names, with 800 still differing or unresolved. All 595 import CRCs and 792 synthetic chain-mask cases match. The candidate remains partially verified and was not installed.

The detailed review identified 89 functions whose masked byte differences were confined to source-line arguments before known QDF calls. Other references were not checked by that test. Symbolic branch review matched nine of 11 selected functions. Separate checks cover the WMM jump table, an allocation line argument and the local SoftAP BSS object. The remaining differences still require review.
