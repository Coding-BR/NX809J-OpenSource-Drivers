# cpu_hotplug · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](cpu_hotplug-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** O módulo implementa o dispositivo de resfriamento por hotplug de CPU. Com Clang Android r536225 build 12833971, coincidiram 10/10 funções, 28/28 CRCs de versões e as seções e relocações normalizadas. Não há exportações no módulo original. Dez verificações simuladas do controle de resfriamento passaram. A assinatura local PKCS#7 Coding-BR foi verificada.

A versão de release em `vermagic` difere. Os CRCs foram obtidos da tabela diagnóstica. A aceitação pelo kernel e o comportamento físico continuam sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes e patch](../references/nx809j-cpu-hotplug/SOURCE.md) · [Código](../drivers/cpu_hotplug/) · [Auditoria](../validation/cpu_hotplug-candidate.json) · [Funções](../validation/cpu_hotplug-function-comparison.json) · [Seções](../validation/cpu_hotplug-runtime-comparison.json) · [Teste](../validation/cpu_hotplug-host-test.txt) · [Certificado público](../certificates/coding-br-cpu_hotplug.pem).

## English

**Offline match.** The module implements a CPU hotplug cooling device. With Android Clang r536225 build 12833971, 10/10 functions, 28/28 version CRCs and normalized sections and relocations matched. The stock module has no exports. Ten simulated cooling-control checks passed. The local Coding-BR PKCS#7 signature was verified.

The `vermagic` release string differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. No module was installed or loaded.

[Sources and patch](../references/nx809j-cpu-hotplug/SOURCE.md) · [Code](../drivers/cpu_hotplug/) · [Audit](../validation/cpu_hotplug-candidate.json) · [Functions](../validation/cpu_hotplug-function-comparison.json) · [Sections](../validation/cpu_hotplug-runtime-comparison.json) · [Test](../validation/cpu_hotplug-host-test.txt) · [Public certificate](../certificates/coding-br-cpu_hotplug.pem).
