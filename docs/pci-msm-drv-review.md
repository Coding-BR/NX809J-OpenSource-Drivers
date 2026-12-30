# pci-msm-drv · Revisão offline / Offline review

## Português

**Candidata compilada, com integração pendente.** O código público OnePlus SM8850 forneceu o controlador PCIe e o suporte MSI. Os 177 nomes de funções e seus bytes brutos coincidem com o módulo original antes da aplicação de relocações. Os 201 CRCs de importação e 16 de exportação conferem. Nome, licença, dependências e aliases coincidem. O `vermagic` difere.

A candidata seleciona explicitamente o cabeçalho público de remoteproc. Duas ocorrências de `DMA_BIT_MASK(64)` foram substituídas por `~0ULL`, a mesma máscara de 64 bits, para evitar um aviso de deslocamento no ambiente local. A verificação de fontes confirma essas alterações e preserva os arquivos originais.

A emulação ARM64 comparou 512 combinações de valor inicial, máscara de limpeza e bits a definir na rotina de escrita mascarada. O resultado e a sequência de registros de acesso coincidiram. O acesso MMIO foi simulado. A [comparação normalizada revisada](../validation/pci-msm-drv-normalized-runtime.json) passou em 27 verificações de seções de execução. Ela compara funções, referências relativas a símbolos, dados, alternativas, registros de salto e desenrolamento de pilha. O caminho de origem incorporado foi normalizado para o caminho registrado no original. A comparação bruta anterior permanece arquivada.

A [auditoria de CRCs](../validation/pci-msm-drv-source-crc-audit.json) encontrou 192/201 importações com CRCs coincidentes em objetos anteriormente compilados de fontes documentadas. São 188 CRCs do kernel, um do objeto do provedor remoteproc e três da implementação IPC. A atribuição dos três símbolos IPC ao provedor ainda é inferida. Duas importações foram conferidas em provedores originais locais. Sete continuam com atribuição inferida e CRC de diagnóstico. Os provedores locais `pcie-pdc` e `rproc_qcom_common` tiveram três CRCs de importação conferidos diretamente. A atribuição dos demais símbolos aos provedores `clk-qcom`, `crm-v2`, `qcom_ipc_logging` e `pinctrl-msm` é inferida pelas dependências e declarações. Seus CRCs conferem com a tabela de diagnóstico e o módulo original. Os quatro binários desses provedores não estavam disponíveis na coleta local.

Duas novas compilações limpas produziram o mesmo SHA-256 no [registro de reprodução](../validation/pci-msm-drv-normalized-reproducibility.json). O compilador difere do usado no kernel local. BTF foi omitido pela ausência de `vmlinux`. PCIe físico, treinamento e recuperação do link, MSI, interrupções, energia, concorrência e aceitação pelo kernel permanecem sem teste. Nada foi assinado, carregado ou instalado. O smartphone não foi acessado.

## English

**Compiled candidate, with integration pending.** Public OnePlus SM8850 code supplied the PCIe controller and MSI support. All 177 function names and their raw bytes match stock before relocations. All 201 import and 16 export CRCs match. Name, license, dependencies and aliases match. `vermagic` differs.

The candidate explicitly selects the public remoteproc header. Two `DMA_BIT_MASK(64)` expressions were replaced with the equivalent 64-bit mask `~0ULL` to avoid a shift warning in the local build. Source verification checks these changes and preserves the originals.

ARM64 emulation compared 512 combinations of initial values, clear masks and set bits in the masked-write routine. Results and access-log sequences matched. MMIO was simulated. The [revised normalized comparison](../validation/pci-msm-drv-normalized-runtime.json) passed 27 runtime-section checks covering functions, symbol-relative references, data, alternatives, jump records and stack unwinding. Embedded source paths were normalized to the recorded stock paths. The earlier raw comparison is retained.

The [CRC audit](../validation/pci-msm-drv-source-crc-audit.json) found 192/201 imports matching previously source-built objects. These include 188 kernel CRCs, one remoteproc provider-object CRC and three IPC implementation CRCs. IPC provider ownership remains inferred. Two imports were checked against local stock providers. Seven still use inferred ownership and diagnostic CRCs. The local `pcie-pdc` and `rproc_qcom_common` providers were checked directly for three import CRCs. Ownership of the remaining symbols assigned to `clk-qcom`, `crm-v2`, `qcom_ipc_logging` and `pinctrl-msm` is inferred from dependencies and declarations. Their CRCs match the diagnostic table and stock module. Those four provider binaries were unavailable in the local collection.

Two new clean builds produced the same SHA-256 in the [reproducibility record](../validation/pci-msm-drv-normalized-reproducibility.json). The compiler differs from the local kernel build. BTF was omitted without `vmlinux`. Physical PCIe, link training and recovery, MSI, interrupts, power, concurrency and kernel acceptance remain untested. Nothing was signed, loaded or installed. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-pci-msm/SOURCE.md) · [Código / Code](../drivers/pci-msm-drv/) · [Funções / Functions](../validation/pci-msm-drv-offline-functions.json) · [CRCs](../validation/pci-msm-drv-offline-versions.json) · [Provedores / Providers](../validation/pci-msm-drv-offline-providers.json) · [Emulação / Emulation](../validation/pci-msm-drv-offline-emulation.json) · [Runtime anterior / Earlier runtime](../validation/pci-msm-drv-offline-runtime.json) · [Runtime normalizado / Normalized runtime](../validation/pci-msm-drv-normalized-runtime.json) · [CRCs novos / New CRC report](../validation/pci-msm-drv-normalized-versions.json) · [Resumo / Summary](../validation/pci-msm-drv-normalized-candidate.json) · [Reprodução / Reproducibility](../validation/pci-msm-drv-reproducibility.json)

## Reprodução / Reproduction

Execute [build_pci_msm_review.sh](../tools/build_pci_msm_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` definidos. Use uma saída nova e LLVM Android no `PATH`. O Python requer pyelftools e Unicorn. / Set those variables, use a new output directory and put Android LLVM on `PATH`. Python requires pyelftools and Unicorn. The script performs local builds and comparisons only.

A geração de CRCs do kernel neste ensaio usa a tabela do original como entrada de diagnóstico. A comparação de execução e a auditoria de CRCs têm escopos separados. O índice mantém o estado de provedores parciais. / Unverified CRCs use stock values as diagnostic input. Independent source verification remains pending for those imports.

A [sonda de kernel](../tools/build_pci_msm_kernel_crcs.sh) compila 39 objetos de fontes fixadas no [manifesto](../references/nx809j-pci-msm-kernel-probe/sources.json). O objeto remoteproc usa `CONFIG_QCOM_RPROC_COMMON=1` para expor as declarações corretas. A [evidência](../validation/pci-msm-kernel-source-abis.json) registra a configuração e os hashes. A configuração do aparelho e a propriedade dos sete símbolos restantes continuam pendentes de validação independente. / The kernel probe builds 39 pinned source objects. The remoteproc object uses an explicit configuration flag. Device configuration and ownership of the seven inferred symbols remain unverified.
