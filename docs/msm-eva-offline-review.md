# msm-eva · revisão offline / offline review

## Configuração do aparelho · 2027-01-01 / Device configuration

A revisão com a [configuração extraída](kernel-config-device-review.md) gerou 224 CRCs do kernel e 28 de provedores diretos compilados de fonte. Os 252 CRCs de importação coincidem. Duas compilações produziram arquivos idênticos. Os 491 corpos de função coincidem em bytes, contando nomes locais repetidos, e as 382 marcas KCFI compartilhadas coincidem.

A diferença de exportação permanece. `msm_cvp_open` tem `0x0d24073e` na candidata e `0x8e552234` no original. Sete de oito exportações coincidem. As relocações selecionadas passaram após conferir as regiões de constantes. O runtime completo continua divergente. Os provedores diretos usam uma tabela diagnóstica original para suas próprias dependências transitivas. Quatro provedores tiveram avisos de símbolos transitivos não resolvidos nessa etapa. A equivalência integral segue pendente. Sem assinatura ou instalação.

The device-config build generated 224 kernel CRCs and 28 direct provider CRCs from source. All 252 imports match. Two full builds were byte-identical. All 491 function bodies match, including repeated local names, and all 382 shared KCFI tags match.

The `msm_cvp_open` export still differs. Seven of eight exports match. Selected relocations passed after checking constant ranges. Full runtime differs. Provider builds use stock diagnostic data for their own transitive imports. Four providers reported unresolved transitive symbols at that stage. Full equivalence remains pending. No signing or installation occurred.

[Evidências / Evidence](../validation/msm-eva-device-config-20270101/) · [Análise de versão / Version review](module-vermagic-provenance.md) · [Identidade no aparelho / Device identity](eva-live-provider-status.md)

Uma comparação ARM64 em [52 cenários](../validation/msm-eva-device-config-20270101/open-initial-arm64.json) confirmou os caminhos iniciais de núcleo ausente e sessão de boot desabilitada. Os testes observaram o retorno, o estado do núcleo e chamadas de registro simuladas. Outros [24 cenários](../validation/msm-eva-device-config-20270101/open-limits-arm64.json) compararam limite seguro e falha simulada de alocação com lista vazia. Outros [24 cenários de abertura](../validation/msm-eva-device-config-20270101/open-success-arm64.json) compararam a inicialização bem-sucedida com serviços simulados. Foram conferidos os vínculos da lista, estado, referência, nome e latência de QoS. Concorrência e hardware permanecem sem teste. A [busca de fontes](../references/nx809j-msm-eva-source-abi/eva-source-search-20270101.json) encontrou uma cópia idêntica dos arquivos centrais da OnePlus. Ela não resolveu a divergência de exportação.

An ARM64 comparison covered 52 early missing-core and disabled-boot-session scenarios. Return values, core state and modeled logging calls matched. Another 24 cases compared the secure limit and modeled allocation failure with an empty list. Another 24 cases compared successful initialization with modeled services. List links, state, reference count, name and QoS latency were checked. Concurrency and hardware remain untested. The source search found an identical copy of the OnePlus core files and did not resolve the export difference.

### Reprodução com a configuração do aparelho

Em uma saída de kernel isolada e preparada, use a mesma cadeia de ferramentas da [revisão de configuração](kernel-config-device-review.md). Os diretórios de saída devem ser novos e não podem conter espaços ou parênteses.

