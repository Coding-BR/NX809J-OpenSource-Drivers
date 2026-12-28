# Qualcomm M31 eUSB2 · Fontes / Sources

O [driver OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/phy/qualcomm/phy-qcom-m31-eusb2.c) foi preservado sem alterações. A implementação publicada pelo [Linux principal](https://github.com/torvalds/linux/blob/v6.18/drivers/phy/qualcomm/phy-qcom-m31-eusb2.c) foi consultada e descartada para o candidato porque divergiu das funções do original NX809J. [Hashes e caminhos](sources.json).

The [OnePlus SM8850 driver](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/phy/qualcomm/phy-qcom-m31-eusb2.c) was preserved unchanged. The [mainline Linux implementation](https://github.com/torvalds/linux/blob/v6.18/drivers/phy/qualcomm/phy-qcom-m31-eusb2.c) was reviewed and excluded from the candidate because its functions differed from the NX809J original. [Hashes and paths](sources.json).

O [patch opcional](fix-clock-error-handling.patch) corrige dois caminhos de erro de clock e inicialização. Os testes simulados passaram com e sem o patch. O candidato comparado mantém o código original. / The [optional patch](fix-clock-error-handling.patch) fixes two clock and initialization error paths. Simulated checks passed with and without it. The compared candidate retains the original code.
