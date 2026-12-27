# platform_mpam · Fontes / Sources

- [OnePlus SM8850 driver](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/mpam/platform_mpam.c)
- [OnePlus MPAM header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/soc/qcom/mpam.h)
- Revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`, SPDX `GPL-2.0-only`. [Manifest](sources.json) contains Git blobs and SHA-256 hashes.

Os arquivos foram preservados sem alterações. A compilação habilita a interface `CONFIG_QTI_MPAM` localmente. A tabela diagnóstica é ajustada após conferir as exportações próprias e os CRCs do provedor original `mpam.ko`. / The unmodified files are built with the MPAM interface enabled locally. The build verifies the original provider and removes the module's own exports from the diagnostic table.

[Relatório / Report](../../docs/platform-mpam-reconstruction.md)
