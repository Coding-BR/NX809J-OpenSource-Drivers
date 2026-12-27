# pinctrl-spmi-gpio · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência de execução offline.** O driver controla os pinos GPIO do PMIC Qualcomm por SPMI.

- A fonte OnePlus SM8850 e os cabeçalhos privados Nubia coincidem em 31/31 funções e nas seções e relocações de execução comparadas.
- Os 41 CRCs de importação coincidem. Aliases, licença e dependências coincidem.
- Três compilações limpas produziram o SHA-256 `ae92d80abbfad215fed525df9d07c8cfb0a7f7416cdcda425c650c0c6f6252d8`.
- O prefixo de `vermagic` difere. A candidata está sem assinatura. A aceitação pelo kernel, a configuração de pinos e o comportamento físico permanecem sem teste. Nada foi instalado.

[Fontes](../references/nx809j-pinctrl-spmi-gpio/SOURCE.md) · [Código](../drivers/pinctrl_spmi_gpio/) · [Auditoria](../validation/pinctrl-spmi-gpio-candidate.json) · [Relocações](../validation/pinctrl-spmi-gpio-runtime.json) · [Reprodução](../validation/pinctrl-spmi-gpio-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT`, depois execute `tools/build_pinctrl_spmi_gpio.sh`. Use uma pasta de saída nova. O script não acessa o smartphone.

## English

**Offline runtime match.** This driver controls Qualcomm PMIC GPIO pins over SPMI.

- The OnePlus SM8850 source and Nubia private headers match 31/31 functions and the compared runtime sections and relocations.
- All 41 import CRCs match. Aliases, license and dependencies match.
- Three clean builds produced SHA-256 `ae92d80abbfad215fed525df9d07c8cfb0a7f7416cdcda425c650c0c6f6252d8`.
- The `vermagic` prefix differs. The candidate is unsigned. Kernel acceptance, pin configuration and physical behavior remain untested. Nothing was installed.

[Sources](../references/nx809j-pinctrl-spmi-gpio/SOURCE.md) · [Code](../drivers/pinctrl_spmi_gpio/) · [Audit](../validation/pinctrl-spmi-gpio-candidate.json) · [Relocations](../validation/pinctrl-spmi-gpio-runtime.json) · [Reproducibility](../validation/pinctrl-spmi-gpio-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` and `OUT`, then run `tools/build_pinctrl_spmi_gpio.sh` with a new output directory. The script does not access the phone.
