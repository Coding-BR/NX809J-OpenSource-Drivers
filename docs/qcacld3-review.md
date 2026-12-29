# QCACLD3 Wi-Fi · revisão offline / offline review

## Atualização da pilha Wi-Fi

O [perfil recompilado](../validation/qcacld3-wifi-btf-profile.json) usou as exportações geradas da candidata `cfg80211`. Os 595/595 CRCs de importação coincidem. A comparação encontrou 17.096 funções com referências diretas coincidentes e 2.124 nomes diferentes ou sem resolução. O resultado de código mantém a candidata parcial. Os demais provedores continuam diagnósticos e o módulo não foi instalado.

The [rebuilt profile](../validation/qcacld3-wifi-btf-profile.json) uses the locally generated cfg80211 exports. All 595 import CRCs match. The module remains a partial candidate and was not installed.

## Português

O [diagnóstico do limite de configuração](qcacld3-vendor-limit.md) recompilou um objeto com ajuste experimental. A tabela de comandos coincidiu com a original. A política ainda tem entradas adicionais e o módulo completo segue sem essa alteração.

**Estado: candidata parcial; não foi instalada no aparelho.** A investigação encontrou evidência a favor do perfil SMMU/IOMMU inferido. O comando de build ZTE exato permanece desconhecido e o código ainda apresenta diferenças. O source ZTE exato continua ausente das fontes públicas localizadas.

### Fontes e build

A fonte pública mais próxima é a OnePlus SM8850, revisão `c36883418ca9ecd2c1e6e4a917ee319e3adaa6be`, release WLAN `5.2.1.137C`. O commit público do CodeLinaro `f201e98c46c924067e528fbcc0484841dc59ce04` também é `5.2.1.137C`; ambos foram registrados separadamente porque usam árvores de dependência diferentes. A fonte ZTE correspondente não foi localizada. O [aviso de auditoria do kernel NX809J](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/main/GPL_COMPLIANCE_NOTICE_ZTE.md) também registra a pasta QCACLD ausente no pacote publicado. Isso é um registro de auditoria do projeto, não uma confirmação da ZTE.

Uma compilação anterior usa Android Clang build `12833971 (r536225)`, a versão registrada pelo kernel NX809J, e agora passa `CHIP_NAME=peach_v2`, que gera o nome de interface e os caminhos `peach_v2`. O artefato tem SHA-256 `5d68781d8ae4d32722d789f06798b385af3d91ee5c16265492f223405d930900`. O Kbuild ainda avisa que falta `./Module.symvers`; foi usada uma tabela diagnóstica de provedores. O arquivo WALT não existe na árvore local, então o suporte WALT foi informado explicitamente. BTF não foi gerado porque não há `vmlinux` correspondente.

### Comparação estática

| Verificação | Resultado da compilação limpa |
|---|---:|
| CRCs de importação | 595/595 iguais |
| Exportações | Nenhuma nos dois módulos |
| Nome, licença, dependências, aliases e vermagic | Iguais |
| Nomes de função compartilhados | 19.204 |
| Nomes exclusivos do stock / candidato | 11 / 22 |
| Entradas de função iguais em bytes brutos | 15.217 |
| Funções com referências diretas suportadas que coincidem | 14.681 |
| Outras funções | 4.556 não coincidentes ou não resolvidas |
| Tabelas selecionadas | 9/10 coincidem |

O comparador zera somente campos de relocação suportados e compara alvos diretos. Símbolos indiretos, relocações sem resolução e dados apontados transitivamente continuam fora da prova. Os resultados não demonstram equivalência de execução, estrutura, firmware ou hardware. Entre as funções principais, coincidem `init_module`, `cleanup_module`, `hdd_populate_random_mac_addr`, `ucfg_mgmt_rx_srng_init` e `wlan_ipa_logging_sock_init`. Ainda diferem `hdd_driver_load`, `hdd_driver_unload`, `hdd_update_mac_config`, `hdd_wlan_start_modules` e `wlan_hdd_cfg80211_testmode`.

