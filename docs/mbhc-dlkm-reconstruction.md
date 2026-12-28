# mbhc_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](mbhc_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo trata a detecção de plugues e botões de fones. A comparação reproduziu 42/42 CRCs, 37/37 funções e 15/15 exportações. As seções e relocações normalizadas coincidem.

A compilação incluiu o detector ADC e a integração USB-C WCD USBSS. O teste local verificou oito casos de máscara de botões. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-mbhc/SOURCE.md) · [Código](../drivers/mbhc_dlkm/) · [Auditoria](../validation/mbhc_dlkm-candidate.json) · [Funções](../validation/mbhc_dlkm-function-comparison.json) · [Seções](../validation/mbhc_dlkm-runtime-comparison.json) · [Teste](../validation/mbhc_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-mbhc_dlkm.pem).

## English

**Offline candidate.** The module handles headset plug and button detection. Comparison reproduced 42/42 CRCs, 37/37 functions and 15/15 exports. Normalized sections and relocations match.

The build included ADC detection and WCD USBSS USB-C integration. Eight local button mask cases passed. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-mbhc/SOURCE.md) · [Code](../drivers/mbhc_dlkm/) · [Audit](../validation/mbhc_dlkm-candidate.json) · [Functions](../validation/mbhc_dlkm-function-comparison.json) · [Sections](../validation/mbhc_dlkm-runtime-comparison.json) · [Test](../validation/mbhc_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-mbhc_dlkm.pem).
