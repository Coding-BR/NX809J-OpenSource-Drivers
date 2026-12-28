# mpam · Fontes / Sources

Os cinco arquivos de implementação e cabeçalhos são do [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/mpam), revisão `d56830f69fa7cdda22716d65c8a7c89848938cf2`. Foram preservados sem alterações. O Kbuild local combina `mpam.c` e `mpam_rpmsg.c`. O subdiretório `core` evita colisão entre o objeto e o nome do módulo.

The five implementation and header files come from [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/mpam), revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`. They were preserved unchanged. Local Kbuild combines `mpam.c` and `mpam_rpmsg.c`. The `core` directory avoids an object and module name collision.

[Hashes and paths](sources.json)

O símbolo `get_qcom_scmi_device` foi atribuído a `qcom_scmi_client` pela dependência original. A sondagem independente do tipo público reproduziu o CRC original. O binário do provedor não está na coleta. A sondagem nunca deve ser carregada.

The original dependency identifies `qcom_scmi_client` as the likely owner of `get_qcom_scmi_device`. An independent public type probe reproduced the stock CRC. The provider binary is absent from the capture. The probe must never be loaded.
