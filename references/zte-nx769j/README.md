# Referência NX769J / NX769J reference

Os sete arquivos em [source](source/) foram preservados sem alterações. São do NX769J, Android 14, kernel 6.1.25. Servem de referência para o subsistema `zte_power_supply` do NX809J.

The seven files in [source](source/) are unmodified NX769J reference files. They cover the power-supply header, core, sysfs, hwmon, LEDs, Kconfig and Makefile.

As cópias locais vieram do espelho BotchedRPR na revisão fixa registrada em [source.json](source.json). Cada SHA-256 coincide com a entrada correspondente do pacote oficial ZTE, registrada em [official.json](official.json). O pacote completo do kernel não está incluído. O [inventário de espelhos](mirrors.json) contém as demais referências pesquisadas.

The original notices are preserved. See the kernel's [GPL-2.0 license](../../LICENSE). The NX809J reconstruction is maintained separately in [variants](../../variants/u30-reference/zte_power_supply/).

Para a comparação local, `--msm-kernel` pode apontar para `references/zte-nx769j/source`. O script adapta cópias temporárias para compilar com o kernel 6.12.
