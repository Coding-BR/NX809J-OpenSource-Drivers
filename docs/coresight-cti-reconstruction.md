# CoreSight CTI · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](coresight-cti-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** Coincidiram 90/90 símbolos de função, incluindo dois nomes duplicados de auxiliares MMIO, 84/84 CRCs de importação e as seções e relocações verificadas. A auditoria por nome único registra 88 funções. As dependências declaradas coincidem e os CRCs do provedor CoreSight foram conferidos no binário coletado. Não há exportações. A assinatura PKCS#7 local Coding-BR foi verificada e passaram 12 verificações simuladas de canais.

O cabeçalho público CoreSight da revisão OnePlus foi incluído antes dos cabeçalhos do kernel de compilação para reproduzir a estrutura de dados usada pelo original.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e os sinais físicos de rastreamento seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** All 90/90 function symbols matched, including two duplicate MMIO helper names, along with 84/84 import CRCs and the checked sections and relocations. The audit by unique name reports 88 functions. Declared dependencies match and CoreSight provider CRCs were checked against the collected binary. There are no exports. The local Coding-BR PKCS#7 signature was verified and 12 simulated channel checks passed.

The public CoreSight header from the OnePlus revision was included before the build kernel headers to reproduce the data structure used by the original.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and physical trace signals remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-coresight-cti/SOURCE.md) · [Código / Code](../drivers/coresight-cti/) · [Auditoria / Audit](../validation/coresight-cti-candidate.json) · [Funções / Functions](../validation/coresight-cti-functions.json) · [Seções / Sections](../validation/coresight-cti-runtime.json) · [Certificado / Certificate](../certificates/coding-br-coresight-cti.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/coresight-cti.ko PROVIDERS=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_coresight_cti.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
