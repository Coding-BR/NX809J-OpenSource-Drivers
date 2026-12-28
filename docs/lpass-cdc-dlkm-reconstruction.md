# lpass_cdc_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](lpass_cdc_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo coordena o dispositivo e os recursos do codec LPASS. A comparação reproduziu 82/82 CRCs, 58/58 funções e 26/26 exportações. As seções e relocações normalizadas coincidem. As seções de dados anônimos foram comparadas por intervalos mapeados e relocações.

Teste no computador: `PASS: 5 simulated LPASS device matching checks`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-lpass-cdc/SOURCE.md) · [Código](../drivers/lpass_cdc_dlkm/) · [Auditoria](../validation/lpass_cdc_dlkm-candidate.json) · [Funções](../validation/lpass_cdc_dlkm-function-comparison.json) · [Seções](../validation/lpass_cdc_dlkm-runtime-comparison.json) · [Teste](../validation/lpass_cdc_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-lpass_cdc_dlkm.pem).

## English

**Offline candidate.** The module coordinates the LPASS codec device and resources. Comparison reproduced 82/82 CRCs, 58/58 functions and 26/26 exports. Normalized sections and relocations match. Anonymous data sections were compared using mapped ranges and relocations.

Host test: `PASS: 5 simulated LPASS device matching checks`. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-lpass-cdc/SOURCE.md) · [Code](../drivers/lpass_cdc_dlkm/) · [Audit](../validation/lpass_cdc_dlkm-candidate.json) · [Functions](../validation/lpass_cdc_dlkm-function-comparison.json) · [Sections](../validation/lpass_cdc_dlkm-runtime-comparison.json) · [Test](../validation/lpass_cdc_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-lpass_cdc_dlkm.pem).
