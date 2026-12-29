# gh_mem_notifier · Reconstrução / Reconstruction

## Português

**Candidata validada offline.** As cinco funções nomeadas coincidem em bytes brutos com o original. As seções e relocações normalizadas, os seis CRCs de importação e os dois de exportação coincidem. Os campos `depends`, `vermagic` e `license` coincidem.

A implementação e os cabeçalhos vêm da [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/virt/gunyah/gh_mem_notifier.c). Quatro CRCs importados vieram de objetos compilados do kernel. Os outros dois coincidem com as exportações do `gh_rm_drv` original e com as funções correspondentes extraídas de [gh_rm_core.c](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/virt/gunyah/gh_rm_core.c) e compiladas como sondagem. A sondagem verifica os tipos das exportações e não representa uma reconstrução completa de `gh_rm_drv`.

A candidata está sem assinatura e sem BTF por falta de `vmlinux`. As notificações reais e a aceitação pelo kernel seguem sem teste. Nada foi instalado ou carregado no aparelho.

## English

**Offline-verified candidate.** All five named functions match stock in raw bytes. Normalized sections and relocations, six import CRCs and two export CRCs match. The `depends`, `vermagic` and `license` fields match.

The implementation and headers come from [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/virt/gunyah/gh_mem_notifier.c). Four import CRCs came from compiled kernel objects. The other two match exports of the original `gh_rm_drv` and the corresponding functions extracted from [gh_rm_core.c](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/virt/gunyah/gh_rm_core.c) and compiled as a probe. The probe checks export types and does not constitute a full reconstruction of `gh_rm_drv`.

The candidate is unsigned and lacks BTF because `vmlinux` was unavailable. Real notifications and kernel acceptance remain untested. Nothing was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/gh_mem_notifier/) · [Fontes](../references/nx809j-gh-mem-notifier/sources.json) · [Fonte do provedor](../references/nx809j-gh-mem-notifier/provider-source.json) · [Resumo](../validation/gh-mem-notifier-candidate.json) · [Funções](../validation/gh-mem-notifier-functions.json) · [Seções](../validation/gh-mem-notifier-runtime.json) · [CRCs](../validation/gh-mem-notifier-import-providers.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-notifier-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_gh_mem_notifier.sh
~~~

Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
