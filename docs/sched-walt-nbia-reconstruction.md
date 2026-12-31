# sched-walt · reconstrução Nubia em análise / Nubia reconstruction review

## Português

A candidata combina a fonte pública OnePlus SM8850, duas funções da LineageOS e código reconstruído a partir do módulo NX809J original. Dois builds ARM64 offline em diretórios distintos produziram objetos idênticos em bytes com os caminhos de compilação normalizados. Foram encontrados 744 corpos idênticos em bytes e 752 após normalizar chamadas internas, entre 820 nomes únicos do original. Os 24 CRCs exportados coincidem. Todos os nomes do original estão presentes e há 7 nomes adicionais na candidata. Restam 68 diferenças normalizadas. A comparação agrupa nomes duplicados e não comprova relocações, dados, ABI completa ou execução no kernel.

A reconstrução acrescentou o buffer circular, o cálculo `nbia_task_demand_boost` e a inicialização `nbia_fork_init`. Os dois últimos foram ligados aos pontos correspondentes de atualização de histórico e inicialização de tarefas. A emulação ARM64 comparou estados, retornos e mensagens de depuração das rotinas de buffer, além de 1.460 casos de aumento de demanda e 500 casos de inicialização. O teste usa substitutos para chamadas do kernel. Para a inicialização, projeta os campos do original em `task+0xec0` e os da candidata no armazenamento dinâmico do kernel preparado. Essa projeção não comprova compatibilidade do layout no aparelho.

Também foram reconstruídas as rotinas de controle de afinidade, enfileiramento e trabalho assíncrono. A emulação comparou 384 casos de alteração de afinidade, 6 de permissão, 128 de enfileiramento, 192 do trabalhador e 500 casos de cada uma das duas decisões de afinidade. O teste substitui as chamadas do kernel, inclusive os bloqueios, e compara estados projetados, mensagens e solicitações. Não testa concorrência real. O trabalhador candidato usa alocação atômica e sincroniza o enfileiramento com a parada. As entradas de início e parada ainda não estão ligadas à inicialização NBIA, e os hooks de afinidade ainda não foram registrados.

Foram acrescentados os pares de leitura e escrita de depuração, fila, intervalo e tamanho do buffer. A emulação comparou 34 cenários por par, com e sem buffer, incluindo entradas inválidas e limites. As rotinas de tamanho pressupõem um buffer alocado para 10.000 entradas, como na inicialização original. Os callbacks ainda não estão registrados no sysfs. Os métodos do buffer e os bloqueios foram simulados nesses testes.

Os controles de migração por CPU acrescentam oito funções. A emulação comparou 30 consultas e 96 combinações de escrita e leitura com listas de clusters simuladas. A candidata rejeita índices e topologias fora dos limites em vez de acionar a instrução de interrupção observada no original. Quatro testes exclusivos da candidata verificam essa proteção. O byte de depuração e o intervalo do estado SCP foram identificados por deslocamento. Os demais campos ainda precisam ser reconstruídos.

A restauração de prioridade acrescenta a verificação do estado do filho, o enfileiramento e o trabalhador que solicita o retorno ao escalonamento normal. A emulação cobriu 384 verificações, 24 casos de fila e 54 casos de trabalhador. A candidata usa alocação atômica e evita a mensagem de sucesso que o original emitia após falha de enfileiramento. Um teste específico verifica essa diferença. O registro dos hooks e o ciclo de vida do trabalhador continuam pendentes.

Os pares de depuração e tempo ativo SCP passaram em 28 cenários por par. A leitura do tempo retorna nanossegundos e a escrita recebe milissegundos, conforme o original. Os controles ainda não estão registrados no sysfs.

A tabela de ajustes de prioridade tem leitura e escrita reconstruídas. Dezesseis sequências emuladas cobrem inclusão, atualização, remoção, limpeza e rotação de 102 entradas. A candidata limita o índice de rotação mesmo após um valor negativo, evitando a interrupção observada no original. Um teste exclusivo verifica esse caso. A leitura usa o mesmo bloqueio da escrita para obter uma cópia consistente.

O despertar de tarefas também foi reconstruído. Em 2.028 cenários emulados foram comparados os pedidos de restauração, as mensagens e as alocações. A candidata retorna com tarefa nula e usa alocação atômica. A máscara temporária é calculada e liberada, como no caminho observado, sem aplicação direta de afinidade nessa função. A leitura da tabela durante o despertar é sem bloqueio e não garante uma atualização inteira diante de escrita concorrente.

