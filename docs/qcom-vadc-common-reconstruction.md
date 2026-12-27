# qcom-vadc-common · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência de execução offline.** O módulo fornece conversões e tabelas de calibração para ADCs Qualcomm.

- A fonte Sony fixada e seus dois cabeçalhos produziram 33/33 funções com bytes idênticos aos do original.
- As seções de execução comparadas e suas relocações coincidem. As 11 exportações, seus CRCs e classes coincidem. Os 2 CRCs de importação também coincidem.
- Três compilações limpas produziram o mesmo SHA-256 `ea228988938cd6f5da1449a47f6acab846da700e7c220534224eed4a58ab6df0`.
- O prefixo de `vermagic` difere e o restante coincide. O módulo está sem assinatura. A aceitação pelo kernel e a leitura de sensores no aparelho permanecem sem teste. Nada foi instalado.

[Fontes](../references/nx809j-qcom-vadc-common/SOURCE.md) · [Código](../drivers/qcom_vadc_common/) · [Auditoria](../validation/qcom-vadc-common-candidate.json) · [Relocações](../validation/qcom-vadc-common-runtime.json) · [Reprodução](../validation/qcom-vadc-common-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT`, depois execute `tools/build_qcom_vadc_common.sh`. Use uma pasta de saída nova. O script não acessa o smartphone.

## English

**Offline runtime match.** This module provides conversion routines and calibration tables for Qualcomm ADCs.

- The pinned Sony source and its two headers produced 33/33 functions with bytes identical to stock.
- Compared runtime sections and relocations match. All 11 exports, their CRCs and export classes match. Both import CRCs match.
- Three clean builds produced SHA-256 `ea228988938cd6f5da1449a47f6acab846da700e7c220534224eed4a58ab6df0`.
- The `vermagic` prefix differs and the remainder matches. The module is unsigned. Kernel acceptance and physical sensor readings remain untested. Nothing was installed.

[Sources](../references/nx809j-qcom-vadc-common/SOURCE.md) · [Code](../drivers/qcom_vadc_common/) · [Audit](../validation/qcom-vadc-common-candidate.json) · [Relocations](../validation/qcom-vadc-common-runtime.json) · [Reproducibility](../validation/qcom-vadc-common-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` and `OUT`, then run `tools/build_qcom_vadc_common.sh` with a new output directory. The script does not access the smartphone.
