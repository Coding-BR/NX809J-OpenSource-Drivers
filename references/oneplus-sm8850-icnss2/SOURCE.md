# ICNSS2 · Fontes / Sources

O [manifesto](manifest.json) registra o caminho local, URL, revisão, licença, SHA-256 e identificador Git de cada arquivo. `used` identifica arquivos fornecidos à candidata. `reviewed` identifica referências consultadas. / The manifest records local paths, URLs, revisions, licenses, SHA-256 and Git blob IDs. Used files are supplied to the candidate, reviewed files are reference material.

A base principal vem do [módulo WLAN OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan/platform/icnss2). Os cabeçalhos Qualcomm e a referência do QMI vêm do [kernel OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). / The public kernel tree supplies the Qualcomm headers and QMI reference.

Os arquivos em `reviewed/` e o cabeçalho de remoteproc foram consultados para identificar provedores e declarações. O Makefile original foi consultado para selecionar os objetos. A candidata usa um Makefile externo e declarações de compatibilidade locais. / Reviewed files establish provider and declaration references. The candidate uses an external build file and a local compatibility header.

A candidata seleciona explicitamente o cabeçalho QMI público, cujo `qmi_txn` não contém o mutex adicional do cabeçalho local. As posições verificadas no provedor original constam na [revisão](../../docs/icnss2-review.md). / The candidate explicitly selects the public QMI header. Its transaction layout was checked against the stock provider.
