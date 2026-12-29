# nvmem_qcom-spmi-sdam · Reconstrução / Reconstruction

## Português

**Candidata validada offline.** As cinco funções nomeadas coincidem em bytes brutos. As seções e relocações normalizadas e os 12 CRCs de importação coincidem. O original não exporta símbolos. Os campos `depends`, `vermagic` e `license` coincidem.

A fonte vem da [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/nvmem/qcom-spmi-sdam.c). Os 12 CRCs foram reproduzidos de objetos do kernel, incluindo `devm_nvmem_register` de `drivers/nvmem/core.c`.

A candidata está sem assinatura e sem BTF por falta de `vmlinux`. O acesso real ao SDAM e a aceitação pelo kernel permanecem sem teste. Nada foi instalado ou carregado no aparelho.

## English

**Offline-verified candidate.** All five named functions match in raw bytes. Normalized sections and relocations and all 12 import CRCs match. Stock has no exports. The `depends`, `vermagic` and `license` fields match.

The source comes from [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/nvmem/qcom-spmi-sdam.c). All 12 CRCs were reproduced from kernel objects, including `devm_nvmem_register` from `drivers/nvmem/core.c`.

The candidate is unsigned and lacks BTF because `vmlinux` was unavailable. Real SDAM access and kernel acceptance remain untested. Nothing was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/nvmem_qcom-spmi-sdam/) · [Fontes](../references/nx809j-nvmem-spmi-sdam/) · [Resumo](../validation/nvmem-spmi-sdam-candidate.json) · [Funções](../validation/nvmem-spmi-sdam-functions.json) · [Seções](../validation/nvmem-spmi-sdam-runtime.json) · [CRCs](../validation/nvmem-spmi-sdam-import-providers.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-sdam-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_nvmem_spmi_sdam.sh
~~~

Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