Um artefato anterior, SHA-256 `84c3e0053a6a3b6b5d55795823782aaad90c64b3d4eab29b4c8de575463e3571`, apresentou 17.091 funções coincidentes no comparador com relocações. A compilação limpa reproduzível não repetiu esse resultado: obteve 14.681. O artefato anterior tem as mesmas árvores de fonte registradas, mas suas opções efetivas de Kbuild não foram atestadas por completo. Por isso, a métrica maior não é tratada como resultado reproduzido. As duas compilações limpas têm 16.225 entradas de função iguais entre si; os arquivos e as relocações ainda diferem.

### O que foi confirmado no telefone

A coleta ADB de 2026-12-29 foi somente leitura. O NX809J userdebug está com root; `cnss2` e `qca_cld3_peach_v2` estão carregados, `wlan0` está `up` e o estado reportado pelo serviço WLAN é `ok`. O hash do módulo em `/vendor_dlkm` é o do stock (`e3c69b59…207c2`). O Build ID lido do módulo carregado também coincide com o stock (`c2428b92…a9a3e6`). Portanto, o candidato local não está em execução.

O caminho do firmware `/vendor/firmware/wlan/qca_cld/peach_v2/wifimac.dat` aponta para `/mnt/vendor/persist/wifimac.dat`. O arquivo está legível e passa a checagem de formato com seis octetos hexadecimais. O link de `wlan_mac.bin` existe, mas o destino não está legível. A coleta registra apenas caminhos, estado e formato; não contém o endereço MAC. As mensagens de sucesso ou falha de `hdd_update_mac_config` não estavam retidas nos logs consultados, então a sondagem confirma a entrada disponível, mas não prova que a rotina a processou nesta sessão.

### Perfil SMMU/IOMMU e diferenças de instruções

`/proc/config.gz` informa `# CONFIG_ARM_SMMU is not set`. A build sem os dois defines de SMMU/IOMMU falhou em `cds_api.c:3015` por falta da declaração de `qdf_iommu_domain_get_attr`. A configuração do kernel em execução não determina, por si só, os defines de um módulo externo.

O stock e a candidata referenciam diretamente `qcom_iommu_get_mappings_configuration` três vezes em `qdf_iommu_domain_get_attr`. Em uma compilação isolada de QDF, essa referência apareceu com `CONFIG_ARM_SMMU=1` e `CONFIG_QCOM_IOMMU_UTIL=1` juntos. Com apenas SMMU, apareceu `iommu_iova_to_phys`, mas não a chamada QCOM. O perfil inferido foi mantido para análise offline. Os flags exatos da ZTE seguem sem confirmação.

Em `hdd_driver_load` e `hdd_driver_unload`, após mascarar relocações suportadas, as únicas diferenças de instruções observadas são três imediatos. Os valores da candidata correspondem a linhas passadas aos auxiliares de wake lock. As referências diretas dessas rotinas coincidem. Em `hdd_wlan_start_modules`, a limpeza contém uma comparação com 1 no stock e um teste de valor não zero na candidata. O acessor público de `wmi_ready` retorna `bool`, portanto os testes concordam para valores booleanos válidos se os campos correspondem. A comparação de fluxo alinhou essa sequência sob a hipótese booleana e encontrou 607/607 instruções coincidentes após normalização, com zero referências diretas não resolvidas. A identidade do campo stock e o uso dos flags de condição ainda não foram provados.

### Rotina de MAC

A análise Ghidra do stock confirmou a ordem: solicitar primeiro `wifimac.dat`, converter os seis octetos, gravar um endereço provisionado, gerar seis endereços adicionais e chamar `sme_set_custom_mac_addr`; se o arquivo ZTE falhar ou estiver vazio, tentar `wlan_mac.bin`. A candidata implementa os mesmos caminhos e passa sete casos locais de parser. Ela usa `%2s` e verifica que `sscanf` retornou seis campos; o stock usa `%s` sem limite nem verificação direta da contagem e valida depois com `hex2bin`. A candidata é mais restrita para dados malformados. O arquivo atual tem o formato esperado, mas ainda não houve teste do candidato com o Wi-Fi real.

