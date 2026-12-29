# gh_msgq · Reconstrução / Reconstruction

## Português

**Candidata validada offline.** As 13 funções nomeadas coincidem em bytes brutos com o original. Os 24 CRCs de importação e os sete de exportação coincidem. A comparação de seções e relocações normalizadas passou em duas compilações locais. Os campos `depends`, `vermagic` e `license` coincidem.

O código vem da [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/virt/gunyah/gh_msgq.c). Os cabeçalhos vêm da [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4). A opção `CONFIG_QTVM_WITH_AVF` seleciona a faixa de rótulos observada no original. A primeira compilação sem essa opção apresentou diferenças nas verificações de rótulos. A escolha foi confirmada pela nova comparação das 13 funções.

Os 24 CRCs importados foram reproduzidos de objetos compilados do kernel. A candidata permanece sem assinatura e sem BTF por falta de `vmlinux`. A comunicação real com o hipervisor e a aceitação pelo kernel seguem sem teste. Nada foi instalado ou carregado no aparelho.

## English

**Offline-verified candidate.** All 13 named functions match stock in raw bytes. All 24 import and seven export CRCs match. Normalized sections and relocations passed comparison in two local builds. The `depends`, `vermagic` and `license` fields match.

The code comes from [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/virt/gunyah/gh_msgq.c). The headers come from [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4). The `CONFIG_QTVM_WITH_AVF` option selects the label range observed in stock. The first build without this option differed in label checks. The second comparison confirmed the choice across all 13 functions.

All 24 import CRCs were reproduced from compiled kernel objects. The candidate is unsigned and lacks BTF because `vmlinux` was unavailable. Real hypervisor communication and kernel acceptance remain untested. Nothing was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/gh_msgq/) · [Fontes e hashes](../references/nx809j-gh-msgq/sources.json) · [Resumo](../validation/gh-msgq-candidate.json) · [Funções](../validation/gh-msgq-functions.json) · [Seções](../validation/gh-msgq-runtime.json) · [CRCs](../validation/gh-msgq-import-providers.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-gh-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_gh_msgq.sh
~~~

Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. Os relatórios de provedores versionados são usados na ligação. / Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools. Linking uses the versioned provider reports.
