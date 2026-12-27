# cpu_hotplug · Fontes / Sources

## Português

A base GPL-2.0-only vem do [kernel MSM Android 5.15](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/drivers/thermal/cpu_hotplug.c), revisão `67e8fd9e7d595f3edbf9a28fc380b083b1cc2953`. SHA-256 do arquivo publicado `4f9a37d76d51a57825eceb3b03021bb8375075902ab0afb965de69ae01d31c7b`.

O [patch](../../drivers/cpu_hotplug/reconstruction.patch) adapta o retorno do callback de remoção para `void`, exigido pela API 6.12 usada na compilação, e inclui os metadados Coding-BR. A licença original foi preservada. A origem é uma versão pública anterior, cuja correspondência foi avaliada contra o módulo NX809J.

## English

The GPL-2.0-only base comes from [Android MSM 5.15](https://android.googlesource.com/kernel/msm/+/67e8fd9e7d595f3edbf9a28fc380b083b1cc2953/drivers/thermal/cpu_hotplug.c), revision `67e8fd9e7d595f3edbf9a28fc380b083b1cc2953`. The published file SHA-256 is `4f9a37d76d51a57825eceb3b03021bb8375075902ab0afb965de69ae01d31c7b`.

The [patch](../../drivers/cpu_hotplug/reconstruction.patch) changes the removal callback return type to `void` for the 6.12 build API and adds Coding-BR metadata. The original license is preserved. The older public source was compared against the NX809J module.
