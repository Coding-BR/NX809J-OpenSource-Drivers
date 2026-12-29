# QCACLD3 Wi-Fi · revisão offline / offline review

## Português

**Candidata parcial. Ainda não foi instalada nem testada no aparelho.** O `qca_cld3_peach_v2` é o driver host Wi-Fi e depende de `cnss2`. A fonte exata da ZTE permanece desconhecida.

A base pública usada foi [OnePlus SM8850](../references/oneplus-sm8850-qcacld3/SOURCE.md), fixada por revisão e árvores Git no [manifesto](../references/oneplus-sm8850-qcacld3/manifest.json). O [patch](../references/oneplus-sm8850-qcacld3/compatibility.patch) registra todas as alterações. O perfil `canoe_gki_peach-v2` e as opções Qualcomm são hipóteses de compilação inferidas do original. Foram desabilitados caminhos específicos da OnePlus sem correspondência observada, habilitada a consulta WALT e acrescentada uma leitura experimental de `wifimac.dat` antes do caminho padrão. O novo parser limita cada token a dois caracteres e rejeita entradas incompletas e MAC zero. A equivalência desse tratamento com todas as entradas do original permanece pendente.

| Verificação estática | Resultado |
|---|---|
| Importações e CRCs | 595/595 coincidem |
| Exportações | Nenhuma em ambos os módulos |
| Nome, licença, dependências, aliases e vermagic | Coincidem |
| Nomes únicos de funções | 19.152 compartilhados de 19.215 no original |
| Diferenças de nomes | 63 só no original e 26 só na candidata |
| Entradas de função com bytes brutos iguais | 16.263 |
| Parser ZTE | 7 casos passaram em teste local com funções de suporte simuladas |

Os bytes brutos foram comparados sem resolver relocações. Os resultados não comprovam equivalência de execução, estruturas ou tabelas. A tabela de símbolos usada no build é diagnóstica e inclui proprietários inferidos a partir dos módulos originais. O Kbuild avisou sobre a ausência de `./Module.symvers`. Os CRCs foram conferidos separadamente com os [dados de referência](../validation/qcacld3-stock-abi.json). Os hashes dos [insumos locais](../validation/qcacld3-build-inputs.json) registram a tabela e os módulos provedores. A detecção automática de WALT também informou a ausência de `kernel/sched/walt/walt.c` na árvore usada. A opção de consulta WALT foi fornecida explicitamente. BTF foi omitido pela ausência de vmlinux.

A [sondagem ADB](../validation/qcacld3-device-readonly.json) foi somente leitura. O NX809J userdebug estava com `cnss2` e `qca_cld3_peach_v2` carregados e `wlan0` ativo. O sistema não expôs versão ou srcversion dos módulos. A sondagem não identifica a candidata como o driver em execução. Não houve assinatura, carregamento, remoção ou gravação no telefone.

Uma segunda compilação partiu de uma nova cópia da fonte e foi retomada após uma interrupção da sessão. As 19.347 entradas de função coincidem em bytes brutos entre as duas compilações. Os arquivos completos têm hashes diferentes. Entre as 47 seções alocadas, diferem o identificador de build e duas seções de strings. Os conjuntos de strings coincidem após normalizar o caminho da fonte. A comparação de relocações continua pendente. [Relatório entre builds](../validation/qcacld3-build-comparison.json) e [segunda comparação com o original](../validation/qcacld3-clean-build.json).

A [comparação](../validation/qcacld3-baseline.json) e a [lista de diferenças](../validation/qcacld3-function-name-differences.json) servem de ponto de partida para revisar funções, dados e caminhos específicos da ZTE. A próxima etapa é comparar relocações, tabelas, inicialização e caminhos de erro, e investigar as funções ainda diferentes. Qualquer teste físico exige autorização específica e plano de recuperação.

## English

**Partial candidate. It has not been installed or tested on the device.** `qca_cld3_peach_v2` is the Wi-Fi host driver and depends on `cnss2`. The exact ZTE source remains unknown.

