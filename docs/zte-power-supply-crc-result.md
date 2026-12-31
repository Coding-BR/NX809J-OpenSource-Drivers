# zte_power_supply · NX809J · Android 16 · 6.12.23

[Português](#português) · [English](#english) · [Reprodução / Reproduction](#reproduction) · [Fontes / Sources](zte-power-supply-research-sources.md)

## Português

**O candidato Coding-BR reproduziu os 28 CRCs exportados e foi carregado no NX809J.** Consulte o [resultado físico](zte-power-supply-device-trial.md). A [coleta de 27 de dezembro de 2026, 01:22 UTC](../validation/zte-power-supply-device-recheck.json) foi feita em modo de leitura. Os Build IDs dos três módulos carregados coincidiram com os arquivos lidos. Os valores vieram dos arquivos ELF em `vendor_dlkm`. O kernel expôs os 28 nomes de símbolos, sem leitura dos valores diretamente da memória.

### Como os CRCs foram recuperados

O compilador registrou os tipos em DWARF. Comparamos as descrições de tipos e as expansões de cada função pelo [gendwarfksyms do Linux](https://docs.kernel.org/kbuild/gendwarfksyms.html) em modo estável. O [experimento](../tools/trace_zte_power_supply_types.py) gera cópias locais com uma mudança por vez e compara o resultado com os CRCs do aparelho.

| Compilação | Exportações coincidentes | Importações exigidas pelos dois consumidores |
|---|---:|---:|
| Controle com a declaração anterior e `psy_array` | 8/28 | 0/6 |
| Controle com apenas `linux/property.h` acrescentado | 8/28 | 0/6 |
| Controle com `linux/thermal.h` e `psy_array` | 27/28 | 6/6 |
| Candidato com `linux/thermal.h` e `psy` | **28/28** | **6/6** |

O cabeçalho térmico tornou a definição de `thermal_cooling_device` visível e acrescentou `thermal_cooling_device_ops` à saída de tipos. Isso mudou 20 expansões e resolveu 19 divergências. A última estava em `zte_power_supply_get_by_phandle_array`. O terceiro parâmetro chama-se `psy` nos [fontes do NX769J](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_core.c#L465-L489) e no [cabeçalho do U30 Air](../references/zte-u30-air/include/linux/zte_power_supply.h). Nesse build, o nome faz parte da expansão. A troca mudou apenas esse símbolo, de `0x8f6c46bf` para `0x172aaed1`.

O [relatório de tipos](../validation/zte-power-supply-type-trace.json) registra os quatro resultados. Geramos os CRCs diretamente do objeto compilado. O Kbuild recebeu um arquivo de versões de diagnóstico **sem as exportações do próprio driver**. Conferimos as versões geradas com as do módulo final pelo kmod. Nenhum CRC foi imposto à saída.

### O que os consumidores exigem

| Consumidor no aparelho | Símbolo | CRC exigido e gerado |
|---|---|---|
| qti_battery_charger | `zte_devm_power_supply_register` | `0x15bfcb32` |
| qti_battery_charger | `zte_power_supply_get_drvdata` | `0x327e52fb` |
| zte_charger_policy | `zte_power_supply_get_by_name` | `0x2442e63e` |
| zte_charger_policy | `zte_power_supply_get_property` | `0x99e4d443` |
| zte_charger_policy | `zte_power_supply_put` | `0x37f3a7b5` |
| zte_charger_policy | `zte_power_supply_set_property` | `0xa1d8d1c7` |

A [auditoria de 305 arquivos](../validation/zte-power-supply-abi-complete.json) também encontrou 26/26 prefixos KCFI de funções e 66/66 versões comuns de importação iguais. A versão de `zte_charger_policy` na coleta é a da Coding-BR. A correção de referências adicionou `get_device` com CRC `0x2d56d2a6`, também observado em oito módulos coletados. As 66 importações comuns dependem do arquivo de diagnóstico usado no build, portanto sua coincidência tem valor limitado como verificação independente.

### Evidência adicional

- **Referência da ZTE.** Conferimos os hashes do cabeçalho, núcleo e sysfs no [pacote oficial do NX769J](../references/zte-nx769j/official.json). Uma segunda compilação desses arquivos com ajustes de API para 6.12 produziu os mesmos 559 registros de tipos e as mesmas 28 expansões que a reconstrução. A [comparação das funções](../validation/zte-power-supply-nx769j.json) encontrou bytes idênticos aos do NX809J em 39 de 47 funções da referência e 25 de 47 do candidato antes das relocações. As demais funções precisam de análise de comportamento. Essa contagem não mede porcentagem de reconstrução.
- **Layout do kernel.** O [comparador de BTF](../tools/compare_zte_power_supply_btf.py) verificou 299 tipos compartilhados, sem diferenças nos nomes e posições dos campos, tamanhos e valores de enumeração avaliados. Cinco tipos privados ficaram sem contraparte em `vmlinux`, incluindo o descritor e a estrutura ZTE. O [relatório de BTF](../validation/zte-power-supply-btf.json) lista os tipos e os limites. A comparação não percorre os tipos dos ponteiros.
- **Atributos.** Os [19 nomes e índices](../validation/zte-power-supply-attribute-comparison.json) coincidiram novamente. O descritor de 96 bytes de `qti_battery_charger` usa os pares de índices 3/4 e 17/18. A consulta das permissões no aparelho usou apenas `stat`. Os modos observados coincidiram com os da simulação.
- **Implementação.** A [variante testada](../variants/u30-reference/zte_power_supply/) consulta o callback de permissão do descritor durante `device_add`, antes da primeira referência. Também desfaz o registro se a preparação de wakeup falhar, rejeita índices inválidos em eventos e cancela o trabalho adiado antes de aguardar a última notificação. Esses cuidados de remoção e erro são escolhas da reconstrução.
- **Testes.** Os [testes locais](../variants/abi/zte_power_supply/tests/usb_descriptor_test.c) passaram com ASan e UBSan, incluindo os 19 atributos, valores negativos, nomes de eventos, falhas e remoção. A detecção de vazamentos ficou desabilitada porque os simuladores de host não modelam toda a liberação de recursos do kernel.

| Atributo relativo a `/sys/class/zte_power_supply/` | NX809J original | QEMU |
|---|---:|---:|
| `zte_battery/charging_enabled` | 0644 | 0644 |
| `zte_battery/battery_charging_enabled` | 0644 | 0644 |
| `zte_usb/usb_suspend` | 0644 | 0644 |
| `zte_usb/usb_present` | 0444 | 0444 |

O [teste ARM64 em QEMU](../tests/kernel/zte_power_supply/) passou em 10 ciclos no kernel mínimo e 10 com CFI e MODVERSIONS. Verificou registro, permissões, leitura, escrita, rejeição de valores, notificações, busca, remoção imediata e descarga dos módulos. A simulação usa bateria e USB em memória. O callback USB simulado rejeita a escrita em `usb_suspend` mesmo com modo 0644. Nenhuma escrita em atributos do aparelho foi realizada. O [relatório do QEMU](../validation/zte-power-supply-qemu.json) identifica os artefatos. O módulo foi recompilado para cada kernel virtual, com verificações de layout exclusivas do NX809J desativadas apenas no convidado. O convidado com versões usa genksyms.

### Preparação e limites do teste físico

O candidato tem autor Coding-BR e versão `coding-br-power-supply-1` nos metadados. Recebeu assinatura CMS local com o certificado Coding-BR do projeto. Consulte o [ensaio realizado](zte-power-supply-device-trial.md). O original tem `vermagic` iniciado por `6.12.23-maybe-dirty-4k`, enquanto o candidato usa o release observado no aparelho. A árvore preparada registra Clang 18 e o módulo foi compilado com Clang 19 do Android. O build não tinha o `Module.symvers` completo do kernel nem o `vmlinux` necessário para incorporar BTF. O BTF separado usado na análise foi gerado com pahole.

O boot e a identidade do candidato foram validados após a troca autorizada. A bateria estava cheia, com corrente informada de zero. Transições reais de carga, suspensão, retomada, temperatura sob carga e funcionamento prolongado continuam sem validação. Consulte o [resultado pós-boot](../validation/zte-power-supply-device-result.json).

## English

The [candidate](../variants/u30-reference/zte_power_supply/) matches all 28 export CRCs and all six versions requested by the two consumers. The Coding-BR provider is live after the [physical trial](zte-power-supply-device-trial.md#english). The thermal header restored 19 matches. Restoring the public parameter name `psy` in the phandle array function resolved the last mismatch. No export CRC was overridden. The separate NX769J reference build produced the same 559 type records and 28 expansions. The kernel BTF check matched 299 shared layouts and could not compare five private types.

The host tests and both ARM64 QEMU runs passed. Ten cycles per guest exercised simulated USB and battery callbacks, sysfs permissions, events and removal. The guest binaries differ from the diagnostic Android build. Imported symbol versions depend on the diagnostic inputs. The candidate has a locally verified CMS signature, its vermagic differs from stock and 22 of 47 function bodies differ in the raw byte comparison. The authorized boot and module identity checks passed. Charging transitions, suspend/resume, thermal behavior under load and long-term operation remain unverified.

## Reproduction

Run `python3 tests/test_zte_power_supply_evidence.py` for an offline consistency check of the published source hashes, device IDs, CRCs and guest reports.

Use the [prepared kernel and build inputs](zte-power-supply-abi.md) with Android NDK r28c LLVM on PATH. Set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `COLLECTED_MODULES`, `DEVICE_BTF` and `OUT`. Use a fresh output directory. Python needs pyelftools for the ELF comparisons. The BTF comparison uses pahole and bpftool. `NX769J_MSM` can point to the [preserved NX769J source directory](../references/zte-nx769j/source/) or the extracted `kernel_platform/msm-kernel` directory from the [ZTE distribution](zte-power-supply-research-sources.md#nubia-nx769j).

~~~sh
tools/test_zte_power_supply_abi.sh
SOURCE_VARIANT=u30 tools/test_zte_power_supply_abi.sh
SOURCE_VARIANT=u30 STABLE=1 tools/build_zte_power_supply_abi.sh
KO="$OUT/module/zte_power_supply.ko"
python3 tools/trace_zte_power_supply_types.py --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" --candidate "$KO" --out "$OUT/trace"
python3 tools/audit_zte_power_supply_abi.py --candidate "$KO" --stock "$STOCK" --modules "$COLLECTED_MODULES"
python3 tools/compare_zte_power_supply_attrs.py --stock "$STOCK" --candidate "$KO"
python3 tools/compare_zte_power_supply_btf.py --object "$OUT/module/zte_power_supply.o" --device-btf "$DEVICE_BTF"
python3 tools/compare_zte_nx769j_reference.py --msm-kernel "$NX769J_MSM" --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" --stock "$STOCK" --candidate "$KO" --out "$OUT/nx769j"
~~~

The trace stores full expansions in `expanded.txt` and declarations in `types.symtypes` in each case directory. Use the [read-only collection tool](zte-power-supply-device-crcs.md) with `--candidate "$KO"` to compare a fresh set of device files. Keep original modules and BTF local.

For the isolated guest, set `GUEST` to a new path without spaces. Repeat with a different path and `HARDENED=0` for the minimal kernel. The [QEMU setup](zte-misc-qemu.md) describes the required compiler and guest tools.

~~~sh
OUT="$GUEST" HARDENED=1 tools/build_zte_qemu_kernel.sh
KERNEL_OUT="$GUEST/kernel-build" OUT="$GUEST/run" tools/run_zte_power_supply_qemu.sh
~~~

### Gerador histórico do QEMU

A evidência QEMU preserva o hash do gerador usado na execução original. A [cópia histórica](../references/zte-qemu-historical/README.md) mantém essa versão. O gerador atual inclui a suíte ZLOG. Um teste local compara os arquivos gerados para as suítes históricas com entradas sintéticas e confirma saídas idênticas. O teste de compatibilidade não executa o kernel convidado.
