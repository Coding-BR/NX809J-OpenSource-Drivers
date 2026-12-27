# qcom_edac · Fontes / Sources

A compilação atual usa os arquivos da revisão [OnePlusOSS d56830f69fa7](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). O código do fornecedor foi preservado. / The current build uses the unchanged vendor files from this pinned revision.

| Arquivo usado / File used | Licença / License | Git blob | SHA-256 |
|---|---|---|---|
| [drivers/qcom_edac/qcom_edac.c](../../drivers/qcom_edac/qcom_edac.c) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/edac/qcom_edac.c) | GPL-2.0 | `a4299f761d5cc2f702ce6d3fe58ad9066a9f770e` | `c3f63b4765e82fd46680c7fcb87fc70c00eebc870ab0439daa64c8375b3470bc` |
| [drivers/qcom_edac/include/linux/soc/qcom/llcc-qcom.h](../../drivers/qcom_edac/include/linux/soc/qcom/llcc-qcom.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/soc/qcom/llcc-qcom.h) | GPL-2.0 | `f97f01ff3fe4fad92205ac4e6c1e8a3e03091765` | `b18b40e8baafe2b1eb729fc161be6febf068afb0ad767c6691f97ea46bab5f80` |

O [teste de layout](../../drivers/qcom_edac/check_layout.h) é local. Os cabeçalhos comuns do NX809J são `drivers/edac/edac_device.h` (SHA-256 `fcd0a4c00ab00b69223e37579d8e98b2526dd29738674c7cd9b2f7092fae2f42`) e `drivers/edac/edac_mc.h` (SHA-256 `eb90d4777c66fff98003f8841bf142bb1819a2e6cbb6154e8d53d04567ce314c`). / The layout check is local. The two common headers come from the supplied NX809J tree.

[Reprodução e origem dos CRCs / Reproduction and CRC provenance](../oneplus-sm8850-recovery/SOURCE.md) · [Referências da tentativa anterior / Previous investigation](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/1d0926a8b108ab0a0fe7bbfd534e28b151284879/references/linux-qcom-edac/SOURCE.md) · [Resultado atual / Current result](../../docs/qcom-edac-reconstruction.md)