A comparação de instruções de `hdd_update_mac_config` tem 395 instruções no stock e 354 na candidata, com 58 grupos de diferenças após normalização. A pilha e os caminhos de erro também diferem. A contagem não mede defeitos. As relocações de chamadas mostram quatro referências extras a `qdf_trace_msg` no stock e referências extras a liberação de memória e firmware, `strncmp` e dois auxiliares de MAC na candidata. Chamadas resolvidas localmente ficam fora dessa contagem.

A rotina `hdd_update_mac_config` foi executada em emulação ARM64 com nove entradas sintéticas e serviços simulados. Os estados de retorno e a quantidade de endereços provisionados coincidiram nos nove casos. Os eventos coincidiram em oito. Na falha de alocação, o stock chamou a liberação com ponteiro nulo e a candidata a evitou. A emulação usa pilha inicializada com zeros, não testa tokens com mais de dois bytes no parser stock e simula ausência do firmware de fallback. Os auxiliares de MAC e SME foram simulados. O teste não comprova operação do Wi-Fi.

Em `wlan_hdd_cfg80211_testmode`, as 207 instruções normalizadas diferem apenas em um imediato, de 32098 para 32682. Na candidata ele é passado a `__qdf_mem_malloc` como número de linha, conforme a macro `qdf_mem_malloc`. As referências diretas coincidem. O comportamento de teste no aparelho permanece sem validação.

### Próximo passo

Verificar a identidade do campo e a vida útil dos flags no trecho de limpeza. Aprofundar os caminhos de erro de `hdd_update_mac_config` e as funções ainda não resolvidas, incluindo dados indiretos. Buscar o comando original de compilação ZTE quando disponível. Um teste no telefone exige autorização específica para instalar/carregar o módulo Wi-Fi e rollback preparado. Nada foi assinado, carregado, removido ou gravado nesta investigação.

Evidência adicional [perfil SMMU/IOMMU](../validation/qcacld3-iommu-profile-comparison.json) · [sondagem por unidade](../validation/qcacld3-iommu-unit-profiles.json) · [referências diretas](../validation/qcacld3-iommu-references.json) · [instruções selecionadas](../validation/qcacld3-137c-selected-instructions.json) · [fluxo de controle](../validation/qcacld3-137c-control-flow.json) · [MAC](../validation/qcacld3-137c-control-hdd_update_mac_config.json) · [emulação MAC](../validation/qcacld3-137c-mac-arm64.json) · [testmode](../validation/qcacld3-137c-control-wlan_hdd_cfg80211_testmode.json).

Relatórios: [comparação de funções](../validation/qcacld3-137c-baseline.json) · [comparação com relocações](../validation/qcacld3-137c-relocation-summary.json) · [reprodutibilidade](../validation/qcacld3-137c-reproducibility.json) · [relocações entre builds](../validation/qcacld3-137c-reproducibility-relocations.json) · [coleta atual do aparelho](../validation/qcacld3-device-readonly-current.json) · [fontes OnePlus](../references/oneplus-sm8850-qcacld3-137c/SOURCE.md) · [fontes CodeLinaro](../references/codelinaro-qcacld3-137c/SOURCE.md).

## English

**Status: partial candidate; it has not been installed on the device.** The investigation found evidence supporting the inferred SMMU/IOMMU profile. The exact ZTE build command remains unknown and code differences remain. The exact ZTE source was not found in the public sources reviewed.

### Sources and build

The closest public source is OnePlus SM8850 revision `c36883418ca9ecd2c1e6e4a917ee319e3adaa6be`, WLAN release `5.2.1.137C`. The CodeLinaro commit `f201e98c46c924067e528fbcc0484841dc59ce04` is also `5.2.1.137C`; both are recorded separately because their dependency trees differ. The matching ZTE source was not located. The project’s [NX809J kernel audit note](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/main/GPL_COMPLIANCE_NOTICE_ZTE.md) also records QCACLD as missing from the published package. This is a project audit record, not confirmation from ZTE.

