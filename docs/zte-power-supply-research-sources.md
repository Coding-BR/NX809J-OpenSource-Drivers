# Fontes da pesquisa de zte_power_supply

[English summary](#english-summary) · [Resultados da busca completa](#inventário-da-busca-no-github)

Este registro reúne as fontes utilizadas para investigar o módulo do NX809J, os materiais consultados como referência e as buscas sem resultado. A árvore do U30 Air é uma referência de outro aparelho. Não foi recuperado o código-fonte exato do NX809J.

## English summary

The pinned U30 Air GPL source is a reference, not the NX809J source. The stock NX809J ELF and device observations are the primary evidence for this target. The search inventory lists all 99 default-branch header checks, including negative results. The [current candidate](zte-power-supply-crc-result.md#english) matches all 28 CRCs and passed isolated ARM64 tests. The stock binary was collected before the [successful candidate boot](zte-power-supply-device-trial.md#english). See the linked reports and reproducibility instructions below.

## Origem dos arquivos usados nesta etapa

Esta seção identifica a procedência dos arquivos de entrada e dos resultados locais. O código exato do NX809J não foi recuperado. A variante testada combina a referência U30 Air, a análise do binário do NX809J e comparações com o NX769J. Os arquivos do NX769J pertencem a outro aparelho e foram usados em uma compilação separada de referência.

### Fontes do fabricante e espelhos

O pacote oficial [NX769J Android 14 / kernel 6.1.25](https://download.ztedevices.com/device/global/support/opensource/2/20240408_02/NX769J-Android14-kernel%286.1.25%29.tar.gz) foi lido em fluxo. O [manifesto local da coleta do pacote oficial](../references/zte-nx769j/official.json) registra o hash do pacote e de cada entrada. A tabela usa caminhos relativos a `kernel_platform/msm-kernel/`. Os links apontam para o espelho BotchedRPR na revisão fixa; a coluna de hash vem do pacote oficial.

| Arquivo no pacote oficial | SHA-256 oficial | Igual ao espelho |
|---|---|---|
| [include/vendor/comdef/zlog_common_base.h](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/include/vendor/comdef/zlog_common_base.h) | `f31f8293d9a23b587c5177c1bd8b004ed2655c6f442f7fa8a1f405747f072755` | Não |
| [include/vendor/common/zte_misc.h](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/include/vendor/common/zte_misc.h) | `e1da2dd1c72a02a2945cc5a242a831c7319f4ceb976d4476c509d21fc0a048ef` | Sim |
| [include/vendor/common/zte_power_supply.h](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/include/vendor/common/zte_power_supply.h) | `1d783ade884005b8b86bf28856abfa397cce6013072dcbec6235ff23755e2aeb` | Sim |
| [drivers/vendor/common/power/charger_policy/charger_policy_service.c](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/charger_policy/charger_policy_service.c) | `9d5c5f8f6929da8a8908cb5d3022e72bfae210ff244b54667ed3f7f50fc98304` | Sim |
| [drivers/vendor/common/power/misc/zte_misc.c](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/misc/zte_misc.c) | `afd9496c0935ef5e27a420c4e91360d77915747f33b2497b25322b3dfab7f69b` | Sim |
| [drivers/vendor/common/power/zte_supply/zte_power_supply_hwmon.c](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_hwmon.c) | `d9fa70ff846325df1933f6ba143a994838ce86c91dc664f5b50996050daad62a` | Sim |
| [drivers/vendor/common/power/zte_supply/zte_power_supply_core.c](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_core.c) | `5668e87a453a963952b1134998bab074da0359f4c7dee9d511984a0d9efbca4d` | Sim |
| [drivers/vendor/common/power/zte_supply/Kconfig](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/Kconfig) | `d34b867e86c6549cfa1d0bb4fe8e1b503ef22ed4b8f757aa139be9fb9edf82e2` | Sim |
| [drivers/vendor/common/power/zte_supply/zte_power_supply_leds.c](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_leds.c) | `62f445e7038275adf85392161ff1a133fb8cd7cddfa99fc4abecd3e76a79860c` | Sim |
| [drivers/vendor/common/power/zte_supply/zte_power_supply_sysfs.c](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_sysfs.c) | `bf59e582882ab876920d6309aea7b842b6765fd93ba538b8bc1dd28fb8a0d2e1` | Sim |
| [drivers/vendor/common/power/zte_supply/Makefile](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/Makefile) | `f71c9b98379a16651c1105b12cf41a7b28d241fdd8fb319b1988bc4952968d64` | Sim |

O [inventário dos espelhos](../references/zte-nx769j/mirrors.json) inclui URLs raw fixadas, revisão, Git blob, tamanho e SHA-256. Atenção ao `zlog_common_base.h`, que difere no espelho acima. A comparação de compilação usa somente núcleo e sysfs, com o cabeçalho do subsistema.

### Arquivos preservados e código da reconstrução

Os três arquivos do U30 Air foram obtidos do [repositório Enceka na revisão fixa](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/tree/b50db5b6224c11db42a246e8fcdaad1e1d59f478). As cópias e hashes estão em [references/zte-u30-air](../references/zte-u30-air/) e no [manifesto](../references/zte-u30-air/source.json). As licenças originais foram preservadas.

| Arquivo local | Origem e uso | SHA-256 atual |
|---|---|---|
| [`references/zte-u30-air/include/linux/zte_power_supply.h`](../references/zte-u30-air/include/linux/zte_power_supply.h) | Cópia da referência U30 Air | `1e20a64d2a986f411aaec8cd53971f293e15b171ec6652893955ef57a2e82534` |
| [`references/zte-u30-air/drivers/power/zte_supply/zte_power_supply_core.c`](../references/zte-u30-air/drivers/power/zte_supply/zte_power_supply_core.c) | Cópia da referência U30 Air | `4873f8c08cb94b5f9ff78734a00b55bae841951b571b3433df9c74a94259fa20` |
| [`references/zte-u30-air/drivers/power/zte_supply/zte_power_supply_sysfs.c`](../references/zte-u30-air/drivers/power/zte_supply/zte_power_supply_sysfs.c) | Cópia da referência U30 Air | `8ef1f8fb3fda1febaca00ba86fab6ee71e012ae2ceaa8e70cd0af6ac0f66b54a` |
| [`variants/u30-reference/zte_power_supply/zte_power_supply.c`](../variants/u30-reference/zte_power_supply/zte_power_supply.c) | Implementação adaptada localmente com base nas referências e na análise do binário | `4c33cc4333a7f6e9398727a594aa219204b3dcbe1d2278e016241803e0f9f4d4` |
| [`variants/u30-reference/zte_power_supply/zte_power_supply_types.h`](../variants/u30-reference/zte_power_supply/zte_power_supply_types.h) | Declarações adaptadas para a ABI observada e o build 6.12 | `53766049fa7738fc5651c35dca5f0548bffc7f670c171ab8f0cea894d0d02c8d` |
| [`variants/u30-reference/zte_power_supply/Makefile`](../variants/u30-reference/zte_power_supply/Makefile) | Arquivo local de compilação | `fc8428c3214ace00a35ac39e0daa31e1a5072916edf98e9641c1e22bea4b92f4` |

### Evidências e arquivos gerados

- O `zte_power_supply.ko` original foi lido do aparelho por ADB com root e mantido localmente em `.build/zte-power-supply-live-20261226/`. Seu SHA-256 é `2ae6f7615c9a4fea48a84fb2595d2f52dd049c11749b7cd2a3d9037dfcd813e8`. O arquivo bruto não está neste repositório.
- Os CRCs e identificadores do original e dos consumidores estão na [coleta inicial](../validation/zte-power-supply-device-crcs.json) e na [verificação posterior](../validation/zte-power-supply-device-recheck.json). O [procedimento de coleta](zte-power-supply-device-crcs.md) explica a origem dos dados.
- O BTF bruto veio de `/sys/kernel/btf/vmlinux` no aparelho e ficou em `.build/zte-power-supply-upstream/device-vmlinux.btf`. A [comparação BTF](../validation/zte-power-supply-btf.json) é publicada, sem o arquivo bruto.
- A árvore de kernel usada na compilação diagnóstica foi preparada separadamente em `/tmp/nx809j-full-build.4aQEXq/kernel`, a partir do projeto local do NX809J. Os arquivos de saída ficaram em `/tmp/nx809j-full-build.4aQEXq/build`. Esses caminhos são específicos da máquina e podem deixar de existir após limpeza de temporários.
- Os [CRCs da compilação](../validation/zte-power-supply-abi-complete.json), a [comparação com NX769J](../validation/zte-power-supply-nx769j.json), o [rastreamento DWARF](../validation/zte-power-supply-type-trace.json) e os [testes QEMU](../validation/zte-power-supply-qemu.json) são resultados gerados localmente. A instalação posterior está registrada no [ensaio físico](zte-power-supply-device-trial.md).

### English file provenance

The U30 Air files are preserved upstream references. The NX769J official archive and pinned mirrors were used for a separate reference build. The NX809J stock module and device observations are target evidence. The candidate files are locally adapted code. The JSON reports are generated results. The tables above link each file and record its SHA-256. The exact NX809J source has not been recovered.

## Nubia NX769J

**[Arquivos NX769J preservados](../references/zte-nx769j/source/) · [Manifesto dos arquivos](../references/zte-nx769j/source.json)**

**[Resultado atual do NX809J](zte-power-supply-crc-result.md)** · [Código testado](../variants/u30-reference/zte_power_supply/) · [Experimento com o código do fabricante](../tools/compare_zte_nx769j_reference.py)

A busca inicial cobria `include/linux`. A fonte relevante para os Nubia mais recentes estava em **`kernel_platform/msm-kernel/include/vendor/common/zte_power_supply.h`** e **`drivers/vendor/common/power/zte_supply/`**. Ampliar os caminhos de pesquisa foi essencial.

- [Distribuição oficial ZTE para o NX769J, Android 14, kernel 6.1.25](https://download.ztedevices.com/device/global/support/opensource/2/20240408_02/NX769J-Android14-kernel%286.1.25%29.tar.gz) · 1.362.908.114 bytes. O [manifesto da leitura do pacote](../references/zte-nx769j/official.json) preserva o SHA-256 do arquivo e de 11 entradas. A referência é de outro modelo. O pacote do fabricante foi lido em fluxo e não é distribuído neste projeto.
- [Espelho NX769J de BotchedRPR](https://github.com/BotchedRPR/NX769J-Kernel/tree/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel) · [cabeçalho](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/include/vendor/common/zte_power_supply.h) · [núcleo](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_core.c) · [sysfs](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/zte_power_supply_sysfs.c) · [Makefile](https://github.com/BotchedRPR/NX769J-Kernel/blob/796bfdd9254f2b273235bbdac9f4c1f46caee00a/msm-kernel/drivers/vendor/common/power/zte_supply/Makefile). A compilação de referência usa somente núcleo e sysfs. Esses arquivos e o cabeçalho conferem com a distribuição oficial.
- [Nubia SM8550](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/tree/8de9d7cd9c27d419b33569e2d0480a40911afb68) e [Nubia SM8650 devs](https://github.com/nubia-sm8650-devs/android_kernel_nubia_sm8650/tree/4fa0c86423725e1ae3c862f811ddd78679a5553c). O primeiro coincide com o espelho NX769J nos 11 arquivos pesquisados. O segundo tem o mesmo cabeçalho, com diferenças nas verificações de `USB_TYPE` e `TYPE` do núcleo e sysfs. O [inventário de 32 arquivos](../references/zte-nx769j/mirrors.json) inclui URLs fixas, revisão, Git blob, tamanho e SHA-256, inclusive `zte_misc`, política de carga, Kconfig, LEDs e hwmon.
- [vengestone-dragoon](https://github.com/vengestone-dragoon/NX769J-Android14-kernel-6.1.25-/tree/f2200890e83d266eb63f0fbcb9cd2ffa9dbeeb95/kernel_platform/msm-kernel), [szescxz](https://github.com/szescxz/android_kernel_nubia_nx769j/tree/90a9c609ce3d7eeeb38d21893555bef0e3598b64) e [Shad0wyDr3amz](https://github.com/Shad0wyDr3amz/Nubia-RedMagic-9S-Pro/tree/eab42dc2c2a42b41b83b043f6bac7758437b2c6b) também têm os três arquivos principais idênticos. O [README do último](https://github.com/Shad0wyDr3amz/Nubia-RedMagic-9S-Pro/blob/eab42dc2c2a42b41b83b043f6bac7758437b2c6b/README.md) indicou o pacote oficial. O [zlog_common_base.h de vengestone-dragoon](https://github.com/vengestone-dragoon/NX769J-Android14-kernel-6.1.25-/blob/f2200890e83d266eb63f0fbcb9cd2ffa9dbeeb95/kernel_platform/msm-kernel/include/vendor/comdef/zlog_common_base.h) confere com a ZTE. A versão desse arquivo no espelho BotchedRPR difere. Ele não participa da compilação de energia.
- As árvores [devnotcc NX789J](https://github.com/devnotcc/android_kernel_nubia_nx789j/tree/3b6c0b10f37cfa46d4460c8ccf5a6c0c3628d762) em `include` e `drivers` e [austineyoung2000 NX809J](https://github.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/tree/bd08b97c8af09a18f010647aa8261d19aeb5de8e) em `vendor` e `nx809j` não retornaram os arquivos procurados. Esta segunda busca complementa a tabela de 99 caminhos do levantamento inicial.

O [relatório da referência](../validation/zte-power-supply-nx769j.json) detalha a comparação após os ajustes para 6.12. A saída de [tipos DWARF](../validation/zte-power-supply-type-trace.json), o [BTF do kernel comparado](../validation/zte-power-supply-btf.json), a [coleta atual](../validation/zte-power-supply-device-recheck.json) e os [testes virtuais](../validation/zte-power-supply-qemu.json) são evidências separadas. As ferramentas novas incluem pahole 1.25, bpftool 7.7.0 e QEMU ARM64 8.2.2.

## ZTE U30 Air

A revisão fixada é [U30 Air, commit b50db5b](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/tree/b50db5b6224c11db42a246e8fcdaad1e1d59f478), kernel 5.4.254. Os três arquivos usados estão preservados em [references/zte-u30-air](../references/zte-u30-air/) com os avisos de licença e os [hashes](../references/zte-u30-air/source.json).

| Arquivo | Uso | SHA-256 |
|---|---|---|
| [zte_power_supply.h](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/include/linux/zte_power_supply.h) | Tipos e declarações | `1e20a64d2a986f411aaec8cd53971f293e15b171ec6652893955ef57a2e82534` |
| [core.c](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_core.c) | Registro, busca e ciclo de vida | `4873f8c08cb94b5f9ff78734a00b55bae841951b571b3433df9c74a94259fa20` |
| [sysfs.c](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_sysfs.c) | Atributos e propriedades | `8ef1f8fb3fda1febaca00ba86fab6ee71e012ae2ceaa8e70cd0af6ac0f66b54a` |
| [hwmon.c](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_hwmon.c) | Arquivo auxiliar consultado, não integrado | `882975136d9127b9ade8ebff44cf1d92313652a25a556bd5c3303f5e4104329f` |
| [leds.c](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_leds.c) | Arquivo auxiliar consultado, não integrado | `d03214ae7f736ef40a2590fe29fea1da58230c4544bac6c647a28ec9a8aaa320` |

## Outros repositórios examinados

| Fonte | Resultado e limite |
|---|---|
| [Coding-BR/android_kernel_nubia_sm8850_qwjujube](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube) | Árvore com arquivos decompilados em `decompiled/boot_modules/zte_power_supply/`. Material derivado, sem o cabeçalho original no caminho verificado. A listagem recursiva foi truncada. |
| [ztemt/NX729J](https://github.com/ztemt/NX729J) | Nenhum caminho correspondente na árvore consultada. |
| [Lutitious/android_kernel_nubia_NX729J](https://github.com/Lutitious/android_kernel_nubia_NX729J) | Nenhum caminho encontrado na parte retornada. Árvore truncada. |
| [nubia-development/android_kernel_nubia_sm8250](https://github.com/nubia-development/android_kernel_nubia_sm8250) | Nenhum caminho correspondente na árvore consultada. |
| [astroskyoffical/nx809j-mainline-linux-porting](https://github.com/astroskyoffical/nx809j-mainline-linux-porting) | Projeto relacionado ao aparelho, sem caminho correspondente na árvore consultada. |
| [ztemt/NX809J](https://github.com/ztemt/NX809J) | Consulta retornou HTTP 404. |
| [ztemt/NX729J, issue 5](https://github.com/ztemt/NX729J/issues/5) | Referência contextual de publicação de fontes, sem código adotado. |
| [AgentFan0315/f50-openwrt, findings](https://github.com/AgentFan0315/f50-openwrt/blob/main/docs/FINDINGS.md) | Contexto do F50, sem código adotado. |
| [Red Magic Wiki](https://mkonic.github.io/redmagic-wiki/) | Referência contextual do aparelho, sem código adotado. |

Os repositórios abaixo continham o mesmo SHA-256 do cabeçalho do U30 Air no caminho consultado. A igualdade de um arquivo não comprova que os repositórios inteiros sejam iguais nem constitui confirmação independente para o NX809J.

- [Enceka/android_kernel_zte_ums9620_mifi_f50](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_f50)
- [Enceka/android_kernel_zte_ums9620_mifi_u30air](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air)
- [Ssrml/android_kernel_zte_ums9620_p720_w205ds](https://github.com/Ssrml/android_kernel_zte_ums9620_p720_w205ds)
- [WiteTanuki/W200DS-SukiSU-Kernel](https://github.com/WiteTanuki/W200DS-SukiSU-Kernel)
- [dikeckaan/zte-ums9620-kernel-5.4.254](https://github.com/dikeckaan/zte-ums9620-kernel-5.4.254)
- [liuwang97/android_kernel_zte_ums9620_mifi_f50](https://github.com/liuwang97/android_kernel_zte_ums9620_mifi_f50)
- [weikaizhi4/android_kernel_ums9620](https://github.com/weikaizhi4/android_kernel_ums9620)

## Evidências locais do NX809J

- [Coleta de CRCs e identidade dos módulos](../validation/zte-power-supply-device-crcs.json) e [método](zte-power-supply-device-crcs.md). Os arquivos ELF foram obtidos por leitura do aparelho. Os identificadores de build coincidiram com os dos módulos carregados. Os valores de CRC vieram dos arquivos, pois `/proc/kcore` não estava disponível.
- `zte_power_supply.ko` original, SHA-256 `2ae6f7615c9a4fea48a84fb2595d2f52dd049c11749b7cd2a3d9037dfcd813e8`, mantido localmente em `.build/zte-power-supply-live-20261226/`. O módulo original estava ativo.
- `qti_battery_charger` e `zte_charger_policy` foram usados como evidência dos consumidores. A coleta identifica o segundo como módulo Coding-BR reconstruído. Seus hashes e IDs estão no relatório.
- Configuração do kernel lida por ADB com root, incluindo `CONFIG_GENDWARFKSYMS`, `CONFIG_THERMAL`, `CONFIG_LEDS_TRIGGERS` e `CONFIG_ANDROID_KABI_RESERVE`. A leitura de `/sys/kernel/btf/vmlinux` foi salva localmente em `.build/zte-power-supply-upstream/device-vmlinux.btf`, SHA-256 `614c8e117a59442d807571e632d5075cd59175417afba408d988e3cce9e681d4`. A busca textual não encontrou nomes de tipos ZTE correspondentes. Não havia BTF do módulo para confirmar o layout.
- A análise estática utilizou REA e desassemblagem ARM64 com LLVM. Evidências REA das funções `zte_power_supply_get_by_name` (`ev_ab447589c40a77c0ec47be5ba0da485ee2ac183d9bb9d7c0c507c4fbd9ddc9e7`), `zte_power_supply_get_by_phandle_array` (`ev_84623b84198a684b6414f1e78fc71810a5a9d2650336a740e6c9b2811ba2d3da`), `zte_power_supply_put` (`ev_2fd590aeb6287448db09e2df56ca9413f5369d7abb728cfdec52d576ffb68c09`) e `zte_power_supply_get_drvdata` (`ev_60b1356244fe2e0526ebfaacf925bfe3e58c918dee297490804adcd0a3f7721f`). Os IDs dependem da sessão REA. A interpretação foi conferida pela desassemblagem.
- O código local original está em `NX809J_Android16_kernel(6.12.23)`, com diretórios `kernel`, `kernel_platform`, `vendor` e `external`. Os originais foram preservados. A compilação diagnóstica usou uma árvore preparada separadamente. Os arquivos proprietários coletados e o BTF bruto não são publicados aqui.

## Documentação oficial do Linux e Android

| Documentação | Aplicação no NX809J |
|---|---|
| [Linux — DWARF module versioning](https://docs.kernel.org/kbuild/gendwarfksyms.html) | Referência principal para CRCs, `--dump-versions`, `--symtypes`, `--stable` e regras kABI. |
| [Linux — Building External Modules](https://docs.kernel.org/kbuild/modules.html) | Kbuild, `Module.symvers` e requisitos para versionamento de módulos externos. |
| [Linux — Kernel module signing](https://docs.kernel.org/admin-guide/module-signing.html) | Assinatura criptográfica de módulos e verificação de chaves. A assinatura é uma verificação separada dos CRCs. |
| [Linux — BPF Type Format](https://docs.kernel.org/bpf/btf.html) | Formato BTF para tipos e funções. A coleta disponível do kernel não trouxe os tipos ZTE necessários. |
| [Linux — Building with Clang/LLVM](https://docs.kernel.org/kbuild/llvm.html) | Compilação ARM64 com LLVM e ferramentas utilizadas no build. |
| [Android — Kernel ABI monitoring](https://source.android.com/docs/core/architecture/kernel/abi-monitor) | Monitoramento KMI no Android, listas de símbolos e comparação de ABI. |
| [Android — lista de símbolos GKI android16-6.12](https://android.googlesource.com/kernel/common/+/refs/heads/android16-6.12/gki/aarch64/symbols) | Referência da KMI pública do Android. Não contém necessariamente as interfaces privadas ZTE. |

As páginas upstream podem descrever recursos posteriores ao kernel do aparelho. Para reproduzir o NX809J, confira também a implementação local e a configuração coletada. A documentação explica o método de cálculo, mas não fornece os tipos privados nem os CRCs originais da ZTE.

## Código e ferramentas do kernel

Os arquivos abaixo vieram da árvore local preparada para o build. Os hashes identificam o conteúdo consultado.

| Caminho relativo ao kernel | SHA-256 |
|---|---|
| `include/linux/thermal.h` | `bc279acbe91ec737b235038c28ac28e0d1f58137663c8468ab577d97385804d5` |
| `drivers/power/supply/power_supply_core.c` | `e02c8813380a478a00665788c28c0f0ca09f349e57213d61efe765b14101afb2` |
| `include/linux/power_supply.h` | `8a7beef4a1c7b026d47766d8d580071eb5cef9ac56fe5f3d25d48bf8ba1d935c` |
| `scripts/gendwarfksyms/gendwarfksyms.c` | `6000abdae02b3e610a683531efc802a71ee39374d0e5a3af3541bebbc04a9a04` |
| `scripts/gendwarfksyms/dwarf.c` | `95f83ff9b2bcc0845f00705c472f4ab1ceb454e1e9b3d8c2b6d35002af42139b` |
| `scripts/gendwarfksyms/kabi.c` | `a3cbfbac5da1fd35ba54b8fe75db295adb71af249e60ae46ec36b294d2a99cd0` |
| `scripts/gendwarfksyms/types.c` | `275c6da17054e5b78998ebf3b6cad7ebdfc366df02f54259352009dd6a91bad9` |
| `Documentation/kbuild/gendwarfksyms.rst` | `687831f8d9062237c870e335b51666dd088580b2ef4b16e1063e887a47b9d809` |

A [documentação upstream de gendwarfksyms](https://docs.kernel.org/kbuild/gendwarfksyms.html) serve como referência complementar. Para resultados do NX809J vale a implementação local.

Foram usados ADB com root para leitura, REA, LLVM objdump e Clang 19.0.1 do NDK r28c, Kbuild, gendwarfksyms com kABI estável, kmod 31, readelf e pyelftools 0.33. O build diagnóstico usou versões de símbolos preparadas e não gerou BTF. O `Module.symvers` base completo não estava disponível.

## Resultados e reprodução

- [Referência U30 e limitações](zte-power-supply-u30-reference.md)
- [Auditoria ABI](zte-power-supply-abi.md) e [relatório da variante U30](../validation/zte-power-supply-abi-u30.json)
- [Investigação kABI](zte-power-supply-kabi.md) e [comparação de versões](../validation/zte-power-supply-symversion-comparison.json)
- [Comparação dos 19 atributos](../validation/zte-power-supply-attribute-comparison.json)
- [Variante experimental](../variants/u30-reference/zte_power_supply/) e [testes](../variants/abi/zte_power_supply/tests/)
- [Build](../tools/build_zte_power_supply_abi.sh), [testes](../tools/test_zte_power_supply_abi.sh), [auditoria](../tools/audit_zte_power_supply_abi.py), [coleta de CRCs](../tools/capture_zte_power_supply_crcs.py), [comparação de atributos](../tools/compare_zte_power_supply_attrs.py), [comparação de versões](../tools/compare_zte_power_supply_symversions.py), [extração de CRCs](../tools/extract_zte_kernel_export_crcs.py).

A comparação de `get_by_name` identificou uma diferença na variante anterior. O binário consulta o nome do descritor por meio dos dados do dispositivo. A variante U30 foi corrigida e recebeu um teste com nome de dispositivo diferente do nome do descritor. Os testes locais passaram. Na etapa inicial, 8 de 28 CRCs coincidiam. A [etapa seguinte](zte-power-supply-crc-result.md) reproduziu os 28, incluindo os seis usados pelos consumidores. Nenhum módulo foi carregado ou instalado nesta etapa.

## Método de busca e limites

As consultas de repositórios foram [android_kernel_nubia](https://github.com/search?q=android_kernel_nubia&type=repositories) e [android_kernel_zte](https://github.com/search?q=android_kernel_zte&type=repositories), ordenadas por atualização. Foram examinados os primeiros 50 resultados de cada consulta, 99 repositórios únicos. Em cada branch padrão foi consultado o caminho exato `include/linux/zte_power_supply.h`. Foram encontrados 7 arquivos e 92 respostas 404. Isso não cobre outras branches, caminhos alternativos ou todos os repositórios do GitHub. Os resultados podem mudar.

- [Inventário JSON com URLs e resultados](../validation/zte-power-supply-source-search.json)
- [Consultas direcionadas por árvore e caminhos](../validation/zte-power-supply-targeted-search.json)
- [Registro dos cabeçalhos idênticos](../validation/zte-power-supply-header-mirrors.json)
- [Script de busca](../tools/search_zte_power_supply_sources.py)
- API [GitHub Search](https://docs.github.com/en/rest/search/search#search-repositories), [árvores Git](https://docs.github.com/en/rest/git/trees#get-a-tree) e conteúdo raw do GitHub. Consultas a grep.app receberam HTTP 429 e não foram usadas como evidência de ausência.

## Inventário da busca no GitHub

Cada link leva ao cabeçalho na branch consultada. “404” significa que aquele caminho não foi encontrado naquela consulta. “Encontrado” indica que o arquivo continha a declaração pesquisada. Os links de branch são móveis. Para a fonte adotada, use a revisão fixada acima.

| Repositório | Branch | Resultado |
|---|---|---|
| [2by2-Project-Devices/android_device_zte_z7750r-kernel](https://raw.githubusercontent.com/2by2-Project-Devices/android_device_zte_z7750r-kernel/lineage-23.2/include/linux/zte_power_supply.h) | `lineage-23.2` | 404 |
| [6Leokk/changxing60-linux](https://raw.githubusercontent.com/6Leokk/changxing60-linux/mainline-5.4/include/linux/zte_power_supply.h) | `mainline-5.4` | 404 |
| [A2L5-UL/android_kernel_zte_P635A31](https://raw.githubusercontent.com/A2L5-UL/android_kernel_zte_P635A31/lineage-15.1/include/linux/zte_power_supply.h) | `lineage-15.1` | 404 |
| [Anat0le7204/android_kernel_nubia_msm8953](https://raw.githubusercontent.com/Anat0le7204/android_kernel_nubia_msm8953/lineage-17.1/include/linux/zte_power_supply.h) | `lineage-17.1` | 404 |
| [AviderMin/android_kernel_zte_sm7250](https://raw.githubusercontent.com/AviderMin/android_kernel_zte_sm7250/master/include/linux/zte_power_supply.h) | `master` | 404 |
| [Bakoubak/android_kernel_zte_lucyzh](https://raw.githubusercontent.com/Bakoubak/android_kernel_zte_lucyzh/4.4/include/linux/zte_power_supply.h) | `4.4` | 404 |
| [Cateners/android-kernel-zte-p671f50](https://raw.githubusercontent.com/Cateners/android-kernel-zte-p671f50/master/include/linux/zte_power_supply.h) | `master` | 404 |
| [Cateners/android-kernel-zte-p671s02](https://raw.githubusercontent.com/Cateners/android-kernel-zte-p671s02/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [CircleCashTeam/android_kernel_zte_sm8350](https://raw.githubusercontent.com/CircleCashTeam/android_kernel_zte_sm8350/P875A02-LA.UM.9.14.r1-19200-LAHAINA.QSSI12.0/include/linux/zte_power_supply.h) | `P875A02-LA.UM.9.14.r1-19200-LAHAINA.QSSI12.0` | 404 |
| [Coding-BR/android_kernel_nubia_sm8850_qwjujube](https://raw.githubusercontent.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [DD3Boh/android_kernel_nubia_sm8250](https://raw.githubusercontent.com/DD3Boh/android_kernel_nubia_sm8250/staging/lineage-20/include/linux/zte_power_supply.h) | `staging/lineage-20` | 404 |
| [DevZillion/android_kernel_zte_lucyzh](https://raw.githubusercontent.com/DevZillion/android_kernel_zte_lucyzh/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [Enceka/android_kernel_zte_ums9620_mifi_f50](https://raw.githubusercontent.com/Enceka/android_kernel_zte_ums9620_mifi_f50/main/include/linux/zte_power_supply.h) | `main` | Encontrado |
| [Enceka/android_kernel_zte_ums9620_mifi_u30air](https://raw.githubusercontent.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/main/include/linux/zte_power_supply.h) | `main` | Encontrado |
| [Fairzonex/android_kernel_zte_fujisan_msm8996pro](https://raw.githubusercontent.com/Fairzonex/android_kernel_zte_fujisan_msm8996pro/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [FreeCollective/android_kernel_zte_p671s02-downstream](https://raw.githubusercontent.com/FreeCollective/android_kernel_zte_p671s02-downstream/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [Hadenix/android_kernel_zte_sc9863a](https://raw.githubusercontent.com/Hadenix/android_kernel_zte_sc9863a/4.4.147/include/linux/zte_power_supply.h) | `4.4.147` | 404 |
| [IronShing/android_kernel_nubia_NX809J](https://raw.githubusercontent.com/IronShing/android_kernel_nubia_NX809J/lineage-23/include/linux/zte_power_supply.h) | `lineage-23` | 404 |
| [JoshAtticus/android_kernel_zte_P635A60](https://raw.githubusercontent.com/JoshAtticus/android_kernel_zte_P635A60/cm-14.1/include/linux/zte_power_supply.h) | `cm-14.1` | 404 |
| [LemonFan-maker/android_kernel_nubia_msm8998](https://raw.githubusercontent.com/LemonFan-maker/android_kernel_nubia_msm8998/master/include/linux/zte_power_supply.h) | `master` | 404 |
| [LineageOS/android_kernel_nubia_msm8998](https://raw.githubusercontent.com/LineageOS/android_kernel_nubia_msm8998/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [LineageOS/android_kernel_nubia_sdm660](https://raw.githubusercontent.com/LineageOS/android_kernel_nubia_sdm660/lineage-21/include/linux/zte_power_supply.h) | `lineage-21` | 404 |
| [LineageOS/android_kernel_nubia_sdm845](https://raw.githubusercontent.com/LineageOS/android_kernel_nubia_sdm845/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [LineageOS/android_kernel_nubia_sm7250](https://raw.githubusercontent.com/LineageOS/android_kernel_nubia_sm7250/lineage-21/include/linux/zte_power_supply.h) | `lineage-21` | 404 |
| [LineageOS/android_kernel_nubia_sm8150](https://raw.githubusercontent.com/LineageOS/android_kernel_nubia_sm8150/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [LineageOS/android_kernel_nubia_sm8250](https://raw.githubusercontent.com/LineageOS/android_kernel_nubia_sm8250/lineage-23.2/include/linux/zte_power_supply.h) | `lineage-23.2` | 404 |
| [LineageOS/android_kernel_zte_sdm845](https://raw.githubusercontent.com/LineageOS/android_kernel_zte_sdm845/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [Ling0925/android_device_nubia-nx769j-kernel](https://raw.githubusercontent.com/Ling0925/android_device_nubia-nx769j-kernel/uvite/include/linux/zte_power_supply.h) | `uvite` | 404 |
| [Maxdog23333/Android_kernel_zte_p809a26](https://raw.githubusercontent.com/Maxdog23333/Android_kernel_zte_p809a26/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [MrBadger183/android_kernel_nubia_sm8650](https://raw.githubusercontent.com/MrBadger183/android_kernel_nubia_sm8650/Nethunter/include/linux/zte_power_supply.h) | `Nethunter` | 404 |
| [MrBadger183/android_kernel_nubia_sm8650-devicetrees](https://raw.githubusercontent.com/MrBadger183/android_kernel_nubia_sm8650-devicetrees/Nethunter/include/linux/zte_power_supply.h) | `Nethunter` | 404 |
| [MrBadger183/android_kernel_nubia_sm8650-modules](https://raw.githubusercontent.com/MrBadger183/android_kernel_nubia_sm8650-modules/Nethunter/include/linux/zte_power_supply.h) | `Nethunter` | 404 |
| [OldSaria66/android_kernel_nubia_NX729J](https://raw.githubusercontent.com/OldSaria66/android_kernel_nubia_NX729J/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [OldSaria66/android_kernel_nubia_sm8550](https://raw.githubusercontent.com/OldSaria66/android_kernel_nubia_sm8550/topaz/include/linux/zte_power_supply.h) | `topaz` | 404 |
| [Only7rb-coder/android_kernel_nubia_NX729J_KernelSU-Next_SUSFS](https://raw.githubusercontent.com/Only7rb-coder/android_kernel_nubia_NX729J_KernelSU-Next_SUSFS/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [Only7rb-coder/android_kernel_nubia_NX769J_KernelSU-Next_SUSFS](https://raw.githubusercontent.com/Only7rb-coder/android_kernel_nubia_NX769J_KernelSU-Next_SUSFS/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [Only7rb-coder/android_kernel_nubia_NX789J_KernelSU-Next_SUSFS](https://raw.githubusercontent.com/Only7rb-coder/android_kernel_nubia_NX789J_KernelSU-Next_SUSFS/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [SR72-Blackbird/android_kernel_zte_draco](https://raw.githubusercontent.com/SR72-Blackbird/android_kernel_zte_draco/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [Smu1zel/android_kernel_zte_Z3153](https://raw.githubusercontent.com/Smu1zel/android_kernel_zte_Z3153/lineage-17.1/include/linux/zte_power_supply.h) | `lineage-17.1` | 404 |
| [Ssrml/android_kernel_zte_ums9620_p720_w205ds](https://raw.githubusercontent.com/Ssrml/android_kernel_zte_ums9620_p720_w205ds/master/include/linux/zte_power_supply.h) | `master` | Encontrado |
| [WangPangZi-cn/android_kernel_nubia_nx523j](https://raw.githubusercontent.com/WangPangZi-cn/android_kernel_nubia_nx523j/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [WiteTanuki/W200DS-SukiSU-Kernel](https://raw.githubusercontent.com/WiteTanuki/W200DS-SukiSU-Kernel/main/include/linux/zte_power_supply.h) | `main` | Encontrado |
| [XTENSEI/android_device_nubia_Z2577-kernel](https://raw.githubusercontent.com/XTENSEI/android_device_nubia_Z2577-kernel/lineage-23.2/include/linux/zte_power_supply.h) | `lineage-23.2` | 404 |
| [XdenGT/android_kernel_zte_nice](https://raw.githubusercontent.com/XdenGT/android_kernel_zte_nice/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [ZTE-Avid-Plus/android_kernel_zte_achill](https://raw.githubusercontent.com/ZTE-Avid-Plus/android_kernel_zte_achill/cm-14.1/include/linux/zte_power_supply.h) | `cm-14.1` | 404 |
| [affggh/android_kernel_zte_sm7250](https://raw.githubusercontent.com/affggh/android_kernel_zte_sm7250/staging/lineage-20-tmp/include/linux/zte_power_supply.h) | `staging/lineage-20-tmp` | 404 |
| [akku1139/android_kernel_zte_mo-01k](https://raw.githubusercontent.com/akku1139/android_kernel_zte_mo-01k/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [anon09876515243/android_kernel_zte_p635b32](https://raw.githubusercontent.com/anon09876515243/android_kernel_zte_p635b32/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [anonymix007/android_device_nubia_nx729j-kernel](https://raw.githubusercontent.com/anonymix007/android_device_nubia_nx729j-kernel/vauxite/include/linux/zte_power_supply.h) | `vauxite` | 404 |
| [anrui2032/P768A02_R_kernel](https://raw.githubusercontent.com/anrui2032/P768A02_R_kernel/master/include/linux/zte_power_supply.h) | `master` | 404 |
| [anrui2032/android_kernel_nubia_msm8996](https://raw.githubusercontent.com/anrui2032/android_kernel_nubia_msm8996/lineage-16.0/include/linux/zte_power_supply.h) | `lineage-16.0` | 404 |
| [anrui2032/android_kernel_nubia_sm8150](https://raw.githubusercontent.com/anrui2032/android_kernel_nubia_sm8150/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [anrui2032/android_kernel_nubia_sm8350](https://raw.githubusercontent.com/anrui2032/android_kernel_nubia_sm8350/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [anrui2032/android_kernel_zte_helium](https://raw.githubusercontent.com/anrui2032/android_kernel_zte_helium/lineage-23.2/include/linux/zte_power_supply.h) | `lineage-23.2` | 404 |
| [anrui2032/android_kernel_zte_sm7250](https://raw.githubusercontent.com/anrui2032/android_kernel_zte_sm7250/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [anrui2032/android_kernel_zte_sm8350](https://raw.githubusercontent.com/anrui2032/android_kernel_zte_sm8350/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [anrui2032/android_kernel_zte_success](https://raw.githubusercontent.com/anrui2032/android_kernel_zte_success/lineage-16.0/include/linux/zte_power_supply.h) | `lineage-16.0` | 404 |
| [austineyoung2000/android_kernel_nubia_NX809J_reconstruction](https://raw.githubusercontent.com/austineyoung2000/android_kernel_nubia_NX809J_reconstruction/reconstruction/include/linux/zte_power_supply.h) | `reconstruction` | 404 |
| [bbllmaster/android_kernel_zte_msm8994](https://raw.githubusercontent.com/bbllmaster/android_kernel_zte_msm8994/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [blueyfish/android_kernel_zte_msm8996](https://raw.githubusercontent.com/blueyfish/android_kernel_zte_msm8996/lineage-16.0/include/linux/zte_power_supply.h) | `lineage-16.0` | 404 |
| [chrisneagu/FTC-Skystone-Dark-Angels-Romania-2020](https://raw.githubusercontent.com/chrisneagu/FTC-Skystone-Dark-Angels-Romania-2020/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [devdaw6/android_kernel_nubia_sm8650](https://raw.githubusercontent.com/devdaw6/android_kernel_nubia_sm8650/16-qpr2/include/linux/zte_power_supply.h) | `16-qpr2` | 404 |
| [devdaw6/android_kernel_nubia_sm8650-devicetrees](https://raw.githubusercontent.com/devdaw6/android_kernel_nubia_sm8650-devicetrees/16-qpr2/include/linux/zte_power_supply.h) | `16-qpr2` | 404 |
| [devdaw6/android_kernel_nubia_sm8650-modules](https://raw.githubusercontent.com/devdaw6/android_kernel_nubia_sm8650-modules/16-qpr2/include/linux/zte_power_supply.h) | `16-qpr2` | 404 |
| [devnotcc/android_kernel_nubia_nx789j](https://raw.githubusercontent.com/devnotcc/android_kernel_nubia_nx789j/nx789j/include/linux/zte_power_supply.h) | `nx789j` | 404 |
| [dikeckaan/mu300-linux](https://raw.githubusercontent.com/dikeckaan/mu300-linux/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [dikeckaan/zte-ums9620-kernel-5.4.254](https://raw.githubusercontent.com/dikeckaan/zte-ums9620-kernel-5.4.254/main/include/linux/zte_power_supply.h) | `main` | Encontrado |
| [dtingley11/android_kernel_zte_z5157v_mt6761](https://raw.githubusercontent.com/dtingley11/android_kernel_zte_z5157v_mt6761/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [endoe-s/android_kernel_zte_v0730](https://raw.githubusercontent.com/endoe-s/android_kernel_zte_v0730/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [gamblingaddict/android_kernel_zte_b760h](https://raw.githubusercontent.com/gamblingaddict/android_kernel_zte_b760h/lineage-18.1/include/linux/zte_power_supply.h) | `lineage-18.1` | 404 |
| [gm0230199-design/nubia-air-5g-root-ram](https://raw.githubusercontent.com/gm0230199-design/nubia-air-5g-root-ram/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [ixtocom-ctrl/android_kernel_nubia_msm8998](https://raw.githubusercontent.com/ixtocom-ctrl/android_kernel_nubia_msm8998/lineage-22.2-nx595j/include/linux/zte_power_supply.h) | `lineage-22.2-nx595j` | 404 |
| [kindle4jerry/android_kernel_nubia_msm8998-ksu](https://raw.githubusercontent.com/kindle4jerry/android_kernel_nubia_msm8998-ksu/lineage-21/include/linux/zte_power_supply.h) | `lineage-21` | 404 |
| [koyufox/android_kernel_nubia_msm8998_ksu](https://raw.githubusercontent.com/koyufox/android_kernel_nubia_msm8998_ksu/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [liuwang97/android_kernel_zte_ums9620_mifi_f50](https://raw.githubusercontent.com/liuwang97/android_kernel_zte_ums9620_mifi_f50/main/include/linux/zte_power_supply.h) | `main` | Encontrado |
| [loque036/android_kernel_zte_v815w](https://raw.githubusercontent.com/loque036/android_kernel_zte_v815w/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [me198533/android_kernel_zte_msm8952](https://raw.githubusercontent.com/me198533/android_kernel_zte_msm8952/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [mshq-nlo/rtl8812au-RedMagic9Pro-driver](https://raw.githubusercontent.com/mshq-nlo/rtl8812au-RedMagic9Pro-driver/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [nubia-sm8650-devs/android_kernel_nubia_sm8650](https://raw.githubusercontent.com/nubia-sm8650-devs/android_kernel_nubia_sm8650/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [nubia-sm8650-devs/android_kernel_nubia_sm8650-devicetrees](https://raw.githubusercontent.com/nubia-sm8650-devs/android_kernel_nubia_sm8650-devicetrees/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [nubia-sm8650-devs/android_kernel_nubia_sm8650-modules](https://raw.githubusercontent.com/nubia-sm8650-devs/android_kernel_nubia_sm8650-modules/lineage-24.0/include/linux/zte_power_supply.h) | `lineage-24.0` | 404 |
| [nukisystems/android_kernel_nubia_sm8650](https://raw.githubusercontent.com/nukisystems/android_kernel_nubia_sm8650/6.1.155/lineage-23.2/include/linux/zte_power_supply.h) | `6.1.155/lineage-23.2` | 404 |
| [nukisystems/android_kernel_nubia_sm8650-devicetrees](https://raw.githubusercontent.com/nukisystems/android_kernel_nubia_sm8650-devicetrees/6.1.155/lineage-23.2/include/linux/zte_power_supply.h) | `6.1.155/lineage-23.2` | 404 |
| [nukisystems/android_kernel_nubia_sm8650-modules](https://raw.githubusercontent.com/nukisystems/android_kernel_nubia_sm8650-modules/6.1.155/lineage-23.2/include/linux/zte_power_supply.h) | `6.1.155/lineage-23.2` | 404 |
| [piashmsubd/android_kernel_nubia_nx669s_nethunter](https://raw.githubusercontent.com/piashmsubd/android_kernel_nubia_nx669s_nethunter/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [plushie-neko/android_kernel_zte_P731F21](https://raw.githubusercontent.com/plushie-neko/android_kernel_zte_P731F21/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [q8-byte/android_kernel_zte_c880a](https://raw.githubusercontent.com/q8-byte/android_kernel_zte_c880a/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [reminon/android_kernel_common_nubia_nx789j](https://raw.githubusercontent.com/reminon/android_kernel_common_nubia_nx789j/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [reminon/android_kernel_nubia_nx789j](https://raw.githubusercontent.com/reminon/android_kernel_nubia_nx789j/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [reminon/android_kernel_platform_nubia_nx789j](https://raw.githubusercontent.com/reminon/android_kernel_platform_nubia_nx789j/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [rtx4d/android_kernel_nubia_sdm845](https://raw.githubusercontent.com/rtx4d/android_kernel_nubia_sdm845/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [rtx4d/android_kernel_zte_sdm845](https://raw.githubusercontent.com/rtx4d/android_kernel_zte_sdm845/lineage-22.2/include/linux/zte_power_supply.h) | `lineage-22.2` | 404 |
| [spcqke/android-kernel-zte-c342](https://raw.githubusercontent.com/spcqke/android-kernel-zte-c342/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [spcqke/android_kernel_zte_c342](https://raw.githubusercontent.com/spcqke/android_kernel_zte_c342/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [szescxz/android_kernel_nubia_nx769j](https://raw.githubusercontent.com/szescxz/android_kernel_nubia_nx769j/msm-kernel/include/linux/zte_power_supply.h) | `msm-kernel` | 404 |
| [vipaoL/af5-kernel](https://raw.githubusercontent.com/vipaoL/af5-kernel/master/include/linux/zte_power_supply.h) | `master` | 404 |
| [weikaizhi4/android_kernel_ums9620](https://raw.githubusercontent.com/weikaizhi4/android_kernel_ums9620/master/include/linux/zte_power_supply.h) | `master` | Encontrado |
| [ycrrongos/android_kernel_nubia_sm8650-devicetrees](https://raw.githubusercontent.com/ycrrongos/android_kernel_nubia_sm8650-devicetrees/main/include/linux/zte_power_supply.h) | `main` | 404 |
| [zc-AOSP/android_kernel_nubia_sm8250](https://raw.githubusercontent.com/zc-AOSP/android_kernel_nubia_sm8250/lineage-20/include/linux/zte_power_supply.h) | `lineage-20` | 404 |
