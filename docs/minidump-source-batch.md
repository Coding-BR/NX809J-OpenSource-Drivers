# Minidump e dependentes · comparação offline

> **Atualização posterior / Later update.** [A compilação correta do escalonador recuperou os CRCs e atualizou esta cadeia](scheduler-kbuild-provider-recovery.md). As limitações descritas abaixo registram a investigação anterior. / The limitations below describe the earlier investigation.

O [minidump](../references/nx809j-boot-candidates/minidump.json) coincidiu em 77/77 funções, 124/124 CRCs de importação, 14/14 de exportação e nas seções normalizadas e metadados comparados. O [relatório](../validation/boot-minidump-candidate.json) classifica a candidata com provedor parcial.

A configuração remove `CONFIG_MINIDUMP_ALL_TASK_INFO` e ordena os objetos conforme a comparação com o original. A substituição registrada no manifesto reproduz a busca de `qcom,ramoops` e de sua região de memória. A fonte original de referência permanece intacta.

Os 120 CRCs de kernel foram obtidos de objetos Kbuild. Os quatro restantes vêm de exportações de módulos compilados. Para `qcom_dma_heaps`, o [manifesto parcial](../references/nx809j-partial-candidates/qcom_dma_heaps.json) agora permite 20 exportações de função verificadas por bytes, relocações externas e CRC. O [registro](../validation/qcom-dma-heaps-partial-export.json) conserva a verificação. A [comparação ampliada](memory-source-batch.md) ainda depende de CRC de diagnóstico e de um provedor parcial.

| Dependente | Funções | CRCs importados | CRCs exportados |
|---|---:|---:|---:|
| [qcom_ipc_logging](../validation/boot-qcom_ipc_logging-candidate.json) | 31/31 | 49/49 | 20/20 |
| [qcom_logbuf_boot_log](../validation/boot-qcom_logbuf_boot_log-candidate.json) | 4/4 | 17/17 | 0 |
| [qcom_logbuf_vendor_hooks](../validation/boot-qcom_logbuf_vendor_hooks-candidate.json) | 5/5 | 10/10 | 0 |

As três candidatas foram recompiladas com as exportações do novo minidump. A dependência transitiva parcial permanece registrada. Nenhuma candidata foi instalada ou testada no aparelho nesta rodada.

Para reproduzir, configure o ambiente descrito em [auditoria Kbuild](kbuild-crc-audit.md) e execute [build_boot_candidate.sh](../tools/build_boot_candidate.sh) com `minidump` e um diretório `OUT` novo. O relatório de provedores registra os CRCs gerados e a origem. O script de provedores aceita uma lista explícita de exportações apenas para provedores marcados como parciais.

## English

The minidump candidate matches the listed functions, CRCs and normalized sections offline. Twenty function exports from the partial `qcom_dma_heaps` provider are verified. Three direct dependents were rebuilt with the new minidump exports. All remain unsigned and untested on hardware in this round.