O controle de afinidade por tarefa e o conversor decimal foram reconstruídos. Nove entradas do conversor e quatro sequências de leitura e escrita passaram na emulação, incluindo 103 inserções e a restauração. Dois testes exclusivos verificam o retorno sem interrupção para um campo extra e a rotação limitada após o contador ficar negativo. As alterações de afinidade foram registradas por substitutos e não aplicadas ao aparelho.

A configuração persistente SCP foi reconstruída com leitura e escrita. Em 374 sequências, a emulação comparou a saída, os registros e os 272 bytes do estado, com depuração ligada e desligada. O relógio foi simulado. Foram incluídas entradas inválidas, campos extras e substituições de configuração. A aplicação em tarefas reais continua pendente.

A fila SCP, o trabalhador e a entrada de despertar foram reconstruídos. A emulação comparou 1.400 casos de fila, 1.800 de trabalhador e dois estados de habilitação. Dois testes adicionais verificaram a liberação após falha de fila e a rejeição de prioridade. A candidata usa alocação atômica e limita os nomes de tarefas usados nas mensagens. A concorrência real continua pendente.

A inicialização NBIA foi reconstruída e ligada ao caminho de inicialização WALT. Os 11 atributos e suas permissões coincidem com o original. Seis cenários emulados cobrem sucesso e falhas de alocação, objeto, trabalhador, hook de afinidade e sysfs. A candidata só publica o grupo depois de preparar o trabalhador e registrar o hook de afinidade. O hook SAFG é registrado separadamente na inicialização WALT. Em falha, libera os recursos adquiridos. Os demais hooks e a descarga completa continuam sem validação. A entrega dos tracepoints e a atualização de contadores SAFG ainda exigem validação no kernel. Restam diferenças nas funções já presentes. Os recursos opcionais OPLUS e estatísticas WALT permanecem desativados na configuração de diagnóstico. A candidata continua parcial, sem módulo carregável validado e sem teste no telefone.

O ajuste de utilização SAFG foi reconstruído e ligado ao cálculo de frequência. A emulação comparou 4.000 combinações de CPU, políticas, percentuais e utilização, incluindo limites de 64 bits. Três testes exclusivos verificam entradas inválidas. O cálculo usa valores por CPU, cuja atualização ainda está pendente. A candidata ignora índices inválidos e ponteiros nulos.

As cinco definições de rastreamento Nubia e SAFG foram reconstruídas. A comparação ELF confirmou os campos, seus tipos, deslocamentos e formatos de impressão. Os eventos de demanda e ajuste SAFG foram ligados aos respectivos caminhos. A emissão dos demais eventos e a entrega no kernel continuam sem validação.

## English

The candidate combines public OnePlus SM8850 source, two LineageOS functions and code reconstructed from the NX809J stock module. Two clean offline ARM64 builds in different directories produced byte-identical objects with build paths mapped. Of 820 unique stock function names, 744 bodies matched byte for byte and 752 matched after normalizing internal calls. All 24 exported CRCs matched. All 820 unique stock names are present, with 7 additional candidate names. 68 differences remain after normalizing internal calls. Name-based comparison collapses duplicates and does not establish data, relocation, full ABI or kernel runtime equivalence.

The reconstruction adds the circular buffer, `nbia_task_demand_boost` and `nbia_fork_init`. The latter two are wired into the corresponding history and task initialization paths. ARM64 emulation compared state, return values and debug messages for the buffer routines, plus 1,460 demand-boost cases and 500 initialization cases. Kernel calls are stubbed. The initialization test projects fields from stock `task+0xec0` to the prepared kernel's dynamic vendor storage. This projection does not prove device layout compatibility.

Affinity control, queueing and asynchronous worker routines have also been reconstructed. Emulation compared 384 affinity-change cases, 6 permission cases, 128 queue cases, 192 worker cases and 500 cases for each of the two affinity decisions. Kernel calls, including locks, are stubbed. The tests compare projected state, logs and requests and do not test real concurrency. The candidate uses atomic allocation and serializes queueing against shutdown. Worker start and stop are not wired into NBIA initialization, and affinity hooks are not registered.

Read/write pairs for debugging, queue enable, interval and buffer size have been added. Emulation compared 34 cases per pair, with and without a buffer, including invalid inputs and boundaries. Size controls assume storage for 10,000 entries as in stock initialization. These callbacks are not registered in sysfs. Buffer methods and locks were stubbed in these tests.

CPU migration controls add eight functions. Emulation compared 30 lookups and 96 store/show combinations with simulated cluster lists. The candidate rejects out-of-range indices and topologies instead of triggering the trap observed in stock. Four candidate-only tests check this protection. The SCP debug byte and interval were identified by offset. Other state fields remain unresolved.

