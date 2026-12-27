# qcom_pdr_msg · Fontes / Sources

| Arquivo local / Local file | Origem / Origin | Revisão / Revision | Licença / License | Git blob | SHA-256 |
|---|---|---|---|---|---|
| `qcom_pdr_msg.c` | [Linux stable](https://github.com/gregkh/linux/blob/v6.12.23/drivers/soc/qcom/qcom_pdr_msg.c) | v6.12.23 | GPL-2.0 | `bf3e4a47165e39b7aea850cdd6d2344ce4a18d65` | `296106034f2c1f53155628ac7a1c2345378b52ee0a620c1e86cd2dcf3af8eb9a` |
| `pdr_internal.h` | [Linux stable](https://github.com/gregkh/linux/blob/v6.12.23/drivers/soc/qcom/pdr_internal.h) | v6.12.23 | GPL-2.0 | `8d17f7fb79e782a9ab0696666c39de3cfc989795` | `5d111abefbee3bd794dc1a3fe73b961bb2a67bfbf5cec843abb08810dc0cc80f` |
| `pdr.h` | [Linux stable](https://github.com/gregkh/linux/blob/v6.12.23/include/linux/soc/qcom/pdr.h) | v6.12.23 | GPL-2.0 | `83a8ea612e69a359b702fb5b29cbc055246386d6` | `81566f9a172520aae215f4cadedb8cee538e3b0f152f88ae418449a1411765e2` |
| `qmi.h` | [Linux stable](https://github.com/gregkh/linux/blob/v6.12.23/include/linux/soc/qcom/qmi.h) | v6.12.23 | GPL-2.0 | `469e02d2aa0d8157ab4732c0960dea73e52590fe` | `688f94ee0c076edd5dad6a6d3d5f988fda10d8b12922df711252ad9844566854` |

O código e os cabeçalhos coincidem com a árvore local preservada. O candidato acrescenta os metadados Coding-BR. O teste de host usa uma cópia de `pdr.h` e definições mínimas de tipos QMI baseadas em `qmi.h`. O build do módulo usa os cabeçalhos reais do kernel.

The source and headers match the preserved local tree. The candidate adds Coding-BR metadata. The host test uses a copy of `pdr.h` and minimal QMI type definitions based on `qmi.h`. The module build uses the actual kernel headers.