The latest clean build uses Android Clang build `12833971 (r536225)`, the version recorded by the NX809J kernel, and now passes `CHIP_NAME=peach_v2`, producing the expected interface name and `peach_v2` paths. The artifact SHA-256 is `5d68781d8ae4d32722d789f06798b385af3d91ee5c16265492f223405d930900`. Kbuild still warns that `./Module.symvers` is missing; a diagnostic provider table was supplied. The local tree lacks the WALT source file, so WALT support was passed explicitly. BTF was skipped because the matching `vmlinux` is unavailable.

### Static comparison

| Check | Latest clean build |
|---|---:|
| Import CRCs | 595/595 match |
| Exports | None in either module |
| Name, license, dependencies, aliases and vermagic | Match |
| Shared function names | 19,204 |
| Stock-only / candidate-only names | 11 / 22 |
| Raw-identical function entries | 15,217 |
| Functions matching supported direct references | 14,681 |
| Other functions | 4,556 nonmatching or unresolved |
| Selected tables | 9/10 match |

The relocation comparator clears only supported relocation fields and compares direct targets. Indirect symbols, unresolved relocations, and transitive data are outside the proof. These results do not establish runtime, structure, firmware, or hardware equivalence. Selected matches include `init_module`, `cleanup_module`, `hdd_populate_random_mac_addr`, `ucfg_mgmt_rx_srng_init`, and `wlan_ipa_logging_sock_init`. `hdd_driver_load`, `hdd_driver_unload`, `hdd_update_mac_config`, `hdd_wlan_start_modules`, and `wlan_hdd_cfg80211_testmode` still differ.

An earlier artifact, SHA-256 `84c3e0053a6a3b6b5d55795823782aaad90c64b3d4eab29b4c8de575463e3571`, showed 17,091 relocation-aware function matches. A clean reproducible build did not reproduce that score; it produced 14,681. The earlier artifact has the recorded source trees, but its effective Kbuild options are not fully attested. Its higher score is therefore not treated as reproduced. The two clean-build comparison has 16,225 raw-identical function entries; full files and relocations still differ.

### Device findings

The December 29, 2026 ADB collection was read-only. The NX809J userdebug device has root; `cnss2` and `qca_cld3_peach_v2` are loaded, `wlan0` is `up`, and the WLAN service reports `ok`. The module hash under `/vendor_dlkm` matches stock (`e3c69b59…207c2`). The loaded module’s Build ID also matches stock (`c2428b92…a9a3e6`). The local candidate is not running.

The firmware path `/vendor/firmware/wlan/qca_cld/peach_v2/wifimac.dat` resolves to `/mnt/vendor/persist/wifimac.dat`. The file is readable and passes the six-hex-octet format check. The `wlan_mac.bin` link exists, but its target is not readable. The collection records paths, state, and format only; it contains no MAC address. No success or failure message for `hdd_update_mac_config` remained in the logs queried, so the probe confirms the input is available but does not prove the routine processed it in this session.

### SMMU/IOMMU profile and instruction differences

`/proc/config.gz` reports `# CONFIG_ARM_SMMU is not set`. The build without both SMMU/IOMMU defines failed in `cds_api.c:3015` because `qdf_iommu_domain_get_attr` was undeclared. The running kernel configuration alone does not determine the defines used by an out-of-tree module.

Stock and candidate each directly reference `qcom_iommu_get_mappings_configuration` three times in `qdf_iommu_domain_get_attr`. In an isolated QDF compilation, that reference appeared with both `CONFIG_ARM_SMMU=1` and `CONFIG_QCOM_IOMMU_UTIL=1`. With SMMU alone, `iommu_iova_to_phys` appeared without the QCOM call. The inferred profile was retained for offline review. The exact ZTE flags remain unconfirmed.

