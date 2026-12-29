# qcom-reboot-reason · Reconstrução / Reconstruction

## Português

**Candidata validada offline.** As cinco funções nomeadas coincidem em bytes brutos. As seções e relocações normalizadas e os nove CRCs de importação coincidem. O original não exporta símbolos. Os campos `depends`, `vermagic` e `license` coincidem.

A fonte [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/power/reset/qcom-reboot-reason.c) tinha seis entradas na tabela de razões. A coleta original contém mais duas, `ftmmode` com `0x21` e `LONGPRESS` com `0x22`. A [extração da tabela](../validation/qcom-reboot-reason-stock-table.json) registra os valores. A compilação verifica a fonte original e reproduz a adaptação a partir dessa tabela.

Os nove CRCs importados foram reproduzidos de objetos do kernel. A candidata está sem assinatura e sem BTF por falta de `vmlinux`. O reinício físico e a aceitação pelo kernel seguem sem teste. Nada foi instalado ou carregado no aparelho.

## English

**Offline-verified candidate.** All five named functions match in raw bytes. Normalized sections and relocations and all nine import CRCs match. Stock has no exports. The `depends`, `vermagic` and `license` fields match.

The [LineageOS SM8850 source](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/power/reset/qcom-reboot-reason.c) contained six reason-table entries. The original capture contains two more, `ftmmode` with `0x21` and `LONGPRESS` with `0x22`. The [table extraction](../validation/qcom-reboot-reason-stock-table.json) records the values. The build verifies the upstream source and reproduces the adaptation from this table.

All nine import CRCs were reproduced from kernel objects. The candidate is unsigned and lacks BTF because `vmlinux` was unavailable. Physical reboot and kernel acceptance remain untested. Nothing was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/qcom-reboot-reason/) · [Fonte original](../references/nx809j-qcom-reboot-reason/) · [Resumo](../validation/qcom-reboot-reason-candidate.json) · [Funções](../validation/qcom-reboot-reason-functions.json) · [Seções](../validation/qcom-reboot-reason-runtime.json) · [CRCs](../validation/qcom-reboot-reason-import-providers.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-reboot-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_reboot_reason.sh
~~~

Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