Priority restoration adds the child-state check, queueing and the worker that requests normal scheduling. Emulation covered 384 checks, 24 queue cases and 54 worker cases. The candidate uses atomic allocation and avoids the stock success message after a failed enqueue. A specific test checks this difference. Real hook execution and worker lifecycle remain unverified.

SCP debugging and active-time controls passed 28 cases per pair. Time reads return nanoseconds and writes accept milliseconds, as in stock. These controls are not registered in sysfs.

Priority-table read/write callbacks are reconstructed. Sixteen emulated sequences cover insertion, replacement, deletion, clearing and rotation through 102 entries. The candidate bounds the rotation index after a negative value, avoiding the stock trap. A candidate-only test checks this case. Reads take the writer lock for a consistent snapshot.

Task wakeup has also been reconstructed. In 2,028 emulated cases, restoration requests, logs and allocations were compared. The candidate returns for a null task and uses atomic allocation. The temporary mask is computed and freed, with no direct affinity application observed in this function. Table reads during wakeup are lockless and do not guarantee a complete snapshot during concurrent writes.

Per-task affinity controls and the decimal converter have been reconstructed. Nine converter inputs and four read/write sequences passed emulation, including 103 insertions and restoration. Two candidate-only tests check handling of an extra field and a bounded rotation after a negative counter. Affinity changes were recorded by stubs and were not applied to the device.

Persistent SCP configuration read/write callbacks are reconstructed. Emulation compared output, logs and all 272 state bytes in 374 sequences with debugging enabled and disabled. The clock was stubbed. Tests include invalid inputs, extra fields and configuration replacement. Application to real tasks remains pending.

The SCP queue, worker and wakeup entry have been reconstructed. Emulation compared 1,400 queue cases, 1,800 worker cases and two enable states. Two additional tests check freeing on queue failure and scheduler rejection. The candidate uses atomic allocation and bounds task names in logs. Hook registration and real concurrency remain pending.

NBIA initialization is reconstructed and wired into WALT initialization. The 11 attributes and permissions match stock. Six emulated scenarios cover success and allocation, object, worker, affinity hook and sysfs failures. The candidate publishes the group after starting the worker and registering the affinity hook. The SAFG hook is registered separately in WALT initialization. The candidate releases acquired resources on failure. Other hooks and complete unload remain unverified. Kernel trace delivery and SAFG counter updates still need runtime validation. Differences in existing functions remain unresolved. Optional OPLUS features and WALT statistics are disabled in the diagnostic configuration. The candidate remains partial, with no validated loadable module or phone test.

## Fontes e reprodução / Sources and reproduction

- [OnePlus SM8850, revisão fixada](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/kernel/sched/walt) · [manifesto local](../references/nx809j-sched-walt-source-review/source-manifest.json)
- [LineageOS SM8850, revisão fixada](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/kernel/sched/walt) · [URLs, hashes e licenças](../references/nx809j-sched-walt-lineage/source-manifest.json)
- [Referência secundária de descompilação NX809J](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/tree/efee6f411184886b0fbdaf63fc9db36b3ed96036/decompiled/boot_modules/sched-walt) · [evidência do binário e hashes](../references/nx809j-sched-walt-lineage/nbia-evidence.json). O binário original coletado é a referência principal. A descompilação foi consultada como apoio.
- [Código reconstruído](../variants/nbia-reconstruction/sched-walt) · [ajustes híbridos](../references/nx809j-sched-walt-lineage/oneplus-hybrid.patch) · [histórico](../references/nx809j-sched-walt-lineage/nbia-update-history.patch) · [inicialização](../references/nx809j-sched-walt-lineage/nbia-fork.patch) · [afinidade](../variants/nbia-reconstruction/sched-walt/nbia_affinity.c) · [controles](../variants/nbia-reconstruction/sched-walt/nbia_controls.c) · [migração](../variants/nbia-reconstruction/sched-walt/nbia_migrate.c) · [restauração](../variants/nbia-reconstruction/sched-walt/nbia_restore.c) · [controles SCP](../variants/nbia-reconstruction/sched-walt/nbia_scp_controls.c) · [tabela de prioridade](../variants/nbia-reconstruction/sched-walt/nbia_priority.c) · [despertar](../variants/nbia-reconstruction/sched-walt/nbia_wakeup.c) · [controle de afinidade](../variants/nbia-reconstruction/sched-walt/nbia_sysfs_extra.c) · [configuração SCP](../variants/nbia-reconstruction/sched-walt/nbia_scp_config.c)
- [Relatório do objeto](../validation/sched-walt-nbia-review.json) · [comparação das variantes](../validation/sched-walt-variant-comparison.json) · [emulação](../validation/sched-walt-nbia-emulation.json) · [reprodutibilidade](../validation/sched-walt-nbia-reproducibility.json)

