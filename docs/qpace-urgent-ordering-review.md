# QPaCE · revisão das operações urgentes / Urgent operation review

## Português

A revisão comparou o ELF original com a fonte local de `qpace_drv`. As rotinas de compressão e descompressão urgentes continuam diferentes em bytes. O módulo do ensaio anterior permanece instalado e nenhuma imagem foi gravada nesta revisão.

O original usa uma escrita pareada de 64 bits no primeiro envio. Em caso de erro, tenta novamente com quatro chamadas a `writel` de 32 bits. A candidata reproduz essa sequência e contém um `dma_wmb()` adicional antes do primeiro envio. O original não apresenta essa instrução nesse ponto. As chamadas de escrita da tentativa já contêm uma barreira no ELF analisado. A inspeção estática lista as instruções e chamadas sem expandir os caminhos de controle.

Foram comparados 1.728 cenários adicionais com leituras e escritas ordenadas, tentativas, migração simulada de CPU, argumentos de erro e contagem de preempção. Todos coincidiram. Os testes não modelam a ordenação real de memória, DMA ou interrupções físicas.

Três variantes experimentais foram compiladas duas vezes com resultados idênticos por variante. Remover a barreira adicional, separar explicitamente a tentativa e separar os envios mantiveram 20/22 funções idênticas em bytes brutos, 44/44 CRCs de importação e 10/10 de exportação. Os testes simulados passaram, mas o runtime normalizado continuou diferente. As variantes não foram instaladas. A fonte padrão mantém a barreira usada pela base pública do OnePlus. A documentação do Linux descreve as garantias de `dma_wmb()` para memória compartilhada com DMA e ressalta que ela não garante a ordenação de MMIO. A segurança da sequência neste hardware ainda exige evidência específica.

## English

The original ELF and local source were compared. The two urgent routines still differ in raw bytes. The previously tested module remains installed. No device image was written in this review.

The original uses a paired 64-bit store for the first submission and four 32-bit `writel` calls on retry. The candidate reproduces that sequence and adds `dma_wmb()` before the initial submission. That instruction is absent at that point in the original. The retry write helper already contains a barrier in the inspected ELF. Static inspection lists instructions and calls without expanding control flow.

All 1,728 additional simulated scenarios matched, including ordered reads and writes, retries, CPU migration, error arguments and preemption counts. Real memory ordering, DMA and physical interrupts are outside the model.

Three experimental variants each produced identical outputs in two builds. Removing the additional barrier, making the retry explicit and splitting the submissions each left 20/22 raw functions, 44/44 import CRCs and 10/10 export CRCs matching. Simulation passed while normalized runtime still differed. None was installed. The default source retains the barrier from the public OnePlus base. Linux documents the DMA memory-ordering guarantees and states that `dma_wmb()` does not itself order MMIO. Hardware-specific evidence remains necessary.

## Evidências e reprodução / Evidence and reproduction

[Instruções e fontes / Sources](../references/nx809j-qpace-urgent-review/SOURCE.md) · [Resumo](../validation/qpace-urgent-review.json) · [Instruções ARM64](../validation/qpace-urgent-barriers.json) · [Teste de ordenação](../validation/qpace-urgent-ordering.json) · [Revisão anterior](qpace-drv-review.md)

Execute `tools/build_qpace_urgent_review.sh` com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON` definidos. Use o Clang Android r536225 build 12833971 no `PATH`. O diretório `OUT` deve ser novo. O script só compila e compara arquivos locais. / The script builds and compares local files only.
