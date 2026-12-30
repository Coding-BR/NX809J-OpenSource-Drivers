# PCI MSM · Fontes / Sources

O [manifesto](manifest.json) registra caminho local, URL, revisão, licença e SHA-256 de cada arquivo. `used` identifica fontes fornecidas à candidata. `reviewed` identifica referência consultada. / The manifest records local paths, URLs, revisions, licenses and SHA-256 hashes. Used files are supplied to the candidate, and reviewed files are reference material.

A base pública vem do [kernel OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). O Kconfig foi consultado. O Makefile externo seleciona os dois objetos e opções de compilação necessárias. / The public OnePlus kernel supplies the source and headers. Kconfig was reviewed. An external Makefile selects the two objects and required build options.

A candidata seleciona o cabeçalho público de remoteproc e usa `~0ULL` para a máscara DMA de 64 bits. Os originais permanecem intactos. [Revisão / Review](../../docs/pci-msm-drv-review.md) · [Verificador / Verifier](../../tools/verify_pci_msm_sources.py).

O mapeamento de prefixo do build padroniza os caminhos incorporados como ../soc-repo/drivers/pci/controller, conforme as strings observadas no original. A origem efetiva das fontes continua registrada no manifesto. / Build prefix mapping normalizes embedded paths to the observed stock strings.
