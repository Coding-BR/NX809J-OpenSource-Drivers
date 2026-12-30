# Revalidação estrita offline / Strict offline revalidation

## Português

A revisão recompilou fontes locais com o compilador Android fixado e gerou CRCs a partir das fontes do kernel e dos provedores. A aprovação exige correspondência das funções comparadas, seções normalizadas, versões de símbolos, exportações e dependências. O [índice](../validation/strict-provider-upgrades/index.json) aponta os relatórios e as comparações de cada módulo.

O índice estrito passou de 72 para 256 módulos. O inventário contém 265 de 416 módulos no estado de correspondência de fontes e CRCs, ante 263 antes destas rodadas. Parte do índice estrito reforça módulos já contabilizados. Os nove módulos restantes nesse estado têm evidências históricas fora do índice estrito.

As duas últimas rodadas aprovaram 11 compilações com oito entradas novas no índice e 40 compilações com 19 entradas novas, incluindo dependências. As [especificações de compilação](../references/strict-legacy-build-specs.json) e os [CRC de fontes fixadas](../references/strict-legacy-kernel-sources.json) registram os insumos. O [qcom_hwspinlock](qcom-hwspinlock-reconstruction.md) também passou em 6/6 funções e 17 CRCs.

Nenhum módulo foi instalado ou carregado no aparelho nesta rodada. A comparação offline não comprova comportamento físico ou equivalência funcional integral.

## English

The review rebuilt local sources with the pinned Android compiler and generated CRCs from kernel and provider sources. Approval requires matching compared functions, normalized sections, symbol versions, exports and dependencies. The [index](../validation/strict-provider-upgrades/index.json) links each module's report and comparisons.

The strict index grew from 72 to 256 modules. The inventory has 265 of 416 modules in the source-and-CRC match state, up from 263 before these rounds. Much of the strict index strengthens evidence for modules already counted. Nine modules in that state have historical evidence outside the strict index.

The last two batches passed 11 builds with eight new index entries and 40 builds with 19 new entries, including dependencies. The [build specifications](../references/strict-legacy-build-specs.json) and [pinned source CRC inputs](../references/strict-legacy-kernel-sources.json) record the inputs. [qcom_hwspinlock](qcom-hwspinlock-reconstruction.md) also passed 6/6 functions and 17 CRCs.

No modules were installed or loaded on the device in this round. Offline comparison does not establish physical behavior or full functional equivalence.

## Exceções / Exceptions

O [registro de exceções](../validation/strict-revalidation-exceptions-2026-12-31.json) preserva as tentativas anteriores de coresight-dummy e bam_dma. Uma [nova variante de coresight-dummy](coresight-dummy-prefix-source-abi.md) passou após corrigir a assinatura do callback. bam_dma permanece fora da aprovação. As diferenças foram preservadas para revisão. O [mapa de símbolos de LED](../references/nx809j-leds-qcom-lpg-source-abi/symbol-map.json) foi ajustado à saída do compilador atual e a comparação estrita passou. A fonte do driver permaneceu inalterada.

The [exception record](../validation/strict-revalidation-exceptions-2026-12-31.json) preserves the earlier coresight-dummy and bam_dma attempts. A [new coresight-dummy variant](coresight-dummy-prefix-source-abi.md) passed after correcting the callback signature. bam_dma remains outside approval. Their differences remain available for review. The [LED symbol map](../references/nx809j-leds-qcom-lpg-source-abi/symbol-map.json) was corrected for the current compiler output and strict comparison passed. Driver source was unchanged.

## Pendências / Remaining work

O [inventário](../inventory/offline-progress.csv) mantém 52 relatórios estritos legados, 22 normalizados legados, 45 parciais, 27 sem candidata indexada, cinco com provedor parcial e um com provedor de estoque. Cada entrada precisa de análise própria. As [fontes USBSS revisadas](wcd-usbss-i2c-review.md) e as [pistas ZTE](zte-source-leads.md) ainda não demonstraram correspondência integral.

The [inventory](../inventory/offline-progress.csv) retains 52 legacy strict reports, 22 legacy normalized reports, 45 partial reports, 27 without an indexed candidate, five with a partial provider and one with a stock provider. Each entry needs individual review. The [USBSS sources](wcd-usbss-i2c-review.md) and [ZTE leads](zte-source-leads.md) have yet to establish a full match.

## Conferência / Verification

~~~sh
python3 tools/audit_strict_provider_index.py
python3 -m unittest discover -s tests
~~~
