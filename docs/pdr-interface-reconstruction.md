# pdr_interface · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](pdr-interface-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo acompanha serviços de domínio de proteção e encaminha notificações por QMI. As 14 funções, 46 CRCs de importação, 4 exportações, dependências e seções e relocações verificadas coincidem com o original. A entrada da tabela de bugs também coincide, ignorando números de linha. Cinco verificações simuladas do registro de listeners passaram. A assinatura PKCS#7 local Coding-BR foi verificada.

O cabeçalho QMI da revisão OnePlus foi incluído primeiro para reproduzir a estrutura de transação usada pelo provedor original. O cabeçalho do kernel de compilação contém um mutex adicional. O tempo de 9 segundos foi inferido da constante de jiffies no binário original. A opção original de pânico por timeout foi habilitada na compilação para reproduzir o comportamento. Ela pode causar pânico do kernel se uma notificação exceder o prazo.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed.** The module tracks protection-domain services and forwards notifications over QMI. All 14 functions, 46 import CRCs, 4 exports, dependencies, and checked sections and relocations match the original. The bug-table entry also matches with source lines ignored. Five simulated listener registration checks passed. The local Coding-BR PKCS#7 signature was verified.

The OnePlus QMI header was included first to reproduce the transaction structure used by the original provider. The build kernel header contains an additional mutex. The 9-second timeout was inferred from the jiffies constant in the original binary. The panic-on-timeout option was enabled for the build to reproduce the behavior. It can panic the kernel if a notification exceeds the deadline.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-pdr-interface/SOURCE.md) · [Código / Code](../drivers/pdr_interface/) · [Auditoria / Audit](../validation/pdr-interface-candidate.json) · [Funções / Functions](../validation/pdr-interface-function-comparison.json) · [Seções / Sections](../validation/pdr-interface-runtime-comparison.json) · [Tabela de bugs / Bug table](../validation/pdr-interface-bug-comparison.json) · [Certificado / Certificate](../certificates/coding-br-pdr-interface.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/pdr_interface.ko PROVIDERS=/path/original/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_pdr_interface.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, módulos originais dos três provedores, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, the three original provider modules, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.
