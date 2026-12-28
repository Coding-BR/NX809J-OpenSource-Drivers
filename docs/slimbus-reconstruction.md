# SLIMbus · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](slimbus-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O núcleo SLIMbus coincidiu em 38/38 símbolos de função, 51/51 CRCs de importação, 27/27 exportações e nas seções e relocações verificadas. As dependências declaradas coincidem. A assinatura PKCS#7 local Coding-BR foi verificada e passaram 10 verificações simuladas da sequência de pausa e retomada do clock.

A compilação usa os cabeçalhos SLIMbus da revisão OnePlus e habilita `CONFIG_SLIMBUS` e `CONFIG_IPC_LOGGING`. O cabeçalho público SLIMbus é incluído antes dos cabeçalhos do kernel de compilação para preservar a ABI da revisão. O teste simula o controlador e as transações, sem acessar o barramento físico.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, os controladores e os dispositivos de áudio seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The SLIMbus core matched 38/38 function symbols, 51/51 import CRCs, 27/27 exports and the checked sections and relocations. Declared dependencies match. The local Coding-BR PKCS#7 signature was verified and 10 simulated clock pause and resume checks passed.

The build uses the OnePlus SLIMbus headers and enables `CONFIG_SLIMBUS` and `CONFIG_IPC_LOGGING`. The public SLIMbus header is included before the build kernel headers to preserve the revision's ABI. The test simulates the controller and transactions without accessing the physical bus.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance, controllers and audio devices remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-slimbus/SOURCE.md) · [Código / Code](../drivers/slimbus/) · [Auditoria / Audit](../validation/slimbus-candidate.json) · [Funções / Functions](../validation/slimbus-functions.json) · [Seções / Sections](../validation/slimbus-runtime.json) · [Certificado / Certificate](../certificates/coding-br-slimbus.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/slimbus.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_slimbus.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