After masking supported relocations, the only observed instruction differences in `hdd_driver_load` and `hdd_driver_unload` are three immediates. Candidate values correspond to source lines passed to wake-lock helpers. Direct references match in these routines. In `hdd_wlan_start_modules`, a cleanup branch compares against 1 in stock and tests for nonzero in the candidate. The public `wmi_ready` accessor returns `bool`, so the tests agree for valid boolean values if the fields correspond. Under the boolean assumption, the aligned comparison found 607/607 matching instructions after normalization and zero unresolved direct references. Stock field identity and condition-flag liveness remain unproven.

### MAC routine

Ghidra analysis of the stock module confirmed this order: request `wifimac.dat`, convert six octets, store one provisioned address, generate six additional addresses, and call `sme_set_custom_mac_addr`; if the ZTE file request fails or is empty, try `wlan_mac.bin`. The candidate implements the same paths and passes seven local parser cases. It uses `%2s` and checks that `sscanf` returned six fields; stock uses unbounded `%s`, does not check the count directly, and validates later with `hex2bin`. The candidate is stricter for malformed data. The current file has the expected format, but the candidate has not been tested with real Wi-Fi.

The normalized instruction comparison for `hdd_update_mac_config` has 395 stock instructions and 354 candidate instructions, with 58 change groups. Stack layout and error paths also differ. This count does not measure defects. Call relocations show four extra `qdf_trace_msg` references in stock and extra memory and firmware release, `strncmp`, and two MAC helper references in the candidate. Locally resolved calls are outside this count.

The `hdd_update_mac_config` routine ran under ARM64 emulation with nine synthetic inputs and mocked services. Return statuses and provisioned counts matched in all nine cases. Events matched in eight. On allocation failure, stock called the free helper with a null pointer and the candidate avoided that call. The emulator starts with a zeroed stack, excludes stock parser tokens longer than two bytes, and models fallback firmware as missing. MAC and SME helpers were mocked. This does not establish Wi-Fi operation.

For `wlan_hdd_cfg80211_testmode`, the 207 normalized instructions differ only in one immediate, from 32098 to 32682. In the candidate this is passed to `__qdf_mem_malloc` as a source line number through the `qdf_mem_malloc` macro. Direct references match. Device test-mode behavior remains unverified.

### Next step

Verify field identity and condition-flag liveness in the cleanup sequence. Review error paths in `hdd_update_mac_config` and unresolved functions, including indirect data. Seek the original ZTE build command if it becomes available. A device test requires specific authorization to install/load the Wi-Fi module and a prepared rollback. This investigation did not sign, load, remove, or write anything on the phone.

Additional evidence [SMMU/IOMMU profile](../validation/qcacld3-iommu-profile-comparison.json) · [unit probe](../validation/qcacld3-iommu-unit-profiles.json) · [direct references](../validation/qcacld3-iommu-references.json) · [selected instructions](../validation/qcacld3-137c-selected-instructions.json) · [control flow](../validation/qcacld3-137c-control-flow.json) · [MAC](../validation/qcacld3-137c-control-hdd_update_mac_config.json) · [MAC emulation](../validation/qcacld3-137c-mac-arm64.json) · [test mode](../validation/qcacld3-137c-control-wlan_hdd_cfg80211_testmode.json).

Reports: [function comparison](../validation/qcacld3-137c-baseline.json) · [relocation comparison](../validation/qcacld3-137c-relocation-summary.json) · [reproducibility](../validation/qcacld3-137c-reproducibility.json) · [between-build relocations](../validation/qcacld3-137c-reproducibility-relocations.json) · [current device snapshot](../validation/qcacld3-device-readonly-current.json) · [OnePlus source](../references/oneplus-sm8850-qcacld3-137c/SOURCE.md) · [CodeLinaro source](../references/codelinaro-qcacld3-137c/SOURCE.md).

## Reprodução local / Local reproduction

Use a separate source directory and the prepared NX809J kernel output. The script checks that the compiler is Android Clang build `12833971 (r536225)` and does not access the phone.

