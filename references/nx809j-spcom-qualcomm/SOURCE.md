# SPCOM Qualcomm source

Public Qualcomm source pinned to `79eba48270e5a62b407171b9de49bc5771fad44c`, branch `spu-kernel.lnx.3.0.r10-rel`. See [sources.json](sources.json) for file URLs, licenses and hashes. The original C source is preserved here. The adaptation is recorded in [kernel-6.12-adaptation.patch](kernel-6.12-adaptation.patch).

## Revisão offline adicional / Additional offline review

A mesma fonte pública fixada acima foi recompilada em configuração isolada. A comparação ARM64 de `is_arg_size_expected` passou em 3.036 casos. O caminho de depuração foi normalizado para duas compilações reproduzíveis. [Relatório](../../validation/spcom-qualcomm-offline-review.json). O provedor IPC permanece inferido.

The pinned public source above was rebuilt in an isolated configuration. ARM64 comparison of `is_arg_size_expected` passed 3,036 cases. Debug paths were normalized for two reproducible builds. IPC provider ownership remains inferred.