~~~sh
python3 tools/prepare_device_config_crc_plans.py --include-eva   --config "$ISOLATED_KERNEL_OUT/.config" --output "$NEW_DIR/plans"
python3 tools/build_kernel_import_crcs.py --serial-targets   --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT"   --stock "$STOCK_DIR/msm-eva.ko" --plan "$NEW_DIR/plans/msm-eva-kernel-crc-plan.json"   --output "$NEW_DIR/kernel-crcs.json"
python3 tools/build_msm_eva_providers.py --device-config   --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT"   --stock-dir "$STOCK_DIR" --stock "$STOCK_DIR/msm-eva.ko"   --stock-symvers "$STOCK_SYMVERS" --kernel-crcs "$NEW_DIR/kernel-crcs.symvers"   --output "$NEW_DIR/providers"
python3 tools/build_msm_eva_source_review.py --device-config   --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT"   --stock "$STOCK_DIR/msm-eva.ko" --stock-symvers "$STOCK_SYMVERS"   --source-symvers "$NEW_DIR/providers/source-providers.symvers" --output "$NEW_DIR/candidate"
python3 tools/compare_all_function_symbols.py --stock "$STOCK_DIR/msm-eva.ko"   --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko"
python3 tools/compare_msm_eva_relocations.py --stock "$STOCK_DIR/msm-eva.ko"   --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko"
~~~

Para reproduzir os caminhos iniciais com Unicorn e pyelftools disponíveis, compile o layout em uma pasta nova e execute o teste com os módulos originais e candidatos.

~~~sh
python3 tools/build_msm_eva_layout.py --kernel "$KERNEL_SOURCE" \
  --kernel-out "$ISOLATED_KERNEL_OUT" --output "$NEW_DIR/layout"
python3 tools/test_msm_eva_open_initial_arm64.py --stock "$STOCK_DIR/msm-eva.ko" \
  --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko" --layout "$NEW_DIR/layout/msm/eva/nx_layout.o"
python3 tools/test_msm_eva_open_limits_arm64.py --stock "$STOCK_DIR/msm-eva.ko" \
  --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko" --layout "$NEW_DIR/layout/msm/eva/nx_layout.o"
python3 tools/test_msm_eva_open_success_arm64.py --stock "$STOCK_DIR/msm-eva.ko" \
  --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko" --layout "$NEW_DIR/layout/msm/eva/nx_layout.o"
~~~

O teste de funções compara os corpos antes de aplicar relocações. As comparações de runtime, exportações e KCFI permanecem separadas. / Function comparison precedes relocation. Runtime, exports and KCFI are separate checks.

## Português

O [código candidato](../variants/nx809j-msm-eva-port/) foi compilado duas vezes para ARM64 com saída idêntica. Os 252 CRCs de importação coincidem com o original. Foram gerados 224 CRCs de objetos do kernel e 28 das exportações de oito provedores compilados de fonte.

Os 491 corpos de função coincidem em bytes antes das relocações. As relocações de texto, inicialização, saída e dados coincidem após verificar seis faixas de constantes anônimas byte a byte e normalizar a ordem dos símbolos. Os [relatórios](../validation/msm-eva-20261231-helpers/) preservam os resultados e as limitações.

**A reconstrução continua parcial.** Sete das oito exportações têm o CRC original. `msm_cvp_open` apresenta `0x0d24073e` na candidata e `0x8e552234` no original. As tentativas com retorno `void *`, parâmetro enum, parâmetro unsigned e cabeçalho mais recente também não coincidiram. A causa da diferença de tipo permanece aberta. As 382 marcas KCFI compartilhadas coincidem, inclusive a de `msm_cvp_open`. Dez compilações de diagnóstico com diferentes tipos visíveis não reproduziram o CRC original. As alterações de diagnóstico não foram incorporadas à candidata. Veja o [relatório](../validation/msm-eva-20261231-helpers/type-visibility.json). O runtime completo ainda diverge nas comparações de código ordenado, dados anônimos, BSS e tabelas de alternativas e saltos. A correspondência dos corpos e das relocações selecionadas não comprova equivalência funcional integral.

Uma [nova sondagem de cabeçalhos](../validation/msm-eva-header-revision-probes.json) compilou o objeto com três revisões alternativas. A revisão OnePlus gerou `0xa51f0b53`, a OPPO gerou `0x27b6dc6a` e a LineageOS gerou `0x20f2cfcd`. Nenhuma reproduziu `0x8e552234`. O [manifesto](../references/nx809j-msm-eva-header-probes.json) registra URLs, revisões e hashes, inclusive cabeçalhos idênticos em outros projetos. As variantes permaneceram isoladas. O cabeçalho da candidata não foi alterado.

