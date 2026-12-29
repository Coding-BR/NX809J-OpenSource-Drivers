# usb_f_qdss · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](usb-f-qdss-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo de função USB QDSS coincidiu em 27/27 símbolos de função, 54/54 CRCs de importação, 5/5 exportações e nas seções e relocações verificadas. As dependências coincidem e a assinatura PKCS#7 local Coding-BR foi verificada. A atribuição dos símbolos de logging IPC foi inferida e a ABI do provedor segue em revisão.

Passaram 8 verificações simuladas de alocação e configuração de endpoints. O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The module matched 27/27 function symbols, 54/54 import CRCs, 5/5 exports and the checked sections and relocations. Dependencies match and the local Coding-BR PKCS#7 signature was verified. IPC logging symbol ownership was inferred and the provider ABI remains under review.

8 simulated endpoint allocation and configuration checks passed. Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-usb-f-qdss/SOURCE.md) · [Código / Code](../drivers/usb-f-qdss/) · [Auditoria / Audit](../validation/usb-f-qdss-candidate.json) · [Funções / Functions](../validation/usb-f-qdss-functions.json) · [Seções / Sections](../validation/usb-f-qdss-runtime.json) · [Certificado / Certificate](../certificates/coding-br-usb-f-qdss.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/usb_f_qdss.ko OUT=/path/new-output \
PROVIDER_DIR=/path/providers \
TEST_PYTHON=/path/venv/bin/python bash tools/build_usb_f_qdss.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-usb-f-qdss-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
