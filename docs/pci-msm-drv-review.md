# pci-msm-drv · Revisão offline / Offline review

## Português

**Candidata compilada, com integração pendente.** O código público OnePlus SM8850 forneceu o controlador PCIe e o suporte MSI. Os 177 nomes de funções e seus bytes brutos coincidem com o módulo original antes da aplicação de relocações. Os 201 CRCs de importação e 16 de exportação conferem. Nome, licença, dependências e aliases coincidem. O `vermagic` difere.

A candidata seleciona explicitamente o cabeçalho público de remoteproc. Duas ocorrências de `DMA_BIT_MASK(64)` foram substituídas por `~0ULL`, a mesma máscara de 64 bits, para evitar um aviso de deslocamento no ambiente local. A verificação de fontes confirma essas alterações e preserva os arquivos originais.

A emulação ARM64 comparou 512 combinações de valor inicial, máscara de limpeza e bits a definir na rotina de escrita mascarada. O resultado e a sequência de registros de acesso coincidiram. O acesso MMIO foi simulado. A comparação normalizada do objeto ainda diverge em relocações e seções de dados. A igualdade integral permanece sem comprovação.

Os provedores locais `pcie-pdc` e `rproc_qcom_common` tiveram três CRCs de importação conferidos diretamente. A atribuição dos demais símbolos aos provedores `clk-qcom`, `crm-v2`, `qcom_ipc_logging` e `pinctrl-msm` é inferida pelas dependências e declarações. Seus CRCs conferem com a tabela de diagnóstico e o módulo original. Os quatro binários desses provedores não estavam disponíveis na coleta local.

Duas compilações limpas produziram o mesmo SHA-256 indicado no registro de reprodução. O compilador difere do usado no kernel local. BTF foi omitido pela ausência de `vmlinux`. PCIe físico, treinamento e recuperação do link, MSI, interrupções, energia, concorrência e aceitação pelo kernel permanecem sem teste. Nada foi assinado, carregado ou instalado. O smartphone não foi acessado.

## English

**Compiled candidate, with integration pending.** Public OnePlus SM8850 code supplied the PCIe controller and MSI support. All 177 function names and their raw bytes match stock before relocations. All 201 import and 16 export CRCs match. Name, license, dependencies and aliases match. `vermagic` differs.

The candidate explicitly selects the public remoteproc header. Two `DMA_BIT_MASK(64)` expressions were replaced with the equivalent 64-bit mask `~0ULL` to avoid a shift warning in the local build. Source verification checks these changes and preserves the originals.

ARM64 emulation compared 512 combinations of initial values, clear masks and set bits in the masked-write routine. Results and access-log sequences matched. MMIO was simulated. Normalized object comparison still differs in relocations and data sections. Full equivalence remains unproven.

The local `pcie-pdc` and `rproc_qcom_common` providers were checked directly for three import CRCs. Ownership of the remaining symbols assigned to `clk-qcom`, `crm-v2`, `qcom_ipc_logging` and `pinctrl-msm` is inferred from dependencies and declarations. Their CRCs match the diagnostic table and stock module. Those four provider binaries were unavailable in the local collection.

Two clean builds produced the same SHA-256 in the reproducibility record. The compiler differs from the local kernel build. BTF was omitted without `vmlinux`. Physical PCIe, link training and recovery, MSI, interrupts, power, concurrency and kernel acceptance remain untested. Nothing was signed, loaded or installed. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-pci-msm/SOURCE.md) · [Código / Code](../drivers/pci-msm-drv/) · [Funções / Functions](../validation/pci-msm-drv-offline-functions.json) · [CRCs](../validation/pci-msm-drv-offline-versions.json) · [Provedores / Providers](../validation/pci-msm-drv-offline-providers.json) · [Emulação / Emulation](../validation/pci-msm-drv-offline-emulation.json) · [Runtime](../validation/pci-msm-drv-offline-runtime.json) · [Reprodução / Reproducibility](../validation/pci-msm-drv-reproducibility.json)

## Reprodução / Reproduction

Execute [build_pci_msm_review.sh](../tools/build_pci_msm_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` definidos. Use uma saída nova e LLVM Android no `PATH`. O Python requer pyelftools e Unicorn. / Set those variables, use a new output directory and put Android LLVM on `PATH`. Python requires pyelftools and Unicorn. The script performs local builds and comparisons only.