Three alternative pinned headers were compiled in isolated core objects. Neither matched the stock export CRC. The [probe tool](../tools/probe_msm_eva_header_revisions.py) reproduces the checks using hash-verified downloads.

A dependência [mdt_loader](mdt-loader-offline-review.md) tem uma candidata parcial com 20/20 CRCs de importação de fontes. A exportação e o runtime ainda divergem. [LLCC](llcc-qcom-offline-review.md), [MMRM](msm-mmrm-offline-review.md) e [Gunyah msgq](gh-msgq-offline-review.md) agora têm revisões próprias com CRCs de fontes. Na compilação EVA registrada, os oito provedores usam a tabela original de diagnóstico para suas próprias importações transitivas. Quatro deles registraram símbolos não resolvidos na compilação de diagnóstico. Ainda é preciso reconstruir e validar essa cadeia, resolver o CRC da exportação e revisar as tabelas restantes. Não houve assinatura, instalação ou teste físico. A candidata não deve ser carregada.

A base pública SM8850 e as adaptações estão fixadas nos [manifestos](../variants/nx809j-msm-eva-port/sources.json) e no [plano dos provedores](../references/nx809j-msm-eva-source-abi/provider-plan.json). A compilação desativa avisos de formato do código de log da base e usa configurações explícitas de módulos. O FastRPC remove um include não utilizado e ajusta o caminho de trace para Kbuild externo. O provedor mem_buf_dev também ajusta esse caminho.

## English

The [candidate](../variants/nx809j-msm-eva-port/) was built twice for ARM64 with identical output. All 252 import CRCs match stock. Kernel objects generated 224 CRCs and eight source-built providers supplied 28.

All 491 function bodies match before relocation. Text, init, exit and data relocations match after six anonymous constant ranges were verified byte for byte and symbol ordering was normalized. The [reports](../validation/msm-eva-20261231-helpers/) retain the results and limitations.

**Reconstruction remains partial.** Seven of eight export CRCs match. `msm_cvp_open` is `0x0d24073e` in the candidate and `0x8e552234` in stock. Probes with a `void *` return, enum or unsigned parameter and a newer header also differed. The type difference remains unresolved. All 382 shared KCFI tags match, including `msm_cvp_open`. Ten diagnostic builds with different type visibility did not reproduce the stock CRC. The diagnostic changes were not adopted in the candidate. See the [report](../validation/msm-eva-20261231-helpers/type-visibility.json). The complete runtime still differs in ordered code, anonymous data, BSS, alternative and jump tables. Matching bodies and selected relocations do not establish full functional equivalence.

The [mdt_loader dependency](mdt-loader-offline-review.md) has a partial candidate with 20/20 source-built import CRCs. Its export and runtime still differ. [LLCC](llcc-qcom-offline-review.md), [MMRM](msm-mmrm-offline-review.md) and [Gunyah msgq](gh-msgq-offline-review.md) now have separate source-CRC reviews. In the recorded EVA build, the eight providers use stock diagnostic CRCs for their own transitive imports. Four provider builds reported unresolved diagnostic symbols. The provider chain, export CRC and remaining tables need further review. No signing, installation or hardware test occurred. Do not load this candidate.

## Reprodução / Reproduction

Use a prepared isolated kernel build directory with the pinned configuration, ARM64 Clang in PATH, Python, pyelftools and modprobe. Use new output directories without spaces or parentheses. The kernel CRC builder writes objects to the supplied build directory. Preserve the original build and source trees.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-eva.ko" \
  --plan references/nx809j-msm-eva-source-abi/kernel-crc-plan.json \
  --output "$NEW_DIR/kernel-crcs.json"

