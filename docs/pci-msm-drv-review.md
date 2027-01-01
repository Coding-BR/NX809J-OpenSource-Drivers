# pci-msm-drv · Revisão offline / Offline review

## Português

**Candidata compilada, com integração pendente.** O código público OnePlus SM8850 forneceu o controlador PCIe e o suporte MSI. Os 177 nomes de funções e seus bytes brutos coincidem com o módulo original antes da aplicação de relocações. Os 201 CRCs de importação e 16 de exportação conferem. Nome, licença, dependências e aliases coincidem. O `vermagic` difere.

A candidata seleciona explicitamente o cabeçalho público de remoteproc. Duas ocorrências de `DMA_BIT_MASK(64)` foram substituídas por `~0ULL`, a mesma máscara de 64 bits, para evitar um aviso de deslocamento no ambiente local. A verificação de fontes confirma essas alterações e preserva os arquivos originais.

A emulação ARM64 comparou 512 combinações de valor inicial, máscara de limpeza e bits a definir na rotina de escrita mascarada. O resultado e a sequência de registros de acesso coincidiram. O acesso MMIO foi simulado. A [comparação normalizada revisada](../validation/pci-msm-drv-normalized-runtime.json) passou em 27 verificações de seções de execução. Ela compara funções, referências relativas a símbolos, dados, alternativas, registros de salto e desenrolamento de pilha. O caminho de origem incorporado foi normalizado para o caminho registrado no original. A comparação bruta anterior permanece arquivada.

A [auditoria de CRCs](../validation/pci-msm-drv-source-crc-audit.json) encontrou 201/201 importações com CRCs coincidentes em fontes compiladas. São 188 CRCs do kernel, um do objeto remoteproc com configuração explícita, três da implementação IPC, oito de módulos provedores com comparação estrita e um do provedor remoteproc ainda parcial. A atribuição dos três símbolos IPC continua inferida. A associação dos demais provedores usa dependências e exportações coincidentes. O [coletor de provedores](../tools/collect_pci_msm_provider_crcs.py) verifica hashes das fontes, relatórios e binário original. A configuração efetiva do aparelho e a integração permanecem sem validação.

Duas novas compilações limpas produziram o mesmo SHA-256 no [registro de reprodução](../validation/pci-msm-drv-normalized-reproducibility.json). O compilador difere do usado no kernel local. BTF foi omitido pela ausência de `vmlinux`. PCIe físico, treinamento e recuperação do link, MSI, interrupções, energia, concorrência e aceitação pelo kernel permanecem sem teste. Nada foi assinado, carregado ou instalado. O smartphone não foi acessado.

## English

**Compiled candidate, with integration pending.** Public OnePlus SM8850 code supplied the PCIe controller and MSI support. All 177 function names and their raw bytes match stock before relocations. All 201 import and 16 export CRCs match. Name, license, dependencies and aliases match. `vermagic` differs.

The candidate explicitly selects the public remoteproc header. Two `DMA_BIT_MASK(64)` expressions were replaced with the equivalent 64-bit mask `~0ULL` to avoid a shift warning in the local build. Source verification checks these changes and preserves the originals.

ARM64 emulation compared 512 combinations of initial values, clear masks and set bits in the masked-write routine. Results and access-log sequences matched. MMIO was simulated. The [revised normalized comparison](../validation/pci-msm-drv-normalized-runtime.json) passed 27 runtime-section checks covering functions, symbol-relative references, data, alternatives, jump records and stack unwinding. Embedded source paths were normalized to the recorded stock paths. The earlier raw comparison is retained.

The [CRC audit](../validation/pci-msm-drv-source-crc-audit.json) found 201/201 imports matching source-built CRCs. These include 188 kernel CRCs, one remoteproc object built with an explicit configuration flag, three IPC implementation CRCs, eight exports from strictly compared provider modules and one export from the still-partial remoteproc provider. Ownership of the three IPC symbols remains inferred. Other provider associations use dependencies and matching exports. The [provider collector](../tools/collect_pci_msm_provider_crcs.py) checks source, report and stock binary hashes. Device configuration and integration remain unverified.

