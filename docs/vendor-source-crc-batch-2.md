# Segundo lote vendor_dlkm · Comparação offline

| Módulo | Funções | CRCs de importação | CRCs de exportação |
| --- | ---: | ---: | ---: |
| leds-qpnp-vibrator-ldo | 13/13 | 29/29 | 0 |
| thermal_config | 5/5 | 23/23 | 0 |
| lmh_stats | 13/13 | 34/34 | 0 |
| zsmalloc | 30/30 | 46/46 | 12/12 |
| hwmon | 47/47 | 65/65 | 11/11 |
| lt9611uxc | 39/39 | 97/97 | 0 |

As funções, seções e relocações normalizadas, metadados e CRCs coincidiram. Os CRCs de importação foram gerados de objetos do kernel. A implementação ARM64 de `strlen` foi usada para obter o CRC nos módulos que a importam.

As candidatas permanecem sem assinatura. Nenhum módulo foi carregado ou instalado. A aceitação pelo kernel e o funcionamento físico permanecem sem teste.

As [fontes e hashes](../references/nx809j-vendor-candidates) e os [relatórios](../validation) permitem repetir a comparação conforme o [primeiro lote](vendor-source-crc-batch.md).

## English

All six candidates matched raw function bytes, normalized runtime sections and relocations, metadata and symbol versions offline. Import CRCs came from compiled kernel objects. The candidates remain unsigned and uninstalled. Kernel acceptance and physical operation remain untested.