A compilação requer Clang Android 19 build 12833971, Kbuild ARM64 preparado, `patch`, `modprobe` e pyelftools. A emulação requer também Unicorn. O diretório de saída deve ser novo. / Build with the prepared kernel and the specified compiler. Emulation requires the original module and the resulting object.

~~~sh
python3 tools/build_sched_walt_source_review.py --variant nbia \
  --kernel-source /path/kernel-source --kernel-out /path/prepared-kernel-out \
  --stock /path/sched-walt.ko --output /path/new-output
python3 tools/test_sched_walt_nbia_emulation.py \
  --stock /path/sched-walt.ko \
  --candidate /path/new-output/source/kernel/sched/walt/sched-walt.o \
  --report /path/emulation.json
~~~

As variantes `hybrid` e `lineage` também podem ser compiladas para comparação. A opção `--lineage-source` aceita uma árvore local com os arquivos e hashes do manifesto. / The Lineage variant can use a verified local source tree through `--lineage-source`.

SAFG utilization adjustment is reconstructed and wired into frequency mapping. Emulation compared 4,000 combinations of CPU, policy, percentage and utilization, including 64-bit boundaries. Three candidate-only tests check invalid inputs. Per-CPU counter updates are described below. The candidate ignores invalid CPU indices and null pointers.

Five Nubia and SAFG trace definitions are reconstructed. ELF comparison confirmed field types, offsets and print formats. Demand and SAFG adjustment events are wired into their paths. Other event emissions and kernel delivery remain unverified.

## Contadores SAFG / SAFG counters

A atualização por CPU foi reconstruída e ligada ao hook de tick na inicialização candidata. Em 2.500 comparações ARM64, os estados coincidiram com registradores AMU simulados, incluindo os limites de 8 ms. Uma proteção adicional ignora CPUs sem a indicação de suporte AMU. A disponibilidade efetiva dos contadores, a concorrência e a entrega dos eventos precisam de validação no kernel. Nenhum módulo foi instalado.

Per-CPU updates are reconstructed and connected to the tick hook during candidate initialization. In 2,500 ARM64 comparisons, state matched with simulated AMU registers, including the 8 ms boundary. An additional guard skips CPUs without the AMU support indication. Actual counter availability, concurrency and event delivery still require kernel validation. No module was installed.

## Conversão de frequência / Frequency mapping

A conversão de utilização em frequência foi comparada em 2.500 cenários ARM64 emulados, com zonas, políticas, limites de frequência e ajuste SAFG. A candidata também rejeita índices inválidos na busca por CPU, política nula e divisor zero. Esses casos de proteção têm três verificações exclusivas. Dois builds limpos produziram o mesmo objeto. A validação de frequência real e concorrência no kernel permanece pendente. Nenhum módulo foi instalado.

Frequency mapping passed 2,500 emulated ARM64 comparisons with zones, policies, frequency limits and SAFG adjustment. The candidate also rejects invalid CPU indices when looking up a policy, a null policy and a zero divisor. Three candidate-only checks cover these guards. Two clean builds produced the same object. Actual frequency behavior and kernel concurrency remain unverified. No module was installed.

## Identificação do SoC / SoC identification

A compilação de comparação NBIA agora habilita `CONFIG_QCOM_SOCINFO` no objeto de diagnóstico. A configuração preparada desativava essa opção e eliminava os caminhos específicos de SoC durante a compilação. A opção corresponde à chamada de identificação encontrada no módulo original. Com ela, `walt_config` e `early_walt_config` coincidem em bytes e passaram em 44 e 40 cenários emulados. A comparação cobre os valores globais escritos para os nomes de SoC suportados e de 1 a 4 clusters. A inicialização de frequência foi simulada. O caminho inicial com nome nulo não foi executado porque o original o desreferencia.

The NBIA diagnostic build now enables `CONFIG_QCOM_SOCINFO` for the object. The prepared configuration disabled it and the compiler removed SoC-specific paths. The override matches the identification call in the stock module. Both configuration functions now match in bytes and pass 44 and 40 emulated cases. Tests compare written global values across supported SoC names and one to four clusters. Frequency initialization was stubbed. The early null-name path was skipped because stock dereferences it.

The override does not establish that the provider is linked or available in the target kernel. The resulting object remains a diagnostic artifact.

## Inicialização de frequência inteligente / Smart frequency initialization

