# qti_cpufreq_cdev · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti_cpufreq_cdev-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** Controle térmico de frequência da CPU. Coincidiram 9/9 funções, 29/29 CRCs e as seções e relocações normalizadas. O original não tem exportações. Passaram 12 verificações simuladas. A assinatura local Coding-BR PKCS#7 foi verificada.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes e patch](../references/nx809j-qti-cpufreq-cdev/SOURCE.md) · [Código](../drivers/qti_cpufreq_cdev/) · [Auditoria](../validation/qti_cpufreq_cdev-candidate.json) · [Funções](../validation/qti_cpufreq_cdev-function-comparison.json) · [Seções](../validation/qti_cpufreq_cdev-runtime-comparison.json) · [Teste](../validation/qti_cpufreq_cdev-host-test.txt) · [Certificado público](../certificates/coding-br-qti_cpufreq_cdev.pem).

## English

**Offline match.** The module implements a CPU frequency cooling device. 9/9 functions, 29/29 CRCs and normalized sections and relocations matched. The original has no exports. 12 simulated checks passed. The local Coding-BR PKCS#7 signature was verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources and patch](../references/nx809j-qti-cpufreq-cdev/SOURCE.md) · [Code](../drivers/qti_cpufreq_cdev/) · [Audit](../validation/qti_cpufreq_cdev-candidate.json) · [Functions](../validation/qti_cpufreq_cdev-function-comparison.json) · [Sections](../validation/qti_cpufreq_cdev-runtime-comparison.json) · [Test](../validation/qti_cpufreq_cdev-host-test.txt) · [Public certificate](../certificates/coding-br-qti_cpufreq_cdev.pem).
