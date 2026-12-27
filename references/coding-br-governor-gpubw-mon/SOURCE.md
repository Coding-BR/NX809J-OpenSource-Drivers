# governor_gpubw_mon source / Fonte do governador

Used sources / Fontes usadas

| Local file | Upstream | Revision | License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `governor_gpubw_mon.c` | [NX809J vendor source](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/graphics-kernel/governor_gpubw_mon.c) | `efee6f411184886b0fbdaf63fc9db36b3ed96036` | GPL-2.0-only | `88fc1c723a112062a578dd05e3fc442e0e1c1d82` | `62a8a7d3f1fed40cc07850fbc35eb4e3dbd1128ad9500b2aae4aed14206df162` |
| `msm_adreno_devfreq.h` | [NX809J vendor header](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/graphics-kernel/msm_adreno_devfreq.h) | same commit | GPL-2.0-only | `6754c65ec1791189143ea7d55c8ab0efb8835e36` | `e568366c1d325a661c1e222b28605f71854080e7b3c4d487bec904fc1ff7d287` |
| `governor.h` | [Linux devfreq header](https://github.com/gregkh/linux/blob/v6.12.23/drivers/devfreq/governor.h) | v6.12.23 | GPL-2.0-only | `0adfebc0467a3db39278814fa66d2b1f25d61f7a` | `c7cbcd63ac874d2e2c9237ffc06e0384d54f1ce5d40c8184472ae4a93dfcf2e1` |

Os arquivos coincidiram com a cópia local. O [candidato](../../drivers/governor_gpubw_mon/) acrescenta o registro e a remoção como módulo independente, além dos metadados Coding-BR. A árvore de origem também usa esse código dentro do KGSL. A correspondência com o módulo independente foi verificada por comparação binária. / The files matched the local copy. The candidate adds standalone module registration and removal plus Coding-BR metadata. The source tree also uses this code within KGSL. Binary comparison checks the standalone form.

O caminho virtual `../soc-repo/drivers/devfreq` é usado somente nas macros de nome de arquivo para reproduzir as etiquetas de alocação observadas no original. / The virtual path is used for file-name macros to reproduce allocation tags observed in the original.
