# qti_thermal_vendor_hooks · Sources / Fontes

## Used / Usada

[Qualcomm source in Crisp](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/thermal/qcom/qti_thermal_vendor_hooks.c) at `e3790eee85fb8ebee9df53b6fe198980b5a76467`, GPL-2.0-only.

Local file `references/nx809j-qti-thermal-vendor-hooks/qti_thermal_vendor_hooks.c`.
Git blob `ace7bc0f44aea5f72f546486a2693138bed4818c`. SHA-256 `d76a9476978c08baea6b20933979c522a89ec3c70f2c70998e9b139ec964168d`.

The public source registers an additional cooling-statistics hook. The candidate removes that hook because it is absent from the stock module. The prepared kernel supplies the thermal trace hook declaration. [Candidate](../../drivers/qti_thermal_vendor_hooks/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

A fonte pública registra um hook adicional de estatísticas de resfriamento. O candidato o remove porque ele não aparece no módulo original. A declaração do hook térmico vem do kernel preparado.

Stock SHA-256 `b366e814ffa29fd42323a5331ff73e57fc07ff373e732b26b6aae3820d0f0016`.
