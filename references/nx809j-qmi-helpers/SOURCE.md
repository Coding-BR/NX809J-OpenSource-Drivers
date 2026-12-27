# qmi_helpers · Sources / Fontes

Original files retain their GPL-2.0 notices. / Os arquivos preservam as licenças originais.

| Local file | Source | Git blob | SHA-256 |
|---|---|---|---|
| `qmi_encdec_linux_v6.6.c` | [Public source](https://github.com/torvalds/linux/blob/ffc253263a1375a65fa6c9f62a893e9767fbebfa/drivers/soc/qcom/qmi_encdec.c) | `5c7161b18b7240056c1ab053d17eb8e961ad9925` | `5afc50bb65f008b9c353fddabf3d6c48f3d67a2c63f561b92f6b8f0ed24da76b` |
| `qmi_encdec.c` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/qmi_encdec.c) | `c38344042c5f666bef734af5112b3269e5de06ce` | `0b103386737949fd81468e3a6754db350250394abf53174a8dfba594afec46d3` |
| `qmi_interface.c` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/qmi_interface.c) | `ccb9734bc2a71dde5f4f888b433e98249b093a0f` | `7f7c8fe475cefec53b129dbe7791d3ffa256ccae67dacb74e2148c5e30db445a` |
| `qmi.h` | [Public source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/qmi.h) | `e0d8115a4b2c6394d4f2426eb05739862674aecf` | `04da25600622dd5a760cf130eb04a1361e18ada2c0de65ed98a288e5bc367033` |

The candidate combines the Linux v6.6 encoder with the Qualcomm decoder bounds checks and the vendor QMI transaction layout. The decoder preserves the original 32-bit length storage observed in the stock instructions. The vendor socket send timeout was omitted because it is absent from the stock module. Both C files include the local target header. The [patch](changes.patch) records the adaptations.

O candidato combina o codificador Linux v6.6 com as verificações de limites do decodificador Qualcomm e a estrutura de transação QMI do fornecedor. O decodificador preserva o armazenamento de comprimento de 32 bits observado nas instruções originais. O timeout de envio do socket do fornecedor foi omitido porque não aparece no módulo original. Os dois arquivos C incluem o cabeçalho local. O [patch](changes.patch) registra as adaptações.

[Candidate / Candidato](../../drivers/qmi-helpers/) · [Symbol map](symbol-map.json).

Stock SHA-256 `05cfee16fadf0335645b5fc3346782f6c8924eeffb9350301aa45e4834946bff`.
