# gpio_keys_nubia · Fontes / Sources

| Material | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|
| ELF local `../nx809j-imem-magisk/.build/zte-misc-protected-image/tree/lib/modules/gpio_keys_nubia.ko` | NX809J Android 16, 6.12.23 | GPL in module metadata | `8cb89f5068195396a5db5fba1c51f2cf6056884dbb00f7ee8af5041ccd6f32b3` |
| [Linux gpio_keys.c](https://github.com/torvalds/linux/blob/2c85ebc57b3e1817b6ce1a6b703928e113a90442/drivers/input/keyboard/gpio_keys.c) · [cópia local / local copy](upstream/gpio_keys.c) | v5.10, commit `2c85ebc57b3e1817b6ce1a6b703928e113a90442` | GPL-2.0-only | `a7fb2c481dd8c1251312a6fb93d2ce6366d4f2aa49feba5d700d48a56aaa3f3a` |
| [Candidata local / Local candidate](../../drivers/gpio_keys_nubia/gpio_keys_nubia.c) | Base Linux adaptada com lógica inferida do ELF / Linux base with logic inferred from ELF | GPL-2.0-only | `7f3c76f76ef6270175ef91770d6fd3fa29f83cf30c02f028c0d5c47051c7cc8f` |

O Ghidra via REA examinou as 24 funções do ELF. A [revisão](../../validation/gpio-keys-nubia-ghidra-review.json) registra a identidade da análise e os endereços. A busca por uma árvore pública específica da Nubia não encontrou uma correspondência confirmada. A base Linux v5.10 foi escolhida pela estrutura de temporizadores e pelo fluxo de GPIO. A lógica de GPIO secundário, supressão de estados repetidos e `GamekeyStatus` foi inferida do ELF. O código privado e a inicialização precisam de revisão adicional.

Ghidra through REA examined all 24 ELF functions. The Linux v5.10 base was chosen for its timer and GPIO flow. No confirmed matching public Nubia source tree was found. Secondary GPIO handling, duplicate-state suppression and `GamekeyStatus` were inferred from the ELF. Private data and initialization still need further review.

## Documentação consultada / Documentation reviewed

Arquivos obtidos do Linux v6.12, commit `adc218676eef25575469234709c2d87185ca223a`. / Files retrieved from Linux v6.12 at the same commit.

| Arquivo / File | Licença / License | SHA-256 |
|---|---|---|
| [GPIO descriptor consumer](https://github.com/torvalds/linux/blob/adc218676eef25575469234709c2d87185ca223a/Documentation/driver-api/gpio/consumer.rst) | Sem SPDX no arquivo / no file SPDX, see Linux COPYING | `671e162054432d7b07b0b2689d186180c1a392243de2407ab392f4fbb4046ac3` |
| [Input programming](https://github.com/torvalds/linux/blob/adc218676eef25575469234709c2d87185ca223a/Documentation/input/input-programming.rst) | Sem SPDX no arquivo / no file SPDX, see Linux COPYING | `2c6382b5e425dfc00821c8ef7600f6f9f3a30e429f07f9bbc04a2cade482171e` |
| [Devres](https://github.com/torvalds/linux/blob/adc218676eef25575469234709c2d87185ca223a/Documentation/driver-api/driver-model/devres.rst) | Sem SPDX no arquivo / no file SPDX, see Linux COPYING | `5c1cfcdb1aecf80a62817b56c001fe941a54dcbcb565c80c52d597856cf4ab80` |
| [GPIO keys binding](https://github.com/torvalds/linux/blob/adc218676eef25575469234709c2d87185ca223a/Documentation/devicetree/bindings/input/gpio-keys.yaml) | GPL-2.0-only | `4a0cfafc66eb6ff27616c3e24ee57e4cd10df1ca677c8e35b137db8fbd20a62e` |

O binding genérico orienta a API e não documenta a propriedade Nubia `gpion`. / The generic binding informs API review and does not document the Nubia `gpion` property.

## Revisão de logs / Log review

A desmontagem do ELF original confirmou as mensagens de `GamekeyStatus` e dos auxiliares sysfs, incluindo a posição do log de escrita após validação do bitmap. A candidata tem SHA-256 `7f3c76f76ef6270175ef91770d6fd3fa29f83cf30c02f028c0d5c47051c7cc8f`. [Revisão atual](../../validation/gpio-keys-nubia-review-summary.json).

Stock ELF disassembly confirmed the `GamekeyStatus` and sysfs helper messages, including the store log after bitmap validation. The current candidate hash is given above.

A [nova revisão offline](../../validation/gpio-keys-nubia-next-summary.json) reutilizou essas fontes. Nenhuma fonte externa nova foi incorporada. / The new offline review reused these sources. No new external source was incorporated.
