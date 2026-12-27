# Pesquisa de fontes antigas / Legacy source research

## Português

A busca por nomes percorreu os diretórios listados em [name-leads.json](name-leads.json), na revisão [Android MSM 5.15](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/). Encontrou 52 caminhos para 52 módulos. Houve diretórios indisponíveis ou com limite de requisições, registrados no arquivo. A correspondência por nome é apenas uma pista.

Os [cabeçalhos consultados](msm-headers.json) têm seus hashes registrados. Os [ensaios](trials.json) registram as revisões, hashes disponíveis, falhas e contagens de funções. As tentativas adicionais usaram [Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/tree/e3790eee85fb8ebee9df53b6fe198980b5a76467), [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5), [Xiaomi Peridot](https://github.com/Peridot-Development/kernel_xiaomi_peridot/tree/062233df735dd3db2e20aea2f7d3f87c0b1ffde2) e [OnePlus SM8750](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8750/tree/e1b346b6b4f4096eb342ae3684838a942fd6f6c4). Uma falha de busca pode indicar caminho ausente ou falha de rede. Não estabelece ausência do driver no projeto.

Os ensaios exploratórios permitiram avisos de formato para investigar código antigo. Os candidatos aprovados foram recompilados com as verificações normais, assinados localmente e auditados separadamente. Os registros individuais de `cpu_hotplug`, `qti_userspace_cdev`, `qti_cpufreq_cdev` e `qcom_glink_spss` contêm os resultados finais. Nenhum módulo foi carregado no aparelho.

A ferramenta [find_legacy_msm_sources.py](../../tools/find_legacy_msm_sources.py) reproduz a busca de nomes usando o inventário informado.

## English

The name search covered the directories listed in [name-leads.json](name-leads.json) at the [Android MSM 5.15 revision](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/). It found 52 paths for 52 modules. Unavailable or rate-limited directories are recorded in the file. A name match is a lead only.

The [consulted headers](msm-headers.json) include their hashes. The [trials](trials.json) record revisions, available hashes, failures and function counts. Additional attempts used the pinned Xiaomi, LineageOS and OnePlus trees linked above. A fetch failure can mean a missing path or a network failure. It does not establish that the driver is absent from the project.

Exploratory builds allowed format warnings to investigate older code. Accepted candidates were rebuilt with normal checks, signed locally and audited separately. Individual records for `cpu_hotplug`, `qti_userspace_cdev`, `qti_cpufreq_cdev` and `qcom_glink_spss` contain final results. No module was loaded on the device.

The [find_legacy_msm_sources.py](../../tools/find_legacy_msm_sources.py) tool reproduces the name search with the supplied inventory.