A inicialização passou em 110 cenários ARM64 emulados para nomes de SoC conhecidos e desconhecidos, nome nulo, listas vazias e de até quatro clusters, em duas ordens. A comparação inclui configurações globais, associação dos clusters e chamadas de atualização. A atualização de capacidade foi simulada. O corpo compilado de `smart_freq_init` ainda difere em bytes do original.

Initialization passed 110 emulated ARM64 scenarios covering known and unknown SoC names, a null name, empty lists and up to four clusters in two orders. Comparison includes global settings, cluster associations and update calls. Capacity updates were stubbed. The compiled `smart_freq_init` body still differs from stock in bytes.

## Integração do despertar NBIA / NBIA wakeup integration

A revisão encontrou uma chamada ausente no hook de criação de tarefa. O código agora chama `nbia_wakeup_new_task` após a inicialização e a associação ao grupo. Em 16 combinações emuladas, a ordem e os argumentos das chamadas e as alterações da lista coincidiram com o original. A versão anterior falhou em oito dessas combinações. As rotinas NBIA e de inicialização foram simuladas neste teste de integração e têm testes separados. Dois builds produziram o mesmo objeto. Sem instalação.

Review found a missing call in the new-task hook. The candidate now calls `nbia_wakeup_new_task` after initialization and group assignment. In 16 emulated combinations, call order, arguments and list changes matched stock. The previous candidate failed eight combinations. The NBIA and initialization routines were stubbed in this integration test and have separate tests. Two builds produced the same object. No installation.

## Limpeza de tarefas / Task clearing

O hook de duplicação agora limpa 496 bytes, como o original. A candidata anterior limpava 448 bytes e preservava os 48 bytes de estado NBIA. A estrutura e o deslocamento têm verificações de compilação. Seis testes emulados verificam tarefas normais e a tarefa inicial, com três preenchimentos prévios e 16 bytes de limite preservados. Quatro casos divergiam antes da correção. Dois builds idênticos passaram. Sem instalação.

The duplication hook now clears 496 bytes, as in stock. The previous candidate cleared 448 bytes and left the 48-byte NBIA state untouched. Compile-time checks pin the structure size and offset. Six emulated cases cover ordinary and initial tasks, three prior fill values and the 16-byte boundary. Four cases differed before the correction. Two identical builds passed. No installation.

## Seleção de CPU ociosa / Idle CPU selection

A seleção reconstruída agora usa `nr_cpu_ids` quando nenhuma CPU é escolhida. A busca passa pelos clusters inferiores em duas etapas, primeiro pela máscara nohz e depois por todas as CPUs desses clusters. O binário original não contém a busca adicional no cluster de maior capacidade presente na fonte de referência. A candidata foi ajustada para seguir o caminho observado. Em 2.000 casos emulados de topologia, CPU atual, disponibilidade e estado online, os resultados e chamadas coincidiram. A versão anterior divergiu em 476 casos com a semente 809 no teste isolado. A disponibilidade de CPUs foi simulada. Sem instalação.

The candidate now uses `nr_cpu_ids` when no CPU is selected. It searches lower clusters twice, first using the nohz mask and then all CPUs in those clusters. The stock binary lacks the additional highest-capacity cluster search in the reference source. The candidate follows the observed path. Results and calls matched in 2,000 emulated topology, current CPU, availability and online-state cases. The previous version differed in 476 isolated cases with seed 809. CPU availability was simulated. No installation.

## Estado de desajuste e capacidade / Misfit status and capacity

A atualização de desajuste passou em 128 combinações emuladas de estado anterior, tarefa, utilização e CPU. O teste compara as alterações na fila e na tarefa, o indicador de atualização e as chamadas ao escalonador. A decisão de capacidade foi simulada nesse teste.

As duas versões locais de `task_fits_max` foram executadas em 2.880 combinações de afinidade, cluster, utilização, limites de utilização, estado de parada parcial e decisões de migração. Os resultados e as chamadas observadas coincidiram com o original. As decisões de pipeline, migração e limites de utilização foram simuladas. A topologia e as margens foram controladas pelo teste. Isso não valida o módulo completo nem o comportamento no aparelho. Sem instalação.

The misfit update passed 128 emulated combinations of prior state, task presence, utilization and CPU. The test compares runqueue and task changes, the update flag and scheduler calls. The capacity decision was stubbed in that test.

Both local `task_fits_max` implementations ran across 2,880 combinations of affinity, cluster, utilization, utilization clamps, partial halt and migration decisions. Results and observed calls matched stock. Pipeline, migration and utilization-clamp decisions were stubbed. The test controls topology and margins. This does not validate the complete module or behavior on the device. No installation.

