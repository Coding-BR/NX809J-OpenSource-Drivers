# microdump_collector · Sources / Fontes

[Qualcomm microdump source](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/drivers/soc/qcom/microdump_collector.c) and [ramdump header](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/include/soc/qcom/qcom_ramdump.h) at `67e8fd9e7d595f3edbf9a28fc380b083b1cc2953`, GPL-2.0-only.

Local source `microdump_collector.c` has Git blob `43c06ca7c3b9ca59d5d476f8e88541032b191f80` and SHA-256 `ebde409bc854c1b19904908550610ec567a901d71ff716a30cf237b43ce9cf25`.

Local header `qcom_ramdump.h` has Git blob `226b10126f5b3e6b0ee4d5ceccb93fc6186f9bc8` and SHA-256 `fbbc8286c575a098912d291624952c0eb8469d6a98a31316b70b9746330d03c7`.

The candidate retains the remoteproc branch, removes the obsolete subsystem-restart branch, corrects the error format to `%ld` and uses the stock compatible string `qcom,microdump-modem`. The build enables declarations for the external providers in this standalone compilation. It does not change the target kernel configuration. [Candidate](../../drivers/microdump_collector/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

O candidato mantém a variante remoteproc, remove a variante antiga de reinício de subsistema, corrige o formato de erro para `%ld` e usa a string de compatibilidade original. As declarações dos fornecedores são habilitadas somente na compilação isolada.

Stock module SHA-256 `c2fe0b71a6e3985071f6472f3f6f5102d78ebdd42ee228c02295e7922797728d`.
