# Registro de drivers e fontes / Driver and source log

## 2027-01-02 · msm-eva · tabelas privadas

[Cinco compilações isoladas](../validation/msm-eva-private-tables-20270102.json) mantiveram os bytes das funções da unidade de núcleo. O CRC de `msm_cvp_open` permanece divergente em todos os ensaios. A candidata principal continua inalterada. / Five isolated builds preserved core function bytes. The export CRC still differs in every trial. No installation.


## 2027-01-02 · mem_buf · CRC recuperado

[A revisão](mem-buf-offline-review.md) separou a definição privada de `mem_buf_vmperm`. Os seis CRCs de exportação, 123 de importação, 39 funções e os identificadores KCFI coincidiram. Dois builds produziram o mesmo arquivo. Uma cópia foi assinada e verificada localmente. O [par de imagens](../validation/mem-buf-boot-trial-20270102.json) passou na verificação AVB com a chave pública da raiz atual. Os backups locais tiveram os hashes reconferidos. TWRP e autorização específica continuam pendentes. Nenhuma gravação. / Two byte-identical builds passed the recorded offline comparisons. The signed module and AVB image pair were verified locally. TWRP access and specific authorization remain pending. No device write.

[A coleta somente de leitura](../validation/mem-buf-live-readonly-20270102.json) confirmou os três Build IDs originais e a integridade das cópias locais. O acesso atual ao TWRP permanece sem verificação. / Read-only collection matched the three stock Build IDs and local backups. Current TWRP access remains unverified.


## 2027-01-02 · consumidores GLINK debug

[PMIC debug e battery debug](qti-glink-debug-source-chain-review.md) reproduziram 12/12 e 21/21 funções em dois builds idênticos por módulo. Os CRCs vêm do PMIC recompilado. O CRC de registro ainda diverge do original. Sem instalação. / Both normalized runtimes match. The registration CRC still differs. No installation.

## 2027-01-02 · QTI GLINK ADC e PMIC · ligação de fontes

[A cadeia](qti-glink-adc-source-chain-review.md) reproduziu 8/8 funções do ADC, runtime normalizado e 14 casos simulados. Dois builds idênticos. O CRC de registro do PMIC ainda difere do original e os provedores transitivos permanecem parciais. Sem instalação. / Two builds matched. The PMIC registration CRC still differs and transitive providers remain partial. No installation.

## 2027-01-02 · qti_pmic_glink · comportamento ARM64

[Registro, envio e remoção](qti-pmic-glink-reconstruction.md#registro-envio-e-remoção--registration-write-and-unregister) coincidiram em 11.144 cenários simulados. O CRC de registro permanece divergente. Sem instalação. / The modeled paths matched in 11,144 cases. The registration CRC remains different. No installation.

## 2027-01-02 · qti_pmic_glink · KCFI

[Dois objetos idênticos](qti-pmic-glink-reconstruction.md#prefixos-kcfi--comparação-de-objetos--object-comparison) reproduziram 14/14 prefixos KCFI. Dois de três CRCs de exportação coincidem. O CRC de registro permanece divergente. Sem ligação ou instalação nesta revisão. / Two identical objects match 14/14 KCFI prefixes. The registration CRC remains different. No module was linked or installed in this review.

## 2027-01-02 · ipam · diagnóstico de fonte

[A compilação](ipam-source-review.md) reproduziu 891 nomes de funções em bytes brutos e 291/293 nomes de exportação. Duas compilações idênticas. Os dois exports WDI recuperados em diagnóstico coincidem em CRC e KCFI. O CRC do módulo completo e o comportamento seguem pendentes. Nenhum módulo foi instalado. / Two builds matched each other. CRCs and behavior remain unverified.

## 2027-01-02 · ipanetm · revisão de fontes

[Três revisões públicas](ipanetm-source-review.md) foram compiladas duas vezes. SM8650 e SM8750 mantêm diferenças nos offsets de log de `ipa3_context`. A revisão Redwood inclui chamadas adicionais. Nenhum módulo foi ligado ou instalado. / Three public revisions were built twice. Log offsets still differ. No module was linked or installed.

## 2027-01-01 · FastRPC · configuração do aparelho

[A revisão](frpc-adsprpc-offline-review.md) reproduziu 184 CRCs de importação, três exportações e duas compilações idênticas. Treze testes ARM64 passaram em simulação. A espera ainda difere em tamanho e o runtime completo diverge. Sem instalação.

Thirteen modeled tests passed. Full runtime equivalence remains pending.

## 2027-01-01 · provedores EVA no aparelho / live providers

[A consulta somente de leitura](eva-live-provider-status.md) confirmou IDs originais de LLCC, Gunyah msgq e EVA. O MMRM apresentou a srcversion da fonte candidata. O inventário anterior localiza LLCC e msgq em vendor_boot e MMRM em duas partições. Nenhuma instalação ocorreu.

Read-only identity evidence and historical partition locations are recorded in the linked report.

## 2027-01-01 · msm-eva · configuração do aparelho

[A revisão](msm-eva-offline-review.md) reproduziu 252 CRCs de importação e 491 corpos de função em duas compilações idênticas. A exportação `msm_cvp_open` continua divergente. O runtime integral permanece diferente. Outros 52 cenários iniciais, 24 de limite e falha de alocação e 24 de abertura bem-sucedida em ARM64 coincidiram com serviços simulados. Sem instalação.

The export mismatch remains after the device-config build.

## 2027-01-01 · origem do vermagic / vermagic provenance

[A função histórica](module-vermagic-provenance.md) coincidiu nos três pares quando chamada com CRCs e rejeitou flags alteradas. A implementação exata do aparelho e a origem do build OEM permanecem sem confirmação. Nenhum módulo foi carregado.

The historical comparison passed with CRCs. The running kernel implementation remains unverified.

## 2027-01-01 · gh_msgq · configuração do aparelho

[Dois builds idênticos](gh-msgq-offline-review.md) coincidiram nos 24 CRCs de importação, sete exportações, 13 funções e 12 marcas KCFI. O `vermagic` difere. Sem instalação nesta rodada.

Both builds matched each other. Physical communication remains untested.

## 2027-01-01 · LLCC e MMRM · configuração do aparelho

[LLCC e MMRM](llcc-mmrm-device-config-review.md) coincidiram nos 27 e 44 CRCs de importação, nas exportações e nas funções comparadas. Duas compilações de cada módulo produziram arquivos idênticos após mapear caminhos. O `vermagic` difere. Sem assinatura ou instalação nesta rodada.

Both candidates reproduced byte-for-byte across two builds. Physical validation remains pending.

## 2027-01-01 · zte_tpd · estados do protocolo / protocol states

[1.200 cenários](../validation/zte-tpd-protocol-state-20270101/) passaram após corrigir recalibração e a leitura do bit de IRQ. A bateria soma 659.620 verificações em 150 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. Sem instalação.

All 1,200 modeled protocol-state cases passed. Physical behavior remains unverified.

## 2027-01-01 · zte_tpd · BBAT

[432 cenários](../validation/zte-tpd-bbat-20270101/) passaram após corrigir o tipo do callback. A bateria soma 658.420 verificações em 149 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. Sem instalação.

All 432 modeled BBAT cases passed. The candidate remains partial and uninstalled.

## 2027-01-01 · zte_tpd · ciclo de autoteste / self-test lifecycle

[1.728 cenários](../validation/zte-tpd-self-test-io-20270101/self-test-io.json) de leitura e escrita coincidiram com alocação e liberação simuladas. A bateria soma 657.988 verificações em 148 suítes. Sem alteração da candidata ou instalação.

The modeled self-test lifecycle matched in 1,728 cases. No candidate change or installation.

## 2027-01-01 · zte_tpd · informações e headset / module information and headset

[72 cenários de escrita e 2.304 de informações](../validation/zte-tpd-info-headset-20270101/) passaram após corrigir os callbacks e o tratamento do limite de formatação. A bateria soma 656.260 verificações em 147 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. Sem instalação.

The modeled tests passed after correcting callback types and formatting-bound behavior. The candidate remains partial and uninstalled.

## 2027-01-01 · zte_tpd · caneta, headset e suspensão / pen, headset and suspend

[1.215 cenários](../validation/zte-tpd-state-reads-20270101/) passaram após corrigir 270 divergências de tipo. A bateria soma 653.884 verificações em 145 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. Sem instalação.

All 1,215 modeled reader scenarios passed. The candidate remains partial and uninstalled.

## 2027-01-01 · zte_tpd · leitores de capa, luva e dobra / cover, glove and fold readers

[648 cenários](../validation/zte-tpd-cover-reads-20270101/) passaram após corrigir 144 divergências de tipo. A bateria soma 652.669 verificações em 144 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. A [consulta ao aparelho](../validation/zte-tpd-live-identity-20270101.json) confirmou o original carregado. Sem instalação.

All 648 modeled reader scenarios passed. Read-only inspection confirmed the stock module is loaded. The candidate remains partial and uninstalled.

## 2027-01-01 · zte_tpd · capa, luva e dobra / cover, glove and fold

Os escritores agora usam o tipo declarado e normalizam entradas não nulas. [84 cenários](../validation/zte-tpd-cover-writes-20270101/) passaram após corrigir 24 divergências. A bateria soma 652.021 verificações em 143 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. Sem instalação.

All 84 modeled scenarios passed after correcting 24 differences. Two builds matched. The candidate remains partial and uninstalled.

## 2027-01-01 · zte_tpd · eventos UFP / UFP events

[256 cenários](../validation/zte-tpd-shared-gesture-20270101/ufp-events.json) passaram com notificações, conclusão e trabalho adiado simulados. A bateria soma 651.937 verificações em 142 suítes. Sem instalação.

256 scenarios passed with modeled notifications, completion and delayed work. No installation.

## 2027-01-01 · zte_tpd · estado compartilhado / shared state

Indicadores, conclusão e retomada passaram a usar a estrutura compartilhada do original. Três testes passaram em 220 cenários após corrigir também a normalização do bloqueio de dedo. A bateria soma 651.681 verificações em 141 suítes. Dois builds coincidiram, com compilação estrita limpa. A candidata continua parcial e não foi instalada. [Relatório](zte-tpd-reconstruction.md) · [Evidências](../validation/zte-tpd-shared-gesture-20270101/).

Shared flags, completion and resume now use the stock-aligned structure. Three modeled tests passed 220 scenarios. The candidate remains partial and uninstalled.

## 2027-01-01 · BAM DMA · identidade em execução / running identity

A [coleta de leitura](../validation/bam-dma-descriptor-20270101/live-identity.json) confirmou o módulo assinado do ensaio anterior em execução. A [comparação](../validation/bam-dma-descriptor-20270101/previous-equivalence.json) encontrou seções de execução, 33 funções, 27 prefixos KCFI e versões coincidentes com a nova compilação. O `vermagic` e o Build ID diferem. Sem gravação ou teste físico.

Read-only collection confirmed the previous signed trial in use. Runtime sections, 33 functions, 27 KCFI prefixes and versions matched the new build. Vermagic and Build ID differ. No write or physical test.

## 2027-01-01 · BAM DMA · filas / queues

[360 cenários](../validation/bam-dma-descriptor-20270101/issue.json) de filas pendentes passaram com energia e registradores simulados. Sem instalação.

360 pending-queue scenarios passed with modeled power and registers. No installation.


## 2027-01-01 · BAM DMA · alocação e preparação / allocation and preparation

[48 cenários de alocação e 960 de preparação](../validation/bam-dma-descriptor-20270101/prep.json) passaram com serviços simulados. As verificações incluem divisão de blocos e callbacks. Os [27 prefixos KCFI](../validation/bam-dma-descriptor-20270101/kcfi.json) coincidem. Sem instalação.

48 allocation and 960 preparation scenarios passed with modeled services. Checks include chunk splitting and callbacks. All 27 identifiable KCFI prefixes match. No installation.


## 2027-01-01 · BAM DMA · descritores / descriptors

Duas compilações independentes coincidiram. A comparação passou em 5.088 cenários de controle e 4.992 de descritores, com 59 constantes de layout verificadas. O teste usa serviços de hardware simulados. Não houve instalação nesta revisão. [Relatório](bam-dma-reconstruction.md) · [Resultados](../validation/bam-dma-descriptor-20270101/descriptors.json).

Two independent builds matched. The comparison passed 5,088 control and 4,992 descriptor scenarios with 59 verified layout constants. Hardware services were modeled. No installation in this review.

## 2027-01-01 · FastRPC · fontes públicas / public sources

[Cinco revisões](../references/nx809j-fastrpc-source-review/wait-source-review-20270101.json) foram revisadas. Nenhuma foi incorporada. Duas execuções da experiência com três variantes de controle não resolveram a diferença de tamanho da espera. Sem instalação.

Five revisions were reviewed. Two experiment runs did not resolve the wait size difference. No source was incorporated or installed.


## 2027-01-01 · FastRPC · transições da espera / wait transitions

[11.250 cenários](../validation/fastrpc-adsprpc-create-20270101/wait-interleavings.json) coincidiram com mudanças de estado nos limites dos bloqueios. [81 entradas de salto](../validation/fastrpc-adsprpc-create-20270101/jump-labels.json) coincidiram após identificar os dois pontos móveis pelos rótulos de rastreamento. Três mutações foram detectadas. A função ainda difere em bytes. Sem instalação.

The modeled transitions and normalized jump entries matched. Full runtime equivalence remains unproven. No installation.


## 2027-01-01 · zte_tpd · partição de jogo / game partition

O callback passou a usar o tipo declarado. [12 cenários](../validation/zte-tpd-game-partition-write.json) passaram com cópia e formatação simuladas. A bateria soma 651.461 verificações em 138 suítes. Dois builds coincidiram e a compilação estrita não reportou diagnósticos. Sem instalação. [Relatório](zte-tpd-reconstruction.md).

The callback now uses its declared type. Full equivalence remains unverified. No installation.


## 2027-01-01 · zte_tpd · escritores de gestos / gesture writers

Seis tipos de callback foram corrigidos. Três escritores agora normalizam entradas não nulas para 1. [216 cenários](../validation/zte-tpd-gesture-writes.json) passaram. A bateria completa soma 651.449 verificações em 137 suítes, com dois builds idênticos e compilação estrita sem diagnósticos. A candidata permanece parcial e sem instalação. [Relatório](zte-tpd-reconstruction.md).

Six callback types were corrected. Three writers now normalize nonzero inputs to 1. Full equivalence remains unverified. No installation.


## 2027-01-01 · FastRPC · inicialização e encerramento / initialization and shutdown

Passaram 216 cenários simulados. Em um bucket com quatro domínios, ambos deixaram três entradas no modelo. O comportamento do alocador real segue pendente. Sem instalação. [Teste](../validation/fastrpc-adsprpc-create-20270101/init-exit-arm64.json).

216 modeled scenarios matched. With four domains in one bucket, both left three entries in the model. Real allocator behavior remains untested. No installation.

## 2027-01-01 · FastRPC · rastreamento e referências / tracing and references

A espera passou em 16.200 cenários com rastreamento emulado. A auditoria reconheceu 224 corpos após comparar dados somente leitura e relocações. A espera ainda difere em bytes. Sem instalação. [Rastreamento](../validation/fastrpc-adsprpc-create-20270101/trace-wait-arm64.json) · [Auditoria](../validation/fastrpc-adsprpc-create-20270101/functions-reviewed-regions.json).

Wait passed 16,200 scenarios with tracing emulated. The audit matched 224 bodies after comparing read-only data and relocations. Wait still differs in bytes. No installation.

## 2027-01-01 · FastRPC · conexão integrada / integrated attach

A conexão e a seleção de sessão coincidiram em 20.736 cenários com serviços simulados. Sem instalação. [Teste](../validation/fastrpc-adsprpc-create-20270101/attach-session-arm64.json).

Attach and session selection matched in 20,736 scenarios with modeled services. No installation.

## 2027-01-01 · FastRPC · KCFI

Coincidem 171 prefixos KCFI e seis IDs absolutos de tipo. A execução de chamadas indiretas permanece sem teste. [Relatório](../validation/fastrpc-adsprpc-create-20270101/kcfi-typeids.json).

171 KCFI prefixes and six absolute type IDs match. Runtime indirect calls remain untested.

## 2027-01-01 · FastRPC · seleção de sessão / session selection

A seleção de sessões e a contagem de uso coincidiram em 28.976 cenários ARM64. Bloqueios e contexto de VM foram simulados. Sem instalação. [Teste](../validation/fastrpc-adsprpc-create-20270101/session-arm64.json).

Session selection and use counts matched in 28,976 ARM64 scenarios. Locks and VM context were modeled. No installation.

## 2027-01-01 · FastRPC · informações de CPU / CPU information

A sequência de envio na conexão raiz coincidiu em 64 cenários simulados. Sem instalação. [Teste](../validation/fastrpc-adsprpc-create-20270101/cpuinfo-arm64.json).

Root-attach dispatch matched in 64 simulated scenarios. No installation.

## 2027-01-01 · FastRPC · conexão de sensores / sensor attach

A rotina de conexão e a busca de domínio coincidiram em 1.600 cenários ARM64. Sessão, DSP e debugfs foram simulados. Sem instalação. [Teste](../validation/fastrpc-adsprpc-create-20270101/attach-arm64.json).

Attach and domain lookup matched in 1,600 ARM64 scenarios. Session, DSP and debugfs were modeled. No installation.

## 2027-01-01 · FastRPC · criação do dispositivo / device creation

O estado após falha de alocação foi alinhado ao original. Passaram 60 cenários de criação e 22.400 de espera simulada, além das baterias anteriores. Quatro builds produziram o mesmo hash. A função de espera e seções do runtime ainda diferem. Sem instalação. [Relatório](frpc-adsprpc-offline-review.md) · [Criação](../validation/fastrpc-adsprpc-create-20270101/create-arm64.json).

Allocation-failure state now matches stock. 60 creation and 22,400 wait scenarios passed in simulation, along with earlier tests. Four builds produced the same hash. The wait function and runtime sections still differ. No installation.

## 2027-01-01 · zte_tpd · agendamento e falhas / scheduling and failures

A ordem de UFP, fila, zlog e trabalhos atrasados foi corrigida. Quatro combinações foram testadas, com duas diferenças de limpeza intencionais. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. A bateria soma 643.721 verificações em 130 suítes. Sem instalação. [Teste](../validation/zte-tpd-probe-tail.json).

UFP, workqueue, zlog and delayed-work ordering was corrected. Four combinations were tested, with two intentional cleanup differences. Two builds matched and strict compilation passed. The suite totals 643,721 checks across 130 suites. No installation.

## 2027-01-01 · zte_tpd · configuração e recursos / configuration and resources

A configuração passou em 264 cenários. A revisão de recursos encontrou 20 diferenças de vida útil de `fw_kobj` em 120 cenários. A candidata limpa o ponteiro após liberar a referência e o original o conserva. A diferença segue documentada. Sem instalação. [Configuração](../validation/zte-tpd-probe-dt.json) · [Recursos](../validation/zte-tpd-probe-resources.json).

Configuration passed 264 scenarios. Resource review found 20 `fw_kobj` lifetime differences across 120 scenarios. The candidate clears the pointer after releasing the reference while stock retains it. The difference is documented. No installation.

## 2027-01-01 · zte_tpd · entrada de plataforma / platform entry

A entrada foi corrigida após comparar a sequência original de registro e consulta de propriedades. Dez cenários simulados passaram. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. A bateria soma 643.333 verificações em 127 suítes. Sem instalação. [Evidência](../references/nx809j-zte-tpd/platform-probe-evidence.md).

The entry was corrected after comparing stock registration and property lookup. Ten simulated scenarios passed. Two builds matched and strict compilation passed. The suite totals 643,333 checks across 127 suites. No installation.

## 2027-01-01 · FastRPC · dependências e capacidades / dependencies and capabilities

Cinco proprietários de símbolos foram corrigidos. As dependências, os 184 CRCs e as três exportações coincidem. Duas compilações idênticas e 1.296 consultas simuladas passaram. Duas funções e partes do runtime seguem pendentes. Sem instalação. [Relatório](frpc-adsprpc-offline-review.md).

Five symbol owners were corrected. Dependencies, 184 CRCs and three exports match. Two builds and 1,296 simulated queries passed. Two functions and runtime sections remain unresolved. No installation.

## 2027-01-01 · zte_tpd · leitura de flash / flash reads

A leitura em blocos passou em 17.496 cenários simulados. A auditoria soma 643.323 verificações em 126 suítes. Sem alteração da candidata ou instalação. [Comparação](../validation/zte-tpd-flash-chunks.json).

Chunked reads passed 17,496 simulated scenarios. The audit totals 643,323 checks across 126 suites. No candidate changes or installation.


## 2027-01-01 · zte_tpd · contatos ativos / active contacts

A decodificação passou em 11.760 cenários sintéticos, incluindo 9.408 casos de limite e truncamento. A auditoria soma 625.827 verificações em 125 suítes. Sem alteração da candidata ou instalação. [Relatório](zte-tpd-reconstruction.md).

Active-contact decoding passed 11,760 synthetic scenarios, including 9,408 boundary and truncation cases. The audit totals 625,827 checks across 125 suites. The candidate was unchanged and uninstalled.


## 2027-01-01 · zte_tpd · callbacks CFI

A correção de CFI elevou o parser de 280/560 para 560/560 cenários e os demais callbacks de 258/408 para 408/408. A bateria completa passou em 614.067 verificações, com dois builds idênticos e compilação estrita sem diagnósticos. Sem instalação. [Relatório](zte-tpd-reconstruction.md) · [Fontes](../references/nx809j-zte-tpd/cfi-evidence.md).

CFI fixes improved parser coverage from 280/560 to 560/560 and other callbacks from 258/408 to 408/408. All 614,067 checks passed, with identical builds and no strict diagnostics. No installation.


## 2027-01-01 · zte_tpd · limites de captura / capture bounds

Os 576 cenários de captura e saídas antecipadas coincidiram. A bateria soma 613.099 verificações em 122 suítes. Sem alteração da candidata ou instalação. [Relatório](zte-tpd-reconstruction.md)

576 capture and early-exit scenarios matched. The suite contains 613,099 checks across 122 suites. No candidate changes or installation.

## 2027-01-01 · zte_tpd · eventos de toque / touch events

A notificação de espera foi corrigida após 2.560 divergências. Os 5.120 eventos e 53.064 cenários de decodificação passaram. A bateria soma 612.523 verificações em 121 suítes. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. Sem instalação. [Relatório](zte-tpd-reconstruction.md)

The wait notification was corrected after 2,560 differences. All 5,120 event and 53,064 decoding scenarios passed. Two builds matched and strict compilation passed. No installation.

## 2027-01-01 · zte_tpd · buffers e fila / buffers and queue

Buffers de aplicação e fila passaram em 10.496 comparações simuladas. A bateria soma 554.339 verificações em 119 suítes. A compilação estrita terminou sem diagnósticos e dois builds coincidiram. A equivalência integral segue pendente. Sem instalação. [Relatório](zte-tpd-reconstruction.md)

Application buffers and queue passed 10,496 simulated comparisons. Strict compilation completed without diagnostics and two builds matched. Full equivalence remains pending. No installation.

## 2027-01-01 · zte_tpd · envio / send

O buffer tipado passou em 216 comparações simuladas. A bateria soma 543.843 verificações em 117 suítes. Restam 31 diagnósticos em um arquivo. Dois builds coincidiram. Sem instalação. [Relatório](zte-tpd-reconstruction.md)

The typed buffer passed 216 simulated comparisons. Two builds matched. 31 diagnostics remain in one file. No installation.


## 2027-01-01 · zte_tpd · espera e limpeza / wait and clear

As esperas e a limpeza tipadas passaram em 115 comparações. A bateria soma 543.627 verificações em 116 suítes. Restam 33 diagnósticos em um arquivo. Dois builds coincidiram. Sem instalação. [Relatório](zte-tpd-reconstruction.md)

Typed waits and clearing passed 115 comparisons. The suite contains 543,627 checks across 116 suites. 33 diagnostics remain in one file. Two builds matched. No installation.


## 2027-01-01 · zte_tpd · fila de relatórios / report FIFO

A fila tipada passou em 6.490 comparações. A candidata libera o nó em caso de falha de alocação dos dados. A bateria soma 543.512 verificações em 114 suítes. Restam 40 diagnósticos em um arquivo. Dois builds coincidiram. Sem instalação. [Relatório](zte-tpd-reconstruction.md)

The typed report FIFO passed 6,490 comparisons. The candidate frees the node on data allocation failure. The suite contains 543,512 checks across 114 suites. 40 diagnostics remain in one file. Two builds matched. No installation.


## 2027-01-01 · zte_tpd

Diagnóstico de toque e armazenamento dos bloqueios revisados. 537.022 verificações em 113 suítes, dois builds idênticos e 59 diagnósticos em dois arquivos. A candidata não foi instalada. A última consulta ADB não encontrou o telefone. [Relatório](zte-tpd-reconstruction.md) · [Consulta ADB](../validation/zte-tpd-adb-unavailable.json)

Touch diagnostics and mutex storage reviewed. 537,022 checks across 113 suites, two identical builds and 59 diagnostics in two files. No candidate installation. The latest ADB check found no phone.

**01/01/2027 ·** [zte_tpd](zte-tpd-reconstruction.md). Preservação da configuração passou em 6.180 comparações simuladas e sete verificações de segurança. O caminho de falha libera ambos os bloqueios. Restam 72 diagnósticos em 4 arquivos. Sem instalação. / Configuration preservation passed 6,180 simulated comparisons and seven safety checks. No installation.

**01/01/2027 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura de firmware e seleção de atualização passaram em 7.835 comparações simuladas e nove guardas. Restam 77 diagnósticos em 5 arquivos. Sem instalação. / Firmware parsing and update selection passed 7,835 simulated comparisons and nine guards. No installation.

**01/01/2027 ·** [zte_tpd](zte-tpd-reconstruction.md). TRX, imagem, ruído e limites passaram em 9.152 comparações simuladas. Restam 77 diagnósticos em 5 arquivos. Sem instalação. / TRX, image, noise and bounds passed 9,152 simulated comparisons. No installation.

**01/01/2027 ·** [zte_tpd](zte-tpd-reconstruction.md). Autoteste e preparação de firmware passaram em 640 cenários simulados, com 24 diferenças de segurança documentadas. Restam 85 diagnósticos em 8 arquivos. Sem instalação. / Self-test and firmware staging passed 640 simulated scenarios, with 24 documented safety differences. No installation.

**01/01/2027 ·** [zte_tpd](zte-tpd-reconstruction.md). Registro, leitura, escrita e eventos passaram em 388 comparações simuladas. Restam 85 diagnósticos em 10 arquivos. O original segue ativo na consulta somente de leitura. / Registration, I/O and events passed 388 simulated comparisons. The original remains active in the read-only check.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Abertura, fechamento e remoção passaram em 3.520 comparações simuladas. Restam 89 diagnósticos em 12 arquivos. Sem instalação. / Open, release and removal passed 3,520 simulated comparisons. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura e despacho TCM v1 passaram em 3.190 cenários simulados, com 51 diferenças de segurança documentadas. Restam 96 diagnósticos em 15 arquivos. Sem instalação. / TCM v1 reading and dispatch passed 3,190 simulated scenarios, with 51 documented safety differences. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Crescimento do buffer TCM passou em 850 comparações simuladas. Restam 117 diagnósticos em 16 arquivos. Sem instalação. / TCM buffer growth passed 850 simulated comparisons. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Descarte TCM passou em 834 comparações simuladas. Restam 122 diagnósticos em 16 arquivos. Sem instalação. / TCM discard passed 834 simulated comparisons. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Cabeçalho de leitura TCM passou em 816 comparações simuladas e uma proteção. Restam 127 diagnósticos em 16 arquivos. Sem instalação. / TCM read header passed 816 simulated comparisons and one guard. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Escrita TCM passou em 395 comparações simuladas e cinco proteções. Foi identificado um acesso além da capacidade declarada no original em emulação. Restam 131 diagnósticos em 16 arquivos. Sem instalação. / TCM writing passed 395 simulated comparisons and five guard checks. An emulated stock store exceeded declared capacity. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Envio TCM passou em 2.304 comparações simuladas e três guardas. Restam 136 diagnósticos em 17 arquivos. Sem instalação. / TCM sending passed 2,304 simulated comparisons and three guard checks. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitores CS e MTP passaram em 1.740 comparações simuladas. Restam 140 diagnósticos em 18 arquivos. Sem leitura física ou instalação. / CS and MTP readers passed 1,740 simulated comparisons. No physical read or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Despacho de áreas passou em 1.426 comparações simuladas. Restam 148 diagnósticos em 20 arquivos. Sem leitura física ou instalação. / Area dispatch passed 1,426 simulated comparisons. No physical read or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura CS passou em 286 comparações simuladas. Restam 165 diagnósticos em 21 arquivos. Sem leitura física ou instalação. / CS read passed 286 simulated comparisons. No physical read or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura MTP passou em 3.076 comparações simuladas. Restam 180 diagnósticos em 22 arquivos. Sem leitura física ou instalação. / MTP read passed 3,076 simulated comparisons. No physical read or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura por endereço passou em 3.650 comparações simuladas. Restam 186 diagnósticos em 23 arquivos. Sem acesso físico à flash ou instalação. / Address read passed 3,650 simulated comparisons. No physical flash access or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Atualização de bloco passou em 774 comparações simuladas. Restam 194 diagnósticos em 24 arquivos. Sem escrita física ou instalação. / Block update passed 774 simulated comparisons. No physical write or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura de boot passou em 1.922 comparações emuladas. Restam 210 diagnósticos em 25 arquivos. Sem instalação. / Boot read passed 1,922 emulated comparisons. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Escrita flash passou em 3.243 comparações emuladas. Restam 215 diagnósticos em 26 arquivos. Sem escrita física ou instalação. / Flash write passed 3,243 emulated comparisons. No physical write or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Seleção de blocos passou em 12.674 comparações emuladas. Restam 220 diagnósticos em 27 arquivos. Sem instalação. / Block eligibility passed 12,674 emulated comparisons. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). CS passou em 773 comparações simuladas. Nove chamadores flash tipados. Restam 220 diagnósticos em 27 arquivos. Sem instalação. / CS passed 773 simulated comparisons. Nine flash callers typed. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Coordenação de firmware passou em 966 comparações simuladas. Oito de nove chamadores flash tipados. Restam 226 diagnósticos em 28 arquivos. Sem instalação. / Firmware sequencing passed 966 simulated comparisons. Eight of nine flash callers typed. No installation.


**31/12/2026 ·** [mem_buf](mem-buf-offline-review.md). 39/39 funções e 123/123 CRCs de importação coincidem. Um CRC de exportação de `prepare_altmap` diverge. Revisão parcial, sem instalação. / 39/39 functions and 123/123 import CRCs match. One `prepare_altmap` export CRC differs. Partial review, no installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Lockdown passou em 775 comparações simuladas. Sete de nove chamadores flash tipados. Restam 230 diagnósticos em 29 arquivos. Sem operação física ou instalação. / Lockdown passed 775 simulated comparisons. Seven of nine flash callers typed. No physical operation or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Atualização MTP passou em 582 comparações simuladas. Seis de nove chamadores flash tipados. Restam 239 diagnósticos em 30 arquivos. Sem escrita física ou instalação. / MTP update passed 582 simulated comparisons. Six of nine flash callers typed. No physical write or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Apagamento MTP passou em 3.459 comparações simuladas. Cinco de nove chamadores flash tipados. Restam 245 diagnósticos em 31 arquivos. Sem apagamento físico ou instalação. / MTP erase passed 3,459 simulated comparisons. Five of nine flash callers typed. No physical erase or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Despacho flash passou em 386 comparações de caminhos selecionados. Quatro de nove chamadores tipados. Restam 248 diagnósticos em 32 arquivos. Sem instalação. / Flash dispatch passed 386 selected-path comparisons. Four of nine callers typed. No installation.
**31/12/2026 ·** [qcom_iommu_debug](qcom-iommu-debug-offline-review.md). 36/36 funções e 83/83 CRCs diretos coincidiram. Duas compilações coincidiram no runtime normalizado. Sem instalação. / All 36 functions and 83 direct CRCs matched. Two builds matched in normalized runtime. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitores CS e MTP passaram em 2.600 comparações. Três de nove chamadores flash tipados. Restam 249 diagnósticos em 32 arquivos. Sem instalação. / CS and MTP readers passed 2,600 comparisons. Three of nine flash callers typed. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Primeiro chamador flash tipado passou em 3.650 comparações. Oito chamadores pendentes. Restam 251 diagnósticos em 32 arquivos. Sem instalação. / First typed flash caller passed 3,650 comparisons. Eight callers remain. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Seleção do painel passou em 159 comparações. Restam 252 diagnósticos em 32 arquivos. Sem instalação. / Panel selection passed 159 comparisons. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Registro do painel passou em 27 comparações e sete casos de proteção. Restam 258 diagnósticos em 33 arquivos. Sem instalação. / Panel registration passed 27 comparisons and seven guard cases. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Acesso flash passou em 2.736 comparações e quatro casos de proteção. ABI dos chamadores pendente. Restam 260 diagnósticos em 34 arquivos. Sem instalação. / Flash access passed 2,736 comparisons and four guard cases. Caller ABI remains pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Espera por relatórios passou em 20.088 comparações. Restam 261 diagnósticos em 35 arquivos. Intervalos zero exigem revisão. Sem instalação. / Report waits passed 20,088 comparisons. Zero intervals need review. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Suspensão passou em 3.072 comparações e três casos de proteção adicionais. Restam 263 diagnósticos em 36 arquivos. Sem suspensão física ou instalação. / Suspend passed 3,072 comparisons and three additional guard cases. No physical suspend or installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Restauração do modo de jogo passou em 432 comparações e quatro casos de proteção adicionais. Restam 265 diagnósticos em 37 arquivos. Sem instalação. / Game-mode recovery passed 432 comparisons and four additional guard cases. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Reset sysfs passou em 11.520 cenários simulados. Restam 266 diagnósticos em 38 arquivos. Sem reset físico ou instalação. / Sysfs reset passed 11,520 simulated cases. 266 diagnostics remain in 38 files. No physical reset or installation.

**31/12/2026 ·** [FastRPC](frpc-adsprpc-offline-review.md). SCM recuperou 11 versões de importação. Coincidem 93/93 importações e 132/132 funções. Ainda há 80 imports diagnósticos. Sem instalação. / SCM recovered 11 import versions. 93 imports and 132 functions match. 80 imports remain diagnostic. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Depuração sysfs passou em 384 cenários simulados, com limpeza intencional do ponteiro na falha. Restam 267 diagnósticos em 39 arquivos. Sem instalação. / Debug sysfs passed 384 simulated cases with intentional pointer cleanup on failure. No installation.

**31/12/2026 ·** [FastRPC](frpc-adsprpc-offline-review.md). A cadeia Gunyah gerou 20 CRCs selecionados de fontes. `gh_rm_drv` e heap coincidem em 85/85 e 19/19 versões. SCM segue parcial. Sem instalação. / Gunyah generated 20 selected source CRCs. Driver and heap import versions match. SCM remains partial. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Detecção TouchComm passou em 1.080 cenários simulados após corrigir atraso e códigos de erro. Restam 273 diagnósticos em 40 arquivos. Sem instalação. / TouchComm detection passed 1,080 simulated scenarios after correcting delay and error codes. 273 diagnostics remain in 40 files. No installation.

**31/12/2026 ·** [FastRPC](frpc-adsprpc-offline-review.md). O `ioctl` coincidiu em 480 cenários de erro e encerramento e 54 consultas em cache simuladas. Sem instalação. / `ioctl` matched in 480 error and teardown cases and 54 cached queries in emulation. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). A alocação TouchComm passou em 2.016 cenários simulados após corrigir a limpeza em caso de falha. Restam 285 diagnósticos em 41 arquivos. Sem instalação. / TouchComm allocation passed 2,016 simulated scenarios after correcting failure cleanup. 285 diagnostics remain in 41 files. No installation.


