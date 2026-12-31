# CNSS2 · auditoria de provedores / provider audit

## Português

**Comparação offline aprovada com os 372 CRCs de importação provenientes de fontes compiladas.** A candidata não foi assinada, instalada ou carregada nesta rodada.

| Verificação | Resultado |
|---|---|
| Objetos do kernel | 84 objetos, 224 importações com CRC gerado pelo Kbuild |
| Exportações de módulos | 148 importações de 15 provedores, com CRC e classe de exportação verificados |
| Funções CNSS2 | 511/511 correspondem após normalização, 488/511 em bytes brutos |
| Exportações CNSS2 | 78/78 CRCs coincidem |
| Repetição | Duas compilações produziram arquivos idênticos |

O [manifesto](../references/nx809j-cnss2-source-audit/kernel-objects.json) fixa hashes e URLs das fontes do kernel, inclusive 17 arquivos incluídos pelo objeto `build_utility`. A versão de `kernel/module/version.c` veio do Android Common Kernel, cuja revisão está no manifesto. As demais fontes correspondem à revisão do kernel Nubia indicada nas URLs.

Dos 148 símbolos de módulos, 42 foram conferidos por bytes da função, prefixo KCFI e CRC nas exportações de MHI, PCIe e IPC. Os outros 106 usam 12 provedores reconstruídos pelos procedimentos estritos já registrados no projeto. As exportações de dados incluem verificação dos objetos e relocações. O [relatório por símbolo](../validation/cnss2-source-audit-providers.json) registra o provedor e a evidência usada.

O [resumo](../validation/cnss2-source-audit-summary.json) registra os hashes e as fontes dos provedores. O [comparador de runtime](../validation/cnss2-source-audit-runtime.json) preserva os campos verificados e normaliza referências e diferenças reconhecidas de linhas de diagnóstico. Foram registradas 26 diferenças de linha na tabela BUG e 87 nas etiquetas de alocação. [CRCs](../validation/cnss2-source-audit-versions.json) · [Bytes brutos](../validation/cnss2-source-audit-raw-functions.json).

O SHA-256 da candidata é `7a5747d01e58912a8233695972083d60bca766b707915d2614965f85e585d4c9`. Os CRCs e a ordem das dependências geraram os mesmos bytes da candidata anterior de diagnóstico. A origem dos CRCs agora foi verificada separadamente.

Esta prova é estática. A correspondência dos CRCs do kernel não demonstra que todo o kernel em execução seja idêntico. Aceitação pelo kernel, firmware, DMA, tráfego Wi-Fi, suspensão e recuperação permanecem sem teste físico nesta rodada. A [revisão anterior](cnss2-review.md) descreve a sondagem somente leitura.

### Reprodução offline

Prepare a árvore Kbuild ARM64 do kernel, Clang Android r536225, Python com pyelftools e a pasta local dos módulos originais. Os arquivos e a configuração do kernel devem corresponder aos hashes do manifesto. O [procedimento MHI](mhi-host-source-review.md) gera o MHI e os objetos PCIe. O [procedimento IPC](qcom-ipc-logging-reconstruction.md) descreve a construção do IPC.

Defina as variáveis abaixo com os caminhos locais e escolha uma saída nova para cada execução.

~~~sh
export KERNEL_SOURCE KERNEL_OUT STOCK_DIR TEST_PYTHON
export MHI_KO MHI_REPORT PCI_OBJECT PCI_EXPORT_OBJECT IPC_KO
export OUT="$WORK/cnss2-providers"
bash tools/build_cnss2_providers.sh

export PROVIDER_BUILDS="$OUT/builds"
export OUT="$WORK/cnss2-audit"
bash tools/build_cnss2_source_audit.sh
~~~

`PCI_OBJECT` aponta para `pci-msm-drv.o` e `PCI_EXPORT_OBJECT` para `pci-msm.o` da compilação MHI. `MHI_REPORT` é o relatório `evidence/report.json` dessa compilação. O segundo script recompila os objetos do kernel, confere os provedores e compara duas compilações de CNSS2. Sem `PROVIDER_BUILDS`, usa binários originais para os 106 símbolos ainda não fornecidos pelos três provedores de entrada e registra essa limitação.

## English

**Offline comparison passed with all 372 import CRCs sourced from compiled code.** The candidate was not signed, installed or loaded in this round.

The kernel contributes 224 imports from 84 objects. Fifteen module providers contribute 148 imports. Of those, 42 exports from MHI, PCIe and IPC were checked against function bytes, KCFI prefixes and CRCs. Twelve additional providers were rebuilt using the project’s strict source procedures. Data exports include object and relocation checks.

All 511 named functions match after normalization, with 488 matching in raw bytes. All 78 export CRCs match. Two builds produced identical files. The runtime comparison records 26 BUG-table and 87 allocation-tag line differences. The linked reports and manifest above record the sources, hashes and scope.

The kernel CRC match does not establish identity of the running kernel. Kernel acceptance, firmware, DMA, Wi-Fi traffic, suspend and recovery remain untested on hardware in this round. The offline reproduction commands are above.
