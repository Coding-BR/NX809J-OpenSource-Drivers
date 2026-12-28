# qpace_drv · Revisão offline / Offline review

## Português

**Candidata compilada, com validação física pendente.** O QPaCE é o acelerador Qualcomm de compressão de páginas e cópia por hardware. A base pública do OnePlus contém a interface de filas correspondente ao módulo do NX809J. Foram encontrados os 22/22 nomes de funções do original. Vinte funções coincidem em bytes brutos. As duas operações urgentes diferem em bytes e foram comparadas por emulação.

A candidata remove a instrumentação adicional de trace da base e reproduz a segunda tentativa de operação urgente com quatro escritas de 32 bits observadas no ELF. Foram comparados 720 casos de filas e disparo, 160 de consumo de eventos, 912 de operações urgentes, 48 de espera, 4 de inicialização de anéis, 8 de interrupção e 4 de disponibilidade. Os campos e efeitos simulados coincidiram. A emulação usa memória, callbacks, serviços do kernel e registradores simulados.

Os 44 CRCs de importação e 10 de exportação coincidem com o original. Nome, licença e dependências coincidem. O `vermagic` difere. A comparação normalizada do objeto permanece divergente. Duas compilações limpas produziram o mesmo SHA-256 `f79bdda655581d82fb5a0c2945f7d8f8558e025165f00f7631e99b6587a4dc3e`.

A sondagem completa da plataforma, a inicialização real, a energia, o interconnect, DMA, interrupções reais, concorrência e a integração com zram permanecem sem validação. O compilador difere daquele usado no kernel local e o BTF foi omitido sem `vmlinux`. Nenhum módulo foi assinado, instalado ou carregado. O smartphone não foi acessado.

## English

**Compiled candidate, with physical validation pending.** QPaCE is Qualcomm's hardware page compression and copy accelerator. The public OnePlus base contains the queue interface corresponding to the NX809J module. All 22 stock function names were found. Twenty functions match in raw bytes. The two urgent operations differ in bytes and were compared through emulation.

The candidate removes additional trace instrumentation and reproduces the second urgent attempt using four 32-bit writes observed in the ELF. Comparisons matched in 720 queue and trigger cases, 160 event consumption cases, 912 urgent cases, 48 wait cases, 4 ring initialization cases, 8 interrupt cases and 4 availability cases. The emulator uses simulated memory, callbacks, kernel services and registers.

All 44 import and 10 export CRCs match stock. Name, license and dependencies match. `vermagic` differs. Normalized object comparison still differs. Two clean builds produced the same SHA-256 `f79bdda655581d82fb5a0c2945f7d8f8558e025165f00f7631e99b6587a4dc3e`.

Full platform probing, real initialization, power, interconnect, DMA, physical interrupts, concurrency and zram integration remain unverified. The compiler differs from the one used for the local kernel and BTF was skipped without `vmlinux`. No module was signed, installed or loaded. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8845-qpace/SOURCE.md) · [Código / Code](../drivers/qpace-drv/) · [Emulação / Emulation](../validation/qpace-drv-offline-emulation.json) · [CRCs](../validation/qpace-drv-offline-versions.json) · [Funções / Functions](../validation/qpace-drv-offline-functions.json) · [Metadados / Metadata](../validation/qpace-drv-offline-metadata.json) · [Runtime](../validation/qpace-drv-offline-runtime.json) · [Resumo / Summary](../validation/qpace-drv-trial.json)

## Reprodução / Reproduction

Execute [build_qpace_review.sh](../tools/build_qpace_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e opcionalmente `TEST_PYTHON` definidos. O LLVM Android deve estar no `PATH`. O Python requer pyelftools e Unicorn. O diretório de saída deve ser novo. / The script builds and compares local files only. The diagnostic symbol table supplies CRCs and excludes the stock module's exports before building.
