# Fontes / Sources

| Arquivo / File | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `repeater.c` | [LineageOS SM8650](https://github.com/LineageOS/android_kernel_qcom_sm8650/blob/90728604af8ce8d70a69a591b1121fd9f762fb75/drivers/usb/repeater/repeater.c) | `90728604af8ce8d70a69a591b1121fd9f762fb75` | GPL-2.0-only (kernel COPYING; MODULE_LICENSE GPL) | `2c802af433e6fb115e6a4296c5d2f206d0ef5c1e` | `f5d367f6a2bc6159588387c2964c7b771e0c91a2bc5942222ed0ba0087298144` |
| `repeater.h` | [LineageOS SM8650](https://github.com/LineageOS/android_kernel_qcom_sm8650/blob/90728604af8ce8d70a69a591b1121fd9f762fb75/include/linux/usb/repeater.h) | `90728604af8ce8d70a69a591b1121fd9f762fb75` | GPL-2.0-only | `2cd8750bcdab3db98f8338bdf668d7866dbb7623` | `b24355e62381c349ee2b3de860b9b0f29d699192b0b6804cb692611bbe29511d` |

[Licença do kernel / Kernel license](https://github.com/LineageOS/android_kernel_qcom_sm8650/blob/90728604af8ce8d70a69a591b1121fd9f762fb75/COPYING).

O candidato remove o endpoint opcional ausente no módulo NX809J e ajusta a condição inicial de `usb_put_repeater` conforme a comparação com o binário original. O cabeçalho remove a declaração correspondente. O fonte C recebe metadados Coding-BR. / The candidate removes the optional endpoint absent from the NX809J module and adjusts the initial condition in `usb_put_repeater` based on comparison with the original binary. The header removes the corresponding declaration. The C source receives Coding-BR metadata.
