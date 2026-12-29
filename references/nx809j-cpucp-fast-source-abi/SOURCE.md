# CPUCP FAST · Fontes / Sources

[Fontes e hashes / Sources and hashes](sources.json) · [Kernel e CRCs / Kernel and CRCs](kernel-providers.json) · [Configuração / Configuration](diagnostic.json)

## Português

A base vem de [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/cpucp_fast.c). O candidato altera o include de WALT para o cabeçalho local fixado e habilita a declaração no Kbuild. Os 10 arquivos do kernel usados na compilação coincidem com o projeto original NX809J.

A [definição pública de WALT](upstream-walt_lb.c) e o cabeçalho `walt.h` declaram `sched_walt_oscillate(unsigned int)`. A [sonda de tipo](sched-walt-type-probe.c) produz um objeto apenas para obter o CRC do tipo. Seu corpo vazio não implementa WALT e nunca é ligado como módulo. O CRC produzido coincide com o exportado pelo módulo original `sched-walt`.

## English

The base is [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/cpucp_fast.c). The candidate uses the pinned local WALT header and enables its declaration in Kbuild. The 10 kernel files match the original NX809J project.

The [public WALT definition](upstream-walt_lb.c) and `walt.h` declare `sched_walt_oscillate(unsigned int)`. The [type probe](sched-walt-type-probe.c) builds only an object to obtain the type CRC. Its empty body does not implement WALT and is never linked as a module. The generated CRC matches the original `sched-walt` export.