```bash
export SOURCE_DIR=/path/to/new/source
export KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/kernel-output
export ANDROID_CLANG_BIN=/path/to/android-clang-r536225-12833971/bin
export BASE_SYMVERS=/path/to/diagnostic.symvers
export PROVIDER_DIR=/path/to/original-provider-modules
export STOCK=/path/to/qca_cld3_peach_v2.ko SYMVERS=/path/to/output.symvers
export PATH="$ANDROID_CLANG_BIN:$PATH"

bash tools/fetch_qcacld3_sources.sh "$SOURCE_DIR"
python3 tools/verify_qcacld3_sources.py "$SOURCE_DIR"
python3 tools/test_qcacld3_mac_parser.py "$SOURCE_DIR"
BASE_SYMVERS="$BASE_SYMVERS" STOCK="$STOCK" PROVIDER_DIR="$PROVIDER_DIR" \
  OUT="$SYMVERS" bash tools/prepare_qcacld3_symvers.sh
export SOURCE_DIR KERNEL_SOURCE KERNEL_OUT SYMVERS
bash tools/build_qcacld3_review.sh
python3 tools/compare_qcacld3_baseline.py --stock "$STOCK" \
  --candidate "$SOURCE_DIR/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko"
```

To refresh the read-only device snapshot, pass an existing ADB binary explicitly:

```bash
python3 tools/collect_qcacld3_evidence.py \
  --adb /path/to/platform-tools/adb \
  --output validation/qcacld3-device-readonly-current.json
```

The device collector records no MAC contents. The stock module and provider modules remain local inputs; no proprietary firmware or binary is included in this review.

### SMMU/IOMMU unit probe

Use the saved `.qdf_mem.o.cmd` from a local build, the kernel output directory, and the same Clang binary. The probe compiles only the QDF memory unit into a temporary directory.

```bash
python3 tools/probe_qcacld3_iommu_profiles.py \
  --command-file /path/to/.qdf_mem.o.cmd \
  --kernel-out "$KERNEL_OUT" --clang "$ANDROID_CLANG_BIN/clang"
```

### Control-flow comparison

The optional boolean normalization aligns one stock `cmp #1` and `b.ne` pair with a candidate `cbz` at the supplied offset. It assumes a valid boolean and corresponding fields. It does not establish condition-flag liveness or hardware behavior. The tool requires LLVM objdump and Python with pyelftools.

```bash
python3 tools/compare_qcacld3_control_flow.py --stock "$STOCK" \
  --candidate "$SOURCE_DIR/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko" \
  --function hdd_wlan_start_modules --objdump llvm-objdump \
  --bool-branch-offset 0x6a8
```

### MAC ARM64 emulation

Install the pinned host dependencies in a local Python environment using `tools/requirements-zte-misc-emulation.txt`. The test runs the selected instructions with mocked firmware, allocation, parsing, and MAC services.

```bash
python3 tools/test_qcacld3_mac_arm64.py --stock "$STOCK" \
  --candidate "$SOURCE_DIR/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko"
```


## Provedores QMI / QMI providers

O [lote de provedores](kernel-provider-batch.md) encontrou 233/595 importações com CRCs coincidentes em fontes compiladas. Sete importações QMI que divergiam na árvore local coincidem com a alternativa OnePlus. Isso não altera os resultados de comparação das funções do Wi-Fi nem comprova o funcionamento do hardware.

The [provider batch](kernel-provider-batch.md) found matching source-built CRCs for 233/595 imports. Seven QMI imports that differed in the local tree match the OnePlus alternative. Wi-Fi function comparisons remain unchanged and hardware operation is unverified.


## Perfil QMI controlado / Controlled QMI profile

O cabeçalho QMI OnePlus corresponde aos dez CRCs do provedor encontrados nos módulos originais. A comparação Wi-Fi usa o mesmo checkout, diretório de build, compilador e tabela de símbolos nos dois perfis. O perfil do kernel obteve 17.091 nomes de função coincidentes com referências e 2.129 divergentes ou sem resolução. O perfil OnePlus obteve 17.096 e 2.124. Ambos mantêm 595/595 CRCs de importação e os metadados verificados. Cinco funções adicionais da família `os_if_qmi_wfds` coincidiram, sem perda de nomes antes coincidentes. A diferença pequena não comprova equivalência funcional. O candidato continua parcial e não foi instalado.

