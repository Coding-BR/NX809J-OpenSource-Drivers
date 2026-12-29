# Provedores do kernel · Kernel providers

## Português

O lote compila 52 objetos selecionados do kernel ARM64 em uma pasta isolada. Uma fonte QMI alternativa da OnePlus é compilada separadamente com seu próprio cabeçalho. Os CRCs são calculados pelo `gendwarfksyms` a partir do DWARF dos objetos e comparados às importações dos 305 módulos originais. O inventário exige o SHA-256 de cada módulo. A configuração preparada é registrada no relatório e difere da configuração original em aspectos documentados nas revisões de compilação.

O lote encontrou 700 símbolos usados e 10.375 importações com CRC coincidente em 305 módulos. A fonte QMI alternativa reproduziu 10/10 CRCs que divergiam na árvore local, correspondendo a 103 importações. O cabeçalho alternativo remove o mutex de `struct qmi_txn` e a implementação correspondente também difere. O lote inclui `module_layout`, compartilhado pelos módulos, e o objeto composto do escalonador. A comparação conserva os resultados anteriores em `objects` e registra a seleção em `alternatives`. A candidata Wi-Fi continua parcial.

O relatório registra os CRCs por símbolo e as contagens por módulo. Uma coincidência confirma o CRC produzido neste ambiente. A origem efetivamente vinculada ao kernel do aparelho, o comportamento e a aceitação pelo kernel ainda exigem evidências independentes. Nenhuma alteração foi feita no aparelho.

O [índice dos provedores em módulos](../validation/stock-provider-abi-index.json) identifica 1.894 importações coincidentes em outros módulos originais. Ausência nesse índice pode indicar um símbolo integrado ao kernel ou um provedor ainda não identificado. As categorias e as contagens do lote de kernel são independentes e não devem ser somadas sem conferir os símbolos.

[Fontes e hashes](../references/nx809j-kernel-provider-batch/sources.json) · [QMI alternativo / Alternate QMI](../references/nx809j-qmi-provider/sources.json) · [Comparação do lote](../validation/kernel-provider-batch-abis.json) · [Compilação](../tools/build_kernel_provider_batch.sh) · [Índice de módulos](../tools/audit_stock_provider_abis.py)

## English

The batch builds 52 selected ARM64 kernel objects in an isolated output directory. An alternate OnePlus QMI source is compiled separately with its matching header. `gendwarfksyms` calculates CRCs from object DWARF and compares them with imports from the 305 original modules. The inventory checks each module's SHA-256. The prepared configuration hash is recorded in the report and differs from the original in ways documented in the build reviews.

The batch found 700 used symbols and 10,375 matching imports across 305 modules. The alternate QMI source reproduced 10/10 CRCs that differed in the local tree, covering 103 imports. Its header removes the mutex from `struct qmi_txn` and the matching implementation also differs. The batch includes `module_layout`, shared by the modules, and the scheduler composite object. The report preserves the original results in `objects` and records selection in `alternatives`. The Wi-Fi candidate remains partial.

The report records CRCs by symbol and counts by module. A match establishes the CRC generated in this environment. Actual ownership in the device kernel, behavior and kernel acceptance require independent evidence. No device changes were made.

The [module provider index](../validation/stock-provider-abi-index.json) identifies 1,894 matching imports from other original modules. An absent entry may be built into the kernel or have an unidentified provider. The kernel batch and module index are independent, so counts must be checked for overlap before addition.

## Reproduzir / Reproduce

Prepare a matching ARM64 kernel build directory with Clang r536225 and `CONFIG_GENDWARFKSYMS` support, then run with a new output path. The commands only read the stock modules.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK_MODULES=/path/verified-original-modules OUT=/path/new-batch \
JOBS=6 bash tools/build_kernel_provider_batch.sh
python3 tools/audit_stock_provider_abis.py --modules /path/verified-original-modules \
 --detail qcom_spss.ko --detail qti_pmic_glink.ko --detail smmu_proxy_dlkm.ko \
 --detail qca_cld3_peach_v2.ko --output /path/module-index.json
~~~

[A documentação oficial do Linux / Official Linux documentation](https://docs.kernel.org/kbuild/gendwarfksyms.html) descreve `gendwarfksyms`, as opções de estabilidade e `KBUILD_SYMTYPES=1`.

## Revisão QMI / QMI review

A alternativa OnePlus remove o mutex individual de `struct qmi_txn`. O código correspondente também muda a sincronização das transações e o tratamento de `-ENETRESET`. Os dez CRCs coincidem no ambiente de compilação usado. A semântica de concorrência e a integração com o kernel do aparelho ainda precisam de validação independente.

The OnePlus alternative removes the per-transaction mutex from `struct qmi_txn`. Its implementation also changes transaction synchronization and `-ENETRESET` handling. All ten CRCs match in the tested build environment. Concurrency behavior and integration with the device kernel still need independent validation.

[Implementação / Implementation](../references/nx809j-qmi-provider/qmi_interface.c) · [Cabeçalho / Header](../references/nx809j-qmi-provider/qmi.h)
