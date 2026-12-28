# usb_f_cdev · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](usb-f-cdev-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O dispositivo serial USB coincidiu em 45/45 símbolos de função, 75/75 CRCs de importação e nas seções e relocações verificadas. As dependências coincidem e não há exportações. A assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 18 verificações simuladas de leitura e alteração dos sinais de modem. A comunicação USB real segue sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel segue sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The USB serial device function matched 45/45 function symbols, 75/75 import CRCs and the checked sections and relocations. Dependencies match and there are no exports. The local Coding-BR PKCS#7 signature was verified.

18 simulated modem signal read and update checks passed. Real USB communication remains untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance remains untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-usb-f-cdev/SOURCE.md) · [Código / Code](../drivers/usb-f-cdev/) · [Auditoria / Audit](../validation/usb-f-cdev-candidate.json) · [Funções / Functions](../validation/usb-f-cdev-functions.json) · [Seções / Sections](../validation/usb-f-cdev-runtime.json) · [Certificado / Certificate](../certificates/coding-br-usb-f-cdev.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/usb_f_cdev.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_usb_f_cdev.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
