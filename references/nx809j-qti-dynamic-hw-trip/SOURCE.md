# qti_dynamic_hw_trip · Fontes / Sources

A compilação atual usa os arquivos da revisão [OnePlusOSS d56830f69fa7](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). O código do fornecedor foi preservado. / The current build uses the unchanged vendor files from this pinned revision.

| Arquivo usado / File used | Licença / License | Git blob | SHA-256 |
|---|---|---|---|
| [drivers/qti_dynamic_hw_trip/qti_dynamic_hw_trip.c](../../drivers/qti_dynamic_hw_trip/qti_dynamic_hw_trip.c) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/thermal/qcom/qti_dynamic_hw_trip.c) | GPL-2.0-only | `24e4af4ef530621c0f20cbb22ce00ca4ecf6c532` | `25651921328f59e39d5f32497f3304b036aa77965b91fd72422cb17647257d6c` |
| [drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h](../../drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h) | GPL-2.0-only | `1f2ce20f1992077f3cbde44b4e178e4920c67bd1` | `bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72` |
| [drivers/qti_dynamic_hw_trip/include/linux/qcom_scmi_vendor.h](../../drivers/qti_dynamic_hw_trip/include/linux/qcom_scmi_vendor.h) · [GitHub](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/qcom_scmi_vendor.h) | GPL-2.0-only | `440a08a5e55c30699794618677025dd7bf7f5214` | `d4f38b98f96b8a82f11dafad55e5fdee81568c8c698473388cd41ad13324e08b` |

O cabeçalho comum `include/linux/scmi_protocol.h` vem do kernel local NX809J e tem SHA-256 `d9bf071e769375407b3b3bdbfdc4452860f953e1d51936123bc251c2ad4e0aa8`. / The common SCMI header comes from the supplied NX809J tree.

[Reprodução e origem dos CRCs / Reproduction and CRC provenance](../oneplus-sm8850-recovery/SOURCE.md) · [Referências da tentativa anterior / Previous investigation](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/1d0926a8b108ab0a0fe7bbfd534e28b151284879/references/nx809j-qti-dynamic-hw-trip/SOURCE.md) · [Resultado atual / Current result](../../docs/qti-dynamic-hw-trip-reconstruction.md)
