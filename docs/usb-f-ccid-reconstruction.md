# usb_f_ccid · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](usb-f-ccid-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo de dispositivo de cartão inteligente USB coincidiu em 28/28 símbolos de função, 50/50 CRCs de importação, sem exportações e nas seções e relocações verificadas. As dependências coincidem e a assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 12 verificações simuladas de notificações, leitura DTR e erros de cópia e fila. O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The module matched 28/28 function symbols, 50/50 import CRCs, no exports and the checked sections and relocations. Dependencies match and the local Coding-BR PKCS#7 signature was verified.

12 simulated notification, dtr read, copy and queue error checks passed. Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-usb-f-ccid/SOURCE.md) · [Código / Code](../drivers/usb-f-ccid/) · [Auditoria / Audit](../validation/usb-f-ccid-candidate.json) · [Funções / Functions](../validation/usb-f-ccid-functions.json) · [Seções / Sections](../validation/usb-f-ccid-runtime.json) · [Certificado / Certificate](../certificates/coding-br-usb-f-ccid.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/usb_f_ccid.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_usb_f_ccid.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
