# swr_haptics_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](swr_haptics_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo define acesso aos registradores do dispositivo háptico. A comparação reproduziu 41/41 CRCs, 21/21 funções e 0/0 exportações. As seções e relocações normalizadas coincidem.

Teste no computador: `PASS: 7 simulated SoundWire haptics register checks`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-swr-haptics/SOURCE.md) · [Código](../drivers/swr_haptics_dlkm/) · [Auditoria](../validation/swr_haptics_dlkm-candidate.json) · [Funções](../validation/swr_haptics_dlkm-function-comparison.json) · [Seções](../validation/swr_haptics_dlkm-runtime-comparison.json) · [Teste](../validation/swr_haptics_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-swr_haptics_dlkm.pem).

## English

**Offline candidate.** The module defines access to haptics device registers. Comparison reproduced 41/41 CRCs, 21/21 functions and 0/0 exports. Normalized sections and relocations match.

Host test: `PASS: 7 simulated SoundWire haptics register checks`. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-swr-haptics/SOURCE.md) · [Code](../drivers/swr_haptics_dlkm/) · [Audit](../validation/swr_haptics_dlkm-candidate.json) · [Functions](../validation/swr_haptics_dlkm-function-comparison.json) · [Sections](../validation/swr_haptics_dlkm-runtime-comparison.json) · [Test](../validation/swr_haptics_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-swr_haptics_dlkm.pem).
