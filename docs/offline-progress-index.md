# Índice de progresso offline / Offline progress index

[Contagem de pendências / Remaining counts](../inventory/offline-remaining.md) · `python3 tools/summarize_offline_remaining.py`

[offline-progress.csv](../inventory/offline-progress.csv) reúne os 305 módulos de vendor_dlkm e os 111 exclusivos de vendor_boot. Os 224 módulos idênticos presentes nas duas imagens aparecem uma vez. O vínculo com relatórios usa o SHA-256 do módulo original.

O campo `historical_device_state` preserva o registro anterior de vendor_dlkm. Ele não indica o estado atual do aparelho. O índice não executa testes no smartphone.

## Estados / States

- `offline_match_source_crc` registra uma comparação normalizada aprovada com CRCs de importação produzidos a partir de objetos do kernel ou exportações de módulos compilados de fonte.
- `offline_match_with_stock_provider` registra uma comparação normalizada aprovada que ainda usa pelo menos um CRC de provedor original ou sondagem parcial.
- `offline_match_with_partial_provider` registra uma comparação normalizada aprovada com CRCs de exportação gerados de fonte de um provedor cuja implementação permanece parcial.
- `legacy_strict_report` e `legacy_normalized_report` reproduzem os resultados declarados nos relatórios anteriores, conforme seus campos de comparação. Não atestam a origem dos CRCs.
- `partial_report` indica que o relatório selecionado não satisfaz os critérios acima.
- `no_indexed_candidate` indica ausência de relatório candidato associado pelo hash. Pode haver pesquisas ou fontes em andamento.

Os estados descrevem evidências locais. Nenhum deles comprova funcionamento físico, aceitação pelo kernel ou equivalência completa. `best_report` aponta para o relatório escolhido e `report_count` conta os relatórios indexados para o hash. Quando falta um relatório com nome de candidato, o índice procura ensaios e revisões anteriores com hashes do original e da candidata e registra uma evidência como parcial. Essa busca conservadora não promove ensaios antigos a aprovação.

Execute `python3 tools/build_offline_progress_index.py` para regenerar o índice a partir dos inventários e relatórios versionados.

## English

The index covers 305 vendor_dlkm modules and 111 modules exclusive to vendor_boot, deduplicating the 224 identical overlaps. It links candidate reports by original SHA-256. When no candidate-named report exists, a matching earlier trial or review can be indexed as partial. The historical device state is preserved separately and is not a current device observation. Legacy classifications reflect reported checks without establishing CRC provenance. No index state proves kernel acceptance or physical operation.