Two new clean builds produced the same SHA-256 in the [reproducibility record](../validation/pci-msm-drv-normalized-reproducibility.json). The compiler differs from the local kernel build. BTF was omitted without `vmlinux`. Physical PCIe, link training and recovery, MSI, interrupts, power, concurrency and kernel acceptance remain untested. Nothing was signed, loaded or installed. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-pci-msm/SOURCE.md) · [Código / Code](../drivers/pci-msm-drv/) · [Funções / Functions](../validation/pci-msm-drv-offline-functions.json) · [CRCs](../validation/pci-msm-drv-offline-versions.json) · [Provedores / Providers](../validation/pci-msm-drv-offline-providers.json) · [Emulação / Emulation](../validation/pci-msm-drv-offline-emulation.json) · [Runtime anterior / Earlier runtime](../validation/pci-msm-drv-offline-runtime.json) · [Runtime normalizado / Normalized runtime](../validation/pci-msm-drv-normalized-runtime.json) · [CRCs novos / New CRC report](../validation/pci-msm-drv-normalized-versions.json) · [Resumo / Summary](../validation/pci-msm-drv-normalized-candidate.json) · [Reprodução / Reproducibility](../validation/pci-msm-drv-reproducibility.json)

## Reprodução / Reproduction

Execute [build_pci_msm_review.sh](../tools/build_pci_msm_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` definidos. Use uma saída nova e LLVM Android no `PATH`. O Python requer pyelftools e Unicorn. / Set those variables, use a new output directory and put Android LLVM on `PATH`. Python requires pyelftools and Unicorn. The script performs local builds and comparisons only.

A tabela original é usada como entrada de diagnóstico para a compilação. A auditoria compara separadamente todos os CRCs de importação com objetos compilados de fontes documentadas. A comparação de execução e a auditoria de CRCs têm escopos separados. / The stock table is used as diagnostic build input. The audit independently compares all import CRCs with documented source-built objects.

A [sonda de kernel](../tools/build_pci_msm_kernel_crcs.sh) compila 39 objetos de fontes fixadas no [manifesto](../references/nx809j-pci-msm-kernel-probe/sources.json). O objeto remoteproc usa `CONFIG_QCOM_RPROC_COMMON=1` para expor as declarações corretas. A [evidência](../validation/pci-msm-kernel-source-abis.json) registra a configuração e os hashes. Os [provedores adicionais](../validation/pci-msm-provider-source-abis.json) incluem um módulo parcial. / The kernel probe builds 39 pinned source objects. Additional provider evidence includes one partial module. Matching CRCs do not establish hardware equivalence.

## Configuração do aparelho · 01/01/2027 / Device configuration

Com a configuração preparada a partir de `/proc/config.gz`, a [nova auditoria](../validation/pci-msm-device-config-kernel-crcs-20270101.json) gerou 189/189 CRCs de provedores do kernel coincidentes com as importações do original. São 188 símbolos classificados como provedores do kernel e um objeto remoteproc compilado com a opção explícita registrada em [seu manifesto](../references/nx809j-pci-msm-kernel-probe/sources.json). Os outros 12 dos 201 CRCs pertencem a provedores de módulos e IPC. O [CRC SSR](../validation/pci-msm-device-config-rproc-export-20270101.json) foi regenerado do objeto da variante de remoteproc em duas compilações. O provedor completo ainda depende de GLINK parcial. Oito CRCs vêm dos demais provedores de módulos verificados e três atribuições IPC continuam inferidas.

Dois objetos intermediários de `pci-msm-drv` foram idênticos. Os 179/179 símbolos de função coincidiram em bytes brutos antes das relocações, incluindo nomes locais repetidos. A [simulação](../validation/pci-msm-device-config-object-20270101.json) repetiu 512 casos de escrita mascarada. O hash do objeto é `98387a9599176b71171d5c87e713cbbada570f6040d2325fb6ffa1e14e371a2b`. Esses resultados não incluem testes físicos. A lista de proteção foi [gerada pela regra da árvore histórica](kernel-config-device-review.md). Duas [ligações diagnósticas](../validation/pci-msm-device-config-linked-20270101.json) produziram o mesmo módulo. A [comparação normalizada](../validation/pci-msm-device-config-runtime-20270101.json) passou em 27/27 verificações e a [tabela de versões](../validation/pci-msm-device-config-versions-20270101.json) coincidiu em 201/201 importações e 16/16 exportações. O `vermagic` difere, BTF foi omitido sem `vmlinux` e falta o `Module.symvers` completo do kernel. Nada foi assinado ou instalado.

With the device-derived configuration, 189/189 kernel-provider CRCs and the SSR provider export CRC were regenerated. Three IPC ownership assignments remain inferred. Two linked diagnostic modules were identical, 27/27 normalized runtime checks and 512 selected simulated masked-write cases passed. Vermagic differs, BTF was omitted, and the complete kernel symbol table is unavailable. Physical PCIe remains untested.

The CRC build uses `KBUILD_GENDWARFKSYMS_STABLE=1` and `KBUILD_SYMTYPES=1`. Its make invocations omit BTF generation with command-line options while retaining the prepared `.config`. The candidate's existing Makefile explicitly selects the listed Qualcomm options. No CRCs were patched. The source tree and prepared configuration are described in the [kernel configuration review](kernel-config-device-review.md).

## Reproduzir a revisão / Reproduce this review

Prepare the device-derived kernel output as described in [kernel configuration review](kernel-config-device-review.md). Set `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK_MODULES` and `OUT` to absolute paths. Each invocation requires a new output directory. The stock directory must contain the verified inventory. Python needs pyelftools and Unicorn for the object simulation.

```bash
OUT=/path/to/new-crc-review bash tools/build_pci_device_config_crcs.sh
STOCK="$STOCK_MODULES/pci-msm-drv.ko" OUT=/path/to/new-object-review \
  bash tools/build_pci_device_config_object.sh
```

Os scripts executam apenas no computador. A configuração preparada e os hashes dos arquivos são conferidos pelos auditores. / These scripts run on the host only and verify the prepared configuration and source hashes.

The linked review can be reproduced after generating the historical GKI protected-module list.

```bash
OUT=/path/to/new-linked-review bash tools/build_pci_device_config_link.sh
python3 tools/build_pci_rproc_export_review.py --kernel-source "$KERNEL_SOURCE" \
  --kernel-out "$KERNEL_OUT" --stock-pci "$STOCK" \
  --stock-provider "$PROVIDER_DIR/rproc_qcom_common.ko" --output /path/to/new-ssr-review
```

The linked review uses the diagnostic symbol table specified by `SYMVERS`. The recorded table SHA-256 is `a2b130c9f29dace4c5420196a0f23a542ea6ebe9a0755db489ceafaf1ffa8e70`. The original diagnostic table and the remaining inferred ownership do not establish a complete matching kernel build.

## Provedores observados e nova ligação · 01/01/2027 / Observed providers and relink

A leitura de `/proc/kallsyms` confirmou os marcadores de função, exportação e CRC dos [12 símbolos de provedores](../validation/pci-provider-live-ownership-20270101.json). Isso resolve a atribuição dos dez símbolos antes inferidos. Os valores dos CRCs não foram lidos do telefone. A [auditoria cruzada](../validation/pci-provider-source-ownership-20270101.json) compara as importações do original com CRCs gerados de fonte. Três vêm de uma nova compilação IPC com a configuração do aparelho, nove usam as evidências de provedores já registradas, incluindo o provedor remoteproc parcial.

Os dois objetos IPC produziram 20/20 CRCs de exportação coincidentes. Suas seções de execução selecionadas e relocações coincidiram entre compilações com caminhos normalizados. Os objetos completos diferem por metadados de compilação. [Relatório IPC](../validation/pci-ipc-device-config-20270101.json). Duas novas ligações de PCIe produziram o mesmo arquivo, com 201/201 importações, 16/16 exportações e 27/27 verificações normalizadas. [Resultado](../validation/pci-msm-device-config-observed-link-20270101.json). O nome de cada dependência é preservado conforme o original. `vermagic` e BTF continuam pendentes, assim como o provedor remoteproc completo e o teste físico. Não houve assinatura ou instalação.

The live read confirmed function, export and CRC markers for all 12 provider symbols. The ten formerly inferred owners are now observed. CRC values came from source builds and stock import records. Three IPC CRCs were rebuilt with the device configuration. The other nine use recorded provider builds, including the partial remoteproc provider. Two diagnostic links reproduced the same module. No installation was performed.

### Reprodução adicional / Additional reproduction

Com as ferramentas Android e Python do projeto preparadas, use uma saída nova. O script só compila no computador. / With the project toolchain and Python environment prepared, use a new output directory.

~~~sh
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
STOCK_PCI="$STOCK_DIR/pci-msm-drv.ko" \
STOCK_LOGGING="$STOCK_DIR/qcom_ipc_logging.ko" OUT="$NEW_IPC_DIR" \
  bash tools/build_pci_ipc_device_audit.sh
python3 tools/audit_pci_provider_ownership.py \
  --stock "$STOCK_DIR/pci-msm-drv.ko" --output "$NEW_OWNERSHIP_JSON"
~~~

A coleta opcional de marcadores por ADB é somente leitura e omite endereços. / Optional ADB ownership collection is read-only and omits addresses.

~~~sh
python3 tools/collect_pci_provider_ownership.py --adb "$ADB" > "$NEW_LIVE_JSON"
~~~
