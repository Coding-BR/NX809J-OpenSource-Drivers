# Fontes ZTE em investigação / ZTE source leads

## Português

Cinco fontes públicas da revisão Coding-BR fixada no [manifesto](../references/nx809j-zte-source-leads/manifest.json) foram compiladas como ensaios diagnósticos. A comparação com os módulos originais encontrou os resultados abaixo.

| Módulo | Funções coincidentes | Layout |
| --- | ---: | --- |
| zte_imem_info | 3/6 | Divergente |
| zte_sensor_sensitivity | 0/21 | Divergente |
| zte_ramdisk_reboot | 4/13 | Divergente |
| zte_ir | 0/8 | Divergente |
| zte_led | 4/58 | Divergente |

As fontes estão em [referências](../references/nx809j-zte-source-leads/). O manifesto registra URLs, revisões, licenças, hashes e nomes das funções coincidentes. Os ensaios fornecem CRCs de importação do original para permitir a comparação diagnóstica. Isso limita a evidência de compatibilidade ABI. Os avisos de símbolos não resolvidos ficam no log de compilação.

Nenhuma dessas cinco fontes entrou na contagem de candidatas aprovadas. A próxima revisão precisa explicar as diferenças de funções e layout, com atenção especial ao fluxo de gravação do sinalizador de reboot. Nenhum módulo foi instalado ou carregado.

Para repetir, use `tools/probe_zte_source_leads.sh` com `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `TEST_PYTHON` e um caminho novo em `OUT`.

## English

Five public sources from the pinned Coding-BR revision in the [manifest](../references/nx809j-zte-source-leads/manifest.json) were compiled as diagnostic probes. The table records matching function byte sequences and selected layout results against stock modules.

The [reference files](../references/nx809j-zte-source-leads/) and manifest preserve source URLs, revisions, licenses, hashes and matching function names. The probes supply stock import CRCs to modpost for comparison. This limits ABI evidence. Unresolved-symbol warnings remain in the build logs.

None of these five sources is counted as an approved candidate. Further review must explain function and layout differences, especially the reboot flag write path. No module was installed or loaded.

Repeat with `tools/probe_zte_source_leads.sh`, setting `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `TEST_PYTHON` and a new `OUT` path.