**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). A liberação TouchComm passou em 5.377 cenários simulados após corrigir a ordem dos buffers. Restam 297 diagnósticos em 42 arquivos. Sem instalação. / TouchComm teardown passed 5,377 simulated scenarios after correcting buffer order. 297 diagnostics remain in 42 files. No installation.

**31/12/2026 ·** [FastRPC](frpc-adsprpc-offline-review.md). A espera de sinais coincidiu em 8.750 cenários ARM64 simulados. Concorrência e DSP seguem sem teste. Sem instalação. / Signal waits matched in 8,750 emulated ARM64 cases. Concurrency and DSP remain untested. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Inicialização Synaptics tipada e 52 cenários específicos passaram. A bateria totaliza 421.055 verificações. Restam 304 diagnósticos em 43 arquivos. Sem instalação. / Typed Synaptics initialization passed 52 scoped scenarios. The full suite has 421,055 checks. 304 diagnostics remain in 43 files. No installation.


**31/12/2026 ·** [gsim](gsim-device-preflight.md). Ensaio autorizado no slot A. Boot, identidade, vínculo com ipam e 3/3 respostas pela rede Wi-Fi confirmados. Suspensão e retomada pendentes. / Authorized slot A trial. Boot, identity, ipam binding and 3/3 Wi-Fi replies confirmed. Suspend and resume remain untested.

**31/12/2026 ·** [FastRPC](frpc-adsprpc-offline-review.md). Os 184 CRCs diretos vêm de fontes compiladas. O provedor de memória coincide em 104 importações, sete de fontes. A cadeia Gunyah e duas funções seguem pendentes. Sem instalação. / The memory provider matches 104 imports, seven source-generated. The Gunyah chain and two functions remain pending. No installation.

**31/12/2026 ·** [gsim](gsim-device-preflight.md). Comparação estática e duas compilações coincidentes. O aparelho confirmou GSI original e vínculo com ipam. Ensaio preparado sem gravação. / Static comparison and two matching builds. The device reported stock GSI and an ipam binding. Trial prepared without writes.

**31/12/2026 ·** [FastRPC](frpc-adsprpc-offline-review.md). Duas compilações ARM64 idênticas, 184/184 CRCs de importação diagnósticos e 3/3 exportações coincidentes. Duas funções e partes do runtime ainda divergem. Sem instalação. / Two identical ARM64 builds. Two functions and parts of runtime still differ. No installation.

**31/12/2026 ·** [msm-eva](msm-eva-offline-review.md). 252 CRCs diretos gerados de fontes, 491 corpos brutos e relocações selecionadas coincidentes. A exportação msm_cvp_open e outras partes do runtime seguem divergentes. Cadeia transitiva pendente. Sem instalação. / Direct CRCs and selected relocations match. One export and other runtime sections differ. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Desconexão e falha de alocação da fila passaram em 1.932 cenários simulados. A candidata evita agendar trabalho em fila nula. Restam 334 diagnósticos em 44 arquivos. Sem instalação. / Disconnect and queue allocation failure passed 1,932 simulated scenarios. The candidate avoids scheduling work on a null queue. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Conexão e firmware passaram em 2.419 casos simulados. Restam 334 diagnósticos em 44 arquivos. Sem instalação. / Connection and firmware setup passed 2,419 simulated cases. No installation.
**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Entrada e remoção passaram em 2.499 casos simulados. O BTF confirmou o layout das filas. Restam 344 diagnósticos em 45 arquivos. Sem instalação. / Input and removal passed 2,499 simulated cases. Kernel BTF confirmed the queue layout. No installation.

**31/12/2026 ·** [machine_dlkm](machine-dlkm-offline-review.md). Runtime normalizado coincidente após mapear dados anônimos, caminhos de compilação e ordem dos saltos. Oito linhas de etiquetas de alocação diferem. Dependências transitivas e testes físicos pendentes. Sem instalação. / Normalized runtime matches with documented data, build-path and jump-order mappings. Eight allocation-tag line numbers differ. Transitive dependencies and hardware remain unverified. No installation.

**31/12/2026 ·** [machine_dlkm](machine-dlkm-offline-review.md). Os 103 CRCs diretos coincidem com fontes compiladas, sendo 71 do kernel e 32 de 12 provedores. Duas compilações idênticas. Os provedores ainda usam CRCs originais em suas importações e três símbolos de socinfo permanecem sem resolução. Equivalência integral pendente. Sem instalação. / All 103 direct CRCs match source builds. Provider dependencies and full equivalence remain unverified. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Recuperação após reinício passou em 1.152 casos simulados. Restam 348 diagnósticos em 47 arquivos. Sem instalação. / Reset recovery passed 1,152 simulated cases. 348 diagnostics remain in 47 files. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Gestos de baixo consumo e inicialização passaram em 2.940 casos simulados. Restam 352 diagnósticos em 48 arquivos. Sem instalação. / Low-power gestures and startup passed 2,940 simulated cases. 352 diagnostics remain in 48 files. No installation.

**31/12/2026 ·** [machine_dlkm](machine-dlkm-offline-review.md). Compilação de diagnóstico ARM64 repetível. 42 corpos de função iguais antes das realocações e 3.122 casos simulados. CRCs de provedores originais e equivalência integral pendente. Sem instalação. / Repeatable ARM64 diagnostic build. 42 function bodies match before relocation and 3,122 simulated cases passed. Stock CRC providers were used. Full equivalence remains pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Memória, dados de quadro e TRX passaram em 85.660 casos simulados. Restam 360 diagnósticos em 50 arquivos. Sem instalação. / Memory, frame data and TRX passed 85,660 simulated cases. 360 diagnostics remain in 50 files. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Identificação e encerramento passaram em 874 casos simulados. Restam 368 diagnósticos em 55 arquivos. Sem instalação. / Identification parsing and termination passed 874 simulated cases. 368 diagnostics remain in 55 files. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Identificação e limites de transferência passaram em 32.832 casos simulados. Restam 370 diagnósticos em 56 arquivos. Sem instalação. / Identification and transfer limits passed 32,832 simulated cases. 370 diagnostics remain in 56 files. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Consultas de informações passaram em 17.280 casos ARM64. Referência Synaptics registrada. Restam 370 diagnósticos em 56 arquivos. Sem instalação. / Information queries passed 17,280 ARM64 cases. Synaptics reference recorded. 370 diagnostics remain in 56 files. No installation.

**31/12/2026 ·** [AW9620x](aw9620x-nx809j-offline-review.md). Transporte I²C revisado com 224 comparações e 96 casos adicionais de transferência incompleta. A candidata repete transferências incompletas. Sem instalação. / I²C transport passed 224 comparisons and 96 additional short-transfer cases. The candidate retries incomplete transfers. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Identificação de firmware e dispositivo passou em 17.560 casos simulados. Restam 370 diagnósticos em 56 arquivos. Sem instalação. / Firmware and device identification passed 17,560 simulated cases. 370 diagnostics remain in 56 files. No installation.

**31/12/2026 ·** [AW9620x](aw9620x-nx809j-offline-review.md). Diagnóstico de IRQ e fluxo de atualização revisados. 1.426 comparações ARM64, 266 casos da identificação NVR e 24 cenários de fluxo passaram localmente. O módulo completo ainda diverge. Sem instalação. / IRQ diagnostics and update flow revised. 1,426 ARM64 comparisons, 266 NVR gate cases and 24 flow scenarios passed locally. The full module still differs. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Configuração, leitura prevista e carregador passaram em 2.680 casos simulados. 111 de 359 nomes normalizados coincidem. Sem instalação. / Configuration, predicted reading and charger mode passed 2,680 simulated cases. 111 of 359 normalized names match. No installation.

**31/12/2026 ·** [AW9620x](aw9620x-nx809j-offline-review.md). Cinco rotinas comparadas em 1.318 casos ARM64 simulados. Duas compilações idênticas e 63 CRCs de importação coincidentes. Equivalência completa pendente. Sem instalação. / Five routines compared in 1,318 simulated ARM64 cases. Two identical builds and 63 matching import CRCs. Full equivalence remains pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Limites e partições passaram em 1.761 casos ARM64. Comparação normalizada encontrou 110 de 359 nomes iguais. Sem instalação. / Bounds and partitions passed 1,761 ARM64 cases. Normalized comparison matched 110 of 359 names. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Encerramento de comando passou em 8 casos ARM64. Comparação normalizada encontrou 106 de 359 nomes iguais. Sem instalação. / Command termination passed 8 ARM64 cases. Normalized comparison matched 106 of 359 names. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Relatórios de toque passaram em 10.370 casos simulados. Comparação normalizada encontrou 105 de 359 nomes iguais. Restam 376 diagnósticos em 58 arquivos. Sem instalação. / Touch-report settings passed 10,370 simulated cases. Normalized comparison matched 105 of 359 names. 376 diagnostics remain in 58 files. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Consulta F0 RichTap passou em cinco casos adicionais. Regressões passaram. Sem instalação. / RichTap F0 query passed five additional cases. Regressions passed. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Rotação passou em 1.000 casos simulados. Restam 381 diagnósticos em 59 arquivos. Duas compilações idênticas. Sem instalação. / Rotation passed 1,000 simulated cases. 381 diagnostics remain in 59 files. Two builds matched. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Enfileiramento RichTap comparado em dois estados simulados. Fila ainda precisa de integração. Sem instalação. / RichTap stop queue matched two simulated outcomes. Queue lifecycle integration remains pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Três níveis de toque passaram em 2.592 casos ARM64 simulados. Restam 384 diagnósticos em 60 arquivos. Duas compilações idênticas. Sem instalação. / Three touch levels passed 2,592 simulated ARM64 cases. 384 diagnostics remain in 60 files. Two builds matched. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Modo de jogo e frequência passaram em 792 casos ARM64 simulados. Restam 399 diagnósticos em 63 arquivos. Duas compilações idênticas. Sem instalação. / Game mode and report rate passed 792 simulated ARM64 cases. 399 diagnostics remain in 63 files. Two builds matched. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Quatro comandos RichTap passaram em 12 casos simulados. Integração e CRCs pendentes. Sem instalação. / Four RichTap commands passed 12 simulated cases. Integration and CRCs remain pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Configurações dinâmicas passaram em 3.892 casos ARM64 simulados. Duas compilações idênticas. Restam 405 diagnósticos em 65 arquivos. Sem instalação. / Dynamic configurations passed 3,892 simulated ARM64 cases. Two builds matched. 405 diagnostics remain in 65 files. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Escrita estática passou em 1.442 casos ARM64. Duas compilações idênticas. Restam 405 diagnósticos em 65 arquivos. Sem instalação. / Static configuration writes passed 1,442 ARM64 cases. Two builds matched. 405 diagnostics remain in 65 files. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Reprodução RichTap corrigida e aprovada em 73 cenários ARM64 simulados. Duas seções de código idênticas. Agendamento, integração, CRCs e hardware pendentes. Sem instalação. / RichTap playback passed 73 simulated ARM64 scenarios after corrections. Two code sections matched. Scheduling, integration, CRCs and hardware remain pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura de configuração estática passou em 34.994 casos ARM64. A saída da compilação rigorosa foi sincronizada e conferida. Restam 405 diagnósticos em 65 arquivos. Sem instalação. / Static configuration reads passed 34,994 ARM64 cases. Strict build output is synchronized and checked. 405 diagnostics remain in 65 files. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Cópia FIFO passou em 30 cenários ARM64 simulados. Limites adicionados e regressões aprovadas. Integração pendente. Sem instalação. / FIFO copying passed 30 simulated ARM64 cases. Bounds added and regressions passed. Integration remains pending. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Início RTP corrigido após divergência na espera de timeout. 21 cenários simulados e regressões passaram. Ioctl e CRCs pendentes. Sem instalação. / RTP start passed 21 simulated cases after a timeout fix. Ioctl and CRCs remain pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Trava e desbloqueios tipados passaram em 3.072 comparações ARM64. Duas compilações idênticas. Restam 404 diagnósticos em 65 arquivos. Sem instalação. / Typed lock and unlock routines passed 3,072 ARM64 comparisons. Two builds matched. 404 diagnostics remain in 65 files. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Trabalhador de parada corrigido após divergência emulada. Os dois estados válidos passaram. Agendamento e ioctl pendentes. Sem instalação. / Stop worker corrected after an emulation mismatch. Both valid flag states passed. Scheduling and ioctl remain pending. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Mapeamento RichTap passou em 72 casos ARM64 simulados. Duas seções de código idênticas. Registro, ioctl e CRCs pendentes. Sem instalação. / RichTap mapping passed 72 simulated ARM64 cases. Two code sections matched. Registration, ioctl and CRCs remain pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Alocação variável e fixa passaram em 3.720 comparações ARM64. Duas compilações idênticas. Restam 404 diagnósticos em 66 arquivos. Sem instalação. / Variable and fixed allocation passed 3,720 ARM64 comparisons. Two builds matched. 404 diagnostics remain in 66 files. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Quatro callbacks RichTap passaram em 14 casos ARM64 simulados. Registro, mmap, ioctl e CRCs seguem pendentes. Sem instalação. / Four RichTap callbacks passed 14 simulated ARM64 cases. Registration, mmap, ioctl and CRCs remain pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Cinco cópias tipadas passaram em 142.080 comparações ARM64. Duas compilações idênticas. Restam 421 diagnósticos em 68 arquivos. Sem instalação. / Five typed copies passed 142,080 ARM64 comparisons. Two builds matched. 421 diagnostics remain in 68 files. No installation.

**31/12/2026 ·** [haptic_86938](haptic-86938-source-probe.md). Limpeza RichTap adaptada, 12 cenários ARM64 simulados aprovados e duas seções de código idênticas. Caminho de ioctl, integração e CRCs pendentes. Sem instalação. / RichTap cleanup passed 12 simulated cases and two builds had identical code sections. Ioctl path, integration and CRCs remain pending. No installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Duas cópias da rotina de buffer tipadas passaram em 56.832 comparações ARM64 com mensagens de erro e serviços simulados. Duas compilações idênticas. Restam 445 diagnósticos em 71 arquivos. Sem instalação. / Two typed buffer copies passed 56,832 ARM64 comparisons with simulated services and error messages. Two builds matched. 445 diagnostics remain in 71 files. No installation.

**31/12/2026 ·** [SMCInvoke](smcinvoke-device-preflight.md). O ensaio iniciou o Android, mas o Build ID ativo permaneceu original. O par SPS foi restaurado e conferido. Há uma cópia original no ramdisk vendor_boot. O novo preparo de três imagens passou apenas offline. / The trial booted with the stock Build ID. SPS was restored. A stock copy is present in vendor_boot. New three-image preparation passed offline.

**31/12/2026 ·** [mem_object](mem-object-source-review.md). Dois novos builds idênticos, 14 KCFI compartilhados e comparação normalizada aprovados. O original está em vendor_boot e o Build ID em execução coincide. Cópia Coding-BR assinada e CMS verificado. Sem instalação. / Two builds, normalized checks and CMS passed. Stock is in vendor_boot. No installation.

**SMCInvoke · imagens atualizadas / refreshed images.** [Ensaio preparado sobre a base SPS](smcinvoke-device-preflight.md). A sondagem somente de leitura confirmou o módulo original e a identidade da base. Os hashes locais, a assinatura AVB e a preservação dos demais arquivos foram conferidos. Sem gravação. Recuperação no TWRP e autorização específica pendentes. / Read-only baseline and local image checks passed. No writes. TWRP recovery check and specific authorization remain pending.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Escrita bruta tipada, com 13.824 casos ARM64 simulados aprovados. Duas compilações coincidiram. Restam 452 diagnósticos em 72 arquivos. Sem instalação. / Typed raw writes passed 13,824 simulated ARM64 cases. Two builds matched. 452 diagnostics remain in 72 files. No installation.

**31/12/2026 ·** [SPS](sps-drv-device-preflight.md). Boot, identidade e vínculo com qce50_dlkm confirmados após ensaio autorizado. Quatro casos AES passaram em /dev/qce. DMA por operação e retomada seguem sem comprovação. / Authorized trial passed boot, identity, consumer binding and four AES cases. Per-operation DMA and resume remain unverified.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md). Leitura bruta tipada e 9.216 casos ARM64 simulados aprovados. Duas compilações coincidiram. Restam 459 diagnósticos em 73 arquivos na compilação rigorosa. Sem instalação. / Typed raw reads passed 9,216 simulated ARM64 cases. Two builds matched. The strict build still reports 459 diagnostics in 73 files. No installation.

**31/12/2026 ·** [zte_ramdisk_reboot](zte-ramdisk-reboot-reconstruction.md). Emulação ampliada para 1.484 casos. O ponteiro global permanece após remoção nos dois binários. Sem instalação. / Expanded emulation passed, with a remaining lifetime concern. No installation.

**31/12/2026 ·** [zte_reboot_ext](zte-reboot-stock-cleanup-review.md). Variante experimental passou de 8/14 para 11/14 funções coincidentes. A fonte principal mantém a proteção na remoção. Sem instalação. / The main source retains the removal guard. No installation.

**31/12/2026 ·** [QPaCE urgente](qpace-urgent-ordering-review.md). Mais 1.728 cenários simulados coincidiram. Três variantes reproduzíveis mantiveram diferenças no runtime. Sem instalação. / Additional simulated scenarios matched. Three reproducible variants retained runtime differences. No installation.


**31/12/2026 ·** [zte_reboot_ext](zte-reboot-ext-q6-rebuilt.md) passou em mais 41.284 formatos e 10.000 casos de buffer simulados. O runtime completo ainda diverge. Sem instalação. / Additional simulated checks passed, full runtime still differs.


**31/12/2026 ·** [SLIMbus NGD](slim-ngd-trial.md) recompilado duas vezes e instalado com autorização. Boot, identidade e registro confirmados. Sem controlador vinculado, transferências e retomada pendentes. / Boot and registration verified, transfers and resume untested.


**31/12/2026 ·** [HDCP](hdcp-device-trial.md) instalado com autorização. Boot, identidade, vínculo com msm_drm e tela comum confirmados. Reprodução protegida pendente. / Protected playback remains unverified.


**31/12/2026 ·** [I³C GENI](i3c-master-review.md) recompilado duas vezes e instalado com autorização pelo TWRP. Boot, identidade e registro passaram. Sem controlador vinculado; transferências e retomada pendentes. / Boot, identity and registration passed. Transfers and resume unverified.

**31/12/2026 ·** [WALT Nubia](sched-walt-nbia-reconstruction.md). Objeto parcial com 684 corpos e 24 CRCs coincidentes. Buffer, aumento de demanda e inicialização por tarefa passaram na emulação limitada. Sem instalação. / Partial object with 684 matching bodies and 24 matching CRCs. Bounded emulation passed. No installation.
**31/12/2026 ·** [ZLOG protegido](zlog-test-protected-review.md). Duas compilações idênticas e teste ARM64 isolado com falhas, concorrência e entrega de registros. Sem instalação no aparelho. / Reproducible builds and isolated lifecycle tests passed. No device installation.

**31/12/2026 ·** [I³C GENI](i3c-master-review.md) preparado offline. Duas compilações idênticas e 134 CRCs coincidentes. Sem instalação. / Trial prepared, no installation.

**31/12/2026 ·** [Inventário real do slot ativo](../inventory/device-module-counts.md) registra 518 nomes únicos e 510 módulos carregados. / Active-slot inventory records 518 unique names and 510 loaded modules.

**31/12/2026 ·** [RTC6226](radio-rtc6226-trial.md) instalado pelo TWRP. Boot, identidade e registro confirmados. Nenhum sintonizador vinculado; recepção pendente. / Boot and registration verified, reception untested.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md) corrigiu os callbacks de energia. 138/138 cenários simulados passaram no NVMe. Sem instalação. / Power callbacks passed 138 mocked scenarios. No installation.

**31/12/2026 ·** [KGSL HFI v2](kgsl-nubia-source-review.md). Perfil Canoe recompilado com SYNX e tipos HFI v2, 1.275 símbolos brutos coincidentes. Sem instalação. / Composite build reproduced, no installation.

**31/12/2026 ·** [KGSL](kgsl-nubia-source-review.md). Objeto ARM64 compilado da árvore pública NX809J. 1.241 símbolos de função coincidentes, módulo parcial sem instalação. / Composite object only, no installation.

**31/12/2026 ·** [Fontes públicas NX809J](nubia-public-source-review.md). Seis objetos comparados. As candidatas locais foram preservadas após revisão das diferenças de inicialização e concorrência. / Six public source objects compared, no installation.

**31/12/2026 ·** [QRTR](qrtr-source-review.md). Ajuste do registro conforme o original, 52 funções brutas coincidentes. Runtime parcial, sem instalação. / Stock-aligned log, partial runtime, no installation.

**31/12/2026 ·** [QRTR](qrtr-source-review.md). Fonte compilada em objeto ARM64, 27/54 funções brutas coincidentes. Módulo e CRCs pendentes. / Object-only review, module and CRCs pending.

**31/12/2026 ·** [IMEM ZTE](zte-imem-info-source-abi.md). Seis cenários de inicialização e limpeza simulados. A candidata sinaliza falhas e permite limpeza no descarregamento. / Six modeled lifecycle scenarios, with documented failure and unload differences.

**31/12/2026 ·** [zte_imem_info](zte-imem-info-source-abi.md). 1.896 leituras ARM64 simuladas coincidiram, incluindo limites e falhas de mapeamento. Runtime completo e hardware pendentes, sem instalação. / Expanded read-path emulation, no installation.

**31/12/2026 ·** [ZRAM](zram-oneplus-source-probe.md). Comparação ampliada de 48 casos simulados. 42 coincidiram e seis exibiram a proteção de tamanho inferior a uma página do kernel 6.12. Sem instalação. / 42 matches and six documented zero-page guard differences, no installation.

**31/12/2026 ·** [UFS Qualcomm](ufs-qcom-source-review.md). Objeto ARM64 com 174 nomes compartilhados, 104 funções brutas e 112 normalizadas coincidentes. Fonte OnePlus para afinidade e cinco rotinas. Módulo e CRCs pendentes, sem instalação. / Object-only review, module and CRCs pending, no installation.

**31/12/2026 ·** [zte_tpd](zte-tpd-reconstruction.md) corrigiu a passagem de temporizações na inicialização. Comparação offline de 5/11 para 11/11. Sem instalação. / Timing argument correction, 11/11 mocked comparisons. No installation.

**31/12/2026 ·** [AW86938 OnePlus](haptic-86938-source-probe.md). Nova base compilada como objeto, 15 funções brutas coincidentes, duas rotinas com I²C simulado coincidente e uma divergente. Módulo e runtime pendentes, sem instalação. / Object probe only, no installation.

**31/12/2026 ·** [DWC3 MSM online v2](dwc3-msm-source-probe.md). Controle de VBUS revisado, 63/129 funções normalizadas e CRCs coincidentes. Runtime parcial, sem instalação. / Revised VBUS control, partial runtime, no installation.

**31/12/2026 ·** [DWC3 MSM](dwc3-msm-source-probe.md) compilou duas vezes com SHA-256 idêntico e 210 CRCs de importação coincidentes. Runtime e [WCD USBSS](wcd-usbss-i2c-source-diagnostic.md) permanecem parciais. Sem instalação. / Repeat build matched; runtime and WCD USBSS remain partial. No installation.

**31/12/2026 ·** [DWC3 MSM](dwc3-msm-source-probe.md). Objeto parcial com 129 nomes compartilhados, 57 corpos brutos e 90 KCFI coincidentes. Controle online experimental, sem módulo validado ou instalação. / Partial object, no validated module or installation.

**31/12/2026 ·** [Pesquisa AW86938](haptic-86938-source-probe.md). Objeto exploratório com 5 funções brutas coincidentes. Módulo pendente, sem instalação. / Module remains pending, no installation.

**31/12/2026 ·** [SLIMbus NGD com cabeçalho QMI correspondente](slim-qcom-ngd-qmi-source.md). 44/44 funções e 118/118 CRCs coincidem. Cadeia Remoteproc parcial, sem instalação. / Remoteproc chain remains partial, no installation.

**31/12/2026 ·** [SLIMbus NGD e PDR](slim-qcom-ngd-source-partial.md). NGD apresentou 118 CRCs e 41/44 funções normalizadas. Runtime divergente, sem instalação. / Runtime differs, no installation.

**31/12/2026 ·** [Q6V5 com Sysmon e Remoteproc de fonte](qcom-q6v5-source-remoteproc.md). 47/47 CRCs de importação e 13/13 KCFI coincidem. GLINK e Q6V5 permanecem parciais. Sem instalação. / GLINK and Q6V5 remain partial, no installation.

**31/12/2026 ·** [ZRAM](zram-oneplus-source-probe.md) compilou com 127 CRCs coincidentes e 57/58 funções na comparação normalizada de chamadas. Runtime divergente, QPaCE parcial, sem instalação. / Built with 127 matching CRCs and 57/58 normalized call comparisons. Runtime differs, QPaCE partial, no installation.

**31/12/2026 ·** [AW9620x](aw9620x-nx769j-source-review.md) compilou com 63 CRCs coincidentes e 10/80 funções coincidentes. Runtime divergente, sem instalação. / Compiled with 63 matching CRCs and 10/80 matching functions. Runtime differs, no installation.

**30/12/2026 ·** [MSM GPI e UFS com provedores reconstruídos](strict-provider-upgrades.md). Comparação offline, sem instalação. / Offline comparison, no installation.

**30/12/2026 ·** [Comparações estritas de provedores e módulos](offline-provider-batch.md) e [reconstrução offline de clk-qcom](clk-qcom-lineage-probe.md). Resultados locais, sem instalação ou teste físico nesta rodada. / Local results, without installation or physical testing in this batch.

**30/12/2026 · Ensaio no aparelho.** [pm_debug](pm-debug-device-trial.md) carregou com identidade Coding-BR após boot. Os 15 parâmetros foram lidos. [Resultado](../validation/pm-debug-device-result.json). Suspensão, eventos de rede e concorrência permanecem pendentes.

Este registro vincula cada candidato às fontes e ao resultado observado. O painel mostra o estado atual do aparelho. / This log links each candidate to its sources and observed result. The dashboard shows the current device state.

