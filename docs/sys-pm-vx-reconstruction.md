# sys_pm_vx · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](sys-pm-vx-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com revisão do provedor pendente.** O módulo monitora condições que impedem o repouso de energia. As 22/22 funções, 42/42 CRCs de importação e 2/2 exportações coincidem. As seções e relocações comparadas coincidem após normalizar linhas de alocação. A assinatura local Coding-BR PKCS#7 foi verificada.

As tabelas de seis plataformas foram recuperadas das relocações do binário e verificadas no candidato. Doze verificações de tabelas passaram no computador. Os três CRCs importados de `qcom_stats` coincidem com as exportações do provedor original. Os CRCs de `qmp_get`, `qmp_put` e `qmp_send` coincidem entre os módulos, mas o binário de `qcom_aoss` não foi localizado. A atribuição ao provedor foi inferida dos metadados de dependência.

A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a comunicação QMP seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-sys-pm-vx/SOURCE.md) · [Código](../drivers/sys_pm_vx/) · [Auditoria](../validation/sys-pm-vx-candidate.json) · [Funções](../validation/sys-pm-vx-function-comparison.json) · [Seções](../validation/sys-pm-vx-runtime-comparison.json) · [Provedores](../validation/sys-pm-vx-provider-abi.json) · [Certificado](../certificates/coding-br-sys-pm-vx.pem)

## English

**Offline comparison passed with provider review pending.** The module monitors conditions preventing power-state sleep. All 22 functions, 42 import CRCs and 2 exports match. Compared sections and relocations match after normalizing allocation lines. The local Coding-BR PKCS#7 signature was verified.

Tables for six platforms were recovered from binary relocations and verified in the candidate. Twelve host table checks passed. Three imported `qcom_stats` CRCs match original provider exports. The CRCs for `qmp_get`, `qmp_put` and `qmp_send` match between modules, but the `qcom_aoss` binary was not located. Provider ownership was inferred from dependency metadata.

The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and QMP communication remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-sys-pm-vx/SOURCE.md) · [Code](../drivers/sys_pm_vx/) · [Audit](../validation/sys-pm-vx-candidate.json) · [Functions](../validation/sys-pm-vx-function-comparison.json) · [Sections](../validation/sys-pm-vx-runtime-comparison.json) · [Providers](../validation/sys-pm-vx-provider-abi.json) · [Certificate](../certificates/coding-br-sys-pm-vx.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/sys_pm_vx.ko STATS_PROVIDER=/path/qcom_stats.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_sys_pm_vx.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-sys-pm-vx-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
