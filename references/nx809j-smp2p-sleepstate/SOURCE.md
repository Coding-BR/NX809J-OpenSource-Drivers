# smp2p_sleepstate · Sources / Fontes

## Used / Usada

| File | Source | Revision | License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `smp2p_sleepstate.c` | [Crisp Qualcomm kernel](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/soc/qcom/smp2p_sleepstate.c) | `e3790eee85fb8ebee9df53b6fe198980b5a76467` | GPL-2.0-only | `788cd4bd19568c1824939b9134b8f609a01d4490` | `5c6fad9e2e80bcdffbef7b58d6dc03eb1d512ee3c5cb8fc2f48da549a6b66651` |

Local source / Fonte local `references/nx809j-smp2p-sleepstate/smp2p_sleepstate.c`.

The [candidate](../../drivers/smp2p_sleepstate/smp2p_sleepstate.c) adds the shared-memory allocation, state and counter writes, and ordering barriers observed in the stock module. The record field names are provisional. The structure is 32 bytes with writes observed at offsets 0, 8, 16 and 24. The meaning of the first word and the remote firmware contract remain unverified. [Patch](changes.patch) · [Symbol aliases](symbol-map.json).

O candidato acrescenta a alocação de memória compartilhada, as gravações de estado e contador e as barreiras observadas no módulo original. Os nomes dos campos são provisórios. O contrato com o firmware remoto permanece sem confirmação.

## Reviewed / Consultadas

[Peridot](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/drivers/soc/qcom/smp2p_sleepstate.c) was reviewed at `062233df735dd3db2e20aea2f7d3f87c0b1ffde2` and lacked the stock shared-memory operations. The [Android MSM 5.15 source](https://android.googlesource.com/kernel/msm/+/refs/heads/android-msm-p11-5.15-tm-wear-kr3-dr-p11/drivers/soc/qcom/smp2p_sleepstate.c) was also reviewed and lacked these operations. Both are GPL-2.0-only.

The local stock module has SHA-256 `8a3da4e66f3990750b707fa87a5a092c4a5b79a00eb81169e028dc483b3d833e`. The prepared kernel tree supplies the SMEM and ARM timer headers. The diagnostic table supplies import CRCs. The [type probe](abi-probe/) is for offline CRC comparison only and must never be loaded.

## Provedor SMEM / SMEM provider

| Fonte / Source | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|
| [smem_state.c](https://github.com/gregkh/linux/blob/v6.12.23/drivers/soc/qcom/smem_state.c) · [cópia local / local copy](abi-probe/provider/smem_state.c) | Linux v6.12.23 | GPL-2.0-only | `a8be3a2f33824f44074d9ff565eddc41c95e0de2` | `39360f4a65caf991621d7c19438b500cb0bd807d617491bd95fbda9cfb0b3265` |

A fonte do provedor foi compilada localmente para gerar os CRCs de exportação. O CRC de `qcom_smem_state_get` coincidiu com o original. Os CRCs de alocação e leitura vieram da sondagem de cabeçalho. A [comparação](../../validation/smp2p-sleepstate-abi-comparison.json) registra os dois resultados. O módulo de sondagem é apenas para análise offline e nunca deve ser carregado.

The provider source was compiled locally to generate export CRCs. The `qcom_smem_state_get` CRC matched the stock module. Allocation and read CRCs came from the header probe. The linked comparison records both results. Never load the probe module.
