# usb_f_gsi · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](usb-f-gsi-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com ABI em revisão.** O módulo coincidiu em 85/85 símbolos de função, 109/109 CRCs de importação, 16/16 exportações e nas seções e relocações verificadas. As dependências coincidem. A assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 11 verificações simuladas de alocação de pacotes e configurações alternativas. A atribuição dos símbolos de logging IPC foi inferida e a ABI do provedor segue em revisão. O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** The module matched 85/85 function symbols, 109/109 import CRCs, 16/16 exports and the checked sections and relocations. Dependencies match. The local Coding-BR PKCS#7 signature was verified.

11 simulated packet allocation and alternate setting checks passed. IPC logging symbol ownership was inferred and the provider ABI remains under review. Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-usb-f-gsi/SOURCE.md) · [Código / Code](../drivers/usb-f-gsi/) · [Auditoria / Audit](../validation/usb-f-gsi-candidate.json) · [Funções / Functions](../validation/usb-f-gsi-functions.json) · [Seções / Sections](../validation/usb-f-gsi-runtime.json) · [Certificado / Certificate](../certificates/coding-br-usb-f-gsi.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/usb_f_gsi.ko OUT=/path/new-output PROVIDER_DIR=/path/providers \
TEST_PYTHON=/path/venv/bin/python bash tools/build_usb_f_gsi.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-usb-f-gsi-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
