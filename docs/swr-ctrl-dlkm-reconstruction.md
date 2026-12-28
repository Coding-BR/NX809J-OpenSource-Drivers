# swr_ctrl_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](swr_ctrl_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo controla o mestre SoundWire e a divisão de relógio. A comparação reproduziu 101/101 CRCs, 61/61 funções e 1/1 exportações. As seções e relocações normalizadas coincidem.

Teste no computador: `PASS: 8 simulated SoundWire clock divider checks`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-swr-ctrl/SOURCE.md) · [Código](../drivers/swr_ctrl_dlkm/) · [Auditoria](../validation/swr_ctrl_dlkm-candidate.json) · [Funções](../validation/swr_ctrl_dlkm-function-comparison.json) · [Seções](../validation/swr_ctrl_dlkm-runtime-comparison.json) · [Teste](../validation/swr_ctrl_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-swr_ctrl_dlkm.pem).

## English

**Offline candidate.** The module controls the SoundWire master and clock division. Comparison reproduced 101/101 CRCs, 61/61 functions and 1/1 exports. Normalized sections and relocations match.

Host test: `PASS: 8 simulated SoundWire clock divider checks`. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-swr-ctrl/SOURCE.md) · [Code](../drivers/swr_ctrl_dlkm/) · [Audit](../validation/swr_ctrl_dlkm-candidate.json) · [Functions](../validation/swr_ctrl_dlkm-function-comparison.json) · [Sections](../validation/swr_ctrl_dlkm-runtime-comparison.json) · [Test](../validation/swr_ctrl_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-swr_ctrl_dlkm.pem).
