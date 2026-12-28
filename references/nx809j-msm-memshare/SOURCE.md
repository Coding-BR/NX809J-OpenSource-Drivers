# msm_memshare · Fontes / Sources

A implementação e os cabeçalhos vieram do [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/memshare), revisão `d56830f69fa7cdda22716d65c8a7c89848938cf2`. O arquivo C original está nesta pasta. O [patch](remove-oneplus-mdlog.patch) remove a personalização OnePlus de tamanho de buffer MDLOG e sua referência externa. Os cabeçalhos foram preservados. O Kbuild inclui primeiro o cabeçalho GLINK público para fornecer a API de entradas de memória ausente no cabeçalho base.

The implementation and headers came from [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/memshare), revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`. The original C file is kept here. The [patch](remove-oneplus-mdlog.patch) removes the OnePlus MDLOG buffer-size customization and its external reference. Headers are unchanged. Kbuild includes the public GLINK header first to provide the memory-entry API absent from the base header.

[URLs e hashes / URLs and hashes](sources.json)
