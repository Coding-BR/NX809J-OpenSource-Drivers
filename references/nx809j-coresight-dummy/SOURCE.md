# coresight-dummy · Sources / Fontes

## Used / Usadas

| File | Source | License | Git blob | SHA-256 |
|---|---|---|---|---|
| `coresight-dummy.c` | [Crisp, e3790eee](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwtracing/coresight/coresight-dummy.c) | GPL-2.0 | `e2a7176ad6ab385606d76c1f4deea0755d33cfdf` | `ab82bf128bfd6386467a8a3a3023c9ebcee2007556fdfa54f73740d077522405` |
| `coresight-priv.h` | [Crisp, e3790eee](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwtracing/coresight/coresight-priv.h) | GPL-2.0 | `f241eedff03ca91e02a91f1712ec3f3753983ba2` | `94b95031a3c76dee5536871bd7c347cd0b50c2ace20968adf55571a12f7d613d` |
| `coresight-common.h` | [Crisp, e3790eee](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwtracing/coresight/coresight-common.h) | GPL-2.0 | `2f5bb9350a8478f4a1d6bd71fb19a16a9d1004dd` | `fd2c386e674772c322afed0887c6735216a09c6bd74ab184d5768bad4021edda` |
| `coresight-qmi.h` | [Crisp, e3790eee](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwtracing/coresight/coresight-qmi.h) | GPL-2.0 | `4f0ffe43aaab71962e8bd53c2562025f6694ce84` | `3e608706c1870cea1b968ad0dbf1844c474112b4ed10cb9e252b64e87400214b` |

Local copies / Cópias locais are in `references/nx809j-coresight-dummy/`. The C source is GPL-2.0-only. Each header retains its original SPDX and copyright notice.

[Candidate](../../drivers/coresight-dummy/) · [Changes](changes.patch) · [Symbol map](symbol-map.json). The candidate uses the prepared kernel’s public CoreSight header and adapts mode claiming, trace ID lifetime and QMI assignment to the stock disassembly. It releases the temporary QMI request and resets the mode on assignment failure. These safety changes are not byte-identical to stock. No device test was performed.

O candidato usa o cabeçalho público CoreSight da árvore preparada e adapta o controle de modo, a vida útil do ID e a atribuição QMI conforme a desmontagem do original. Libera a requisição temporária e reinicia o modo em caso de falha. Essas mudanças de segurança diferem do original. Nenhum teste físico foi realizado.

## Reviewed / Consultadas

[Public QMI implementation](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwtracing/coresight/coresight-qmi.c) at the same revision was inspected for request ownership. Its local research copy has SHA-256 `cba6ec72add16302ed7bb1e3fc886273c49555d13e2bb17bed20d9bb8b09a019`. The target provider’s ownership contract remains unverified.

The stock module and diagnostic symbol table came from the existing local project evidence. The original local kernel header supplies the target CoreSight structures. The public vendor headers are preserved here for provenance.
