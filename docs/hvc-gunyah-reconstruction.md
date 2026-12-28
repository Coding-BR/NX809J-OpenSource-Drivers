# hvc_gunyah · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](hvc-gunyah-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão do provedor pendente.** O módulo oferece um console HVC para o Gunyah. A candidata ARM64 coincidiu em 11/11 funções ELF, 26/26 CRCs de importação, dependência declarada e seções e relocações normalizadas verificadas. A assinatura CMS local Coding-BR foi verificada. Doze verificações simuladas de identificadores de console passaram.

O código foi adaptado às interfaces HVC e QTVM do kernel local. A ordem das definições e a prioridade de notificação foram alinhadas ao ELF original. Uma sondagem independente das declarações públicas reproduziu os oito CRCs de `gh_rm_drv` usados pelo módulo. A atribuição ao provedor se baseia no Kbuild público e na dependência original. O binário original do provedor está ausente da coleta.

O prefixo de versão de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e o console físico permanecem sem teste. Nada foi instalado ou gravado no smartphone. A sondagem de tipos nunca deve ser carregada.

## English

**Offline match with provider review pending.** The module provides a Gunyah HVC console. The ARM64 candidate matched 11/11 ELF functions, 26/26 import CRCs, the declared dependency, and the checked normalized sections and relocations. The local Coding-BR CMS signature was verified. Twelve simulated console identifier checks passed.

The code was adapted to the local kernel's HVC and QTVM interfaces. Definition order and notification priority were aligned with the original ELF. An independent probe of public declarations reproduced all eight `gh_rm_drv` CRCs used by the module. Provider ownership follows public Kbuild and the original dependency. The original provider binary is absent from the capture.

The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and the physical console remain untested. Nothing was installed or written to the smartphone. The type probe must never be loaded.

[Fontes / Sources](../references/nx809j-hvc-gunyah/SOURCE.md) · [Código / Code](../drivers/hvc-gunyah/) · [Auditoria / Audit](../validation/hvc-gunyah-candidate.json) · [Funções / Functions](../validation/hvc-gunyah-functions.json) · [Seções / Sections](../validation/hvc-gunyah-runtime.json) · [Sondagem / Probe](../validation/hvc-gunyah-provider-type-probe.json) · [Certificado / Certificate](../certificates/coding-br-hvc-gunyah.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/hvc_gunyah.ko OUT=/tmp/hvc-review TEST_PYTHON=python3 bash tools/build_hvc_gunyah.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/hvc_gunyah.ko OUT=/tmp/hvc-type-review bash tools/build_hvc_gunyah_type_probe.sh
~~~

Use pastas de saída novas sem espaços ou parênteses. Os scripts não acessam o aparelho. / Use new output directories without spaces or parentheses. The scripts do not access the device.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-hvc-gunyah-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
