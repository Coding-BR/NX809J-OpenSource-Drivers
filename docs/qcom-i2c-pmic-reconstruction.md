# qcom-i2c-pmic · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-i2c-pmic-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** Controlador de interrupções do PMIC via I2C. Coincidiram 16/16 funções, 39/39 CRCs e 0/0 exportações. As seções e relocações normalizadas coincidiram. O teste simulado e a assinatura local Coding-BR PKCS#7 foram verificados.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qcom-i2c-pmic/SOURCE.md) · [Código](../drivers/qcom-i2c-pmic/) · [Auditoria](../validation/qcom-i2c-pmic-candidate.json) · [Funções](../validation/qcom-i2c-pmic-function-comparison.json) · [Seções](../validation/qcom-i2c-pmic-runtime-comparison.json) · [Teste](../validation/qcom-i2c-pmic-host-test.txt) · [Certificado público](../certificates/coding-br-qcom-i2c-pmic.pem).

## English

**Offline match.** I2C PMIC interrupt controller. 16/16 functions, 39/39 CRCs and 0/0 exports matched. Normalized sections and relocations matched. The simulated test and local Coding-BR PKCS#7 signature were verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qcom-i2c-pmic/SOURCE.md) · [Code](../drivers/qcom-i2c-pmic/) · [Audit](../validation/qcom-i2c-pmic-candidate.json) · [Functions](../validation/qcom-i2c-pmic-function-comparison.json) · [Sections](../validation/qcom-i2c-pmic-runtime-comparison.json) · [Test](../validation/qcom-i2c-pmic-host-test.txt) · [Public certificate](../certificates/coding-br-qcom-i2c-pmic.pem).
