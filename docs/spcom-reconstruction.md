# spcom · Reconstrução / Reconstruction

## Português

**Candidata parcial, com revisão pendente.** O SPCOM fornece canais de comunicação com o processador seguro por RPMSG. A base pública Qualcomm foi adaptada para compilar no ambiente ARM64 do kernel 6.12.23.

A comparação bruta encontrou 17/31 funções com bytes idênticos. Os 73/73 CRCs de importação e a dependência declarada coincidem. As seções e relocações comparadas ainda divergem. Foram aprovadas 25 verificações simuladas de tamanho de IOCTL no computador. A assinatura CMS local Coding-BR foi verificada.

Os ajustes incluem APIs de classe, remoção e DMA, formatos de logging e variantes de espera identificadas nas relocações do original. A propriedade dos símbolos IPC foi inferida da dependência. A remoção, os caminhos de erro e a integração DMA ainda precisam de revisão. O prefixo de versão de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a comunicação com o firmware permanecem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Partial candidate, review pending.** SPCOM provides communication channels to the secure processor over RPMSG. The public Qualcomm source was adapted to build in the ARM64 kernel 6.12.23 environment.

Raw comparison found identical bytes for 17/31 functions. All 73/73 import CRCs and the declared dependency match. Compared sections and relocations still differ. Twenty-five simulated IOCTL size checks passed on the host. The local Coding-BR CMS signature was verified.

Changes cover class, removal and DMA APIs, logging formats and wait variants identified from stock relocations. IPC symbol ownership was inferred from the dependency. Removal, error paths and DMA integration still require review. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware communication remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-spcom/SOURCE.md) · [Código / Code](../drivers/spcom/) · [Resultado / Result](../validation/spcom-partial-trial.json) · [Funções / Functions](../validation/spcom-partial-functions.json) · [CRCs](../validation/spcom-partial-versions.json) · [Seções / Sections](../validation/spcom-partial-runtime.json) · [Certificado / Certificate](../certificates/coding-br-spcom.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/spcom.ko OUT=/tmp/spcom-review TEST_PYTHON=python3 bash tools/build_spcom.sh
~~~

Use uma pasta de saída nova sem espaços ou parênteses. O script produz uma candidata sem assinatura. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate.
