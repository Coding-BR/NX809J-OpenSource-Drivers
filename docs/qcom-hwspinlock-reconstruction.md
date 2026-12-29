# qcom_hwspinlock · Reconstrução / Reconstruction

## Português

**Candidata validada offline.** As seis funções nomeadas coincidem em bytes brutos. As seções e relocações normalizadas e os 17 CRCs de importação coincidem. O original não exporta símbolos. Os campos `depends`, `vermagic` e `license` coincidem.

A fonte vem da [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/hwspinlock/qcom_hwspinlock.c). Os 17 CRCs foram reproduzidos de objetos do kernel. O cabeçalho interno de spinlock e os cinco arquivos adicionais de provedores têm hashes registrados no manifesto.

A candidata está sem assinatura e sem BTF por falta de `vmlinux`. A operação dos locks físicos e a aceitação pelo kernel permanecem sem teste. Nada foi instalado ou carregado no aparelho.

## English

**Offline-verified candidate.** All six named functions match in raw bytes. Normalized sections and relocations and all 17 import CRCs match. Stock has no exports. The `depends`, `vermagic` and `license` fields match.

The source comes from [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/hwspinlock/qcom_hwspinlock.c). All 17 CRCs were reproduced from kernel objects. The internal spinlock header and five additional provider sources are hashed in the manifest.

The candidate is unsigned and lacks BTF because `vmlinux` was unavailable. Physical lock operation and kernel acceptance remain untested. Nothing was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/qcom_hwspinlock/) · [Fontes](../references/nx809j-qcom-hwspinlock/) · [Resumo](../validation/qcom-hwspinlock-candidate.json) · [Funções](../validation/qcom-hwspinlock-functions.json) · [Seções](../validation/qcom-hwspinlock-runtime.json) · [CRCs](../validation/qcom-hwspinlock-import-providers.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-hwspin-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_hwspinlock.sh
~~~

Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
