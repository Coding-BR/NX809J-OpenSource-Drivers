# spf_core_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](spf_core_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo fornece serviços centrais de áudio e votos de relógio CDC. A comparação reproduziu 36/36 CRCs, 15/15 funções e 5/5 exportações. As seções e relocações normalizadas coincidem.

Teste no computador: `PASS: 6 simulated CDC clock vote checks`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-spf-core/SOURCE.md) · [Código](../drivers/spf_core_dlkm/) · [Auditoria](../validation/spf_core_dlkm-candidate.json) · [Funções](../validation/spf_core_dlkm-function-comparison.json) · [Seções](../validation/spf_core_dlkm-runtime-comparison.json) · [Teste](../validation/spf_core_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-spf_core_dlkm.pem).

## English

**Offline candidate.** The module provides core audio services and CDC clock votes. Comparison reproduced 36/36 CRCs, 15/15 functions and 5/5 exports. Normalized sections and relocations match.

Host test: `PASS: 6 simulated CDC clock vote checks`. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-spf-core/SOURCE.md) · [Code](../drivers/spf_core_dlkm/) · [Audit](../validation/spf_core_dlkm-candidate.json) · [Functions](../validation/spf_core_dlkm-function-comparison.json) · [Sections](../validation/spf_core_dlkm-runtime-comparison.json) · [Test](../validation/spf_core_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-spf_core_dlkm.pem).
