# PDR · fontes e configuração / sources and configuration

A fonte e as origens estão registradas em [PDR](../nx809j-pdr-interface/SOURCE.md). O [manifesto](sources.json) fixa os arquivos usados e o [cabeçalho local](build-config.h) define o intervalo diagnóstico de 9.000 ms. O módulo original usa um intervalo de 2.250 jiffies com HZ=250. A opção de tratamento de timeout foi habilitada para reproduzir os imports observados. A cadeia usa Remoteproc parcial.

The [PDR source record](../nx809j-pdr-interface/SOURCE.md) documents upstream origins. The local [build header](build-config.h) sets a diagnostic 9,000 ms interval. The original module uses 2,250 jiffies at HZ=250. The timeout handling option is enabled to reproduce the observed imports. Remoteproc remains partial in this chain.
