# Revisão adicional / Additional review

[Fontes, hashes e resultados / Sources, hashes and results](sources.json)

Os caminhos de revisão indicam os arquivos locais utilizados na pesquisa. O caminho vendor em .build aponta para o projeto original preservado. O campo public_comparison informa se a revisão pública tem os mesmos bytes. Os arquivos temporários de pesquisa não são distribuídos neste diretório. As URLs apontam para revisões fixas. Os candidatos aprovados têm fontes e relatórios próprios. As tentativas iniciais de HDMI, SWR DMIC, QCrypto e QRNG foram substituídas pelos respectivos relatórios offline.

A tentativa de `qce50_dlkm` com cabeçalhos SPS históricos e declarações inferidas comparou 37 das 59 funções originais. O ABI externo permanece pendente. A nova tentativa de `zsmalloc` encontrou exportações duplicadas do kernel e tracepoints não resolvidos. Os demais resultados registram as diferenças ou dependências ausentes.

Review paths identify the local files used for research. The .build vendor path points to the preserved original project. The public_comparison field indicates whether the public revision has identical bytes. Temporary research files are not distributed in this directory. URLs point to pinned revisions. Accepted candidates have separate sources and reports. Initial HDMI, SWR DMIC, QCrypto and QRNG attempts were superseded by their offline reports.

The `qce50_dlkm` attempt with historical SPS headers and inferred declarations matched 37 of 59 original functions. The external ABI remains unresolved. The `zsmalloc` retry encountered duplicate built-in exports and unresolved tracepoints. Other results record differences or missing dependencies.

O teste adicional de `swr_haptics_dlkm` com um cabeçalho histórico comparou 19/21 funções e manteve diferenças de CRC e seções. / An additional `swr_haptics_dlkm` build with a historical header matched 19/21 functions and retained CRC and section differences.
