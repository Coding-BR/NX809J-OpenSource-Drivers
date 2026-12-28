# msm_memshare · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-memshare-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão do provedor pendente.** O módulo atende solicitações QMI de alocação, liberação e consulta de memória compartilhada com processadores remotos.

A candidata ARM64 coincidiu em 16/16 funções ELF, 54/54 CRCs de importação, dependências declaradas e seções e relocações normalizadas verificadas. Não há exportações. Os quatro provedores disponíveis na coleta foram conferidos pelos seus módulos originais. Para `qcom_scm_assign_mem`, o provedor `qcom-scm` foi inferido da lista de dependências. O binário desse provedor está ausente da coleta. Uma sondagem independente da declaração pública reproduziu o CRC `0xad9b4ffa`.

Passaram 21 verificações simuladas das funções reais de seleção de clientes, alocação e resposta. A assinatura CMS local Coding-BR foi verificada. O prefixo de `vermagic` difere e BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel, a comunicação com os processadores e o comportamento físico seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline match with provider review pending.** The module handles QMI allocation, release and query requests for memory shared with remote processors.

The ARM64 candidate matched 16/16 ELF functions, 54/54 import CRCs, declared dependencies, and the checked normalized sections and relocations. It has no exports. Four available providers were checked against their original modules. Ownership of `qcom_scm_assign_mem` was inferred from the `qcom-scm` dependency. Its binary is absent from the capture. An independent public-declaration probe reproduced CRC `0xad9b4ffa`.

Twenty-one simulated checks of the actual client-selection, allocation and response functions passed. The local Coding-BR CMS signature was verified. The `vermagic` prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance, remote processor communication and physical behavior remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-msm-memshare/SOURCE.md) · [Código / Code](../drivers/msm_memshare/) · [Auditoria / Audit](../validation/msm-memshare-candidate.json) · [Funções / Functions](../validation/msm-memshare-functions.json) · [Seções / Sections](../validation/msm-memshare-runtime.json) · [Sondagem / Probe](../validation/msm-memshare-scm-type-probe.json) · [Certificado / Certificate](../certificates/coding-br-msm-memshare.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_memshare.ko PROVIDERS=/path/stock-modules OUT=/tmp/memshare-review \
TEST_PYTHON=python3 bash tools/build_msm_memshare.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_memshare.ko OUT=/tmp/memshare-type-review bash tools/build_msm_memshare_type_probe.sh
~~~

Use pastas novas sem espaços ou parênteses. A sondagem de tipos nunca deve ser carregada. / Use new directories without spaces or parentheses. Never load the type probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-msm-memshare-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
