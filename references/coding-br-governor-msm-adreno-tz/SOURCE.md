# governor_msm_adreno_tz · Fontes / Sources

A fonte do fornecedor veio da árvore pública NX809J. O arquivo local revisado difere por uma inclusão de `linux/of.h`. O candidato utiliza a versão pública. Os cabeçalhos históricos SCM e QTEE fornecem declarações para compilação e exigem confirmação da ABI no kernel alvo.

The vendor source came from the public NX809J tree. The reviewed local file differs by an added `linux/of.h` include. The candidate uses the public version. Historical SCM and QTEE headers supply declarations for compilation and require target kernel ABI confirmation.

| Arquivo local / Local file | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `governor_msm_adreno_tz.c` | [NX809J vendor](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/graphics-kernel/governor_msm_adreno_tz.c) | `efee6f411184886b0fbdaf63fc9db36b3ed96036` | GPL-2.0-only | `e3d71b290ef9908e0aa6dfcfee80601cff74d495` | `f9505f680c643c9c3c8f7823afd88343baea34cf3c3c624bad5b2497e5fc4586` |
| `msm_adreno_devfreq.h` | [NX809J vendor](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/graphics-kernel/msm_adreno_devfreq.h) | same commit | GPL-2.0-only | `6754c65ec1791189143ea7d55c8ab0efb8835e36` | `e568366c1d325a661c1e222b28605f71854080e7b3c4d487bec904fc1ff7d287` |
| `qcom_scm-dcvs.h` | [Qualcomm SCM header](https://android.googlesource.com/kernel/msm/+/09e6f5604512255af760fd9178bc110dd9425b47/include/linux/qcom_scm.h) | `09e6f5604512255af760fd9178bc110dd9425b47` | GPL-2.0-only | `311bb193d082288cc9c1ff5593ba11918d550dad` | `4f24921e98769cd47c990e78d5a54bf873b25b4c0496cbf1ec4a507c0de15f39` |
| `qtee_shmbridge.h` | [Qualcomm QTEE header](https://android.googlesource.com/kernel/msm/+/f120c6c609d844320043e04a841c97bcced252f4/include/soc/qcom/qtee_shmbridge.h) | `f120c6c609d844320043e04a841c97bcced252f4` | GPL-2.0-only | `4cc332de68f68fb30b1dccdd810c07f41ede56b0` | `43ee90076c65f8b4fc360c6dd50b0400c5abff69c823bb8d1cc8db05d2d2c1db` |

O [candidato](../../drivers/governor_msm_adreno_tz/) acrescenta a exportação GPL de `msm_adreno_tz_reinit`, o registro independente e os metadados Coding-BR. O cabeçalho SCM contém apenas as declarações selecionadas. No cabeçalho QTEE, a inclusão de `secure_buffer.h` foi substituída por `linux/types.h`. A compilação usa o caminho virtual `../soc-repo/drivers/devfreq` nas macros de arquivo. Duas linhas de etiquetas de alocação diferem após essa normalização.

The candidate adds the GPL export of `msm_adreno_tz_reinit`, standalone registration and Coding-BR metadata. The SCM shim contains selected declarations. The QTEE header replaces its `secure_buffer.h` include with `linux/types.h`. The build maps file macros to the virtual path `../soc-repo/drivers/devfreq`. Two allocation-tag line numbers differ after that mapping.

**Revisão posterior / Later review.** Os cabeçalhos OnePlus confirmaram as declarações selecionadas e uma sondagem reproduziu 12/12 CRCs. A atribuição do provedor permanece inferida. / OnePlus headers confirmed the selected declarations and a type probe reproduced 12/12 CRCs. Provider ownership remains inferred. [Fontes / Sources](../nx809j-governor-abi/SOURCE.md).