python3 tools/build_msm_eva_providers.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock "$STOCK_DIR/msm-eva.ko" \
  --stock-symvers "$STOCK_SYMVERS" --kernel-crcs "$NEW_DIR/kernel-crcs.symvers" \
  --output "$NEW_DIR/providers"

python3 tools/build_msm_eva_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-eva.ko" --stock-symvers "$STOCK_SYMVERS" \
  --source-symvers "$NEW_DIR/providers/source-providers.symvers" \
  --output "$NEW_DIR/candidate"

python3 tools/compare_msm_eva_relocations.py \
  --stock "$STOCK_DIR/msm-eva.ko" --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko"

python3 tools/probe_msm_eva_type_visibility.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-eva.ko" --candidate "$NEW_DIR/candidate/build-a/msm-eva.ko" \
  --output "$NEW_DIR/type-visibility"
~~~

## Fontes / Sources

- [OnePlus SM8850 EVA, revisão fixada](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/eva-kernel)
- [Revisão inicial usada em quatro arquivos](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/7122d08fa2f3dc5e6f3da61fde10b596d7b61aea/vendor/qcom/opensource/eva-kernel)
- [FastRPC, revisão fixada](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/dsp-kernel)
- [Documentação Linux sobre módulos externos](https://docs.kernel.org/6.12/kbuild/modules.html)
- [Resultados de exportação e tentativas](../validation/msm-eva-20261231-helpers/exports.json)

Para repetir as sondagens de cabeçalhos, use uma pasta nova sem espaços e uma cadeia ARM64 preparada. O script baixa apenas os arquivos fixados no manifesto e confere seus hashes. / To repeat the header probes, use a new output path and the prepared ARM64 toolchain.

~~~sh
python3 tools/probe_msm_eva_header_revisions.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-eva.ko" --output "$NEW_DIR"
~~~

## Revisões do núcleo · 02/01/2027 / Core revisions

Três revisões públicas foram compiladas com a configuração do aparelho e seus respectivos arquivos de núcleo e cabeçalho interno. Os CRCs de `msm_cvp_open` foram `0xa51f0b53`, `0x27b6dc6a` e `0x20f2cfcd`. Nenhum coincide com `0x8e552234` do original. A primeira revisão também troca a alocação e a liberação por `kvzalloc` e `kvfree`. A candidata principal permanece inalterada, parcial e sem instalação.

Three pinned public revisions built with the device configuration. None produced the stock export CRC. The first also changes allocation and release to `kvzalloc` and `kvfree`. The main candidate remains unchanged, partial and uninstalled.

[Origem e hashes / Sources and hashes](../references/nx809j-msm-eva-source-abi/eva-core-revisions-20270102.json) · [Resultados](../validation/msm-eva-pinned-core-revisions-20270102.json) · [Reprodução](../tools/probe_msm_eva_pinned_core_revisions.py)

## Histórico público de revisões / Public revision history

A busca no histórico do cabeçalho em OnePlus, OPPO e LineageOS encontrou quatro revisões no ramo padrão. Três conjuntos de arquivos coincidiram com revisões já testadas. A revisão adicional OnePlus foi compilada isoladamente e gerou `0x0d24073e`, enquanto o original exporta `0x8e552234`. A diferença de ABI permanece. [Resultados e links de origem](../validation/msm-eva-history-probe-20270102.json) · [Manifesto da revisão](../references/nx809j-msm-eva-source-abi/eva-core-history-20270102.json). Nenhum aparelho foi acessado. / The additional isolated build did not match the stock CRC. No device access.

## Revisão da cadeia BTF de msm_cvp_open / BTF closure review

A compilação com a configuração extraída do aparelho gerou `0x0d24073e` para `msm_cvp_open`. O original exporta `0x8e552234`. A comparação com o BTF do kernel coletado anteriormente encontrou 276 tipos coincidentes, 49 diferenças e 114 tipos não observados no BTF do aparelho. Em 48 diferenças, o comparador encontrou apenas variação de visibilidade com layout coincidente. O layout observado de `task_struct` tem 5.184 bytes nas duas fontes.

O nome `clock_info` aparece na cadeia de tipos da candidata por `msm_cvp_inst`, `msm_cvp_core`, `msm_cvp_platform_resources` e `clock_set`. O tipo de mesmo nome no BTF do kernel tem 48 bytes e campos compatíveis com a estrutura privada do SCMI no Linux. A candidata usa uma estrutura de 32 bytes para relógios de vídeo. A comparação pelo nome pode associar tipos privados de subsistemas diferentes. O BTF próprio do módulo original não foi obtido e a diferença de CRC permanece sem causa confirmada.

The source-generated CRC remains `0x0d24073e` against stock `0x8e552234`. The saved kernel BTF comparison found 276 matching types, 49 differences and 114 unobserved types. Forty-eight differences had equal layouts under the visibility comparison. The kernel's `clock_info` members match names in the Linux SCMI private structure, while the EVA source uses a distinct 32-byte structure. Name-based BTF matching can conflate private types. The stock module's own type graph remains unavailable. No source change or installation resulted from this audit.

[Resumo e hashes / Summary and hashes](../validation/msm-eva-open-btf-closure.json) · [Linux 6.12.23 SCMI](https://github.com/gregkh/linux/blob/v6.12.23/drivers/firmware/arm_scmi/clock.c) · [Fonte da candidata / Candidate source](../variants/nx809j-msm-eva-port/msm/eva/msm_cvp_resources.h)

Para reproduzir com o objeto Kbuild não removido de símbolos, o BTF salvo e a fonte Linux fixada / To reproduce with the unstripped Kbuild object, saved BTF and pinned Linux source

```sh
python3 tools/audit_msm_eva_open_btf.py \
  --object "$EVA_CORE_OBJECT" --device-btf "$DEVICE_BTF" \
  --generator "$KERNEL_OUT/scripts/gendwarfksyms/gendwarfksyms" \
  --stock "$STOCK_DIR/msm-eva.ko" --scmi-source "$LINUX_SCMI_CLOCK" \
  --output "$NEW_OUTPUT"
```

A referência SCMI foi consultada em `v6.12.23`, licença `GPL-2.0`, SHA-256 `26d22d3978332619d55b7a093f0978229529f700d1bcb2a0c3e899922c0eef92`. O arquivo não foi incorporado à candidata. / The SCMI reference was reviewed and was not incorporated.

## Visibilidade das tabelas privadas · 02/01/2027

A separação de definições de tabelas privadas foi testada em cópias isoladas de `msm_cvp_core.c`. O CRC de referência foi `0x0d24073e`. As declarações opacas de `clock_info`, `bus_info` e `regulator_info` produziram, respectivamente, `0xa12e77db`, `0xbfbe43bf` e `0x44729b47`. O grupo de sete tabelas produziu `0x093e52b8`. Os bytes das funções da unidade coincidiram com o controle em todos os ensaios. O original exige `0x8e552234`.

A hipótese não resolveu o CRC. A candidata principal permanece inalterada e nenhum módulo foi instalado. [Resultados](../validation/msm-eva-private-tables-20270102.json) · [Sonda reproduzível](../tools/probe_msm_eva_private_tables.py).

## Private table visibility · January 2, 2027

Isolated copies of `msm_cvp_core.c` were compiled with selected private table definitions replaced by forward declarations. All core function bytes matched the control. The baseline CRC was `0x0d24073e`, the individual results were `0xa12e77db`, `0xbfbe43bf` and `0x44729b47`, and the seven-table group produced `0x093e52b8`. Stock requires `0x8e552234`. The hypothesis remains unresolved and the main candidate is unchanged. No device test occurred.

~~~sh
python3 tools/probe_msm_eva_private_tables.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-eva.ko" --output "$NEW_DIR"
~~~