The OnePlus QMI header matches the ten provider CRCs found in the original modules. The Wi-Fi comparison uses the same checkout, build directory, compiler and symbol table for both profiles. The kernel profile matched 17,091 function names with references and left 2,129 different or unresolved. The OnePlus profile matched 17,096 and left 2,124. Both retain 595/595 import CRCs and the checked metadata. Five additional `os_if_qmi_wfds` functions matched, with no previously matching names lost. The small difference does not establish functional equivalence. The candidate remains partial and was not installed.

[Comparação / Comparison](../validation/qcacld3-qmi-profile-comparison.json) · [Relocações OnePlus](../validation/qcacld3-qmi-oneplus-relocations.json) · [Diferenças OnePlus](../validation/qcacld3-qmi-oneplus-differences.json) · [Controle](../validation/qcacld3-qmi-kernel-control-relocations.json) · [Fontes QMI](../references/nx809j-qmi-provider/sources.json)

Use `QCACLD3_QMI_PROFILE=oneplus` em uma cópia dedicada do checkout. O script sobrepõe apenas o cabeçalho QMI pela ordem de busca de includes. O padrão `kernel` mantém o cabeçalho do kernel. / The default uses the kernel header.

~~~sh
QCACLD3_QMI_PROFILE=oneplus bash tools/build_qcacld3_review.sh
QCACLD3_QMI_PROFILE=kernel bash tools/build_qcacld3_review.sh
~~~

As variáveis de compilação da seção de reprodução continuam necessárias. Preserve o primeiro artefato antes da segunda compilação. / The build variables in the reproduction section remain required. Preserve the first artifact before the second build.

## 2026-12-29 · Teste do desvio WMI / WMI branch test

O teste executou a janela ARM64 de `hdd_wlan_start_modules` do stock e da candidata com 256 valores de byte e 16 combinações de flags de entrada. As decisões coincidiram para 0 e 1, e nos dois caminhos de ponteiro nulo. Para 2 a 255, os desvios diferiram como esperado entre a comparação com 1 e o teste de zero. A análise local não encontrou leitura dos flags após o desvio antes de uma chamada, retorno ou sobrescrita. As chamadas são limites da análise.

O handler de inicialização contém uma gravação de 1 no deslocamento `0x1e5` em ambos os binários. A fonte OnePlus declara `wmi_ready` como booleano. A correspondência do deslocamento apoia a hipótese de campo equivalente, com identidade do objeto e todos os escritores stock ainda sem prova. O teste cobre somente essa janela, sem firmware ou hardware. O módulo permanece parcial.

The ARM64 window matched for boolean values and null-pointer paths. Other byte values differ. The local flag scan found no intervening flag reads before an ABI boundary or overwrite. The matching store and source declaration support the boolean hypothesis. Object identity, all stock writers, callees and hardware remain unproven.

[Resultado](../validation/qcacld3-wmi-ready-branch.json) · [Teste](../tools/test_qcacld3_wmi_ready_branch.py) · [Fontes do teste](../references/oneplus-sm8850-qcacld3-137c/wmi-ready-source.json) · [Revisão da fonte](../references/oneplus-sm8850-qcacld3-137c/SOURCE.md) · [Sondagem ADB somente leitura](../validation/qcacld3-device-readonly-wifi-20261229.json)

~~~sh
python3 tools/test_qcacld3_wmi_ready_branch.py --stock "$STOCK" \
  --candidate "$SOURCE_DIR/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko" \
  --source-root "$SOURCE_DIR" --objdump llvm-objdump
~~~

O teste exige Python com pyelftools e Unicorn e os hashes de binários registrados. / The test requires pyelftools, Unicorn and the recorded binary hashes.