## Entrada de tarefas na fila / Task enqueue

O hook `android_rvh_enqueue_task` passou em 3.072 combinações emuladas. Foram comparados o estado da tarefa, os 664 bytes da fila WALT, o contador de despertar, o PID de tarefa grande e a sequência de chamadas. Os casos incluem WALT desabilitado, entrada atrasada, despertar, migração, entrada duplicada e dois clusters. A atualização do relógio da fila, a contabilização e a decisão de capacidade foram simuladas. O teste também verifica a atualização esperada do PID no cluster de maior capacidade. Sem instalação.

The `android_rvh_enqueue_task` hook passed 3,072 emulated combinations. The test compared task state, 664 bytes of the WALT runqueue, the wakeup counter, big-task PID and call sequence. Cases include disabled WALT, delayed enqueue, wakeup, migration, double enqueue and two clusters. Runqueue clock updates, accounting and capacity decisions were stubbed. The test also checks the expected PID update on the highest-capacity cluster. No installation.

## Migração e afinidade de 32 bits / Migration and 32-bit affinity

A comparação do binário original mostrou que a consulta à máscara de CPUs de 32 bits ocorre somente para tarefas compatíveis fora de `execve`. A candidata anterior consultava a máscara antes de verificar a tarefa e ignorava a condição de diagnóstico quando a máscara estava vazia. O [ajuste local](../references/nx809j-sched-walt-lineage/nbia-setcpu.patch) reproduz a ordem observada. A fonte de base está fixada no [manifesto OnePlus](../references/nx809j-sched-walt-source-review/source-manifest.json) e a comparação usa o módulo original de SHA-256 `3303f532b1635e3997406699f65abd4e69e51e0865e1b0884995c0596d4ee81d`. O hash do ajuste consta no relatório do objeto.

A [regressão emulada](../validation/sched-walt-setcpu-regression.json) comparou 1.536 combinações de estado, afinidade, compatibilidade, máscara vazia ou preenchida, migração pendente e diagnóstico. A candidata anterior divergiu em 736 casos e a corrigida em nenhum. As chamadas do kernel e o relógio de ciclos foram simulados. Foram comparados o estado WALT, os argumentos e as mensagens de diagnóstico. O caminho de pânico e a execução real no kernel permanecem sem validação. Sem instalação.

The stock binary queries the 32-bit CPU mask only for compatible tasks outside `execve`. The previous candidate queried the mask first and skipped the diagnostic condition when the mask was empty. The local patch follows the observed order. The OnePlus base is pinned in the source manifest and the stock module hash is recorded above. The object report pins the patch hash.

The emulated regression covered 1,536 combinations of task state, affinity, compatibility, empty or populated masks, pending migration and diagnostics. The previous candidate differed in 736 cases and the corrected candidate in none. Kernel calls and cycle time were stubbed. WALT state, arguments and diagnostic messages were compared. Panic behavior and kernel runtime remain unverified. No installation.

## Demanda prevista NBIA / NBIA predicted demand

A comparação de `update_history` mostrou que o original aplica o resultado NBIA à demanda prevista. A candidata anterior o aplicava à demanda atual. O [ajuste](../references/nx809j-sched-walt-lineage/nbia-predicted-demand.patch) corrige a entrada do cálculo, o campo atualizado e os argumentos do evento de rastreamento. A demanda atual continua sendo calculada a partir do histórico.

A [regressão emulada](../validation/sched-walt-history-regression.json) cobriu 2.000 combinações de política, duração, amostras, estado ocioso, prioridade, fila e aumento NBIA. Houve 552 divergências antes e nenhuma depois. O teste simula o retorno do aumento NBIA e a atualização das estatísticas da fila. O funcionamento completo da fila e a entrega dos eventos no kernel continuam sem validação. Sem instalação. O ajuste deriva do mesmo módulo original e da base OnePlus identificados acima.

The stock `update_history` applies the NBIA result to predicted demand. The previous candidate applied it to current demand. The patch corrects the input, updated field and trace arguments. Current demand remains calculated from history.

The emulated regression covered 2,000 policy, duration, sample, idle-state, priority, queue and NBIA boost combinations. The previous candidate differed in 552 cases and the corrected candidate in none. NBIA boost and runqueue statistics updates were stubbed. Full runqueue behavior and kernel event delivery remain unverified. No installation.

## Contabilização de execução / Runtime accounting

