# spcom · Reconstrução / Reconstruction

## Português

**Correspondência offline com revisão do provedor IPC pendente.** O SPCOM oferece comunicação com o processador seguro por RPMSG. A versão pública Qualcomm `spu-kernel.lnx.3.0.r10-rel` foi compilada para ARM64 com o ambiente do kernel 6.12.23.

A candidata coincidiu em 31/31 funções ELF, 73/73 CRCs de importação, dependências declaradas e seções e relocações comparadas. A comparação normalizou a ordem dos objetos BSS e conferiu as etiquetas de alocação. Não há exportações. Passaram 25 verificações simuladas dos tamanhos de IOCTL. A assinatura CMS local Coding-BR foi verificada.

O original declara `qcom_ipc_logging` como dependência. A atribuição dos três símbolos IPC a esse provedor permanece inferida. Uma sondagem independente dos tipos públicos reproduziu os três CRCs observados no SPCOM. O binário do provedor não está na coleta. O prefixo de `vermagic` difere e BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a comunicação com o firmware continuam sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline match with IPC provider review pending.** SPCOM communicates with the secure processor over RPMSG. The public Qualcomm `spu-kernel.lnx.3.0.r10-rel` version was built for ARM64 in the 6.12.23 kernel environment.

The candidate matched 31/31 ELF functions, 73/73 import CRCs, declared dependencies and the compared sections and relocations. The comparison normalized BSS object order and checked allocation tags. There are no exports. Twenty-five simulated IOCTL size checks passed. The local Coding-BR CMS signature was verified.

The original declares `qcom_ipc_logging` as a dependency. Ownership of the three IPC symbols remains inferred. An independent public-type probe reproduced all three CRCs observed in SPCOM. The provider binary is absent from the capture. The `vermagic` prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware communication remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-spcom-qualcomm/SOURCE.md) · [Código / Code](../drivers/spcom-qualcomm/) · [Auditoria / Audit](../validation/spcom-qualcomm-candidate.json) · [Funções / Functions](../validation/spcom-qualcomm-functions.json) · [CRCs](../validation/spcom-qualcomm-versions.json) · [Seções / Sections](../validation/spcom-qualcomm-runtime.json) · [Sondagem / Probe](../validation/spcom-qualcomm-ipc-type-probe.json) · [Certificado / Certificate](../certificates/coding-br-spcom-qualcomm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/spcom.ko OUT=/tmp/spcom-qualcomm-review TEST_PYTHON=python3 \
bash tools/build_spcom_qualcomm.sh
~~~

Use uma pasta nova sem espaços ou parênteses. O script gera uma candidata sem assinatura. A candidata antiga de 17/31 funções permanece em [drivers/spcom](../drivers/spcom/) para reproduzir a comparação anterior. / Use a new directory without spaces or parentheses. The script produces an unsigned candidate. The older 17/31 candidate remains available for reproducing the previous comparison.
