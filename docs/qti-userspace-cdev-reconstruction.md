# qti_userspace_cdev · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti_userspace_cdev-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** Controle térmico por espaço de usuário. Coincidiram 6/6 funções, 12/12 CRCs e as seções e relocações normalizadas. O original não tem exportações. Passaram 9 verificações simuladas. A assinatura local Coding-BR PKCS#7 foi verificada.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes e patch](../references/nx809j-qti-userspace-cdev/SOURCE.md) · [Código](../drivers/qti_userspace_cdev/) · [Auditoria](../validation/qti_userspace_cdev-candidate.json) · [Funções](../validation/qti_userspace_cdev-function-comparison.json) · [Seções](../validation/qti_userspace_cdev-runtime-comparison.json) · [Teste](../validation/qti_userspace_cdev-host-test.txt) · [Certificado público](../certificates/coding-br-qti_userspace_cdev.pem).

## English

**Offline match.** The module implements a userspace-controlled cooling device. 6/6 functions, 12/12 CRCs and normalized sections and relocations matched. The original has no exports. 9 simulated checks passed. The local Coding-BR PKCS#7 signature was verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources and patch](../references/nx809j-qti-userspace-cdev/SOURCE.md) · [Code](../drivers/qti_userspace_cdev/) · [Audit](../validation/qti_userspace_cdev-candidate.json) · [Functions](../validation/qti_userspace_cdev-function-comparison.json) · [Sections](../validation/qti_userspace_cdev-runtime-comparison.json) · [Test](../validation/qti_userspace_cdev-host-test.txt) · [Public certificate](../certificates/coding-br-qti_userspace_cdev.pem).
