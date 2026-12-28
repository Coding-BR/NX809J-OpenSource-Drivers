# bt_fm_swr · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](bt_fm_swr-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** Os 28/28 símbolos de função, 25/25 CRCs de importação, dependências e seções e relocações verificadas coincidem com o módulo original. O módulo não possui exportações. A assinatura PKCS#7 local Coding-BR foi verificada.

Os provedores `btpower`, `swr_dlkm` e `btfmcodec` foram identificados pelos módulos originais. Passaram 12 verificações simuladas de seleção de SoC e frequência de áudio.

A aceitação pelo kernel e o comportamento no hardware seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** All 28/28 function symbols, 25/25 import CRCs, dependencies and checked sections and relocations match the stock module. The module has no exports. The local Coding-BR PKCS#7 signature was verified.

The `btpower`, `swr_dlkm` and `btfmcodec` providers were identified from the stock modules. Twelve simulated SoC selection and audio sample-rate checks passed.

Kernel acceptance and hardware behavior remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-bt-fm-swr/SOURCE.md) · [Código / Code](../drivers/bt_fm_swr/) · [Auditoria / Audit](../validation/bt_fm_swr-candidate.json) · [Funções / Functions](../validation/bt_fm_swr-functions.json) · [Seções / Sections](../validation/bt_fm_swr-runtime.json) · [Certificado / Certificate](../certificates/coding-br-bt-fm-swr.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bt_fm_swr.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bt_fm_swr.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
