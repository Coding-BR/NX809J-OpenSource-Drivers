# Comparações independentes · Independent comparisons

Seis módulos adicionais passaram na comparação offline com CRCs gerados de fonte. Nenhum foi instalado, assinado ou testado no aparelho nesta rodada. / Six additional modules passed offline source comparison. No device installation, signing or hardware testing occurred in this round.

| Módulo | Funções | CRCs kernel + módulos | Exportações | Evidências |
|---|---:|---:|---:|---|
| cnss_nl | 7/7 | 7 + 0 | 3 | [Relatório](../validation/cnss-nl-strict-upgrade-candidate.json) · [Origem](../references/nx809j-cnss-nl-source-abi/evidence.json) |
| qbt_handler | 28/28 | 68 + 0 | 0 | [Relatório](../validation/qbt-handler-strict-upgrade-candidate.json) · [Origem](../references/nx809j-qbt-handler-source-abi/evidence.json) |
| cnss_prealloc | 9/9 | 19 + 0 | 7 | [Relatório](../validation/cnss-prealloc-strict-upgrade-candidate.json) · [Origem](../references/nx809j-cnss-prealloc-source-abi/evidence.json) |
| q6_dlkm | 8/8 | 7 + 0 | 6 | [Relatório](../validation/q6-dlkm-strict-upgrade-candidate.json) · [Origem](../references/nx809j-q6-dlkm-source-abi/evidence.json) |
| rmnet_mem | 34/34 | 45 + 0 | 10 | [Relatório](../validation/rmnet-mem-strict-upgrade-candidate.json) · [Origem](../references/nx809j-rmnet-mem-source-abi/evidence.json) |
| rmnet_sch | 9/9 | 9 + 0 | 0 | [Relatório](../validation/rmnet-sch-strict-upgrade-candidate.json) · [Origem](../references/nx809j-rmnet-sch-source-abi/evidence.json) |

Os manifestos de origem e as alterações locais estão nos diretórios de fontes de cada módulo. O mapa de símbolos de comparação é verificado pelas relocações. A equivalência física continua sem verificação.

The source manifests record upstream revisions, local hashes and adaptations. Hardware equivalence remains unverified.

## Tentativas pendentes

GLINK mantém uma diferença em uma função devido à verificação de limites da implementação local. ARM SMMU, STM e PM8941 também não passaram no critério estrito. [Evidências parciais](../validation/strict-attempts-20261230/). O candidato alternativo de CoreSight dummy continua com uma função divergente.
