# qcom-pmic-ecid · Reconstrução / Reconstruction

> **Atualização / Update** Uma variante corrigida foi preparada localmente. / A corrected variant was prepared locally. [Correção e pré-verificação / Fix and preflight](qcom-pmic-ecid-managed-preflight.md). [Ensaio posterior / Subsequent trial](qcom-pmic-ecid-managed-device-trial.md) confirmou a variante ativa. / The corrected variant is live.

## Português

**Correspondência offline.** Exposição do identificador ECID do PMIC. Coincidiram 5/5 funções, 22/22 CRCs e 0/0 exportações. As seções e relocações normalizadas coincidiram. O teste simulado e a assinatura local Coding-BR PKCS#7 foram verificados.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nada foi instalado ou carregado.

[Fontes](../references/nx809j-qcom-pmic-ecid/SOURCE.md) · [Código](../drivers/qcom-pmic-ecid/) · [Auditoria](../validation/qcom-pmic-ecid-candidate.json) · [Funções](../validation/qcom-pmic-ecid-function-comparison.json) · [Seções](../validation/qcom-pmic-ecid-runtime-comparison.json) · [Teste](../validation/qcom-pmic-ecid-host-test.txt) · [Certificado público](../certificates/coding-br-qcom-pmic-ecid.pem).

## English

**Offline match.** PMIC ECID identification. 5/5 functions, 22/22 CRCs and 0/0 exports matched. Normalized sections and relocations matched. The simulated test and local Coding-BR PKCS#7 signature were verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded.

[Sources](../references/nx809j-qcom-pmic-ecid/SOURCE.md) · [Code](../drivers/qcom-pmic-ecid/) · [Audit](../validation/qcom-pmic-ecid-candidate.json) · [Functions](../validation/qcom-pmic-ecid-function-comparison.json) · [Sections](../validation/qcom-pmic-ecid-runtime-comparison.json) · [Test](../validation/qcom-pmic-ecid-host-test.txt) · [Public certificate](../certificates/coding-br-qcom-pmic-ecid.pem).
