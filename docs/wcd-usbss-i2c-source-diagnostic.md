# WCD USBSS I²C · diagnóstico de fonte parcial / partial source diagnostic

## Português

A reconstrução local de `wcd_usbss_i2c` foi compilada como dependência do DWC3 MSM. Os [arquivos fixados](../references/nx809j-wcd-usbss-i2c-source-diagnostic/sources.json), sua [proveniência](../references/nx809j-wcd-usbss-i2c-source-diagnostic/evidence.json) e os [provedores do kernel](../references/nx809j-wcd-usbss-i2c-source-diagnostic/kernel-providers.json) identificam os insumos usados.

O código de limpeza em [wcd939x-i2c.c](../drivers/wcd-usbss-i2c/wcd939x-i2c.c) usa `regulator_bulk_disable`, uma importação ausente no módulo original. O CRC adicional foi gerado da fonte do kernel. A variante preserva essa limpeza e registra a diferença para revisão. A compilação produziu 68 CRCs de kernel coincidentes com os originais, um importado de `qti-regmap-debugfs` e 12/12 CRCs de exportação coincidentes. A comparação bruta encontrou 32/42 funções coincidentes. O runtime continua divergente.

[Relatório](../validation/wcd-usbss-i2c-source-diagnostic/report.json) · [Funções](../validation/wcd-usbss-i2c-source-diagnostic/functions.json) · [Runtime](../validation/wcd-usbss-i2c-source-diagnostic/runtime.json) · [KCFI](../validation/wcd-usbss-i2c-source-diagnostic/kcfi.json). Este diagnóstico offline não altera o histórico de testes no aparelho.

## English

The local `wcd_usbss_i2c` source was built as a DWC3 MSM dependency. Its cleanup path calls `regulator_bulk_disable`, an import absent from stock. The extra CRC was generated from kernel source. The diagnostic preserves the cleanup for review. It has 68 matching stock kernel CRCs, one import from `qti-regmap-debugfs`, 12/12 matching export CRCs and 32/42 matching raw functions. Runtime remains different. No device changes were made for this diagnostic.