| Driver | Estado / Status | Fontes / Sources | Evidências / Evidence |
|---|---|---|---|
| `qseecom_proxy` | 🟠 Offline, 5/5 funções, 3/3 CRCs importados e 5/5 exportados | [Fontes](../references/nx809j-boot-candidates/qseecom_proxy.json) | [Auditoria](boot-qseecom-dma-reconstruction.md) |
| `msm_dma_iommu_mapping` | 🟠 Offline, 6/6 funções, 28/28 CRCs importados e 4/4 exportados | [Fontes](../references/nx809j-boot-candidates/msm_dma_iommu_mapping.json) | [Auditoria](boot-qseecom-dma-reconstruction.md) |
| `qnoc-qos` | 🟠 Offline, 1/1 função, 2/2 CRCs de importação e 2/2 de exportação | [Fontes](../references/nx809j-boot-candidates/qnoc-qos.json) | [Auditoria](boot-qnoc-debug-icc-reconstruction.md) |
| `debug_symbol` | 🟠 Offline, 3/3 funções, 10/10 CRCs de importação e 2/2 de exportação | [Fontes](../references/nx809j-boot-candidates/debug_symbol.json) | [Auditoria](boot-qnoc-debug-icc-reconstruction.md) |
| `icc-clk` | 🟠 Offline, 6/6 funções, 19/19 CRCs de importação e 3/3 de exportação | [Fontes](../references/nx809j-boot-candidates/icc-clk.json) | [Auditoria](boot-qnoc-debug-icc-reconstruction.md) |
| `nvmem_qcom-spmi-sdam` | 🟠 Offline, 5/5 funções e 12/12 CRCs / Offline match | [Código](../drivers/nvmem_qcom-spmi-sdam/) · [Fontes](../references/nx809j-nvmem-spmi-sdam/) | [Auditoria](nvmem-spmi-sdam-reconstruction.md) |
| `qcom_hwspinlock` | 🟠 Offline, 6/6 funções e 17/17 CRCs / Offline match | [Código](../drivers/qcom_hwspinlock/) · [Fontes](../references/nx809j-qcom-hwspinlock/) | [Auditoria](qcom-hwspinlock-reconstruction.md) |
| `qcom-reboot-reason` | 🟠 Offline, 5/5 funções e 9/9 CRCs / Offline match | [Código](../drivers/qcom-reboot-reason/) · [Fontes](../references/nx809j-qcom-reboot-reason/) | [Auditoria](qcom-reboot-reason-reconstruction.md) |
| `gh_mem_notifier` | 🟠 Offline, 5/5 funções, 6/6 CRCs de importação e 2/2 de exportação / Offline match | [Código](../drivers/gh_mem_notifier/) · [Fontes](../references/nx809j-gh-mem-notifier/sources.json) | [Auditoria](gh-mem-notifier-reconstruction.md) |
| `deferred-free-helper` | 🟠 Offline, 6/6 funções, 17 CRCs de fonte e 1 CRC original / One source CRC mismatch | [Código](../drivers/deferred-free-helper/) · [Fontes](../references/nx809j-deferred-free-helper/sources.json) | [Auditoria](deferred-free-helper-reconstruction.md) |
| `gh_msgq` | 🟠 Offline, 13/13 funções, 24/24 CRCs importados, 7/7 exportados / Offline match | [Código](../drivers/gh_msgq/) · [Fontes](../references/nx809j-gh-msgq/sources.json) | [Auditoria](gh-msgq-reconstruction.md) |
| `qcom_ipc_logging` | 🟠 Offline, 31/31 funções, 49/49 CRCs importados, 20/20 exportados / Offline match | [Código](../drivers/qcom_ipc_logging/) · [Fontes](../references/nx809j-sm8850-vendor-providers/sources.json) | [Auditoria](qcom-ipc-logging-reconstruction.md) · [Índice original](stock-boot-provider-index.md) |
| `pm_debug` | 🟠 Candidato vinculado offline, 37/37 símbolos, 28/28 CRCs de importação, 2/2 de exportação, 18.382 cenários / Linked offline candidate | [Fontes](../references/nx809j-pm-debug/SOURCE.md) · [Código](../drivers/pm_debug/) | [Revisão](pm-debug-review.md) · [Registro](../validation/pm-debug-candidate.json) |
| `pmic-glink-debug` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-pmic-glink-debug/SOURCE.md) · [Código](../drivers/pmic_glink_debug/) | [Ensaio](pmic-glink-debug-device-trial.md) · [Auditoria](pmic-glink-debug-reconstruction.md) |
| `charger-ulog-glink` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-charger-ulog-glink/SOURCE.md) · [Código](../drivers/charger_ulog_glink/) | [Ensaio](charger-ulog-glink-device-trial.md) · [Auditoria](charger-ulog-glink-reconstruction.md) |
| `altmode-glink` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-altmode-glink/SOURCE.md) · [Código](../drivers/altmode_glink/) | [Ensaio](altmode-glink-device-trial.md) · [Auditoria](altmode-glink-reconstruction.md) |
| `qti_battery_debug` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qti-battery-debug/SOURCE.md) · [Código](../drivers/qti_battery_debug/) | [Ensaio](qti-battery-debug-device-trial.md) · [Auditoria](qti-battery-debug-reconstruction.md) |
| `sys_pm_vx` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-sys-pm-vx/SOURCE.md) · [Código](../drivers/sys_pm_vx/) | [Ensaio](sys-pm-vx-device-trial.md) · [Auditoria](sys-pm-vx-reconstruction.md) |
| `qcom_sysmon` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qcom-sysmon/SOURCE.md) · [Código](../drivers/qcom_sysmon/) | [Ensaio](qcom-sysmon-device-trial.md) · [Auditoria](qcom-sysmon-reconstruction.md) |
| `eud` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-display-debug/SOURCE.md) · [Código](../drivers/eud/) | [Ensaio](eud-device-trial.md) · [Auditoria](eud-legacy-reconstruction.md) |
| `lt9611uxc` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-display-debug/SOURCE.md) · [Código](../drivers/lt9611uxc/) | [Ensaio](lt9611uxc-device-trial.md) · [Auditoria](lt9611uxc-legacy-reconstruction.md) |
| `spmi-pmic-arb-debug` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-display-debug/SOURCE.md) · [Código](../drivers/spmi_pmic_arb_debug/) | [Ensaio](spmi-pmic-arb-debug-device-trial.md) · [Auditoria](spmi-pmic-arb-debug-legacy-reconstruction.md) |
| `thermal_config` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-display-debug/SOURCE.md) · [Código](../drivers/thermal_config/) | [Ensaio](thermal-config-device-trial.md) · [Auditoria](thermal-config-legacy-reconstruction.md) |
| `coresight-remote-etm` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-extended/SOURCE.md) · [Código](../drivers/coresight_extended/) | [Ensaio](coresight-remote-etm-device-trial.md) · [Auditoria](coresight-remote-etm-legacy-reconstruction.md) |
| `coresight-tmc-sec` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-extended/SOURCE.md) · [Código](../drivers/coresight_extended/) | [Ensaio](coresight-tmc-sec-device-trial.md) · [Auditoria](coresight-tmc-sec-legacy-reconstruction.md) |
| `coresight-trace-noc` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-extended/SOURCE.md) · [Código](../drivers/coresight_extended/) | [Ensaio](coresight-trace-noc-device-trial.md) · [Auditoria](coresight-trace-noc-legacy-reconstruction.md) |
| `mpam_msc` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-extended/SOURCE.md) · [Código](../drivers/mpam_extended/) | [Ensaio](mpam-msc-device-trial.md) · [Auditoria](mpam-msc-legacy-reconstruction.md) |
| `slc_mpam` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-extended/SOURCE.md) · [Código](../drivers/mpam_extended/) | [Ensaio](slc-mpam-device-trial.md) · [Auditoria](slc-mpam-legacy-reconstruction.md) |
| `hung_task_enh` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-system-helpers/SOURCE.md) · [Código](../drivers/hung_task_enh/) | [Ensaio](hung-task-enh-device-trial.md) · [Auditoria](hung-task-enh-legacy-reconstruction.md) |
| `qcom_ramdump` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-system-helpers/SOURCE.md) · [Código](../drivers/qcom_ramdump/) | [Ensaio](qcom-ramdump-device-trial.md) · [Auditoria](qcom-ramdump-legacy-reconstruction.md) |
| `bcl_soc` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-core-thermal/SOURCE.md) · [Código](../drivers/bcl_soc/) | [Ensaio](bcl-soc-device-trial.md) · [Auditoria](bcl-soc-legacy-reconstruction.md) |
| `coresight-tpda` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-core-thermal/SOURCE.md) · [Código](../drivers/coresight_tpda/) | [Ensaio](coresight-tpda-device-trial.md) · [Auditoria](coresight-tpda-legacy-reconstruction.md) |
| `coresight-tgu` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-core-thermal/SOURCE.md) · [Código](../drivers/coresight_tgu/) | [Ensaio](coresight-tgu-device-trial.md) · [Auditoria](coresight-tgu-legacy-reconstruction.md) |
| `qcom-spmi-temp-alarm` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-core-thermal/SOURCE.md) · [Código](../drivers/qcom_spmi_temp_alarm/) | [Ensaio](qcom-spmi-temp-alarm-device-trial.md) · [Auditoria](qcom-spmi-temp-alarm-legacy-reconstruction.md) |
| `qcom_glink_smem` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qcom-glink-smem/SOURCE.md) · [Código](../drivers/qcom_glink_smem/) | [Ensaio](qcom-glink-smem-device-trial.md) · [Auditoria](qcom-glink-smem-legacy-reconstruction.md) |
| `smp2p` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-smp2p/SOURCE.md) · [Código](../drivers/smp2p/) | [Ensaio](smp2p-device-trial.md) · [Auditoria](smp2p-legacy-reconstruction.md) |
| `platform_mpam` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-platform-mpam/SOURCE.md) · [Código](../drivers/platform_mpam/) | [Ensaio](platform-mpam-device-trial.md) · [Auditoria](platform-mpam-legacy-reconstruction.md) |
| `coresight-replicator` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-coresight-pm/SOURCE.md) · [Código](../drivers/coresight_pm/) | [Ensaio](coresight-replicator-device-trial.md) · [Auditoria](coresight-replicator-legacy-reconstruction.md) |
| `coresight-funnel` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-coresight-pm/SOURCE.md) · [Código](../drivers/coresight_pm/) | [Ensaio](coresight-funnel-device-trial.md) · [Auditoria](coresight-funnel-legacy-reconstruction.md) |
| `pinctrl-spmi-gpio` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-pinctrl-spmi-gpio/SOURCE.md) · [Código](../drivers/pinctrl_spmi_gpio/) | [Ensaio](pinctrl-spmi-gpio-device-trial.md) · [Auditoria](pinctrl-spmi-gpio-legacy-reconstruction.md) |
| `qcom_cpuss_sleep_stats_v4` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qcom-cpuss-sleep-stats-v4/SOURCE.md) · [Código](../drivers/qcom_cpuss_sleep_stats_v4/) | [Ensaio](qcom-cpuss-sleep-stats-v4-device-trial.md) · [Auditoria](qcom-cpuss-sleep-stats-v4-legacy-reconstruction.md) |
| `qcom-vadc-common` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qcom-vadc-common/SOURCE.md) · [Código](../drivers/qcom_vadc_common/) | [Ensaio](qcom-vadc-common-device-trial.md) · [Auditoria](qcom-vadc-common-legacy-reconstruction.md) |
| `msm_show_resume_irq` | 🟠 Parcial, 41/41 CRCs, 906 cenários e 12 casos de ciclo de vida / Partial | [Fontes](../references/nx809j-msm-show-resume-irq/SOURCE.md) · [Código](../drivers/msm_show_resume_irq/) | [Auditoria](msm-show-resume-irq-reconstruction.md) · [ABI](../validation/msm-show-resume-irq-abi-probe.json) |
| `pm8941-pwrkey` | 🟠 Parcial, 48/48 CRCs, 455 cenários comparativos e 4 diferenças de temporizador verificadas / Partial | [Fontes](../references/nx809j-pm8941-pwrkey/SOURCE.md) · [Código](../drivers/pm8941_pwrkey/) | [Auditoria](pm8941-pwrkey-reconstruction.md) |
| `zte_tpd` | 🟠 Parcial / Partial · 5/5 CRCs de exportação · 26.327 verificações offline | [Referências](../references/nx809j-zte-tpd/SOURCE.md) · [Código](../drivers/zte_tpd/) | [Relatório](zte-tpd-reconstruction.md) · [Pendências](../validation/zte-tpd-strict.json) |
| `mem-offline` | 🟢 Boot e identidade / Boot and identity | [Crisp](../references/nx809j-mem-offline/SOURCE.md) · [Código](../drivers/mem-offline/) | [Ensaio](mem-offline-device-trial.md) · [Auditoria](mem-offline-reconstruction.md) |
| `nvmem_qfprom` | 🟢 Boot e identidade / Boot and identity | [Base e patch](../references/nx809j-nvmem-qfprom/SOURCE.md) · [Código](../drivers/nvmem_qfprom/) | [Ensaio](nvmem_qfprom-device-trial.md) · [Auditoria](nvmem-qfprom-reconstruction.md) |
| `cnss_prealloc` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/nx809j-cnss-prealloc/SOURCE.md) · [Código](../drivers/cnss_prealloc/) | [Ensaio](cnss_prealloc-device-trial.md) · [Auditoria](cnss-prealloc-reconstruction.md) |
| `smmu_proxy_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-smmu-proxy/SOURCE.md) · [Código](../drivers/smmu_proxy_dlkm/) | [Ensaio](smmu-proxy-dlkm-device-trial.md) · [Auditoria](smmu-proxy-dlkm-reconstruction.md) |
| `tz_log_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-tz-log/SOURCE.md) · [Código](../drivers/tz_log_dlkm/) | [Ensaio](tz-log-dlkm-device-trial.md) · [Auditoria](tz-log-dlkm-reconstruction.md) |
| `qcedev-mod_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qcedev-mod-dlkm/SOURCE.md) · [Código](../drivers/qcedev-mod_dlkm/) | [Ensaio](qcedev-mod-dlkm-device-trial.md) · [Auditoria](qcedev-mod-dlkm-reconstruction.md) |
| `qce50_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/nx809j-qce50-dlkm/SOURCE.md) · [Código](../drivers/qce50_dlkm/) | [Ensaio](qce50-dlkm-device-trial.md) · [Auditoria](qce50-dlkm-reconstruction.md) |
| `qti_amoled_ecm` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-qti-amoled-ecm/SOURCE.md) · [Código](../drivers/qti_amoled_ecm/) | [Ensaio](qti_amoled_ecm-device-trial.md) · [Auditoria](qti-amoled-ecm-reconstruction.md) |
| `heap_mem_ext_v01` | 🟢 Boot, identidade e consumidor / Boot, identity and consumer | [Xiaomi](../references/nx809j-heap_mem_ext_v01/SOURCE.md) · [Código](../drivers/heap_mem_ext_v01/) | [Auditoria](heap-mem-ext-v01-reconstruction.md) · [Ensaio](heap-mem-ext-v01-device-trial.md) · [Pré-verificação](heap-mem-ext-v01-image-preflight.md) |
| `leds-qpnp-vibrator-ldo` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-leds-qpnp-vibrator-ldo/SOURCE.md) · [Código](../drivers/leds-qpnp-vibrator-ldo/) | [Ensaio](leds-qpnp-vibrator-ldo-device-trial.md) · [Auditoria](leds-qpnp-vibrator-ldo-reconstruction.md) |
| `rdbg` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-rdbg/SOURCE.md) · [Código](../drivers/rdbg/) | [Ensaio](rdbg-device-trial.md) · [Auditoria](rdbg-reconstruction.md) |
| `qcom-amoled-regulator` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-qcom-amoled-regulator/SOURCE.md) · [Código](../drivers/qcom-amoled-regulator/) | [Ensaio](qcom-amoled-regulator-device-trial.md) · [Auditoria](qcom-amoled-regulator-reconstruction.md) |
| `qcom-i2c-pmic` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-qcom-i2c-pmic/SOURCE.md) · [Código](../drivers/qcom-i2c-pmic/) | [Ensaio](qcom-i2c-pmic-device-trial.md) · [Auditoria](qcom-i2c-pmic-reconstruction.md) |
| `msm_sharedmem` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-msm_sharedmem/SOURCE.md) · [Código](../drivers/msm_sharedmem/) | [Ensaio](msm_sharedmem-device-trial.md) · [Auditoria](msm-sharedmem-reconstruction.md) |
| `llcc_heuristics` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-llcc_heuristics/SOURCE.md) · [Código](../drivers/llcc_heuristics/) | [Ensaio](llcc_heuristics-device-trial.md) · [Auditoria](llcc-heuristics-reconstruction.md) |
| `qcom-pmic-ecid` | 🟢 Variante corrigida ativa, dez atributos conferidos / Corrected variant live, ten attributes verified | [Xiaomi](../references/nx809j-qcom-pmic-ecid/SOURCE.md) · [Código](../drivers/qcom-pmic-ecid/) | [Auditoria](qcom-pmic-ecid-reconstruction.md) · [Ensaio](qcom-pmic-ecid-managed-device-trial.md) · [Pré-verificação](qcom-pmic-ecid-managed-preflight.md) |
| `qcom_dynamic_ramoops` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-qcom_dynamic_ramoops/SOURCE.md) · [Código](../drivers/qcom_dynamic_ramoops/) | [Ensaio](qcom_dynamic_ramoops-device-trial.md) · [Auditoria](qcom-dynamic-ramoops-reconstruction.md) |
| `phy-qcom-emu` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-phy-qcom-emu/SOURCE.md) · [Código](../drivers/phy-qcom-emu/) | [Ensaio](phy-qcom-emu-device-trial.md) · [Auditoria](phy-qcom-emu-reconstruction.md) |
| `qti-fixed-regulator` | 🟢 Boot e identidade / Boot and identity | [NX809J e Peridot](../references/nx809j-qti-fixed-regulator/SOURCE.md) · [Código](../drivers/qti-fixed-regulator/) | [Ensaio](qti-fixed-regulator-device-trial.md) · [Auditoria](qti-fixed-regulator-reconstruction.md) |
| `cdsprm` | 🟢 Boot e identidade / Boot and identity | [Xiaomi e análise do binário](../references/nx809j-cdsprm/SOURCE.md) · [Código](../drivers/cdsprm/) | [Ensaio](cdsprm-device-trial.md) · [Auditoria](cdsprm-reconstruction.md) |
| `qcom_glink_spss` | 🟢 Boot e identidade / Boot and identity | [Xiaomi](../references/nx809j-qcom-glink-spss/SOURCE.md) · [Código](../drivers/qcom_glink_spss/) | [Ensaio](qcom_glink_spss-device-trial.md) · [Auditoria](qcom-glink-spss-reconstruction.md) |
| `qti_cpufreq_cdev` | 🟢 Boot e identidade / Boot and identity | [Fonte](../references/nx809j-qti-cpufreq-cdev/SOURCE.md) · [Código](../drivers/qti_cpufreq_cdev/) | [Ensaio](qti_cpufreq_cdev-device-trial.md) · [Auditoria](qti-cpufreq-cdev-reconstruction.md) |
| `qti_userspace_cdev` | 🟢 Boot e identidade / Boot and identity | [Fonte](../references/nx809j-qti-userspace-cdev/SOURCE.md) · [Código](../drivers/qti_userspace_cdev/) | [Ensaio](qti_userspace_cdev-device-trial.md) · [Auditoria](qti-userspace-cdev-reconstruction.md) |
| `cpu_hotplug` | 🟢 Boot e identidade / Boot and identity | [Android MSM](../references/nx809j-cpu-hotplug/SOURCE.md) · [Código](../drivers/cpu_hotplug/) | [Ensaio](cpu_hotplug-device-trial.md) · [Auditoria](cpu-hotplug-reconstruction.md) |
| `lpass_cdc_rx_macro_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-rx/SOURCE.md) · [Código](../drivers/lpass_cdc_rx_macro_dlkm/) | [Ensaio](lpass_cdc_rx_macro_dlkm-device-trial.md) · [Auditoria](lpass-cdc-rx-macro-dlkm-reconstruction.md) |
| `hwmon` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android](../references/nx809j-hwmon/SOURCE.md) · [Código](../drivers/hwmon/) | [Ensaio](hwmon-device-trial.md) · [Auditoria](hwmon-reconstruction.md) |
| `wcd9xxx_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-wcd9xxx/SOURCE.md) · [Código](../drivers/wcd9xxx_dlkm/) | [Ensaio](wcd9xxx_dlkm-device-trial.md) · [Auditoria](wcd9xxx-dlkm-reconstruction.md) |
| `mbhc_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-mbhc/SOURCE.md) · [Código](../drivers/mbhc_dlkm/) | [Ensaio](mbhc_dlkm-device-trial.md) · [Auditoria](mbhc-dlkm-reconstruction.md) |
| `lpass_bt_swr_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-bt-swr/SOURCE.md) · [Código](../drivers/lpass_bt_swr_dlkm/) | [Ensaio](lpass_bt_swr_dlkm-device-trial.md) · [Auditoria](lpass-bt-swr-dlkm-reconstruction.md) |
| `swr_haptics_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-swr-haptics/SOURCE.md) · [Código](../drivers/swr_haptics_dlkm/) | [Ensaio](swr_haptics_dlkm-device-trial.md) · [Auditoria](swr-haptics-dlkm-reconstruction.md) |
| `swr_ctrl_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-swr-ctrl/SOURCE.md) · [Código](../drivers/swr_ctrl_dlkm/) | [Ensaio](swr_ctrl_dlkm-device-trial.md) · [Auditoria](swr-ctrl-dlkm-reconstruction.md) |
| `qmp_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-qmp/SOURCE.md) · [Código](../drivers/qmp_dlkm/) | [Ensaio](qmp_dlkm-device-trial.md) · [Auditoria](qmp-dlkm-reconstruction.md) |
| `simple_amp_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-simple-amp/SOURCE.md) · [Código](../drivers/simple_amp_dlkm/) | [Ensaio](simple_amp_dlkm-device-trial.md) · [Auditoria](simple-amp-dlkm-reconstruction.md) |
| `spf_core_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-spf-core/SOURCE.md) · [Código](../drivers/spf_core_dlkm/) | [Ensaio](spf_core_dlkm-device-trial.md) · [Auditoria](spf-core-dlkm-reconstruction.md) |
| `lpass_cdc_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-cdc/SOURCE.md) · [Código](../drivers/lpass_cdc_dlkm/) | [Ensaio](lpass_cdc_dlkm-device-trial.md) · [Auditoria](lpass-cdc-dlkm-reconstruction.md) |
| `rmnet_aps` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-aps/SOURCE.md) · [Código](../drivers/rmnet_aps/) | [Ensaio](rmnet_aps-device-trial.md) · [Auditoria](rmnet-aps-reconstruction.md) |
| `rmnet_offload` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-offload/SOURCE.md) · [Código](../drivers/rmnet_offload/) | [Ensaio](rmnet_offload-device-trial.md) · [Auditoria](rmnet-offload-reconstruction.md) |
| `rmnet_perf` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-perf/SOURCE.md) · [Código](../drivers/rmnet_perf/) | [Ensaio](rmnet_perf-device-trial.md) · [Auditoria](rmnet-perf-reconstruction.md) |
| `rmnet_mem` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-mem/SOURCE.md) · [Código](../drivers/rmnet_mem/) | [Ensaio](rmnet_mem-device-trial.md) · [Auditoria](rmnet-mem-reconstruction.md) |
| `rmnet_wlan` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-wlan/SOURCE.md) · [Código](../drivers/rmnet_wlan/) | [Ensaio](rmnet_wlan-device-trial.md) · [Auditoria](rmnet-wlan-reconstruction.md) |
| `q6_notifier_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-q6-notifier/SOURCE.md) · [Código](../drivers/q6_notifier_dlkm/) | [Ensaio](q6_notifier_dlkm-device-trial.md) · [Auditoria](q6-notifier-dlkm-reconstruction.md) |
| `pinctrl_lpi_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-pinctrl-lpi/SOURCE.md) · [Código](../drivers/pinctrl_lpi_dlkm/) | [Ensaio](pinctrl_lpi_dlkm-device-trial.md) · [Auditoria](pinctrl-lpi-dlkm-reconstruction.md) |
| `lpass_cdc_tx_macro_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-tx/SOURCE.md) · [Código](../drivers/lpass_cdc_tx_macro_dlkm/) | [Ensaio](lpass_cdc_tx_macro_dlkm-device-trial.md) · [Auditoria](lpass-cdc-tx-macro-dlkm-reconstruction.md) |
| `lpass_cdc_va_macro_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-va/SOURCE.md) · [Código](../drivers/lpass_cdc_va_macro_dlkm/) | [Ensaio](lpass_cdc_va_macro_dlkm-device-trial.md) · [Auditoria](lpass-cdc-va-macro-dlkm-reconstruction.md) |
| `lpass_cdc_wsa_macro_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-wsa/SOURCE.md) · [Código](../drivers/lpass_cdc_wsa_macro_dlkm/) | [Ensaio](lpass_cdc_wsa_macro_dlkm-device-trial.md) · [Auditoria](lpass-cdc-wsa-macro-dlkm-reconstruction.md) |
| `lpass_cdc_wsa2_macro_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-lpass-wsa2/SOURCE.md) · [Código](../drivers/lpass_cdc_wsa2_macro_dlkm/) | [Ensaio](lpass_cdc_wsa2_macro_dlkm-device-trial.md) · [Auditoria](lpass-cdc-wsa2-macro-dlkm-reconstruction.md) |
| `wcd939x_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-wcd939x/SOURCE.md) · [Código](../drivers/wcd939x_dlkm/) | [Ensaio](wcd939x_dlkm-device-trial.md) · [Auditoria](wcd939x-dlkm-reconstruction.md) |
| `audpkt_ion_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-audpkt-ion/SOURCE.md) · [Código](../drivers/audpkt_ion_dlkm/) | [Ensaio](audpkt_ion_dlkm-device-trial.md) · [Auditoria](audpkt-ion-dlkm-reconstruction.md) |
| `wcd938x_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-wcd938x/SOURCE.md) · [Código](../drivers/wcd938x_dlkm/) | [Ensaio](wcd938x_dlkm-device-trial.md) · [Auditoria](wcd938x-dlkm-reconstruction.md) |
| `wcd9378_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-wcd9378/SOURCE.md) · [Código](../drivers/wcd9378_dlkm/) | [Ensaio](wcd9378_dlkm-device-trial.md) · [Auditoria](wcd9378-dlkm-reconstruction.md) |
| `wsa884x_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-wsa884x/SOURCE.md) · [Código](../drivers/wsa884x_dlkm/) | [Ensaio](wsa884x_dlkm-device-trial.md) · [Auditoria](wsa884x-dlkm-reconstruction.md) |
| `wsa883x_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-wsa883x/SOURCE.md) · [Código](../drivers/wsa883x_dlkm/) | [Ensaio](wsa883x_dlkm-device-trial.md) · [Auditoria](wsa883x-dlkm-reconstruction.md) |
| `audio_pkt_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-audio-pkt/SOURCE.md) · [Código](../drivers/audio_pkt_dlkm/) | [Ensaio](audio_pkt_dlkm-device-trial.md) · [Auditoria](audio-pkt-dlkm-reconstruction.md) |
| `audio_prm_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-audio-prm/SOURCE.md) · [Código](../drivers/audio_prm_dlkm/) | [Ensaio](audio_prm_dlkm-device-trial.md) · [Auditoria](audio-prm-dlkm-reconstruction.md) |
| `gpr_dlkm` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-gpr/SOURCE.md) · [Código](../drivers/gpr_dlkm/) | [Ensaio](gpr_dlkm-device-trial.md) · [Auditoria](gpr-dlkm-reconstruction.md) |
| `rmnet_shs` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-shs/SOURCE.md) · [Código](../drivers/rmnet_shs/) | [Ensaio](rmnet_shs-device-trial.md) · [Auditoria](rmnet-shs-reconstruction.md) |
| `rmnet_sch` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-sch/SOURCE.md) · [Código](../drivers/rmnet_sch/) | [Ensaio](rmnet_sch-device-trial.md) · [Auditoria](rmnet-sch-reconstruction.md) |
| `rmnet_perf_tether` | 🟢 Boot e identidade / Boot and identity | [OnePlus](../references/oneplus-sm8850-rmnet-tether/SOURCE.md) · [Código](../drivers/rmnet_perf_tether/) | [Ensaio](rmnet_perf_tether-device-trial.md) · [Auditoria](rmnet-perf-tether-reconstruction.md) |
| `msm-mmrm` | 🟢 Boot e identidade / Boot and identity | [OnePlus e LineageOS](../references/oneplus-sm8850-mmrm/SOURCE.md) · [Código](../drivers/msm-mmrm/) | [Ensaio](msm-mmrm-device-trial.md) · [Auditoria](msm-mmrm-reconstruction.md) |
| `cnss_plat_ipc_qmi_svc` | 🟢 Boot e identidade / Boot and identity | [LineageOS e Android MSM](../references/lineage-sm8650-cnss-ipc/SOURCE.md) · [Código](../drivers/cnss_plat_ipc_qmi_svc/) | [Ensaio](cnss_plat_ipc_qmi_svc-device-trial.md) · [Auditoria](cnss-plat-ipc-qmi-svc-reconstruction.md) |
| `wlan_firmware_service` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8750-wlan-firmware/SOURCE.md) · [Código](../drivers/wlan_firmware_service/) | [Ensaio](wlan_firmware_service-device-trial.md) · [Auditoria](wlan-firmware-service-reconstruction.md) |
| `smem-mailbox` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/smem-mailbox/) | [Ensaio](smem-mailbox-device-trial.md) · [Auditoria](smem-mailbox-reconstruction.md) |
| `cnss_nl` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/cnss_nl/) | [Ensaio](cnss_nl-device-trial.md) · [Auditoria](cnss-nl-reconstruction.md) |
| `cnss_utils` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/cnss_utils/) | [Ensaio](cnss_utils-device-trial.md) · [Auditoria](cnss-utils-reconstruction.md) |
| `qbt_handler` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/qbt_handler/) | [Ensaio](qbt_handler-device-trial.md) · [Auditoria](qbt-handler-reconstruction.md) |
| `wcd938x_slave_dlkm` | 🟢 Boot e identidade / Boot and identity | [SM8850](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/wcd938x_slave_dlkm/) | [Ensaio](wcd938x_slave_dlkm-device-trial.md) · [Auditoria](wcd938x-slave-dlkm-reconstruction.md) |
| `wcd9378_slave_dlkm` | 🟢 Boot e identidade / Boot and identity | [SM8850](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/wcd9378_slave_dlkm/) | [Ensaio](wcd9378_slave_dlkm-device-trial.md) · [Auditoria](wcd9378-slave-dlkm-reconstruction.md) |
| `stub_dlkm` | 🟢 Boot, identidade e ALSA / Boot, identity and ALSA | [SM8850](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/stub_dlkm/) | [Ensaio](stub-dlkm-device-trial.md) · [Auditoria](stub-dlkm-reconstruction.md) · [Pré-verificação](stub-dlkm-image-preflight.md) |
| `redriver` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8650-redriver/SOURCE.md) · [Código](../drivers/redriver/) | [Ensaio](redriver-device-trial.md) · [Auditoria](redriver-reconstruction.md) |
| `repeater` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/lineage-sm8650-repeater/SOURCE.md) · [Código](../drivers/repeater/) | [Ensaio](repeater-device-trial.md) · [Auditoria](repeater-reconstruction.md) |
| `swr_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-swr/SOURCE.md) · [Código](../drivers/swr_dlkm/) | [Ensaio](swr-dlkm-device-trial.md) · [Auditoria](swr-dlkm-reconstruction.md) |
| `adsp_loader_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-adsp-loader/SOURCE.md) · [Código](../drivers/adsp_loader_dlkm/) | [Ensaio](adsp-loader-dlkm-device-trial.md) · [Auditoria](adsp-loader-dlkm-reconstruction.md) |
| `hdmi_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-hdmi/SOURCE.md) · [Código](../drivers/hdmi_dlkm/) | [Ensaio](hdmi-dlkm-device-trial.md) · [Auditoria](hdmi-dlkm-reconstruction.md) |
| `swr_dmic_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-swr-dmic/SOURCE.md) · [Código](../drivers/swr_dmic_dlkm/) | [Ensaio](swr-dmic-dlkm-device-trial.md) · [Auditoria](swr-dmic-dlkm-reconstruction.md) |
| `qcrypto-msm_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-qcrypto/SOURCE.md) · [Código](../drivers/qcrypto-msm_dlkm/) | [Ensaio](qcrypto-msm-dlkm-device-trial.md) · [Auditoria](qcrypto-msm-dlkm-reconstruction.md) |
| `qrng_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-qrng/SOURCE.md) · [Código](../drivers/qrng_dlkm/) | [Ensaio](qrng-dlkm-device-trial.md) · [Auditoria](qrng-dlkm-reconstruction.md) |
| `snd_event_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-snd-event/SOURCE.md) · [Código](../drivers/snd_event_dlkm/) | [Ensaio](snd-event-dlkm-device-trial.md) · [Auditoria](snd-event-dlkm-reconstruction.md) |
| `q6_pdr_dlkm` | 🟢 Boot, identidade e dependente / Boot, identity and consumer | [Fornecedor / Vendor](../references/coding-br-q6-pdr/SOURCE.md) · [Código](../drivers/q6_pdr_dlkm/) | [Ensaio](q6-pdr-dlkm-device-trial.md) · [Auditoria](q6-pdr-dlkm-reconstruction.md) · [Pré-verificação / Preflight](q6-pdr-dlkm-image-preflight.md) |
| `wcd939x_slave_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-wcd939x-slave/SOURCE.md) · [Código](../drivers/wcd939x_slave_dlkm/) | [Ensaio](wcd939x-slave-dlkm-device-trial.md) · [Auditoria](wcd939x-slave-dlkm-reconstruction.md) |
| `sync_fence` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-sync-fence/SOURCE.md) · [Código](../drivers/sync_fence/) | [Ensaio](sync-fence-device-trial.md) · [Auditoria](sync-fence-reconstruction.md) |
| `sdca_registers_dlkm` | 🟢 Boot e identidade / Boot and identity | [Fornecedor / Vendor](../references/coding-br-sdca-registers/SOURCE.md) · [Código](../drivers/sdca_registers_dlkm/) | [Ensaio](sdca-registers-dlkm-device-trial.md) · [Auditoria](sdca-registers-dlkm-reconstruction.md) |
| `smartpa_stat_dlkm` | 🟢 Boot, identidade e status / Boot, identity and status | [Fornecedor / Vendor](../references/coding-br-smartpa-stat/SOURCE.md) · [Código](../drivers/smartpa_stat_dlkm/) | [Ensaio](smartpa-stat-dlkm-device-trial.md) · [Auditoria](smartpa-stat-dlkm-reconstruction.md) · [Pré-verificação / Preflight](smartpa-stat-dlkm-image-preflight.md) |
| `pinctrl-spmi-mpp` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-pinctrl-spmi-mpp/SOURCE.md) · [Código](../drivers/pinctrl_spmi_mpp/) | [Ensaio](pinctrl-spmi-mpp-device-trial.md) · [Auditoria](pinctrl-spmi-mpp-reconstruction.md) |
| `qcom-pon` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-qcom-pon/SOURCE.md) · [Código](../drivers/qcom_pon/) | [Ensaio](qcom-pon-device-trial.md) · [Auditoria](qcom-pon-reconstruction.md) |
| `qcom_smd` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-qcom-smd/SOURCE.md) · [Código](../drivers/qcom_smd/) | [Ensaio](qcom-smd-device-trial.md) · [Auditoria](qcom-smd-reconstruction.md) |
| `leds-qcom-lpg` | 🟢 Boot e identidade / Boot and identity | [OnePlus SM8850](../references/linux-leds-qcom-lpg/SOURCE.md) · [Código](../drivers/leds_qcom_lpg/) | [Ensaio](leds-qcom-lpg-device-trial.md) · [Auditoria](leds-qcom-lpg-reconstruction.md) |
| `qcom_pd_mapper` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-qcom-pd-mapper/SOURCE.md) · [Código](../drivers/qcom_pd_mapper/) | [Ensaio](qcom-pd-mapper-device-trial.md) · [Auditoria](qcom-pd-mapper-reconstruction.md) |
| `qcom_pdr_msg` | 🟢 Boot, identidade e dependentes / Boot, identity and consumers | [Linux v6.12.23](../references/linux-qcom-pdr-msg/SOURCE.md) · [Código](../drivers/qcom_pdr_msg/) | [Ensaio](qcom-pdr-msg-device-trial.md) · [Auditoria](qcom-pdr-msg-reconstruction.md) · [Pré-verificação](qcom-pdr-msg-image-preflight.md) |
| `btpower` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/coding-br-btpower/SOURCE.md) · [Código](../drivers/btpower/) | [Ensaio](btpower-device-trial.md) · [Auditoria](btpower-reconstruction.md) |
| `governor_msm_adreno_tz` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/coding-br-governor-msm-adreno-tz/SOURCE.md) · [Código](../drivers/governor_msm_adreno_tz/) | [Ensaio](governor-msm-adreno-tz-device-trial.md) · [Auditoria](governor-msm-adreno-tz-reconstruction.md) |
| `governor_gpubw_mon` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/coding-br-governor-gpubw-mon/SOURCE.md) · [Código](../drivers/governor_gpubw_mon/) | [Ensaio](governor-gpubw-mon-device-trial.md) · [Auditoria](governor-gpubw-mon-reconstruction.md) |
| `msm_ext_display` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/coding-br-msm-ext-display/SOURCE.md) · [Código](../drivers/msm_ext_display/) | [Ensaio](msm-ext-display-device-trial.md) · [Auditoria](msm-ext-display-reconstruction.md) |
| `btfm_slim_codec` | 🟢 Boot e identidade / Boot and identity | [Fontes](../references/coding-br-btfm-slim-codec/SOURCE.md) · [Código](../drivers/btfm_slim_codec/) | [Ensaio](btfm-slim-codec-device-trial.md) · [Auditoria](btfm-slim-codec-reconstruction.md) |
| `qcom-rng` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-qcom-rng/SOURCE.md) · [Código](../drivers/qcom_rng/) | [Ensaio](qcom-rng-device-trial.md) · [Auditoria](qcom-rng-reconstruction.md) |
| `phy-qcom-eusb2-repeater` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-phy-qcom-eusb2-repeater/SOURCE.md) · [Código](../drivers/phy_qcom_eusb2_repeater/) | [Ensaio](phy-qcom-eusb2-repeater-device-trial.md) · [Auditoria](phy-qcom-eusb2-repeater-reconstruction.md) |
| `qti_qmi_sensor_v2` | 🟢 Boot e identidade / Boot and identity | [Linux e Qualcomm](../references/nx809j-qti-qmi-sensor-v2/SOURCE.md) · [Código](../drivers/qti-qmi-sensor-v2/) | [Ensaio](qti-qmi-sensor-v2-device-trial.md) · [Auditoria](qti-qmi-sensor-v2-reconstruction.md) |
| `qmi_helpers` | 🟢 Boot e identidade / Boot and identity | [Linux e Qualcomm](../references/nx809j-qmi-helpers/SOURCE.md) · [Código](../drivers/qmi-helpers/) | [Ensaio](qmi-helpers-device-trial.md) · [Auditoria](qmi-helpers-reconstruction.md) |
| `mhi_dev_satellite` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-mhi-dev-satellite/SOURCE.md) · [Código](../drivers/mhi-dev-satellite/) | [Ensaio](mhi-dev-satellite-device-trial.md) · [Auditoria](mhi-dev-satellite-reconstruction.md) |
| `qti_qmi_cdev` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-qti-qmi-cdev/SOURCE.md) · [Código](../drivers/qti-qmi-cdev/) | [Ensaio](qti-qmi-cdev-device-trial.md) · [Auditoria](qti-qmi-cdev-reconstruction.md) |
| `mhi_dev_uci` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-mhi-dev-uci/SOURCE.md) · [Código](../drivers/mhi-dev-uci/) | [Ensaio](mhi-dev-uci-device-trial.md) · [Auditoria](mhi-dev-uci-reconstruction.md) |
| `qrtr-mhi` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-qrtr-mhi/SOURCE.md) · [Código](../drivers/qrtr-mhi/) | [Ensaio](qrtr-mhi-device-trial.md) · [Auditoria](qrtr-mhi-reconstruction.md) |
| `qti-glink-adc` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-qti-glink-adc/SOURCE.md) · [Código](../drivers/qti-glink-adc/) | [Ensaio](qti-glink-adc-device-trial.md) · [Auditoria](qti-glink-adc-reconstruction.md) |
| `qti-ocp-notifier` | 🟢 Boot e identidade / Boot and identity | [LineageOS](../references/nx809j-qti-ocp-notifier/SOURCE.md) · [Código](../drivers/qti-ocp-notifier/) | [Ensaio](qti-ocp-notifier-device-trial.md) · [Auditoria](qti-ocp-notifier-reconstruction.md) |
| `microdump_collector` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-microdump-collector/SOURCE.md) · [Código](../drivers/microdump_collector/) | [Ensaio](microdump-collector-device-trial.md) · [Auditoria](microdump-collector-reconstruction.md) |
| `pcie-pdc` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-pcie-pdc/SOURCE.md) · [Código](../drivers/pcie-pdc/) | [Ensaio](pcie-pdc-device-trial.md) · [Auditoria](pcie-pdc-reconstruction.md) |
| `qti_devfreq_cdev` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-qti-devfreq-cdev/SOURCE.md) · [Código](../drivers/qti_devfreq_cdev/) | [Ensaio](qti-devfreq-cdev-device-trial.md) · [Auditoria](qti-devfreq-cdev-reconstruction.md) |
| `ddr_cdev` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-ddr-cdev/SOURCE.md) · [Código](../drivers/ddr_cdev/) | [Ensaio](ddr-cdev-device-trial.md) · [Auditoria](ddr-cdev-reconstruction.md) |
| `panel_event_notifier` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-panel-event-notifier/SOURCE.md) · [Código](../drivers/panel_event_notifier/) | [Ensaio](panel-event-notifier-device-trial.md) · [Auditoria](panel-event-notifier-reconstruction.md) |
| `qti_thermal_vendor_hooks` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-qti-thermal-vendor-hooks/SOURCE.md) · [Código](../drivers/qti_thermal_vendor_hooks/) | [Ensaio](qti-thermal-vendor-hooks-device-trial.md) · [Auditoria](qti-thermal-vendor-hooks-reconstruction.md) |
| `qcom_pil_info` | 🟢 Boot e identidade / Boot and identity | [Linux](../references/nx809j-qcom-pil-info/SOURCE.md) · [Código](../drivers/qcom_pil_info/) | [Ensaio](qcom-pil-info-device-trial.md) · [Auditoria](qcom-pil-info-reconstruction.md) |
| `coresight-dummy` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-coresight-dummy/SOURCE.md) · [Código](../drivers/coresight-dummy/) | [Ensaio](coresight-dummy-device-trial.md) · [Auditoria](coresight-dummy-legacy-reconstruction.md) |
| `smp2p_sleepstate` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-smp2p-sleepstate/SOURCE.md) · [Código](../drivers/smp2p_sleepstate/) | [Ensaio](smp2p-sleepstate-device-trial.md) · [Auditoria](smp2p-sleepstate-reconstruction.md) |
| `qrtr-smd` | 🟢 Boot e identidade / Boot and identity | [Qualcomm](../references/nx809j-qrtr-smd/SOURCE.md) · [Código](../drivers/qrtr_smd/) | [Ensaio](qrtr-smd-device-trial.md) · [Auditoria](qrtr-smd-reconstruction.md) |
| `qcom_edac` | 🟢 Boot e identidade / Boot and identity | [OnePlus SM8850](../references/linux-qcom-edac/SOURCE.md) · [Código](../drivers/qcom_edac/) | [Ensaio](qcom-edac-device-trial.md) · [Auditoria](qcom-edac-reconstruction.md) |
| `phy-generic` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-phy-generic/SOURCE.md) · [Código](../drivers/phy_generic/) | [Ensaio](phy-generic-device-trial.md) · [Auditoria](phy-generic-legacy-reconstruction.md) |
| `ledtrig-pattern` | 🟢 Boot, identidade e registro / Boot, identity and registration | [Linux v6.12.23](../references/linux-ledtrig-pattern/SOURCE.md) · [Código](../drivers/ledtrig_pattern/) | [Ensaio](ledtrig-pattern-device-trial.md) · [Testes e limites](ledtrig-pattern-reconstruction.md) |
| `reboot-mode` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-reboot-mode/SOURCE.md) · [Código](../drivers/reboot_mode/) | [Ensaio](reboot-mode-device-trial.md) · [Testes e limites](reboot-mode-reconstruction.md) |
| `stm_p_ost` | 🟢 Boot e identidade / Boot and identity | [Qualcomm v2 e v3, cabeçalho Linux](../references/qualcomm-stm-p-ost/SOURCE.md) · [Código adaptado](../drivers/stm_p_ost/) | [Ensaio](stm-p-ost-device-trial.md) · [Reconstrução](stm-p-ost-reconstruction.md) |
| `stm_heartbeat` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-stm-heartbeat/SOURCE.md) · [Código](../drivers/stm_heartbeat/) | [Ensaio](stm-heartbeat-device-trial.md) |
| `stm_ftrace` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12.23](../references/linux-stm-ftrace/SOURCE.md) · [Código](../drivers/stm_ftrace/) | [Ensaio](stm-ftrace-device-trial.md) |
| `stm_p_ost` entrega / delivery | ⚪ Pendente / Pending | [Plano e limites](stm-p-ost-reconstruction.md) | Nenhum vínculo ativado no ensaio de boot / No source linked during boot trial |
| `qcom_fdcvs` | 🟢 Boot e identidade / Boot and identity | [Análise do binário](../references/nx809j-qcom-fdcvs/SOURCE.md) · [Código](../drivers/qcom_fdcvs/) | [Ensaio](qcom-fdcvs-device-trial.md) · [Auditoria](qcom-fdcvs-reconstruction.md) |
| `qcom_voltage_adj` | 🟢 Boot e identidade / Boot and identity | [OnePlus SM8850](../references/nx809j-qcom-voltage-adj/SOURCE.md) · [Código](../drivers/qcom_voltage_adj/) | [Ensaio](qcom-voltage-adj-device-trial.md) · [Auditoria](qcom-voltage-adj-reconstruction.md) |
| `qti_dynamic_hw_trip` | 🟢 Boot e identidade / Boot and identity | [OnePlus SM8850](../references/nx809j-qti-dynamic-hw-trip/SOURCE.md) · [Código](../drivers/qti_dynamic_hw_trip/) | [Ensaio](qti-dynamic-hw-trip-device-trial.md) · [Auditoria](qti-dynamic-hw-trip-reconstruction.md) |
| `governor_msm_adreno_ro` | 🟢 Boot e identidade / Boot and identity | [Linux v6.12 e análise](../references/nx809j-governor-msm-adreno-ro/SOURCE.md) · [Código](../drivers/governor_msm_adreno_ro/) | [Ensaio](governor-msm-adreno-ro-device-trial.md) · [Auditoria](governor-msm-adreno-ro-reconstruction.md) · [Pré-verificação / Preflight](governor-msm-adreno-ro-image-preflight.md) |
| `q6_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J](../references/nx809j-q6-dlkm/SOURCE.md) · [Código](../drivers/q6_dlkm/) | [Ensaio](q6-dlkm-device-trial.md) · [Auditoria](q6-dlkm-reconstruction.md) |
| `tmecom-intf_dlkm` | 🟢 Boot e identidade / Boot and identity | [NX809J e Android MSM](../references/nx809j-tmecom-intf/SOURCE.md) · [Código](../drivers/tmecom_intf_dlkm/) | [Ensaio](tmecom-intf-device-trial.md) · [Auditoria](tmecom-intf-reconstruction.md) |
| `rproc_qcom_common` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-rproc-qcom-common/SOURCE.md) · [Código / Code](../drivers/rproc_qcom_common/) | [Ensaio](rproc-qcom-common-device-trial.md) · [Auditoria](rproc-qcom-common-reconstruction.md) |
| `ucsi_qti_glink` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-ucsi-qti-glink/SOURCE.md) · [Código / Code](../drivers/ucsi_qti_glink/) | [Ensaio](ucsi-qti-glink-device-trial.md) · [Auditoria](ucsi-qti-glink-reconstruction.md) |
| `sysmon_subsystem_stats` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-sysmon-subsystem-stats/SOURCE.md) · [Código / Code](../drivers/sysmon_subsystem_stats/) | [Ensaio](sysmon-subsystem-stats-device-trial.md) · [Auditoria](sysmon-subsystem-stats-reconstruction.md) |
| `qcom_stats` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-stats/SOURCE.md) · [Código / Code](../drivers/qcom_stats/) | [Ensaio](qcom-stats-device-trial.md) · [Auditoria](qcom-stats-reconstruction.md) |
| `qti_btl` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qti-btl/SOURCE.md) · [Código / Code](../drivers/qti_btl/) | [Ensaio](qti-btl-device-trial.md) · [Auditoria](qti-btl-reconstruction.md) |
| `cpuss_telemetry` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-cpuss-telemetry/SOURCE.md) · [Código / Code](../drivers/cpuss_telemetry/) | [Ensaio](cpuss-telemetry-device-trial.md) · [Auditoria](cpuss-telemetry-reconstruction.md) |
| `qcom_lpm_monitor` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-lpm-monitor/SOURCE.md) · [Código / Code](../drivers/qcom_lpm_monitor/) | [Ensaio](qcom-lpm-monitor-device-trial.md) · [Auditoria](qcom-lpm-monitor-reconstruction.md) |
| `qcom_sdei` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-sdei/SOURCE.md) · [Código / Code](../drivers/qcom_sdei/) | [Ensaio](qcom-sdei-device-trial.md) · [Auditoria](qcom-sdei-reconstruction.md) |
| `qti_ptd_share` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qti-ptd-share/SOURCE.md) · [Código / Code](../drivers/qti_ptd_share/) | [Ensaio](qti-ptd-share-device-trial.md) · [Auditoria](qti-ptd-share-reconstruction.md) |
| `qti_power_telemetry` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qti-power-telemetry/SOURCE.md) · [Código / Code](../drivers/qti_power_telemetry/) | [Ensaio](qti-power-telemetry-device-trial.md) · [Auditoria](qti-power-telemetry-reconstruction.md) |
| `qptf` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qptf/SOURCE.md) · [Código / Code](../drivers/qptf/) | [Ensaio](qptf-device-trial.md) · [Auditoria](qptf-reconstruction.md) |
| `lmh_stats` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-lmh-stats/SOURCE.md) · [Código / Code](../drivers/lmh_stats/) | [Ensaio](lmh-stats-device-trial.md) · [Auditoria](lmh-stats-reconstruction.md) |
| `gunyah_trace` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-gunyah-trace/SOURCE.md) · [Código / Code](../drivers/gunyah_trace/) | [Ensaio](gunyah-trace-device-trial.md) · [Auditoria](gunyah-trace-reconstruction.md) |
| `debugcc-alor` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-debugcc-alor/SOURCE.md) · [Código / Code](../drivers/debugcc-alor/) | [Ensaio](debugcc-alor-device-trial.md) · [Auditoria](debugcc-alor-reconstruction.md) |
| `slc_perfmon` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-slc-perfmon/SOURCE.md) · [Código / Code](../drivers/slc_perfmon/) | [Ensaio](slc-perfmon-device-trial.md) · [Auditoria](slc-perfmon-reconstruction.md) |
| `qcom_cache_allocation` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-cache-allocation/SOURCE.md) · [Código / Code](../drivers/qcom_cache_allocation/) | [Ensaio](qcom-cache-allocation-device-trial.md) · [Auditoria](qcom-cache-allocation-reconstruction.md) |

| `glink_probe` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-glink-probe/SOURCE.md) · [Código / Code](../drivers/glink_probe/) | [Ensaio](glink-probe-device-trial.md) · [Auditoria](glink-probe-reconstruction.md) |
| `cpucp_log` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-cpucp-log/SOURCE.md) · [Código / Code](../drivers/cpucp_log/) | [Ensaio](cpucp-log-device-trial.md) · [Auditoria](cpucp-log-reconstruction.md) |
| `dmesg_dumper` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-dmesg-dumper/SOURCE.md) · [Código / Code](../drivers/dmesg_dumper/) | [Ensaio](dmesg-dumper-device-trial.md) · [Auditoria](dmesg-dumper-reconstruction.md) |
| `gh_panic_notifier` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-gh-panic-notifier/SOURCE.md) · [Código / Code](../drivers/gh_panic_notifier/) | [Ensaio](gh-panic-notifier-device-trial.md) · [Auditoria](gh-panic-notifier-reconstruction.md) |
| `bcl_pmic5` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-bcl-pmic5/SOURCE.md) · [Código / Code](../drivers/bcl_pmic5/) | [Ensaio](bcl-pmic5-device-trial.md) · [Auditoria](bcl-pmic5-reconstruction.md) |

| `qcom_lpm` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-lpm/SOURCE.md) · [Código / Code](../drivers/qcom_lpm/) | [Ensaio](qcom-lpm-device-trial.md) · [Auditoria](qcom-lpm-reconstruction.md) |

| `pdr_interface` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-pdr-interface/SOURCE.md) · [Código / Code](../drivers/pdr_interface/) | [Ensaio](pdr-interface-device-trial.md) · [Auditoria](pdr-interface-reconstruction.md) |

| `rmnet_core` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-rmnet-core/SOURCE.md) · [Código / Code](../drivers/rmnet_core/) | [Ensaio](rmnet-core-device-trial.md) · [Auditoria](rmnet-core-reconstruction.md) |

| `qcom_glink` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-glink/SOURCE.md) · [Código / Code](../drivers/qcom_glink/) | [Ensaio](qcom-glink-device-trial.md) · [Auditoria](qcom-glink-reconstruction.md) |

| `ipanetm` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-ipanetm/SOURCE.md) · [Código / Code](../drivers/ipanetm/) | [Ensaio](ipanetm-device-trial.md) · [Auditoria](ipanetm-reconstruction.md) |

| `gh_tlmm_vm_mem_access` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-gh-tlmm-vm-mem-access/SOURCE.md) · [Código / Code](../drivers/gh_tlmm_vm_mem_access/) | [Ensaio](gh-tlmm-vm-mem-access-device-trial.md) · [Auditoria](gh-tlmm-vm-mem-access-reconstruction.md) |

| `phy-msm-m31-eusb2` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-phy-msm-m31-eusb2/SOURCE.md) · [Código / Code](../drivers/phy-msm-m31-eusb2/) | [Ensaio](phy-msm-m31-eusb2-device-trial.md) · [Auditoria](phy-msm-m31-eusb2-reconstruction.md) |

| `phy-msm-ssusb-qmp` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-phy-msm-ssusb-qmp/SOURCE.md) · [Código / Code](../drivers/phy-msm-ssusb-qmp/) | [Ensaio](phy-msm-ssusb-qmp-device-trial.md) · [Auditoria](phy-msm-ssusb-qmp-reconstruction.md) |

| `phy-qcom-m31-eusb2` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-phy-qcom-m31-eusb2/SOURCE.md) · [Código / Code](../drivers/phy-qcom-m31-eusb2/) | [Ensaio](phy-qcom-m31-eusb2-device-trial.md) · [Auditoria](phy-qcom-m31-eusb2-reconstruction.md) |

| `slimbus` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-slimbus/SOURCE.md) · [Código / Code](../drivers/slimbus/) | [Ensaio](slimbus-device-trial.md) · [Auditoria](slimbus-reconstruction.md) |

| `bam_dma` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-bam-dma/SOURCE.md) · [Código / Code](../drivers/bam_dma/) | [Ensaio](bam_dma-device-trial.md) · [Auditoria](bam-dma-reconstruction.md) |

| `phy-qcom-qmp-combo` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-phy-qcom-qmp-combo/SOURCE.md) · [Código / Code](../drivers/phy-qcom-qmp-combo/) | [Ensaio](phy-qcom-qmp-combo-device-trial.md) · [Auditoria](phy-qcom-qmp-combo-reconstruction.md) |

| `coresight-cti` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-coresight-cti/SOURCE.md) · [Código / Code](../drivers/coresight-cti/) | [Ensaio](coresight-cti-device-trial.md) · [Auditoria](coresight-cti-reconstruction.md) |

| `coresight-tpdm` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-coresight-tpdm/SOURCE.md) · [Código / Code](../drivers/coresight-tpdm/) | [Ensaio](coresight-tpdm-device-trial.md) · [Auditoria](coresight-tpdm-reconstruction.md) |

| `zsmalloc` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-zsmalloc/SOURCE.md) · [Código / Code](../drivers/zsmalloc/) | [Ensaio](zsmalloc-device-trial.md) · [Auditoria](zsmalloc-reconstruction.md) |

| `usb_f_cdev` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-usb-f-cdev/SOURCE.md) · [Código / Code](../drivers/usb-f-cdev/) | [Ensaio](usb-f-cdev-device-trial.md) · [Auditoria](usb-f-cdev-reconstruction.md) |

| `usb_f_ccid` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-usb-f-ccid/SOURCE.md) · [Código / Code](../drivers/usb-f-ccid/) | [Ensaio](usb-f-ccid-device-trial.md) · [Auditoria](usb-f-ccid-reconstruction.md) |

| `usb_f_qdss` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-usb-f-qdss/SOURCE.md) · [Código / Code](../drivers/usb-f-qdss/) | [Ensaio](usb-f-qdss-device-trial.md) · [Auditoria](usb-f-qdss-reconstruction.md) |

| `usb_f_gsi` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-usb-f-gsi/SOURCE.md) · [Código / Code](../drivers/usb-f-gsi/) | [Ensaio](usb-f-gsi-device-trial.md) · [Auditoria](usb-f-gsi-reconstruction.md) |

| `msm_sysstats` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-msm-sysstats/SOURCE.md) · [Código / Code](../drivers/msm-sysstats/) | [Ensaio](msm-sysstats-device-trial.md) · [Auditoria](msm-sysstats-reconstruction.md) |

| `qti_pmic_glink` | 🟠 Parcial / Partial, export CRC, 15/15 funções / functions, 61/61 CRCs | [Fontes / Sources](../references/nx809j-qti-pmic-glink/SOURCE.md) · [Código / Code](../drivers/qti-pmic-glink/) | [Auditoria / Audit](qti-pmic-glink-reconstruction.md) |

| `qcom_spss` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-spss/SOURCE.md) · [Código / Code](../drivers/qcom-spss/) | [Ensaio](qcom-spss-device-trial.md) · [Auditoria](qcom-spss-reconstruction.md) |

| `bwmon` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-bwmon/SOURCE.md) · [Código / Code](../drivers/bwmon/) | [Ensaio](bwmon-device-trial.md) · [Auditoria](bwmon-reconstruction.md) |

| `qcom-spmi-adc5-gen3` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-qcom-spmi-adc5-gen3/SOURCE.md) · [Código / Code](../drivers/qcom-spmi-adc5-gen3/) | [Ensaio](qcom-spmi-adc5-gen3-device-trial.md) · [Auditoria](qcom-spmi-adc5-gen3-reconstruction.md) |

| `zte_reboot_ext` | 🟠 Parcial offline, 8/14 funções em bytes / raw functions, 32/32 CRCs, 4.453 cenários / scenarios | [Fontes / Sources](../references/nx809j-zte-reboot-ext-review/SOURCE.md) · [Código / Code](../drivers/zte_reboot_ext/) | [Revisão / Review](zte-reboot-ext-partial.md) |

| `bt_fm_swr` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-bt-fm-swr/SOURCE.md) · [Código / Code](../drivers/bt_fm_swr/) | [Ensaio](bt_fm_swr-device-trial.md) · [Auditoria](bt-fm-swr-reconstruction.md) |

| `btfmcodec` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-btfmcodec/SOURCE.md) · [Código / Code](../drivers/btfmcodec/) | [Ensaio](btfmcodec-device-trial.md) · [Auditoria](btfmcodec-reconstruction.md) |

| `msm_geni_serial` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-msm-geni-serial/SOURCE.md) · [Código / Code](../drivers/msm-geni-serial/) | [Ensaio](msm-geni-serial-device-trial.md) · [Auditoria](msm-geni-serial-reconstruction.md) |

## Atualização contínua / Ongoing updates

Ao encontrar uma nova fonte, registre o endereço, versão ou commit, licença, hash e arquivo local. Indique se foi usada ou apenas consultada. Ao validar um driver, atualize este registro, o README, o painel e o relatório do driver com os resultados, limites e evidências. Preserve o estado pendente de funções ainda não testadas.

When a new source is found, record its URL, version or commit, license, hash and local file. Mark whether it was used or reviewed. After a driver passes validation, update this log, the README, dashboard and driver report with results, limitations and evidence. Keep untested functions marked pending.

| `msm_hw_fence` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-msm-hw-fence/SOURCE.md) · [Código / Code](../drivers/msm-hw-fence/) | [Ensaio](msm-hw-fence-device-trial.md) · [Auditoria](msm-hw-fence-reconstruction.md) |

| `rmnet_ctl` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-rmnet-ctl/SOURCE.md) · [Código / Code](../drivers/rmnet-ctl/) | [Ensaio](rmnet-ctl-device-trial.md) · [Auditoria](rmnet-ctl-reconstruction.md) |

| `ipclite_test` | 🟡 Offline, layout normalizado / normalized, 24/24 funções / functions, 45/45 CRCs | [Fontes / Sources](../references/nx809j-ipclite-test/SOURCE.md) · [Código / Code](../drivers/ipclite-test/) | [Auditoria / Audit](ipclite-test-reconstruction.md) |

| `ipclite` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-ipclite/SOURCE.md) · [Código / Code](../drivers/ipclite/) | [Ensaio](ipclite-device-trial.md) · [Auditoria](ipclite-reconstruction.md) |

| `spss_utils` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-spss-utils/SOURCE.md) · [Código / Code](../drivers/spss-utils/) | [Ensaio](spss-utils-device-trial.md) · [Auditoria](spss-utils-reconstruction.md) |

**Revisão de btpower.** A declaração CNSS agora vem do provedor público e seu CRC coincide com o original. A sondagem pinctrl reproduziu `0xd7c04c7b`. A compilação revisada mantém 55/55 funções e 97 entradas de versão. Os provedores AOSS, pinctrl e rfkill ainda foram atribuídos por inferência. [Relatório](btpower-reconstruction.md) · [Sondagem](../validation/btpower-pinctrl-abi-probe.json). Nada foi instalado. / The revised build retains 55/55 functions and 97 version entries. AOSS, pinctrl and rfkill ownership remains inferred. Nothing was installed.

**Revisão SLIM.** A sondagem com os tipos privados públicos reproduziu três CRCs de exportação do `slimbus` original. Os três provedores de `btfm_slim_codec` foram conferidos diretamente. [Relatório](btfm-slim-codec-reconstruction.md) · [Sondagem](../validation/btfm-slim-abi-probe.json). Nada foi instalado. / The public private-type definitions reproduced three stock SLIM export CRCs. Nothing was installed.

**Revisão Adreno.** As declarações SCM/QTEE reproduziram 12/12 CRCs em sondagem local. A propriedade dos símbolos pelo provedor `qcom-scm` permanece inferida. [Relatório](governor-msm-adreno-tz-reconstruction.md) · [Sondagem](../validation/governor-msm-adreno-tz-abi-probe.json). Nada foi instalado. / SCM/QTEE declarations reproduced 12/12 CRCs in a local probe. Provider ownership remains inferred. Nothing was installed.

**Revisão IPC.** Os tipos de log reproduziram três CRCs de `rmnet_ctl` e dois de `msm_geni_serial`. A atribuição ao provedor permanece inferida. [Sondagem](../validation/ipc-logging-abi-probe.json). Nada foi instalado. / IPC types reproduced three and two stock CRCs respectively. Provider ownership remains inferred. Nothing was installed.

**AW882xx.** `aw882xx_dlkm` coincidiu em 294/294 funções e 77/77 CRCs de importação. Sete verificações simuladas passaram. Nada foi instalado. / The module matched 294/294 functions and 77/77 import CRCs. Seven simulated checks passed. Nothing was installed. [Fontes / Sources](../references/nx809j-aw882xx/SOURCE.md) · [Código / Code](../drivers/aw882xx_dlkm/) · [Auditoria / Audit](aw882xx-dlkm-reconstruction.md).

**WCD core.** `wcd_core_dlkm` coincidiu em 53/53 funções, 57/57 CRCs de importação e 27/27 de exportação. A propriedade do provedor pinctrl permanece inferida. Nada foi instalado. / The provider ownership remains inferred. Nothing was installed. [Fontes / Sources](../references/nx809j-wcd-core/SOURCE.md) · [Auditoria / Audit](wcd-core-dlkm-reconstruction.md).

**HFI core.** `msm_hfi_core` coincidiu em 113/113 funções, 94/94 CRCs de importação e 10/10 de exportação. A adaptação de estado foi conferida pela desmontagem. Nada foi instalado. / The state adaptation was checked against disassembly. Nothing was installed. [Fontes / Sources](../references/nx809j-msm-hfi-core/SOURCE.md) · [Auditoria / Audit](msm-hfi-core-reconstruction.md).

| `spcom` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-spcom-qualcomm/SOURCE.md) · [Código / Code](../drivers/spcom-qualcomm/) | [Ensaio](spcom-qualcomm-device-trial.md) · [Auditoria](spcom-qualcomm-reconstruction.md) |

| `hvc_gunyah` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-hvc-gunyah/SOURCE.md) · [Código / Code](../drivers/hvc-gunyah/) | [Ensaio](hvc-gunyah-device-trial.md) · [Auditoria](hvc-gunyah-reconstruction.md) |

| `mpam` | 🟢 Boot e identidade / Boot and identity | [Fontes / Sources](../references/nx809j-mpam/SOURCE.md) · [Código / Code](../drivers/mpam/) | [Ensaio](mpam-driver-device-trial.md) · [Auditoria](mpam-driver-reconstruction.md) |

**QRTR Gunyah.** 12/12 funções / functions, 58/58 CRCs, 11/15 tipos externos / external types. A revisão de quatro tipos permanece pendente / Four types remain under review. Nada foi instalado / Nothing was installed. [Fontes / Sources](../references/nx809j-qrtr-gunyah/SOURCE.md) · [Código / Code](../drivers/qrtr-gunyah-reconstructed/) · [Auditoria / Audit](qrtr-gunyah-reconstruction.md).

**Pesquisa Realme / Realme research.** A tentativa de IRQ coincidiu em 6/20 funções e a de bateria em 9/127. A bateria manteve um símbolo sem resolução. / The IRQ trial matched 6/20 functions and the battery trial 9/127. The battery trial retained an unresolved symbol. [Fontes e limites / Sources and limits](../references/nx809j-realme-source-review/SOURCE.md).

**Pesquisa OnePlus / OnePlus research.** Bateria 10/127, Q6V5 9/22 e I3C 17/74 funções coincidentes. / Battery, Q6V5 and I3C matched 10/127, 9/22 and 17/74 functions. [Fontes e ensaios / Sources and trials](../references/nx809j-oneplus-source-review/SOURCE.md).

**Repetidor eUSB2 / eUSB2 repeater.** A base OnePlus coincidiu em 6/19 funções e 24/44 CRCs. O original inclui uma estrutura adicional de ajuste Nubia. / The OnePlus base matched 6/19 functions and 24/44 CRCs. Stock includes an additional Nubia tuning framework. [Fontes / Sources](../references/nx809j-oneplus-source-review/SOURCE.md).


**Q6V5 PAS.** 36/36 funções / functions, 142/142 CRCs, 1/1 exportação / export. Revisão de três tipos externos pendente / Three external types remain under review. Nada foi instalado / Nothing was installed. [Fontes / Sources](../references/nx809j-q6v5-pas/SOURCE.md) · [Código / Code](../drivers/q6v5-pas-reconstructed/) · [Auditoria / Audit](q6v5-pas-reconstruction.md).


**qcom_q6v5, tentativa parcial / partial trial.** 18/22 funções / functions, 47/47 CRCs importados / imports, 13/13 exportados / exports. Quatro funções diferem em bytes. A emulação comparou 17.115 cenários sem divergências nos campos observados. / Four functions differ in bytes. Emulation compared 17,115 scenarios with no differences in the observed fields. Nada foi instalado / Nothing was installed. [Relatório / Report](qcom-q6v5-oneplus-trial.md).

**ADSP sleep monitor.** 34/34 funções e 71/71 CRCs coincidem offline. A sondagem reproduziu o CRC de `qcom_smem_get`. O provedor permanece inferido e o aparelho não foi alterado. / The type CRC matches, with provider ownership inferred. No device changes. [Revisão / Review](adsp-sleepmon-review.md).

**Nubia hardware version.** Reconstrução parcial com 25/25 CRCs importados, 4/5 exportados e 8.545 cenários simulados sem divergências observadas. O tipo RF e a equivalência integral permanecem pendentes. Nada foi instalado. / Partial reconstruction, with the RF type and full equivalence still pending. [Auditoria / Audit](nubia-hw-version-review.md).

**zlog_test.** 18/18 CRCs importados com o provedor original e 960 sequências simuladas coincidentes. A integração com o provedor reconstruído e o ciclo de vida das filas permanecem pendentes. Nada foi instalado. / Partial, with integration and workqueue lifetime pending. [Revisão / Review](zlog-test-review.md).

**ftmmod.** 16/16 CRCs importados e 768 cenários simulados coincidentes. Firmware e hardware permanecem sem validação. Nada foi instalado. / Partial, with firmware and hardware unverified. [Revisão / Review](ftmmod-review.md).

**soc_fan.** 41/41 CRCs importados e 3.276 cenários simulados coincidentes. Quatro de 15 funções coincidem em bytes. Limpeza de recursos, hardware e equivalência integral permanecem pendentes. Nada foi instalado. / Partial, with resource cleanup, hardware and full equivalence pending. [Revisão / Review](soc-fan-review.md) · [Fontes / Sources](../references/nx809j-soc-fan/SOURCE.md).

**st54jese.** 49/49 CRCs importados e 4.608 cenários de alimentação simulados coincidentes. Sete de 23 funções coincidem em bytes. SPI, ioctl e hardware permanecem pendentes. Nada foi instalado. / Partial, with SPI, ioctl and hardware pending. [Revisão / Review](st54jese-review.md) · [Fontes / Sources](../references/nx809j-st54jese/SOURCE.md).

**st54jnfc, revisão pontual / scoped review.** A rotina `st21nfc_ping` coincidiu em 1.872 cenários simulados. O objeto diagnóstico não registra um driver e o restante permanece pendente. Nada foi instalado. / Only the ping routine matched in simulation. [Revisão / Review](st54jnfc-ping-review.md) · [Fontes / Sources](../references/nx809j-st54jnfc/SOURCE.md).

**st54jnfc, candidata parcial / partial candidate.** [14.808 cenários simulados](st54jnfc-review.md) coincidiram, com 54 CRCs compartilhados iguais. A comparação integral diverge e o hardware permanece sem validação. Nada foi instalado. / Full equivalence and hardware remain unverified.

**Repetidor eUSB2 parcial / partial.** [2.929 cenários simulados](repeater-eusb2-review.md) coincidiram. Um CRC de exportação e a integração real permanecem pendentes. Nada foi instalado. / One export CRC and real integration remain pending.

**AWP1921.** 35/35 CRCs importados e 14/14 etiquetas KCFI coincidem. A emulação executou 1.064 cenários, com dez diferenças deliberadas de segurança e nenhuma diferença inexplicada nos campos observados. Hardware e concorrência permanecem sem validação. Nada foi instalado. / Partial, with hardware and concurrency unverified. [Revisão / Review](awp1921-review.md).

**gpio_keys_nubia · revisão offline atualizada.** 64/64 CRCs de importação e 21/21 etiquetas KCFI coincidem. Os 56.592 cenários simulados passaram nos campos observados. Cinco compilações idênticas. [Boot, identidade e chave Game Space validados](gpio-keys-nubia-device-trial.md). Despertar e equivalência integral permanecem pendentes. / Boot, identity and Game Space switch verified; wakeup and full equivalence remain unverified. [Revisão](gpio-keys-nubia-review.md) · [Resumo](../validation/gpio-keys-nubia-next-summary.json) · [Fontes](../references/nx809j-gpio-keys-nubia/SOURCE.md).

**zte_reboot_ext, revisão adicional / additional review.** O retorno de `fill_nvmem_buf` recuperou 11/14 funções idênticas em bytes. Os 3.673 cenários ARM64 passaram, incluindo a comparação das chamadas de cópia e preenchimento. As seções normalizadas ainda diferem. Nada foi instalado. / Eleven of fourteen functions match, with runtime differences remaining. [Revisão / Review](zte-reboot-ext-partial.md).

**AW86320.** 12 rotinas selecionadas, 17/17 CRCs compartilhados e 1.569 cenários simulados coincidentes. Nenhuma função coincide em bytes. Integração e hardware pendentes. Nada foi instalado. / Selected routines passed in simulation. Full integration remains pending. [Revisão / Review](aw86320-core-review.md) · [Fontes / Sources](../references/nx809j-aw86320-core/SOURCE.md).

**AW86320, revisão ampliada / extended review.** Sondagem, firmware, controles e registro adicionados. 2.084 cenários simulados e 23/23 etiquetas KCFI coincidem. Apenas 4/37 funções coincidem em bytes. Nada foi instalado. / Full equivalence and hardware remain unverified. [Revisão / Review](aw86320-core-review.md) · [Fontes / Sources](../references/nx809j-aw86320-core/SOURCE.md).

**snd-usb-audio-qmi parcial / partial.** 17/22 funções nomeadas, 37/37 CRCs compartilhados, três descritores QMI e 12.759 cenários simulados coincidem. Duas funções coincidem em bytes. Registro, processamento completo das mensagens, integração e hardware permanecem pendentes. Nada foi instalado. / Registration, full message handling, integration and hardware remain pending. [Revisão / Review](snd-usb-audio-qmi-core-review.md) · [Fontes / Sources](../references/nx809j-snd-usb-audio-qmi-core/SOURCE.md).

**snd-usb-audio-qmi, plataforma / platform.** 20 comparações simuladas de inicialização, registro e liberação coincidem, além dos 12.759 cenários auxiliares. 50/50 CRCs compartilhados e três descritores QMI conferem. A integração e o processamento completo permanecem pendentes. Nada foi instalado. / Integration and full processing remain pending. [Revisão / Review](snd-usb-audio-qmi-core-review.md).

**snd-usb-audio-qmi, candidata ampliada / extended candidate.** 22/22 funções nomeadas, 64/64 CRCs compartilhados e 7/7 etiquetas KCFI. Passaram 20 casos de plataforma, 62 de despacho e 19 de descritores. Recursos coincidiram em 23/26 casos, com três diferenças de limpeza documentadas. O `vermagic` diverge e o hardware permanece sem validação. Nada foi instalado. / Loading and hardware remain unverified. [Revisão / Review](snd-usb-audio-qmi-core-review.md).

**qpace_drv, candidata offline / offline candidate.** 22/22 funções nomeadas presentes, 20/22 iguais em bytes brutos, 44/44 CRCs de importação e 10/10 de exportação iguais. Os 1.856 cenários simulados coincidiram. O runtime normalizado e o `vermagic` diferem. Hardware e carregamento permanecem pendentes. Nada foi instalado. / Hardware and loading remain unverified. [Revisão / Review](qpace-drv-review.md) · [Fontes / Sources](../references/oneplus-sm8845-qpace/SOURCE.md).

**wcd_usbss_i2c, candidata parcial / partial candidate.** 42/42 nomes presentes, 28/42 funções iguais em bytes brutos, 69/69 CRCs de importação e 12/12 de exportação. Passaram 7.268 casos simulados de I2C, permissões de registradores, trabalho analógico e notificadores. O runtime e o `vermagic` diferem. Sondagem completa e hardware permanecem pendentes. Nada foi instalado. / Full probe and hardware remain unverified. [Revisão / Review](wcd-usbss-i2c-review.md) · [Fontes / Sources](../references/oneplus-sm8850-wcd-usbss/SOURCE.md).

**adsp_sleepmon, revisão ampliada / extended review.** 34/34 funções e 71/71 CRCs de importação conferem. Os 9.184 casos simulados de controles, suspensão e áudio coincidiram. A origem de `qcom_smem_get` permanece inferida. Comunicação real e hardware pendentes. Nada foi instalado. / Real communication and hardware remain unverified. [Revisão / Review](adsp-sleepmon-review.md) · [Fontes / Sources](../references/nx809j-adsp-sleepmon-review/SOURCE.md).

**icnss2, candidata offline / offline candidate.** 238/238 funções coincidem em bytes brutos, 298/298 CRCs de importação e 60/60 de exportação conferem. Passaram 434 casos simulados. A comparação normalizada e o Wi-Fi real permanecem pendentes. Nada foi instalado. / Normalized runtime and real Wi-Fi remain unverified. [Revisão / Review](icnss2-review.md) · [Fontes / Sources](../references/oneplus-sm8850-icnss2/SOURCE.md).

**pci-msm-drv, candidata offline / offline candidate.** 177/177 funções coincidem em bytes brutos, 201/201 CRCs de importação e 16/16 de exportação conferem. Passaram 512 casos simulados de escrita mascarada. O runtime normalizado e o PCIe real permanecem pendentes. Nada foi instalado. / Normalized runtime and real PCIe remain unverified. [Revisão / Review](pci-msm-drv-review.md) · [Fontes / Sources](../references/oneplus-sm8850-pci-msm/SOURCE.md).

**fp_goodix, candidata offline parcial / partial offline candidate.** 30/30 funções presentes, 25/30 idênticas em bytes brutos, 74/74 CRCs de importação e 23/23 etiquetas KCFI coincidem. Passaram 270 casos ARM64 selecionados e duas execuções dos testes de host. O runtime completo e o sensor real permanecem pendentes. Nada foi instalado. / Full runtime and the physical sensor remain unverified. [Revisão / Review](fp-goodix-review.md) · [Fontes / Sources](../references/coding-br-fp-goodix/SOURCE.md).

**pm_debug, reconstrução parcial / scoped reconstruction.** 24/37 símbolos com implementações selecionadas, 10 com bytes brutos idênticos e 4.508 casos simulados. Duas compilações do objeto coincidiram. Filtros de rede, estatísticas e integração permanecem pendentes. Nenhum módulo carregável foi produzido ou instalado. / Network filters, statistics and integration remain pending. [Revisão / Review](pm-debug-review.md) · [Fontes / Sources](../references/nx809j-pm-debug/SOURCE.md).

**wcd_usbss_i2c, revisão ampliada / extended review.** 31/42 funções iguais em bytes brutos, 69/69 CRCs de importação e 12/12 de exportação. Passaram 14.308 casos simulados, incluindo 5.760 transições de comutação. Duas compilações limpas coincidiram. Sondagem completa, proteção contra surtos e hardware permanecem pendentes. Nada foi instalado. / Full probe, surge handling and hardware remain unverified. [Revisão / Review](wcd-usbss-i2c-review.md) · [Fontes / Sources](../references/oneplus-sm8850-wcd-usbss/SOURCE.md).

**wcd_usbss_i2c, sondagem e surtos / probe and surge.** 32/42 funções iguais em bytes brutos, 69/69 CRCs de importação e 12/12 de exportação, sem importações extras. Passaram 16.320 casos simulados, incluindo 12 de inicialização, 720 de IRQ SDAM e 1.280 de uma iteração de surtos. Duas compilações limpas coincidiram. A integração física e a concorrência permanecem pendentes. Nada foi instalado. / Physical integration and concurrency remain unverified. [Revisão / Review](wcd-usbss-i2c-review.md).

**ipanetm, revisão ampliada / extended review.** 2/2 funções, 8/8 CRCs de importação, runtime normalizado e metadados coincidem na configuração isolada. Passaram 72 casos ARM64 e oito testes de host. Duas compilações limpas coincidiram. A propriedade do provedor IPC permanece inferida e o hardware sem teste. Nada foi instalado. / IPC provider ownership remains inferred and hardware untested. [Revisão / Review](ipanetm-reconstruction.md).

**debugcc-alor, revisão ampliada / extended review.** 2/2 funções, 12/12 CRCs de importação, runtime normalizado e metadados coincidem na configuração isolada. Passaram 106 cenários ARM64 e nove verificações de tabelas. Duas compilações limpas coincidiram. Os provedores de relógio permanecem inferidos e o hardware sem teste. Nada foi instalado. / Clock providers remain inferred and hardware untested. [Revisão / Review](debugcc-alor-reconstruction.md).

**qcom_sdei, revisão ampliada / extended review.** 7/7 funções, 14/14 CRCs de importação, runtime normalizado e metadados coincidem na configuração isolada. Dez cenários de ciclo de vida e dois de callbacks passaram em ARM64 com firmware simulado. Duas compilações limpas coincidiram. Firmware e hardware reais permanecem sem teste. Nada foi instalado. / Real firmware and hardware remain untested. [Revisão / Review](qcom-sdei-reconstruction.md).

**AWP1921, revisão de diagnósticos / diagnostic review.** 85 cenários de mensagens selecionadas coincidiram. Nome, licença, dependências, alias e `vermagic` coincidem. 2/21 funções coincidem em bytes, com 35/35 CRCs de importação e 14/14 etiquetas KCFI. Os 1.064 cenários de comportamento mantêm dez diferenças de segurança documentadas. Runtime, concorrência e hardware permanecem pendentes. Nada foi instalado. / Full runtime and hardware remain unverified. [Revisão / Review](awp1921-review.md).

**nubia_hw_version, revisão KCFI / KCFI review.** Os nomes inferidos das estruturas recuperaram 19/19 etiquetas KCFI. 25/25 CRCs de importação e 4/5 de exportação coincidem. Os 8.545 cenários simulados passaram. O CRC RF, runtime e hardware permanecem pendentes. Nada foi instalado. / RF export CRC, runtime and hardware remain unverified. [Revisão / Review](nubia-hw-version-review.md).

**ftmmod, revisão do buffer / buffer review.** A análise do provedor SCM identificou uma escrita até 0x6f. O buffer foi ampliado para 0x70 e a simulação anterior reproduziu falha de canário. Passaram 768 cenários de comportamento e diagnósticos, 16/16 CRCs e 9/9 etiquetas KCFI. O runtime ainda diverge. Nada foi instalado. / Hardware and firmware remain unverified. [Revisão / Review](ftmmod-review.md).

**pm8941-pwrkey, revisão de diagnósticos / diagnostic review.** 48/48 CRCs de importação e 13/13 prefixos KCFI emitidos coincidem em 15 funções examinadas. Passaram 455 cenários comparativos com mensagens e argumentos, quatro diferenças deliberadas de temporizador e um teste de limpeza. Duas compilações limpas coincidem. A candidata permanece parcial e não foi instalada. / Hardware, concurrency and loading remain unverified. [Revisão / Review](pm8941-pwrkey-reconstruction.md).

**msm_show_resume_irq, ciclo de vida / lifecycle.** 41/41 CRCs importados, 906 cenários comparativos e 12 casos de ciclo de vida passaram. A fila agora precede a publicação de sysfs. O CRC de `tracepoint_srcu` continua inferido. Duas compilações coincidiram. Nada foi instalado. / Target CRC, concurrency and hardware remain unverified. [Revisão / Review](msm-show-resume-irq-reconstruction.md).

**zte_reboot_ext, revisão de registro / registration review.** A candidata evita desregistrar um kretprobe cujo registro falhou. Passaram 4.453 casos, incluindo quatro diferenças deliberadas de limpeza e oito comparações de argumentos de pânico. 32/32 CRCs coincidem. A equivalência integral e o hardware permanecem pendentes. Nada foi instalado. / Full equivalence and hardware remain unverified. [Revisão / Review](zte-reboot-ext-partial.md).

**soc_fan, ciclo de vida / lifecycle.** 41/41 CRCs e 12/12 prefixos KCFI coincidem. Passaram 3.072 casos de controle, 228 de inicialização e uma remoção ativa emulada. A candidata libera recursos em falhas e na remoção. Há diferenças deliberadas de inicialização. Reguladores compartilhados e hardware permanecem pendentes. Nada foi instalado. / Shared regulators and hardware remain unverified. [Revisão / Review](soc-fan-review.md).

**st54jese, mensagens SPI / SPI messages.** Passaram 938 comparações ARM64 de mensagens e do auxiliar ioctl, com layouts verificados por sondagem local. Os 4.608 casos de alimentação também coincidem. 49/49 CRCs conferem. Despacho completo, ciclo de vida e hardware permanecem pendentes. Nada foi instalado. / Full dispatch, lifecycle and hardware remain unverified. [Revisão / Review](st54jese-review.md).

**st54jese, controles ioctl / ioctl controls.** Mais 3.360 casos de despacho coincidiram em emulação, incluindo controles escalares e mensagens com falhas simuladas. O layout e os números de comando foram conferidos na compilação local. Registro, remoção, concorrência e hardware permanecem pendentes. Nada foi instalado. / Lifecycle and hardware remain unverified. [Revisão / Review](st54jese-review.md).

**st54jese, abertura e fechamento / open and release.** Foram comparados 64 cenários. Corrigidos o retorno na falha da terceira alocação e a referência inválida quando o dispositivo não existe. A candidata libera a memória no último fechamento após remoção simulada em dois casos. Registro e remoção reais continuam pendentes. Nada foi instalado. / Real registration and removal remain unverified. [Revisão / Review](st54jese-review.md).

**st54jese, registro e remoção / registration and removal.** Corrigidos o limite de um dispositivo e a preparação de chip select de 20 µs. Passaram 10.240 cenários simulados. Erros de GPIO continuam ignorados como no original e exigem revisão antes de testes físicos. Nada foi instalado. / GPIO error handling and physical operation remain unresolved. [Revisão / Review](st54jese-review.md).

**st54jese, propriedade de GPIO / GPIO ownership.** A candidata agora propaga erros, desfaz solicitações parciais e libera GPIOs na remoção. Passaram 25.920 cenários de registro, 6 de desconexão e 80 de leitura e escrita simulados. Os 49 CRCs do original coincidem e há um import adicional para liberação. Concorrência real e hardware permanecem pendentes. Nada foi instalado. / Real concurrency and hardware remain untested. [Revisão / Review](st54jese-review.md).

**altmode-glink, logging / logging ownership.** A leitura do aparelho confirmou `qcom_ipc_logging` para os três símbolos. Os CRCs de importação coincidem em 40 consumidores originais. O binário do provedor e seus CRCs em execução permanecem sem verificação direta. Nenhuma instalação ocorreu. / Live ownership was observed read-only. [Revisão / Review](altmode-glink-reconstruction.md).

**ipanetm, propriedade IPC / IPC ownership.** A mesma leitura do NX809J confirmou o proprietário de `ipc_log_string`. Duas compilações reproduziram a candidata anterior. O binário do provedor e o funcionamento físico permanecem sem teste. / The provider binary and physical operation remain unverified. [Revisão / Review](ipanetm-reconstruction.md).

**stm_core, composição e escrita / composition and writes.** A inclusão de `policy.o` resolveu a falha de build. 47/54 funções idênticas, 72/72 CRCs de importação e 9/9 de exportação. Passaram 714 cenários e dois testes de rejeição KCFI. Políticas e hardware permanecem pendentes. Nada foi instalado. / Policy setup and hardware remain unverified. [Revisão / Review](stm-core-reconstruction.md).

**coresight-tmc, comparação offline / offline comparison.** A espera e o contador foram ajustados conforme o original. 112/112 funções, 141/141 CRCs de importação e 11/11 de exportação coincidem. Passaram as comparações normalizadas e 15 verificações de layout. Duas compilações limpas coincidiram. O provedor IOMMU permanece inferido. Sem assinatura ou instalação. / Hardware and concurrency remain unverified. [Revisão / Review](coresight-tmc-reconstruction.md).

**icnss2, comparação normalizada / normalized comparison.** 238/238 funções, 298/298 CRCs de importação e 60/60 de exportação coincidem. Tabelas GPIO, referências, alternativas e dados foram comparados. Sete linhas de BUG e 14 linhas de etiquetas de alocação diferem e estão registradas. Os testes de rejeição do comparador passaram. Duas compilações limpas coincidiram. Quatro provedores continuam inferidos. Sem assinatura ou instalação. / Physical Wi-Fi and kernel acceptance remain untested. [Revisão / Review](icnss2-review.md).

**cnss2, comparação offline / offline comparison.** 511/511 funções normalizadas, 488/511 em bytes brutos, 372/372 CRCs de importação e 78/78 de exportação coincidem. Duas compilações limpas coincidiram. As diferenças de linhas de diagnóstico estão registradas. A sondagem somente leitura encontrou CNSS2 carregado com Wi-Fi ativo, sem identificação da candidata. Sem assinatura ou instalação. Hardware e aceitação pelo kernel permanecem pendentes. / Physical operation and kernel acceptance remain unverified. [Revisão / Review](cnss2-review.md).

**qca_cld3_peach_v2, revisão parcial / partial review.** Os 595/595 CRCs de importação e os metadados coincidem. Restam 63 nomes exclusivos do original e 26 da candidata. O parser ZTE passou em sete casos locais com suporte simulado. A sondagem ADB foi somente leitura. Sem assinatura ou instalação. Uma nova cópia compilou após retomada e as 19.347 entradas de função coincidiram em bytes brutos entre builds. Os arquivos completos diferem. / Runtime and hardware remain unverified. [Revisão / Review](qcacld3-review.md).

**2026-12-29 · qca_cld3_peach_v2, source and device investigation / investigação de fonte e aparelho.** A compilação limpa com Android Clang `12833971 (r536225)` e `CHIP_NAME=peach_v2` tem SHA-256 `5d68781d8ae4d32722d789f06798b385af3d91ee5c16265492f223405d930900`. 595/595 CRCs de importação e metadados coincidem; 14.681 funções coincidem na comparação com relocações e 4.556 são não coincidentes ou não resolvidas. Uma build anterior teve pontuação maior, mas a reprodução limpa não confirmou esse resultado. A sondagem root ADB somente leitura confirma que o telefone mantém o módulo stock, `wlan0` está ativo e o `wifimac.dat` ligado a `/mnt/vendor/persist/wifimac.dat` passa o formato de seis octetos; nenhum MAC foi coletado. `/proc/config.gz` mostra `CONFIG_ARM_SMMU` desativado, enquanto a build candidata o define como ativo. Resolver essa configuração e as funções restantes antes de qualquer instalação. Nada foi assinado, instalado ou gravado. / The clean build and device snapshot are documented in [review](qcacld3-review.md), [source manifests](../references/oneplus-sm8850-qcacld3-137c/SOURCE.md), and [read-only evidence](../validation/qcacld3-device-readonly-current.json).

**2026-12-29 · qca_cld3_peach_v2, SMMU/IOMMU e instruções / SMMU and instruction review.** A build sem os dois defines falhou em `cds_api.c`. A sondagem isolada confirmou que a chamada QCOM aparece com ambos os defines, como nas referências diretas do stock. Três diferenças em entrada e saída correspondem a linhas de wake lock na candidata. A função de inicialização ainda difere. O comando ZTE e o comportamento real seguem sem confirmação. Nada foi instalado. / The inferred profile has supporting evidence. Exact ZTE flags and runtime remain unverified. [Revisão / Review](qcacld3-review.md).

**2026-12-29 · qca_cld3_peach_v2, fluxo de inicialização / startup flow.** A comparação de `hdd_wlan_start_modules` encontrou 607/607 instruções após alinhar o teste de limpeza sob a hipótese de um booleano válido e campos correspondentes. Nenhuma referência direta ficou sem resolução. A identidade do campo, os flags e a execução real permanecem sem prova. Nada foi instalado. / [Control-flow report](../validation/qcacld3-137c-control-flow.json).

**qca_cld3_peach_v2, testmode e MAC / test mode and MAC.** Em `wlan_hdd_cfg80211_testmode`, 207 instruções normalizadas diferem apenas no número de linha passado à alocação QDF. Em `hdd_update_mac_config`, 58 grupos de diferenças incluem layout de pilha e caminhos de erro. A candidata mantém a validação mais restrita de MAC. As referências de chamadas locais não entram na contagem de relocações. / [Test mode](../validation/qcacld3-137c-control-wlan_hdd_cfg80211_testmode.json) · [MAC](../validation/qcacld3-137c-control-hdd_update_mac_config.json). Nenhum teste no aparelho ocorreu.

**qca_cld3_peach_v2, emulação MAC / MAC emulation.** Nove cenários sintéticos em ARM64 tiveram os mesmos estados e contagens. Oito coincidiram nos eventos. Na falha de alocação, o stock chamou a liberação com ponteiro nulo e a candidata evitou a chamada. O firmware de fallback e os auxiliares foram simulados. A pilha foi zerada e entradas longas no parser stock ficaram fora do teste. Nenhum teste de hardware ou instalação. / [Relatório / Report](../validation/qcacld3-137c-mac-arm64.json).

[Provedores compilados do kernel / Compiled kernel providers](kernel-provider-batch.md) · [Índice dos módulos / Module index](../validation/stock-provider-abi-index.json).

**2026-12-29 · Provedores e Wi-Fi / Providers and Wi-Fi.** [52 objetos do kernel e a alternativa QMI](kernel-provider-batch.md) reproduziram 700 símbolos e 10.375 importações coincidentes, incluindo `module_layout`. O perfil QMI do [Wi-Fi](qcacld3-review.md) coincidiu em cinco nomes adicionais, sem perdas no controle. A [candidata qcom_spss](qcom-spss-reconstruction.md) usou 41 CRCs do lote e seis de provedores Qualcomm compilados. O [registro PMIC](qti-pmic-glink-reconstruction.md) continua com CRC divergente. Nenhum módulo foi instalado ou carregado. / No modules were installed or loaded.

**clk-scmi e icc-debug.** Funções, seções e CRCs coincidem na comparação offline. Nada foi instalado. [Relatório](boot-clk-scmi-icc-debug-reconstruction.md).

**qcom_scmi_vendor e cmd-db.** Funções, seções e CRCs coincidem offline. Nada foi instalado. [Relatório](boot-scmi-vendor-cmd-db-reconstruction.md).

**proxy-consumer, debug-regulator e qcom_llcc_pmu.** Comparações offline aprovadas. Sem instalação. [Relatório](boot-regulator-llcc-reconstruction.md).

**Lote vendor_dlkm.** 14 candidatas passaram nas comparações locais, sem instalação. [Relatório](vendor-source-crc-batch.md).

**Segundo lote vendor_dlkm.** Seis candidatas coincidiram offline. [Relatório](vendor-source-crc-batch-2.md).

**Terceiro lote vendor_dlkm.** Três candidatas coincidiram offline. [Relatório](vendor-source-crc-batch-3.md).

**Fontes alternativas SM8850.** Seis candidatas passaram nas comparações offline com CRCs importados gerados do kernel. A seleção do provedor ARM64 de `ioremap_prot` foi verificada. Sem instalação. [Resultados e fontes / Results and sources](oneplus-source-crc-batch.md).

**ifas_inner.** 2/2 funções, 1/1 CRC de importação e 6/6 de exportação coincidem offline. Sem instalação. [Relatório / Report](ifas-inner-reconstruction.md).

**iommu-logger e gh_dbl.** Passaram 2/2 e 15/15 funções e os CRCs de importação e exportação. As opções de configuração estão registradas. Sem instalação. [Relatório / Report](iommu-gunyah-config-reconstruction.md).

**qcom-ipcc.** Fonte OnePlusOSS fixada, 14/14 funções e 29/29 CRCs gerados do kernel coincidem offline. Sem instalação. [Relatório / Report](qcom-ipcc-reconstruction.md).

**SMEM, CPUCP, RTC e TZMEM.** Quatro candidatas passaram nas comparações offline. Sem instalação. [Relatório / Report](smem-cpucp-source-reconstruction.md).

**PCIe PDC, USB e pinctrl.** Três candidatas coincidiram nas comparações offline. Sem instalação. [Relatório / Report](pcie-usb-pinctrl-source-reconstruction.md).

**minidump · Parcial / Partial.** 74/77 funções coincidem em bytes brutos. A comparação normalizada falhou e os CRCs são provisórios. Sem instalação. [Investigação / Investigation](minidump-partial-reconstruction.md).

**Logbuf · Provedor parcial / Partial provider.** Duas candidatas passaram nas comparações de código e CRCs de importação gerados de fontes. O `minidump` ainda está parcial. Sem instalação. [Relatório / Report](logbuf-source-reconstruction.md).

**stub-regulator · Comparação offline / Offline comparison.** 13/13 funções, 12/12 CRCs de importação e seções normalizadas coincidem. Um CRC vem da exportação de `debug-regulator` compilado de fonte. Sem instalação. [Fonte e compilação](../references/nx809j-boot-candidates/stub-regulator.json).

**SCSI e UFS · Auditoria Kbuild / Kbuild audit.** Quatro candidatas coincidiram nas comparações offline. A auditoria de 66 relatórios encontrou zero divergências nos CRCs de kernel registrados. Sem instalação. [Relatório / Report](kbuild-crc-audit.md).

**SPMI PMIC Arbiter.** 87/87 funções, 56/56 CRCs de importação e 1/1 exportação coincidem offline. Sem instalação. [Fonte](../references/nx809j-boot-candidates/spmi-pmic-arb.json).

**LLCC Qualcomm.** 17/17 funções, 27/27 CRCs de importação e 8/8 de exportação coincidem offline. Sem instalação. [Fonte](../references/nx809j-boot-candidates/llcc-qcom.json).

**Socinfo.** 67/67 funções, 31/31 CRCs de importação e 13/13 de exportação coincidem offline. Depende de SMEM compilado de fonte. Sem instalação. [Fonte](../references/nx809j-boot-candidates/socinfo.json).

**Qualcomm SCM e regmap debugfs · Parciais / Partial.** O SCM coincide em 95/132 funções e 98/98 CRCs de exportação. O regmap coincide em 11/13 funções e 4/4 CRCs de exportação. Ambos falham na comparação normalizada. [Investigação e fontes / Investigation and sources](qualcomm-partial-providers.md).

**Dependências Qualcomm · Provedores parciais / Partial providers.** `arm_smmu_pmu`, `mem-prot`, `gic_intr_routing` e `qcom-spmi-pmic` coincidem em funções, seções normalizadas e CRCs de importação offline. Os provedores SCM e regmap continuam parciais. Nada foi instalado. [Relatório / Report](qualcomm-partial-providers.md).

**IPC e AOSS.** `qcom_ipc_logging`, `qcom_aoss`, `mem-offline`, `qcom_fdcvs` e `sys_pm_vx` coincidem em funções, seções normalizadas e CRCs de importação offline. A cadeia inclui provedores parciais. `qcom_stats` tem 27/34 funções e 11/11 exportações coincidentes. [Fontes e limites / Sources and limits](qualcomm-partial-providers.md). Sem instalação.

**Sistema e energia.** Oito candidatas coincidem nas comparações offline com CRCs gerados do kernel. [Resultados e fontes / Results and sources](boot-small-source-batch.md). Sem instalação.

**Vendor e provedores mistos.** Sete candidatas coincidem offline. Três dependem de provedores parciais. [Resultados e fontes / Results and sources](vendor-mixed-provider-batch.md). Sem instalação.

**Regmap e dependências.** `qti-regmap-debugfs` passou nas comparações offline com 37 CRCs de kernel gerados de fonte. `qcom-spmi-pmic` e `qcom-i2c-pmic` foram recompilados com suas exportações. [Detalhes](qualcomm-partial-providers.md). Sem instalação.

**Gunyah e SCM.** `gh_arm_drv` passou nas comparações offline. A cadeia Gunyah e `qcom-scm` passaram nas comparações offline com CRCs gerados de fonte. [Detalhes](gunyah-source-batch.md). Sem instalação.

**2026-12-29 · Wi-Fi e MHI / Wi-Fi and MHI.** O [teste WMI](qcacld3-review.md#2026-12-29--teste-do-desvio-wmi--wmi-branch-test) confirmou as decisões locais para bytes booleanos e ponteiros nulos. A sondagem ADB encontrou o Wi-Fi stock ativo. A [candidata MHI](mhi-wifi-review.md) compilou offline com 102 CRCs de importação coincidentes e 53 CRCs de exportação divergentes. Ambas continuam parciais. Nenhum módulo foi instalado ou carregado. / Both candidates remain partial. No module was installed or loaded.

**2026-12-29 · cfg80211 e mac80211 / wireless stack.** A [revisão offline](wireless-stack-review.md) compilou os dois módulos em configuração separada. `cfg80211` coincidiu em 195 CRCs de importação e 38/161 de exportação. `mac80211` coincidiu em 237/318 CRCs de importação e 63/142 de exportação. As comparações de código e dados falharam. A [sondagem somente leitura](../validation/wifi-stack-device-readonly-20261229.json) confirmou os build IDs dos três módulos originais ativos, incluindo MHI. Nenhum candidato foi instalado ou carregado. / Both candidates remain under ABI review.

**Wi-Fi · correção de configuração / configuration correction.** [Revisão da pilha](wireless-stack-review.md). Com BTF de módulos habilitado, `cfg80211` coincide em 195/195 CRCs de importação e 161/161 de exportação. `mac80211` coincide em 316/318 e 141/142. Os candidatos permanecem sem teste no aparelho. / Both candidates remain untested on the device.

**Wi-Fi · diagnóstico de mac80211.** A reversão isolada do [ajuste upstream de bloqueio](../references/nx809j-wireless-stack/color-collision-upstream.patch) coincidiu em 318/318 CRCs de importação, com 141/142 de exportação. A reversão pode reintroduzir o problema de bloqueio e não deve ser instalada. [Resultado](../validation/mac80211-color-diagnostic.json) · [Qualcomm recompilado](../validation/qcacld3-wifi-btf-profile.json). / Offline diagnostic only.

**TCSR Canoe.** 4/4 funções e 9/9 CRCs coincidem offline. O `clk-qcom` permanece parcial. [Fontes e limites / Sources and limits](tcsrcc-canoe-source-recovery.md). Sem instalação.

**Controladores de clock / Clock controllers.** Seis candidatas coincidiram offline em funções, CRCs de importação e layout. Todas usam `clk-qcom` parcial. [Resultados e fontes / Results and sources](clock-controller-source-batch.md). Sem instalação.

**Wi-Fi · ABI de mac80211 corrigida / mac80211 ABI corrected.** A [nova candidata](wireless-stack-review.md) coincide em 142/142 CRCs de exportação e 316/318 importações originais. O símbolo adicional foi conferido no cfg80211 original. O BTF foi gerado com a base do aparelho e interpretado no computador. [Auditoria](../validation/mac80211-target-abi.json). O módulo permanece sem teste de funcionamento no aparelho. / Runtime behavior remains untested.

**Câmera e display Qualcomm.** camcc-alor, camcc-canoe e dispcc-canoe coincidiram offline em funções, CRCs de importação e layout. O provedor de clocks permanece parcial. [Relatório / Report](clock-controller-source-batch.md). Sem instalação.

**Depuração de clocks.** clk-dummy e debugcc-canoe coincidiram offline com dependência parcial de clk-qcom. A função map_debug_bases veio da fonte NX769J. [Resultados e fontes / Results and sources](clock-debug-source-recovery.md). Sem instalação.

**Qualcomm DCVS.** 69/69 funções, 68/68 CRCs de importação e 27/27 de exportação coincidem offline. [Fontes e resultados / Sources and results](qcom-dcvs-source-recovery.md). Sem instalação.

**Wi-Fi · investigação de código / Code investigation.** Um experimento isolado explicou 510 correspondências adicionais pela diferença de 32 bytes na estrutura de link. Outro identificou a mudança de posição do contexto de canal ligada a uma correção de corrupção de memória. As variantes diagnósticas não devem ser instaladas. [Análise e limites](mac80211-code-investigation.md) · [Resultados por nome](../validation/mac80211-layout-investigation.json). / No module was installed.

**Fontes ZTE em investigação / ZTE source leads.** Cinco ensaios apresentaram diferenças de layout e permanecem diagnósticos. [Resultados e fontes / Results and sources](zte-source-leads.md). Sem instalação.

**Qualcomm em investigação / Qualcomm review.** [ICE, IOMMU e clocks RPMh](qualcomm-source-review.md) permanecem divergentes nos ensaios offline. Sem instalação.

**zte_ramdisk_reboot · parcial / partial.** [30 CRCs de importação e CRC de exportação coincidem, 1.464 casos emulados](zte-ramdisk-reboot-reconstruction.md). Oito de 13 funções coincidem em bytes. Layout divergente. Sem instalação ou teste físico. / CRCs match, layout differs.

**qcom_soc_wdt e qcom_wdt_core · parcial / partial.** [9/9 funções do SoC e layout coincidem offline](qcom-soc-wdt-reconstruction.md). O núcleo candidato fornece quatro CRCs ao SoC, tem 6/6 exportações e 74/74 importações coincidentes e passou 234 cenários emulados. Layout do núcleo ainda divergente. Sem instalação. / Core layout remains different.

**2026-12-29 · qca_cld3_peach_v2, configuração 132 / configuration 132.** A candidata recompilada mantém o perfil de 32 clientes, limita a política de configuração ao índice 132 e usa os provedores observados para os metadados. Os 595 CRCs coincidem. A emulação de canal passou em 17 casos. A disposição interna FISA ainda difere. Nenhum módulo foi instalado. / The candidate remains partial and untested on the radio. [Revisão / Review](qcacld3-config132-review.md).

**zte_reboot_ext · parcial / partial.** [32 CRCs coincidentes](zte-reboot-ext-partial.md), com 31 gerados do kernel e um do candidato Q6V5. 4.453 cenários emulados, 8/14 funções em bytes e runtime divergente. Sem instalação. / The Q6V5 provider remains partial.

**qcom_q6v5 · provedores / providers.** [36 CRCs do kernel e 11 dos candidatos auxiliares](qcom-q6v5-source-abi.md). 18/22 funções em bytes, 17.115 cenários emulados sem divergências observadas. Runtime divergente. Sem instalação. / Runtime still differs. No installation.

**kmparam · correspondência offline / offline match.** [6 CRCs de importação e 11 de exportação coincidem](kmparam-reconstruction.md). 13/13 funções em bytes, layout normalizado coincidente e 1.303 cenários emulados sem divergências observadas. Sem instalação ou teste físico. / No installation or physical test.

**zlog_exception · parcial / partial.** [28 CRCs originais e um de limpeza gerados do kernel](zlog-exception-source-abi.md). A exportação coincide. 4/11 funções coincidem em bytes. Runtime divergente, testes locais sanitizados passaram. Sem instalação. / Runtime differs. Sanitized host tests passed. No installation.

**Wi-Fi · valores padrão de QCACLD3.** Três valores de configuração foram alinhados ao original por desmontagem e layout inferido. `cfg_parse` coincide após mascarar relocações. A candidata tem 595/595 CRCs de importação coincidentes e 980 nomes de referência diferentes ou sem resolução. [Revisão e limites](qcacld3-config132-review.md) · [Evidência](../validation/qcacld3-config-defaults-evidence.json). A sondagem ADB encontrou o módulo original ativo. Sem instalação ou teste físico. / Stock remains active. The candidate has not been installed or tested on the radio.

**zte_sensor_sensitivity · parcial / partial.** [19 CRCs originais e o CRC de limpeza foram gerados do kernel](zte-sensor-sensitivity-source-abi.md). 560 cenários emulados dos callbacks sem diferenças observadas. Apenas 1/21 funções coincide em bytes; runtime divergente. Sem instalação. / Runtime differs. No installation.

**zlog_common · parcial / partial.** [31 CRCs do kernel e um do provedor gerados de fonte](zlog-common-source-abi.md). As cinco exportações geradas divergem. 31 cenários de ciclo de vida emulados, com oito diferenças intencionais documentadas. Sem instalação. / All five generated export CRCs differ. No installation.

**zte_imem_info · parcial / partial.** [12 CRCs originais e dois adicionais gerados do kernel](zte-imem-info-source-abi.md). A exportação coincide. 33 cenários de leitura emulados sem diferenças observadas; 2/8 funções coincidem em bytes. Runtime divergente. Sem instalação. / Runtime differs. No installation.

**zte_ir · parcial / partial.** [28 CRCs de importação gerados do kernel](zte-ir-source-abi.md). Nenhuma de 11 funções coincide em bytes. Testes locais sanitizados e 89 casos de comparação do codificador no host passaram. Sem instalação nesta revisão. / No installation in this review.

**zte_power_supply · parcial / partial.** [66 CRCs originais e um adicional gerados do kernel](zte-power-supply-source-abi.md). 28/47 funções e 7/28 exportações coincidem. Corrigidas a alocação da lista de fontes, referências de nós e a limpeza após falha. Testes locais sanitizados passaram. Sem instalação. / No installation.

**zte_power_supply · variante U30 reconstruída / rebuilt U30 variant.** [66 CRCs de importação e 28/28 exportações coincidem](zte-power-supply-u30-source-abi.md). O runtime continua divergente. Testes locais com detecção de vazamentos passaram. Sem instalação nesta revisão. / No installation in this review.

**zte_misc protegido · parcial / protected partial.** [Três exportações legadas coincidem](zte-misc-protected-source-abi.md), com 24 importações originais e 13 adicionais geradas de fonte. Duas exportações novas. KCFI e 79 casos de bateria passaram. Runtime divergente. Sem instalação nesta revisão. / Runtime differs. No installation in this review.

**zte_charger_policy · parcial / partial.** [CRC de exportação e KCFI coincidem](zte-charger-policy-protected-source-abi.md). Os dois provedores foram compilados das fontes. Testes locais passaram, runtime divergente. Sem instalação nesta revisão. / Both providers built from source. Host tests passed, runtime differs. No installation in this review.

**msm_show_resume_irq · parcial / partial.** [41 CRCs originais e seis adicionais gerados do kernel](msm-show-resume-source-abi.md). 906 cenários emulados e 12 de ciclo de vida passaram. Runtime divergente. Sem instalação. / Runtime differs. No installation.

**zlog_common · ABI reconstruída / rebuilt ABI.** [5/5 CRCs e KCFI coincidem](zlog-common-abi-rebuilt.md) sem sobrescrever metadados. Fonte pública NX769J registrada. Testes locais e auditoria de sete consumidores passaram. Runtime divergente, sem instalação. / Runtime differs. No installation.

**zte_led · parcial / partial.** [61/62 CRCs originais coincidem](zte-led-abi-rebuilt.md) com o provedor ZLOG reconstruído. Testes de host passaram. Firmware síncrono, runtime divergente e sem instalação. / Host tests passed. Synchronous firmware, different runtime and no installation.

**qcom_q6v5 · parcial / partial.** [47/47 CRCs de importação, 13/13 de exportação e KCFI coincidem](qcom-q6v5-zlog-rebuilt.md). ZLOG sem ponte de metadados. Runtime divergente. Sem instalação. / ZLOG without a metadata bridge. Runtime differs. No installation.

**zte_reboot_ext · parcial / partial.** [32/32 CRCs coincidem com Q6V5 reconstruído](zte-reboot-ext-q6-rebuilt.md). 4.453 cenários emulados passaram. Runtime divergente, sem instalação. / Runtime differs. No installation.

## 2026-12-29 · QCACLD3 e Wi-Fi

A [revisão MiCode e ZTE](qcacld3-micode-dp-review.md) registra a fonte fixada, os ajustes de layout e os testes ARM64. A [auditoria da pilha](../validation/wifi-stack-micode-dp-v7-closure.json) e a [sondagem ADB](../validation/wifi-live-micode-dp-v7-readonly.json) documentam o estado observado. Nenhum módulo foi instalado ou carregado nesta revisão.

## 2026-12-29 · Ensaio físico de QCACLD3

O [resultado](../validation/qcacld3-v7-device-result.json) confirma boot, identidade Coding-BR, conexão em 5 GHz e reconexão. A [transferência TCP local](../validation/qcacld3-v7-local-tcp.json) confirmou 64 MiB em cada sentido em um teste curto. A [repetição ampliada](../validation/qcacld3-v7-extended-tcp.json) transferiu 512 MiB em cada sentido sem aumento dos contadores de erros ou descartes. O par anterior foi preservado. As diferenças de código e os testes pendentes mantêm a reconstrução parcial.

## 2026-12-29 · QCACLD3 EHT v8

A [revisão v8](qcacld3-eht-security-v8.md) corrigiu uma diferença na decisão de segurança sem RSN. O ensaio confirmou boot, identidade e conectividade em 5 GHz. A primeira checagem após religar o Wi-Fi perdeu dois de cinco pacotes. Duas checagens estabilizadas receberam 10/10 cada. A [transferência local](../validation/qcacld3-eht-v8-extended-tcp.json) passou sem aumento de erros ou descartes.

## 2026-12-29 · QCACLD3 EHT v9

A [v9](qcacld3-eht-security-v9.md) substituiu a v8 após autorização e passou no boot, na identidade e nos testes selecionados de Wi-Fi em 5 GHz. A [transferência local](../validation/qcacld3-eht-v9-extended-tcp.json) confirmou 512 MiB em cada sentido sem aumento dos contadores de erros ou descartes. A equivalência integral continua sem comprovação.

## 2026-12-30 · QCACLD3 v9 e candidata v10

A [v9](qcacld3-eht-security-v9.md) recebeu 60/60 pacotes em 5 GHz sem aumento de erros ou descartes. A [v10](qcacld3-chain-mask-v10.md) coincidiu com o original em 792/792 cenários sintéticos de validação de cadeias. A candidata assinada permanece local e não foi instalada. A compatibilidade integral segue sem comprovação.

## 2026-12-30 · QCACLD3 v10 no aparelho

A [v10](qcacld3-chain-mask-v10.md) foi instalada com autorização e passou no boot, identidade, reconexão, estabilidade de 60/60 pacotes e transferência local de 512 MiB em cada sentido em 5 GHz. A equivalência integral permanece sem comprovação.

**Teste adicional em 2,4 GHz.** A v10 conectou ao ponto de acesso temporário em 2437 MHz e recebeu 30/30 pacotes. O TCP não concluiu. Os perfis temporários foram removidos e as conexões anteriores restauradas. [Evidência](../validation/qcacld3-chain-v10-band24.json)

**qpace_drv · nova revisão offline.** Duas compilações idênticas, 44/44 CRCs de importação e 10/10 de exportação, 1.856 cenários simulados. Runtime normalizado divergente. Sem instalação. / Two identical builds and 1,856 simulated cases; runtime differs, no installation. [Revisão](qpace-drv-review.md) · [Resumo](../validation/qpace-drv-next-summary.json).

## 2026-12-30 · qpace_drv no NX809J / device trial

O [ensaio QPaCE](qpace-drv-device-trial.md) confirmou boot, identidade Coding-BR e vínculo de plataforma. O zram está ativo. O backup e a leitura posterior das duas partições foram verificados. A execução física de DMA e compressão permanece sem comprovação. / Boot, identity and binding passed. Physical DMA and compression remain unverified.


## 2026-12-30 · nubia_hw_version · candidata local preparada

O [diagnóstico RF](../validation/nubia-hw-version-rf-abi-diagnosis.json) recuperou o CRC de exportação. Coincidem 25/25 CRCs de importação, 5/5 de exportação, 19/19 KCFI e 8.545 casos simulados. O runtime difere. [Assinatura](../validation/nubia-hw-version-signed-trial.json) e [imagens locais](../validation/nubia-hw-version-image-preflight.json) verificadas. Nenhuma gravação desta candidata no aparelho. / Local candidate prepared, with hardware validation pending.


## 2026-12-30 · nubia_hw_version no NX809J / device trial

O [ensaio](nubia-hw-version-device-trial.md) confirmou boot, identidade Coding-BR, vínculo e os valores PCB `MB_D`, RF `CHINA`, carga `V2A` e HML `0` iguais aos anteriores. Os hashes das duas partições foram verificados. A precisão independente dos GPIOs e a concorrência permanecem sem teste. / Boot, identity, binding and four board attributes passed. Independent GPIO accuracy and concurrency remain unverified.

## 2026-12-30 · msm_show_resume_irq · preparação local

Duas compilações idênticas, 41 CRCs originais, 12 prefixos KCFI compartilhados, 906 casos simulados e 12 casos de ciclo de vida conferidos. [Candidata e imagens](msm-show-resume-source-abi.md) assinadas e verificadas localmente. O runtime difere. Nenhuma gravação desta candidata foi feita. / Physical hook delivery, suspend/resume and concurrency remain unverified.


## 2026-12-30 · msm_show_resume_irq no NX809J / device trial

O [ensaio](msm-show-resume-device-trial.md) confirmou boot, identidade Coding-BR, vínculo e leitura do atributo de estado. O ciclo de tela via USB passou. Suspensão profunda, entrega dos hooks e concorrência permanecem sem validação. / Boot, identity, binding and a USB screen cycle passed. Deep suspend and hook delivery remain unverified.


## 2026-12-30 · snd-usb-audio-qmi · ensaio preparado / trial prepared

Duas compilações idênticas, 64 CRCs compartilhados e sete etiquetas KCFI conferidos. As imagens e a assinatura local passaram na pré-verificação. O módulo original permanece ativo no aparelho. O runtime difere e o áudio USB real permanece sem teste. [Ensaio](snd-usb-audio-qmi-device-trial.md) · [Resultados](../validation/snd-usb-audio-qmi-signed-trial.json). / The original remains active. The prepared candidate is uninstalled and real USB audio remains untested.


## 2026-12-30 · snd-usb-audio-qmi no NX809J / device trial

O [ensaio](snd-usb-audio-qmi-device-trial.md) confirmou boot, identidade Coding-BR e vínculo da plataforma. As duas partições foram conferidas. O áudio USB real, DSP, IOMMU e concorrência permanecem sem teste. / Boot, identity and binding passed. Real USB audio, DSP, IOMMU and concurrency remain unverified.


## 2026-12-30 · repeater-qti-pmic-eusb2 · interface revisada / interface reviewed

44/44 CRCs de importação, 3/3 de exportação e 5/5 KCFI conferem em duas compilações idênticas. As exportações são GPL como no original. Os nomes de parâmetros são inferidos. [Ensaio local](repeater-eusb2-device-trial.md) preparado, sem instalação. O teste exige recuperação independente de USB. / Local trial prepared, with physical USB and charging unverified.


**repeater-qti-pmic-eusb2 · ensaio interrompido.** O TWRP não conseguiu montar `/data` e não pôde acessar a recuperação persistente. Nenhuma partição foi gravada. O original permaneceu ativo após o retorno ao Android. [Resultado](../validation/repeater-eusb2-aborted-trial.json). / No partition write occurred.


## 2026-12-30 · st54jnfc · ensaio preparado / trial prepared

Duas compilações idênticas, 54 CRCs compartilhados e 14.808 casos simulados conferidos. A assinatura e as imagens locais passaram na pré-verificação. O original permanece ativo. [Ensaio](st54jnfc-device-trial.md). / Physical NFC remains unverified.


## 2026-12-30 · st54jnfc no NX809J / device trial

O [ensaio](st54jnfc-device-trial.md) confirmou boot, identidade Coding-BR e vínculo I2C. As partições foram conferidas. NFC físico, interrupções e suspensão permanecem sem validação. / Boot, identity and binding passed. Physical NFC remains unverified.


**aw86320 · preparação local.** [Duas compilações e imagens verificadas](aw86320-core-review.md). O firmware instalado passou na verificação de formato e checksum somente de leitura. O módulo original está ativo sem vínculo I2C visível. A candidata não foi instalada. / No physical haptic test was performed.


**pm8941-pwrkey · ativo no aparelho / live on device.** O [ensaio](pm8941-pwrkey-device-trial.md) confirmou boot, identidade Coding-BR, vínculos e eventos breves da tecla. Pressão longa e suspensão permanecem sem teste. / Long press and suspend remain untested.

**wcd_usbss_i2c · candidata assinada / signed candidate.** O [ensaio local](wcd-usbss-i2c-device-trial.md) verificou duas compilações idênticas, 69 CRCs originais, 12 exportações e 31 prefixos KCFI. A limpeza de erros foi ajustada e comparada em 132 casos simulados. O original está ativo e vinculado no NX809J. As imagens locais passaram na pré-verificação. Nenhuma partição foi gravada nesta etapa. / Physical testing remains pending.

**wcd_usbss_i2c · ativo no aparelho / live on device.** O [ensaio autorizado](wcd-usbss-i2c-device-trial.md) confirmou boot, identidade Coding-BR e vínculo I²C. USB de dados conectado, alimentação USB online e placa ALSA listada. O usuário confirmou áudio e carga. Troca de papéis, velocidade de carga e suspensão permanecem sem teste físico. / Audio and charging were user-confirmed.

**soc_fan · revisão de regulador / regulator review.** A [candidata assinada](soc-fan-owned-trial.md) controla sua própria referência de alimentação. A emulação passou em 768 comparações delimitadas, 228 casos de ciclo de vida e 32 casos de referências. O gancho PWM anterior foi corrigido. O original permanece ativo no aparelho. Nenhuma partição foi gravada. / Physical cooling remains unverified.

**soc_fan · reinstalado e ativo / reinstalled and live.** O [ensaio](soc-fan-owned-trial.md) confirmou boot, identidade e vínculo. Após uma restauração no primeiro ensaio, o usuário confirmou rotação no nível 2 na reinstalação. RPM e desempenho térmico permanecem sem medição. / Rotation was user-confirmed after reinstall.

## 2026-12-30 · LLCC, PMU e componentes de sistema / LLCC, PMU and system components

As candidatas [LLCC, PMU, hung-task, USB cdev, Gunyah control, memory hooks, reguladores e EUD](source-abi-existing-candidate-batch.md) passaram nas comparações offline de funções, CRCs e runtime normalizado. [Fontes e hashes](offline-llcc-pmu-core-sources.md). Nenhum módulo foi assinado ou instalado nesta etapa. A operação física permanece sem teste. / The candidates passed offline function, CRC and normalized runtime comparisons. No module was signed or installed in this stage. Physical operation remains untested.

**qti-fixed-regulator · comparação offline adicional / additional offline comparison.** [9/9 funções e 29/29 CRCs de importação](../validation/qti-fixed-regulator-source-abi-candidate.json) coincidem com runtime normalizado. Os dois provedores foram recompilados. A candidata usa uma base adaptada, descrita nas [fontes](../references/nx809j-qti-fixed-regulator/SOURCE.md). Nenhum teste físico nesta etapa. / No physical test in this stage.

**CPUSS · comparação offline / offline comparison.** [Telemetria e estatísticas de suspensão](source-abi-existing-candidate-batch.md) coincidem em funções, CRCs e runtime normalizado com provedores de fonte. Os registros históricos do aparelho permanecem separados. Sem teste físico nesta etapa. / Historical device records remain separate. No physical test in this stage.

**MPAM MSC · comparação offline / offline comparison.** [19/19 funções e 15/15 exportações](../validation/mpam-msc-source-abi-candidate.json) coincidem com CRCs do kernel gerados de fonte e runtime normalizado. Sem teste físico nesta etapa. / No physical test in this stage.

**qcom_cache_allocation · comparação offline / offline comparison.** [Relatório](../validation/qcom-cache-allocation-source-abi-candidate.json) confirma funções, CRCs e runtime normalizado com provedores MPAM. As [alterações inferidas](../references/nx809j-qcom-cache-allocation/SOURCE.md) incluem `BUG_ON` e exigem revisão antes de teste físico. Sem instalação nesta etapa. / No installation in this stage.

**slc_mpam · comparação offline / offline comparison.** [Relatório](../validation/slc-mpam-source-abi-candidate.json) registra funções, CRCs e runtime normalizado com provedores reconstruídos. Sem teste físico nesta etapa. / No physical test in this stage.

## Revisão estrita offline / Strict offline review

[Sete comparações adicionais](strict-provider-upgrades.md) passaram com fontes de kernel e módulos recompiladas. Cinco módulos elevaram o inventário a 207/416. [CoreSight dummy](../validation/coresight-dummy-strict-attempt.json) falhou no modpost por uma importação adicionada pela limpeza local. Sem assinatura, instalação ou teste físico nesta rodada. / Seven strict comparisons passed; five changed the inventory classification. CoreSight dummy remains partial. No device installation or test.

**qti_ptd_share · revisão estrita offline.** 8/8 funções e 24 CRCs coincidiram com provedores recompilados. O inventário passou a 208/416. Sem instalação ou teste físico. / No installation or physical test. [Evidências](strict-provider-upgrades.md).

**Gunyah panic notifier e dmesg dumper · offline.** [Duas comparações estritas](strict-provider-upgrades.md) passaram com provedores recompilados. O inventário chegou a 210/416. [BAM DMA](../validation/bam-dma-strict-attempt.json) permanece parcial em 15/33 funções brutas. Sem instalação ou teste físico. / Two strict comparisons passed. No installation or physical test.

**zte_ir · fonte pública NX769J.** [A variante](zte-ir-reconstruction.md) passou em 8/8 funções, 28 CRCs e runtime normalizado. O inventário chegou a 211/416. [STM](../validation/stm-core-local-strict-attempt.json) permanece parcial, com KCFI preservado. Sem instalação. / No installation.

### Revisão adicional de fontes públicas / Additional public-source review

[zte_sensor_sensitivity](zte-sensor-sensitivity-nx769j-review.md) · NX769J source port, 17/22 raw function bodies matching, 560 modeled cases passing. Lifecycle and normalized runtime still differ. Partial, uninstalled. [Outras fontes examinadas / Other sources reviewed](../references/nx769j-public-source-review.json) remain reference-only.

**Lote adicional / Additional batch.** [Oito correspondências offline / Eight offline matches](strict-provider-upgrades.md), including `msm_sysstats` with its documented stub configuration. No device writes.

**Rodada offline · 226/416.** [Resultados e fontes](strict-provider-upgrades.md) incluem `clk-rpmh`, `memlat`, `nb7vpq904m` e revisão de `redriver` e `kmparam`. [pm8941-pwrkey](../validation/pm8941-pwrkey-common-strict-attempt.json) permanece parcial. Nenhum módulo foi instalado ou testado no aparelho nesta rodada. / No device installation or physical testing in this batch.

**SDHCI · 227/416 offline.** [sdhci-msm](strict-provider-upgrades.md) coincidiu em 79/79 funções e 155 CRCs. Sem instalação ou teste físico. / No installation or physical test.

**I3C e IOMMU · 229/416 offline.** [Resultados e tentativas parciais](strict-provider-upgrades.md). Sem instalação ou teste físico. / No installation or physical testing.

**Gunyah e sensores térmicos · 231/416 offline.** [Evidências](strict-provider-upgrades.md) registram 15/15 e 51/51 funções. O resultado térmico usa comparação por símbolos. Sem instalação ou teste físico. / No installation or physical testing.

**I²C GENI · 232/416 offline.** [Evidências](strict-provider-upgrades.md) registram 48/48 funções e 104 CRCs de importação. Sem instalação ou teste físico. / No installation or physical testing.

**sched-walt · objeto parcial / partial object.** [Fonte, resultados e limites](sched-walt-source-review.md) registram 666 corpos e 24 CRCs coincidentes. Ainda faltam 91 nomes de funções. Sem instalação ou teste físico. / 91 stock function names remain missing. No installation or physical test.

**stub_dlkm · 233/416 offline.** [Revisão de fonte e CRCs](stub-dlkm-source-abi.md) confirmou 4/4 funções e 5/5 CRCs gerados do kernel. Sem instalação nesta rodada. / No installation in this round.

**WCD Core · 234/416 offline.** [Revisão de fonte](wcd-core-dlkm-source-abi.md) confirmou 53/53 funções, 57 CRCs de importação e 27 exportações. Sem instalação nesta rodada. / No installation in this round.

**SPCOM · 235/416 offline.** [Revisão de fonte](spcom-source-abi.md) confirmou 31/31 funções e 73 CRCs de importação. Sem instalação nesta rodada. / No installation in this round.

**Áudio · 243/416 offline.** [Oito módulos passaram na comparação estrita](audio-strict-offline-2026-12-30.md), incluindo SoundWire e três slaves WCD. Sem instalação ou teste físico. / No installation or hardware test.

**Módulos independentes · 247/416 offline.** [Quatro comparações adicionais](independent-strict-2026-12-30.md) passaram com CRCs de fonte. Sem instalação ou teste físico. / No installation or hardware test.

**Módulos independentes · 249/416 offline.** [cnss_nl e qbt_handler](independent-strict-2026-12-30.md) passaram com 7/7 e 28/28 funções e CRCs gerados de fonte. Sem instalação ou teste físico. / No installation or physical test.

**Rodada offline · 261/416.** [Comparações de áudio e rede](offline-source-wave-2026-12-31.md) incluem QRNG, WSA, QMP, CNSS, HDMI, áudio ION e IPCLite. [Tentativas parciais](../validation/strict-attempts-20261231/index.json) preservam as divergências. Nenhum módulo foi instalado ou testado fisicamente nesta rodada. / No device installation or physical test.

**Revisão adicional · 261/416.** [stub_dlkm](../validation/stub-dlkm-strict-upgrade-candidate.json) passou em 4/4 funções e 5 CRCs de kernel, já incluído na contagem. A [candidata de vídeo](drm-display-helper-source-review-2026-12-31.md) compilou os objetos e ainda diverge nas importações e exportações. Sem instalação ou teste físico. / The display candidate remains partial. No installation or physical test.

**Rádio FM · 262/416.** [RTC6226](radio-rtc6226-source-abi.md) passou em 53/53 funções, 78 CRCs, dependências e seções normalizadas. A ordem dos componentes foi corrigida para reproduzir o ELF original. Sem instalação ou teste físico. / The FM radio candidate passed offline checks. No installation or physical test.

**GSI · 263/416.** [gsim](gsim-source-abi.md) passou em 214/214 funções, 76 CRCs de importação e 81 exportações. A ordem dos componentes foi ajustada. Os provedores [minidump](../validation/minidump-strict-upgrade-candidate.json) e [qcom_ipc_logging](../validation/qcom-ipc-logging-strict-upgrade-candidate.json) receberam evidências estritas adicionais. Sem instalação ou teste físico. / No device installation or physical test.

**QRTR · revisão parcial.** [Seis fontes públicas](qrtr-public-source-review-2026-12-31.md) foram compiladas para comparação. As exportações coincidiram, mas as importações ainda divergem. Sem instalação. / Six public versions matched exports and differed in imports. No installation.

**SPS · 264/416.** [sps_drv](sps-drv-source-abi.md) passou em 131/131 funções, 72 CRCs de importação e 35 exportações. Sem instalação ou teste físico. / No device installation or physical test.

**Provedores · 264/416.** [Nove revisões estritas](provider-revalidation-2026-12-31.md) reforçam a evidência de módulos já contados. Sem instalação ou teste físico. / Nine provider reviews passed offline. No device test.

## Revalidação estrita offline · 31/12/2026 / Strict offline revalidation

A [rodada de comparação](strict-revalidation-2026-12-31.md) registra provedores recompilados, diferenças e fontes revisadas. O [sps_drv](sps-drv-source-abi.md) passou sem instalação. / The comparison records rebuilt providers, differences and reviewed sources. No device installation occurred.

**Índice estrito · 255 módulos / Strict index · 255 modules.** [Revalidação offline](strict-revalidation-2026-12-31.md) com fontes fixadas, CRCs e comparações por módulo. O inventário permanece em 264/416 correspondências de fontes e CRCs. Sem instalação ou teste físico. / Offline revalidation with pinned sources and per-module comparisons. No installation or physical test.

**coresight-dummy · 265/416 offline.** [Callback alinhado ao provedor](coresight-dummy-prefix-source-abi.md), 9/9 funções e 29 CRCs coincidentes. Sem instalação. / Callback aligned with the provider; no installation.

**coresight-stm · parcial / partial.** [29/29 funções, KCFI e CRCs coincidentes](coresight-stm-provider-review.md). O provedor `stm_core` continua parcial. Sem instalação. / The STM provider remains partial. No installation.

**stm_core · 54 cenários adicionais / 54 additional scenarios.** [Vínculo e remoção emulados](stm-core-reconstruction.md). A implementação permanece parcial. Sem instalação. / Link and detach emulation passed. Implementation remains partial. No installation.

**Rodada offline · CoreSight, CPUSS, VADC e EUD.** [Cinco comparações estritas](strict-provider-upgrades.md) passaram com provedores recompilados. O total geral permanece 265/416. [Compilador AOSP verificado](android-clang-r536225.md). O [Display Helper](drm-display-helper-mixed-review.md) compilou com 198/219 funções brutas e 160/160 CRCs de exportação, mantendo estado parcial. Nenhum módulo foi instalado. / Five strict comparisons passed. Display Helper remains partial. No modules were installed.

O [lote de tentativas parciais](../validation/offline-review-batch-2026-12-30.json) inclui ZTE, GPIO, QPaCE, ARM SMMU e Display Helper. Os resultados de compilação e as divergências foram preservados. [Fonte NX769J consultada](../references/nx809j-source-review-2026-12-30.json) para versão de hardware permanece sem integração. / The batch contains partial attempts and failed builds. The reviewed NX769J source was not adopted.

**ARM SMMU · tentativa LineageOS.** A [comparação do objeto](arm-smmu-lineage-review.md) encontrou 135/189 funções brutas coincidentes. O modpost falhou por importações adicionais. A base OnePlus anterior permanece com 161/184. Sem instalação. / The LineageOS object remains partial and was not installed.

**Haptic AW86938 · parcial offline / partial offline.** [Operações AW8693X adaptadas](haptic-86938-source-probe.md) produziram 17 corpos brutos coincidentes, 598/598 cenários simulados e 15/15 casos complementares. Módulo e CRCs pendentes. Sem instalação. / Module and CRCs remain pending. No installation.

**PCIe MSM · runtime normalizado offline / normalized offline runtime.** [27 verificações passaram](pci-msm-drv-review.md), com 177/177 funções e duas compilações idênticas. CRCs de diagnóstico e provedores ainda exigem validação independente. Sem instalação. / Diagnostic CRCs and providers require independent verification. No installation.

**Bluetooth codec e RMNET control · comparação adicional / additional comparison.** [btfmcodec](btfmcodec-reconstruction.md) e [rmnet_ctl](rmnet-ctl-reconstruction.md) passaram na comparação por ordem de símbolos e mapa de dados. CRCs de diagnóstico exigem validação independente. Sem acesso ao aparelho nesta rodada. / Both mapped comparisons passed. No device access.

**PCIe MSM · auditoria de fontes ampliada / expanded source audit.** [192/201 CRCs](../validation/pci-msm-drv-source-crc-audit.json) coincidem com objetos compilados de fontes documentadas. Nove não têm correspondência de fonte nesta auditoria. O runtime normalizado permanece coincidente. Sem instalação. / Nine lack source CRC evidence in this audit. No installation.

**PCIe MSM · auditoria de fontes concluída / source CRC audit complete.** [201/201 CRCs](../validation/pci-msm-drv-source-crc-audit.json) coincidem com fontes compiladas. Um provedor permanece parcial, a propriedade dos símbolos IPC é inferida e o hardware segue sem teste. Sem instalação. / One provider remains partial, IPC ownership is inferred and hardware remains untested. No installation.

**Bluetooth e RMNET · CRCs de fontes / source CRCs.** [btfmcodec](btfmcodec-reconstruction.md) tem 64/64 em objetos compilados. [rmnet_ctl](rmnet-ctl-reconstruction.md) tem 23/27 em objetos, três em sondagem de tipos e um conferido no provedor original. A sondagem do último diverge. Sem acesso ao aparelho nesta rodada. / The remaining probe mismatch is documented. No device access.

**QSEE IPC IRQ bridge · fontes offline / offline sources.** [37/37 CRCs](../validation/qsee-ipc-irq-bridge-source-crc-audit.json) coincidem com fontes compiladas. Duas compilações idênticas passaram na comparação normalizada. Provedores completos e hardware permanecem pendentes. Sem instalação. / Full providers and hardware remain unverified. No installation.

**SMMU proxy · tipo SMInvoke / SMInvoke type.** [O CRC restante](../validation/smcinvoke-type-probe.json) coincidiu na sondagem de tipo. Duas compilações do proxy foram idênticas e passaram na comparação offline. A implementação completa do provedor segue pendente. Sem instalação. / Full provider implementation remains unverified. No installation.

**BAM DMA · fonte original offline / original source offline.** [33/33 funções brutas, 82/82 CRCs e runtime normalizado coincidentes](bam-dma-reconstruction.md). Dois builds idênticos e 5.088 cenários simulados sem diferenças inesperadas. A variante opcional de energia muda o comportamento em falhas. Sem instalação. / Two identical builds and 5,088 simulated scenarios without unexpected differences. No installation.

**Sensor de sensibilidade · fonte NX769J offline / NX769J source offline.** [21/21 funções, 19/19 CRCs e runtime normalizado coincidentes](zte-sensor-sensitivity-stock-review.md). Dois builds idênticos e 560 cenários sysfs simulados sem diferenças. A variante preserva falhas de limpeza do original e requer revisão antes de ensaio. Sem instalação. / Stock cleanup limitations remain. No installation.

**Remoteproc Qualcomm · ordem SSR / SSR order.** [48/48 funções e runtime normalizado coincidem](rproc-qcom-common-ssr-order.md). Dois builds idênticos e dez cenários SSR emulados passaram. Cinco CRCs GLINK ainda usam módulos originais. Sem instalação. / Five GLINK CRCs still use stock modules. No installation.

**Cadeia GLINK · fontes offline / offline sources.** [GLINK SMEM](qcom-glink-smem-source-review.md) passou em 13/13 funções e runtime normalizado. Os 82 CRCs do [Remoteproc](rproc-qcom-common-ssr-order.md) agora vêm de fontes compiladas. O GLINK principal permanece parcial pela correção de limites. Sem instalação. / Main GLINK remains partial with its bounds correction. No installation.

**Sysmon · cadeia de fontes / source chain.** [21/21 funções e 50/50 CRCs coincidem](qcom-sysmon-source-chain.md). Dois builds idênticos. A cadeia GLINK permanece parcial. Sem instalação. / Two identical builds. GLINK remains partial. No installation.

**SYNX · ligação offline com fontes / source-backed offline link.** [105/105 CRCs de importação, 28/28 de exportação e 26/26 KCFI](synx-source-linked-review.md). 157/216 funções brutas coincidem. Runtime normalizado ainda diverge. Sem instalação. / Normalized runtime still differs. No installation.

**KGSL · comparação e provedores offline / offline comparison and providers.** [441 CRCs do kernel e 31 de módulos de fonte](kgsl-provider-coverage.md) coincidem. Duas versões esperadas permanecem pendentes. A base Nubia superou duas revisões CodeLinaro na comparação bruta. Sem instalação. / The Nubia base exceeded both CodeLinaro revisions in raw comparison. No installation.

**msm_performance · fonte candidata / source candidate.** [18/23 funções e CRC da exportação](msm-performance-source-review.md) coincidem. Há 48/52 CRCs de importação conferidos em fontes do kernel. Ligação e runtime pendentes. Sem instalação. / Linking and runtime remain pending. No installation.

**msm_performance · ligação offline / offline link.** [23/23 funções, 53/53 CRCs de importação, 1/1 de exportação e 1/1 KCFI](msm-performance-source-review.md) coincidem. A comparação normalizada passou com mapeamentos de caminho e etiquetas. Os provedores WALT e PMU foram conferidos como objetos. Sem instalação. / Normalized comparison passed with documented mappings. No installation.

**mem_object · ligação offline / offline link.** [15/15 funções, 32/32 CRCs de importação, 4/4 de exportação e 4/4 KCFI](mem-object-source-review.md). Comparação normalizada passou com diferenças documentadas nas etiquetas. Dois builds idênticos. Sem instalação. / Two identical builds. No installation.

**si_core_module · ligação offline / offline link.** [68/68 funções, 70/70 CRCs de importação, 9/9 de exportação e 9/9 KCFI](si-core-source-review.md). Comparação normalizada passou após selecionar o layout de cabeçalho e a ordem de objetos correspondentes. Dois builds idênticos. Sem instalação. / Two identical builds. No installation.

**smcinvoke_dlkm · ligação offline / offline link.** [103/103 funções, 82/82 CRCs de importação, 2/2 de exportação e 2/2 KCFI](smcinvoke-source-review.md). Comparação normalizada passou com diferenças nas linhas das etiquetas. Sem instalação. / Normalized comparison passed. No installation.

**hdcp_qseecom_dlkm · ligação offline / offline link.** [78/78 funções, 22/22 CRCs de importação, 16/16 de exportação e 16/16 KCFI](hdcp-source-review.md). O cabeçalho OnePlus correspondeu ao layout original. Comparação normalizada e dois builds idênticos. Sem instalação. / No installation.

**QSEECom e HDCP · reprodução no NVMe / NVMe reproduction.** [O proxy foi recompilado duas vezes](qseecom-hdcp-rebuild.md) com 5/5 funções e 8/8 CRCs de importação e exportação somados. O HDCP ligado ao novo proxy manteve 78/78 funções e 16/16 KCFI. Sem instalação. / Two proxy builds matched; HDCP matched with the rebuilt provider. No installation.

**QRTR · revisão de energia offline / offline power review.** [A inclusão do cabeçalho de rastreamento resolveu os três CRCs de endpoint](qrtr-power-review.md). 145/145 importações originais, 8/8 exportações, 8/8 KCFI e 63/65 funções brutas coincidem. Quatro importações adicionais permitem remover o rastreamento com segurança. Dois builds idênticos. Runtime integral divergente, IPC parcial e hardware sem teste. Sem instalação. / Full runtime differs, IPC remains partial and hardware is untested. No installation.

**AWP1921 · trabalho periódico / periodic work.** [Revisão offline](awp1921-worker-review.md) com 35/35 CRCs e 14/14 etiquetas KCFI. A variante evita a espera síncrona pelo próprio callback em 24 cenários simulados. Runtime e hardware permanecem pendentes. Sem instalação. / The variant avoids synchronous self-wait in simulated callbacks. Runtime and hardware remain pending. No installation.

**zlog_test · ciclo de vida / lifetime.** [Seis cenários simulados](zlog-test-lifetime-review.md) mostram filas e callbacks sem liberação na saída. Falhas de alocação e registro também retornam sucesso. Sem instalação. / Simulated exit leaves queues and callbacks registered. No installation.

**zlog_test · inicialização / initialization.** [Variante offline](zlog-test-init-review.md) desfaz alocações em seis falhas simuladas. A saída após sucesso continua insegura. Sem instalação. / Successful unload remains unresolved. No installation.

**WALT · afinidade NBIA / NBIA affinity.** [Objeto parcial e emulação](sched-walt-nbia-reconstruction.md) acrescentam controle, fila e trabalhador. Passaram 384 casos de alteração, 6 de permissão, 128 de fila, 192 do trabalhador e 500 por hook de decisão. Permanecem 67 nomes ausentes, inicialização e registro de hooks pendentes. Os bloqueios foram simulados. Sem instalação. / Locks were stubbed. No installation.
**ZLOG protegido · teste funcional limitado / scoped functional test.** [Provedor e consumidor corrigido ativos](zlog-protected-device-trial.md). A primeira tentativa foi revertida após divergência de CRC. O teste corrigido ativou e desativou os cinco clientes. Leitura da fila compartilhada e descarga física não verificadas. / Corrected test passed. Shared queue consumption and physical unload remain unverified.

**WALT · controles NBIA / NBIA controls.** [Quatro pares de callbacks](sched-walt-nbia-reconstruction.md) passaram em 34 cenários emulados por par. Dois objetos de builds limpos são idênticos. Restam 59 nomes de funções do original ausentes. Os callbacks não estão registrados e a inicialização segue pendente. Sem instalação. / Callbacks are not registered. Initialization remains pending. No installation.

**WALT · migração NBIA / NBIA migration.** [Oito funções](sched-walt-nbia-reconstruction.md) passaram em 30 consultas e 96 combinações de leitura e escrita emuladas. Quatro testes da candidata verificam rejeição de índices e topologias inválidos. Restam 51 nomes de funções do original ausentes. Dois builds limpos idênticos. Sem instalação. / Invalid indices and topologies are rejected by the candidate. No installation.

**WALT · restauração de prioridade / priority restoration.** [Três rotinas](sched-walt-nbia-reconstruction.md) passaram em 384 verificações, 24 casos de fila e 54 casos de trabalhador emulados. A candidata evita registrar sucesso após falha de fila. Restam 48 nomes ausentes. Dois builds idênticos. Sem instalação. / The candidate corrects a misleading failure-path log. No installation.

**WALT · controles SCP / SCP controls.** [Depuração e tempo ativo](sched-walt-nbia-reconstruction.md) passaram em 28 cenários emulados por par. Restam 44 nomes de funções ausentes. Dois builds idênticos. Os controles ainda não foram registrados. Sem instalação. / Controls remain unregistered. No installation.

**WALT · tabela de prioridade / priority table.** [Leitura e escrita](sched-walt-nbia-reconstruction.md) passaram em 16 sequências emuladas, incluindo rotação de 102 entradas. Um teste verifica a proteção do índice negativo. Restam 42 nomes ausentes. Dois builds idênticos. Sem instalação. / The candidate bounds a wrapped index. No installation.

**WALT · despertar de tarefas / task wakeup.** [A rotina](sched-walt-nbia-reconstruction.md) passou em 2.028 cenários emulados e um teste exclusivo de proteção contra tarefa nula. A candidata usa alocação atômica. Restam 41 nomes ausentes, com 24 CRCs exportados coincidentes. Dois builds idênticos. Sem instalação. / Concurrent table updates and device behavior remain unverified.

**WALT · controle de afinidade / affinity control.** [Conversor e controles](sched-walt-nbia-reconstruction.md) passaram em nove entradas e quatro sequências emuladas. Dois testes exclusivos verificam a proteção de entradas e índices. Restam 38 nomes ausentes. Dois builds idênticos. Sem instalação. / Kernel affinity calls were stubbed.

**WALT · configuração SCP / SCP configuration.** [Leitura e escrita](sched-walt-nbia-reconstruction.md) passaram em 374 sequências emuladas com relógio simulado. A comparação inclui estado e mensagens. Restam 36 nomes ausentes. Dois builds idênticos. Sem instalação. / Sysfs registration and real task behavior remain unverified.

**zte_reboot_ext · limites NVMEM / NVMEM boundaries.** [4.096 combinações e 512 casos variados](zte-reboot-ext-q6-rebuilt.md) passaram em emulação. Nove de 14 funções coincidem após normalizar desvios diretos. Cinco permanecem em revisão. Sem instalação. / Nine of 14 functions match after direct branch normalization. No installation.

**SMCInvoke · preparo offline / offline preparation.** [103/103 funções e 84 CRCs](smcinvoke-device-preflight.md) coincidem. A assinatura e as imagens locais foram verificadas. Os provedores originais estão ativos. Nenhuma gravação realizada. / Signature and local images verified. Stock providers are live. No writes performed.
**WALT · execução SCP / SCP execution.** [Fila, trabalhador e despertar](sched-walt-nbia-reconstruction.md) passaram em 1.400 e 1.800 comparações e dois estados do hook emulados. Dois testes exclusivos cobrem falha de fila e rejeição do escalonador. Restam 33 nomes ausentes e 15 adicionais. Dois builds idênticos. Sem instalação. / Hook registration and real concurrency remain unverified. No installation.


**ZRAM · limites e fonte Linux / boundaries and Linux source.** [A revisão 6.12.23](zram-oneplus-source-probe.md) documenta a proteção de tamanho zero e sua diferença em seis casos simulados. A candidata permanece parcial, sem instalação. / The candidate remains partial. No installation.
**WALT · inicialização NBIA / NBIA initialization.** [Grupo de 11 atributos e caminho de inicialização](sched-walt-nbia-reconstruction.md) reconstruídos. A emulação verificou nomes e permissões e seis cenários de sucesso e falha com liberação de recursos. Restam 32 nomes de funções ausentes. Dois builds idênticos. Sem instalação. / Other hooks and complete unload remain unverified. No installation.

**WALT · ajuste SAFG / SAFG adjustment.** [A rotina](sched-walt-nbia-reconstruction.md) passou em 4.000 comparações emuladas e três testes de entradas inválidas. Dois builds idênticos. Restam 31 nomes ausentes. A atualização dos contadores ainda está pendente. Sem instalação. / Counter updates remain pending. No installation.


**ZRAM · variante experimental / experimental variant.** [58/58 funções, 127 CRCs, 46 marcadores KCFI e 1.050 relocações](zram-oneplus-source-probe.md) coincidem. Passaram 48 limites e seis sequências emulados. A proteção de tamanho zero foi removida somente na variante experimental. QPaCE permanece parcial e o swap está ativo. Sem instalação. / QPaCE remains partial and swap is active. No installation.
**WALT · rastreamento / tracing.** [Cinco eventos Nubia e SAFG](sched-walt-nbia-reconstruction.md) têm campos e formatos de impressão idênticos aos do ELF original. Demanda e ajuste SAFG ligados aos caminhos candidatos. 711 corpos coincidem em bytes, 728 após normalização de chamadas, com 24 CRCs exportados coincidentes. Resta uma função ausente por nome. Dois builds idênticos. Sem instalação. / Other emissions and kernel delivery remain unverified. No installation.

**WALT · contadores SAFG / SAFG counters.** [2.500 comparações emuladas](sched-walt-nbia-reconstruction.md) passaram com registradores simulados. A inicialização cobre sete cenários de sucesso e falha. Todos os nomes de funções do original estão presentes, com 92 diferenças após normalização e 24 CRCs exportados coincidentes. Dois builds idênticos. Sem instalação. / Hardware counter access and kernel runtime remain unverified. No installation.

**WALT · frequência / frequency mapping.** [Conversão de utilização](sched-walt-nbia-reconstruction.md) passou em 2.500 comparações emuladas e três testes de proteção exclusivos da candidata. Dois builds idênticos. Sem instalação. / Hardware frequency behavior remains unverified. No installation.

**WALT · identificação do SoC / SoC identification.** [Configuração inicial e principal](sched-walt-nbia-reconstruction.md) coincidem em bytes após habilitar a identificação no build de diagnóstico. Passaram 40 e 44 cenários emulados. Restam 90 diferenças normalizadas e 24 CRCs exportados coincidentes. Dois builds idênticos. Sem instalação. / The provider and runtime remain unverified. No installation.

**WALT · frequência inteligente / smart frequency.** [Inicialização](sched-walt-nbia-reconstruction.md) passou em 110 cenários emulados. A atualização de capacidade foi simulada e o corpo compilado ainda difere do original. Sem instalação. / Capacity updates were stubbed. No installation.

**IMEM ZTE · leitura inline / inline read.** [Variante experimental](zte-imem-inline-review.md) reproduzível, 1.896 leituras e seis cenários de inicialização simulados. Duas de oito funções coincidem em bytes e chamadas diretas. Runtime divergente. Identidade do módulo anterior conferida somente por leitura. Sem instalação da variante. / Runtime differs. No experimental installation.

**WALT · despertar NBIA / NBIA wakeup.** [Chamada ausente no hook](sched-walt-nbia-reconstruction.md) corrigida. Dezesseis combinações emuladas passaram, incluindo oito que falhavam antes. Restam 89 diferenças normalizadas e 24 CRCs exportados coincidentes. Dois builds idênticos. Sem instalação. / The called NBIA routine was stubbed in the integration test. No installation.

**ZTE Stats · máscaras de CPU / CPU masks.** [Variante local](zte-stats-wide-mask-review.md) corrige o retorno para índices 32–63 e usa memória temporária acima de 64 CPUs. Dois builds idênticos, 45 CRCs coincidentes, 224 comparações e 160 casos de máscara ampla. Sem instalação. / No installation.

**WALT · limpeza de tarefas / task clearing.** [Limite de 496 bytes](sched-walt-nbia-reconstruction.md) corrigido. Seis testes emulados passaram, quatro divergiam antes. Restam 88 diferenças normalizadas e 24 CRCs exportados coincidentes. Dois builds idênticos. Sem instalação. / No installation.

**SMCInvoke · pré-verificação / preflight.** [Nova coleta](../validation/smcinvoke-preflight-refresh.json) confirmou os hashes do par de recuperação e das imagens locais. Somente leitura. Aguardando autorização específica para gravar. / Read-only. Specific write authorization remains pending.

**WALT · seleção de CPU ociosa / idle CPU selection.** [Duas etapas de busca e valor de retorno](sched-walt-nbia-reconstruction.md) ajustados ao binário original. Passaram 2.000 casos emulados. Restam 85 diferenças normalizadas e 24 CRCs exportados coincidentes. Dois builds idênticos. Sem instalação. / CPU availability was simulated. No installation.

**WALT · desajuste e capacidade / misfit and capacity.** [Comparação emulada](sched-walt-nbia-reconstruction.md) passou em 128 cenários de atualização e 2.880 de capacidade para as duas versões locais da rotina. Dependências de migração, pipeline e limites foram simuladas. Sem instalação. / Emulated checks passed with controlled topology and stubbed dependencies. No installation.

**WALT · entrada na fila / enqueue.** [Hook de entrada](sched-walt-nbia-reconstruction.md) passou em 3.072 combinações emuladas, com contabilização e decisões de capacidade simuladas. Sem instalação. / Enqueue state and calls matched with stubbed dependencies. No installation.

**SPS · ensaio alternativo preparado / alternate trial prepared.** [Dois builds idênticos e imagens verificadas](sps-drv-device-preflight.md). 131 funções, 72 CRCs de importação, 35 exportações e 35 KCFI coincidiram. O consumidor ativo usa 13 CRCs coincidentes. Sem gravação ou teste físico. / No device writes or physical test.

**WALT · migração e afinidade de 32 bits / migration and 32-bit affinity.** [Ordem da consulta corrigida](sched-walt-nbia-reconstruction.md). A candidata passou em 1.536 cenários emulados, com 736 divergências na anterior. Dois builds idênticos, 24 CRCs exportados coincidentes e 84 diferenças normalizadas restantes. Sem instalação. / Kernel calls were stubbed. No installation.

**WALT · histórico de demanda / demand history.** [Aumento NBIA aplicado à previsão](sched-walt-nbia-reconstruction.md). Passaram 2.000 cenários emulados, com 552 divergências na candidata anterior. Dois builds idênticos. Aumento NBIA e atualização de fila simulados. Sem instalação. / No installation.

**WALT · contabilização / runtime accounting.** [Comparação emulada](sched-walt-nbia-reconstruction.md) passou em 4.608 cenários com janelas, CPUs e contadores de ciclos simulados. Histórico e estatísticas foram substituídos no teste. Sem instalação. / No installation.

**WALT · rotação / rotation.** [17.280 etapas emuladas](sched-walt-nbia-reconstruction.md) passaram após corrigir a contagem de CPUs possíveis. A candidata anterior divergiu em 10.832 etapas. Atualização de frequência simulada. Sem instalação. / 17,280 emulated steps passed. Frequency updates were stubbed. No installation.

**WALT · capacidade de tarefas grandes / giant-task capacity.** [27.648 combinações emuladas](sched-walt-nbia-reconstruction.md) passaram após usar a capacidade armazenada pelo WALT. A versão anterior divergiu em 2.304. Contabilização cumulativa simulada. Sem instalação. / Cumulative accounting was stubbed. No installation.

**WALT · decisão de núcleos / core-control need.** [12.144 cenários emulados](sched-walt-nbia-reconstruction.md) passaram após corrigir a condição de espera. A versão anterior divergiu em 57. Relógio e bloqueios simulados. Sem instalação. / Clock and locks were stubbed. No installation.

**WALT · rastreamento SAFG / SAFG tracing.** [Correção dos argumentos e do divisor zero](sched-walt-nbia-reconstruction.md#rastreamento-safg-habilitado--enabled-safg-tracing). A emulação com rastreamento habilitado cobre estado e eventos de cálculo. Os campos adicionais do evento de atualização são preenchidos pela candidata e diferem dos registradores observados no original. Dois builds idênticos. Sem instalação. / Enabled tracing was emulated. Additional update fields differ from the stock register values and remain unverified on hardware. No installation.

**WALT · argumentos SAFG / SAFG adjustment arguments.** [4.000 cenários](../validation/sched-walt-safg-adjust-trace.json) compararam o evento habilitado e a utilização gravada. Houve 1.965 diferenças no registrador de retorno, ignorado pelo chamador observado. Sem instalação. / Trace arguments and stored utilization matched. The observed caller ignores the differing return register. No installation.

**WALT · espera de quadro / Frame sleep.** [2.344 cenários](../validation/sched-walt-inject-sleep.json) verificaram a proteção aritmética. Em 72 houve diferença intencional em relação ao original. Dois builds idênticos e regressões offline passaram. Sem instalação. / Two identical builds and offline regressions passed. The 72 intentional differences avoid arithmetic wrap. No installation.

**WALT · inicialização SAFG / SAFG initialization.** [Quatro casos](../validation/sched-walt-safg-init.json) confirmaram a ordem e os argumentos de registro antes do NBIA. Dois builds idênticos e regressões offline passaram. Sem instalação. / Registration order and arguments matched in four emulated cases. No installation.

**WALT · diagnóstico de fila / runqueue diagnostics.** [128 estados](../validation/sched-walt-rq-dump.json) tiveram mensagens e argumentos coincidentes na emulação. A candidata libera a referência da tarefa quando o diagnóstico retorna. Sem instalação. / The candidate releases the task reference on return. No installation.

**31/12/2026 ·** [Diagnóstico de tipos do msm-eva](msm-eva-offline-review.md). 382 marcas KCFI coincidem. Dez variantes de visibilidade de tipos não resolveram o CRC de msm_cvp_open. Candidata permanece parcial e sem instalação. / 382 KCFI tags match. Ten type visibility probes did not resolve the export CRC. Candidate remains partial and uninstalled.

**31/12/2026 ·** [mdt_loader](mdt-loader-offline-review.md). 20/20 CRCs de importação de fontes, 4/5 exportações e 4/7 corpos brutos coincidem. CRC e runtime ainda divergem. Sem instalação. / Partial diagnostic build, not installed.

**31/12/2026 ·** [llcc-qcom](llcc-qcom-offline-review.md). 27/27 CRCs de fontes, 8/8 exportações, 17/17 funções e 14/14 marcas KCFI coincidem. Duas compilações com runtime normalizado coincidente. Sem instalação. / Offline match, no installation.

**31/12/2026 ·** [msm-mmrm](msm-mmrm-offline-review.md). 44/44 CRCs de fontes, 7/7 exportações, 51/51 funções e 43/43 marcas KCFI coincidem. Duas compilações com runtime normalizado coincidente. Sem instalação. / Offline match, no installation.

**31/12/2026 ·** [gh_msgq](gh-msgq-offline-review.md). 24/24 CRCs de fontes, 7/7 exportações, 13/13 funções e 12/12 marcas KCFI coincidem. Runtime normalizado coincidente em duas compilações. Sem instalação. / Offline match, no installation.

**31/12/2026 ·** [SYNX · correção do callback](synx-source-linked-review.md). A candidata agora libera a alocação em todas as saídas. Sete caminhos passaram em teste com dependências simuladas. A função ARM64 coincide após desconsiderar três números de linha; o módulo completo ainda diverge. 105/105 CRCs de importação e 28/28 de exportação coincidem. Sem instalação. / Callback cleanup corrected and tested offline. Whole-module equivalence remains unverified.

**31/12/2026 ·** [EVA · revisões de cabeçalho](msm-eva-offline-review.md). Três variantes de fonte não resolveram o CRC de `msm_cvp_open`. Fontes e resultados registrados, sem alterar a candidata. / Three source header revisions did not resolve the export CRC. No device test.

**31/12/2026 ·** [qcom-dload-mode](qcom-dload-mode-offline-review.md). 36/36 CRCs diretos de fontes e 15/16 funções na auditoria de relocações coincidem. O manipulador de diagnóstico ainda difere. Nenhum comando de falha foi executado e não houve instalação. / Partial offline reconstruction, no device test.

**01/01/2027 ·** [FastRPC · montagem de mensagens](frpc-adsprpc-offline-review.md). 1.200 cenários ARM64 coincidiram até a entrada do transporte, incluindo 360 rejeições de prioridade. Transporte e DSP não foram testados. Sem instalação. / Message construction matched up to transport entry. No installation.

**01/01/2027 ·** [FastRPC · histórico TX](frpc-adsprpc-offline-review.md). 648 cenários coincidiram com transporte, relógio e bloqueios simulados. Sem DSP ou instalação. / TX history and return values matched with modeled services.

**01/01/2027 ·** [CoreSight · reprodução](coresight-repro-live.md). Duas compilações idênticas e identidade original confirmada por leitura. Há 16 dependentes ativos e cópia no ramdisk. Sem instalação. / Identical builds and live stock identity confirmed. Sixteen active dependents and a ramdisk copy remain relevant.

**01/01/2027 ·** [zte_tpd · gestos e sono](zte-tpd-reconstruction.md). 648 cenários ARM64 coincidiram em oito rotinas. A auditoria soma 644.369 verificações em 131 suítes. Sem instalação. / Eight settings routines matched in emulation. Full equivalence remains pending.

**01/01/2027 ·** [zte_tpd · abertura e tela](zte-tpd-reconstruction.md). 60 cenários coincidiram em simulação. A auditoria soma 644.429 verificações em 132 suítes. Sem instalação. / File and display settings matched in emulation.

**01/01/2027 ·** [zte_tpd · níveis](zte-tpd-reconstruction.md). 4.320 cenários coincidiram em cinco rotinas de configuração. Total de 648.749 verificações em 133 suítes. Sem instalação. / Five setting wrappers matched in emulation.

**01/01/2027 ·** [zte_tpd · tipos dos leitores](zte-tpd-reconstruction.md). Corrigidos cinco tipos de callback. 720 cenários passaram após a correção, com 649.469 verificações em 134 suítes. Dois builds idênticos e compilação estrita limpa. Sem instalação. / Five callback types corrected and tested. Full equivalence remains pending.

**01/01/2027 ·** [zte_tpd · escrita de configurações](zte-tpd-reconstruction.md). Oito tipos de callback e três conversões booleanas corrigidos. 288 cenários passaram. Auditoria completa de 649.757 verificações em 135 suítes, dois builds idênticos e compilação estrita limpa. Sem instalação. / Eight writers matched in emulation after correction.

**01/01/2027 ·** [zte_tpd · rotação da tela](zte-tpd-reconstruction.md). Tipo do callback corrigido e 36 cenários simulados passaram. Total de 649.793 verificações em 136 suítes. Dois builds idênticos e compilação estrita limpa. Sem instalação. / Display setting callback corrected and tested.

**01/01/2027 ·** [zte_tpd · leitores de gestos e estados](zte-tpd-reconstruction.md). Dez tipos de callback adicionais corrigidos. 2.160 cenários de leitura passaram. Auditoria de 651.233 verificações em 136 suítes, dois builds idênticos e compilação estrita limpa. Sem instalação. / Ten additional readers matched after type correction.

**01/01/2027 · [zte_tpd · limites de borda](zte-tpd-reconstruction.md).** Corrigida a ordem das cópias de ajuda. A leitura anterior divergiu em 70 de 280 cenários; após a correção, 280 leituras e 288 escritas coincidiram com serviços simulados. Auditoria de 660.188 verificações em 152 suítes, dois builds idênticos e compilação estrita limpa. Sem instalação. / Edge-limit read and write paths matched in emulation. Full equivalence remains pending.

**01/01/2027 · [zte_tpd · sysfs e modo de jogo](zte-tpd-reconstruction.md).** 549 casos de seis callbacks sysfs e 433 de jogo e identificação coincidiram em simulação. Foram observadas 72 chamadas simuladas ao comando de jogo. Total de 661.170 verificações em 154 suítes. Código do módulo inalterado. Logs e hardware não foram validados. Sem instalação. / Modeled callbacks and game dispatch matched. No installation.

**01/01/2027 · [zte_tpd · eventos de log](zte-tpd-reconstruction.md).** Corrigido o tratamento da contagem e do relógio. 912 casos de contagem e 4.608 de entrega coincidiram em simulação. Total de 666.690 verificações em 156 suítes. Dois builds idênticos, compilação estrita limpa. Sem instalação. / Event accounting and modeled delivery matched. Full equivalence remains pending.

**01/01/2027 · [zte_tpd · registro de logs](zte-tpd-reconstruction.md).** Corrigida a formatação do identificador de chip sem sinal. Em 80 casos, 70 coincidiram integralmente e dez diferiram pela limpeza do buffer na candidata. Outros 72 casos de ciclo de trabalho coincidiram. Total de 666.842 verificações em 158 suítes. Dois builds idênticos e compilação estrita limpa. Sem instalação. / Buffer initialization still differs. No installation.

**01/01/2027 · [zte_tpd · diagnóstico sysfs](zte-tpd-reconstruction.md).** 30 leituras e 66 escritas coincidiram em simulação, com 15 notificações. Total de 666.938 verificações em 159 suítes. O código do módulo permanece inalterado. Sem instalação. / Modeled diagnostic reads and writes matched.

**01/01/2027 · [Configuração do kernel / Kernel configuration](kernel-config-device-review.md).** A configuração lida por ADB tinha 18 valores diferentes da usada nos builds históricos. Com Rust Android 12909517, bindgen 0.69.5 e pahole 1.25, `olddefconfig` coincidiu nos 6.401 valores comparados, tratando ausentes como desativados. `modules_prepare` passou. Dois objetos `zte_tpd.o` idênticos mantiveram 112 nomes de funções coincidentes após normalização. A ligação final parou pela ausência da lista original de módulos protegidos. Sem instalação. / Matching Android tools reproduced the comparable configuration values and prepared the tree. Final linking remains blocked by the missing protected-module list. No installation.

**01/01/2027 · [pci-msm-drv · configuração do aparelho](pci-msm-drv-review.md#configuração-do-aparelho--01012027--device-configuration).** A recompilação local confirmou 189/189 CRCs de provedores do kernel. Dois objetos intermediários idênticos preservaram 179/179 símbolos de função brutos e 512 casos simulados passaram. A ligação final, os 12 CRCs de outros provedores nesta configuração e o hardware permanecem pendentes. Sem instalação. / Device-derived kernel configuration reproduced 189 provider CRCs and two intermediate objects. Final linking and hardware remain unverified.

**01/01/2027 · [Lista GKI protegida](kernel-config-device-review.md).** A [regra da árvore histórica](../references/nx809j-gki-protected-list-source.json) gerou 101 nomes. A geração coincidiu com a função da fonte pública fixada. A ligação diagnóstica passou sem modificar a configuração. A correspondência com o build do fabricante permanece sem confirmação. / The historical GKI rule reproduced the protected-name list for diagnostic linking.

**01/01/2027 · [pci-msm-drv · ligação diagnóstica](pci-msm-drv-review.md).** Duas ligações idênticas, 201/201 importações, 16/16 exportações, 27/27 verificações normalizadas e 512 casos simulados. O CRC SSR foi [regenerado da fonte](../validation/pci-msm-device-config-rproc-export-20270101.json). Três atribuições IPC seguem inferidas. `vermagic` diferente, sem BTF, assinatura ou teste físico. / Diagnostic links matched. Physical PCIe remains untested.

**01/01/2027 · [zte_tpd · configuração do aparelho](zte-tpd-reconstruction.md#configuração-do-aparelho-e-ligação-diagnóstica--01012027).** Três compilações diagnósticas idênticas, 666.938 casos simulados e compilação estrita limpa. A comparação mantém 112/359 nomes normalizados coincidentes. Sem assinatura ou instalação. / Diagnostic builds reproduced. Full equivalence remains pending.

**01/01/2027 · [PCIe · provedores observados](pci-msm-drv-review.md#provedores-observados-e-nova-ligação--01012027--observed-providers-and-relink).** A leitura ADB confirmou a atribuição de 12 símbolos. Dois objetos IPC geraram 20/20 CRCs iguais aos originais. Duas ligações de PCIe coincidiram, com 201/201 importações e 16/16 exportações. `vermagic`, BTF, remoteproc completo e hardware seguem pendentes. Sem instalação. / All 12 provider owners were observed. Two diagnostic links matched. No installation.

**01/01/2027 · [zte_tpd · ligação com CRCs de fonte](zte-tpd-reconstruction.md#crcs-de-fonte-e-nova-ligação--01012027--source-crcs-and-relink).** 147 CRCs do kernel, seis de provedores e três imports adicionais coincidem. Duas ligações idênticas. [161 suítes e 668.018 casos](../validation/zte-tpd-source-linked-suites-20270101.json), com diferenças de limpeza e inicialização documentadas. A comparação normalizada segue em 112/359 nomes. Sem instalação. / Full equivalence remains pending.

## 01/01/2027 · zte_tpd — BTF em execução

[Comparação de nove layouts e reprodução de BTF dividido](../validation/zte-tpd-runtime-btf-layouts-20270101.json) concluídas localmente com BTF lido do kernel. A candidata permanece parcial e não foi instalada. / Nine layouts match and split BTF is reproducible on the host. The candidate remains partial and uninstalled.

## 01/01/2027 · gh_msgq — BTF e identidade

[Identidade original ativa](../validation/gh-msgq-live-build-id-20270101.json), [três layouts e BTF reproduzível](../validation/gh-msgq-runtime-btf-20270101.json). O vermagic difere no campo de release e o inventário situa o original em vendor_boot. Nenhum ensaio foi feito. / Live stock identity, three layouts and reproducible split BTF were checked. No device trial was performed.

## 01/01/2027 · LLCC e MMRM — BTF e identidade

[LLCC](../validation/llcc-runtime-btf-20270101.json) e [MMRM](../validation/mmrm-runtime-btf-20270101.json) passaram em 13 e 12 comparações de layouts compartilhados e em reprodução de BTF local. [LLCC ativo é original](../validation/llcc-live-build-id-20270101.json). [MMRM ativo corresponde à candidata anterior](../validation/mmrm-live-build-id-20270101.json), incluindo hash do arquivo. As novas candidatas não foram instaladas. / Selected layouts and split BTF were checked. No new installation occurred.

## 01/01/2027 · EVA, FastRPC e PCIe — BTF estruturado

[Relatório e reprodução](runtime-btf-review.md). Vinte tipos compartilhados selecionados coincidem em cada candidata. Duas cópias com BTF dividido foram idênticas por candidata. Identidades ativas correspondem aos originais. Nenhuma instalação foi realizada. / Selected layouts and split BTF were checked locally. Live identities match stock.

## 01/01/2027 · aw9620x — ciclo de entrada

[Revisão da limpeza](aw9620x-nx809j-offline-review.md#ciclo-de-entrada-revisado--01012027--input-lifecycle-review) e [dois builds](../validation/aw9620x-input-lifecycle-build-20270101.json). A candidata segue a API Linux e diverge do original na liberação. Foram simuladas 82.944 combinações no computador. Sem instalação. / The cleanup correction is intentional and full equivalence remains unverified.

## 01/01/2027 · AW9620x — reset e identificação

[A sequência de reset revisada](aw9620x-nx809j-offline-review.md#reset-e-identificação--01012027--reset-and-identification) passou em 192 cenários ARM64 simulados após 192 divergências na versão anterior. A [compilação reproduzível](../validation/aw9620x-soft-reset-build-20270101.json) mantém 63/63 CRCs de importação, mas a comparação de código e o `vermagic` ainda diferem. Não instalado. / Reset matched in simulation after correction. Full equivalence remains unverified.

## 01/01/2027 · zte_tpd — estruturas e identidade atual

[32 layouts selecionados](../validation/zte-tpd-structured-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-structured-btf-build-20270101.json) reproduziu. O [Build ID ativo](../validation/zte-tpd-live-identity-refresh-20270101.json) corresponde ao original. A reconstrução permanece parcial e sem instalação. / Selected layouts match; the live Build ID is stock. Full equivalence remains pending.

## 01/01/2027 · zte_tpd — retomada tipada

[A rotina de retomada](zte-tpd-reconstruction.md#retomada-em-c-tipado--01012027--typed-resume) foi reescrita em C tipado. [409 cenários](../validation/zte-tpd-resume-state-20270101.json) passaram com serviços simulados. [162 suítes](../validation/zte-tpd-resume-typed-suites-20270101.json) reuniram 668.427 verificações. A compilação rigorosa ficou limpa e duas compilações coincidiram. A equivalência integral e o teste físico permanecem pendentes. / Typed resume matched in modeled cases. No installation occurred.

## 01/01/2027 · zte_tpd — entrega de toque tipada

[A entrega de eventos](zte-tpd-reconstruction.md#entrega-de-toque-em-c-tipado--01012027--typed-touch-dispatch) foi convertida para C tipado. [5.120 casos](../validation/zte-tpd-touch-events-typed-20270101.json) e [486 limites](../validation/zte-tpd-touch-boundaries-20270101.json) coincidiram com serviços simulados. O tratamento de contagem inválida acima de dez difere do original. [163 suítes](../validation/zte-tpd-touch-typed-suites-20270101.json) reuniram 668.913 verificações. Sem instalação. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · leitura de flash tipada / Typed flash read

[A rotina](zte-tpd-reconstruction.md#leitura-de-flash-em-c-tipado--01012027--typed-flash-read) foi reescrita em C tipado. [5.472 casos](../validation/zte-tpd-read-flash-20270101.json) coincidiram com transporte simulado, incluindo falhas e múltiplos blocos. [164 suítes](../validation/zte-tpd-read-flash-typed-suites-20270101.json) reuniram 674.385 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · configuração de boot tipada / Typed boot configuration

[A leitura](zte-tpd-reconstruction.md#configuração-de-boot-em-c-tipado--01012027--typed-boot-configuration) usa campos tipados das versões 1 e 3. [3.360 casos](../validation/zte-tpd-read-boot-layout-20270101.json) coincidiram em simulação. [165 suítes](../validation/zte-tpd-read-boot-typed-suites-20270101.json) reuniram 677.745 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · campos em bits / Report bits

Os opcodes 5 e 6 passaram a usar uma leitura compartilhada. [6.720 casos](../validation/zte-tpd-report-bits-20270101.json) coincidiram após corrigir o tratamento da largura zero. [166 suítes](../validation/zte-tpd-report-bits-typed-suites-20270101.json) reuniram 684.465 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · campos de contato / Touch object fields

Os opcodes 7 a 14 passaram a usar o leitor de bits compartilhado. [27.120 casos](../validation/zte-tpd-report-fields-20270101.json) coincidiram em simulação. [167 suítes](../validation/zte-tpd-report-fields-typed-suites-20270101.json) reuniram 711.585 verificações. A [coleta](../validation/zte-tpd-stock-live-20270101.json) confirmou o original ativo. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · campos globais / Global fields

[43.720 casos](../validation/zte-tpd-report-global-fields-20270101.json) coincidiram em simulação para os campos globais. [168 suítes](../validation/zte-tpd-report-global-fields-typed-suites-20270101.json) reuniram 755.305 verificações. Os opcodes especiais e callbacks continuam em revisão. Sem instalação. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · campos especiais / Special fields

[43.776 casos](../validation/zte-tpd-report-special-20270101.json) coincidiram em simulação. Os callbacks tipados e a CFI passaram nas suítes existentes. [169 suítes](../validation/zte-tpd-report-special-typed-suites-20270101.json) reuniram 799.081 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · parser estruturado / structured parser

[1.200 laços](../validation/zte-tpd-report-counted-loops-20270101.json) coincidiram em simulação. [170 suítes](../validation/zte-tpd-structured-parser-suites-20270101.json) reuniram 800.281 verificações com diferenças de escopo documentadas. O driver continua parcial e sem instalação. / Full equivalence and physical validation remain unverified.

### 01/01/2027 · zte_tpd · limites de toque / touch limits

[18.228 casos](../validation/zte-tpd-limit-area-20270101.json) coincidiram em simulação. [171 suítes](../validation/zte-tpd-limit-area-suites-20270101.json) reuniram 818.509 verificações com diferenças de escopo documentadas. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · área de rejeição / ghost contact area

[58.782 casos](../validation/zte-tpd-ghost-area-20270101.json) coincidiram em simulação. [172 suítes](../validation/zte-tpd-ghost-area-suites-20270101.json) reuniram 877.291 verificações com diferenças de escopo documentadas. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · rotação de toque / touch rotation

[1.728 casos](../validation/zte-tpd-touch-rotation-20270101.json) coincidiram em simulação após corrigir o offset de escrita. [173 suítes](../validation/zte-tpd-touch-rotation-suites-20270101.json) reuniram 879.019 verificações com diferenças de escopo documentadas. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · pressão e movimento / touch press

[6.000 estados](../validation/zte-tpd-touch-press-state-20270101.json) coincidiram em simulação após corrigir o caminho de bordas verticais. [174 suítes](../validation/zte-tpd-touch-press-suites-20270101.json) reuniram 885.019 verificações com diferenças de escopo documentadas. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · liberação de toque / touch release

[8.000 estados](../validation/zte-tpd-touch-release-state-20270101.json) coincidiram em simulação após corrigir chamadas de tempo e um offset. [175 suítes](../validation/zte-tpd-touch-release-suites-20270101.json) reuniram 893.019 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · contatos fantasma / ghost contacts

[9.000 casos](../validation/zte-tpd-ghost-check-state-20270101.json) coincidiram em simulação. [176 suítes](../validation/zte-tpd-ghost-check-suites-20270101.json) reuniram 902.019 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · reinício de contatos fantasma / ghost reset work

[256 casos](../validation/zte-tpd-ghost-work-state-20270101.json) coincidiram em simulação. [177 suítes](../validation/zte-tpd-ghost-work-suites-20270101.json) reuniram 902.275 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · recuperação Synaptics / Synaptics ghost reset

[12 cenários](../validation/zte-tpd-syna-ghost-reset-state-20270101.json) coincidiram em simulação. [178 suítes](../validation/zte-tpd-syna-ghost-reset-suites-20270101.json) reuniram 902.287 verificações. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · leitores tipados / typed getters

[3.000 casos](../validation/zte-tpd-typed-getters-state-20270101.json) coincidiram em simulação para 15 leitores. [179 suítes](../validation/zte-tpd-typed-getters-suites-20270101.json) reuniram 905.287 verificações. Logs e hardware não foram validados. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · escritores tipados / typed setters

[768 casos](../validation/zte-tpd-typed-setters-state-20270101.json) coincidiram em simulação para sete escritores. [180 suítes](../validation/zte-tpd-typed-setters-suites-20270101.json) reuniram 906.055 verificações. Logs e hardware não foram validados. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · níveis / level setters

[3.528 casos](../validation/zte-tpd-level-setters-state-20270101.json) coincidiram em simulação para sete escritores e chamadas ao controlador. [181 suítes](../validation/zte-tpd-level-setters-suites-20270101.json) reuniram 909.583 verificações. Logs e hardware não foram validados. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · liberação e reinício / input release and reset

[1.212 cenários](../validation/zte-tpd-input-reset-state-20270101.json) e [217 casos de reflash](../validation/zte-tpd-input-reset-reflash-20270101.json) coincidiram em simulação. [182 suítes](../validation/zte-tpd-input-reset-suites-20270101.json) reuniram 909.800 verificações com diferenças de escopo documentadas. Sem instalação ou teste físico. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · notificações do painel / panel notifications

[288 cenários](../validation/zte-tpd-panel-callback-state-20270101.json) coincidiram em simulação. [Compilações](../validation/zte-tpd-panel-callback-build-20270101.json) reproduziram os CRCs verificados. [Regressão offline](../validation/zte-tpd-panel-callback-suites-20270101.json) concluída. Teste físico pendente. / Hardware testing remains pending.

### 01/01/2027 · zte_tpd · interface de quadros / frame ioctl

[864 cenários](../validation/zte-tpd-frame-ioctl-state-20270101.json) coincidiram em simulação. [Compilações](../validation/zte-tpd-frame-ioctl-build-20270101.json) reproduziram. Regressão completa e teste físico pendentes. / Full equivalence remains unverified.

### 01/01/2027 · zte_tpd · abertura e fechamento / open and release

[12 cenários](../validation/zte-tpd-open-release-state-20270101.json) coincidiram em simulação. [Duas compilações incrementais](../validation/zte-tpd-open-release-incremental-20270101.json) reproduziram. [Regressão da revisão anterior](../validation/zte-tpd-frame-ioctl-suites-20270101.json) concluída. Revisão atual sem regressão completa ou teste físico.

## Touchscreen sysfs · 01/01/2027

[Informações e energia](../validation/zte-tpd-sysfs-power-clean-suites-20270101.json) passaram na regressão offline e em duas compilações limpas. [Interrupções](../validation/zte-tpd-sysfs-irq-state-20270101.json) coincidiram em 768 cenários simulados. A [auditoria incremental](../validation/zte-tpd-sysfs-irq-build-20270101.json) passou nos CRCs verificados. A [regressão de interrupções](../validation/zte-tpd-sysfs-irq-suites-20270101.json) passou em 188 suítes. A [compilação rigorosa](../validation/zte-tpd-sysfs-irq-strict-20270101.json) e a [verificação limpa](../validation/zte-tpd-sysfs-irq-clean-verification-20270101.json) passaram. A revisão permanece parcial e sem teste físico.

## Firmware sysfs · 01/01/2027

[864 cenários](../validation/zte-tpd-sysfs-fw-update-state-20270101.json) coincidiram com serviços simulados. A [regressão](../validation/zte-tpd-sysfs-fw-update-suites-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-sysfs-fw-update-strict-20270101.json) passaram. Nenhum firmware foi gravado.

## Diretórios sysfs · 01/01/2027

[26 cenários](../validation/zte-tpd-sysfs-dirs-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-sysfs-dirs-suites-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-sysfs-dirs-strict-20270101.json) passaram. A revisão permanece sem teste físico.

## Diretórios de teste e leitores tipados · 01/01/2027

Os testes de [diretórios](../validation/zte-tpd-testing-dirs-state-20270101.json), [gestos](../validation/zte-tpd-gesture-readers-state-20270101.json) e [níveis](../validation/zte-tpd-typed-level-readers-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-typed-level-readers-suites-20270101.json) reuniu 193 suítes. A [compilação rigorosa](../validation/zte-tpd-typed-level-readers-strict-20270101.json) passou após retomada controlada. Sem instalação ou teste físico. / Physical validation remains pending.

## Estados de toque · 01/01/2027

[2.160 cenários](../validation/zte-tpd-state-readers-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-state-readers-suites-20270101.json) reuniu 194 suítes. A [compilação rigorosa](../validation/zte-tpd-state-readers-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Comandos de estado · 01/01/2027

[84 cenários](../validation/zte-tpd-state-writes-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-state-writes-suites-20270101.json) reuniu 195 suítes. A [compilação rigorosa](../validation/zte-tpd-state-writes-strict-20270101.json) passou após retomada controlada. Sem instalação ou teste físico. / Physical validation remains pending.

## Comandos de caneta e headset · 01/01/2027

[64 cenários](../validation/zte-tpd-number-writes-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-number-writes-suites-20270101.json) reuniu 196 suítes. A [compilação rigorosa](../validation/zte-tpd-number-writes-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Comando de suspensão · 01/01/2027

[24 cenários](../validation/zte-tpd-suspend-command-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-suspend-command-suites-20270101.json) reuniu 197 suítes. A [compilação rigorosa](../validation/zte-tpd-suspend-command-strict-20270101.json) passou. O tipo do callback externo e o teste físico permanecem pendentes. / Physical validation remains pending.

## Ruído, rotação e bloqueio de dedo · 01/01/2027

[288 cenários de ruído](../validation/zte-tpd-noise-rotation-noise-20270101.json), [120 leituras](../validation/zte-tpd-noise-rotation-cached-reads-20270101.json) e [36 comandos de rotação](../validation/zte-tpd-noise-rotation-display-setting-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-noise-rotation-suites-20270101.json) reuniu 199 suítes. A [compilação rigorosa](../validation/zte-tpd-noise-rotation-strict-20270101.json) passou. A candidata segue parcial e sem instalação. / Physical validation remains pending.

## Buffer de firmware · 01/01/2027

[123 cenários](../validation/zte-tpd-fw-buffer-state-20270101.json) foram comparados em simulação. Nove falhas de alocação têm uma diferença intencional no ponteiro liberado. A [regressão](../validation/zte-tpd-fw-buffer-suites-20270101.json) reuniu 200 suítes. A [compilação rigorosa](../validation/zte-tpd-fw-buffer-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Transferências sysfs de firmware · 01/01/2027

[432 cenários](../validation/zte-tpd-fw-sysfs-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-fw-sysfs-suites-20270101.json) reuniu 201 suítes. A [compilação rigorosa](../validation/zte-tpd-fw-sysfs-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## GPIO e interrupção da tela · 01/01/2027

[80 cenários](../validation/zte-tpd-gpio-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-gpio-suites-20270101.json) reuniu 202 suítes. A [compilação rigorosa](../validation/zte-tpd-gpio-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Desligamento e limpeza de quadros · 01/01/2027

[16 cenários](../validation/zte-tpd-shutdown-frame-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-shutdown-frame-suites-20270101.json) reuniu 203 suítes. A [compilação rigorosa](../validation/zte-tpd-shutdown-frame-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Comandos de configuração e bloqueio de dedo · 01/01/2027

[288 cenários de configuração](../validation/zte-tpd-command-writers-settings-20270101.json) e [168 de bloqueio](../validation/zte-tpd-command-writers-finger-lock-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-command-writers-suites-20270101.json) reuniu 203 suítes. A [compilação rigorosa](../validation/zte-tpd-command-writers-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Estado de identificação e BBAT · 01/01/2027

[96 cenários adicionais](../validation/zte-tpd-probe-status-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-probe-status-suites-20270101.json) reuniu 204 suítes. A [compilação rigorosa](../validation/zte-tpd-probe-status-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Comandos de gestos e modos · 01/01/2027

[216 cenários](../validation/zte-tpd-gesture-commands-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-gesture-commands-suites-20270101.json) reuniu 204 suítes. A [compilação rigorosa](../validation/zte-tpd-gesture-commands-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Sensibilidade e palma · 01/01/2027

[36 cenários](../validation/zte-tpd-sensitivity-command-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-sensitivity-command-suites-20270101.json) reuniu 205 suítes. A [compilação rigorosa](../validation/zte-tpd-sensitivity-command-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Informações do módulo · 01/01/2027

[2.304 cenários](../validation/zte-tpd-module-info-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-module-info-suites-20270101.json) reuniu 205 suítes. A [compilação rigorosa](../validation/zte-tpd-module-info-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Autoteste · 01/01/2027

[1.620 casos exatos e 108 diferenças de limpeza](../validation/zte-tpd-self-test-handlers-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-self-test-handlers-suites-20270101.json) reuniu 205 suítes. A [compilação rigorosa](../validation/zte-tpd-self-test-handlers-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Partição de jogo · 01/01/2027

[11 casos de escrita](../validation/zte-tpd-game-partition-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-game-partition-suites-20270101.json) reuniu 205 suítes. A [compilação rigorosa](../validation/zte-tpd-game-partition-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Energia e identificação · 01/01/2027

[9 cenários adicionais](../validation/zte-tpd-power-workers-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-power-workers-suites-20270101.json) reuniu 206 suítes. A [compilação rigorosa](../validation/zte-tpd-power-workers-strict-20270101.json) passou. Sem instalação ou teste físico. / Physical validation remains pending.

## Limites de borda · 01/01/2027

[280 leituras](../validation/zte-tpd-edge-commands-read-20270101.json) e [288 escritas](../validation/zte-tpd-edge-commands-write-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-edge-commands-suites-20270101.json) reuniu 206 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Inicialização da plataforma · 01/01/2027

[Entrada](../validation/zte-tpd-platform-probe-entry-20270101.json), [propriedades](../validation/zte-tpd-platform-probe-dt-20270101.json), [recursos](../validation/zte-tpd-platform-probe-resources-20270101.json) e [finalização](../validation/zte-tpd-platform-probe-tail-20270101.json) foram comparados em simulação. Há diferenças de limpeza documentadas. [Regressão](../validation/zte-tpd-platform-probe-suites-20270101.json) com 206 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Diagnóstico de toque fantasma · 01/01/2027

[280 leituras](../validation/zte-tpd-ghost-debug-read-20270101.json) e [40 escritas](../validation/zte-tpd-ghost-debug-write-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-ghost-debug-suites-20270101.json) reuniu 206 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Comandos antigos do dispositivo de caracteres · 01/01/2027

[107 cenários](../validation/zte-tpd-legacy-ioctl-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-legacy-ioctl-suites-20270101.json) reuniu 209 suítes, incluindo os diagnósticos de toque fantasma. A documentação anterior indicava 36 escritas de diagnóstico e foi corrigida para 40 conforme o relatório. Sem instalação ou teste físico. / Physical validation remains pending.

## IRQ moderno e identificação no aparelho · 01/01/2027

[2.880 cenários](../validation/zte-tpd-modern-irq-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-modern-irq-suites-20270101.json) reuniu 210 suítes. A [coleta somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou a identidade original em execução e o vínculo SPI. Sem instalação ou teste físico da candidata. / Physical validation remains pending.

## Reset de hardware · 01/01/2027

[4.608 cenários](../validation/zte-tpd-hw-reset-ioctl-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-hw-reset-ioctl-suites-20270101.json) reuniu 211 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Buffer de informações · 01/01/2027

[576 cenários](../validation/zte-tpd-info-buffer-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-info-buffer-suites-20270101.json) reuniu 212 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Resposta de configuração · 01/01/2027

[10.368 cenários](../validation/zte-tpd-config-reply-state-20270101.json) passaram em simulação após correção dos campos. A [regressão](../validation/zte-tpd-config-reply-suites-20270101.json) reuniu 213 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Aplicação de configuração · 01/01/2027

[1.416 cenários](../validation/zte-tpd-config-apply-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-config-apply-suites-20270101.json) reuniu 214 suítes. A [sondagem](../inventory/device-status.md) foi atualizada em leitura. Sem instalação ou teste físico. / Physical validation remains pending.

## Buffer compartilhado de configuração · 01/01/2027

[432 cenários](../validation/zte-tpd-config-buffer-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-config-buffer-suites-20270101.json) reuniu 215 suítes. Sem instalação ou teste físico. / Physical validation remains pending.

## Registro e espera de quadros · 01/01/2027

[112 cenários](../validation/zte-tpd-queue-wait-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-queue-wait-suites-20270101.json) reuniu 216 suítes. A [sondagem](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução. Sem instalação ou teste físico. / Physical validation remains pending.

## Consumo de quadros · 01/01/2027

[2.592 cenários](../validation/zte-tpd-frame-consume-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-frame-consume-suites-20270101.json) reuniu 217 suítes e 942.987 verificações estáticas e simuladas. A [sondagem](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução. Sem instalação ou teste físico da candidata. / Physical validation remains pending.

## Resposta de comando · 01/01/2027

[4.320 cenários](../validation/zte-tpd-send-response-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-send-response-suites-20270101.json) reuniu 218 suítes e 947.307 verificações estáticas e simuladas. A [sondagem](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução. Sem instalação ou teste físico da candidata. / Physical validation remains pending.

## Buffer de envio · 01/01/2027

[864 cenários](../validation/zte-tpd-send-buffer-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-send-buffer-suites-20270101.json) reuniu 219 suítes e 948.171 verificações estáticas e simuladas. A [sondagem](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução. Sem instalação ou teste físico da candidata. / Physical validation remains pending.

## Fluxo de envio · 01/01/2027

[162 cenários](../validation/zte-tpd-send-message-state-20270101.json) passaram em simulação, incluindo cópias parciais. A [regressão](../validation/zte-tpd-send-message-suites-20270101.json) reuniu 220 suítes e 948.333 verificações estáticas e simuladas. A [sondagem](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução. Sem instalação ou teste físico da candidata. / Physical validation remains pending.

## Argumento de ioctl · 01/01/2027

[64 cenários](../validation/zte-tpd-ioctl-packet-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-ioctl-packet-suites-20270101.json) reuniu 221 suítes e 948.397 verificações estáticas e simuladas. A [sondagem](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução. Sem instalação ou teste físico da candidata. / Physical validation remains pending.


## zte_tpd · Leitura de quadros / Frame retrieval

[576 cenários](../validation/zte-tpd-get-frame-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-get-frame-suites-20270101.json) reuniu 222 suítes e 948.973 verificações estáticas e simuladas. Sem instalação ou teste físico da candidata. / Physical validation remains pending.


## zte_tpd · Cópia de quadros / Frame copy

[360 cenários](../validation/zte-tpd-frame-copy-state-20270102.json) passaram em simulação. A [regressão](../validation/zte-tpd-frame-copy-suites-20270102.json) reuniu 223 suítes e 949.333 verificações estáticas e simuladas. Sem instalação ou teste físico da candidata. / Physical validation remains pending.


## zte_tpd · Tipos de relatório / Queued types

[2.304 cenários](../validation/zte-tpd-queued-types-state-20270102.json) passaram em simulação. A [regressão](../validation/zte-tpd-queued-types-suites-20270102.json) reuniu 223 suítes e 949.333 verificações estáticas e simuladas. Sem instalação ou teste físico da candidata. / Physical validation remains pending.

**mem_buf · prepare_altmap (02/01/2027).** 39/39 funções coincidem. O CRC de exportação continua diferente e não houve instalação. [Revisão de tipos / Type review](../validation/mem-buf-prepare-altmap-review-20270102.json) · [Relatório / Report](mem-buf-offline-review.md).

**aw9620x · Firmware (02/01/2027).** O retorno da atualização foi alinhado ao original em 960 cenários simulados. A candidata continua parcial e não instalada. [Evidências / Evidence](../validation/aw9620x-firmware-wrapper-20270102/mapped-summary.json) · [Relatório / Report](aw9620x-nx809j-offline-review.md).

**aw9620x · Parada / Stop (02/01/2027).** 198 de 216 cenários coincidem. Nos 18 restantes, a candidata evita uma escrita após falha de leitura. Sem instalação. [Comparação / Comparison](../validation/aw9620x-stop-poll-20270102/stop.json).

## 2027-01-02 · CoreSight core · pré-verificação / preflight

[A candidata](coresight-core-preflight.md) passou nas comparações locais de funções, CRCs, KCFI, dados e metadados. Dois builds idênticos e 3.000 casos de conexão simulados. As imagens locais passaram na verificação AVB e de conteúdo. O original continua ativo com 16 dependentes. Sem gravação ou teste físico.

The original remains live. The signed candidate and image pair are prepared for an authorized TWRP trial. Physical trace capture remains unverified.

## 2027-01-02 · CoreSight core · ensaio no aparelho / device trial

[Resultado](../validation/coresight-core-device-result.json) confirmou boot, hash, Build ID, 16 dependentes ativos e 144 dispositivos registrados. O TWRP verificou os backups antes da gravação e a leitura das partições coincidiu. Sem restauração. A captura física de rastreamento continua pendente.

The authorized trial confirmed boot, identity and live consumers. Physical trace capture remains untested.

## 2027-01-02 · msm-eva · revisões do núcleo / core revisions

[Três revisões](../validation/msm-eva-pinned-core-revisions-20270102.json) compilaram com a configuração do aparelho. Nenhuma reproduziu o CRC original de `msm_cvp_open`. [Fontes fixadas](../references/nx809j-msm-eva-source-abi/eva-core-revisions-20270102.json). A candidata permanece parcial, sem instalação.

All three source revisions built. None matched the stock export CRC. No device write was made for EVA.

## 2027-01-02 · LLCC · ensaio no aparelho / device trial

[Boot e vínculo](llcc-qcom-device-trial.md) confirmados com a candidata Coding-BR e cinco dependentes ativos. O TWRP verificou os backups e os hashes das duas partições. O cache físico e a retomada ainda não foram medidos. / Boot and binding passed. Physical cache and resume remain untested.

## 2027-01-02 · qcom_llcc_pmu · ensaio no aparelho / device trial

[Boot e vínculo](qcom-llcc-pmu-device-trial.md) confirmados. O contador de leitura produziu amostras não nulas nas CPUs 0 e 4 durante o evento. Retomada e precisão ainda não foram verificadas. / Boot, binding and limited counter samples passed.

## 2027-01-02 · qcom_scmi_client · ensaio no aparelho / device trial

[Boot e vínculo](qcom-scmi-client-device-trial.md) confirmados nos nós CPUCP e PDP. Transferências e retomada seguem sem teste direto. / Boot and binding passed. Transfers and resume remain untested.

## 2027-01-02 · qcom-pmu-lib · compilação reproduzível / reproducible build

[34 funções, 56 CRCs de importação, 9 exportações e 26 marcas KCFI](qcom-pmu-lib-reproducible.md) coincidiram. Foram comparadas 240 consultas simuladas. Sem acesso ao aparelho nesta etapa. / No device access in this step.

## 2027-01-02 · cpucp_fast · provedor WALT parcial / partial WALT provider

[As cinco funções e os 15 CRCs coincidem em duas compilações](cpucp-fast-source-provider.md). O objeto WALT ainda tem divergências e não foi validado como módulo carregável. / WALT remains partial.

## 2027-01-02 · msm-eva · revisão adicional de ABI / additional ABI revision

[Uma revisão adicional foi compilada](../validation/msm-eva-history-probe-20270102.json). O CRC de `msm_cvp_open` continua diferente. / The export CRC remains different.

## PDR de áudio · revisão offline de 2027-01-02

| Módulo / Module | Resultado / Result | Evidência / Evidence |
|---|---|---|
| `q6_pdr_dlkm` | 4/4 funções, 5/5 CRCs de importação, 2/2 exportações e 2/2 KCFI. Dois ELF idênticos com `vermagic` conferido. Cadeia parcial. / Two identical ELF builds; provider chain remains partial. | [Revisão](q6-pdr-source-chain-offline.md) |
| `pdr_interface` | 14/14 funções brutas e runtime normalizado coincidentes. Remoteproc parcial, `vermagic` diagnóstico. / Partial Remoteproc, diagnostic vermagic. | [Relatório](../validation/pdr-interface-source-partial-candidate.json) |

Sem acesso ao aparelho nesta etapa. A função física e a equivalência integral continuam pendentes. / No device access in this step. Physical operation and full equivalence remain unverified.

## zte_ramdisk_reboot · revisão offline de 2027-01-02

Foram conferidos 30 CRCs de importação, a exportação e 8/13 corpos brutos. [5.472 casos simulados](../validation/zte-ramdisk-reboot-extended-write-probe.json) passaram. [16 variantes](../validation/zte-ramdisk-write-variants.json) não ampliaram a correspondência. O runtime permanece divergente. [Revisão](zte-ramdisk-offline-review.md). / Runtime remains divergent. No device access.

## q6_notifier_dlkm · revisão offline de 2027-01-02

[14/14 corpos, 32/32 CRCs, 5/5 exportações e 5/5 KCFI](q6-notifier-source-offline.md). Dois ELF idênticos. PDR e Remoteproc continuam parciais. Sem acesso ao aparelho. / Providers remain partial; no device access.

## microdump_collector · revisão offline de 2027-01-02

[4/4 corpos, 14/14 CRCs e 15 cenários simulados](microdump-collector-source-offline.md) coincidiram em duas compilações idênticas. Remoteproc permanece parcial. Sem acesso ao aparelho. / Remoteproc remains partial. No device access.

## GPR, SPF e ADSP · revisão offline de 2027-01-02

[45 corpos e 125 CRCs de importação](audio-gpr-spf-adsp-source-offline.md) coincidiram em duas compilações por módulo. A cadeia Q6 e Remoteproc permanece parcial. Sem acesso ao aparelho. / The transitive chain remains partial. No device access.

## audio_prm_dlkm · revisão offline de 2027-01-02

[14 funções, 26 CRCs e cinco exportações](audio-prm-source-offline.md) coincidiram. Seis verificações simuladas passaram. Provedores transitivos parciais. Sem acesso ao aparelho. / Transitive providers remain partial. No device access.

## pinctrl_lpi_dlkm · revisão offline de 2027-01-02

[30 funções, 49 CRCs e 29 verificações simuladas](pinctrl-lpi-source-offline.md) coincidiram. Provedores transitivos parciais. Sem acesso ao aparelho. / No device access.

## qcom_glink · cálculo DMA de 2027-01-02

[792 cenários simulados coincidiram](qcom-glink-stock-behavior.md). Uma função mantém duas instruções diferentes. A variante pode reproduzir retorno aritmético do original e permanece apenas para análise offline. / Comparison only, no installation.

## qcom_glink_spss · revisão offline de 2027-01-02

[13 funções, 40 CRCs, duas exportações e duas marcas KCFI](qcom-glink-spss-source-offline.md) coincidiram. O provedor GLINK permanece parcial. Sem acesso ao aparelho. / The GLINK provider remains partial. No device access.

## glink_probe · revisão offline

[9 funções, 27 CRCs e 11 verificações simuladas](glink-probe-source-offline.md) coincidiram. Provedores transitivos parciais. Sem acesso ao aparelho. / Transitive providers remain partial. No device access.

## glink_pkt · revisão offline

[30 funções, 98 CRCs e 6 verificações simuladas](glink-pkt-source-offline.md) coincidiram. Provedor GLINK parcial. Sem acesso ao aparelho. / GLINK remains partial. No device access.

## qce50_dlkm · revisão offline

[59 funções, 78 CRCs, 19 exportações e 15 verificações simuladas](qce50-source-offline.md) coincidiram. O provedor SPS foi recompilado de fonte. Sem acesso ao aparelho. / The SPS provider was rebuilt from source. No device access.

## qcedev-mod_dlkm · revisão offline

[46 funções e 91 CRCs](qcedev-source-offline.md) coincidiram em duas compilações. Sem acesso ao aparelho. / Two builds matched. No device access.

## qcrypto-msm_dlkm · revisão offline

[130 funções, 89 CRCs e 12 exportações](qcrypto-source-offline.md) coincidiram. Sem acesso ao aparelho. / No device access.

## charger-ulog-glink · cadeia de fontes offline

[18/18 funções e runtime normalizado coincidiram](charger-ulog-glink-source-chain-review.md) em duas compilações idênticas. Foram usados 28 CRCs de kernel, três de logging e três do PMIC. O CRC de registro do PMIC diverge. Sem instalação ou teste físico. / Partial source-chain diagnostic, no device test.

## UCSI e Altmode GLINK · cadeias offline

[UCSI e Altmode](usb-glink-source-chain-review.md) tiveram duas compilações idênticas cada. 17/17 e 16/16 funções coincidiram. Altmode passou 3.087 casos ARM64 simulados. O CRC de registro do PMIC diverge. Sem acesso ao aparelho. / Partial, no device access.

## Remoteproc e PDR · cadeia SSR offline

[Remoteproc e PDR](rproc-pdr-ssr-source-chain-review.md) coincidiram em duas compilações independentes por módulo. 48/48 e 14/14 funções, respectivamente. Dez cenários SSR simulados coincidiram. GLINK permanece parcial. Sem acesso ao aparelho. / Upstream GLINK remains partial.

## PMIC GLINK e carregador · revisão de tipos e fontes

[A revisão BTF do PMIC](pmic-glink-btf-visibility-review.md) confirmou 15/15 funções nas três variantes de depuração. O CRC de registro continua divergente. [A sondagem do carregador](qti-battery-charger-source-probe.md) produziu objetos reproduzíveis e três funções ZTE isoladas coincidentes. A candidata completa segue pendente. A leitura do aparelho foi somente informativa. / PMIC registration CRC remains different. The charger source probe is partial. Device access was read-only.

## zte_fingerprint · comparação com Goodix

[A fonte Goodix adaptada](zte-fingerprint-goodix-source-probe.md) produziu duas candidatas vinculadas idênticas. Foram observadas 25/30 funções em bytes, 26/30 após normalização de chamadas internas, 23 etiquetas KCFI e 1.394 cenários simulados coincidentes. Os 74 CRCs de importação foram gerados a partir de fontes. O runtime completo e o provedor ZLOG ainda divergem. A identidade do módulo carregado foi consultada somente para leitura. / The source probe remains partial and was not installed.

## zte_ramdisk_reboot · revisão offline de tipos e inicialização

[9/13 corpos brutos e 12/12 marcas KCFI comparáveis](zte-ramdisk-reboot-reconstruction.md) coincidem. Os 30 CRCs de importação e o CRC de exportação coincidem. Passaram 1.484 casos básicos e 5.472 ampliados em simulação. Duas compilações coincidem no runtime normalizado entre si. O Kbuild reproduziu o vermagic do original sem alterar as seções executáveis. O runtime e o layout ainda divergem do original. Sem instalação ou carregamento. / Partial offline review, no device test.

## msm-eva · comparação de tipos BTF

[A comparação](msm-eva-offline-review.md) encontrou uma possível colisão de nomes privados em `clock_info`. O CRC de `msm_cvp_open` continua divergente. Sem instalação. / A possible private type-name collision was identified. The export CRC remains unresolved.

## 2027-01-02 · mem_buf · par AVB preparado

[O par local](../validation/mem-buf-boot-trial-20270102.json) passou nas verificações AVB. A [linha de base](../validation/mem-buf-device-baseline-20270102.json) confirmou as identidades originais. O [procedimento TWRP](mem-buf-offline-review.md#par-avb-e-preparação-do-ensaio--avb-pair-and-trial-preparation) está preparado. Sem gravação ou teste físico. / The AVB pair and read-only baseline passed. TWRP access, specific authorization and physical testing remain pending.

## 2027-01-02 · mem_buf · ensaio autorizado

[Boot, identidade e vínculos](mem-buf-device-trial.md) conferidos. Tela e áudio curto confirmados pelo usuário. Transferências diretas e suspensão/retomada pendentes. / Boot, identity and binding passed. The user confirmed display and short audio playback. Direct transfers and suspend/resume remain untested.

## 2027-01-02 · mem_buf_msgq · candidata preparada

[Três builds idênticos](../validation/mem-buf-msgq-reproducibility-20270102.json) coincidiram em 12 funções, 42 CRCs de importação, 11 de exportação e 12 prefixos KCFI. A assinatura e o par AVB foram verificados localmente. O `mem_buf` ativo foi preservado na imagem. Sem gravação da candidata. [Revisão](mem-buf-msgq-offline-review.md). / The candidate is prepared offline. A specific device trial remains pending.

## 2027-01-02 · mem_buf_dev · revisão offline

[Três builds idênticos](../validation/mem-buf-dev-reproducibility-20270102.json) coincidiram em 116 funções, 104 CRCs de importação, 67 de exportação e 104 prefixos KCFI. Uma cópia foi assinada localmente. O original permanece ativo. [Revisão](mem-buf-dev-offline-review.md). / The AVB pair was subsequently prepared locally.

## 2027-01-02 · mem_buf_msgq · ensaio autorizado

[Boot, identidade e vínculos](mem-buf-msgq-device-trial.md) conferidos. O par anterior foi preservado e os hashes gravados foram lidos no TWRP. Tela e áudio curto confirmados pelo usuário. A troca direta de mensagens e a suspensão/retomada seguem pendentes. / Boot, identity and binding passed. The user confirmed display and short audio playback. Direct message exchange and suspend/resume remain untested.

**mem_buf_dev · par preparado.** [O par AVB](../validation/mem-buf-dev-boot-trial-20270102.json) preservou os dois módulos já validados. A [base somente de leitura](../validation/mem-buf-dev-device-baseline-20270102.json) confirmou o original. Sem gravação. / Specific authorization remains required.

## 2027-01-02 · mem_buf_dev · ensaio autorizado

[Boot, identidade e vínculos](mem-buf-dev-device-trial.md) conferidos. Tela e áudio curto confirmados pelo usuário. Transferências diretas e suspensão/retomada permanecem pendentes. / Boot, identity and binding passed. Direct transfers and suspend/resume remain untested.

## 2027-01-02 · gh_msgq · candidata preparada

[Dois builds idênticos](../validation/gh-msgq-reproducibility-20270102.json) coincidiram em 13 funções, 24 CRCs de importação, sete de exportação e 12 prefixos KCFI. A assinatura e o par AVB foram verificados localmente. Os três módulos de memória ativos foram preservados na imagem. [Revisão](gh-msgq-offline-review.md). / No candidate write. A specific trial remains pending.

## 2027-01-02 · gh_msgq · ensaio autorizado

[Boot, identidade e vínculos](gh-msgq-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Transferências diretas e suspensão/retomada seguem pendentes. / Boot, identity and binding passed. Direct transfers and suspend/resume remain untested.

## 2027-01-02 · gh_arm_drv · candidata preparada

[Dois builds idênticos](../validation/gh-arm-drv-reproducibility-20270102.json) coincidiram em sete funções, dez CRCs de importação, cinco de exportação e sete prefixos KCFI. A assinatura e o par AVB foram verificados localmente. A [base somente de leitura](../validation/gh-arm-drv-device-baseline-20270102.json) confirmou o original ativo. [Revisão](gh-arm-drv-offline-review.md). / A specific device trial remains pending.

## 2027-01-02 · gh_dbl · revisão offline

[Dois builds idênticos](../validation/gh-dbl-reproducibility-20270102.json) coincidiram em 15 funções, 19 CRCs de importação, dez de exportação e 13 prefixos KCFI. A assinatura foi verificada localmente. Sem gravação no aparelho. [Revisão](gh-dbl-offline-review.md). / No device write.

## 2027-01-02 · gh_rm_drv · revisão offline

[Dois builds idênticos](../validation/gh-rm-drv-reproducibility-20270102.json) coincidiram em 129 funções, 85 CRCs de importação, 67 de exportação e 124 prefixos KCFI. Os provedores foram compilados de fonte. A assinatura foi verificada localmente. Sem gravação. [Revisão](gh-rm-drv-offline-review.md). / Physical testing remains pending.

## 2027-01-02 · gh_mem_notifier · revisão offline

[Dois builds idênticos](../validation/gh-mem-notifier-reproducibility-20270102.json) coincidiram em cinco funções, seis CRCs de importação, dois de exportação e cinco prefixos KCFI. A assinatura foi verificada localmente. Sem gravação. [Revisão](gh-mem-notifier-offline-review.md). / Device testing remains pending.

## 2027-01-02 · gh_vcpu_mgr · revisão offline

[Dois builds idênticos](../validation/gh-vcpu-mgr-reproducibility-20270102.json) coincidiram em 20 funções, 63 CRCs de importação, um de exportação e 20 prefixos KCFI. A assinatura foi verificada localmente. Sem gravação. [Revisão](gh-vcpu-mgr-offline-review.md). / Device testing remains pending.

**gh_arm_drv · simulação ARM64.** [90 casos](../validation/gh-arm-drv-arm64-emulation-20270102.json) coincidiram com serviços IRQ e IDR simulados. O hipervisor e a suspensão seguem sem teste. / No hypervisor or suspend test.

## 2027-01-02 · gh_arm_drv · ensaio autorizado

[Boot, identidade e vínculo](gh-arm-drv-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Interrupções físicas e suspensão/retomada seguem pendentes. / Physical interrupts and suspend/resume remain untested.

**gh_dbl · par preparado.** [O par AVB](../validation/gh-dbl-boot-trial-20270102.json) preservou os cinco módulos validados. A [base](../validation/gh-dbl-device-baseline-20270102.json) confirmou o original ativo. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · qcom_tzmem · revisão offline

[Dois builds idênticos](../validation/qcom-tzmem-reproducibility-20270102.json) coincidiram em nove funções, 26 CRCs de importação, sete de exportação e oito prefixos KCFI. A assinatura foi verificada localmente. Sem gravação. [Revisão](qcom-tzmem-offline-review.md). / No device trial.

## 2027-01-02 · gh_dbl · ensaio autorizado

[Boot, identidade e vínculos](gh-dbl-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Tráfego direto de doorbell e suspensão/retomada seguem pendentes. / Direct doorbell traffic and suspend/resume remain untested.

**gh_rm_drv · par preparado.** [O par AVB](../validation/gh-rm-drv-boot-trial-20270102.json) preservou seis módulos validados. A [base](../validation/gh-rm-drv-device-baseline-20270102.json) confirmou a identidade original e os vínculos dos provedores. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · qcom-scm · revisão offline

[Dois builds idênticos](../validation/qcom-scm-reproducibility-20270102.json) coincidiram em 132 funções, 93 CRCs de importação, 98 de exportação e 124 prefixos KCFI. A assinatura foi verificada localmente. Sem gravação desta candidata. [Revisão](qcom-scm-offline-review.md). / Device testing remains pending.

## 2027-01-02 · gh_rm_drv · ensaio autorizado

[Boot, identidade e vínculos](gh-rm-drv-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Operações diretas e suspensão/retomada seguem pendentes. / Direct operations and suspend/resume remain untested.

**qcom_tzmem · par preparado.** [O par AVB](../validation/qcom-tzmem-boot-trial-20270102.json) preservou os sete módulos validados. A [base](../validation/qcom-tzmem-device-baseline-20270102.json) confirmou a identidade original e o vínculo com `qcom_scm`. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · mem-prot e gh_rm_heap_manager · revisão offline

[mem-prot](mem-prot-offline-review.md) e [gh_rm_heap_manager](gh-rm-heap-manager-offline-review.md) produziram dois builds idênticos cada. As comparações de funções, CRCs e KCFI e as assinaturas passaram localmente. Sem gravação dessas candidatas. / Physical testing remains pending.

## 2027-01-02 · qcom_tzmem · ensaio autorizado

[Boot, identidade e vínculo](qcom-tzmem-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Operações diretas no mundo seguro e suspensão/retomada seguem pendentes. / Direct secure-world operations and suspend/resume remain untested.

**qcom-scm · par preparado.** [O par AVB](../validation/qcom-scm-boot-trial-20270102.json) preservou oito módulos validados. A [base](../validation/qcom-scm-device-baseline-20270102.json) confirmou o original e seus vínculos. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · qcom-scm · ensaio autorizado

[Boot, identidade e vínculos](qcom-scm-device-trial.md) conferidos. Os 41 vínculos anteriores permaneceram presentes. O TWRP verificou a recuperação e os hashes gravados. Tela, áudio curto e prévia da câmera confirmados pelo usuário. Operações seguras completas e suspensão/retomada seguem pendentes. / Protected operations and suspend/resume remain untested.

**mem-prot · par preparado.** [O par AVB](../validation/mem-prot-boot-trial-20270102.json) preservou nove módulos validados. A [base](../validation/mem-prot-device-baseline-20270102.json) confirmou o original e seus vínculos. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · mem-prot · ensaio autorizado

[Boot, identidade e vínculos](mem-prot-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Transições diretas de proteção de memória e suspensão/retomada seguem pendentes. / Direct protection transitions and suspend/resume remain untested.

**gh_rm_heap_manager · par preparado.** [O par AVB](../validation/gh-rm-heap-manager-boot-trial-20270102.json) preservou dez módulos validados. A [base](../validation/gh-rm-heap-manager-device-baseline-20270102.json) confirmou o original e os vínculos com os provedores. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · gh_rm_heap_manager · ensaio autorizado

[Boot, identidade e vínculos](gh-rm-heap-manager-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Operações diretas de heap e suspensão/retomada seguem pendentes. / Direct heap operations and suspend/resume remain untested.

**gh_mem_notifier · par preparado.** [O par AVB](../validation/gh-mem-notifier-boot-trial-20270102.json) preservou onze módulos validados. A [base](../validation/gh-mem-notifier-device-baseline-20270102.json) confirmou o original e os vínculos. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · gh_mem_notifier · ensaio autorizado

[Boot, identidade e vínculos](gh-mem-notifier-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Notificações diretas e suspensão/retomada seguem pendentes. / Direct notifications and suspend/resume remain untested.

## 2027-01-02 · gh_vcpu_mgr · par preparado

[O par AVB](../validation/gh-vcpu-mgr-boot-trial-20270102.json) preserva 12 módulos validados. A [base](../validation/gh-vcpu-mgr-device-baseline-20270102.json) confirmou o original e os vínculos com `gh_rm_drv` e `gh_panic_notifier`. Sem gravação. / Specific authorization remains pending.

## 2027-01-02 · gh_vcpu_mgr · ensaio autorizado

[Boot, identidade e vínculos](gh-vcpu-mgr-device-trial.md) conferidos. O TWRP verificou a recuperação e os hashes gravados. Tela e áudio curto confirmados pelo usuário. Operações diretas de vCPU e suspensão/retomada seguem pendentes. / Direct vCPU operations and suspend/resume remain untested.
