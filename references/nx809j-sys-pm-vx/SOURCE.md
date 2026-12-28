# sys_pm_vx · Fontes / Sources

[Manifesto de fontes e hashes / Source and hash manifest](sources.json)

## Português

A base veio do [LineageOS SM8750, revisão fixada](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5). O código original dessa revisão incluía plataformas diferentes das presentes no NX809J. A [base preservada](upstream-sys_pm_vx.c) e o [patch](changes.patch) documentam as alterações.

As tabelas de nomes e compatibilidades foram recuperadas das relocações do módulo original do NX809J. O extrator [reproduz a leitura](../../tools/extract_sys_pm_vx_tables.py) e compara o módulo compilado com o original. Os valores recuperados estão em [JSON](../../validation/sys-pm-vx-platform-tables.json). A assinatura de remoção foi ajustada à API do kernel 6.12 e a função de envio foi mantida separada conforme o binário.

## English

The base came from [LineageOS SM8750 at a pinned revision](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5). That source listed platforms differing from the NX809J. The [preserved base](upstream-sys_pm_vx.c) and [patch](changes.patch) document the changes.

Driver-name and compatible tables were recovered from relocations in the original NX809J module. The [extractor](../../tools/extract_sys_pm_vx_tables.py) reproduces the reading and compares the compiled module with the original. The recovered values are in [JSON](../../validation/sys-pm-vx-platform-tables.json). The removal signature was adapted to the kernel 6.12 API and the send function kept separate as in the binary.
