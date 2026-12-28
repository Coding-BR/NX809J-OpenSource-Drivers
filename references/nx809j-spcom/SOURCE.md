# spcom · Fontes / Sources

A base é o [SPCOM do kernel Qualcomm no espelho AOSP](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/drivers/soc/qcom/spcom.c), revisão `67e8fd9e7d595f3edbf9a28fc380b083b1cc2953`. O cabeçalho UAPI vem da mesma revisão. O cabeçalho de logging vem do [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h). Os avisos de direitos autorais foram preservados.

The base is the [Qualcomm SPCOM kernel source in the AOSP mirror](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/drivers/soc/qcom/spcom.c), revision `67e8fd9e7d595f3edbf9a28fc380b083b1cc2953`. The UAPI header comes from the same revision. The logging header comes from [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h). Copyright notices are preserved.

[Hashes](sources.json) · [Adaptações / Adaptations](kernel-6.12-adaptation.patch)

As mudanças ajustam as APIs de classe, remoção e DMA ao kernel local, adicionam a importação de namespace e corrigem formatos de logging. As esperas foram selecionadas com base nas relocações do módulo original. A propriedade dos símbolos IPC foi inferida da dependência declarada. A revisão de comportamento e integração permanece pendente.

Changes adapt class, removal and DMA APIs to the local kernel, add the namespace import and correct logging formats. Wait variants were selected using the stock module's relocations. IPC symbol ownership was inferred from the declared dependency. Behavioral and integration review remains pending.