A rotina `walt_update_task_ravg` passou em 4.608 combinações emuladas de evento, relógio, início de janela, interrupção, tarefa ociosa, fila, CPU, contador de ciclos e tarefa corrente. Foram comparados o estado WALT da tarefa, a fila, as duas tabelas de tarefas e a sequência de chamadas. O teste cobre janelas simples e múltiplas com bloqueio da fila simulado. Atualizações de histórico, estatísticas e chamadas externas de contabilização foram substituídas. O contador de ciclos usa um relógio simulado. A entrega real de eventos, a concorrência e o comportamento no aparelho continuam sem validação. Sem instalação.

The `walt_update_task_ravg` routine passed 4,608 emulated combinations of event, clock, window start, IRQ time, idle state, queue state, CPU, cycle counter and current task. The comparison covers task WALT state, the runqueue, both task tables and call sequence. Single and multiple windows were tested with a simulated runqueue lock. History updates, statistics and external accounting calls were stubbed. Cycle time is simulated. Real event delivery, concurrency and device behavior remain unverified. No installation.


## Rotação de tarefas grandes / Big-task rotation

O [ajuste](../references/nx809j-sched-walt-lineage/nbia-rotation.patch) atualiza `plenty_giant_tasks` pela contagem de CPUs possíveis antes de avaliar a rotação e a histerese. Na candidata anterior, o valor permanecia inalterado nessa rotina. A [regressão](../validation/sched-walt-rotation-regression.json) comparou 17.280 etapas com máscaras, contagens, modos de boost e limites de tempo. A versão anterior divergiu em 10.832 etapas e a corrigida em nenhuma. A atualização das frequências foi simulada. Dois builds idênticos. Sem instalação.

The patch updates `plenty_giant_tasks` from the possible CPU count before evaluating rotation and hysteresis. The previous candidate left that value unchanged in this routine. The regression compared 17,280 steps across masks, counts, boost modes and time boundaries. The previous candidate differed in 10,832 steps and the corrected one in none. Frequency updates were stubbed. Two identical builds. No installation.


## Capacidade para classificação de tarefas grandes / Giant-task capacity

O [ajuste](../references/nx809j-sched-walt-lineage/nbia-giant-capacity.patch) usa a capacidade armazenada em `walt_rq.cpu_capacity_orig` para calcular o limite de tarefa grande, conforme a leitura do original em `walt_rq + 0x278`. A candidata anterior consultava a escala de arquitetura. A [regressão](../validation/sched-walt-giant-capacity-regression.json) comparou 27.648 combinações de clusters, capacidades, prioridade, flags, contagem e demanda. Houve 2.304 divergências antes e nenhuma depois. A contabilização cumulativa foi simulada. Dois builds idênticos. Sem instalação.

The patch uses the capacity stored in `walt_rq.cpu_capacity_orig` to calculate the giant-task threshold, following the stock read at `walt_rq + 0x278`. The previous candidate used architecture scale. The regression compared 27,648 combinations of clusters, capacities, priority, flags, count and demand. There were 2,304 differences before and none after. Cumulative accounting was stubbed. Two identical builds. No installation.


## Decisão de núcleos / Core-control need

O [ajuste](../references/nx809j-sched-walt-lineage/nbia-core-need.patch) remove de `eval_need` a condição adicional de espera da rotação. O binário original não lê o timestamp de rotação nessa função. Os chamadores foram ajustados à assinatura observada. A [comparação](../validation/sched-walt-core-need-regression.json) cobriu 12.144 cenários de carga, limites, boost, tempo e CPUs pausadas. A versão anterior divergiu em 57 e a corrigida em nenhum. Relógio e bloqueios simulados. Dois builds idênticos. Sem instalação.

The patch removes the extra rotation-wait condition from `eval_need`. The stock binary does not read the rotation timestamp in this function. Callers use the observed signature. The comparison covered 12,144 cases of load, limits, boost, time and paused CPUs. The previous candidate differed in 57 and the corrected one in none. Clock and locks were stubbed. Two identical builds. No installation.

## Rastreamento SAFG habilitado / Enabled SAFG tracing

A comparação das chamadas com os pontos de rastreamento habilitados revelou que o original passa o divisor calculado no campo `max_freq` de `safg_sau_cnt_calc`. A candidata agora reproduz esse valor e emite o evento quando o divisor é zero, mantendo a utilização em zero. Um cluster nulo continua sendo tratado com segurança, pois o original desreferencia o ponteiro.

A [emulação de rastreamento](../validation/sched-walt-safg-trace.json) compara o estado por CPU, leituras simuladas e argumentos de cálculo. Na função de atualização, o código original de `__traceiter_safg_update_sau_counter` só preserva explicitamente CPU e tempo. Os demais registradores e a pilha não fornecem uma referência confiável para os campos adicionais. A candidata passa os deltas, o intervalo e as utilizações calculados. Essa diferença de rastreamento permanece documentada e não foi validada no aparelho.

