# qcom_cache_allocation · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-cache-allocation-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo gerencia partições de cache SLC para CPU e GPU por meio de MPAM. As 62 funções, 48 CRCs de importação, exportações, dependências e seções e relocações normalizadas coincidem com o original. As cinco entradas da tabela de falhas também coincidem em função, posição, arquivo e flags, desconsiderando números de linha. Quatro cenários de transação passaram no computador, incluindo a reversão após falha na GPU.

A fonte do OnePlus foi ajustada conforme o código e a tabela de falhas do módulo original. A alteração usa `BUG_ON` nos caminhos de erro e remove a saída antecipada para uma escrita repetida em `enable_monitor`. Uma falha nesses caminhos pode interromper o kernel. Essa decisão exige revisão antes de qualquer teste no aparelho.

A assinatura PKCS#7 local Coding-BR foi verificada. O prefixo de versão em vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com hardware e firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed.** The module manages SLC cache partitions for CPU and GPU through MPAM. All 62 functions, 48 import CRCs, exports, dependencies, and normalized sections and relocations match the original. Five bug entries also match in function, offset, filename, and flags, excluding line numbers. Four host transaction scenarios passed, including rollback after a GPU failure.

The OnePlus source was adjusted using the original module's code and bug table. The changes use `BUG_ON` on error paths and remove the early return for a repeated write to `enable_monitor`. A failure on these paths can stop the kernel. This decision requires review before any device test.

The local Coding-BR PKCS#7 signature was verified. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware and firmware operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-qcom-cache-allocation/SOURCE.md) · [Código / Code](../drivers/qcom_cache_allocation/) · [Auditoria / Audit](../validation/qcom-cache-allocation-candidate.json) · [Funções / Functions](../validation/qcom-cache-allocation-function-comparison.json) · [Seções / Sections](../validation/qcom-cache-allocation-runtime-comparison.json) · [Tabela de falhas / Bug table](../validation/qcom-cache-allocation-bug-table.json) · [Certificado / Certificate](../certificates/coding-br-qcom-cache-allocation.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_cache_allocation.ko PROVIDERS=/path/stock/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_cache_allocation.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.
