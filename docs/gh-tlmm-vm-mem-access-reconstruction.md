# gh_tlmm_vm_mem_access · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](gh-tlmm-vm-mem-access-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com revisão de ABI pendente.** O módulo gerencia notificações e descritores de memória TLMM entre máquinas virtuais Gunyah. As nove funções, 34 CRCs de importação, dependências declaradas e seções e relocações verificadas coincidem com o original. Não há exportações. Oito verificações simuladas de descritores e chamadas ao provedor passaram. A assinatura PKCS#7 local Coding-BR foi verificada.

A compilação habilita as opções de Gunyah necessárias ao binário original. A propriedade dos símbolos de `gh_rm_drv`, `gh_mem_notifier` e `pinctrl-msm` foi inferida das dependências originais. Os binários desses provedores não estavam disponíveis para comparação direta.

O código de referência retorna `ERR_PTR(ENOMEM)` em dois caminhos de falha de alocação. O valor positivo não é reconhecido por `IS_ERR` e pode causar acesso inválido no chamador. O teste local registra esse comportamento sem dereferenciar o valor. O [patch opcional](../references/nx809j-gh-tlmm-vm-mem-access/fix-allocation-errors.patch) propõe o sinal negativo e permanece fora do candidato comparado. O comportamento do patch no aparelho segue sem teste.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, o hipervisor e o hardware seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI review pending.** The module manages TLMM memory notifications and descriptors across Gunyah virtual machines. All nine functions, 34 import CRCs, declared dependencies, and checked sections and relocations match the original. There are no exports. Eight simulated descriptor and provider-call checks passed. The local Coding-BR PKCS#7 signature was verified.

The build enables the Gunyah options needed to match the original binary. Symbol ownership for `gh_rm_drv`, `gh_mem_notifier` and `pinctrl-msm` was inferred from the original dependencies. Those provider binaries were unavailable for direct comparison.

The reference code returns `ERR_PTR(ENOMEM)` in two allocation failure paths. The positive value is not recognized by `IS_ERR` and can cause an invalid access in the caller. The local test records this behavior without dereferencing the value. The [optional patch](../references/nx809j-gh-tlmm-vm-mem-access/fix-allocation-errors.patch) proposes the negative sign and remains outside the compared candidate. Its behavior on the device remains untested.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance, the hypervisor and hardware remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-gh-tlmm-vm-mem-access/SOURCE.md) · [Código / Code](../drivers/gh_tlmm_vm_mem_access/) · [Auditoria / Audit](../validation/gh-tlmm-vm-mem-access-candidate.json) · [Funções / Functions](../validation/gh-tlmm-vm-mem-access-function-comparison.json) · [Seções / Sections](../validation/gh-tlmm-vm-mem-access-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-gh-tlmm-vm-mem-access.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gh_tlmm_vm_mem_access.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gh_tlmm_vm_mem_access.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-gh-tlmm-vm-mem-access-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 9/9 funções brutas, 24 CRCs do kernel, 10 CRCs de módulos e 0 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/gh-tlmm-vm-mem-access-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-gh-tlmm-vm-mem-access-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/gh-tlmm-vm-mem-access/)
