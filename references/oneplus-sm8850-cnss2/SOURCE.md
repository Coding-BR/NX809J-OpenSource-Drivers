# Fontes CNSS2 / CNSS2 sources

## Português

A candidata usa principalmente o [CNSS2 público do OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan/platform/cnss2), revisão `4c03af1d6d462b9573a7a9f85b983c6bae49497a`. É uma base pública próxima, adaptada por comparação com o binário original do NX809J. A origem exata do código compilado pela ZTE não foi estabelecida.

O [manifesto](manifest.json) registra, para cada arquivo, URL, revisão, licença, SHA-256 de origem e SHA-256 local, caminho e papel. Os arquivos usados estão em [drivers/cnss2](../../drivers/cnss2/). O cabeçalho IPC também usa a [base pública LineageOS SM8650](https://github.com/LineageOS/android_kernel_qcom_sm8650-modules/tree/d6f5ba0552e8a0b2c47a1e8f3c56d67a1820d199). Cabeçalhos de interfaces Qualcomm vêm da revisão de kernel indicada no manifesto.

As fontes de referência em [reviewed](reviewed/) incluem o [CNSS2 da Sony](https://github.com/sonyxperiadev/kernel), com revisão exata e caminho no manifesto, para comparar desligamento e notificação PCI, e o cabeçalho de diagnóstico Motorola para a macro de assert. O Kconfig, Makefile e o backend ECAM do OnePlus foram examinados. O backend ECAM não integra esta candidata. Os papéis e alterações são identificados no manifesto.

O Makefile local seleciona os caminhos QMI, memória e minidump, PCI, alimentação direta e canais MHI de satélite. A configuração de satélite foi necessária para reproduzir as tabelas de canais e eventos do original. Foram ajustados o desligamento, a notificação de perda de link e a liberação da tabela de votos de energia. As posições da estrutura QMI são verificadas na compilação. A seleção reflete a análise do binário original e permanece sujeita à validação física.

## English

The candidate primarily uses the [public OnePlus SM8850 CNSS2](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan/platform/cnss2), pinned at `4c03af1d6d462b9573a7a9f85b983c6bae49497a`. This public base was adapted against the NX809J stock binary. The exact source used by ZTE has not been established.

The [manifest](manifest.json) records each file's URL, revision, license, upstream and local SHA-256, path and role. Used files are under [drivers/cnss2](../../drivers/cnss2/). The IPC header also uses the [public LineageOS SM8650 base](https://github.com/LineageOS/android_kernel_qcom_sm8650-modules/tree/d6f5ba0552e8a0b2c47a1e8f3c56d67a1820d199). Qualcomm interface headers come from the kernel revision recorded in the manifest.

[Reviewed references](reviewed/) include Sony CNSS2 for shutdown and PCI link-down notification and the Motorola debug header for the assertion macro. Exact revisions and paths are in the manifest. OnePlus Kconfig, Makefile and ECAM backend were reviewed. The ECAM backend is outside this candidate. The manifest identifies the roles and modifications.

The local Makefile selects QMI, memory and minidump, PCI, direct power and MHI satellite channels. Satellite configuration was needed to reproduce the stock channel and event tables. Shutdown, link-down notification and power-vote table cleanup were adjusted. QMI structure offsets are checked at compile time. These choices reflect stock binary analysis and await physical validation.
