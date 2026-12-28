# qcom_glink_spss · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom_glink_spss-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** O módulo oferece o transporte GLINK para SPSS. Coincidiram 13/13 funções, 40/40 CRCs, 2/2 exportações e as seções e relocações normalizadas. Dez verificações simuladas de FIFO passaram. A assinatura local Coding-BR PKCS#7 foi verificada.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qcom-glink-spss/SOURCE.md) · [Código](../drivers/qcom_glink_spss/) · [Auditoria](../validation/qcom_glink_spss-candidate.json) · [Funções](../validation/qcom_glink_spss-function-comparison.json) · [Seções](../validation/qcom_glink_spss-runtime-comparison.json) · [Teste](../validation/qcom_glink_spss-host-test.txt) · [Certificado público](../certificates/coding-br-qcom_glink_spss.pem).

## English

**Offline match.** The module provides GLINK transport for SPSS. 13/13 functions, 40/40 CRCs, 2/2 exports and normalized sections and relocations matched. Ten simulated FIFO checks passed. The local Coding-BR PKCS#7 signature was verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qcom-glink-spss/SOURCE.md) · [Code](../drivers/qcom_glink_spss/) · [Audit](../validation/qcom_glink_spss-candidate.json) · [Functions](../validation/qcom_glink_spss-function-comparison.json) · [Sections](../validation/qcom_glink_spss-runtime-comparison.json) · [Test](../validation/qcom_glink_spss-host-test.txt) · [Public certificate](../certificates/coding-br-qcom_glink_spss.pem).