The [OnePlus SM8850 source](../references/oneplus-sm8850-qcacld3/SOURCE.md) is pinned in the [manifest](../references/oneplus-sm8850-qcacld3/manifest.json). All changes are recorded in the [patch](../references/oneplus-sm8850-qcacld3/compatibility.patch). The `canoe_gki_peach-v2` profile and Qualcomm options are build hypotheses inferred from the original. OnePlus-specific paths without an observed counterpart were disabled, WALT CPU queries were enabled, and an experimental `wifimac.dat` read was added before the standard path. The parser limits each token to two characters and rejects incomplete and zero addresses. Full equivalence of its input handling remains unverified.

All 595 import CRCs match. Neither module exports symbols. Name, license, dependencies, aliases and vermagic match. The modules share 19,152 unique function names, with 63 stock-only and 26 candidate-only names. There are 16,263 matching raw function entries. Seven host parser cases passed using support shims.

Raw bytes were compared without resolving relocations. Runtime behavior, structures and tables remain unverified. The build used a diagnostic symbol table with some provider ownership inferred from original modules. Kbuild warned about missing `./Module.symvers`. CRCs were checked separately against the [reference data](../validation/qcacld3-stock-abi.json). The [local input record](../validation/qcacld3-build-inputs.json) hashes the symbol table and provider modules. Automatic WALT detection also reported that `kernel/sched/walt/walt.c` was absent from the build tree. The WALT query option was supplied explicitly. BTF was omitted without vmlinux.

The [ADB snapshot](../validation/qcacld3-device-readonly.json) was read-only. The userdebug device had both stock-named modules live and `wlan0` up. The system exposed no version or srcversion. The snapshot does not identify the candidate as the live driver. No signing, loading, removal or device writes occurred.

A second build started from a fresh source checkout and resumed after a session interruption. All 19,347 function entries match in raw bytes between builds. Full file hashes differ. The build ID and two string sections differ among 47 allocated sections. String multisets match after source-path normalization. Relocations remain unverified. See the [build comparison](../validation/qcacld3-build-comparison.json) and [second stock comparison](../validation/qcacld3-clean-build.json).

The [comparison](../validation/qcacld3-baseline.json) and [name differences](../validation/qcacld3-function-name-differences.json) guide the next review of relocations, tables, initialization and error paths. Physical testing requires specific authorization and a recovery plan.

## Reprodução local / Local reproduction

Use a dedicated source directory without spaces, a prepared matching kernel build tree, the Android Clang toolchain, GNU Make, Git, kmod, a C compiler and Python 3.11 or newer with pyelftools. The symbol table and original provider modules must be supplied locally. The scripts do not access the phone except for the explicitly invoked read-only collector.

```bash
export SOURCE_DIR=/path/to/new/source
export KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/kernel-output
export ANDROID_CLANG_BIN=/path/to/android-clang/bin
export BASE_SYMVERS=/path/to/diagnostic.symvers
export PROVIDER_DIR=/path/to/original-provider-modules
export STOCK=/path/to/qca_cld3_peach_v2.ko SYMVERS=/path/to/output.symvers
export PATH="$ANDROID_CLANG_BIN:$PATH"

bash tools/fetch_qcacld3_sources.sh "$SOURCE_DIR"
python3 tools/verify_qcacld3_sources.py "$SOURCE_DIR"
python3 tools/test_qcacld3_mac_parser.py "$SOURCE_DIR"

# BASE_SYMVERS is the diagnostic table. PROVIDER_DIR contains the original
# provider .ko files named by prepare_qcacld3_symvers.sh.
BASE_SYMVERS="$BASE_SYMVERS" STOCK="$STOCK" PROVIDER_DIR="$PROVIDER_DIR" \
  OUT="$SYMVERS" bash tools/prepare_qcacld3_symvers.sh
export SOURCE_DIR KERNEL_SOURCE KERNEL_OUT SYMVERS
bash tools/build_qcacld3_review.sh
python3 tools/compare_qcacld3_baseline.py --stock "$STOCK" \
  --candidate "$SOURCE_DIR/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko"
```

The original module and its diagnostic providers are local inputs. No firmware or proprietary binary is included in this review.
