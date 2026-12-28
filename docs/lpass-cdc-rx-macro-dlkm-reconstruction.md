# lpass_cdc_rx_macro_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](lpass_cdc_rx_macro_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo controla o caminho de áudio LPASS RX. A comparação reproduziu 93/93 CRCs, 64/64 funções e 1/1 exportação. As seções e relocações normalizadas coincidem.

A compilação usou Android Clang 19 r536225, build 12833971. A versão anterior disponível produzia diferenças nas funções. O teste local verificou seis casos de modo de fone. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

Para obter o compilador fixado em uma pasta nova, use [o script](../tools/fetch_android_clang_12833971.sh). Ele baixa e extrai o pacote oficial, com aproximadamente 3,6 GB descompactados. Inclua o diretório bin do compilador no início de PATH ao compilar.

[Fontes](../references/nx809j-lpass-rx/SOURCE.md) · [Código](../drivers/lpass_cdc_rx_macro_dlkm/) · [Auditoria](../validation/lpass_cdc_rx_macro_dlkm-candidate.json) · [Funções](../validation/lpass_cdc_rx_macro_dlkm-function-comparison.json) · [Seções](../validation/lpass_cdc_rx_macro_dlkm-runtime-comparison.json) · [Teste](../validation/lpass_cdc_rx_macro_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-lpass_cdc_rx_macro_dlkm.pem).

## English

**Offline candidate.** The module controls the LPASS RX audio path. Comparison reproduced 93/93 CRCs, 64/64 functions and 1/1 export. Normalized sections and relocations match.

The build used Android Clang 19 r536225, build 12833971. The previously available build produced function differences. Six local ear mode cases passed. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

Use [the script](../tools/fetch_android_clang_12833971.sh) to obtain the pinned compiler in a new directory. It downloads and extracts the official package, approximately 3.6 GB uncompressed. Place its bin directory first in PATH when building.

[Sources](../references/nx809j-lpass-rx/SOURCE.md) · [Code](../drivers/lpass_cdc_rx_macro_dlkm/) · [Audit](../validation/lpass_cdc_rx_macro_dlkm-candidate.json) · [Functions](../validation/lpass_cdc_rx_macro_dlkm-function-comparison.json) · [Sections](../validation/lpass_cdc_rx_macro_dlkm-runtime-comparison.json) · [Test](../validation/lpass_cdc_rx_macro_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-lpass_cdc_rx_macro_dlkm.pem).
