# simple_amp_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](simple_amp_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo implementa o caminho do amplificador e seus controles SDCA. A comparação reproduziu 75/75 CRCs, 47/47 funções e 0/0 exportações. As seções e relocações normalizadas coincidem. As seções de dados anônimos foram comparadas por intervalos mapeados e relocações.

Teste no computador: `PASS: 5 simulated SDCA entity label checks`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-simple-amp/SOURCE.md) · [Código](../drivers/simple_amp_dlkm/) · [Auditoria](../validation/simple_amp_dlkm-candidate.json) · [Funções](../validation/simple_amp_dlkm-function-comparison.json) · [Seções](../validation/simple_amp_dlkm-runtime-comparison.json) · [Teste](../validation/simple_amp_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-simple_amp_dlkm.pem).

## English

**Offline candidate.** The module implements the amplifier path and its SDCA controls. Comparison reproduced 75/75 CRCs, 47/47 functions and 0/0 exports. Normalized sections and relocations match. Anonymous data sections were compared using mapped ranges and relocations.

Host test: `PASS: 5 simulated SDCA entity label checks`. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-simple-amp/SOURCE.md) · [Code](../drivers/simple_amp_dlkm/) · [Audit](../validation/simple_amp_dlkm-candidate.json) · [Functions](../validation/simple_amp_dlkm-function-comparison.json) · [Sections](../validation/simple_amp_dlkm-runtime-comparison.json) · [Test](../validation/simple_amp_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-simple_amp_dlkm.pem).
