# Memória e Gunyah · reconstrução offline

As fontes foram compiladas com Kbuild para AArch64 e comparadas com os módulos originais do inventário NX809J. Os manifestos guardam a revisão, o endereço e o SHA-256 de cada fonte. Os relatórios registram a origem de cada CRC. Os candidatos permanecem sem assinatura e não foram instalados ou testados no aparelho nesta rodada.

| Módulo | Funções nomeadas iguais | CRCs de importação | CRCs de exportação | Estado |
|---|---:|---:|---:|---|
| [secure_buffer](../validation/boot-secure_buffer-candidate.json) | 37/37 | 39/39 | 3/3 | Fonte |
| [gh_mem_notifier](../validation/boot-gh_mem_notifier-candidate.json) | 5/5 | 6/6 | 2/2 | Fonte |
| [gh_rm_heap_manager](../validation/boot-gh_rm_heap_manager-candidate.json) | 8/8 | 19/19 | 4/4 | Fonte |
| [mem_buf_dev](../validation/boot-mem_buf_dev-candidate.json) | 116/116 | 104/104 | 67/67 | Fonte |
| [deferred-free-helper](../validation/boot-deferred-free-helper-candidate.json) | 6/6 | 18/18 | 1/1 | Parcial |
| [qcom_dma_heaps](../validation/boot-qcom_dma_heaps-candidate.json) | 81/81 | 114/114 | 21/21 | Parcial |

“Fonte” indica que os CRCs foram gerados de fontes e coincidiram, incluindo os provedores declarados. A comparação também verifica as seções de execução normalizadas e os metadados registrados. A contagem de funções usa nomes únicos. O resultado não comprova aceitação pelo kernel ou funcionamento no hardware.

## Divergências e ajustes

Em `mem_buf_dev`, a anotação `ANDROID_KABI_DECLONLY(mem_buf_vmperm)` reproduz os CRCs de exportação do tipo opaco. O manifesto registra a alteração aplicada durante o build e a adaptação do caminho de rastreamento. A estrutura original permanece preservada.

Em `deferred-free-helper`, o CRC gerado para `sched_set_normal` foi `0x6f137c35` e o original é `0x22433bac`. Em `qcom_dma_heaps`, `sched_setattr` gerou `0x21cb191c` e o original é `0xf221af0f`. Os dois valores originais foram usados exclusivamente para a comparação diagnóstica. A dependência parcial de `deferred-free-helper` também impede classificar `qcom_dma_heaps` como completo.

O build de `qcom_dma_heaps` registra as adaptações de rastreamento e instrumentação do fornecedor. A comparação normaliza números de linha das etiquetas de alocação. Vinte exportações de função foram verificadas para uso diagnóstico por dependentes. A exportação de dados não integra essa lista.

## Reprodução

Os [manifestos](../references/nx809j-boot-candidates/) e [a auditoria Kbuild](kbuild-crc-audit.md) descrevem os insumos. Com o ambiente preparado, execute `tools/build_boot_candidate.sh NOME` com um diretório `OUT` novo. Os manifestos parciais declaram cada CRC original empregado no diagnóstico. A ferramenta exige que os CRCs de origem e de referência continuem iguais aos valores registrados.

## English

Four candidates match the compared functions, normalized runtime sections, metadata and source-generated CRCs offline. The two partial candidates each require one stock scheduler CRC for diagnostics. `qcom_dma_heaps` also depends on the partial `deferred-free-helper`. The manifests preserve source revisions, hashes and build-time changes. All candidates remain unsigned and untested on the device in this round.
