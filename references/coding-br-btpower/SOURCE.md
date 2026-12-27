# btpower · Fontes / Sources

| Arquivo local / Local file | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `btpower-public.c` | [NX809J vendor](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/bt-kernel/pwr/btpower.c) | `efee6f411184886b0fbdaf63fc9db36b3ed96036` | GPL-2.0-only | `c6855aa5555d38de4bb77a303089b9e10bf1a037` | `a370a3803f527225e9d3ee8e28042006a70fa6ced5d60cd75f020c0bab75b630` |
| `btpower-public.h` | [NX809J vendor](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/vendor/qcom/opensource/bt-kernel/include/btpower.h) | same commit | GPL-2.0-only | `845e6d38caf5abd03ce9ee025cba668ce8106123` | `8a3a92843a0a3180b411e8e6a1575b32f23bad408b161fa81f7540924bcf49a0` |
| `qcom-pinctrl.h` | [Qualcomm pinctrl header](https://android.googlesource.com/kernel/msm/+/03c2d42aa4bc362578b3824a81583638e2e23151/include/linux/pinctrl/qcom-pinctrl.h) | `03c2d42aa4bc362578b3824a81583638e2e23151` | GPL-2.0-only | `f14d63ca8556121c7476febd5927324377490044` | `a522d33b15c1200141b92715f3509212cc30e8aae3fecb4e1068fa1673b293d6` |

Os arquivos do fornecedor coincidem com a cópia local preservada. O [candidato](../../drivers/btpower/) altera a inclusão do cabeçalho pinctrl para a cópia local e acrescenta os metadados Coding-BR. O cabeçalho `cnss_utils.h` é uma declaração criada para a compilação offline a partir da chamada existente. O tipo de retorno não foi confirmado. A ABI CNSS e a declaração histórica de pinctrl exigem revisão no kernel alvo.

The vendor files match the preserved local copy. The candidate includes the local copy of the historical pinctrl header and adds Coding-BR metadata. The `cnss_utils.h` declaration was inferred from the call site for offline compilation. Its return type is unconfirmed. The CNSS ABI and historical pinctrl declaration require target kernel review.

The build enables `CONFIG_FMD_ENABLE` and `CONFIG_QCOM_AOSS_QMP` for the observed original imports. The virtual source path `../vendor/qcom/opensource/bt-kernel/pwr` reproduces file-name macros. Three compiler-generated key names are mapped explicitly in [symbol-map.json](../../drivers/btpower/symbol-map.json). The unnamed 120-byte prefix and 48-byte suffix of `.rodata` are compared byte for byte alongside named objects and relocations.
