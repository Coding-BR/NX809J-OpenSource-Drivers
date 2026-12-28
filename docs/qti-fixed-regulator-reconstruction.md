# qti-fixed-regulator · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-fixed-regulator-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** O regulador fixo oferece controle por clock ou domínio de energia. A base local recebeu a integração QTI. Coincidiram 9/9 funções, 29/29 CRCs e as seções e relocações normalizadas. O original não tem exportações. Dez verificações simuladas passaram e a assinatura local Coding-BR PKCS#7 foi verificada.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes e patches](../references/nx809j-qti-fixed-regulator/SOURCE.md) · [Código](../drivers/qti-fixed-regulator/) · [Auditoria](../validation/qti-fixed-regulator-candidate.json) · [Funções](../validation/qti-fixed-regulator-function-comparison.json) · [Seções](../validation/qti-fixed-regulator-runtime-comparison.json) · [Teste](../validation/qti-fixed-regulator-host-test.txt) · [Certificado público](../certificates/coding-br-qti-fixed-regulator.pem).

## English

**Offline match.** The fixed regulator supports clock or power-domain control. The local base received the QTI integration. 9/9 functions, 29/29 CRCs and normalized sections and relocations matched. The original has no exports. Ten simulated checks passed and the local Coding-BR PKCS#7 signature was verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources and patches](../references/nx809j-qti-fixed-regulator/SOURCE.md) · [Code](../drivers/qti-fixed-regulator/) · [Audit](../validation/qti-fixed-regulator-candidate.json) · [Functions](../validation/qti-fixed-regulator-function-comparison.json) · [Sections](../validation/qti-fixed-regulator-runtime-comparison.json) · [Test](../validation/qti-fixed-regulator-host-test.txt) · [Public certificate](../certificates/coding-br-qti-fixed-regulator.pem).
