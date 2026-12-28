# zsmalloc · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](zsmalloc-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O alocador coincidiu em 30/30 símbolos de função, 46/46 CRCs de importação, 12/12 exportações e nas seções e relocações verificadas. As dependências declaradas coincidem. A assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 4.099 verificações simuladas de índices de classe e estatísticas com páginas de 4 KiB e cadeia máxima de 8 páginas. A alocação, migração e compactação de memória reais seguem sem teste.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel segue sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The allocator matched 30/30 function symbols, 46/46 import CRCs, 12/12 exports and the checked sections and relocations. Declared dependencies match. The local Coding-BR PKCS#7 signature was verified.

4,099 simulated class-index and statistics checks passed with 4 KiB pages and an 8-page maximum chain. Real memory allocation, migration and compaction remain untested.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance remains untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-zsmalloc/SOURCE.md) · [Código / Code](../drivers/zsmalloc/) · [Auditoria / Audit](../validation/zsmalloc-candidate.json) · [Funções / Functions](../validation/zsmalloc-functions.json) · [Seções / Sections](../validation/zsmalloc-runtime.json) · [Certificado / Certificate](../certificates/coding-br-zsmalloc.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zsmalloc.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zsmalloc.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64 com `CONFIG_ZSMALLOC=m`, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files with `CONFIG_ZSMALLOC=m`, pyelftools and a host C compiler. The script produces an unsigned candidate.