The comparison with tracepoints enabled showed that stock passes the computed divisor in the `max_freq` field of `safg_sau_cnt_calc`. The candidate now reproduces that value and emits the event for a zero divisor while keeping utilization at zero. A null cluster remains safely handled because stock dereferences the pointer.

The [trace emulation](../validation/sched-walt-safg-trace.json) compares per-CPU state, simulated reads and calculation arguments. In the update path, the stock implementation of `__traceiter_safg_update_sau_counter` explicitly preserves only CPU and time. Other registers and stack slots are an unreliable reference for the additional fields. The candidate supplies the calculated deltas, interval and utilization values. This trace difference remains documented and has no device validation.

Two independent offline builds produced identical objects. The normalized comparison still has 68 differences. The object remains a partial diagnostic candidate without installation.

## Rastreamento do ajuste SAFG / SAFG adjustment tracing

A [comparação com rastreamento habilitado](../validation/sched-walt-safg-adjust-trace.json) cobriu 4.000 cenários e 2.279 eventos. Os argumentos dos eventos e a utilização gravada coincidiram. Em 1.965 cenários o registrador de retorno diferiu. O caminho de rastreamento original pode deixar zero nesse registrador e o chamador `walt_map_util_freq` ignora o retorno. A emulação substitui a execução dos callbacks e não verifica entrega no kernel.

The [enabled trace comparison](../validation/sched-walt-safg-adjust-trace.json) covered 4,000 scenarios and 2,279 events. Event arguments and the stored utilization matched. The return register differed in 1,965 scenarios. The stock tracing path can leave zero in that register and `walt_map_util_freq` ignores the return. Emulation stubs callbacks and does not verify kernel delivery.

## Espera de quadro / Frame sleep injection

O [ajuste de espera](../references/nx809j-sched-walt-lineage/nbia-inject-sleep.patch) evita o estouro da soma de intervalo e margem e a subtração sem sinal quando o tempo restante do quadro é menor que a margem. A rotina original pode solicitar uma espera por conta desse estouro. A candidata mantém o tempo de espera zerado nesse caso. A [comparação emulada](../validation/sched-walt-inject-sleep.json) cobriu 2.344 cenários de relógio, janela, margem e estado de espera. Em 72 cenários a candidata divergiu intencionalmente do original conforme os modelos aritméticos verificados. Bloqueios, relógio e sono foram simulados.

The [sleep adjustment](../references/nx809j-sched-walt-lineage/nbia-inject-sleep.patch) prevents overflow in the interval-plus-headroom comparison and unsigned subtraction when the remaining frame time is below headroom. Stock can request sleep in this case. The candidate leaves the sleep duration at zero. The [emulated comparison](../validation/sched-walt-inject-sleep.json) covered 2,344 clock, window, headroom and sleep-state scenarios. In 72 scenarios the candidate intentionally differed from stock as verified against the arithmetic models. Locks, clock and sleep were simulated.

## Registro SAFG / SAFG registration

O registro do callback SAFG foi movido para a inicialização WALT, após a inicialização MVP e antes do NBIA, conforme o original. A [emulação](../validation/sched-walt-safg-init.json) verificou o ponto de rastreamento, o callback e a sequência em quatro casos, com sucesso e falha simulados no registro. A falha de inicialização NBIA deixa de remover o callback SAFG. A execução completa no kernel permanece sem validação.

SAFG callback registration now follows MVP initialization and precedes NBIA, as in stock. The emulation checked the tracepoint, callback and sequence in four cases with simulated registration success and failure. NBIA initialization failure no longer unregisters the SAFG callback. Full kernel execution remains unverified.

## Diagnóstico da fila / Runqueue diagnostics

A [comparação de walt_rq_dump](../validation/sched-walt-rq-dump.json) cobriu 128 estados de oito CPUs. Os argumentos das mensagens e a tarefa encaminhada ao diagnóstico coincidiram. O original conserva uma referência à tarefa para o caminho de pânico. A candidata libera a referência quando o diagnóstico retorna, evitando acumulá-la em chamadas repetidas. A execução de impressão e de diagnóstico da tarefa foi simulada.

The comparison covered 128 states across eight CPUs. Message arguments and the task passed to the diagnostic routine matched. Stock retains a task reference for its panic path. The candidate releases the reference when the diagnostic returns, avoiding accumulation on repeated calls. Printing and task diagnostics were stubbed.
