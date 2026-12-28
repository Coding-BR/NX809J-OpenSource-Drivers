# rdbg · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rdbg-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** Canal de depuração remota com filas de memória compartilhada. Coincidiram 8/8 funções, 36/36 CRCs e 0/0 exportações. As seções e relocações normalizadas coincidiram. O teste simulado e a assinatura local Coding-BR PKCS#7 foram verificados.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-rdbg/SOURCE.md) · [Código](../drivers/rdbg/) · [Auditoria](../validation/rdbg-candidate.json) · [Funções](../validation/rdbg-function-comparison.json) · [Seções](../validation/rdbg-runtime-comparison.json) · [Teste](../validation/rdbg-host-test.txt) · [Certificado público](../certificates/coding-br-rdbg.pem).

## English

**Offline match.** Remote debugging channel using shared memory queues. 8/8 functions, 36/36 CRCs and 0/0 exports matched. Normalized sections and relocations matched. The simulated test and local Coding-BR PKCS#7 signature were verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-rdbg/SOURCE.md) · [Code](../drivers/rdbg/) · [Audit](../validation/rdbg-candidate.json) · [Functions](../validation/rdbg-function-comparison.json) · [Sections](../validation/rdbg-runtime-comparison.json) · [Test](../validation/rdbg-host-test.txt) · [Public certificate](../certificates/coding-br-rdbg.pem).
