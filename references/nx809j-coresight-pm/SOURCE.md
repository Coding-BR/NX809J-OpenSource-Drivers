# CoreSight funnel and replicator · Fontes / Sources

The [manifest](sources.json) records the pinned URLs, Git blobs and SHA-256 hashes for both drivers and both headers. Os quatro arquivos foram preservados sem alterações.

- [Replicator](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-replicator.c)
- [Funnel](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-funnel.c)
- [Private header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-priv.h)
- [Public header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/coresight.h)

All files are from OnePlus SM8850 revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`, SPDX `GPL-2.0`. The build preincludes the pinned public header. The local original `coresight.ko` supplies the verified CRCs of the six imported CoreSight symbols for each module. A tabela diagnóstica recebe o nome do provedor para preservar a dependência no modpost.

[Relatório / Report](../../docs/coresight-pm-reconstruction.md)
