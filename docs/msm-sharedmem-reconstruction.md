# msm_sharedmem · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm_sharedmem-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** Mapeamento de memória compartilhada via UIO. Coincidiram 5/5 funções, 18/18 CRCs e 0/0 exportações. As seções e relocações normalizadas coincidiram. O teste simulado e a assinatura local Coding-BR PKCS#7 foram verificados.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-msm_sharedmem/SOURCE.md) · [Código](../drivers/msm_sharedmem/) · [Auditoria](../validation/msm_sharedmem-candidate.json) · [Funções](../validation/msm_sharedmem-function-comparison.json) · [Seções](../validation/msm_sharedmem-runtime-comparison.json) · [Teste](../validation/msm_sharedmem-host-test.txt) · [Certificado público](../certificates/coding-br-msm_sharedmem.pem).

## English

**Offline match.** UIO shared memory mapping. 5/5 functions, 18/18 CRCs and 0/0 exports matched. Normalized sections and relocations matched. The simulated test and local Coding-BR PKCS#7 signature were verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-msm_sharedmem/SOURCE.md) · [Code](../drivers/msm_sharedmem/) · [Audit](../validation/msm_sharedmem-candidate.json) · [Functions](../validation/msm_sharedmem-function-comparison.json) · [Sections](../validation/msm_sharedmem-runtime-comparison.json) · [Test](../validation/msm_sharedmem-host-test.txt) · [Public certificate](../certificates/coding-br-msm_sharedmem.pem).
