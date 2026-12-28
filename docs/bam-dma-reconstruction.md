# BAM DMA · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada com revisão de ABI pendente.** O driver BAM coincidiu em 33/33 símbolos de função, 82/82 CRCs de importação e nas seções e relocações verificadas. As dependências declaradas coincidem. Não há exportações. A assinatura PKCS#7 local Coding-BR foi verificada e passaram 8 verificações simuladas de configuração, pausa e retomada.

A propriedade de `ipc_log_context_create`, `ipc_log_context_destroy` e `ipc_log_string` foi inferida da dependência original `qcom_ipc_logging`. O binário do provedor não estava na coleta para comparação direta. Os CRCs correspondem à tabela de diagnóstico.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, a transferência DMA e o hardware seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI review pending.** The BAM driver matched 33/33 function symbols, 82/82 import CRCs and the checked sections and relocations. Declared dependencies match. There are no exports. The local Coding-BR PKCS#7 signature was verified and 8 simulated configuration, pause and resume checks passed.

Ownership of `ipc_log_context_create`, `ipc_log_context_destroy` and `ipc_log_string` was inferred from the original `qcom_ipc_logging` dependency. The provider binary was unavailable for direct comparison. CRCs match the diagnostic table.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance, DMA transfers and hardware remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-bam-dma/SOURCE.md) · [Código / Code](../drivers/bam_dma/) · [Auditoria / Audit](../validation/bam_dma-candidate.json) · [Funções / Functions](../validation/bam_dma-functions.json) · [Seções / Sections](../validation/bam_dma-runtime.json) · [Certificado / Certificate](../certificates/coding-br-bam-dma.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bam_dma.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bam_dma.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
