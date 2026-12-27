# zte_power_supply ABI audit

> **Histórico / Historical results** · [Resultado atual de 28/28 CRCs e testes ARM64 / Current CRC and ARM64 results](zte-power-supply-crc-result.md).

[Earlier stable kABI investigation](zte-power-supply-kabi.md) · This report records the earlier default-mode build.

[English](#english) · [Português](#português)

## English

**Status · original driver remains active. The isolated draft is not ready for installation.**

The NX809J reported `zte_power_supply` loaded with two holders, `qti_battery_charger` and `zte_charger_policy`. The module file read from the device matched the reference SHA-256 `2ae6f7615c9a4fea48a84fb2595d2f52dd049c11749b7cd2a3d9037dfcd813e8`. This pass used read-only device inspection. No module, partition, or boot setting was changed.

| Check | Baseline | Isolated draft |
|---|---:|---:|
| Exported symbols | 27 / 28 | 28 / 28 |
| Matching export CRCs | 4 / 28 | 5 / 28 |
| Matching function KCFI prefixes | 26 / 26 | 26 / 26 |
| Matching imported symbol versions | 66 / 66 | 66 / 66 |

The scan covered 305 module files in the collected vendor image. Two consumers requested six symbols in total. Both were also reported as live holders. Their requested CRCs matched the original and none matched the draft. See the [baseline audit](../validation/zte-power-supply-abi-baseline.json) and [draft audit](../validation/zte-power-supply-abi-draft.json) for individual values and artifact hashes.

The draft restores the observed export class and the exported notifier object. Stock registration code checks a property value of 65 and fields at descriptor offsets `0x10` and `0x18`. The draft interprets these as USB type list and count using the local kernel enum. This semantic interpretation remains a hypothesis. The original descriptor accesses at `0x20`, `0x28`, `0x30`, and `0x38` were also checked against the draft layout. Matching KCFI prefixes do not establish complete structure layouts or equivalent behavior.

A separate correction allocates the supply-name array at its required length. The baseline allocated space for one pointer and then wrote indexed names into it. Host tests cover two supplies, missing USB list and count, and the existing test suite. AddressSanitizer and UndefinedBehaviorSanitizer ran on the host. Leak detection is disabled because the host stubs do not model kernel-managed resource cleanup.

### Reproduce

The build needs a prepared arm64 kernel source and output tree, an LLVM toolchain, and diagnostic symbol versions. Set `STABLE=0` to reproduce the default-mode results in this report. Set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, and `OUT` before running [the build script](../tools/build_zte_power_supply_abi.sh). `OUT` must be a new directory. The script filters the stock module's own exports from the supplied symbol versions. The recorded build used Android NDK r28c Clang 19 and the locally prepared kernel. The base kernel `Module.symvers` was missing, so modpost used the provided diagnostic versions. BTF was not generated. This is not a production build.

~~~sh
tools/test_zte_power_supply_abi.sh
python3 tools/audit_zte_power_supply_abi.py --stock "$STOCK" --candidate "$OUT/module/zte_power_supply.ko" --modules "$COLLECTED_MODULES"
~~~

The audit requires pyelftools and kmod. The collected module directory must contain the matching image's `.ko` files. The [draft source](../variants/abi/zte_power_supply/) is separate from the baseline.

### Remaining work

Recover the exact exported type declarations and dependent layouts from matching vendor headers or equivalent evidence, then regenerate and compare CRCs. Do not force the original CRCs onto an unverified implementation. Review callback contracts, charging state, notifications, resource lifetimes and error paths before planning an isolated runtime test. A device replacement needs a separate recovery plan and specific authorization.

## Português

**Estado · o driver original continua ativo. A variante isolada ainda não está pronta para instalação.**

O NX809J informou que `zte_power_supply` está carregado e tem dois dependentes, `qti_battery_charger` e `zte_charger_policy`. O arquivo lido do aparelho correspondeu ao SHA-256 de referência acima. A inspeção do aparelho foi somente de leitura. Nenhum módulo, partição ou ajuste de inicialização foi alterado.

A versão inicial tinha 27 dos 28 símbolos exportados e 4 CRCs iguais aos originais. A variante isolada passou a exportar os 28 símbolos, com 5 CRCs iguais. Os 26 prefixos KCFI de funções e as 66 versões dos símbolos importados coincidiram nas duas versões locais. Os dois dependentes solicitam seis símbolos no total, com CRCs compatíveis com o original e incompatíveis com a variante. A análise percorreu 305 arquivos da imagem coletada. Os valores estão nos relatórios [inicial](../validation/zte-power-supply-abi-baseline.json) e [isolado](../validation/zte-power-supply-abi-draft.json).

A variante ajusta a classe de exportação e o objeto de notificação. O código original verifica o valor 65 e campos nos deslocamentos `0x10` e `0x18`. A interpretação como lista e quantidade de tipos USB é uma hipótese baseada no enum local. Os prefixos KCFI não comprovam a equivalência completa das estruturas ou do comportamento.

Também foi corrigida a alocação da lista de nomes de fontes de energia. Os testes locais cobrem duas fontes, a ausência da lista USB e da quantidade, além dos testes existentes. Foram usados AddressSanitizer e UndefinedBehaviorSanitizer. A detecção de vazamentos foi desativada porque a simulação local não reproduz a liberação de recursos gerenciada pelo kernel.

Para reproduzir, use os comandos e as variáveis da seção em inglês. A compilação utilizou versões de símbolos de diagnóstico e não gerou BTF. Os próximos passos são recuperar as declarações de tipos correspondentes ao fornecedor, comparar os CRCs novamente e validar callbacks, carga e notificações. Qualquer substituição no aparelho exige um plano de recuperação e autorização específica.
