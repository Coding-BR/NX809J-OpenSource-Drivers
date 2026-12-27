# governor_msm_adreno_ro · Fontes / Sources

## Português

O [candidato](../../drivers/governor_msm_adreno_ro/) foi escrito a partir do módulo original NX809J, SHA-256 `41b0e4f6f3537809c31e966adc6e6e6f50f067639a16ca22c297328d0e1af44c`. A análise usou Ghidra via REA, símbolos ELF, relocações e instruções ARM64. As duas funções de callback retornam zero sem alterar a frequência. O registro retorna o resultado do devfreq e a remoção registra erros.

O [governor.h](../../drivers/governor_msm_adreno_ro/include/governor.h) foi copiado do [Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/drivers/devfreq/governor.h), SHA-256 `c7cbcd63ac874d2e2c9237ffc06e0384d54f1ce5d40c8184472ae4a93dfcf2e1`. A cópia foi comparada com a árvore local preparada. O aviso GPL-2.0-only original foi preservado.

## English

The candidate was written from the NX809J binary identified above using Ghidra through REA, ELF symbols, relocations and ARM64 instructions. Both callbacks return zero without changing the frequency. Registration returns the devfreq result and removal logs errors.

The governor header is from Linux v6.12 at the link above. Its hash matches the prepared local kernel header. The original GPL-2.0-only notice was preserved.

[Symbol map](symbol-map.json) · [Audit](../../validation/governor-msm-adreno-ro-candidate.json)
