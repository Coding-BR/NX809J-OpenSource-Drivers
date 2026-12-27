# hwmon · Fontes / Sources

## Português

Base do pacote original NX809J em `kernel_platform/common/drivers/hwmon/hwmon.c`.

SHA-256 original `6b7a3b3a58fe75d044aa4686a906e06b1f6b2603c5110968878acf37c40dda75`.

Foram acrescentadas as funções `devm_hwmon_match` e `devm_hwmon_device_unregister` e sua exportação a partir do Android Common 6.6. A [revisão fixada](https://android.googlesource.com/kernel/common/+/c0a5051a72853684b8d1badb447b68bed00a3f92/drivers/hwmon/hwmon.c) tem SHA-256 `8dc91271d2f99d69ff16e72d8b64f92a11a0f0bf7bd458f0eafb48ee36ab0254`. O [patch](../../drivers/hwmon/reconstruction.patch) registra a alteração e os metadados Coding-BR. O arquivo mantém a licença GPL-2.0-only original.

## English

The base is the local NX809J original package at `kernel_platform/common/drivers/hwmon/hwmon.c`.

Original SHA-256 `6b7a3b3a58fe75d044aa4686a906e06b1f6b2603c5110968878acf37c40dda75`.

The functions `devm_hwmon_match` and `devm_hwmon_device_unregister` and their export were added from Android Common 6.6. The [pinned revision](https://android.googlesource.com/kernel/common/+/c0a5051a72853684b8d1badb447b68bed00a3f92/drivers/hwmon/hwmon.c) has SHA-256 `8dc91271d2f99d69ff16e72d8b64f92a11a0f0bf7bd458f0eafb48ee36ab0254`. The [patch](../../drivers/hwmon/reconstruction.patch) records the change and Coding-BR metadata. The original GPL-2.0-only license is preserved.
