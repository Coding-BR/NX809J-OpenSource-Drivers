# wcd9xxx_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wcd9xxx_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo reúne o controle Class H, a calibração e o relógio externo do codec WCD. A comparação reproduziu 33/33 CRCs, 31/31 funções e 5/5 exportações. As seções e relocações normalizadas coincidem, incluindo um intervalo de dados anônimos mapeado.

A ordem dos objetos na ligação reproduz a disposição do original. A compilação incluiu CONFIG_AUDIO_PRM. O teste local verificou cinco casos de consulta de calibração. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-wcd9xxx/SOURCE.md) · [Código](../drivers/wcd9xxx_dlkm/) · [Auditoria](../validation/wcd9xxx_dlkm-candidate.json) · [Funções](../validation/wcd9xxx_dlkm-function-comparison.json) · [Seções](../validation/wcd9xxx_dlkm-runtime-comparison.json) · [Teste](../validation/wcd9xxx_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-wcd9xxx_dlkm.pem).

## English

**Offline candidate.** The module combines WCD Class H control, calibration and external codec clocks. Comparison reproduced 33/33 CRCs, 31/31 functions and 5/5 exports. Normalized sections and relocations match, including one mapped anonymous data range.

The link object order reproduces the original layout. The build enabled CONFIG_AUDIO_PRM. Five host calibration lookup cases passed. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-wcd9xxx/SOURCE.md) · [Code](../drivers/wcd9xxx_dlkm/) · [Audit](../validation/wcd9xxx_dlkm-candidate.json) · [Functions](../validation/wcd9xxx_dlkm-function-comparison.json) · [Sections](../validation/wcd9xxx_dlkm-runtime-comparison.json) · [Test](../validation/wcd9xxx_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-wcd9xxx_dlkm.pem).
