# bwmon · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](bwmon-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com ABI em revisão.** O módulo coincidiu em 85/85 símbolos de função, 65/65 CRCs de importação e nas seções e relocações verificadas. As dependências coincidem e não há exportações. A assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 13 verificações simuladas de conversão de largura de banda e mapeamento de votos. A atribuição dos símbolos DCVS e WALT foi inferida e as ABIs dos provedores seguem em revisão. A extensão opcional Oplus GEAS ficou desativada.

O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** The module matched 85/85 function symbols, 65/65 import CRCs and the checked sections and relocations. Dependencies match and there are no exports. The local Coding-BR PKCS#7 signature was verified.

13 simulated bandwidth conversion and vote mapping checks passed. DCVS and WALT symbol ownership was inferred and provider ABIs remain under review. The optional Oplus GEAS extension was disabled.

Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-bwmon/SOURCE.md) · [Código / Code](../drivers/bwmon/) · [Auditoria / Audit](../validation/bwmon-candidate.json) · [Funções / Functions](../validation/bwmon-functions.json) · [Seções / Sections](../validation/bwmon-runtime.json) · [Certificado / Certificate](../certificates/coding-br-bwmon.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bwmon.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bwmon.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-bwmon-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
