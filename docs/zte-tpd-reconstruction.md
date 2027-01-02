# zte_tpd · NX809J · Android 16 · Linux 6.12.23

## Estado atual / Current status

**Reconstrução parcial.** A comparação atual coincide em 107 de 359 nomes de funções do original. A métrica compara código normalizado e não mede a porcentagem de funcionamento. A candidata atual não foi instalada. Uma coleta anterior somente de leitura confirmou o módulo original no aparelho. [Identidade verificada](../validation/nx809j-tpd-fastrpc-live-identity.json).

**Partial reconstruction.** The current normalized comparison matches 107 of 359 stock function names. This does not measure functional completeness. The current candidate has not been installed. A prior read-only collection confirmed the stock module on the device.

## Diagnóstico de logs / Log diagnostics

A leitura e a escrita sysfs de diagnóstico coincidiram em 96 cenários ARM64. Foram 30 leituras, 66 escritas e 15 notificações simuladas. [Resultados](../validation/zte-tpd-zlog-debug-20270101/debug.json).

A auditoria soma **666.938 verificações em 159 suítes**. O código do módulo permanece igual ao build reproduzível abaixo. A comparação normalizada coincide em 112 de 359 nomes. A candidata permanece parcial, sem instalação.

The modeled sysfs read and write paths matched. The module binary is unchanged and physical operation remains unverified.

## Registro e ciclo de trabalho / Registration and work lifecycle

O identificador de chip no registro agora é formatado como byte sem sinal. A versão anterior divergiu em oito casos de formatação. A comparação de registro encontrou 70 resultados idênticos em 80 casos e dez diferenças na limpeza da alocação. A candidata zera o buffer e o original observado não o faz nesse caminho. Outros 72 casos de inicialização, agendamento e cancelamento coincidiram. [Evidência](../references/nx809j-zte-tpd/zlog-register-evidence.md) · [Resultados](../validation/zte-tpd-zlog-register-20270101/).

A auditoria soma **666.842 verificações em 158 suítes**. Dois builds independentes produziram SHA-256 `7ac00d3fcfb4cfaba4f6d0e1912d856240c46f5af49e8ea2730d241e6aff04a2`. A compilação estrita terminou sem diagnósticos. A comparação normalizada coincide em 112 de 359 nomes. A candidata permanece parcial, sem assinatura ou instalação.

The chip ID now uses unsigned formatting. Seventy of 80 registration cases matched byte for byte. Ten differ because the candidate clears the allocation. The 72 modeled lifecycle cases matched. Physical operation remains unverified.

## Contagem e entrega de eventos / Event accounting and delivery

A correção de `tpd_zlog_check` aceita o índice zero observado no original, consulta o relógio apenas quando há contagem e reproduz o formato do registro. A candidata anterior divergiu em 696 de 912 casos. Os 912 passaram após a correção. A verificação de entrega comparou 4.608 casos, com 2.192 notificações e 2.416 supressões em 18 tipos de evento. [Origem e limites](../references/nx809j-zte-tpd/zlog-check-evidence.md) · [Resultados](../validation/zte-tpd-zlog-check-20270101/).

A bateria soma **666.690 verificações em 156 suítes**. Dois builds independentes produziram SHA-256 `1dce5b742ac268f31ad96da6958ce0f0d89f620606b0fbc7031df1feb00f5e98`. A compilação estrita terminou sem diagnósticos. A comparação normalizada coincide em 112 de 359 nomes. A candidata permanece parcial, sem assinatura ou instalação.

The rate accounting and modeled notification paths matched for the tested inputs. Invalid indices and a missing device retain defensive guards in the candidate. Physical delivery remains unverified.

## Sysfs, jogo e identificação / Sysfs, game and identification

Seis callbacks sysfs coincidiram em 549 casos ARM64. Mais 433 casos compararam o modo de jogo e a identificação, incluindo 72 chamadas simuladas. Os logs foram ignorados. [Origem](../references/nx809j-zte-tpd/sysfs-game-init-evidence.md) · [Resultados](../validation/zte-tpd-sysfs-game-init-20270101/).

A auditoria soma **661.170 verificações em 154 suítes**. O código do módulo permanece igual ao build reproduzível da seção seguinte. A comparação normalizada coincide em 112 de 359 nomes. Sem assinatura ou instalação.

Six sysfs callbacks, game dispatch and identification matched in emulation. Full equivalence and physical operation remain unverified.

## Limites de borda / Edge limits

A leitura de ajuda foi corrigida para preservar o início de `jitter_timer`. A candidata anterior divergiu em 70 de 280 cenários; os 280 passaram após a correção. A escrita passou em 288 cenários com serviços simulados e tabela de palavras conferida nos dois ELF. [Origem](../references/nx809j-zte-tpd/edge-limit-evidence.md) · [Resultados](../validation/zte-tpd-edge-limit-20270101/).

A bateria soma **660.188 verificações em 152 suítes**. Dois builds independentes produziram SHA-256 `4d7a1c7b1165fa38471aa95266ef6b6381836a3427d238f5b83462d084577051`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata continua parcial, sem assinatura e sem instalação.

The edge-limit read and write paths passed in modeled execution. Two builds matched. Physical operation remains unverified.

## Estados do protocolo / Protocol states

A recalibração usa o callback tipado e a entrada em modo normal consulta o bit 0 de habilitação de IRQ. A candidata anterior divergiu em 168 de 1.200 cenários. A correção passou nos 1.200, incluindo notificações de reinicialização com filas simuladas. [Origem](../references/nx809j-zte-tpd/protocol-state-evidence.md) · [Resultados](../validation/zte-tpd-protocol-state-20270101/).

A bateria soma **659.620 verificações em 150 suítes**. Dois builds independentes produziram SHA-256 `b877e4422e81633224759829c666c294f47a28bf989dffbdd7f8910386cd80e3`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata continua parcial, sem assinatura e sem instalação.

All 1,200 modeled protocol-state cases passed. Two builds matched and strict compilation reported no diagnostics. Physical operation remains unverified.

## Leitura BBAT / BBAT read

O callback agora recebe o dispositivo com o tipo declarado. A candidata anterior divergiu em 96 de 432 cenários. A correção passou nos 432 com serviços simulados. [Origem](../references/nx809j-zte-tpd/bbat-callback-evidence.md) · [Resultados](../validation/zte-tpd-bbat-20270101/).

A bateria soma **658.420 verificações em 149 suítes**. Dois builds independentes produziram SHA-256 `4d0ffe3e04301aae1298eb56c5c0922a24fd12e3545eb747cbad3322626757e5`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata continua parcial, sem assinatura e sem instalação.

All 432 modeled BBAT cases passed. Two builds matched and strict compilation reported no diagnostics. Physical operation remains unverified.

## Ciclo de autoteste / Self-test lifecycle

A comparação de leitura e escrita passou em 1.728 cenários com alocação, callbacks, cópia e liberação simulados. O retorno de leitura segue o comprimento do callback no original, inclusive em cópias parciais. [Evidência](../references/nx809j-zte-tpd/self-test-io-evidence.md) · [Resultado](../validation/zte-tpd-self-test-io-20270101/self-test-io.json).

A bateria soma **657.988 verificações em 148 suítes**. O código da candidata não mudou nesta verificação. O autoteste físico permanece pendente.

The modeled read and write lifecycle matched in 1,728 cases. The candidate code was unchanged. Physical self-test remains unverified.

## Informações e escrita de headset / Module information and headset write

A escrita de headset e a leitura de informações agora usam os tipos declarados dos callbacks. A comparação também encontrou uma diferença no limite de formatação. O original interrompe esse caminho com `brk #0x5512`; a candidata anterior apenas emitia um aviso. Os testes corrigidos passaram em 72 cenários de headset e 2.304 de informações, incluindo 99 interrupções simuladas. [Origem](../references/nx809j-zte-tpd/info-headset-evidence.md) · [Resultados](../validation/zte-tpd-info-headset-20270101/).

A bateria soma **656.260 verificações em 147 suítes**. Dois builds independentes produziram SHA-256 `b3be16a93cfaf37a651fb2780f3d108c4af883faf9937309e8b0abf8c115964a`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata continua parcial, sem assinatura e sem instalação.

The corrected headset and module-information paths passed 72 and 2,304 modeled cases respectively. Two builds matched and strict compilation reported no diagnostics. Full equivalence and physical operation remain unverified.

## Leitura de caneta, headset e suspensão / Pen, headset and suspend reads

Os três leitores agora usam o tipo declarado dos callbacks. A candidata anterior divergiu em 270 de 1.215 cenários. A versão corrigida passou nos 1.215 com serviços simulados. [Origem](../references/nx809j-zte-tpd/state-reader-cfi-evidence.md) · [Resultados](../validation/zte-tpd-state-reads-20270101/).

A bateria soma **653.884 verificações em 145 suítes**. Dois builds independentes produziram SHA-256 `c25cf5c0a724e5fb1e33521762b8073436ca51928f6909ab65392316bb3f6ef3`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata continua parcial, sem assinatura e sem instalação.

All 1,215 modeled reader cases passed. Two independent builds matched and strict compilation reported no diagnostics. The candidate remains partial, unsigned and uninstalled.

## Leitura de capa, luva e dobra / Cover, glove and fold reads

Os três leitores agora usam o tipo declarado dos callbacks. A versão anterior divergiu em 144 de 648 cenários. A candidata corrigida passou nos 648, com tipos inválidos, leituras parciais e posições de arquivo simuladas. [Origem](../references/nx809j-zte-tpd/cover-reader-cfi-evidence.md) · [Resultados](../validation/zte-tpd-cover-reads-20270101/).

A bateria soma **652.669 verificações em 144 suítes**. Dois builds independentes produziram SHA-256 `00544a69fcdfe934d9a91ed91fd533c853bb676775f7e068c0d282d7a58fcd16`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. [Consulta somente de leitura](../validation/zte-tpd-live-identity-20270101.json) confirmou o original carregado. A candidata continua parcial, sem assinatura e sem instalação.

All 648 modeled reader cases passed. Two independent builds matched and strict compilation reported no diagnostics. Read-only inspection confirmed the stock module is loaded. The candidate remains partial, unsigned and uninstalled.

## Escrita de capa, luva e dobra / Cover, glove and fold writes

Os três escritores agora usam o tipo declarado do callback e normalizam valores não nulos para 1. A versão anterior divergiu em 24 de 84 cenários. A candidata corrigida passou nos 84, incluindo ausência de callback e verificação simulada do tipo. [Evidência](../references/nx809j-zte-tpd/cover-writer-cfi-evidence.md) · [Resultados](../validation/zte-tpd-cover-writes-20270101/).

A bateria soma **652.021 verificações em 143 suítes**. Dois builds independentes produziram SHA-256 `ce5594c32bf0564fceda09319c42b1e4f97db518b56d0566c264240b4c30a26b`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata permanece parcial, sem assinatura e sem instalação.

The three writers now use the declared callback type and normalize nonzero values to one. All 84 modeled scenarios passed. Two independent builds matched and strict compilation reported no diagnostics. Full equivalence and physical operation remain unverified.

## Estado compartilhado de gestos / Shared gesture state

A candidata agora usa os campos da estrutura `ufp_tp_ops` para conclusão, indicadores e retomada. O original também normaliza a escrita de bloqueio de dedo para 0 ou 1. A versão anterior divergiu em 56 de 168 cenários de escrita, 16 de 40 de retomada e 3 de 12 de liberação de entrada. A versão corrigida passou nos três testes com serviços simulados.

A bateria soma **651.937 verificações em 142 suítes**. Dois builds independentes coincidiram no SHA-256 `472d2d578f26c44d80a368e78f1f92ca24b4cb95479ea07d5f047528299fa966`. A compilação estrita terminou sem diagnósticos. A comparação normalizada continua em 112 de 359 nomes. A candidata permanece parcial, sem assinatura e sem instalação.

[Origem e relocações](../references/nx809j-zte-tpd/shared-gesture-state-evidence.md) · [Escrita](../validation/zte-tpd-shared-gesture-20270101/finger-lock.json) · [Retomada](../validation/zte-tpd-shared-gesture-20270101/shared-gesture.json) · [Liberação](../validation/zte-tpd-shared-gesture-20270101/free-input-flags.json) · [Falha anterior](../validation/zte-tpd-shared-gesture-20270101/finger-lock-before.json)

The candidate now uses the shared `ufp_tp_ops` structure for completion, flags and resume. Stock also normalizes nonzero finger-lock writes to one. The previous candidate differed in 56 of 168 write, 16 of 40 resume and 3 of 12 input-release scenarios. The corrected candidate passed all three modeled tests.

The suite contains **651,937 checks across 142 suites**. Two independent builds matched and strict compilation reported no diagnostics. Normalized comparison remains at 112 of 359 names. The candidate remains partial, unsigned and uninstalled.

## Notificações UFP e trabalho adiado / UFP notifications and delayed work

A [comparação de eventos](../validation/zte-tpd-shared-gesture-20270101/ufp-events.json) passou em 256 cenários. Foram exercitados os eventos encadeados, a seleção de estado da tela, a conclusão, o agendamento de toque único e duplo e a execução simulada do trabalho adiado. O teste executa as rotinas internas e simula notificações, relógio e filas do kernel. A entrada física continua pendente.

The event comparison passed 256 scenarios. It covers chained events, display state selection, completion, single and double tap scheduling, and modeled delayed work execution. Internal routines run with kernel notifications and queues modeled. Physical input remains untested.

## Escrita da partição de jogo / Game partition write

A chamada do callback agora usa o tipo declarado em `zte_tpd_zlog.h`, incluindo o retorno inteiro. Os [12 cenários](../validation/zte-tpd-game-partition-write.json) passaram com cópia e formatação simuladas. O teste inclui limites de tamanho e texto com zero interno.

A bateria soma **651.461 verificações em 138 suítes**. Dois builds independentes produziram SHA-256 `5f3f6c524de7d33f580d92dfb422b3246b44f4b494c2fe387dd0fd5068553058`. A compilação estrita terminou sem diagnósticos. A comparação normalizada permanece em 112 de 359 nomes. A candidata segue parcial, sem assinatura e sem instalação.

The callback now uses the declared type, including its integer return. Twelve scenarios passed with modeled copies and formatting. The suite contains **651,461 checks across 138 suites**. Two independent builds matched and strict compilation reported no diagnostics. Normalized comparison remains at 112 of 359 names. The candidate remains partial, unsigned and uninstalled.

## Escritores de gestos / Gesture writers

Seis escritores sysfs agora usam os tipos declarados dos callbacks. A candidata anterior falhou na verificação de tipo em simulação. Para modo de palma, gesto de despertar e captura de quadros, entradas não nulas agora são convertidas em 1, como no original. Os [216 cenários](../validation/zte-tpd-gesture-writes.json) passaram. [Evidência e origem](../references/nx809j-zte-tpd/gesture-writer-cfi-evidence.md).

A bateria soma **651.449 verificações em 137 suítes**. Dois builds independentes produziram SHA-256 `5e62f120fa8df25686509a2d450c2ba325f3372d2a3a3d8e480ef2bc347dda42`. A compilação estrita terminou sem diagnósticos. A comparação normalizada continua em 112 de 359 nomes. A candidata permanece parcial, sem assinatura e sem instalação.

Six sysfs writers now use the declared callback types. The previous candidate failed the simulated type check. Palm mode, wake gesture and frame capture now convert nonzero inputs to 1, as stock does. All 216 scenarios passed. The suite contains **651,449 checks across 137 suites**. Two independent builds matched and strict compilation reported no diagnostics. Normalized comparison remains at 112 of 359 names. The candidate remains partial, unsigned and uninstalled.

## Correção de tipos dos leitores / Reader callback type correction

Quinze leitores usavam um tipo de retorno incorreto na chamada indireta. O tipo agora vem das declarações dos callbacks. A [evidência](../references/nx809j-zte-tpd/level-reader-cfi-evidence.md) registra a diferença observada. Os [2.160 cenários ARM64](../validation/zte-tpd-level-reads.json) passaram após a correção. A auditoria soma 651.233 verificações em 136 suítes. Dois builds independentes produziram o mesmo SHA-256 `1fe06f4f5a97032dadc7f7b29327165d8f28d98bf55a0759f9bb5b102d1f0d3c`. A compilação estrita terminou sem diagnósticos. A equivalência integral e o funcionamento físico permanecem pendentes. Sem instalação.

Fifteen readers used an incorrect indirect-call return type. They now use the declared callback types. The 2,160 ARM64 scenarios passed after correction. The current audit totals 651,233 checks across 136 suites. Two independent builds matched and strict compilation reported no diagnostics. Full equivalence and physical operation remain unverified. No installation.

## Agendamento e falhas / Scheduling and failures

A candidata passou a tentar a fila de trabalho mesmo quando `ufp_mac_init` falha. A ordem do primeiro trabalho atrasado, da inicialização de zlog, do segundo trabalho e da conclusão segue a sequência observada no original. O [teste ARM64](../validation/zte-tpd-probe-tail.json) cobriu quatro combinações de falha. Duas coincidem no estado comparado. Nas outras duas, a candidata executa a limpeza e zera os dados do dispositivo após falha da fila. O original retorna erro sem essas operações. A diferença de segurança permanece explícita. [Regressão anterior](../validation/zte-tpd-probe-tail-regression.json).

The candidate now attempts workqueue initialization even when `ufp_mac_init` fails. The first delayed work, zlog initialization, second delayed work and completion setup follow the observed stock order. The ARM64 test covered four failure combinations. Two match the compared state. In the other two, the candidate runs cleanup and clears driver data after workqueue failure. Stock returns an error without those operations. This safety difference remains explicit. [Previous regression](../validation/zte-tpd-probe-tail-regression.json).

## Configuração e recursos / Configuration and resources

A [configuração da árvore de dispositivos](../validation/zte-tpd-probe-dt.json) coincidiu em 264 cenários, com 3.810 consultas e 792 inicializações de mutex. A [comparação dos recursos](../validation/zte-tpd-probe-resources.json) verificou 120 cenários antes da limpeza inicial de toque, incluindo 3.168 tentativas de criação de entradas proc.

Em 100 cenários o estado comparado coincidiu. Nos outros 20, a candidata limpa `fw_kobj` após falha de criação do arquivo sysfs e `kobject_put`. O original conserva o ponteiro, que a rotina de encerramento consulta. A limpeza evita uma possível utilização após liberação. Essa diferença é intencional e impede declarar equivalência exata. O restante da inicialização e o hardware seguem sem validação física.

Device-tree configuration matched in 264 scenarios, with 3,810 queries and 792 mutex initializations. Resource comparison covered 120 scenarios before the initial touch reset, including 3,168 proc creation attempts.

The compared state matched in 100 scenarios. In the other 20, the candidate clears `fw_kobj` after failed sysfs file creation and `kobject_put`. Stock retains the pointer, which teardown later reads. Clearing it avoids a possible use after release. This intentional difference prevents an exact equivalence claim. Remaining initialization and hardware are unverified.

A auditoria soma **643.721 verificações em 130 suítes**. / The audit totals **643,721 checks across 130 suites**.

## Entrada de plataforma / Platform entry

A candidata agora registra a entrada e continua após o retorno de `zte_touch_pdev_register`, conforme o original. A comparação passou em 10 cenários simulados até a primeira consulta da árvore de dispositivos. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. A bateria soma **643.333 verificações em 127 suítes**. A equivalência integral permanece pendente. [Evidência](../references/nx809j-zte-tpd/platform-probe-evidence.md) · [Teste](../validation/zte-tpd-platform-probe.json).

The candidate now logs entry and continues after `zte_touch_pdev_register` returns, as stock does. Ten simulated scenarios passed through the first device-tree query. Two builds matched and strict compilation reported no diagnostics. The suite totals **643,333 checks across 127 suites**. Full equivalence remains pending. [Evidence](../references/nx809j-zte-tpd/platform-probe-evidence.md) · [Test](../validation/zte-tpd-platform-probe.json).

## Leitura de flash em blocos / Chunked flash reads

A [comparação de leitura](../validation/zte-tpd-flash-chunks.json) passou em 17.496 cenários simulados. A cobertura inclui 640 leituras com vários blocos, 2.544 cópias bem-sucedidas e 14.952 retornos de erro. Foram comparados comandos, temporizações, resultados e bytes copiados. A candidata permaneceu inalterada.

The [read comparison](../validation/zte-tpd-flash-chunks.json) passed 17,496 simulated scenarios. Coverage includes 640 multi-chunk reads, 2,544 successful copies and 14,952 error returns. Commands, timing arguments, results and copied bytes were compared. The candidate remained unchanged.


## Contatos ativos / Active contacts

A [comparação de contatos ativos](../validation/zte-tpd-active-objects.json) passou em 11.760 cenários. Em 2.352 quadros preenchidos, foram conferidos 8.064 contatos com índice, estado e coordenadas esperados. Outros 9.408 cenários compararam comprimentos exatos e pacotes truncados com o original. A saída em dados incompletos foi comparada sem presumir um resultado físico. Os testes usam relatórios sintéticos.

The [active-contact comparison](../validation/zte-tpd-active-objects.json) passed 11,760 scenarios. In 2,352 padded reports, 8,064 contacts were checked for expected index, state and coordinates. Another 9,408 scenarios compared exact-length and truncated packets with stock. Incomplete-packet output was compared without assuming physical behavior. The reports are synthetic.


## Callbacks e CFI / Callbacks and CFI

A compilação anterior adicionava uma segunda verificação KCFI em chamadas indiretas com tipos aproximados. Em caminhos de toque, suspensão, GPIO, sysfs e flash, callbacks válidos podiam falhar. A correção preserva os prefixos de tipo e as instruções BRK do original. O parser passou de [280/560](../validation/zte-tpd-touch-callbacks-before.json) para [560/560](../validation/zte-tpd-touch-callbacks.json). Os demais callbacks passaram de [258/408](../validation/zte-tpd-cfi-callbacks-before.json) para [408/408](../validation/zte-tpd-cfi-callbacks.json). Há 87 chamadas válidas e 87 falhas CFI simuladas nesse segundo teste. [Fontes e método](../references/nx809j-zte-tpd/cfi-evidence.md).

A bateria soma **643.323 verificações em 126 suítes**. Dois builds independentes produziram o mesmo SHA-256. A [compilação estrita](../validation/zte-tpd-strict.json) terminou sem diagnósticos. A [auditoria](../validation/zte-tpd-offline-audit.json) permanece em revisão. A comparação normalizada coincide em 112 de 359 nomes do original. A candidata continua parcial, sem assinatura e sem instalação. A [consulta ADB anterior](../validation/zte-tpd-adb-cfi-check.json) não encontrou aparelho. A consulta posterior consta no estado atual acima.

The previous build added a second KCFI check to indirect calls with approximate types. Valid callbacks could fail in touch, suspend, GPIO, sysfs and flash paths. The correction preserves the stock type prefixes and BRK instructions. The parser improved from 280/560 to 560/560 scenarios. Other callbacks improved from 258/408 to 408/408, including 87 simulated valid calls and 87 CFI failures. The suite contains **643,323 checks across 126 suites**. Two independent builds matched and strict compilation reported no diagnostics. The audit remains under review, with 112 of 359 stock names matching in normalized comparison. The candidate is partial, unsigned and uninstalled. The earlier ADB check found no device. The current status above records the later successful inspection.


## Eventos e decodificação de toque / Touch events and decoding

A notificação de quadros agora preserva o modo de espera do original. A versão anterior passou em 2.560 de 5.120 comparações e acordava tarefas adicionais quando a captura de quadros estava habilitada. A [versão corrigida](../validation/zte-tpd-touch-events.json) passou nos 5.120 cenários simulados. A [decodificação](../validation/zte-tpd-touch-parser.json) passou em 53.064 cenários de campos e laços limitados. Os [576 testes de limites](../validation/zte-tpd-touch-edges.json) cobrem a captura de quadros e saídas antecipadas. Callbacks personalizados e a entrada física ainda exigem validação. [Evidência da correção](../references/nx809j-zte-tpd/touch-wake-evidence.md).

A bateria soma **613.099 verificações em 122 suítes**. Dois builds coincidiram e a compilação estrita terminou sem diagnósticos. A comparação normalizada ainda coincide em 112 de 359 nomes do original. A candidata segue parcial, sem assinatura e sem instalação. A última consulta ADB não encontrou o aparelho.

Frame notification now preserves the stock wake mode. The previous version passed 2,560 of 5,120 comparisons and woke additional tasks when frame capture was enabled. The corrected version passed all 5,120 simulated scenarios. Decoding passed 53,064 field and bounded-loop scenarios. 576 boundary tests cover frame capture and early exits. Custom callbacks and physical input still need validation.

The suite contains **613,099 checks across 122 suites**. Two builds matched and strict compilation finished without diagnostics. Normalized comparison still matches 112 of 359 stock names. The candidate remains partial, unsigned and uninstalled. The latest ADB check found no device.

## Buffers de aplicação e fila / Application buffers and queue

O ioctl de informações do aplicativo agora mantém o ponteiro de memória gerenciada tipado e trata a quantidade não copiada como tamanho. [8.192 cenários](../validation/zte-tpd-ioctl-app-buffer.json) cobrem alocação, liberação e cópias simuladas. A fila usa um vetor de 256 bytes inicializado explicitamente. [2.304 cenários](../validation/zte-tpd-ioctl-queue.json) cobrem callbacks, limites e falhas. A versão anterior também passou sob esta configuração de compilação, que inicializa a pilha. Os argumentos de log não inicializados foram substituídos por valores definidos.

A bateria soma **554.339 verificações em 119 suítes**. A [compilação estrita](../validation/zte-tpd-strict.json) terminou sem diagnósticos e [dois builds](../validation/zte-tpd-reproducibility.json) coincidiram. A comparação normalizada coincide em 112 de 359 nomes do original. A candidata continua parcial, sem assinatura e sem instalação. A última consulta ADB não encontrou o aparelho.

The application-info ioctl now keeps a typed managed-memory pointer and treats the uncopied count as a size. 8,192 scenarios cover allocation, release and simulated copies. The queue uses an explicitly initialized 256-byte array. 2,304 scenarios cover callbacks, bounds and failures. The previous version also passed under this build configuration, which initializes the stack. Uninitialized log arguments were replaced with defined values.

The suite contains **554,339 checks across 119 suites**. Strict compilation completed without diagnostics and two builds matched. Normalized comparison matches 112 of 359 stock names. The candidate remains partial, unsigned and uninstalled. The latest ADB check found no device.

## Envio de mensagens / Message sending

O ioctl de envio usa um `struct tcm_buffer` real, com mutex inicializado e código de resposta separado. A versão anterior tratava variáveis independentes como um buffer contíguo. As [216 comparações](../validation/zte-tpd-ioctl-send.json) cobrem respostas, limites e falhas com comandos e cópias de usuário simulados.

A bateria soma **543.843 verificações em 117 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. Restam [31 diagnósticos em um arquivo](../validation/zte-tpd-strict.json). A candidata permanece parcial, sem assinatura e sem instalação. A última consulta ADB não encontrou o aparelho.

The send ioctl now uses a real `struct tcm_buffer`, an initialized mutex and a separate response code. The previous version treated independent variables as a contiguous buffer. The 216 comparisons cover responses, limits and failures with simulated commands and user copies.

The suite contains **543,843 checks across 117 suites**. Two independent builds matched. 31 diagnostics remain in one file. The candidate remains partial, unsigned and uninstalled. The latest ADB check found no device.

## Esperas e limpeza da fila / Waits and FIFO clearing

Os comandos de quadro usam o objeto de espera tipado e a rotina compartilhada de limpeza. [80 comparações](../validation/zte-tpd-ioctl-wait.json) cobrem espera, tempo esgotado, sinais e notificação com lista vazia. [35 comparações](../validation/zte-tpd-cdev-clear.json) conferem listas válidas, contadores e liberações.

A bateria soma **543.627 verificações em 116 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. Restam [33 diagnósticos em um arquivo](../validation/zte-tpd-strict.json). A candidata permanece parcial, sem assinatura e sem instalação. A última consulta ADB não encontrou o aparelho.

Frame commands use the typed wait object and shared queue-clearing routine. 80 comparisons cover waits, timeouts, signals and notifications with an empty list. 35 comparisons check valid lists, counts and releases.

The suite contains **543,627 checks across 116 suites**. Two independent builds matched. 33 diagnostics remain in one file. The candidate remains partial, unsigned and uninstalled. The latest ADB check found no device.

## Fila de relatórios / Report FIFO

A rotina tipada monta os pacotes, mantém a fila, registra o horário e controla a interrupção. As [6.490 comparações](../validation/zte-tpd-process-reports.json) cobrem pacotes, limites, chamadas de interrupção e falhas de alocação simuladas. Quando a alocação dos dados falha, a candidata libera o nó anterior. O original deixa esse nó alocado. A [suíte anterior da fila](../validation/zte-tpd-reports.json) registra 672 ocorrências dessa diferença de limpeza.

A bateria soma **543.512 verificações em 114 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. Restam [40 diagnósticos em um arquivo](../validation/zte-tpd-strict.json), no despachante de comandos. A comparação normalizada ainda iguala 112 de 359 nomes. A candidata segue parcial, sem assinatura e sem instalação. A [última coleta bem-sucedida](../validation/zte-tpd-device-readonly.json) identificou o original ativo. A [consulta ADB posterior](../validation/zte-tpd-adb-unavailable.json) não encontrou o aparelho.

The typed routine builds packets, maintains the queue, records timestamps and controls interrupts. The 6,490 comparisons cover packet contents, limits, interrupt calls and simulated allocation failures. On data allocation failure the candidate frees the preceding node. Stock leaves that node allocated. The earlier FIFO suite records 672 instances of this cleanup difference.

The suite contains **543,512 checks across 114 suites**. Two independent builds matched. 40 diagnostics remain in one file, the ioctl dispatcher. Normalized comparison still matches 112 of 359 names. The candidate remains partial, unsigned and uninstalled. The last successful collection identified stock as active. A later ADB check found no device.

## Diagnóstico e bloqueios / Diagnostics and mutex storage

A leitura de [amostras de diagnóstico](../validation/zte-tpd-delta-show.json) passou em 320 comparações ARM64 e oito guardas de entrada. Os três bloqueios do dispositivo de caracteres agora têm armazenamento `struct mutex` próprio. [24 verificações ELF](../validation/zte-tpd-cdev-mutex-layout.json) conferem tamanhos e sobreposição. A leitura e a escrita brutas passaram novamente com os símbolos de estado independentes. Os descritores de partição de firmware agora usam um tipo comum.

A bateria soma **537.022 verificações em 113 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. Restam [59 diagnósticos em 2 arquivos](../validation/zte-tpd-strict.json). A [última consulta ADB](../validation/zte-tpd-adb-unavailable.json) não encontrou o aparelho. A [coleta anterior](../validation/zte-tpd-device-readonly.json) identificou o original ativo. A candidata segue parcial, sem assinatura e sem instalação.

Diagnostic sample reads passed 320 ARM64 comparisons and eight input guards. The three character-device locks now have their own `struct mutex` storage. 24 ELF checks verify sizes and non-overlap. Raw reads and writes passed again with independent state symbols. Firmware partition descriptors now share a common type.

The suite contains **537,022 checks across 113 suites**. Two independent builds matched. 59 diagnostics remain in two files. The latest ADB check found no device. The earlier read-only collection identified stock as active. The candidate remains partial, unsigned and uninstalled.

## Configuração de toque / Touch configuration

A preservação da configuração passou em [6.180 comparações ARM64](../validation/zte-tpd-preserve-config.json), com serviços simulados, e sete verificações de segurança. O leitor recupera os contadores de bits e o início dos objetos. Na falha de alocação, a candidata libera ambos os bloqueios. O original deixa o bloqueio do destino ativo nesse caminho. Entradas truncadas e buffers inconsistentes são rejeitados.

Touch configuration preservation passed 6,180 ARM64 comparisons with mocked services and seven safety checks. The reader recovers bit counts and the object start offset. On allocation failure the candidate releases both locks. Stock leaves the destination locked on that path. Truncated inputs and inconsistent buffers are rejected.

A bateria soma **536.678 verificações em 111 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam [72 diagnósticos em 4 arquivos](../validation/zte-tpd-strict.json). A coleta somente de leitura confirmou o original ativo. A candidata permanece parcial, sem assinatura e sem instalação.

The suite contains **536,678 checks across 111 suites**. Two independent builds matched. Normalized comparison matches 112 of 359 names. 72 diagnostics remain in four files. Read-only collection confirmed stock remains active. The candidate is partial, unsigned and uninstalled.

## Firmware e decisão de atualização / Firmware and update selection

A leitura de partições e a decisão de atualização passaram em [2.971](../validation/zte-tpd-fw-image-parser.json) e [4.864](../validation/zte-tpd-fw-update-decision.json) comparações ARM64 simuladas. Foram testadas nove guardas para entradas inválidas. O leitor agora preserva o ponteiro da imagem e usa os identificadores observados no original. Cabeçalhos truncados e configurações alternativas curtas são rejeitados antes de uma leitura fora dos limites. A atualização física não foi executada.

Firmware partition parsing and update selection passed 2,971 and 4,864 simulated ARM64 comparisons. Nine invalid-input guards were checked. The parser preserves the image pointer and uses the identifiers observed in stock. Truncated headers and short alternate configurations are rejected before an out-of-bounds read. No physical update was performed.

Two independent builds matched. Normalized comparison matches 112 of 359 names. The strict build still reports 77 diagnostics in 5 files. The candidate remains partial, unsigned and uninstalled. The [read-only collection](../validation/zte-tpd-device-readonly.json) confirmed stock remains active.

## Testes TRX, imagem e ruído / TRX, image and noise tests

As rotinas de teste e a travessia dos quadros usam tipos explícitos. O callback de limites conserva a assinatura KCFI `0xa33285f2`. As comparações de [TRX](../validation/zte-tpd-trx-selftest.json), [limites de quadro](../validation/zte-tpd-frame-bounds.json) e [imagem e ruído](../validation/zte-tpd-frame-selftests.json) cobrem resultados, argumentos, buffers e falhas simuladas. O TRX também passou em duas entradas inválidas protegidas. O sensor físico segue sem teste nesta candidata.

A bateria soma **522.663 verificações em 108 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam [77 diagnósticos em 5 arquivos](../validation/zte-tpd-strict.json). A [coleta somente de leitura](../validation/zte-tpd-device-readonly.json) confirmou o original ativo. A candidata permanece parcial, sem assinatura e sem instalação.

The test wrappers and frame traversal now use explicit types. The bounds callback retains KCFI signature `0xa33285f2`. The [TRX](../validation/zte-tpd-trx-selftest.json), [frame bounds](../validation/zte-tpd-frame-bounds.json) and [image and noise](../validation/zte-tpd-frame-selftests.json) comparisons cover results, arguments, buffers and simulated failures. TRX also passed two invalid-input guards. Physical sensor testing remains pending for this candidate.

The suite contains **522,663 checks across 108 suites**. [Two independent builds](../validation/zte-tpd-reproducibility.json) matched. Normalized comparison matches 112 of 359 names. [77 diagnostics remain in 5 files](../validation/zte-tpd-strict.json). The [read-only collection](../validation/zte-tpd-device-readonly.json) confirmed stock remains active. The candidate is partial, unsigned and uninstalled.


## Testes de firmware e autoteste / Firmware staging and self-test

O comando de autoteste e a preparação de firmware agora usam rotinas tipadas. As [320 comparações do comando](../validation/zte-tpd-test-cmd.json) cobrem sequência, falhas e reset. As [320 comparações de preparação](../validation/zte-tpd-fwupgrade-store.json) incluem falhas de alocação e retorno do callback. Em 24 casos, a candidata limpa o ponteiro após liberar a alocação, evitando a referência pendente observada no original. O wrapper de atualização ainda contém três diagnósticos de variáveis não inicializadas e exige revisão.

A bateria soma **513.511 verificações em 105 suítes**. [Dois builds independentes](../validation/zte-tpd-reproducibility.json) coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam [85 diagnósticos em 8 arquivos](../validation/zte-tpd-strict.json). A [coleta somente de leitura](../validation/zte-tpd-device-readonly.json) confirma a identidade original. A candidata continua parcial, sem assinatura e sem instalação.

The self-test command and firmware staging now use typed routines. The [320 command comparisons](../validation/zte-tpd-test-cmd.json) cover sequencing, failures and reset. The [320 staging comparisons](../validation/zte-tpd-fwupgrade-store.json) include allocation failures and callback returns. In 24 cases the candidate clears the pointer after freeing the allocation to avoid the dangling reference observed in stock. The update wrapper still has three uninitialized-variable diagnostics requiring review.

The suite contains **513,511 checks across 105 suites**. [Two independent builds](../validation/zte-tpd-reproducibility.json) matched. Normalized comparison matches 112 of 359 names. [85 diagnostics remain in 8 files](../validation/zte-tpd-strict.json). The [read-only collection](../validation/zte-tpd-device-readonly.json) confirms the stock identity. The candidate remains partial, unsigned and uninstalled.


## Registro e eventos do dispositivo / Device registration and events

O registro, a leitura e a escrita do dispositivo de caracteres usam rotinas tipadas. A [criação](../validation/zte-tpd-cdev-create.json) passou em 36 cenários, a [leitura e escrita](../validation/zte-tpd-cdev-read-write.json) em 96 e a [seleção de eventos](../validation/zte-tpd-uevent.json) em 256. O original retorna `-ENOENT` quando `device_create` falha. A candidata preserva esse comportamento. Há guardas adicionais para ponteiros ausentes.

A bateria soma **512.871 verificações em 103 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 85 diagnósticos rigorosos em 10 arquivos. A [consulta somente de leitura](../validation/zte-tpd-device-readonly.json) confirmou o Build ID original no aparelho. A candidata segue parcial, sem assinatura e sem instalação.

Character-device registration, reading and writing now use typed routines. [Creation](../validation/zte-tpd-cdev-create.json) passed 36 scenarios, [read and write](../validation/zte-tpd-cdev-read-write.json) passed 96 and [event selection](../validation/zte-tpd-uevent.json) passed 256. Stock returns `-ENOENT` when `device_create` fails. The candidate preserves that behavior and adds guards for missing pointers.

The suite contains **512,871 checks across 103 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 85 strict diagnostics remain in 10 files. The [read-only check](../validation/zte-tpd-device-readonly.json) confirmed the original Build ID on the phone. The candidate remains partial, unsigned and uninstalled.


## Dispositivo de caracteres / Character device

A abertura, o fechamento e a remoção usam estruturas com offsets verificados e uma rotina comum para limpar a fila. As comparações simuladas de [abertura](../validation/zte-tpd-cdev-open.json), [fechamento](../validation/zte-tpd-cdev-release.json) e [remoção](../validation/zte-tpd-cdev-remove.json) passaram em 1.440, 1.440 e 640 casos. A candidata também trata ponteiros ausentes na abertura e no fechamento. A concorrência real e a remoção física seguem sem teste.

A bateria soma **512.483 verificações em 100 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 89 diagnósticos rigorosos em 12 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

Open, release and removal now use structures with verified offsets and a shared report-queue cleanup routine. Simulated [open](../validation/zte-tpd-cdev-open.json), [release](../validation/zte-tpd-cdev-release.json) and [removal](../validation/zte-tpd-cdev-remove.json) comparisons passed 1,440, 1,440 and 640 cases. The candidate also handles missing pointers during open and release. Real concurrency and physical removal remain untested.

The suite contains **512,483 checks across 100 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 89 strict diagnostics remain in 12 files. The candidate remains partial, unsigned and uninstalled.


## Leitura e despacho TCM v1 / TCM v1 reading and dispatch

A leitura de continuações, o cabeçalho e o despacho de relatórios e respostas agora usam rotinas tipadas. As [3.190 comparações simuladas](../validation/zte-tpd-v1-read-message.json) registram 3.139 resultados idênticos. Em 12 casos, a candidata evita uma leitura de marcador além da capacidade declarada. Em 39, libera o bloqueio que o original mantém quando o marcador não cabe. A simulação também cobre estados de comando, callbacks e falhas de alocação. A emulação não valida o transporte físico nem a concorrência real.

A bateria soma **508.963 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 96 diagnósticos rigorosos em 15 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

Continuation reads, header handling and report and response dispatch now use typed routines. The [3,190 simulated comparisons](../validation/zte-tpd-v1-read-message.json) include 3,139 identical results. In 12 cases the candidate avoids a marker read beyond the declared capacity. In 39 it releases a lock that stock retains when the marker does not fit. The simulation also covers command states, callbacks and allocation failures. Physical transport and real concurrency remain untested.

The suite contains **508,963 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 96 strict diagnostics remain in 15 files. The candidate remains partial, unsigned and uninstalled.


## Crescimento do buffer TCM v1 / TCM v1 buffer growth

O crescimento do buffer de leitura agora preserva o cabeçalho em uma rotina tipada. As [850 comparações simuladas](../validation/zte-tpd-v1-read-message.json) incluem falhas na segunda e terceira alocações. A continuação e o despacho ainda contêm código em reconstrução.

A bateria soma **506.623 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 117 diagnósticos rigorosos em 16 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

Read-buffer growth now preserves the header in a typed routine. The [850 simulated comparisons](../validation/zte-tpd-v1-read-message.json) include second- and third-allocation failures. Continuation and dispatch still contain code under reconstruction.

The suite contains **506,623 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 117 strict diagnostics remain in 16 files. The candidate remains partial, unsigned and uninstalled.

## Descarte TCM v1 / TCM v1 discard

O descarte de mensagens inválidas foi separado em uma rotina tipada com limite de 100 leituras. As [834 comparações simuladas](../validation/zte-tpd-v1-read-message.json) incluem término antecipado, falhas de leitura, alocação e tamanhos de transporte. A continuação e o despacho ainda contêm código em reconstrução.

A bateria soma **506.607 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 122 diagnósticos rigorosos em 16 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

Invalid-message draining is now a typed routine limited to 100 reads. The [834 simulated comparisons](../validation/zte-tpd-v1-read-message.json) cover early termination, read failures, allocation and transport sizes. Continuation and dispatch still contain code under reconstruction.

The suite contains **506,607 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 122 strict diagnostics remain in 16 files. The candidate remains partial, unsigned and uninstalled.

## Cabeçalho de leitura TCM v1 / TCM v1 read header

A [leitura do cabeçalho](../validation/zte-tpd-v1-read-message.json) agora usa campos tipados, valida o tamanho inicial e libera o bloqueio nas falhas. As 816 comparações simuladas incluem alocação, falhas, previsão e limites de transporte. Uma proteção adicional rejeita um tamanho de fragmento inválido. A continuação e o despacho ainda contêm código em reconstrução.

A bateria soma **506.589 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 127 diagnósticos rigorosos em 16 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [read header](../validation/zte-tpd-v1-read-message.json) now uses typed fields, checks the initial size and releases the lock on failure. The 816 simulated comparisons cover allocation, failures, prediction and transport limits. An additional guard rejects an invalid fragment size. Continuation and dispatch still contain code under reconstruction.

The suite contains **506,589 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 127 strict diagnostics remain in 16 files. The candidate remains partial, unsigned and uninstalled.

## Escrita TCM v1 / TCM v1 writes

A [escrita tipada](../validation/zte-tpd-v1-write.json) passou em 395 comparações ARM64 simuladas de fragmentação, CRC, IRQ, espera, alocação e falhas. Cinco verificações adicionais cobrem proteções. Na emulação do original, uma escrita de CRC de dois bytes ocorreu no deslocamento 12 de um buffer com capacidade declarada de 8 bytes. A candidata rejeita essa operação com `-EINVAL`. Também rejeita carga útil ausente. Essas diferenças de segurança permanecem abertas para análise de protocolo e impedem afirmar equivalência completa.

A bateria soma **506.493 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 131 diagnósticos rigorosos em 16 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed writer](../validation/zte-tpd-v1-write.json) passed 395 simulated ARM64 comparisons covering fragmentation, CRC, IRQ, waiting, allocation and failures. Five additional checks cover safety guards. Stock emulation recorded a two-byte CRC store at offset 12 with a declared buffer capacity of 8 bytes. The candidate rejects that operation with `-EINVAL` and also rejects missing payloads. These safety differences require protocol review and prevent a claim of full equivalence.

The suite contains **506,493 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 131 strict diagnostics remain in 16 files. The candidate remains partial, unsigned and uninstalled.

## Envio de comandos TCM / TCM command transport

O [envio tipado](../validation/zte-tpd-tcm-command.json) passou em 2.304 comparações simuladas e três verificações de transporte inválido. A [análise Ghidra](../validation/zte-tpd-tcm-command-ghidra.json) cobriu 476 bytes e sinalizou caminhos sem retorno. A cópia e o transporte são simulados. Não houve acesso ao hardware.

A bateria soma **506.278 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 136 diagnósticos rigorosos em 17 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed command sender](../validation/zte-tpd-tcm-command.json) passed 2,304 simulated comparisons and three invalid-transport checks. [Ghidra analysis](../validation/zte-tpd-tcm-command-ghidra.json) covered 476 bytes and reported non-returning paths. Copying and transport are mocked. No hardware access occurred.

The suite contains **506,278 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 136 strict diagnostics remain in 17 files. The candidate remains partial, unsigned and uninstalled.

## Leitura de dados CS e MTP / CS and MTP data reads

Os [leitores tipados](../validation/zte-tpd-flash-data-readers.json) passaram em 1.740 comparações simuladas de alinhamento, mudança de modo e falhas. A [análise REA](../validation/zte-tpd-flash-data-rea.json) confirmou os tamanhos de 788 e 832 bytes. O Ghidra sinalizou truncamento de fluxo nas análises de [CS](../validation/zte-tpd-flash-data-cs-ghidra.json) e [MTP](../validation/zte-tpd-flash-data-mtp-ghidra.json). O leitor MTP verifica a presença da informação de boot. Nenhuma leitura física foi executada.

A bateria soma **506.278 verificações em 97 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 140 diagnósticos rigorosos em 18 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed readers](../validation/zte-tpd-flash-data-readers.json) passed 1,740 simulated alignment, mode-change and failure comparisons. [REA metadata](../validation/zte-tpd-flash-data-rea.json) confirmed sizes of 788 and 832 bytes. Ghidra reported truncated control flow for [CS](../validation/zte-tpd-flash-data-cs-ghidra.json) and [MTP](../validation/zte-tpd-flash-data-mtp-ghidra.json). The MTP reader checks for missing boot information. No physical read was performed.

The suite contains **506,278 checks across 97 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 140 strict diagnostics remain in 18 files. The candidate remains partial, unsigned and uninstalled.

## Despacho de áreas flash / Flash area dispatch

O [despachante tipado](../validation/zte-tpd-read-area.json) passou em 1.426 comparações simuladas de áreas, modos, leitura de configuração e registros de bloqueio. A [análise Ghidra](../validation/zte-tpd-read-area-ghidra.json) cobriu 2.012 bytes. A candidata verifica os limites dos registros e restaura o modo inicial quando aplicável. Nenhuma leitura física foi executada.

A bateria soma **504.538 verificações em 96 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 148 diagnósticos rigorosos em 20 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed dispatcher](../validation/zte-tpd-read-area.json) passed 1,426 simulated area, mode, configuration-read and lockdown-record comparisons. [Ghidra analysis](../validation/zte-tpd-read-area-ghidra.json) covered 2,012 bytes. The candidate checks record bounds and restores the initial mode when applicable. No physical read was performed.

The suite contains **504,538 checks across 96 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 148 strict diagnostics remain in 20 files. The candidate remains partial, unsigned and uninstalled.

## Configuração CS de boot / Boot CS configuration

A [leitura CS tipada](../validation/zte-tpd-flash-boot-cs-config.json) passou em 286 comparações simuladas e três verificações adicionais de entradas. A [análise Ghidra](../validation/zte-tpd-flash-boot-cs-config-ghidra.json) cobriu 1.372 bytes. Foram comparados os caminhos de leitura direta, seleção de registros de boot e falhas de alocação. A candidata rejeita registros curtos e ponteiros ausentes. Nenhuma leitura física foi executada.

A bateria soma **503.112 verificações em 95 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 165 diagnósticos rigorosos em 21 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed CS reader](../validation/zte-tpd-flash-boot-cs-config.json) passed 286 simulated comparisons and three additional input guards. [Ghidra analysis](../validation/zte-tpd-flash-boot-cs-config-ghidra.json) covered 1,372 bytes. Direct reads, boot-record selection and allocation failures were compared. The candidate rejects short records and missing pointers. No physical read was performed.

The suite contains **503,112 checks across 95 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 165 strict diagnostics remain in 21 files. The candidate remains partial, unsigned and uninstalled.

## Leitura MTP / MTP read

A [leitura MTP tipada](../validation/zte-tpd-flash-mtp-config.json) passou em 3.076 comparações simuladas e duas verificações adicionais de entradas ausentes. A [análise Ghidra](../validation/zte-tpd-flash-mtp-config-ghidra.json) cobriu 508 bytes. A rotina verifica a versão, reaproveita a capacidade do buffer e recusa tamanhos fora da faixa assinada. Nenhuma leitura física foi executada.

A bateria soma **502.826 verificações em 94 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 180 diagnósticos rigorosos em 22 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed MTP reader](../validation/zte-tpd-flash-mtp-config.json) passed 3,076 simulated comparisons and two additional missing-input guards. [Ghidra analysis](../validation/zte-tpd-flash-mtp-config-ghidra.json) covered 508 bytes. The routine checks the version, reuses buffer capacity and rejects sizes outside the signed range. No physical read was performed.

The suite contains **502,826 checks across 94 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 180 strict diagnostics remain in 22 files. The candidate remains partial, unsigned and uninstalled.

## Leitura por endereço / Address read

A [leitura tipada](../validation/zte-tpd-flash-caller.json) passou em 3.650 comparações simuladas de alocação, leitura e mudança de modo. A [análise Ghidra](../validation/zte-tpd-flash-address-ghidra.json) cobriu 732 bytes. O Ghidra relatou instrução inválida e truncamento de fluxo. A comparação ajustou a opção de alocação zerada. Não houve acesso físico à flash.

A bateria soma **499.750 verificações em 93 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 186 diagnósticos rigorosos em 23 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed reader](../validation/zte-tpd-flash-caller.json) passed 3,650 simulated allocation, read and mode-change comparisons. [Ghidra analysis](../validation/zte-tpd-flash-address-ghidra.json) covered 732 bytes and reported bad instruction data and truncated control flow. Comparison corrected the zeroed-allocation flag. No physical flash access occurred.

The suite contains **499,750 checks across 93 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 186 strict diagnostics remain in 23 files. The candidate remains partial, unsigned and uninstalled.

## Atualização de bloco / Block update

A [coordenação tipada](../validation/zte-tpd-update-block.json) passou em 774 comparações simuladas de apagamento, escrita normal e escrita otimizada. A comparação identificou e corrigiu o indicador do primeiro bloco. A [análise Ghidra](../validation/zte-tpd-update-block-ghidra.json) cobriu 2.164 bytes. O Ghidra sinalizou caminhos sem retorno. Não houve escrita física.

A bateria soma **499.750 verificações em 93 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 194 diagnósticos rigorosos em 24 arquivos. A candidata continua parcial, sem assinatura e sem instalação.

The [typed coordinator](../validation/zte-tpd-update-block.json) passed 774 simulated erase, normal-write and optimized-write comparisons. Comparison identified and corrected the first-block indicator. [Ghidra analysis](../validation/zte-tpd-update-block-ghidra.json) covered 2,164 bytes and reported non-returning paths. No physical flash write was performed.

The suite contains **499,750 checks across 93 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 194 strict diagnostics remain in 24 files. The candidate remains partial, unsigned and uninstalled.

## Leitura de configuração de boot / Boot configuration read

A [leitura tipada](../validation/zte-tpd-flash-read-boot.json) passou em 1.922 comparações simuladas de versões, alocação e falhas. A [análise Ghidra](../validation/zte-tpd-flash-read-boot-ghidra.json) cobriu 556 bytes. A candidata protege entradas ausentes. Nenhuma leitura ou escrita de flash física ocorreu neste teste.

A bateria soma **498.976 verificações em 92 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 210 diagnósticos rigorosos em 25 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed read](../validation/zte-tpd-flash-read-boot.json) passed 1,922 simulated version, allocation and failure comparisons. [Ghidra analysis](../validation/zte-tpd-flash-read-boot-ghidra.json) covered 556 bytes. The candidate guards missing inputs. No physical flash read or write occurred in this test.

The suite contains **498,976 checks across 92 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 210 strict diagnostics remain in 25 files. The candidate remains partial, unsigned and uninstalled.

## Escrita flash emulada / Emulated flash write

A [rotina tipada](../validation/zte-tpd-flash-write.json) passou em 3.243 comparações de pacotes, divisão em partes, atrasos e falhas de alocação ou transporte. A [análise Ghidra](../validation/zte-tpd-flash-write-ghidra.json) cobriu 964 bytes. A candidata rejeita tamanhos e ponteiros inválidos. Nenhuma escrita física ocorreu.

A bateria soma **497.054 verificações em 91 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 215 diagnósticos rigorosos em 26 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed routine](../validation/zte-tpd-flash-write.json) passed 3,243 packet, chunking, delay and failure comparisons. [Ghidra analysis](../validation/zte-tpd-flash-write-ghidra.json) covered 964 bytes. The candidate rejects invalid sizes and pointers. No physical write occurred.

The suite contains **497,054 checks across 91 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 215 strict diagnostics remain in 26 files. The candidate remains partial, unsigned and uninstalled.

## Seleção de blocos flash / Flash block eligibility

A [seleção tipada](../validation/zte-tpd-flash-check-block.json) passou em 12.674 comparações emuladas. Os testes identificaram diferenças nos casos de tamanho zero e configuração ausente, corrigidas antes da compilação final. A [análise Ghidra](../validation/zte-tpd-flash-check-block-ghidra.json) cobriu 476 bytes. Dois casos adicionais verificam entradas ausentes. Nenhuma operação física foi realizada.

A bateria soma **493.811 verificações em 90 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 220 diagnósticos rigorosos em 27 arquivos. A escrita interna e outras rotinas seguem pendentes. A candidata permanece parcial, sem assinatura e sem instalação.

[Typed block eligibility](../validation/zte-tpd-flash-check-block.json) passed 12,674 emulated comparisons. Tests exposed differences for zero sizes and missing configuration, corrected before the final build. [Ghidra analysis](../validation/zte-tpd-flash-check-block-ghidra.json) covered 476 bytes. Two additional cases check missing inputs. No physical operation was performed.

The suite contains **493,811 checks across 90 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 220 strict diagnostics remain in 27 files. Internal writing and other routines remain pending. The candidate remains partial, unsigned and uninstalled.

## Atualização CS / CS update

A [atualização tipada](../validation/zte-tpd-flash-update-cs.json) passou em 773 comparações simuladas e cinco verificações de proteção. A [análise Ghidra](../validation/zte-tpd-flash-update-cs-ghidra.json) cobriu 996 bytes. A candidata rejeita buffers curtos, overflow e espaço insuficiente. Nenhuma escrita física ocorreu.

Os nove chamadores flash estão tipados. As rotinas internas de escrita e o restante do driver ainda precisam de revisão. A bateria soma **481.137 verificações em 89 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 220 diagnósticos rigorosos em 27 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed update](../validation/zte-tpd-flash-update-cs.json) passed 773 simulated comparisons and five safety checks. [Ghidra analysis](../validation/zte-tpd-flash-update-cs-ghidra.json) covered 996 bytes. The candidate rejects short buffers, overflow and insufficient space. No physical write occurred.

All nine flash callers are typed. Internal write routines and the rest of the driver still need review. The suite contains **481,137 checks across 89 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 220 strict diagnostics remain in 27 files. The candidate remains partial, unsigned and uninstalled.

## Coordenação de firmware / Firmware sequencing

O [coordenador tipado](../validation/zte-tpd-flash-firmware.json) passou em 966 comparações simuladas de seleção de partições, falhas e reset. A [análise Ghidra](../validation/zte-tpd-flash-firmware-ghidra.json) cobriu 800 bytes. Os serviços de atualização de bloco e reset foram simulados. A implementação interna de atualização de bloco continua pendente.

Oito de nove chamadores flash estão tipados. Resta o chamador de CS. A bateria soma **480.364 verificações em 88 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 226 diagnósticos rigorosos em 28 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed coordinator](../validation/zte-tpd-flash-firmware.json) passed 966 simulated partition selection, failure and reset comparisons. [Ghidra analysis](../validation/zte-tpd-flash-firmware-ghidra.json) covered 800 bytes. Block update and reset services were mocked. The underlying block update implementation remains pending.

Eight of nine flash callers are typed. The CS caller remains. The suite contains **480,364 checks across 88 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 226 strict diagnostics remain in 28 files. The candidate remains partial, unsigned and uninstalled.

## Atualização de lockdown / Lockdown update

A [atualização tipada](../validation/zte-tpd-flash-update-lockdown.json) passou em 775 comparações simuladas e duas proteções adicionais. A [análise Ghidra](../validation/zte-tpd-flash-update-lockdown-ghidra.json) cobriu 900 bytes. O código verifica o estado de bloqueio e a faixa do endereço antes de escrever. Nenhuma operação física de lockdown foi executada.

Sete de nove chamadores flash estão tipados. Restam atualização de firmware e CS. A bateria soma **479.398 verificações em 87 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 230 diagnósticos rigorosos em 29 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed update](../validation/zte-tpd-flash-update-lockdown.json) passed 775 simulated comparisons and two additional guards. [Ghidra analysis](../validation/zte-tpd-flash-update-lockdown-ghidra.json) covered 900 bytes. The code checks the lock state and address range before writing. No physical lockdown operation was performed.

Seven of nine flash callers are typed. Firmware and CS updates remain. The suite contains **479,398 checks across 87 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 230 strict diagnostics remain in 29 files. The candidate remains partial, unsigned and uninstalled.

## Atualização MTP / MTP update

A [atualização tipada](../validation/zte-tpd-flash-update-mtp.json) passou em 582 comparações simuladas e quatro verificações de proteção. A [análise Ghidra](../validation/zte-tpd-flash-update-mtp-ghidra.json) cobriu 772 bytes. A candidata preserva a alocação zerada do original, libera a cópia temporária após o comando e rejeita tamanhos inválidos. A liberação adicional é uma diferença deliberada. Nenhuma escrita física foi executada.

Seis de nove chamadores flash estão tipados. Restam atualização de firmware, CS e lockdown. A bateria soma **478.623 verificações em 86 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 239 diagnósticos rigorosos em 30 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed update](../validation/zte-tpd-flash-update-mtp.json) passed 582 simulated comparisons and four safety checks. [Ghidra analysis](../validation/zte-tpd-flash-update-mtp-ghidra.json) covered 772 bytes. The candidate preserves the stock zeroed allocation, frees its temporary copy after the command and rejects invalid sizes. The additional release is a deliberate difference. No physical write was performed.

Six of nine flash callers are typed. Firmware, CS and lockdown updates remain. The suite contains **478,623 checks across 86 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 239 strict diagnostics remain in 30 files. The candidate remains partial, unsigned and uninstalled.

## Comando de apagamento MTP / MTP erase command

O [chamador tipado](../validation/zte-tpd-flash-erase.json) passou em 3.459 comparações emuladas de payload, atraso e falhas, além de três proteções de entrada. A [análise Ghidra](../validation/zte-tpd-flash-erase-ghidra.json) cobriu os 760 bytes do símbolo. A descompilação teve aviso de fluxo de controle. O código valida informações de boot, tamanho de página e transporte antes de emitir o comando. Nenhum apagamento físico foi executado.

Cinco de nove chamadores flash estão tipados. Ainda faltam atualização de firmware, CS, lockdown e MTP. A bateria soma **478.041 verificações em 85 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 245 diagnósticos rigorosos em 31 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [typed caller](../validation/zte-tpd-flash-erase.json) passed 3,459 emulated payload, delay and failure comparisons, plus three input guards. [Ghidra analysis](../validation/zte-tpd-flash-erase-ghidra.json) covered the 760-byte symbol. Decompilation reported a control-flow warning. The code checks boot information, page size and transport before issuing the command. No physical erase was performed.

Five of nine flash callers are typed. Firmware, CS, lockdown and MTP updates remain. The suite contains **478,041 checks across 85 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 245 strict diagnostics remain in 31 files. The candidate remains partial, unsigned and uninstalled.

## Despacho de leitura flash / Flash read dispatch

O [despacho tipado](../validation/zte-tpd-flash-area-caller.json) passou em 386 comparações simuladas de leitura CS, MTP, boot, configuração de aplicativo e entradas inválidas. A [análise Ghidra](../validation/zte-tpd-flash-area-caller-ghidra.json) cobriu 2.012 bytes. Os caminhos de lockdown e tabela de partições seguem sem teste.

Quatro de nove chamadores flash têm descritores tipados. Cinco seguem pendentes, incluindo rotinas de escrita e apagamento. A bateria soma **474.582 verificações em 84 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 248 diagnósticos rigorosos em 32 arquivos. Sem acesso físico à flash ou instalação.

[Typed dispatch](../validation/zte-tpd-flash-area-caller.json) passed 386 simulated comparisons covering CS, MTP, boot, application configuration and invalid inputs. [Ghidra analysis](../validation/zte-tpd-flash-area-caller-ghidra.json) covered 2,012 bytes. Lockdown and partition-table paths remain untested.

Four of nine flash callers have typed descriptors. Five remain, including write and erase routines. The full suite contains **474,582 checks across 84 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 248 strict diagnostics remain in 32 files. No physical flash access or installation.


## Leitura de configuração CS e MTP / CS and MTP configuration reads

Os [dois leitores](../validation/zte-tpd-flash-readers.json) agora usam estruturas de acesso e buffer com layout definido. Passaram em 2.600 comparações simuladas, 1.300 por leitor. O leitor MTP também rejeita a ausência de dados de boot. As análises Ghidra de [CS](../validation/zte-tpd-flash-cs-ghidra.json) e [MTP](../validation/zte-tpd-flash-mtp-ghidra.json) cobriram 788 e 832 bytes. A descompilação teve avisos de fluxo de controle e foi parcial.

O teste detectou uma diferença nos buffers temporários de pilha. A correção usa `struct tcm_buffer`. O campo de versão é lido como um byte, conforme a instrução original. Três dos nove chamadores flash têm descritor tipado. Os outros seis exigem auditoria antes da instalação. A bateria soma **474.196 verificações em 83 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 249 diagnósticos rigorosos em 32 arquivos. Sem acesso físico à flash ou instalação.

The [two readers](../validation/zte-tpd-flash-readers.json) now use defined access and buffer layouts. They passed 2,600 simulated comparisons, 1,300 per reader. The MTP reader also rejects a missing boot-info pointer. Ghidra analyses of [CS](../validation/zte-tpd-flash-cs-ghidra.json) and [MTP](../validation/zte-tpd-flash-mtp-ghidra.json) covered 788 and 832 bytes. Decompilation was partial with control-flow warnings.

Testing exposed a mismatch in the temporary stack buffers. The fix uses `struct tcm_buffer`. The version is read as one byte, matching the stock instruction. Three of nine flash callers have typed descriptors. The other six require audit before installation. The full suite contains **474,196 checks across 83 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 249 strict diagnostics remain in 32 files. No physical flash access or installation.


## Chamador de leitura flash / Flash read caller

O [primeiro chamador](../validation/zte-tpd-flash-caller.json) agora reserva uma estrutura de acesso flash com tamanho e deslocamentos verificados. Passou em 3.650 comparações simuladas de leitura, alocação e mudança de modo. A [análise Ghidra](../validation/zte-tpd-flash-caller-ghidra.json) cobriu 732 bytes de código. A descompilação teve avisos de fluxo de controle e foi parcial.

Os outros oito chamadores ainda usam representações de pilha decompiladas. Precisam de auditoria e correção antes de qualquer instalação. A bateria soma **471.596 verificações em 82 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 251 diagnósticos rigorosos em 32 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

The [first caller](../validation/zte-tpd-flash-caller.json) now allocates a flash-access structure with verified size and offsets. It passed 3,650 simulated read, allocation and mode-switch comparisons. [Ghidra analysis](../validation/zte-tpd-flash-caller-ghidra.json) covered 732 bytes of code. Decompilation was partial and reported control-flow warnings.

The other eight callers still use decompiled stack representations. They require audit and correction before installation. The full suite contains **471,596 checks across 82 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 251 strict diagnostics remain in 32 files. The candidate remains partial, unsigned and uninstalled.


## Seleção do painel / Panel selection

A [seleção tipada](../validation/zte-tpd-panel-select.json) passou em 159 comparações simuladas de árvore de dispositivos e DRM. A candidata valida o dispositivo ausente e chama `of_node_put` para cada nó obtido. O original não libera explicitamente essas referências. A configuração usada na compilação deixa essa operação sem efeito quando a contagem dinâmica está desativada. A [análise Ghidra](../validation/zte-tpd-panel-select-ghidra.json) cobriu 412 bytes.

A bateria soma **467.946 verificações em 81 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 252 diagnósticos rigorosos em 32 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

[Typed selection](../validation/zte-tpd-panel-select.json) passed 159 simulated device-tree and DRM comparisons. The candidate checks a missing device and calls `of_node_put` for each acquired node. Stock has no explicit release. In the build configuration this operation is a no-op when dynamic reference counting is disabled. [Ghidra analysis](../validation/zte-tpd-panel-select-ghidra.json) covered 412 bytes.

The full suite contains **467,946 checks across 81 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 252 strict diagnostics remain in 32 files. The candidate remains partial, unsigned and uninstalled.


## Registro do painel / Panel registration

O [registro tipado](../validation/zte-tpd-panel-register.json) passou em 27 comparações simuladas. Sete casos adicionais verificam a proteção contra ponteiros de erro e proprietário ausente. O original armazena ponteiros de erro não nulos. A candidata os rejeita para evitar uma possível desinscrição inválida. A [análise Ghidra](../validation/zte-tpd-panel-register-ghidra.json) cobriu 136 bytes.

A bateria soma **467.787 verificações em 80 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 258 diagnósticos rigorosos em 33 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

[Typed registration](../validation/zte-tpd-panel-register.json) passed 27 simulated comparisons. Seven additional cases check guards for error pointers and a missing owner. Stock stores non-null error pointers. The candidate rejects them to avoid a possible invalid unregister. [Ghidra analysis](../validation/zte-tpd-panel-register-ghidra.json) covered 136 bytes.

The full suite contains **467,787 checks across 80 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 258 strict diagnostics remain in 33 files. The candidate remains partial, unsigned and uninstalled.


## Acesso flash / Flash access

A [rotina tipada](../validation/zte-tpd-flash-access.json) passou em 2.736 comparações simuladas de identificação, mudança de modo e dados de boot. A candidata também trata quatro entradas inválidas. O original pode interromper a execução com separadores tardios, enquanto a candidata retorna erro. A [análise Ghidra](../validation/zte-tpd-flash-access-ghidra.json) cobriu 740 bytes.

Os chamadores ainda usam representações decompiladas da pilha. O layout, a duração dos objetos e a ABI desses chamadores precisam de auditoria antes de um teste físico. Não houve escrita flash. A bateria soma **467.760 verificações em 79 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 260 diagnósticos rigorosos em 34 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

[Typed flash access](../validation/zte-tpd-flash-access.json) passed 2,736 simulated identification, mode-switch and boot-data comparisons. The candidate also handles four invalid inputs. Stock may trap on late separators while the candidate returns an error. [Ghidra analysis](../validation/zte-tpd-flash-access-ghidra.json) covered 740 bytes.

Callers still use decompiled stack representations. Their layout, object lifetime and ABI require an audit before a physical trial. No flash writes were performed. The full suite contains **467,760 checks across 79 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 260 strict diagnostics remain in 34 files. The candidate remains partial, unsigned and uninstalled.


## Espera por relatórios / Report waits

A [espera tipada](../validation/zte-tpd-wait-report.json) passou em 20.088 comparações simuladas de eventos, tempo e interrupções. A candidata verifica o transporte ausente em um caso adicional. A [análise Ghidra](../validation/zte-tpd-wait-report-ghidra.json) cobriu 604 bytes.

Intervalos zero sem correspondência imediata foram excluídos porque o original pode repetir indefinidamente. A candidata preserva esse risco e exige revisão antes de instalação. A bateria soma **465.024 verificações em 78 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 261 diagnósticos rigorosos em 35 arquivos. Sem instalação.

[Typed report waits](../validation/zte-tpd-wait-report.json) passed 20,088 simulated event, timing and IRQ comparisons. The candidate checks a missing transport in one additional case. [Ghidra analysis](../validation/zte-tpd-wait-report-ghidra.json) covered 604 bytes.

Zero intervals without an immediate match were excluded because stock may spin indefinitely. The candidate retains this risk and requires review before installation. The full suite contains **465,024 checks across 78 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 261 strict diagnostics remain in 35 files. No installation.


## Suspensão / Suspend

A [suspensão tipada](../validation/zte-tpd-suspend.json) passou em 3.072 comparações simuladas. Foram conferidos os caminhos de gesto, repouso, interrupção e falha. A candidata valida três objetos ausentes antes de acessá-los. Esses três casos foram testados somente nela. A [análise Ghidra](../validation/zte-tpd-suspend-ghidra.json) cobriu 392 bytes.

O simulador precisou interceptar uma chamada local sem relocação no ELF original. A suspensão física e a retomada seguem pendentes. A bateria soma **444.936 verificações em 77 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 263 diagnósticos rigorosos em 36 arquivos. A candidata permanece parcial, sem assinatura e sem instalação.

[Typed suspend](../validation/zte-tpd-suspend.json) passed 3,072 simulated comparisons covering gesture, sleep, interrupt and failure paths. The candidate checks three missing objects before access. Those cases were tested on the candidate only. [Ghidra analysis](../validation/zte-tpd-suspend-ghidra.json) covered 392 bytes.

The emulator needed to intercept a local branch without a relocation in the stock ELF. Physical suspend and resume remain unverified. The full suite contains **444,936 checks across 77 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 263 strict diagnostics remain in 36 files. The candidate remains partial, unsigned and uninstalled.


## Restauração do modo de jogo / Game-mode recovery

A [rotina tipada](../validation/zte-tpd-game-recovery.json) passou em 432 comparações simuladas. A ordem dos comandos e o atraso foram conferidos com objetos de hardware válidos. A candidata também verifica a ausência do objeto de hardware antes de acessar seus campos. Quatro casos adicionais verificam esse caminho somente na candidata. A [análise Ghidra](../validation/zte-tpd-game-recovery-ghidra.json) cobriu 408 bytes.

A bateria soma **441.864 verificações em 76 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 265 diagnósticos rigorosos em 37 arquivos. A candidata continua parcial, sem assinatura e sem instalação.

[Typed recovery](../validation/zte-tpd-game-recovery.json) passed 432 simulated comparisons. Command order and delay were checked with valid hardware objects. The candidate also checks for a missing hardware object before accessing its fields. Four additional cases check that path on the candidate only. [Ghidra analysis](../validation/zte-tpd-game-recovery-ghidra.json) covered 408 bytes.

The full suite contains **441,864 checks across 76 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 265 strict diagnostics remain in 37 files. The candidate remains partial, unsigned and uninstalled.


## Reset sysfs / Sysfs reset

O [reset tipado](../validation/zte-tpd-sysfs-reset.json) passou em 11.520 cenários simulados. A comparação cobre análise da entrada, estado de conexão, modo de energia, callbacks de hardware, leitura de eventos e erros do reset de software. A [análise Ghidra](../validation/zte-tpd-sysfs-reset-ghidra.json) cobriu 384 bytes do símbolo original. Nenhum reset físico foi executado.

A bateria soma **441.432 verificações em 75 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 266 diagnósticos rigorosos em 38 arquivos. A candidata continua parcial, sem assinatura e sem instalação.

[Typed reset](../validation/zte-tpd-sysfs-reset.json) passed 11,520 simulated scenarios. Comparison covers input parsing, connection state, power mode, hardware callbacks, event reads and software reset errors. [Ghidra analysis](../validation/zte-tpd-sysfs-reset-ghidra.json) covered 384 bytes of the original symbol. No physical reset was performed.

The full suite contains **441,432 checks across 75 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 266 strict diagnostics remain in 38 files. The candidate remains partial, unsigned and uninstalled.


## Depuração sysfs / Debug sysfs

A [rotina tipada](../validation/zte-tpd-sysfs-debug.json) passou em 384 cenários simulados. Na falha de criação do grupo, o original mantém o ponteiro após `kobject_put`. A candidata limpa o ponteiro depois da liberação. Os quatro casos dessa diferença verificam a mesma sequência de chamadas e o estado corrigido. A [análise Ghidra](../validation/zte-tpd-sysfs-debug-ghidra.json) cobriu 312 bytes do símbolo original.

A bateria soma **429.912 verificações em 74 suítes**. Duas compilações limpas coincidiram. A comparação normalizada iguala 112 de 359 nomes. Restam 267 diagnósticos rigorosos em 39 arquivos. A candidata continua parcial, sem assinatura e sem instalação.

[Typed debug sysfs](../validation/zte-tpd-sysfs-debug.json) passed 384 simulated scenarios. On group creation failure, stock retains the pointer after `kobject_put`. The candidate clears it after release. Four cases verify this intentional difference with matching service ordering. [Ghidra analysis](../validation/zte-tpd-sysfs-debug-ghidra.json) covered 312 bytes of the original symbol.

The full suite contains **429,912 checks across 74 suites**. Two clean builds matched. Normalized comparison matches 112 of 359 names. 267 strict diagnostics remain in 39 files. The candidate remains partial, unsigned and uninstalled.


## Detecção TouchComm v1 / TouchComm v1 detection

A [detecção tipada](../validation/zte-tpd-v1-detect.json) passou em 1.080 cenários ARM64 simulados. A comparação corrigiu o atraso do comando para o campo 0x1ec e os códigos de erro de escrita, identificação e verificação. Foram comparados os callbacks, o estado e a ordem dos serviços. A [análise Ghidra](../validation/zte-tpd-v1-detect-ghidra.json) cobriu 1.236 bytes do símbolo original.

O original mantém o bloqueio quando a previsão não cabe no buffer e seus limites permitem leituras na borda. A candidata preserva esse comportamento para comparação. Ele exige revisão de segurança antes de qualquer ensaio. A simulação usa bloqueios e transporte substitutos.

A bateria soma **429.528 verificações em 73 suítes**. Duas compilações limpas coincidiram. A comparação normalizada permanece em 113 de 359 nomes. Restam 273 diagnósticos rigorosos em 40 arquivos. A candidata segue parcial, sem assinatura e sem instalação.

[Typed detection](../validation/zte-tpd-v1-detect.json) passed 1,080 emulated ARM64 scenarios. Comparison corrected the command delay to field 0x1ec and the error codes for writing, identification and checking. Callbacks, state and service ordering were compared. [Ghidra analysis](../validation/zte-tpd-v1-detect-ghidra.json) covered 1,236 bytes of the original symbol.

Stock retains the lock when the prediction does not fit and its bounds permit reads at the buffer edge. The candidate preserves this behavior for comparison. Safety review is required before any trial. The simulation uses mocked locks and transport.

The full suite contains **429,528 checks across 73 suites**. Two clean builds matched. Normalized comparison remains at 113 of 359 names. 273 strict diagnostics remain in 40 files. The candidate remains partial, unsigned and uninstalled.





## Alocação TouchComm / TouchComm allocation

A [alocação tipada](../validation/zte-tpd-tcm-allocate.json) passou em 2.016 cenários ARM64 simulados. A comparação cobre validação da interface, tamanhos, estado do objeto, inicialização de mutexes, ordem de serviços e falhas de alocação. A primeira versão liberava três buffers adicionais na falha. A ordem e a quantidade de chamadas foram corrigidas conforme o original. A [análise Ghidra](../validation/zte-tpd-allocate-ghidra.json) cobriu o símbolo de 1.448 bytes. O [script](../tools/ghidra/InspectProbe.java) aceita `NX_GHIDRA_SYMBOL` para selecionar a função.

A bateria soma **428.448 verificações em 72 suítes**. Duas compilações limpas coincidiram. A comparação normalizada permanece em 113 de 359 nomes. Restam 285 diagnósticos rigorosos em 41 arquivos. A candidata segue parcial e sem instalação. Os testes simulam serviços do kernel e não comprovam funcionamento físico. Mensagens de diagnóstico não foram comparadas integralmente.

[Typed allocation](../validation/zte-tpd-tcm-allocate.json) passed 2,016 simulated ARM64 scenarios. The comparison covers interface validation, sizes, object state, mutex initialization, service order and allocation failures. The first version released three extra buffers on failure. The call count and order were corrected to match stock. [Ghidra analysis](../validation/zte-tpd-allocate-ghidra.json) covered the 1,448-byte symbol. The [script](../tools/ghidra/InspectProbe.java) accepts `NX_GHIDRA_SYMBOL` to select a function.

The full suite contains **428,448 checks across 72 suites**. Two clean builds matched. Normalized comparison remains at 113 of 359 names. 285 strict diagnostics remain in 41 files. The candidate remains partial and uninstalled. Kernel services are mocked, and hardware operation remains unverified. Diagnostic messages were not compared in full.

## Liberação TouchComm / TouchComm teardown

A liberação agora usa os seis buffers tipados. Os [5.377 cenários](../validation/zte-tpd-tcm-remove.json) comparam ordem, indisponibilidade do dispositivo gerenciado, contabilidade dos buffers e categorias de log. A primeira comparação detectou a inversão dos dois últimos buffers. A ordem foi corrigida conforme o original. O ponteiro de dados permanece inalterado após a liberação, como no original, e não deve ser reutilizado.

A bateria soma **426.432 verificações em 71 suítes**. Duas compilações limpas coincidiram. A comparação normalizada continua em 113 de 359 nomes. Restam 297 diagnósticos rigorosos em 42 arquivos. A candidata permanece parcial e sem instalação.

TouchComm teardown now uses six typed buffers. The [5,377 scenarios](../validation/zte-tpd-tcm-remove.json) compare ordering, managed-device failures, buffer bookkeeping and log categories. The initial comparison found the last two buffers reversed. Their order was corrected to match stock. The data pointer remains unchanged after release as in stock and must not be reused.

The full suite contains **426,432 checks across 71 suites**. Two clean builds matched. Normalized comparison remains at 113 of 359 names. 297 strict diagnostics remain in 42 files. The candidate remains partial and uninstalled.

## Inicialização Synaptics / Synaptics initialization

A [sondagem ARM64](../validation/zte-tpd-probe-state.json) passou em 52 combinações de falha, modo de boot e conclusão. Ela compara os campos selecionados, callbacks e parâmetros de alocação e da fila. A [análise Ghidra](../validation/zte-tpd-probe-ghidra.json) usou os 1.408 bytes do símbolo original. O [script](../tools/ghidra/InspectProbe.java) recebe `NX_GHIDRA_PROBE_SIZE` e `NX_GHIDRA_OUTPUT` e deve ser executado em um projeto sem análise automática. Os [tipos do kernel](../validation/zte-tpd-kernel-work-abi.json) foram conferidos pelo BTF do aparelho.

A bateria soma **421.055 verificações em 70 suítes**. Duas compilações limpas coincidiram no [hash](../validation/zte-tpd-reproducibility.json). A comparação normalizada igualou 113 de 359 nomes. Restam 304 diagnósticos rigorosos em 43 arquivos. A candidata continua parcial e sem instalação.

Os caminhos de falha reproduzem comportamentos do original que ainda precisam de revisão. A alocação de quadro e a da fila podem retornar nulo sem verificação local, e a falha de registro do dispositivo misc retorna sem liberar os recursos já preparados. A simulação usa serviços substitutos e não valida o hardware. As mensagens de diagnóstico também não são integralmente reproduzidas. Para repetir a análise Ghidra, importe o ELF original com `-noanalysis` e execute o script como `-postScript`, usando o tamanho do símbolo obtido por `readelf -sW`.

The [ARM64 probe](../validation/zte-tpd-probe-state.json) passed 52 combinations of failure, boot mode and completion state. It compares selected fields, callbacks, allocation and queue parameters. [Ghidra analysis](../validation/zte-tpd-probe-ghidra.json) used the original 1,408-byte symbol. The [script](../tools/ghidra/InspectProbe.java) takes `NX_GHIDRA_PROBE_SIZE` and `NX_GHIDRA_OUTPUT` and runs in a project without automatic analysis. Device BTF confirmed the selected [kernel types](../validation/zte-tpd-kernel-work-abi.json).

The full suite contains **421,055 checks across 70 suites**. Two clean builds produced the same [hash](../validation/zte-tpd-reproducibility.json). Normalized comparison matched 113 of 359 names. 304 strict diagnostics remain in 43 files. The candidate remains partial and uninstalled.

Failure paths retain stock behaviors that still need review. Frame and queue allocations may return null without a local check, and a misc registration failure returns without releasing previously prepared resources. Mocked services do not establish hardware behavior. Diagnostic messages are not fully reproduced. To repeat the Ghidra analysis, import the original ELF with `-noanalysis` and run the script as `-postScript`, using the symbol size from `readelf -sW`.

## Desconexão e falha da fila / Disconnect and queue failure

A [desconexão](../validation/zte-tpd-disconnect.json) passou em 1.920 cenários simulados. A fila de reflash e o trabalho associado agora usam campos tipados. A candidata também encerra o observador do carregador e limpa o ponteiro da fila liberada.

Na falha de alocação da fila, o original tenta agendar trabalho com ponteiro nulo no modelo simulado. A candidata retorna ENOMEM, libera a IRQ, remove o registro do callback quando existente e libera a entrada. Os [12 cenários de falha](../validation/zte-tpd-connect-queue-failure.json) passaram. Essa diferença de segurança é intencional. A [documentação Linux 6.12](https://docs.kernel.org/6.12/core-api/workqueue.html) descreve a fila exigida por queue_delayed_work_on. O código local de kernel/workqueue.c, SHA-256 192be8175ff7fed8445758f98a18fc67e88245801ee75f84378af82fda3dd46e, confirma o uso posterior da fila pelo temporizador.

São **421.003 verificações offline** em 69 suítes. A comparação normalizada iguala 113 de 359 nomes e mantém 246 diferentes. A [compilação rigorosa](../validation/zte-tpd-strict.json) registra 334 diagnósticos em 44 arquivos. Duas compilações independentes produziram o mesmo hash. A candidata permanece parcial, sem assinatura e sem instalação.

Disconnect passed 1,920 simulated scenarios. The reflash queue and work item now use typed fields. The candidate also stops the charger observer and clears the freed queue pointer.

On queue allocation failure, the original attempts to schedule work with a null pointer in the simulation. The candidate returns ENOMEM, releases the IRQ, removes an existing callback registration and releases the input device. All 12 failure scenarios passed. This safety deviation is intentional. The Linux 6.12 documentation describes the queue required by queue_delayed_work_on. The local kernel/workqueue.c confirms subsequent use of the queue by the timer.

The suite totals 421,003 offline checks across 69 suites. Normalized comparison matches 113 of 359 names, with 246 different. The strict build reports 334 diagnostics in 44 files. Two independent builds produced the same hash. The candidate remains partial, unsigned and uninstalled.

## Conexão e firmware / Connection and firmware

A [conexão](../validation/zte-tpd-connect.json) passou em 115 cenários simulados, incluindo duas verificações de assinatura de callback inválida. O [preparo do firmware](../validation/zte-tpd-app-fw.json) passou em 2.304 casos de modo, atraso e falhas. A alocação da fila de reflash teve sucesso nos cenários de conexão. A falha dessa alocação continua sem validação e impede uma conclusão de equivalência.

O conjunto soma **420.991 verificações offline** em 68 suítes. São 113 de 359 nomes normalizados iguais e 246 diferentes. A [compilação rigorosa](../validation/zte-tpd-strict.json) registrou **334 diagnósticos em 44 arquivos**. Duas compilações independentes produziram o mesmo hash. A candidata permanece parcial, sem assinatura e sem instalação.

Connection passed 115 simulated cases, including two invalid callback signature checks. Firmware setup passed 2,304 mode, delay and failure cases. Reflash queue allocation succeeded in the connection scenarios. Allocation failure remains unvalidated and prevents a conclusion of equivalence.

The suite totals **420,991 offline checks** across 68 suites. Normalized comparison matches 113 of 359 names, with 246 different. The strict build reported **334 diagnostics in 44 files**. Two independent builds produced the same hash. The candidate remains partial, unsigned and uninstalled.

## Entrada, remoção e ABI de filas / Input, removal and queue ABI

O [registro de entrada](../validation/zte-tpd-input-setup.json) passou em 2.304 casos simulados. A [remoção](../validation/zte-tpd-remove.json) passou em 192 e o [desligamento](../validation/zte-tpd-shutdown.json) em 3. A candidata retorna com segurança quando o identificador de remoção é nulo. Esse caminho difere do original. A [fila de gestos](../validation/zte-tpd-ufp-queue.json) passou em 5 casos, incluindo falha de alocação e limpeza do ponteiro liberado.

O [BTF do kernel conectado](../validation/zte-tpd-kernel-work-abi.json) confirmou `delayed_work` com 104 bytes e `wq` interno em 0x48. Os ponteiros em 0x430 e 0x78 pertencem aos objetos do driver e ficam depois do trabalho. A representação anterior confundia esses campos. O teste verifica também tipos de entrada, mutex, conclusão e dispositivo. Foram lidos somente dados do kernel. Nenhum módulo foi carregado.

O conjunto reúne **418.572 verificações offline** em 66 suítes. A comparação normalizada iguala 113 de 359 nomes e mantém 246 diferentes. A [compilação rigorosa](../validation/zte-tpd-strict.json) registrou 344 diagnósticos em 45 arquivos. Duas compilações independentes produziram o mesmo hash. A candidata permanece parcial, sem assinatura e sem instalação.

Input setup passed 2,304 simulated cases, removal 192 and shutdown 3. The candidate safely returns for a null removal handle, which differs from stock. Gesture queue initialization and teardown passed 5 cases, including allocation failure and clearing the freed pointer.

The [connected kernel BTF](../validation/zte-tpd-kernel-work-abi.json) confirmed a 104-byte `delayed_work` with its internal `wq` at 0x48. The pointers at 0x430 and 0x78 belong to the enclosing driver objects and follow the work item. The earlier representation conflated these fields. The check also covers input, mutex, completion and device types. Only kernel data was read. No module was loaded.

The suite totals **418,572 offline checks** across 66 suites. Normalized comparison matches 113 of 359 names, with 246 different. The strict build reported 344 diagnostics in 45 files. Two independent builds produced the same hash. The candidate remains partial, unsigned and uninstalled.

## Recuperação após reinício / Reset recovery work

O [trabalho de recuperação](../validation/zte-tpd-helper-work.json) passou em 1.152 casos simulados de modo, fila, estado e assinatura de callback. O relatório soma 416.068 verificações offline. São 112 de 359 nomes normalizados iguais e 247 diferentes. Restam 348 diagnósticos em 47 arquivos. Duas compilações coincidem. Sem instalação.

Recovery work passed 1,152 simulated mode, queue, status and callback-signature cases. The report totals 416,068 offline checks. Normalized comparison matched 112 of 359 names, with 247 different. 348 diagnostics remain in 47 files. Two builds matched. No installation.

## Gestos e inicialização / Gestures and startup

Gestos de baixo consumo passaram em [2.400 casos](../validation/zte-tpd-lowpwr-gesture.json), incluindo mudanças de IRQ e erros de configuração. A [inicialização](../validation/zte-tpd-startup-work.json) passou em 540 casos simulados de firmware, registro de entrada e energia. O relatório soma 414.916 verificações offline. São 112 de 359 nomes normalizados iguais e 247 diferentes. Restam 352 diagnósticos em 48 arquivos. Duas compilações coincidem. Sem instalação.

Low-power gestures passed 2,400 cases including IRQ changes and configuration errors. Startup passed 540 simulated firmware, input registration and power cases. The report totals 414,916 offline checks. Normalized comparison matched 112 of 359 names, with 247 different. 352 diagnostics remain in 48 files. Two builds matched. No installation.

## Memória e autoteste TRX / Memory and TRX self-test

Alocação e liberação passaram em [44 casos](../validation/zte-tpd-pal-memory.json), dados de quadro em [240](../validation/zte-tpd-frame-data.json), bits TRX em [84.736](../validation/zte-tpd-trx-bits.json) e limites de vetores em [640](../validation/zte-tpd-trx-array.json). O relatório soma 411.976 verificações offline. São 112 de 359 nomes normalizados iguais e 247 diferentes. Restam 360 diagnósticos em 50 arquivos. Duas compilações coincidem. Sem instalação.

Allocation and freeing passed 44 cases, frame data 240, TRX bits 84,736 and array bounds 640. The report totals 411,976 offline checks. Normalized comparison matched 112 of 359 names, with 247 different. 360 diagnostics remain in 50 files. Two builds matched. No installation.

## Resposta de identificação e encerramento / Identification response and termination

A leitura da identificação passou em [714 casos](../validation/zte-tpd-parse-idinfo.json), incluindo cópia parcial e ID sem alinhamento. O encerramento passou em [160 casos](../validation/zte-tpd-terminate.json), incluindo o estado da conclusão. O relatório soma 326.316 verificações offline. São 109 de 359 nomes normalizados iguais e 250 diferentes. Restam 368 diagnósticos em 55 arquivos. Duas compilações coincidem. Sem instalação.

Identification parsing passed 714 cases including partial copies and unaligned build IDs. Termination passed 160 cases including completion state. The report totals 326,316 offline checks. Normalized comparison matched 109 of 359 names, with 250 different. 368 diagnostics remain in 55 files. Two builds matched. No installation.

## Identificação e limites de transferência / Identification and transfer limits

A identificação passou em [5.184 casos](../validation/zte-tpd-identify.json) e os limites de leitura e escrita em [27.648 casos](../validation/zte-tpd-rw-size.json). Foram comparados modos de firmware, respostas curtas, capacidade, erros e travas. O [relatório](../validation/zte-tpd-trial.json) reúne 325.442 verificações offline. A comparação normalizada encontrou 107 de 359 nomes iguais e 252 diferentes. Restam 370 diagnósticos em 56 arquivos. [Duas compilações](../validation/zte-tpd-reproducibility.json) coincidem. Sem instalação.

Identification passed 5,184 cases and read/write limits passed 27,648 cases. Firmware modes, short responses, capacity, errors and locks were compared. The report contains 325,442 offline checks. Normalized comparison matched 107 of 359 names, with 252 different. 370 diagnostics remain in 56 files. Two builds matched. No installation.

## Consultas de informações / Information queries

As consultas de aplicativo, bootloader e recursos passaram em [6.912 casos](../validation/zte-tpd-app-info.json) e [10.368 casos](../validation/zte-tpd-info-queries.json). A revisão corrigiu as mensagens de desequilíbrio de trava conforme o original e usou leituras de 16 bits sem exigir alinhamento. Os testes cobrem resposta curta, capacidade insuficiente, CFI e travas. A [referência Synaptics](../references/nx809j-zte-tpd/reviewed/nx809j-tcm-source-review-20261231.json) registra revisão, licença, hashes e diferenças de API. O [relatório](../validation/zte-tpd-trial.json) reúne 292.610 verificações offline. São 110 de 359 nomes normalizados iguais e 249 diferentes. Restam 370 diagnósticos em 56 arquivos. Duas compilações coincidem. Sem instalação.

Application, bootloader and feature queries passed 6,912 and 10,368 cases. The revision corrected lock-balance logs against stock and used unaligned-safe 16-bit reads. Tests cover short responses, insufficient capacity, CFI and locks. The Synaptics reference records its revision, license, hashes and API differences. The report contains 292,610 offline checks. Normalized comparison matched 110 of 359 stock names, with 249 different. 370 diagnostics remain in 56 files. Two builds matched. No installation.


## Identificadores de firmware e dispositivo / Firmware and device IDs

A busca do identificador de dispositivo passou em [280 casos](../validation/zte-tpd-device-id.json). O fluxo de identificação passou em [17.280 casos](../validation/zte-tpd-build-id.json), com resultados independentes de comparação, alocação e transporte. O [relatório](../validation/zte-tpd-trial.json) reúne 275.330 verificações offline. São 111 de 359 nomes normalizados iguais e 248 diferentes. Restam 370 diagnósticos em 56 arquivos. Duas compilações coincidem. Sem instalação.

Device ID searching passed 280 cases. The identification workflow passed 17,280 cases with independent comparison, allocation and transport outcomes. The report contains 275,330 offline checks. Normalized comparison matched 111 of 359 stock names, with 248 different. 370 diagnostics remain in 56 files. Two builds matched. No installation.


## Identificação e leitura prevista / Identification and predicted reading

A comparação do ID de configuração passou em [120 casos](../validation/zte-tpd-config-id.json) e seu fluxo em [2.304 casos](../validation/zte-tpd-config-flow.json). Leitura prevista e modo de carregador passaram em [256 casos](../validation/zte-tpd-predict-charger.json). Os testes simulam transporte, resultados de alocação e mensagens. O [relatório](../validation/zte-tpd-trial.json) reúne 257.770 verificações offline. A comparação normalizada encontrou 111 de 359 nomes iguais e 248 diferentes. Restam 374 diagnósticos em 57 arquivos. Duas compilações coincidem. Sem instalação.

Configuration ID comparison passed 120 cases and its workflow passed 2,304 cases. Predicted reading and charger mode passed 256 cases. Tests mock transport, allocation results and logs. The report contains 257,770 offline checks. Normalized comparison matched 111 of 359 stock names, with 248 different. 374 diagnostics remain in 57 files. Two builds matched. No installation.


## Limites e partições / Bounds and partitions

Quatro comparações de limites passaram em [1.728 casos ARM64](../validation/zte-tpd-bounds.json), cobrindo valores com e sem sinal e entradas desalinhadas. A [tabela de partições](../validation/zte-tpd-partition-names.json) passou em 33 casos, incluindo IDs inválidos. A comparação da tabela resolve os ponteiros ELF e verifica as strings. O comparador de funções ainda pode distinguir a tabela nomeada da tabela original. O [relatório completo](../validation/zte-tpd-trial.json) reúne 255.090 verificações offline. São 110 de 359 nomes originais normalizados iguais e 249 diferentes. Restam 376 diagnósticos em 58 arquivos. Duas compilações coincidem. Sem instalação.

Four bound comparisons passed 1,728 ARM64 cases covering signed and unsigned values and unaligned inputs. The partition table passed 33 cases, including invalid IDs. The table test resolves ELF pointers and checks the strings. The function comparator can still distinguish the named table from the original table. The full report contains 255,090 offline checks. Normalized comparison matched 110 of 359 stock names, with 249 different. 376 diagnostics remain in 58 files. Two builds matched. No installation.


## Encerramento de comando / Command termination

O encerramento agora verifica o ponteiro e chama o callback tipado. A [comparação ARM64](../validation/zte-tpd-clear-command.json) passou em 8 casos de ponteiro, callback e CFI. O [relatório](../validation/zte-tpd-trial.json) reúne 253.329 verificações offline. A comparação normalizada encontrou 106 de 359 nomes originais iguais e 253 diferentes. Restam 376 diagnósticos em 58 arquivos. Duas compilações coincidem. Sem instalação.

Termination now checks the pointer and calls the typed callback. ARM64 comparison passed 8 pointer, callback and CFI cases. The report contains 253,329 offline checks. Normalized comparison matched 106 of 359 stock names, with 253 different. 376 diagnostics remain in 58 files. Two builds matched. No installation.


## Configuração dos relatórios de toque / Touch report configuration

A rotina valida o modo e o tamanho, aloca um buffer zerado, copia os dados e envia o comando 38. A cópia interna não pode falhar por tamanho ou ponteiro após essas verificações e a alocação bem-sucedida. A [comparação ARM64](../validation/zte-tpd-set-touch-report.json) passou em 10.370 casos simulados, incluindo preenchimento com zeros, falhas de alocação, comando, limpeza e CFI. O [relatório completo](../validation/zte-tpd-trial.json) reúne 253.321 verificações offline. A compilação rigorosa registra 376 diagnósticos em 58 arquivos. Duas compilações coincidem. Sem instalação.

O [comparador de funções](../validation/zte-tpd-functions.json) encontrou 105 de 359 nomes originais com corpos e referências normalizados iguais. Outros 254 nomes diferem. Há 152 nomes adicionais na candidata. O [teste do comparador](../validation/zte-tpd-function-comparator-test.json) detectou uma instrução alterada em uma cópia temporária. A comparação não cobre todo o conteúdo dos dados, a ABI ou o hardware.

The routine checks mode and size, allocates a zeroed buffer, copies the data and sends command 38. The internal copy cannot fail its pointer or size checks after these checks and successful allocation. ARM64 comparison passed 10,370 simulated cases, including zero padding, allocation and command failures, cleanup and CFI. The full report contains 253,321 offline checks. The strict build reports 376 diagnostics in 58 files. Two builds matched. No installation.

The function comparison found 105 of 359 stock names with matching normalized bodies and references. Another 254 names differ. The candidate has 152 additional names. The comparator test detected an instruction changed in a temporary copy. The comparison does not cover all data contents, ABI or hardware.

## Rotação da tela / Display rotation

A sequência de três comandos passou em [1.000 casos ARM64](../validation/zte-tpd-display-rotation.json), incluindo falhas em cada etapa e leitura com ponteiro nulo. O original lê o campo antes de verificar o ponteiro. A candidata preserva essa ordem e a falha foi observada apenas na simulação. O [relatório completo](../validation/zte-tpd-trial.json) reúne 242.951 verificações offline. A compilação rigorosa registra 381 diagnósticos em 59 arquivos. Duas compilações coincidem. Sem instalação.

The three-command sequence passed 1,000 ARM64 cases, including failures at each step and a null-pointer read. Stock reads the field before checking the pointer. The candidate preserves that order, with the fault observed only in simulation. The full report contains 242,951 offline checks. The strict build reports 381 diagnostics in 59 files. Two builds matched. No installation.

## Níveis de toque / Touch levels

As rotinas de acompanhamento, sensibilidade e estabilidade usam campos com offsets conferidos em compilação. A [comparação ARM64](../validation/zte-tpd-touch-levels.json) passou em 2.592 casos com valores extremos, composição dos campos, falhas e mensagens simuladas. O [relatório completo](../validation/zte-tpd-trial.json) reúne 241.951 verificações offline. A [compilação rigorosa](../validation/zte-tpd-strict.json) registra 384 diagnósticos em 60 arquivos. Duas compilações coincidem. O driver continua parcial e não foi instalado.

The follow-hand, sensitivity and stability routines use fields with compile-time offset checks. ARM64 comparison passed 2,592 cases covering boundary values, packed fields, failures and mocked logging. The full report contains 241,951 offline checks. The strict build reports 384 diagnostics in 60 files. Two builds matched. The driver remains partial and was not installed.

## Modo de jogo e frequência de toque / Game mode and touch report rate

As duas rotinas agora usam estruturas tipadas e preservam a sequência de comandos e mensagens. O [modo de jogo](../validation/zte-tpd-play-game.json) passou em 432 casos ARM64 e a [frequência](../validation/zte-tpd-report-rate.json) em 360. Foram comparados valores inválidos, falhas de comando e registros simulados. As frequências nos registros são os rótulos do original e não medições físicas. O [relatório completo](../validation/zte-tpd-trial.json) reúne 239.359 verificações offline. A [compilação rigorosa](../validation/zte-tpd-strict.json) registra 399 diagnósticos em 63 arquivos. Duas compilações coincidem. Sem instalação.

Both routines use typed structures and preserve command and log sequences. Game mode passed 432 ARM64 cases and report rate passed 360, including invalid values and mocked command failures. Frequency labels come from stock logs and have no physical measurement. The full report contains 239,359 offline checks. The strict build reports 399 diagnostics in 63 files. Two builds matched. No installation.

## Configuração dinâmica / Dynamic configuration

A leitura e a escrita usam o comando tipado e bytes explícitos na resposta. A [comparação ARM64](../validation/zte-tpd-dynamic-config.json) passou em 3.892 casos simulados de transporte, tamanho de resposta, mensagens e CFI. A [referência pública](../references/nx809j-zte-tpd/reviewed/nx809j-dynamic-source.json) confirma os comandos e a ordem dos bytes. Sua API e o tratamento de resposta curta diferem do original. Nenhum código foi importado dessa referência. O [relatório completo](../validation/zte-tpd-trial.json) reúne 238.567 verificações offline. A compilação rigorosa ainda registra 405 diagnósticos em 65 arquivos. Duas compilações coincidem. Sem instalação.

Typed reads and writes use explicit response bytes. ARM64 comparison passed 3,892 simulated cases covering transport, response size, logging and CFI. The public reference confirms command IDs and byte order. Its API and short-response handling differ from stock. No code was imported from it. The full report contains 238,567 offline checks. The strict build still reports 405 diagnostics in 65 files. Two builds matched. No installation.

## Escrita de configuração estática / Static configuration write

A escrita tipada confere o modo, o tamanho e o atraso antes de enviar o comando. A [comparação ARM64](../validation/zte-tpd-set-static-config.json) passou em 1.442 casos com transporte e mensagens simulados, incluindo falhas e rejeição de callback com CFI inválido. A [validação completa](../validation/zte-tpd-trial.json) reúne 234.675 verificações offline. A [compilação rigorosa](../validation/zte-tpd-strict.json) ainda registra 405 diagnósticos em 65 arquivos. As [duas compilações](../validation/zte-tpd-reproducibility.json) coincidem. O driver continua parcial e não foi instalado.

The typed write checks mode, size and delay before sending the command. ARM64 comparison passed 1,442 cases with mocked transport and logging, including failures and invalid CFI callbacks. The full validation contains 234,675 offline checks. The strict build still reports 405 diagnostics in 65 files. Both builds matched. The driver remains partial and was not installed.

## Leitura de configuração estática / Static configuration read

A leitura usa estruturas tipadas para o comando, a resposta e as travas. A [comparação ARM64](../validation/zte-tpd-static-config.json) passou em 34.994 casos, incluindo erros de transporte, limites, mensagens e rejeição de callback com CFI inválido. O [relatório completo](../validation/zte-tpd-trial.json) reúne 233.233 verificações offline. A [compilação rigorosa](../validation/zte-tpd-strict.json) registra 405 diagnósticos em 65 arquivos. A saída agora é sincronizada e conferida com os totais do compilador. A contagem anterior de 404 omitiu pelo menos uma linha misturada na saída paralela. As [duas compilações](../validation/zte-tpd-reproducibility.json) coincidem. O driver continua parcial e não foi instalado.

The typed read covers the command, response and locks. ARM64 comparisons passed 34,994 cases, including transport errors, bounds, logging and rejection of an invalid CFI callback. The full report contains 233,233 offline checks. The strict build reports 405 diagnostics in 65 files. Output is now synchronized and checked against compiler summaries. The previous count of 404 omitted at least one interleaved line. Both builds matched. The driver remains partial and was not installed.

## Travas de buffers / Buffer locks

A trava e as duas cópias de desbloqueio agora usam a estrutura tipada. Os testes ARM64 passaram em 1.024 casos por rotina, cobrindo os 256 valores do contador e as chamadas de mutex e diagnóstico simuladas. [Trava](../validation/zte-tpd-buffer-lock.json) · [Desbloqueio](../validation/zte-tpd-buffer-unlock.json) · [Segunda cópia](../validation/zte-tpd-buffer-unlock-second.json).

O ensaio anterior reunia 198.239 verificações offline e registrava 404 diagnósticos em 65 arquivos antes da sincronização da saída. O driver continua parcial e não foi instalado.

The typed lock and two unlock copies passed 1,024 ARM64 cases each, covering all 256 depth values and mocked mutex and logging calls. The previous trial contained 198,239 offline checks and reported 404 diagnostics in 65 files before output synchronization. The driver remains partial and was not installed.

## Alocação anterior / Previous allocation

As versões de tamanho variável e de 16 bytes agora usam uma rotina tipada. Os testes ARM64 passaram em [1.776](../validation/zte-tpd-buffer-alloc.json) e [1.944](../validation/zte-tpd-buffer-alloc-fixed.json) casos, incluindo falhas, reutilização e limpeza de memória. O ensaio anterior reunia 195.167 verificações offline e registrava 404 diagnósticos em 66 arquivos. O driver continua parcial e não foi instalado.

The variable-size and fixed 16-byte versions now share typed allocation logic. ARM64 tests passed 1,776 and 1,944 cases, including failures, reuse and clearing. The previous trial contained 195,167 offline checks and reported 404 diagnostics in 66 files. The driver remains partial and was not installed.

## Atualização anterior do buffer / Previous buffer update

As cinco cópias de syna_tcm_buf_copy agora usam a estrutura tipada. Cada uma passou em 28.416 comparações ARM64, incluindo ordem das travas, alocação, operações de memória e mensagens de erro. As três cópias antigas são usadas por testes de produção e seus chamadores ignoram o retorno. Nelas, a comparação cobre os efeitos observáveis, sem comparar o retorno. [Cópia 1](../validation/zte-tpd-buffer-copy.json) · [Cópia 2](../validation/zte-tpd-buffer-copy-second.json) · [Cópias antigas](../validation/zte-tpd-buffer-copy-legacy.json) · [0](../validation/zte-tpd-buffer-copy-legacy-zero.json) · [1](../validation/zte-tpd-buffer-copy-legacy-one.json).

O ensaio anterior reunia 191.447 verificações offline. A compilação rigorosa registrava 421 diagnósticos em 68 arquivos, antes 445 em 71. As [duas compilações](../validation/zte-tpd-reproducibility.json) produziram bytes idênticos. O driver continua parcial e não foi instalado.

The five copies of syna_tcm_buf_copy now use the typed structure. Each passed 28,416 ARM64 comparisons covering lock order, allocation, memory operations and error messages. The three legacy copies serve production tests whose callers ignore the return value. Their comparisons cover side effects without comparing the return value.

The previous trial contained 191,447 offline checks. Its strict build reported 421 diagnostics in 68 files, down from 445 in 71. Both builds produced identical bytes. The driver remains partial and was not installed.

A [referência Synaptics do Google](../references/nx809j-zte-tpd/reviewed/buffer-copy-source.json) foi consultada para alocação e cópia. A variante difere do NX809J e nenhum código foi copiado. / The Google Synaptics reference was reviewed for allocation and copying. It is a different variant and no code was copied.

## Leitura e escrita brutas do dispositivo

As rotinas `syna_cdev_ioctl_raw_read` e `syna_cdev_ioctl_raw_write` agora usam o tipo dos callbacks de transporte e o mutex no deslocamento `0x348`. O buffer compartilhado continua usando o armazenamento existente dos outros ioctls. A alocação preserva as flags do original, incluindo a inicialização com zeros.

A [comparação de leitura](../validation/zte-tpd-raw-read.json) passou em 9.216/9.216 casos. A [escrita](../validation/zte-tpd-raw-write.json) passou em 13.824/13.824, incluindo cópias parciais e retornos positivos e negativos do transporte. Ela compara retorno, ordem das travas, alocação, liberação, callback e cópia para o usuário com serviços simulados. As duas [compilações](../validation/zte-tpd-reproducibility.json) produziram o mesmo ELF após a correção. O ensaio anterior reunia 49.367 verificações. A compilação rigorosa anterior apresentava 452 diagnósticos em 72 arquivos, antes 459 em 73. O touchscreen segue parcial e não foi instalado.

A fonte [Synaptics do Google](../references/nx809j-zte-tpd/reviewed/raw-read-source.json) foi consultada para o ciclo de vida do buffer. A variante tem diferenças e nenhum código foi copiado dela. A referência de comportamento é o ELF original do NX809J. O [arquivo consultado](../references/nx809j-zte-tpd/reviewed/google-syna-tcm2-cdev.c) mantém a licença e os avisos de origem.

## Raw device reads and writes

The raw-read and raw-write ioctls now use typed transport callbacks and the mutex at offset `0x348`. It retains the shared storage used by the other ioctls and the original allocation flags, including zero initialization.

The [read comparison](../validation/zte-tpd-raw-read.json) passed 9,216/9,216 cases. The [write comparison](../validation/zte-tpd-raw-write.json) passed 13,824/13,824, including partial copies and positive and negative transport results. Both use mocked services. It covers return values, locking, allocation, freeing, callbacks and user copies. The [two builds](../validation/zte-tpd-reproducibility.json) produced identical ELF files after the correction. The previous trial contained 49,367 checks. The previous strict build reported 452 diagnostics in 72 files, down from 459 in 73. The touchscreen remains partial and was not installed.

The [Google Synaptics source](../references/nx809j-zte-tpd/reviewed/raw-read-source.json) was reviewed for buffer lifecycle. It is a different variant and no code was copied from it. The NX809J stock ELF is the behavioral reference.

[Português](#português) · [English](#english) · [Código / Code](../drivers/zte_tpd/) · [Fontes / Sources](../references/nx809j-zte-tpd/SOURCE.md) · [Auditoria / Audit](../validation/zte-tpd-trial.json)

## Português

**Parcial, sem autorização de instalação.** O [registro de leitura](../references/nx809j-zte-tpd/device.json) identificou o módulo original ativo no telefone. O SHA-256 do arquivo instalado e o Build ID do módulo em execução coincidem com a referência usada nos testes. Não houve instalação, assinatura do candidato, escrita em partição ou reinicialização. O candidato não deve ser usado no aparelho neste estágio.

### O que estava errado

1. **Memória do dispositivo.** A reconstrução misturava duas versões da estrutura central. Alocava 3.664 bytes mesmo acessando campos até o deslocamento 0x1000. A versão corrigida aloca 4.104 bytes e verifica tamanho e posições na compilação. O mutex de relatório saiu da região dos contadores ZLOG, de 0xad8 para 0xc90. O ponteiro Synaptics saiu de 0xc00 para 0xdb8. O [mapa intermediário](../references/nx809j-zte-tpd/layout-migration.json) documenta a conferência de 172 acessos e 38 atribuições de callbacks. Os identificadores de tipo KCFI dessas 38 funções coincidem com os do original.
2. **Dez contatos.** A limpeza escrevia em variáveis separadas dos registros reais. A entrega adiada da liberação usava dez ponteiros independentes inicialmente nulos. Agora as duas rotinas de limpeza e as dez de liberação usam a mesma tabela. Cada registro tem 136 bytes e guarda o dispositivo de entrada em 0x80. Uma liberação com índice inválido retorna sem acessar a tabela. Esse tratamento defensivo difere do caminho de interrupção do original.
3. **Versões dos símbolos.** As cinco funções públicas voltaram a ser exportadas. O [ensaio com os mesmos fontes](../validation/zte-tpd-type-trace.json) isolou os dois CRCs pendentes. As definições de SPI, painel e outros subsistemas tornavam tipos adicionais visíveis ao compilador do algoritmo de toque. As assinaturas textuais permaneceram iguais e o número de registros de tipos por função caiu de 576 para 526. O Kbuild gerou os CRCs das exportações a partir de DWARF. Retiramos os cinco símbolos próprios da tabela de entrada.
4. **Carregamento.** O código antigo chamava um ponteiro de função sem os argumentos esperados e sempre gravava zero. O observador agora consulta o estado da bateria pela API do Linux. Quando a bateria está carregando ou cheia, o touchscreen ativa a compensação de ruído. A alteração não controla potência de carga. A implementação libera a referência e desfaz o registro antes de destruir a fila. O candidato usa [três importações adicionais](../references/nx809j-zte-tpd/power-imports.json). Seus CRCs apareceram em seis, seis e três módulos, respectivamente para leitura, liberação e remoção de notificações.
5. **Inicialização e encerramento.** O código usa inicialização do kernel para mutexes, trabalhos e temporizadores. A falha de criação da segunda fila agora libera a primeira. As rotinas de encerramento cancelam os trabalhos antes de destruir as filas. A integração completa com o ciclo de vida físico ainda requer revisão.

| Exportação | CRC gerado e original | Classe |
|---|---|---|
| `tpd_touch_press` | `0x7f055298` | GPL |
| `tpd_touch_release` | `0x3c3943d1` | GPL |
| `tpd_clean_all_event` | `0xd272d446` | GPL |
| `ufp_notifier_cb` | `0xc10db7d3` | comum / ordinary |
| `ufp_report_lcd_state` | `0xd272d446` | comum / ordinary |

6. **Transporte SPI.** A interface de 400 bytes agora contém os cinco callbacks e os valores iniciais do original. A inicialização lê as propriedades da árvore de dispositivos, configura SPI e libera recursos nas falhas. A leitura e a escrita usam a mesma rotina tipada de transferência. O tratamento de entradas inválidas e a liberação de recursos foram reforçados. O [registro do aparelho](../references/nx809j-zte-tpd/spi-device-tree.json) foi obtido por leitura de `spi19.0`.

7. **TouchComm v1.** A leitura e a escrita agora passam o dispositivo, o buffer e o tamanho aos callbacks SPI. Os limites de leitura e escrita seguem as posições do módulo original. As chamadas de duplicação e despacho de relatórios usam assinaturas tipadas compatíveis com KCFI. Os ensaios abaixo cobrem mensagens simuladas e caminhos de erro.

8. **Controle e reinício.** Os caminhos selecionados de ioctl agora chamam os callbacks tipados de interrupção, reinicialização e limites. A rotina de reinício do controlador usa as assinaturas originais para envio do comando, verificação dos limites e notificação após o reinício. O envio de comandos usa o tipo declarado do callback de transporte para preservar a verificação KCFI. A fila de relatórios agora desativa a interrupção pelo callback tipado da plataforma. A desconexão usa os tipos de energia e IRQ da interface.

### Inicialização do dispositivo

A passagem de temporizações em `syna_dev_probe` usava variáveis locais separadas como se fossem uma estrutura contígua. A compilação não preservava essa disposição. Agora os valores são copiados para uma estrutura `tcm_timings` real. Em 11 cenários com serviços simulados, a comparação com o original passou de [5/11](../validation/zte-tpd-dev-probe-before.json) para [11/11](../validation/zte-tpd-dev-probe.json). O teste compara os argumentos de temporização, a sequência de chamadas e o retorno. Ainda não verifica o hardware.

### Suspensão e retomada

Os callbacks de IRQ e reset agora usam os tipos da interface de hardware. As rotinas de energia do sistema usam a conclusão do kernel para sinalizar a retomada. A [comparação ARM64](../validation/zte-tpd-power.json) passou em 138/138 cenários com serviços simulados, incluindo leituras de evento e falhas de firmware. Na [candidata anterior](../validation/zte-tpd-power-before.json), 104/138 passaram e a chamada de IRQ interrompeu a emulação. Os hashes dos dois builds constam nos relatórios. Suspensão e retomada físicas continuam pendentes.

### Testes e limitações

| Ensaio ARM64 | Resultado | O que foi observado |
|---|---:|---|
| [Limpeza](../validation/zte-tpd-resets.json) | 8/8 | [Antes, 0/8](../validation/zte-tpd-resets-before.json). Compara escritas, campos preservados e limites da tabela. |
| [Liberação adiada](../validation/zte-tpd-workers.json) | 10/10 | [Antes, 0/10](../validation/zte-tpd-workers-before.json). Confere índice e ponteiro para cada contato. |
| [Toque na borda](../validation/zte-tpd-edge.json) | 200/200 | Inclui 180 pares, o último dedo e a ausência de contato. Confere trava, eventos, sincronização e estado final. |
| [Sequências](../validation/zte-tpd-gestures.json) | 281/281 | Compara eventos e memória após cada passo. Inclui arraste, bordas, cantos, quatro rotações, dois dedos e dez dedos. A pressão é um caso sintético. |
| [Observador de carga](../validation/zte-tpd-charger.json) | 182/182 | Só o candidato, com um modelo de comportamento. Inclui 168 combinações de estado e 14 verificações de registro, falha e encerramento. |
| [Filas de trabalho](../validation/zte-tpd-queues.json) | 3/3 | Só o candidato. Simula falhas nas duas alocações e verifica as 16 funções agendadas, cancelamento e encerramento repetido. |
| [Estrutura SPI](../validation/zte-tpd-spi-layout.json) | 13/13 | Compara tamanho, valores iniciais, relocações e tipos dos cinco callbacks nos ELF. |
| [Potência SPI](../validation/zte-tpd-spi-power.json) | 36/36 | Compara sequências de reguladores, GPIO e atrasos em serviços simulados. |
| [Inicialização SPI](../validation/zte-tpd-spi-probe.json) | 10/10 | Só o candidato. Usa a árvore registrada, dados sintéticos e falhas de recursos. |
| [Transferências SPI](../validation/zte-tpd-spi-transfer.json) | 48/48 | Compara mensagens, dados e retorno com sucesso e falhas simuladas de alocação e barramento. |
| [Leitura v1](../validation/zte-tpd-v1-read.json) | 11/11 | Confere limites, erros e marcador com transporte simulado. |
| [Escrita v1](../validation/zte-tpd-v1-write.json) | 180/180 | Compara fragmentação, CRC, interrupções, espera e falhas de escrita. |
| [Mensagens v1](../validation/zte-tpd-v1-read-message.json) | 720/720 | Compara cabeçalhos, continuação, callbacks, leitura prevista, CRC e falhas de leitura. |
| [Limites v1](../validation/zte-tpd-v1-limits.json) | 1.728/1.728 | Compara configuração de limites e valores de identificação. [Antes da correção](../validation/zte-tpd-v1-limits-before.json), 21 casos divergiam. |
| [Ioctls](../validation/zte-tpd-ioctls.json) | 44/44 | Compara interrupções, reinicialização e configuração de limites com cópias de usuário simuladas. |
| [Reinício TouchComm](../validation/zte-tpd-tcm-reset.json) | 768/768 | Compara espera, comando e callbacks de verificação e notificação. |
| [Comandos TouchComm](../validation/zte-tpd-tcm-command.json) | 2.304/2.304 | Compara espera, retorno, código e seleção de buffer com transporte e cópia simulados. |
| [Fila de relatórios](../validation/zte-tpd-reports.json) | 17.712/17.712 | Compara enquadramento, fila, falhas de alocação e IRQ. [Antes](../validation/zte-tpd-reports-before.json), o callback interrompia a emulação na verificação de tipo. |
| [Inicialização do dispositivo](../validation/zte-tpd-dev-probe.json) | 11/11 | Compara temporizações, chamadas e retornos com serviços simulados. |
| [Energia](../validation/zte-tpd-power.json) | 138/138 | Compara suspensão, retomada, IRQ e caminhos de erro simulados. |
| [Desconexão](../validation/zte-tpd-disconnect.json) | 1.920/1.920 | Compara energia, IRQ e liberação. Verifica também a limpeza adicional da fila e do observador de carga. [Antes](../validation/zte-tpd-disconnect-before.json), os callbacks falhavam na verificação de tipo. |

As 499 comparações de toque executam trechos dos dois arquivos ARM64 no Unicorn. Os testes usam serviços simulados e as faixas 0–12159 em X, 0–26879 em Y e 0–9 para os contatos. Os 36 ensaios de potência e 48 de transferência também comparam os dois módulos em ARM64. Os 182 testes da bateria, 3 de filas e 10 de inicialização usam apenas o candidato. Os 911 ensaios adicionais do TouchComm v1 e as 1.728 combinações de limites comparam os dois módulos com transporte simulado. Outros 812 ensaios comparam os caminhos selecionados de ioctl e reinício. Os 2.304 casos de comando verificam a seleção de buffer com a cópia simulada. Os 17.712 casos da fila usam serviços de memória e interrupção simulados. Outros 1.920 casos verificam a desconexão, com serviços de limpeza simulados. Os 13 critérios de layout são verificações estáticas dos ELF. O resultado não mede latência, taxa de amostragem, precisão física, consumo ou estabilidade. Os controles negativos identificam versões anteriores por hash, incluindo a correção dos limites de transferência.

### O que ainda impede a instalação

- A [compilação rigorosa](../validation/zte-tpd-strict.json) registrou **452 diagnósticos em 72 arquivos**. A [primeira medição](../validation/zte-tpd-strict-before.json) tinha 782 em 120. As localizações seguem a ordem arquivo, linha, coluna e categoria. O Makefile histórico desativa avisos durante a compilação de diagnóstico. As verificações rigorosas voltam a ativar dez categorias. O total de diagnósticos pode mudar quando erros anteriores deixam de ocultar outros.
- Entre 353 nomes únicos compartilhados, 121 corpos têm os mesmos bytes antes das relocações. As duas funções principais de pressionar e soltar ainda diferem. Essa contagem não representa porcentagem de conclusão.
- As 153 versões importadas do original coincidem, com as três dependências extras documentadas. Os valores de importação dependem da tabela de diagnóstico. Ainda faltam o `Module.symvers` completo e o `vmlinux` para BTF. O prefixo de `vermagic` também difere. As duas [compilações locais](../validation/zte-tpd-reproducibility.json) usaram Android Clang 19, revisão 12833971, sobre uma árvore preparada com Clang 18.
- A prioridade seguinte é conferir os demais campos e a limpeza de `syna_dev_probe`, os caminhos de interrupção e os tipos de ponteiros ainda pendentes. O arquivo `globals.c` ainda contém 753 ocorrências do texto provisório `zte_tpd_log`. É preciso distinguir mensagens de diagnóstico de nomes usados para acessar recursos. Depois vêm testes de erros e concorrência na inicialização, suspensão, retomada e remoção. Qualquer ensaio físico depende de autorização específica.

### Fila de revisão / Review queue

[Lista completa por arquivo e linha / Complete file and line list](../validation/zte-tpd-strict.json)

| Arquivo / File | Diagnósticos / Diagnostics |
|---|---:|
| [syna_cdev_ioctls.c](../drivers/zte_tpd/syna_cdev_ioctls.c) | 40 |
| [syna_tcm_v1_read_message.c](../drivers/zte_tpd/syna_tcm_v1_read_message.c) | 35 |
| [syna_dev_probe.c](../drivers/zte_tpd/syna_dev_probe.c) | 30 |
| [syna_cdev_process_reports.c](../drivers/zte_tpd/syna_cdev_process_reports.c) | 19 |
| [syna_tcm_read_flash_area.c](../drivers/zte_tpd/syna_tcm_read_flash_area.c) | 18 |
| [syna_tcm_update_flash_block.c](../drivers/zte_tpd/syna_tcm_update_flash_block.c) | 16 |
| [syna_tcm_read_flash_boot_cs_config.c](../drivers/zte_tpd/syna_tcm_read_flash_boot_cs_config.c) | 15 |
| [syna_tcm_v1_detect.c](../drivers/zte_tpd/syna_tcm_v1_detect.c) | 14 |

## English

The suspend and resume callbacks now use the hardware interface types for IRQ and reset. System power callbacks use kernel completions. The [ARM64 comparison](../validation/zte-tpd-power.json) passed 138/138 mocked scenarios including event reads and firmware errors. The [previous build](../validation/zte-tpd-power-before.json) passed 104/138 and stopped at the IRQ callback during emulation. Physical suspend and resume remain untested.

The device probe previously treated separate local variables as a contiguous timing structure. The compiler did not preserve that layout. A real `tcm_timings` object now carries the values. The mocked ARM64 comparison improved from [5/11](../validation/zte-tpd-dev-probe-before.json) to [11/11](../validation/zte-tpd-dev-probe.json). It covers timing arguments, call sequences and return values. Hardware remains untested.

**Partial reconstruction. The original touchscreen module remains live.** Its running Build ID and installed file hash match the test reference. The candidate is unsigned and has not been installed. There were no partition writes or reboots.

The old 3,664-byte allocation mixed two device layouts. The corrected 4,104-byte layout separates the report mutex from ZLOG counters and moves the Synaptics pointer away from the probe status. Both resets and all ten delayed callbacks now use the actual 136-byte contact records. An invalid release ID returns early. Separating the input algorithm from unrelated driver headers resolved both remaining generated export CRCs without supplying export versions. All five export classes, CRCs and type prefixes match. The 38 registered callback prefixes also match.

The new battery observer uses Linux power supply APIs for a balanced reference and notification cleanup. The marker tracks charging and full states for touch noise compensation. It does not change charging power. Three additional imported versions were checked against other device modules. The workqueue setup now handles allocation failure and teardown cancels pending work.

TouchComm v1 reads and writes now pass the transport arguments. The read limits and callback types were corrected against the stock module. Another 911 emulated cases compare v1 reads, writes and message processing, including CRC, interrupt handling and simulated errors. The 1,728 transfer-limit cases also compare both modules. The earlier build differed in 21 cases. Another 812 cases compare selected ioctl and controller reset paths with simulated user copies and callbacks.

The first four suites compare both ARM64 modules in 499 cases. SPI tests compare 36 power sequences and 48 transfers, check 13 ELF layout criteria and run 10 candidate-only probe cases. Candidate-only suites also check 182 battery observer cases and three workqueue lifecycles. These are simulated checks. They cannot establish hardware latency, stability or compatibility. The diagnostic build uses a partial symbol table. BTF is unavailable and vermagic prefixes differ. Of 353 shared unique function names, 121 have equal raw bytes before relocation. This is not a completion percentage.

The stricter build still reports **462 diagnostics in 74 files**. The report FIFO uses the typed platform IRQ callback. Another 17,712 cases compare framing, queue behavior, allocation failures and IRQ handling with simulated services. The command dispatcher now uses the typed transport callback. Another 2,304 cases compare timing, status and response buffer selection with simulated transport and copy. Another 1,920 cases check disconnect power and IRQ callbacks and the additional queue and charger cleanup. Next steps include remaining probe fields and cleanup, IRQ handlers, placeholder data and concurrency. SPI tests use mocked kernel services and do not establish hardware compatibility. Keep the original installed.

## Reprodução / Reproduction

Use a prepared NX809J ARM64 kernel tree, Android Clang, kmod, Python 3.12, pyelftools 0.33 and Unicorn 2.1.2. Set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS` (diagnostic table), `STOCK` (original zte_tpd.ko), `MODDIR` (collected modules) and `OUT` (a new path). The last check is expected to exit with a failure while issues remain. The scripts do not access a device.

```bash
export TEST_PYTHON=python3.12
"$TEST_PYTHON" tools/verify_zte_tpd_imports.py --modules "$MODDIR"
bash tools/build_zte_tpd_partial.sh
"$TEST_PYTHON" tools/trace_zte_tpd_types.py --stock "$STOCK" --build "$OUT" --out "$OUT-types"
"$TEST_PYTHON" tools/check_zte_tpd_strict.py --build "$OUT" --out "$OUT-strict"
```

### Ambiente de reprodução no NVMe / NVMe reproduction environment

O teste em `testes-offline/zte-tpd-power-nvme-20261231` usou o kernel preparado em `testes-offline/execucao-otWKhQ/kernel-out` e a tabela diagnóstica `NX809J-apoio-compilacao/recuperacao-e-compilacoes/zte-tpd-diagnostic-providers-20261231.symvers`. A tabela foi preservada do build diagnóstico anterior e contém versões de provedores ajustadas para este ensaio. Ela não substitui o Module.symvers completo do kernel. O módulo original é o de `verified-stock-union-20261230/zte_tpd.ko`. O compilador e as bibliotecas Python estão em `NX809J-apoio-compilacao`.

The NVMe build used the prepared kernel and diagnostic symbol table listed above. The table was retained from the previous diagnostic build and contains provider versions adjusted for this test. It is not the complete kernel Module.symvers.

SHA-256 da tabela diagnóstica / Diagnostic table SHA-256

`a2b130c9f29dace4c5420196a0f23a542ea6ebe9a0755db489ceafaf1ffa8e70`

## Configurações de gestos e sono / Gesture and sleep settings

A [comparação ARM64](../validation/zte-tpd-gesture-settings.json) passou em 648 cenários de oito rotinas. Foram comparados os campos do controlador, o retorno e os dois estados globais de sono. Os cenários incluem valores negativos, zero, positivos, estados de inicialização e ausência do controlador na rotina que aceita esse caso. Os logs foram ignorados. Não houve teste físico. A [auditoria](../validation/zte-tpd-offline-audit.json) soma 644.369 verificações em 131 suítes e mantém a instalação desaconselhada. A equivalência integral continua pendente.

The ARM64 comparison passed 648 scenarios across eight routines. Controller fields, return values and two global sleep states were compared. Cases cover negative, zero and positive values, initialization states and a missing controller for the routine that handles it. Logs were ignored. No physical test occurred. The audit totals 644,369 checks across 131 suites and does not approve installation. Full equivalence remains pending.

~~~sh
python3 tools/test_zte_tpd_gesture_settings.py --stock "$STOCK" --candidate "$CANDIDATE"
~~~

A [abertura e o estado da tela](../validation/zte-tpd-open-settings.json) coincidiram em 60 cenários ARM64. A comparação cobre o ajuste de dados privados na abertura, o encerramento, a flag de reinício da tela e o nome do painel. Logs foram ignorados. A auditoria totaliza 644.429 verificações em 132 suítes. Sem instalação. / File ownership adjustment, release, display reset flag and panel name matched in 60 emulated scenarios. Logs were ignored.

As [rotinas de configuração](../validation/zte-tpd-level-wrappers.json) de acompanhamento, estabilidade, taxa, sensibilidade e rotação coincidiram em 4.320 cenários ARM64. A comparação inclui limites de entrada, estado do controlador, argumentos e falhas de comandos simulados. A auditoria soma 648.749 verificações em 133 suítes. Sem teste físico ou instalação. / Five setting wrappers matched with modeled controller commands and failures. No physical test or installation.


Os [288 cenários de escrita](../validation/zte-tpd-setting-writes.json) passaram após corrigir os tipos de oito callbacks e a conversão de valores booleanos. A análise inclui entradas inválidas e falhas simuladas de comando. Sem instalação. / Eight setting writers matched after correcting callback types and boolean conversion. No installation.

O [escritor de rotação](../validation/zte-tpd-display-setting.json) também usa o tipo declarado do callback. 36 cenários de cópia, leitura e chamada simulada coincidiram. Sem instalação. / The display writer uses the declared callback type and matched in 36 modeled cases.

## Configuração do aparelho e ligação diagnóstica · 01/01/2027

A [lista GKI da árvore histórica](kernel-config-device-review.md) permitiu concluir a ligação sem alterar a configuração do kernel. [Duas compilações e uma reprodução pelo script](../validation/zte-tpd-device-config-reproducibility-20270101.json) produziram o mesmo `.ko` diagnóstico. O SHA-256 é `602a4022db7c071427f330ef03fd81c8d13b67184b28e91fb2d57efc86c542a9`.

As [159 suítes](../validation/zte-tpd-device-config-suites-20270101.json) passaram com 666.938 casos simulados. A [compilação estrita](../validation/zte-tpd-device-config-strict-20270101.json) teve zero diagnósticos e a [auditoria](../validation/zte-tpd-device-config-trial-20270101.json) passou em 237 verificações. A [comparação de funções](../validation/zte-tpd-device-config-linked-functions-20270101.json) mantém 112 de 359 nomes coincidentes após normalização. A equivalência integral permanece pendente.

O módulo não foi assinado nem instalado. O `vermagic` difere do original, a tabela de símbolos é diagnóstica e BTF não foi gerado sem `vmlinux`. Não houve teste físico do touchscreen.

The historical GKI rule enabled diagnostic linking with the device-derived configuration. Three builds produced the same module. The simulated suites and strict compilation passed. Only 112 of 359 stock function names match after normalization. Full equivalence and physical testing remain pending. The module was not signed or installed.

To reproduce, prepare the kernel and protected-name list as described in [the configuration review](kernel-config-device-review.md). Set `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK`, `SYMVERS`, `TEST_PYTHON` and a new `OUT` before running `bash tools/build_zte_tpd_partial.sh`. The recorded diagnostic table SHA-256 is `a2b130c9f29dace4c5420196a0f23a542ea6ebe9a0755db489ceafaf1ffa8e70`.

## CRCs de fonte e nova ligação · 01/01/2027 / Source CRCs and relink

**Reconstrução parcial. Não instalar.** A [auditoria de fontes](../validation/zte-tpd-device-source-crcs-20270101.json) conferiu os 153 CRCs importados pelo original. São 147 gerados de objetos do kernel com a configuração do aparelho e seis de provedores de módulos. A leitura ADB confirmou os nomes dos seis provedores. O provedor ZLOG continua parcial. Os [três imports adicionais](../validation/zte-tpd-device-power-crcs-20270101.json) da candidata também coincidiram com a fonte de energia do kernel. Os CRCs foram gerados pela compilação, sem alteração manual dos valores.

A [tabela de ligação restrita](../validation/zte-tpd-source-link-repro-20270101.json) contém 156 versões verificadas. Classes de exportação e namespaces vêm da tabela diagnóstica fixada. Duas ligações produziram o mesmo ELF. As seções alocadas e relocações coincidem com a candidata diagnóstica anterior, excluindo o Build ID e os metadados de depuração da comparação. O novo Build ID identifica esta compilação local.

As [161 suítes](../validation/zte-tpd-source-linked-suites-20270101.json) executadas sobre a nova ligação somaram 668.018 cenários e verificações estáticas. A [auditoria](../validation/zte-tpd-source-linked-trial-20270101.json) passou em 239 verificações de escopo. A comparação de interrupção passou em [972 casos](../validation/zte-tpd-source-linked-isr-20270101.json) e a de estado da tela em [108](../validation/zte-tpd-source-linked-lcd-state-20270101.json). Serviços do kernel e hardware foram simulados. Há diferenças documentadas de limpeza e inicialização nas suítes `probe-resources`, `probe-tail` e `zlog-register`.

A comparação normalizada ainda coincide em 112 dos 359 nomes de funções do original. Esse número não mede a porcentagem de conclusão. Permanecem diferenças de código, `vermagic` e ausência de BTF sem `vmlinux`. A ligação não comprova equivalência física, latência ou estabilidade. Nenhum módulo foi assinado, carregado ou instalado.

**English.** Source-generated CRCs cover all 153 stock imports and three additional candidate power imports. Six provider imports use recorded source-built reports, including partial ZLOG. Two diagnostic links produced identical ELF files. Their allocated sections and relocations match the earlier diagnostic candidate. The new candidate passed 161 scoped suites with 668,018 simulated or static cases. Known initialization and cleanup differences remain documented. Only 112 of 359 stock function names match under normalization. Full equivalence and hardware testing remain pending.

### Reprodução desta etapa / Reproduce this stage

Prepare the device-derived kernel configuration and Android toolchain as described in [the configuration review](kernel-config-device-review.md). Set `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK_DIR`, `REFERENCE_CANDIDATE` and a new `OUT` for the CRC review. The reference candidate is the earlier diagnostic build with SHA-256 `602a4022db7c071427f330ef03fd81c8d13b67184b28e91fb2d57efc86c542a9`.

~~~sh
bash tools/build_zte_tpd_device_crc_review.sh
STOCK="$STOCK_DIR/zte_tpd.ko" SYMVERS="$DIAGNOSTIC_SYMVERS" \
  OUT="$NEW_LINK_DIR" bash tools/build_zte_tpd_source_link.sh
python3 tools/run_zte_tpd_suites.py --stock "$STOCK_DIR/zte_tpd.ko" \
  --candidate "$NEW_LINK_DIR/first/module/zte_tpd.ko" --reports "$NEW_SUITE_DIR" --jobs 4
~~~

A tabela diagnóstica deve ter SHA-256 `a2b130c9f29dace4c5420196a0f23a542ea6ebe9a0755db489ceafaf1ffa8e70`. O ambiente Python requer pyelftools e Unicorn. As etapas acima são locais e não acessam o telefone.

## BTF do kernel em execução e layouts · 01/01/2027 / Runtime BTF and layouts

O BTF de `/sys/kernel/btf/vmlinux` foi lido por ADB com root, sem alterar o aparelho. O arquivo local tem 6.878.893 bytes e SHA-256 `614c8e117a59442d807571e632d5075cd59175417afba408d988e3cce9e681d4`. O arquivo bruto não é publicado. A [comparação](../validation/zte-tpd-runtime-btf-layouts-20270101.json) encontrou layouts renderizados idênticos para nove tipos compartilhados: `device`, `platform_device`, `miscdevice`, `mutex`, `completion`, `input_dev`, `work_struct`, `timer_list` e `delayed_work`. A comparação usa DWARF da candidata e BTF do kernel em execução.

Com o pahole 1.25 e as opções registradas do Kbuild histórico, duas cópias locais receberam BTF dividido usando esse BTF base. Os dois ELF têm SHA-256 `7236c0a64f72d9fcd2684f6bf401e82c2ecb93a25c856ad023a333f1dd7f466e` e o bpftool conseguiu ler o BTF. O módulo original do fabricante não contém seção `.BTF`. A candidata ligada sem BTF continua identificada pelo SHA-256 `2689cb51c6e5cc28dc871e131580716f68666fc6c033ecdcd34383ec902ce014`.

Isso comprova os nove layouts observados e a reprodução da codificação BTF. Os demais tipos, callbacks, diferenças de código, vermagic e funcionamento físico continuam pendentes. Não houve assinatura, carregamento ou gravação no telefone.

**English.** The running kernel's BTF was read over ADB. Nine selected layouts rendered identically from the candidate's DWARF and runtime BTF. Two host-only copies produced identical split-BTF ELF files, both parsed successfully. The stock module has no BTF section. Full ABI, code equivalence and hardware behavior remain unverified.

### Reprodução / Reproduction

Use the pinned Android pahole 1.25, LLVM objcopy, and bpftool. Provide the authorized local runtime BTF and the unmodified linked candidate. Choose a new output directory. The tool only reads its inputs and writes host-side copies.

~~~sh
python3 tools/check_zte_tpd_runtime_layouts.py \
  --btf "$RUNTIME_BTF" --candidate "$LINKED_KO" --encode-out "$NEW_HOST_DIR"
~~~

## Layouts estruturados e identidade ativa · 01/01/2027

**Ainda parcial. Não instalar.** A [comparação estruturada](../validation/zte-tpd-structured-btf-layouts-20270101.json) encontrou 32 tipos compartilhados selecionados com tamanhos, membros, offsets, bitfields e tipos normalizados coincidentes entre o BTF do kernel em execução e o BTF da candidata. A seleção inclui estruturas de entrada, trabalho, temporizadores, arquivos e dispositivos. Tipos apontados são comparados pelo nome, sem validar automaticamente seus membros. Alinhamento geral e comportamento em execução não são comprovados por esse teste.

As [duas cópias com BTF dividido](../validation/zte-tpd-structured-btf-build-20270101.json) foram idênticas. A [consulta ADB somente de leitura](../validation/zte-tpd-live-identity-refresh-20270101.json) confirmou que o `zte_tpd` ativo tem o Build ID do original. Essa identidade não comprova todas as funções físicas. A comparação normalizada anterior continua em 112 de 359 nomes de funções do original, sem representar porcentagem de conclusão. Persistem diferenças de código e `vermagic`. Não houve instalação.

**English.** Thirty-two selected shared types match in size, members, offsets, bitfields and normalized types. Two split-BTF copies were identical. The live module's Build ID matches stock. Code and vermagic still differ, and full equivalence remains unverified. No installation occurred.

~~~sh
python3 tools/build_split_btf_review.py --candidate "$LINKED_KO" \
  --base-btf "$RUNTIME_BTF" --out "$NEW_HOST_DIR"
python3 tools/compare_btf_struct_layouts.py --device-btf "$RUNTIME_BTF" \
  --candidate-btf "$NEW_HOST_DIR/standalone.btf" \
  --type device --type platform_device --type input_dev --type work_struct
~~~

A [lista completa de 32 tipos](../validation/zte-tpd-structured-btf-layouts-20270101.json) está no relatório. O comando acima mostra uma seleção curta para reprodução.

## Retomada em C tipado · 01/01/2027 / Typed resume

**Parcial. Não instalar.** A rotina `syna_dev_resume` foi reescrita em C tipado a partir das instruções e relocações do original. Foram explicitados os campos nos offsets `0x5d4`, `0x5e8`, `0x5ec`, `0x5f0`, `0x5f4` e `0x608`. Os nomes indicam o uso observado, com a semântica completa do fabricante ainda desconhecida. O fluxo cobre espera de gesto, restauração de interrupção, reset, consulta de evento e reaplicação de configurações. As mensagens de log originais não foram reproduzidas.

A [proveniência](../references/nx809j-zte-tpd/resume-typed-20270101.json) identifica a revisão anterior, os hashes e a referência coletada. Os [409 casos adicionais](../validation/zte-tpd-resume-state-20270101.json) comparam chamadas, estados selecionados e retorno em ARM64 com serviços simulados, incluindo erros, espera expirada e modos de jogo e gesto. Não houve suspensão física.

As [duas compilações](../validation/zte-tpd-resume-typed-build-20270101.json) produziram o mesmo ELF. A [compilação rigorosa](../validation/zte-tpd-resume-typed-strict-20270101.json) teve zero diagnósticos nos avisos selecionados. A candidata mantém os 153 CRCs originais e três importações adicionais da ligação diagnóstica. A [auditoria](../validation/zte-tpd-resume-typed-trial-20270101.json) mantém o estado de revisão necessária. O [resumo](../validation/zte-tpd-resume-typed-suites-20270101.json) reúne 162 suítes e 668.427 verificações simuladas ou estáticas, incluindo diferenças já documentadas em limpeza e inicialização.

[32 layouts compartilhados](../validation/zte-tpd-resume-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-resume-typed-btf-build-20270101.json) reproduziu. A comparação normalizada continua em 112/359 nomes, com diferenças de código e `vermagic`. A contagem não representa porcentagem de conclusão. A candidata não foi assinada nem instalada.

**English.** The resume path now uses typed C and explicit offset-checked fields. The 409 additional ARM64 cases matched for modeled calls, selected state and return values. Two builds were identical, the selected strict warnings produced no diagnostics, and 32 selected shared layouts matched. The full scoped audit still requires review. Code and vermagic differ, and physical resume remains untested.

### Reprodução local / Local reproduction

Prepare the device-derived kernel output and pinned toolchain as in the configuration review. Supply the source-verified symbol table and previous diagnostic module from the preceding stage. Use a new output directory on a path without spaces.

~~~sh
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_resume_review.sh
"$TEST_PYTHON" tools/run_zte_tpd_suites.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko" --reports "$NEW_REPORTS" --jobs 4
~~~

Para a auditoria completa, grave a saída de `compare_zte_tpd_functions.py --report-only` em `zte-tpd-functions.json` e a saída de `test_compare_zte_tpd_functions.py --stock "$STOCK"` em `zte-tpd-function-comparator-test.json` na pasta de relatórios. Execute `audit_zte_tpd_partial.py` com `--stock`, `--candidate` e `--reports` e salve sua saída como `trial.json` nessa pasta. Depois use `summarize_zte_tpd_suites.py` com `--reports` e `--output`. O teste de retomada é incluído quando o conjunto é executado.

## Entrega de toque em C tipado · 01/01/2027 / Typed touch dispatch

**Parcial. Não instalar.** O caminho `syna_dev_process_touch_report` foi reescrito em C tipado. Os campos de contatos, estados anteriores, captura de quadros, gestos e tecla única têm offsets verificados em compilação. A [proveniência](../references/nx809j-zte-tpd/touch-dispatch-typed-20270101.json) registra os hashes e a origem. Os nomes dos campos refletem o uso observado.

Os [5.120 casos de entrega](../validation/zte-tpd-touch-events-typed-20270101.json) e os [486 casos de limites](../validation/zte-tpd-touch-boundaries-20270101.json) coincidiram em emulação ARM64 com serviços simulados. Os limites incluem contatos anteriores, modos de inicialização, bloqueio de relatórios, notificações de área grande e cópias até 204.800 bytes. O parser é simulado nesses testes. Para uma contagem inválida acima de dez contatos, a candidata retorna `-EINVAL` antes da entrega. O original dispara uma interrupção de execução no limite do array. As mensagens de log também diferem.

As [duas compilações](../validation/zte-tpd-touch-typed-build-20270101.json) coincidiram. Os 153 CRCs originais e as três importações adicionais da ligação diagnóstica coincidem. A [compilação rigorosa](../validation/zte-tpd-touch-typed-strict-20270101.json) ficou sem diagnósticos nos avisos selecionados. O [resumo](../validation/zte-tpd-touch-typed-suites-20270101.json) reúne 163 suítes e 668.913 verificações simuladas ou estáticas, incluindo diferenças documentadas. A [auditoria](../validation/zte-tpd-touch-typed-trial-20270101.json) mantém a revisão pendente.

[32 layouts selecionados](../validation/zte-tpd-touch-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-touch-typed-btf-build-20270101.json) reproduziu. A comparação normalizada segue em 112/359 nomes. Código e `vermagic` ainda diferem. Nenhum módulo foi assinado ou instalado, e o toque físico não foi testado.

**English.** Touch dispatch now uses typed fields with compile-time offset checks. The 5,120 dispatch and 486 boundary cases matched with mocked services. Invalid counts above ten return an error before dispatch, while stock traps at the array boundary. Two builds matched, selected strict warnings were clean and 32 shared layouts matched. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_touch_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_touch_boundaries.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento completo de suítes e auditoria está na seção anterior. Use a tabela de símbolos verificada e a candidata da etapa de retomada como referência anterior.

## Leitura de flash em C tipado · 01/01/2027 / Typed flash read

**Parcial. Não instalar.** A rotina `syna_tcm_read_flash` agora usa a estrutura TCM tipada e o callback de transporte. A [proveniência](../references/nx809j-zte-tpd/read-flash-typed-20270101.json) registra os hashes e a revisão anterior. A progressão do endereço e a codificação em unidades de dois bytes seguem as instruções observadas no original.

[5.472 cenários](../validation/zte-tpd-read-flash-20270101.json) coincidiram em emulação ARM64 com transporte simulado. Foram comparados os comandos, atrasos, dados copiados e retornos, incluindo 180 casos com múltiplos blocos e falhas de resposta. As mensagens de log foram omitidas. Nenhuma leitura física de flash foi realizada.

As [duas compilações](../validation/zte-tpd-read-flash-typed-build-20270101.json) coincidiram. Os 153 CRCs de importação originais coincidem na ligação diagnóstica. A [compilação rigorosa](../validation/zte-tpd-read-flash-typed-strict-20270101.json) não apresentou diagnósticos nos avisos selecionados. O [resumo](../validation/zte-tpd-read-flash-typed-suites-20270101.json) reúne 164 suítes e 674.385 verificações simuladas ou estáticas, incluindo diferenças documentadas. A [auditoria](../validation/zte-tpd-read-flash-typed-trial-20270101.json) mantém a revisão pendente.

[32 layouts selecionados](../validation/zte-tpd-read-flash-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-read-flash-typed-btf-build-20270101.json) reproduziu. A comparação normalizada segue em 112/359 nomes. Código e `vermagic` ainda diferem. O módulo não foi assinado nem instalado.

**English.** The flash reader uses typed TCM fields and its transport callback. The 5,472 simulated cases matched, including multi-chunk reads and response failures. Logging differs. Two builds matched, selected strict warnings were clean, and 32 selected layouts matched. Physical flash access and full equivalence remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_read_flash_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_read_flash.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento de auditoria completa e das demais suítes está na seção anterior. Use a candidata tipada de entrega de toque como referência anterior.

## Configuração de boot em C tipado · 01/01/2027 / Typed boot configuration

**Parcial. Não instalar.** A leitura `syna_tcm_read_flash_boot_config` usa campos explícitos para as localizações das versões 1 e 3. Os offsets 0x0c e 0x10 têm verificações em compilação. A [proveniência](../references/nx809j-zte-tpd/read-boot-typed-20270101.json) registra os hashes. Os nomes dos campos são inferidos pelo uso observado.

[3.360 casos](../validation/zte-tpd-read-boot-layout-20270101.json) coincidiram com o original em emulação, incluindo localizações distintas, erros de alocação e leitura e multiplicação com retorno a 32 bits. Ponteiros ausentes são protegidos na candidata. A leitura física de flash não foi realizada.

As [duas compilações](../validation/zte-tpd-read-boot-typed-build-20270101.json) coincidiram. A [compilação rigorosa](../validation/zte-tpd-read-boot-typed-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-read-boot-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-read-boot-typed-btf-build-20270101.json) reproduziu. O [resumo](../validation/zte-tpd-read-boot-typed-suites-20270101.json) reúne 165 suítes e 677.745 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-read-boot-typed-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem.

**English.** Boot configuration locations for versions 1 and 3 use typed fields with compile-time offset checks. The 3,360 simulated cases matched. Two builds matched and selected strict warnings were clean. Full equivalence and physical flash access remain unverified. No module was installed.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_read_boot_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_read_boot_layout.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento completo de auditoria está nas seções anteriores. Use a candidata da leitura de flash como referência anterior.

## Campos de toque em bits · 01/01/2027 / Typed report bits

**Parcial. Não instalar.** Os caminhos dos opcodes 5 e 6 agora usam uma rotina compartilhada de leitura de campos em bits. [A proveniência](../references/nx809j-zte-tpd/report-bits-typed-20270101.json) registra a origem e os hashes. As outras operações do parser ainda incluem código decompilado.

[6.720 casos](../validation/zte-tpd-report-bits-20270101.json) coincidiram em emulação, cobrindo larguras, deslocamentos, dados truncados e larguras inválidas. A comparação identificou que largura zero deve retornar erro. O tratamento foi corrigido antes da compilação final.

[As duas compilações](../validation/zte-tpd-report-bits-typed-build-20270101.json) coincidiram. A [compilação rigorosa](../validation/zte-tpd-report-bits-typed-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-report-bits-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-report-bits-typed-btf-build-20270101.json) reproduziu. O [resumo](../validation/zte-tpd-report-bits-typed-suites-20270101.json) reúne 166 suítes e 684.465 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-report-bits-typed-trial-20270101.json) mantém a revisão pendente.

Código e `vermagic` ainda diferem. Nenhum módulo foi assinado ou instalado. O toque físico permanece sem validação desta candidata.

**English.** Opcodes 5 and 6 now share a bit reader. The 6,720 simulated cases matched after correcting zero-width handling. Other parser paths remain decompiled. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_report_bits_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_report_bits.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento completo de auditoria está nas seções anteriores. Use a candidata de configuração de boot como referência anterior.

## Campos de cada contato · 01/01/2027 / Touch object fields

**Parcial. Não instalar.** Os opcodes 7 a 14 usam o leitor compartilhado de bits e a posição do campo no contato. A [proveniência](../references/nx809j-zte-tpd/report-fields-typed-20270101.json) registra os hashes. As operações restantes ainda incluem código decompilado. As mensagens de largura inválida usam um marcador comum.

[27.120 casos](../validation/zte-tpd-report-fields-20270101.json) coincidiram em emulação, incluindo 240 sequências com múltiplos contatos. Foram comparados deslocamentos, larguras e relatórios truncados. A comparação não testa o sensor físico.

[As duas compilações](../validation/zte-tpd-report-fields-typed-build-20270101.json) coincidiram. A [compilação rigorosa](../validation/zte-tpd-report-fields-typed-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-report-fields-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-report-fields-typed-btf-build-20270101.json) reproduziu. O [resumo](../validation/zte-tpd-report-fields-typed-suites-20270101.json) reúne 167 suítes e 711.585 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-report-fields-typed-trial-20270101.json) mantém a revisão pendente.

A [coleta somente de leitura](../validation/zte-tpd-stock-live-20270101.json) confirmou o arquivo e o Build ID original em execução. A [lista do aparelho](../inventory/device-status.md) mantém 270 Coding-BR ativos, 32 originais ativos, dois instalados inativos e um não listado entre 305 arquivos de vendor_dlkm. Nenhuma candidata foi instalada. Código e `vermagic` ainda diferem.

**English.** Touch object opcodes 7 through 14 use the shared bit reader. The 27,120 simulated cases matched, including 240 multi-contact sequences. The stock module remains live. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_report_fields_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_report_fields.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento de auditoria completa está nas seções anteriores. Use a candidata dos campos em bits como referência anterior.

## Campos globais do toque · 01/01/2027 / Global touch fields

**Parcial. Não instalar.** Os opcodes 15, 17 a 23, 25 a 26 e 28 a 30 usam o leitor compartilhado de bits. A [proveniência](../references/nx809j-zte-tpd/report-global-fields-typed-20270101.json) registra os hashes. Os opcodes especiais e callbacks ainda incluem código decompilado. Logs de largura inválida usam um marcador comum.

[43.720 casos](../validation/zte-tpd-report-global-fields-20270101.json) coincidiram em emulação, incluindo sequências de campos, larguras e relatórios truncados. Nenhum teste físico foi realizado.

[As duas compilações](../validation/zte-tpd-report-global-fields-typed-build-20270101.json) coincidiram. A [compilação rigorosa](../validation/zte-tpd-report-global-fields-typed-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-report-global-fields-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-report-global-fields-typed-btf-build-20270101.json) reproduziu. O [resumo](../validation/zte-tpd-report-global-fields-typed-suites-20270101.json) reúne 168 suítes e 755.305 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-report-global-fields-typed-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem.

**English.** Global field opcodes use the shared bit reader. The 43,720 simulated cases matched. Special opcodes and callbacks remain under review. Full equivalence and physical touch remain unverified. No candidate was installed.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_report_global_fields_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_report_global_fields.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento completo de auditoria está nas seções anteriores. Use a candidata dos campos de contato como referência anterior.

## Campos especiais e callbacks de toque · 01/01/2027 / Special fields and callbacks

**Parcial. Não instalar.** Os opcodes 16, 24 e 27 usam a leitura compartilhada de bits nos caminhos locais. Os callbacks usam o tipo observado no protocolo e mantêm a verificação CFI explícita. A [proveniência](../references/nx809j-zte-tpd/report-special-typed-20270101.json) registra os hashes. O controle geral do parser ainda contém código decompilado.

[43.776 casos](../validation/zte-tpd-report-special-20270101.json) coincidiram em emulação, incluindo larguras, deslocamentos e relatórios truncados. As suítes de callbacks e CFI também passaram. Nos testes de campos isolados, o início do laço aponta para o terminador para evitar repetições indefinidas com contagem zero.

[As duas compilações](../validation/zte-tpd-report-special-typed-build-20270101.json) coincidiram. A [compilação rigorosa](../validation/zte-tpd-report-special-typed-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-report-special-typed-btf-layouts-20270101.json) coincidem e o [BTF dividido](../validation/zte-tpd-report-special-typed-btf-build-20270101.json) reproduziu. O [resumo](../validation/zte-tpd-report-special-typed-suites-20270101.json) reúne 169 suítes e 799.081 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-report-special-typed-trial-20270101.json) mantém a revisão pendente.

Código e `vermagic` ainda diferem. O módulo não foi instalado e o toque físico não foi validado.

**English.** Special field paths use the shared bit reader and typed callback signatures with explicit CFI checks. The 43,776 simulated cases and callback suites matched. The parser control flow still contains decompiled code. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_report_special_review.sh
"$TEST_PYTHON" tools/test_zte_tpd_report_special.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento completo de auditoria está nas seções anteriores. Use a candidata dos campos globais como referência anterior.

## Parser de toque estruturado · 01/01/2027 / Structured touch parser

**Parcial. Não instalar.** O controle do parser foi reescrito em C com cursor, campos e laços tipados. Os offsets relevantes têm verificações estáticas. A [proveniência](../references/nx809j-zte-tpd/structured-parser-20270101.json) registra os hashes. Os logs diferem e formatos malformados podem receber retorno antecipado pelas verificações de limites.

[1.200 casos adicionais](../validation/zte-tpd-report-counted-loops-20270101.json) de laços com campos mistos e alinhamento coincidiram em emulação. O [resumo](../validation/zte-tpd-structured-parser-suites-20270101.json) reúne 170 suítes e 800.281 verificações simuladas ou estáticas, incluindo diferenças de escopo já documentadas. A [auditoria](../validation/zte-tpd-structured-parser-trial-20270101.json) mantém a revisão pendente.

[As duas compilações](../validation/zte-tpd-structured-parser-build-20270101.json) coincidiram, a [compilação rigorosa](../validation/zte-tpd-structured-parser-strict-20270101.json) ficou sem diagnósticos selecionados e [32 layouts](../validation/zte-tpd-structured-parser-btf-layouts-20270101.json) coincidiram. O [BTF dividido](../validation/zte-tpd-structured-parser-btf-build-20270101.json) reproduziu. Código e `vermagic` ainda diferem. O toque físico permanece sem validação da candidata.

**English.** The touch parser control flow now uses typed cursor and report fields. The additional 1,200 counted-loop cases matched in emulation. Two builds reproduced and 32 selected layouts matched. Logging and malformed-format handling can differ. The candidate remains uninstalled and physical touch remains unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_structured_parser.sh
"$TEST_PYTHON" tools/test_zte_tpd_report_counted_loops.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

O procedimento de auditoria completa está nas seções anteriores. Use a candidata dos campos especiais como referência anterior.

## Limites de toque tipados · 01/01/2027 / Typed touch limits

**Parcial. Não instalar.** A decisão de limite usa campos do dispositivo com offsets verificados. A [proveniência](../references/nx809j-zte-tpd/limit-area-20270101.json) registra os hashes. Os nomes dos campos foram inferidos do uso no binário. A mensagem de log do caminho de borda foi omitida.

[18.228 casos](../validation/zte-tpd-limit-area-20270101.json) coincidiram em emulação para rotações, coordenadas de limite, margens e estados dos contatos. [Duas compilações](../validation/zte-tpd-limit-area-build-20270101.json) reproduziram e mantiveram os CRCs de importação e exportação verificados. A [compilação rigorosa](../validation/zte-tpd-limit-area-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-limit-area-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-limit-area-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-limit-area-suites-20270101.json) reúne 171 suítes e 818.509 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-limit-area-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. A candidata não foi instalada.

**English.** Touch limit decisions now use offset-checked device fields. The 18,228 boundary cases matched in emulation. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_limit_area.sh
"$TEST_PYTHON" tools/test_zte_tpd_limit_area.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

## Área de rejeição de contatos · 01/01/2027 / Ghost contact area

**Parcial. Não instalar.** A decisão de área usa margens e rotação tipadas, com offsets verificados. A [proveniência](../references/nx809j-zte-tpd/ghost-area-20270101.json) registra os hashes. Os nomes foram inferidos e os logs diferem.

[58.782 casos](../validation/zte-tpd-ghost-area-20270101.json) coincidiram em emulação, incluindo limites e margens. [Duas compilações](../validation/zte-tpd-ghost-area-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-ghost-area-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-ghost-area-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-ghost-area-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-ghost-area-suites-20270101.json) reúne 172 suítes e 877.291 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-ghost-area-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. A candidata não foi instalada.

**English.** The ghost contact area decision uses typed margins and rotation. The 58,782 cases matched in emulation. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_ghost_area.sh
"$TEST_PYTHON" tools/test_zte_tpd_ghost_area.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

## Rotação de toque tipada · 01/01/2027 / Typed touch rotation

**Parcial. Não instalar.** A função usa os campos tipados de rotação e espera até cinco vezes pelo controlador. A comparação detectou uma escrita no offset vizinho, corrigida para 0x608. O campo 0x60c permanece preservado. A [proveniência](../references/nx809j-zte-tpd/touch-rotation-20270101.json) registra os hashes. Os logs diferem.

[1.728 casos](../validation/zte-tpd-touch-rotation-20270101.json) coincidiram em emulação para prontidão, interrupção e retorno do comando. [Duas compilações](../validation/zte-tpd-touch-rotation-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-touch-rotation-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-touch-rotation-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-touch-rotation-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-touch-rotation-suites-20270101.json) reúne 173 suítes e 879.019 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-touch-rotation-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. A candidata não foi instalada.

**English.** Rotation state and controller readiness use typed fields. A neighboring offset error was corrected. The 1,728 cases matched in emulation. Physical rotation and full module equivalence remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_touch_rotation.sh
"$TEST_PYTHON" tools/test_zte_tpd_touch_rotation.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

## Pressão e movimento tipados · 01/01/2027 / Typed touch press

**Parcial. Não instalar.** A lógica de contatos, bordas e movimento foi reestruturada em C com campos tipados. A [proveniência](../references/nx809j-zte-tpd/touch-press-20270101.json) registra os hashes e os offsets foram verificados por compilação. A comparação identificou uma diferença no caminho de bordas verticais, corrigida antes dos testes finais. Os logs diferem.

[6.000 estados](../validation/zte-tpd-touch-press-state-20270101.json) coincidiram em emulação para eventos, memória dos contatos e estado do dispositivo. [Duas compilações](../validation/zte-tpd-touch-press-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-touch-press-strict-20270101.json) ficou sem diagnósticos selecionados. [32 layouts](../validation/zte-tpd-touch-press-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-touch-press-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-touch-press-suites-20270101.json) reúne 174 suítes e 885.019 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-touch-press-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. Concorrência, latência e toque físico permanecem sem validação da candidata.

**English.** Touch press, edge filtering and motion now use typed state. The 6,000 synthetic state and event comparisons matched after correcting a vertical-edge path. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_touch_press.sh
"$TEST_PYTHON" tools/test_zte_tpd_touch_press_state.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

## Liberação de toque tipada · 01/01/2027 / Typed touch release

**Parcial. Não instalar.** A liberação de contatos, o tempo de gestos e o agendamento de trabalho usam campos tipados. A [proveniência](../references/nx809j-zte-tpd/touch-release-20270101.json) registra os hashes. A comparação encontrou e corrigiu diferenças nas chamadas de tempo e em um offset de escrita.

[8.000 estados](../validation/zte-tpd-touch-release-state-20270101.json) coincidiram em simulação. [Duas compilações](../validation/zte-tpd-touch-release-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-touch-release-strict-20270101.json) não apresentou os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-touch-release-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-touch-release-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-touch-release-suites-20270101.json) reúne 175 suítes e 893.019 verificações simuladas ou estáticas. A [auditoria](../validation/zte-tpd-touch-release-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. Concorrência, latência e toque físico permanecem sem validação da candidata.

**English.** Typed release state, gesture timing and queued work matched in 8,000 synthetic cases. Full equivalence and physical touch remain unverified.

## Detecção de contatos fantasma · 01/01/2027 / Ghost contact detection

**Parcial. Não instalar.** A seleção de limiares, a detecção simples e múltipla e o relatório usam campos tipados. A [proveniência](../references/nx809j-zte-tpd/ghost-check-20270101.json) registra os hashes.

[9.000 casos](../validation/zte-tpd-ghost-check-state-20270101.json) coincidiram em simulação, incluindo 5.292 detecções simples, 1.343 múltiplas e 147 falhas de alocação. [Duas compilações](../validation/zte-tpd-ghost-check-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-ghost-check-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-ghost-check-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-ghost-check-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-ghost-check-suites-20270101.json) reúne 176 suítes e 902.019 verificações. A [auditoria](../validation/zte-tpd-ghost-check-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. O toque físico e a concorrência permanecem sem validação.

**English.** Ghost detection, thresholds and diagnostic output matched in 9,000 synthetic cases. Full equivalence and physical touch remain unverified.

~~~sh
SOURCE_SYMVERS="$SOURCE_SYMVERS" STOCK="$STOCK" PREVIOUS_KO="$PREVIOUS_KO" \
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_OUT" JOBS=8 \
  bash tools/build_zte_tpd_ghost_check.sh
"$TEST_PYTHON" tools/test_zte_tpd_ghost_check.py --stock "$STOCK" \
  --candidate "$NEW_OUT/first/module/zte_tpd.ko"
~~~

## Reinício por contatos fantasma · 01/01/2027 / Ghost reset work

**Parcial. Não instalar.** O contador de reinícios e o callback usam campos tipados. A rotina limpa o estado após verificar a detecção e o limite de tentativas. [Proveniência](../references/nx809j-zte-tpd/ghost-work-20270101.json).

[256 casos](../validation/zte-tpd-ghost-work-state-20270101.json) coincidiram em simulação, incluindo 20 chamadas de callback e 20 interrupções de CFI. [Duas compilações](../validation/zte-tpd-ghost-work-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-ghost-work-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-ghost-work-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-ghost-work-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-ghost-work-suites-20270101.json) reúne 177 suítes e 902.275 verificações. A [auditoria](../validation/zte-tpd-ghost-work-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. Reinício físico e concorrência permanecem sem validação.

**English.** Reset counting and callback dispatch matched in 256 synthetic cases. Hardware reset and full module equivalence remain unverified.

## Recuperação Synaptics · 01/01/2027 / Synaptics ghost reset

**Parcial. Não instalar.** A sequência usa o contexto e a interface tipados. [Proveniência](../references/nx809j-zte-tpd/syna-ghost-reset-20270101.json).

[12 cenários](../validation/zte-tpd-syna-ghost-reset-state-20270101.json) coincidiram em simulação, incluindo a ordem das chamadas e os valores de retorno ignorados. [Duas compilações](../validation/zte-tpd-syna-ghost-reset-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-syna-ghost-reset-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-syna-ghost-reset-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-syna-ghost-reset-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-syna-ghost-reset-suites-20270101.json) reúne 178 suítes e 902.287 verificações. A [auditoria](../validation/zte-tpd-syna-ghost-reset-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. O reinício físico permanece sem validação.

**English.** The modeled Synaptics reset sequence matched in 12 cases. Full equivalence and physical reset remain unverified.

## Leitores de estado tipados · 01/01/2027 / Typed state getters

**Parcial. Não instalar.** Quinze callbacks de leitura copiam campos tipados entre os contextos Synaptics e ZTE. Os offsets de destino são verificados na compilação. [Proveniência e hashes](../references/nx809j-zte-tpd/typed-getters-20270101.json).

[3.000 casos](../validation/zte-tpd-typed-getters-state-20270101.json) coincidiram para valores de retorno e memória dos dois contextos. Os logs não foram comparados. [Duas compilações](../validation/zte-tpd-typed-getters-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-typed-getters-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-typed-getters-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-typed-getters-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-typed-getters-suites-20270101.json) reúne 179 suítes e 905.287 verificações. A [auditoria](../validation/zte-tpd-typed-getters-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. O comportamento físico permanece sem validação.

**English.** Fifteen typed getters matched in 3,000 synthetic state comparisons. Log output and physical operation remain unverified.

## Escritores de estado tipados · 01/01/2027 / Typed state setters

**Parcial. Não instalar.** Sete rotinas de gestos, tecla e sono usam campos tipados. [Proveniência e hashes](../references/nx809j-zte-tpd/typed-setters-20270101.json).

[768 casos](../validation/zte-tpd-typed-setters-state-20270101.json) coincidiram em simulação para memória, globais e retornos. Os logs não foram comparados. [Duas compilações](../validation/zte-tpd-typed-setters-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-typed-setters-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-typed-setters-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-typed-setters-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-typed-setters-suites-20270101.json) reúne 180 suítes e 906.055 verificações. A [auditoria](../validation/zte-tpd-typed-setters-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. O comportamento físico permanece sem validação.

**English.** Seven typed setters matched in 768 synthetic state comparisons. Logs and physical operation remain unverified.

## Escritores de níveis · 01/01/2027 / Level setters

**Parcial. Não instalar.** Sete rotinas usam campos tipados para níveis, rotação, jogo e dados de quadro. A seleção do atraso considera o estado da interrupção. [Proveniência e hashes](../references/nx809j-zte-tpd/level-setters-20270101.json).

[3.528 casos](../validation/zte-tpd-level-setters-state-20270101.json) coincidiram em simulação para estado, retornos e chamadas ao controlador, incluindo 560 casos com callbacks. Os logs não foram comparados. [Duas compilações](../validation/zte-tpd-level-setters-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-level-setters-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-level-setters-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-level-setters-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-level-setters-suites-20270101.json) reúne 181 suítes e 909.583 verificações. A [auditoria](../validation/zte-tpd-level-setters-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. O comportamento físico permanece sem validação.

**English.** Seven level setters matched in 3,528 modeled state and callback cases. Logs, hardware operation and full module equivalence remain unverified.

## Liberação de contatos e reinício · 01/01/2027 / Input release and reset

**Parcial. Não instalar.** A liberação de contatos e o agendamento de reinício inesperado usam campos tipados. [Proveniência e hashes](../references/nx809j-zte-tpd/input-reset-20270101.json).

[12 cenários de liberação e 1.200 cenários de protocolo](../validation/zte-tpd-input-reset-state-20270101.json) coincidiram em simulação. A comparação de [reflash](../validation/zte-tpd-input-reset-reflash-20270101.json) também coincidiu em 217 casos com serviços de firmware simulados.

[Duas compilações](../validation/zte-tpd-input-reset-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-input-reset-strict-20270101.json) ficou sem os diagnósticos selecionados. [32 layouts](../validation/zte-tpd-input-reset-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-input-reset-btf-build-20270101.json) reproduziu.

O [resumo](../validation/zte-tpd-input-reset-suites-20270101.json) reúne 182 suítes e 909.800 verificações, incluindo diferenças de escopo documentadas. A [auditoria](../validation/zte-tpd-input-reset-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem. Toque físico, concorrência e retomada permanecem sem validação da candidata.

**English.** Input release and unexpected-reset scheduling matched in modeled scenarios. Firmware request and release matched in 217 additional cases. Full equivalence and physical operation remain unverified.

## Notificações do painel · 01/01/2027 / Panel notifications

**Parcial. Não instalar.** O callback tipado trata apagamento, retorno da tela e baixa potência. O evento de mudança de FPS retorna sem ação, como no original. [Proveniência](../references/nx809j-zte-tpd/panel-callback-20270101.json).

[288 cenários](../validation/zte-tpd-panel-callback-state-20270101.json) compararam a ordem dos callbacks e o estado de baixa potência em simulação. O texto dos logs não foi comparado. [Duas compilações](../validation/zte-tpd-panel-callback-build-20270101.json) reproduziram e mantiveram os CRCs verificados. A validação física permanece pendente.

**English.** The typed panel callback matched 288 modeled scenarios. Physical validation remains pending.

A [regressão](../validation/zte-tpd-panel-callback-suites-20270101.json) e a [auditoria](../validation/zte-tpd-panel-callback-trial-20270101.json) foram concluídas offline. A [compilação rigorosa](../validation/zte-tpd-panel-callback-strict-20270101.json) passou. A [verificação da árvore compilada](../validation/zte-tpd-panel-callback-strict-source-verification-20270101.json) registra a atualização do callback antes da compilação e a diferença no hash inicial da árvore. O código e o `vermagic` ainda diferem do original.

## Interface de quadros · 01/01/2027 / Frame ioctl

**Parcial. Não instalar.** A espera por quadro, a leitura do sinal e o tamanho do quadro usam campos tipados. A espera interrompida preserva o retorno e a limpeza observados no original. [Proveniência](../references/nx809j-zte-tpd/frame-ioctl-20270101.json).

[864 cenários](../validation/zte-tpd-frame-ioctl-state-20270101.json) coincidiram com serviços de espera e cópia simulados. [Duas compilações](../validation/zte-tpd-frame-ioctl-build-20270101.json) reproduziram os CRCs verificados. A [compilação rigorosa](../validation/zte-tpd-frame-ioctl-strict-20270101.json) e os [32 layouts](../validation/zte-tpd-frame-ioctl-btf-layouts-20270101.json) passaram. A regressão completa foi concluída offline. O teste físico permanece pendente.

**English.** Frame wait and read ioctls matched in 864 modeled cases. Full equivalence and physical operation remain unverified.

A [regressão da interface de quadros](../validation/zte-tpd-frame-ioctl-suites-20270101.json) e a [auditoria](../validation/zte-tpd-frame-ioctl-trial-20270101.json) passaram offline com diferenças de escopo documentadas. A validação física permanece pendente.

## Abertura e fechamento · 01/01/2027 / Open and release

**Parcial. Não instalar.** A abertura converte o ponteiro do dispositivo misc para o contexto Synaptics. O fechamento preserva o retorno observado. [Proveniência](../references/nx809j-zte-tpd/open-release-20270101.json).

[12 cenários](../validation/zte-tpd-open-release-state-20270101.json) coincidiram em simulação. [Duas compilações incrementais](../validation/zte-tpd-open-release-incremental-20270101.json) produziram os mesmos bytes após recompilar os dois objetos. A [auditoria de compilação](../validation/zte-tpd-open-release-build-20270101.json) mantém os CRCs verificados. As [compilações limpas](../validation/zte-tpd-open-release-clean-build-20270101.json) reproduziram e a [compilação rigorosa](../validation/zte-tpd-open-release-clean-strict-20270101.json) passou. O teste físico permanece pendente.

**English.** Open and release matched in 12 modeled cases. Incremental builds reproduced. Clean builds and the strict build passed. Physical validation remains pending.

## Informações, energia e interrupções sysfs · 01/01/2027 / Sysfs information, power and interrupts

**Parcial. Não instalar.** A formatação das informações, os comandos de energia e a habilitação de interrupções usam estruturas e callbacks tipados. A [origem das informações e energia](../references/nx809j-zte-tpd/sysfs-info-power-20270101.json) e a [origem das interrupções](../references/nx809j-zte-tpd/sysfs-irq-20270101.json) registram os arquivos e hashes.

As [informações e energia](../validation/zte-tpd-sysfs-power-clean-suites-20270101.json) passaram em 187 suítes com 912.212 verificações, incluindo diferenças de escopo documentadas. [Duas compilações limpas](../validation/zte-tpd-sysfs-power-clean-build-20270101.json) reproduziram e a [compilação rigorosa](../validation/zte-tpd-sysfs-power-clean-strict-20270101.json) passou. [32 layouts](../validation/zte-tpd-sysfs-power-clean-btf-layouts-20270101.json) coincidiram.

As [interrupções](../validation/zte-tpd-sysfs-irq-state-20270101.json) coincidiram em 768 cenários simulados. [Duas ligações incrementais](../validation/zte-tpd-sysfs-irq-build-20270101.json) reproduziram os bytes e os CRCs verificados. Os [32 layouts](../validation/zte-tpd-sysfs-irq-btf-layouts-20270101.json) coincidiram. A [regressão completa](../validation/zte-tpd-sysfs-irq-suites-20270101.json) reuniu 188 suítes e 912.980 verificações. A [compilação rigorosa](../validation/zte-tpd-sysfs-irq-strict-20270101.json) passou e uma [compilação limpa](../validation/zte-tpd-sysfs-irq-clean-verification-20270101.json) coincidiu com as ligações incrementais. Nenhuma destas revisões foi instalada ou validada fisicamente.

**English.** Sysfs information, power and interrupt command handling matched the modeled cases. The latest revision remains partial and unapproved for installation. The full offline regression and strict build passed. Physical validation remains pending.

## Atualização de firmware sysfs · 01/01/2027 / Sysfs firmware update

**Parcial. Não instalar.** O comando valida a entrada, solicita a atualização e chama a configuração de aplicação quando o modo observado permite. A [proveniência](../references/nx809j-zte-tpd/sysfs-fw-update-20270101.json) identifica os arquivos.

[864 cenários](../validation/zte-tpd-sysfs-fw-update-state-20270101.json) coincidiram com serviços de firmware simulados. A [regressão](../validation/zte-tpd-sysfs-fw-update-suites-20270101.json) passou em 189 suítes com 913.844 verificações. A [compilação rigorosa](../validation/zte-tpd-sysfs-fw-update-strict-20270101.json), os [32 layouts](../validation/zte-tpd-sysfs-fw-update-btf-layouts-20270101.json) e a [verificação limpa](../validation/zte-tpd-sysfs-fw-update-clean-verification-20270101.json) passaram. Nenhum firmware foi gravado e o funcionamento físico permanece pendente.

**English.** Firmware command dispatch matched in 864 modeled cases. The full offline regression passed. No firmware was written and physical operation remains unverified.

## Diretórios sysfs · 01/01/2027 / Sysfs directories

**Parcial. Não instalar.** A criação e a remoção dos grupos sysfs preservam a ordem de limpeza observada. A [proveniência](../references/nx809j-zte-tpd/sysfs-dirs-20270101.json) registra os arquivos.

[26 cenários](../validation/zte-tpd-sysfs-dirs-state-20270101.json) coincidiram com serviços de kernel simulados. A [regressão](../validation/zte-tpd-sysfs-dirs-suites-20270101.json) passou em 190 suítes com 913.870 verificações. A [compilação rigorosa](../validation/zte-tpd-sysfs-dirs-strict-20270101.json), os [32 layouts](../validation/zte-tpd-sysfs-dirs-btf-layouts-20270101.json) e a [verificação limpa](../validation/zte-tpd-sysfs-dirs-clean-verification-20270101.json) passaram. A operação física permanece sem teste.

**English.** Directory creation and removal matched in 26 modeled cases. The full offline regression passed. Physical operation remains unverified.

## Diretórios de teste e leitores tipados · 01/01/2027 / Test directories and typed readers

**Parcial. Não instalar.** A criação e a remoção dos diretórios de teste preservam a limpeza observada. Os leitores de gestos e níveis usam campos e callbacks tipados. A [proveniência dos diretórios](../references/nx809j-zte-tpd/testing-dirs-20270101.json), dos [gestos](../references/nx809j-zte-tpd/gesture-readers-20270101.json) e dos [níveis](../references/nx809j-zte-tpd/typed-level-readers-20270101.json) identifica os arquivos.

Os testes de [diretórios](../validation/zte-tpd-testing-dirs-state-20270101.json), [gestos](../validation/zte-tpd-gesture-readers-state-20270101.json) e [níveis](../validation/zte-tpd-typed-level-readers-state-20270101.json) passaram com serviços simulados. A [regressão](../validation/zte-tpd-typed-level-readers-suites-20270101.json) reuniu 193 suítes e 916.044 verificações, incluindo diferenças de escopo documentadas.

A [auditoria de compilação](../validation/zte-tpd-typed-level-readers-build-20270101.json) e a [verificação limpa](../validation/zte-tpd-typed-level-readers-clean-verification-20270101.json) confirmaram a reprodução dos bytes da candidata. A [compilação rigorosa](../validation/zte-tpd-typed-level-readers-strict-20270101.json) terminou sem os diagnósticos selecionados após retomada com fontes e opções verificadas. Os [layouts BTF](../validation/zte-tpd-typed-level-readers-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-typed-level-readers-btf-build-20270101.json) reproduziu. A [auditoria](../validation/zte-tpd-typed-level-readers-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem do original. Logs, concorrência e funcionamento físico continuam sem comprovação completa.

**English.** Test directory handling and typed gesture and level readers passed the modeled checks. The latest candidate passed the offline regression and selected build and layout checks. Full equivalence and physical operation remain unverified.

## Estados de toque · 01/01/2027 / Touch states

**Parcial. Não instalar.** Os leitores de cobertura, luva, caneta, dobra, suspensão e headset usam campos e callbacks tipados. A [proveniência](../references/nx809j-zte-tpd/state-readers-20270101.json) registra os arquivos e hashes.

[2.160 cenários](../validation/zte-tpd-state-readers-state-20270101.json) coincidiram em simulação com callbacks e cópias modelados. A [regressão](../validation/zte-tpd-state-readers-suites-20270101.json) reuniu 194 suítes e 918.204 verificações, incluindo diferenças de escopo documentadas.

[A auditoria](../validation/zte-tpd-state-readers-build-20270101.json) e a [verificação limpa](../validation/zte-tpd-state-readers-clean-verification-20270101.json) confirmaram a reprodução dos bytes da candidata. A [compilação rigorosa](../validation/zte-tpd-state-readers-strict-20270101.json) passou. Os [32 layouts BTF](../validation/zte-tpd-state-readers-btf-layouts-20270101.json) coincidiram e o [BTF dividido](../validation/zte-tpd-state-readers-btf-build-20270101.json) reproduziu. A [auditoria de instalação](../validation/zte-tpd-state-readers-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem do original. Logs, concorrência e funcionamento físico seguem sem comprovação completa.

**English.** Six typed state readers matched 2,160 modeled cases. The latest candidate passed offline regression and selected build and layout checks. Full equivalence and physical operation remain unverified.

## Comandos de estado · 01/01/2027 / State commands

**Parcial. Não instalar.** Os comandos de cobertura, luva e dobra usam callbacks tipados. A [proveniência](../references/nx809j-zte-tpd/state-writes-20270101.json) registra arquivos e hashes.

[84 cenários](../validation/zte-tpd-state-writes-state-20270101.json) coincidiram em simulação com análise de entrada e callbacks modelados. A [regressão](../validation/zte-tpd-state-writes-suites-20270101.json) reuniu 195 suítes e 918.288 verificações, incluindo diferenças de escopo documentadas.

[A auditoria](../validation/zte-tpd-state-writes-build-20270101.json) e a [verificação limpa](../validation/zte-tpd-state-writes-clean-verification-20270101.json) confirmaram a reprodução dos bytes da candidata. A [compilação rigorosa](../validation/zte-tpd-state-writes-strict-20270101.json) passou após retomada com fontes e opções verificadas. Os [32 layouts BTF](../validation/zte-tpd-state-writes-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-state-writes-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem do original. Logs e funcionamento físico seguem sem comprovação completa.

**English.** Cover, glove and fold commands matched 84 modeled cases. The latest candidate passed offline regression and selected build checks. Full equivalence and physical operation remain unverified.

## Comandos de caneta e headset · 01/01/2027 / Pen and headset commands

**Parcial. Não instalar.** Os comandos usam leitura limitada a nove bytes e conversão de base zero. O comando da caneta normaliza o valor antes de atualizar o campo e chamar o callback. A [proveniência](../references/nx809j-zte-tpd/number-writes-20270101.json) registra os arquivos e hashes.

[64 cenários](../validation/zte-tpd-number-writes-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-number-writes-suites-20270101.json) reuniu 196 suítes e 918.352 verificações, incluindo diferenças de escopo documentadas. Os testes anteriores de callbacks e headset foram ajustados para os serviços de cópia usados pela compilação atual.

[A auditoria](../validation/zte-tpd-number-writes-build-20270101.json) e a [verificação limpa](../validation/zte-tpd-number-writes-clean-verification-20270101.json) confirmaram a reprodução dos bytes da candidata. A [compilação rigorosa](../validation/zte-tpd-number-writes-strict-20270101.json) passou. Os [32 layouts BTF](../validation/zte-tpd-number-writes-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-number-writes-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem do original. Logs e funcionamento físico seguem sem comprovação completa.

**English.** Pen and headset commands matched 64 modeled cases. The latest candidate passed offline regression and selected build checks. Full equivalence and physical operation remain unverified.

## Comando de suspensão · 01/01/2027 / Suspend command

**Parcial. Não instalar.** A atualização do estado ocorre sob o mutex e chama o controlador quando o valor muda. O tipo de origem do callback permanece sem confirmação. A verificação CFI observada foi preservada explicitamente. A [proveniência](../references/nx809j-zte-tpd/suspend-command-20270101.json) registra os arquivos.

[24 cenários](../validation/zte-tpd-suspend-command-state-20270101.json) coincidiram em simulação, incluindo ordem de bloqueio e callback. A [regressão](../validation/zte-tpd-suspend-command-suites-20270101.json) reuniu 197 suítes e 918.376 verificações, com diferenças de escopo documentadas.

[A auditoria](../validation/zte-tpd-suspend-command-build-20270101.json), a [verificação limpa](../validation/zte-tpd-suspend-command-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-suspend-command-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-suspend-command-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-suspend-command-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` ainda diferem do original. A retomada física segue sem teste.

**English.** Suspend state and lock/callback ordering matched 24 modeled cases. The callback's source-level prototype remains unconfirmed. Offline checks passed. Physical suspend and resume remain unverified.


## Ruído, rotação e bloqueio de dedo · 01/01/2027 / Noise, rotation and finger lock

**Parcial. Não instalar.** Foram reconstruídas a leitura e a limpeza do buffer de ruído, a leitura e escrita da rotação e a leitura do bloqueio de dedo. A assinatura de origem do callback de ruído é inferida do tipo CFI observado. Para valores grandes, a candidata inicializa o preenchimento da leitura de bloqueio de dedo e conserva o limite de formatação observado. [Proveniência e hashes](../references/nx809j-zte-tpd/noise-rotation-20270101.json).

Em simulação ARM64, passaram [288 cenários de ruído](../validation/zte-tpd-noise-rotation-noise-20270101.json), [120 leituras](../validation/zte-tpd-noise-rotation-cached-reads-20270101.json) e [36 comandos de rotação](../validation/zte-tpd-noise-rotation-display-setting-20270101.json). A [regressão](../validation/zte-tpd-noise-rotation-suites-20270101.json) reuniu 199 suítes e 918.784 verificações, com diferenças de escopo registradas.

[A auditoria](../validation/zte-tpd-noise-rotation-build-20270101.json), a [verificação limpa](../validation/zte-tpd-noise-rotation-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-noise-rotation-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-noise-rotation-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-noise-rotation-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. O ADB não listou o aparelho nesta revisão.

**English.** Noise cleanup, rotation commands and cached reads matched the modeled cases. Offline checks passed. Callback source-level type inference, full equivalence and physical operation remain unverified.

## Buffer de firmware · 01/01/2027 / Firmware buffer

**Parcial. Não instalar.** Foram reconstruídas a alocação, liberação, cópia e finalização do tamanho do buffer. A candidata limpa o ponteiro após uma falha na alocação dos dados. O original observado mantém o ponteiro já liberado nesse caminho. Essa diferença foi registrada nos nove casos de falha simulados. [Proveniência](../references/nx809j-zte-tpd/fw-buffer-20270101.json).

Os [123 cenários](../validation/zte-tpd-fw-buffer-state-20270101.json) passaram com essa diferença explícita. A [regressão](../validation/zte-tpd-fw-buffer-suites-20270101.json) reuniu 200 suítes e 918.907 verificações. A [auditoria](../validation/zte-tpd-fw-buffer-build-20270101.json), a [verificação limpa](../validation/zte-tpd-fw-buffer-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-fw-buffer-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-fw-buffer-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-fw-buffer-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. O ADB não listou o aparelho nesta revisão.

**English.** The firmware buffer lifecycle passed 123 modeled cases, including nine documented allocation-failure differences. Offline checks passed. Full equivalence and physical operation remain unverified.

## Transferências sysfs de firmware · 01/01/2027 / Firmware sysfs transfers

**Parcial. Não instalar.** A leitura e a escrita verificam o estado do buffer, limitam a transferência pelo espaço restante e atualizam a posição. A leitura libera o buffer ao alcançar o fim. [Proveniência](../references/nx809j-zte-tpd/fw-sysfs-20270101.json).

Os [432 cenários](../validation/zte-tpd-fw-sysfs-state-20270101.json) coincidiram em simulação com cópias e bloqueios modelados. A [regressão](../validation/zte-tpd-fw-sysfs-suites-20270101.json) reuniu 201 suítes e 919.339 verificações. A [auditoria](../validation/zte-tpd-fw-sysfs-build-20270101.json), a [verificação limpa](../validation/zte-tpd-fw-sysfs-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-fw-sysfs-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-fw-sysfs-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-fw-sysfs-trial-20270101.json) mantém a revisão pendente. Concorrência real e funcionamento físico seguem sem teste. Código e `vermagic` diferem do original.

**English.** Firmware sysfs transfers matched the modeled cases. Concurrent access and physical operation remain unverified.

## GPIO e interrupção da tela · 01/01/2027 / GPIO and display interrupt

**Parcial. Não instalar.** Os callbacks de modo e reset GPIO agora usam campos tipados. O estado de interrupção da tela preserva o byte recebido. Os tipos de origem dos callbacks são inferidos dos identificadores CFI observados. [Proveniência](../references/nx809j-zte-tpd/gpio-20270101.json).

[80 cenários](../validation/zte-tpd-gpio-state-20270101.json) passaram em simulação, incluindo argumentos e verificações CFI. A seleção do registrador no trap foi normalizada na comparação. A [regressão](../validation/zte-tpd-gpio-suites-20270101.json) reuniu 202 suítes e 919.419 verificações. A [auditoria](../validation/zte-tpd-gpio-build-20270101.json), a [verificação limpa](../validation/zte-tpd-gpio-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-gpio-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-gpio-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-gpio-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original.

**English.** GPIO callback dispatch and the display interrupt flag passed modeled checks. Callback source-level types and physical operation remain unverified.

## Desligamento e limpeza de quadros · 01/01/2027 / Shutdown and frame reset

**Parcial. Não instalar.** A limpeza dos quadros usa o mutex e zera o armazenamento. O desligamento cancela os trabalhos na ordem observada e libera o buffer de logs. O tipo de origem do callback é inferido do identificador CFI. [Proveniência](../references/nx809j-zte-tpd/shutdown-frame-20270101.json).

[16 cenários](../validation/zte-tpd-shutdown-frame-state-20270101.json) passaram em simulação com serviços de trabalho e memória modelados. A [regressão](../validation/zte-tpd-shutdown-frame-suites-20270101.json) reuniu 203 suítes e 919.435 verificações. A [auditoria](../validation/zte-tpd-shutdown-frame-build-20270101.json), a [verificação limpa](../validation/zte-tpd-shutdown-frame-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-shutdown-frame-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-shutdown-frame-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-shutdown-frame-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original.

**English.** Frame reset and shutdown ordering matched modeled cases. The callback type is inferred from CFI. Physical operation remains unverified.

## Comandos de configuração e bloqueio de dedo · 01/01/2027 / Setting commands and finger lock

**Parcial. Não instalar.** Oito comandos de configuração usam leitura limitada e callbacks tipados. O bloqueio de dedo atualiza o estado, sinaliza a conclusão e envia a notificação observada. Os tipos de origem dos callbacks foram inferidos dos identificadores CFI. [Proveniência](../references/nx809j-zte-tpd/command-writers-20270101.json).

[288 cenários de configuração](../validation/zte-tpd-command-writers-settings-20270101.json) e [168 de bloqueio](../validation/zte-tpd-command-writers-finger-lock-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-command-writers-suites-20270101.json) reuniu 203 suítes e 919.435 verificações. A [auditoria](../validation/zte-tpd-command-writers-build-20270101.json), a [verificação limpa](../validation/zte-tpd-command-writers-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-command-writers-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-command-writers-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-command-writers-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. Concorrência e toque físico seguem sem teste.

**English.** Setting and finger-lock commands passed the modeled cases. Offline checks passed. Full equivalence and physical operation remain unverified.

## Estado de identificação e BBAT · 01/01/2027 / Probe and BBAT status

**Parcial. Não instalar.** As leituras de identificação e BBAT e as escritas reservadas foram reescritas com tipos explícitos. A leitura BBAT preserva a chamada opcional e o resultado padrão. A candidata inicializa o buffer local. [Proveniência](../references/nx809j-zte-tpd/probe-status-20270101.json).

[96 cenários de identificação](../validation/zte-tpd-probe-status-state-20270101.json) passaram em simulação. As 432 comparações BBAT e os testes de escrita existentes também passaram. A [regressão](../validation/zte-tpd-probe-status-suites-20270101.json) reuniu 204 suítes e 919.531 verificações. A [auditoria](../validation/zte-tpd-probe-status-build-20270101.json), a [verificação limpa](../validation/zte-tpd-probe-status-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-probe-status-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-probe-status-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-probe-status-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. Logs e funcionamento físico seguem sem validação integral.

**English.** Probe and BBAT status handlers passed modeled checks. Offline build checks passed. Physical operation remains unverified.

## Comandos de gestos e modos · 01/01/2027 / Gesture and mode commands

**Parcial. Não instalar.** Os seis comandos encaminham os valores aos callbacks tipados. Os três gestos convertem valores diferentes de zero em 5. Os comandos de tela, palma e despertar convertem em 1. Os logs da candidata diferem do original e ficam fora da comparação. [Proveniência](../references/nx809j-zte-tpd/gesture-commands-20270101.json).

[216 cenários](../validation/zte-tpd-gesture-commands-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-gesture-commands-suites-20270101.json) reuniu 204 suítes e 919.531 verificações. A [auditoria](../validation/zte-tpd-gesture-commands-build-20270101.json), a [verificação limpa](../validation/zte-tpd-gesture-commands-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-gesture-commands-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-gesture-commands-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-gesture-commands-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original.

**English.** Six gesture and mode writers passed modeled checks. Logging differs. Physical operation remains unverified.

## Sensibilidade e palma · 01/01/2027 / Sensitivity and palm mode

**Parcial. Não instalar.** A escrita de sensibilidade limita a entrada a nove bytes, usa base zero e atualiza o byte em cache. O callback recebe o valor analisado. O comando de palma atualiza o campo do controlador. [Proveniência](../references/nx809j-zte-tpd/sensitivity-command-20270101.json).

[36 cenários](../validation/zte-tpd-sensitivity-command-state-20270101.json) passaram em simulação, incluindo entradas maiores que um byte. Os testes de estado de palma também passaram. A [regressão](../validation/zte-tpd-sensitivity-command-suites-20270101.json) reuniu 205 suítes e 919.567 verificações. A [auditoria](../validation/zte-tpd-sensitivity-command-build-20270101.json), a [verificação limpa](../validation/zte-tpd-sensitivity-command-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-sensitivity-command-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-sensitivity-command-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-sensitivity-command-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. Os logs não foram comparados.

**English.** Sensitivity writes and palm mode state passed modeled checks. Physical operation remains unverified.

## Informações do módulo · 01/01/2027 / Module information

**Parcial. Não instalar.** A leitura monta os campos de identificação e versões, chama o callback opcional e preserva a verificação de limite observada. [Proveniência](../references/nx809j-zte-tpd/module-info-20270101.json).

[2.304 cenários](../validation/zte-tpd-module-info-state-20270101.json) passaram em simulação, incluindo 384 casos de callback e 99 de limite de formatação. A [regressão](../validation/zte-tpd-module-info-suites-20270101.json) reuniu 205 suítes e 919.567 verificações. A [auditoria](../validation/zte-tpd-module-info-build-20270101.json), a [verificação limpa](../validation/zte-tpd-module-info-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-module-info-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-module-info-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-module-info-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original.

**English.** Module information formatting and callbacks passed modeled checks. Physical operation remains unverified.

## Autoteste · 01/01/2027 / Self-test

**Parcial. Não instalar.** A leitura e a escrita usam os callbacks tipados e a gestão de memória de firmware. A candidata libera a alocação se o deslocamento mudar durante a alocação. Esse caminho difere do original observado. [Proveniência](../references/nx809j-zte-tpd/self-test-handlers-20270101.json).

[1.620 casos exatos e 108 diferenças de limpeza](../validation/zte-tpd-self-test-handlers-state-20270101.json) passaram na comparação simulada. A [regressão](../validation/zte-tpd-self-test-handlers-suites-20270101.json) reuniu 205 suítes e 919.567 verificações. A [auditoria](../validation/zte-tpd-self-test-handlers-build-20270101.json), a [verificação limpa](../validation/zte-tpd-self-test-handlers-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-self-test-handlers-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-self-test-handlers-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-self-test-handlers-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. O autoteste físico segue pendente.

**English.** Self-test handlers matched 1,620 modeled cases. In 108 offset-race cases the candidate releases the allocation. Physical operation remains unverified.

## Partição de jogo · 01/01/2027 / Game partition

**Parcial. Não instalar.** A leitura e a escrita usam o campo de configuração com tamanho verificado. A candidata termina o buffer temporário mesmo quando recebe 1.024 bytes. Os logs diferem. [Proveniência](../references/nx809j-zte-tpd/game-partition-20270101.json).

[11 casos de escrita](../validation/zte-tpd-game-partition-state-20270101.json) passaram em simulação, incluindo o limite de tamanho. A [regressão](../validation/zte-tpd-game-partition-suites-20270101.json) reuniu 205 suítes e 919.567 verificações. A [auditoria](../validation/zte-tpd-game-partition-build-20270101.json), a [verificação limpa](../validation/zte-tpd-game-partition-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-game-partition-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-game-partition-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-game-partition-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original.

**English.** Game partition handlers passed modeled checks. The temporary input is always terminated. Physical operation remains unverified.

## Energia e identificação · 01/01/2027 / Power and identification

**Parcial. Não instalar.** As rotinas de retomada e suspensão chamam os callbacks tipados. A retomada limpa o contador após o callback. O cancelamento usa o trabalho de detecção do dispositivo. A identificação lê as versões do registro do controlador. [Proveniência](../references/nx809j-zte-tpd/power-workers-20270101.json).

[9 cenários adicionais](../validation/zte-tpd-power-workers-state-20270101.json) passaram em simulação. Os testes de identificação e callbacks também passaram. A [regressão](../validation/zte-tpd-power-workers-suites-20270101.json) reuniu 206 suítes e 919.576 verificações. A [auditoria](../validation/zte-tpd-power-workers-build-20270101.json), a [verificação limpa](../validation/zte-tpd-power-workers-clean-verification-20270101.json) e a [compilação rigorosa](../validation/zte-tpd-power-workers-strict-20270101.json) passaram. Os [32 layouts BTF](../validation/zte-tpd-power-workers-btf-layouts-20270101.json) coincidiram. A [auditoria de instalação](../validation/zte-tpd-power-workers-trial-20270101.json) mantém a revisão pendente. Código e `vermagic` diferem do original. Suspensão e retomada físicas seguem pendentes.

**English.** Power wrappers and identification passed modeled checks. Physical suspend and resume remain unverified.

## Limites de borda · 01/01/2027 / Edge limits

**Parcial. Não instalar.** A leitura e a escrita usam campos tipados para os limites e parâmetros de toque prolongado. A saída de ajuda e os valores foram comparados com o original em 280 cenários de leitura e 288 de escrita. [Proveniência](../references/nx809j-zte-tpd/edge-commands-20270101.json).

A [regressão](../validation/zte-tpd-edge-commands-suites-20270101.json) reuniu 206 suítes e 919.576 verificações. A [auditoria](../validation/zte-tpd-edge-commands-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-edge-commands-strict-20270101.json), a [verificação limpa](../validation/zte-tpd-edge-commands-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-edge-commands-btf-layouts-20270101.json) passaram. A [revisão de instalação](../validation/zte-tpd-edge-commands-trial-20270101.json) permanece pendente. Código e vermagic diferem do original. Logs e operação física seguem sem verificação integral.

**English.** Edge-limit handlers passed modeled read and write cases. Full equivalence and physical operation remain unverified.

## Inicialização da plataforma · 01/01/2027 / Platform probe

**Parcial. Não instalar.** A inicialização usa campos tipados para propriedades da árvore de dispositivos, registra 33 entradas proc e configura o sysfs de firmware e as filas de trabalho. A correção do valor padrão de rejeição de toque fantasma foi confirmada nos testes. [Proveniência](../references/nx809j-zte-tpd/platform-probe-20270101.json).

[10 casos de entrada](../validation/zte-tpd-platform-probe-entry-20270101.json) e [264 casos de propriedades](../validation/zte-tpd-platform-probe-dt-20270101.json) coincidiram em simulação. Nos [120 casos de recursos](../validation/zte-tpd-platform-probe-resources-20270101.json), 20 diferem porque a candidata limpa o ponteiro após liberar o objeto de sysfs. Nos [4 casos finais](../validation/zte-tpd-platform-probe-tail-20270101.json), 2 diferem pela limpeza na falha da fila de trabalho. Não houve diferenças inesperadas nesses modelos.

A [regressão](../validation/zte-tpd-platform-probe-suites-20270101.json) reuniu 206 suítes e 919.576 verificações. A [auditoria](../validation/zte-tpd-platform-probe-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-platform-probe-strict-20270101.json), a [verificação limpa](../validation/zte-tpd-platform-probe-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-platform-probe-btf-layouts-20270101.json) passaram. A [revisão de instalação](../validation/zte-tpd-platform-probe-trial-20270101.json) permanece pendente. Código e vermagic diferem do original. Não houve teste físico.

**English.** Platform initialization passed modeled checks with two documented cleanup differences. Full equivalence and physical operation remain unverified.

## Diagnóstico de toque fantasma · 01/01/2027 / Ghost diagnostics

**Parcial. Não instalar.** A leitura e a escrita usam os campos tipados de configuração. A comparação preserva a saída de ajuda observada no binário. [Proveniência](../references/nx809j-zte-tpd/ghost-debug-20270101.json).

Os [280 casos de leitura](../validation/zte-tpd-ghost-debug-read-20270101.json) e [40 casos de escrita](../validation/zte-tpd-ghost-debug-write-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-ghost-debug-suites-20270101.json) reuniu 206 suítes e 919.576 verificações. A [auditoria](../validation/zte-tpd-ghost-debug-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-ghost-debug-strict-20270101.json), a [verificação limpa](../validation/zte-tpd-ghost-debug-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-ghost-debug-btf-layouts-20270101.json) passaram. A [revisão de instalação](../validation/zte-tpd-ghost-debug-trial-20270101.json) permanece pendente. Código e vermagic diferem do original. Logs e operação física seguem sem verificação integral.

**English.** Ghost diagnostic handlers passed modeled read and write cases. Physical operation remains unverified.

## Comandos antigos do dispositivo de caracteres · 01/01/2027 / Legacy ioctl

**Parcial. Não instalar.** Os comandos de 0 a 16 agora usam campos e callbacks tipados. Os comandos modernos ainda contêm trechos descompilados. [Proveniência](../references/nx809j-zte-tpd/legacy-ioctl-20270101.json).

[107 cenários](../validation/zte-tpd-legacy-ioctl-state-20270101.json) coincidiram em simulação, incluindo resultados de reset, IRQ e callbacks. A [regressão](../validation/zte-tpd-legacy-ioctl-suites-20270101.json) reuniu 209 suítes e 920.003 verificações. A contagem inclui verificações estáticas e cenários simulados. A [auditoria](../validation/zte-tpd-legacy-ioctl-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-legacy-ioctl-strict-20270101.json), a [verificação limpa](../validation/zte-tpd-legacy-ioctl-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-legacy-ioctl-btf-layouts-20270101.json) passaram. A [revisão de instalação](../validation/zte-tpd-legacy-ioctl-trial-20270101.json) permanece pendente. Código e vermagic diferem do original. A operação física segue sem teste.

**English.** Legacy commands passed 107 modeled cases. Modern commands remain partially decompiled. Full equivalence and physical operation remain unverified.

## IRQ dos comandos modernos · 01/01/2027 / Modern IRQ command

**Parcial. Não instalar.** O processamento do valor de IRQ usa os campos e callbacks tipados. Os demais comandos modernos ainda contêm código descompilado. [Proveniência](../references/nx809j-zte-tpd/modern-irq-20270101.json).

[2.880 cenários](../validation/zte-tpd-modern-irq-state-20270101.json) passaram em simulação, incluindo falhas de cópia, estados de IRQ e resultados de callbacks. A [regressão](../validation/zte-tpd-modern-irq-suites-20270101.json) reuniu 210 suítes e 922.883 verificações. A contagem inclui verificações estáticas e cenários simulados. A [auditoria](../validation/zte-tpd-modern-irq-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-modern-irq-strict-20270101.json), a [verificação limpa](../validation/zte-tpd-modern-irq-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-modern-irq-btf-layouts-20270101.json) passaram. A [revisão de instalação](../validation/zte-tpd-modern-irq-trial-20270101.json) permanece pendente. Código e vermagic diferem do original.

A [coleta somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) encontrou o original em execução, com Build ID e hash do arquivo iguais à referência. O driver SPI está vinculado a zte_tpd e a entrada de toque está registrada. Não houve instalação da candidata nem teste físico de toque.

**English.** Modern IRQ handling passed modeled checks. The connected device reported the stock build identity and SPI binding. The candidate was not installed or physically tested.

## Reset de hardware · 01/01/2027 / Hardware reset

**Parcial. Não instalar.** O comando de reset preserva os tempos anteriores após chamar o callback e trata a leitura do evento e a configuração do firmware. [Proveniência](../references/nx809j-zte-tpd/hw-reset-ioctl-20270101.json).

[4.608 cenários](../validation/zte-tpd-hw-reset-ioctl-state-20270101.json) coincidiram em simulação. A [regressão](../validation/zte-tpd-hw-reset-ioctl-suites-20270101.json) reuniu 211 suítes e 927.491 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-hw-reset-ioctl-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-hw-reset-ioctl-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-hw-reset-ioctl-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-hw-reset-ioctl-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-hw-reset-ioctl-trial-20270101.json) mantém a instalação pendente. Código e vermagic diferem do original. O reset físico permanece sem teste.

**English.** Hardware reset handling matched modeled cases. The candidate remains partial and uninstalled. Physical reset and full equivalence remain unverified.

## Buffer de informações · 01/01/2027 / Application-info buffer

**Parcial. Não instalar.** A substituição do buffer gerenciado usa o dispositivo de recursos e preserva a ordem das consultas em caso de falha. [Proveniência](../references/nx809j-zte-tpd/info-buffer-20270101.json).

[576 cenários adicionais](../validation/zte-tpd-info-buffer-state-20270101.json) e 8.192 casos de cópia passaram em simulação. A [regressão](../validation/zte-tpd-info-buffer-suites-20270101.json) reuniu 212 suítes e 928.067 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-info-buffer-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-info-buffer-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-info-buffer-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-info-buffer-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-info-buffer-trial-20270101.json) mantém a instalação pendente. Código e vermagic diferem do original.

**English.** Managed buffer replacement passed modeled checks. The candidate remains partial and uninstalled. Physical operation and full equivalence remain unverified.

## Resposta de configuração · 01/01/2027 / Configuration reply

**Parcial. Não instalar.** A resposta de 20 bytes usa os limites do controlador e os campos de previsão tipados. [Proveniência](../references/nx809j-zte-tpd/config-reply-20270101.json).

[10.368 cenários](../validation/zte-tpd-config-reply-state-20270101.json) passaram em simulação. A comparação corrigiu a seleção dos limites e do campo de previsão. A [regressão](../validation/zte-tpd-config-reply-suites-20270101.json) reuniu 213 suítes e 938.435 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-config-reply-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-config-reply-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-config-reply-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-config-reply-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-config-reply-trial-20270101.json) mantém a instalação pendente. Código e vermagic diferem do original.

**English.** The configuration reply passed modeled checks after correcting the field mapping. The candidate remains partial and uninstalled. Physical operation and full equivalence remain unverified.

## Aplicação de configuração · 01/01/2027 / Configuration application

**Parcial. Não instalar.** O comando aplica limites e previsão pelos callbacks tipados e atualiza os parâmetros compartilhados. [Proveniência](../references/nx809j-zte-tpd/config-apply-20270101.json).

[1.416 cenários](../validation/zte-tpd-config-apply-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-config-apply-suites-20270101.json) reuniu 214 suítes e 939.851 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-config-apply-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-config-apply-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-config-apply-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-config-apply-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-config-apply-trial-20270101.json) mantém a instalação pendente. Código e vermagic diferem do original.

**English.** Configuration application passed modeled callback and failure checks. The candidate remains partial and uninstalled. Physical operation and full equivalence remain unverified.

## Buffer compartilhado de configuração · 01/01/2027 / Shared configuration buffer

**Parcial. Não instalar.** A leitura e a escrita agora compartilham a preparação do buffer sob o mutex existente. A alocação, a reutilização e a limpeza em falhas foram comparadas. [Proveniência](../references/nx809j-zte-tpd/config-buffer-20270101.json).

[432 cenários](../validation/zte-tpd-config-buffer-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-config-buffer-suites-20270101.json) reuniu 215 suítes e 940.283 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-config-buffer-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-config-buffer-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-config-buffer-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-config-buffer-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-config-buffer-trial-20270101.json) mantém a instalação pendente.

Código e vermagic diferem do original. O kernel preparado não contém o Module.symvers completo. A ligação usa a tabela restrita de 156 versões verificadas descrita acima, com classes e namespaces da tabela diagnóstica. O BTF foi comparado separadamente. A operação física segue sem teste.

**English.** Shared buffer handling passed modeled checks. The candidate remains partial and uninstalled. The complete kernel Module.symvers is unavailable and physical operation remains unverified.

## Registro e espera de quadros · 01/01/2027 / Queue registration and frame wait

**Parcial. Não instalar.** O registro de tipos e a espera por quadros agora usam rotinas tipadas. [Proveniência](../references/nx809j-zte-tpd/queue-wait-20270101.json).

[112 cenários adicionais](../validation/zte-tpd-queue-wait-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-queue-wait-suites-20270101.json) reuniu 216 suítes e 940.395 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-queue-wait-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-queue-wait-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-queue-wait-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-queue-wait-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-queue-wait-trial-20270101.json) mantém a instalação pendente. O código e vermagic diferem do original. O Module.symvers completo continua indisponível.

A [sondagem somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução, com vínculo SPI e entrada de toque registrada. Não houve teste físico da candidata.

**English.** Queue registration and frame waits passed modeled checks. The original is running on the device. The candidate remains partial and uninstalled.

## Consumo de quadros · 01/01/2027 / Frame consumption

**Parcial. Não instalar.** A retirada do quadro da fila usa a estrutura tipada, libera os dados e o nó, atualiza a contagem e preserva a chamada de habilitação da IRQ. [Proveniência](../references/nx809j-zte-tpd/frame-consume-20270101.json).

[2.592 cenários](../validation/zte-tpd-frame-consume-state-20270101.json) passaram em simulação com cópias, lista e callbacks modelados. A [regressão](../validation/zte-tpd-frame-consume-suites-20270101.json) reuniu 217 suítes e 942.987 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-frame-consume-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-frame-consume-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-frame-consume-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-frame-consume-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-frame-consume-trial-20270101.json) mantém a instalação pendente.

Código e vermagic diferem do original. O Module.symvers completo permanece indisponível. A ligação usa a tabela restrita de 156 versões verificadas descrita acima. A [sondagem somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original em execução e o vínculo SPI. A operação física da candidata segue sem teste.

**English.** Frame consumption passed modeled checks. The original remains bound on the phone. The candidate is partial and uninstalled, with physical operation and full equivalence unverified.

## Resposta de comando · 01/01/2027 / Command response

**Parcial. Não instalar.** A montagem da resposta usa os campos tipados do buffer e do controlador, preservando a ordem dos bytes, o marcador e os códigos de retorno. [Proveniência](../references/nx809j-zte-tpd/send-response-20270101.json) · [Referências consultadas](../references/nx809j-zte-tpd/send-response-sources-20270101.json).

[4.320 cenários](../validation/zte-tpd-send-response-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-send-response-suites-20270101.json) reuniu 218 suítes e 947.307 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-send-response-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-send-response-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-send-response-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-send-response-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-send-response-trial-20270101.json) mantém a instalação pendente.

O código e o vermagic diferem do original. O Module.symvers completo permanece indisponível. A ligação usa a tabela restrita de 156 versões verificadas descrita acima. A [sondagem somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original vinculado ao SPI. A candidata não foi instalada nem testada fisicamente.

**English.** Command response framing passed modeled checks. The candidate remains partial and uninstalled. Full equivalence and physical operation remain unverified.

## Buffer de envio · 01/01/2027 / Send buffer

**Parcial. Não instalar.** O envio e a configuração compartilham a preparação do buffer sob o mutex. A alocação, a reutilização, os erros e a limpeza foram comparados. [Proveniência](../references/nx809j-zte-tpd/send-buffer-20270101.json).

[864 cenários](../validation/zte-tpd-send-buffer-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-send-buffer-suites-20270101.json) reuniu 219 suítes e 948.171 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-send-buffer-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-send-buffer-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-send-buffer-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-send-buffer-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-send-buffer-trial-20270101.json) mantém a instalação pendente.

O código e o vermagic diferem do original. O Module.symvers completo permanece indisponível. A ligação usa a tabela restrita de 156 versões verificadas descrita acima. A [sondagem somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original vinculado ao SPI. Sem instalação ou teste físico da candidata.

**English.** Shared send-buffer handling passed modeled checks. The candidate remains partial and uninstalled. Full equivalence and physical operation remain unverified.

## Fluxo de envio · 01/01/2027 / Send message

**Parcial. Não instalar.** O envio agora reúne a preparação do buffer, a cópia do pedido, o comando, a resposta e a limpeza em uma rotina tipada. A comparação detectou e corrigiu a atualização do tamanho devolvido ao aplicativo. [Proveniência](../references/nx809j-zte-tpd/send-message-20270101.json).

[162 cenários](../validation/zte-tpd-send-message-state-20270101.json) passaram em simulação, incluindo cópias parciais. A [regressão](../validation/zte-tpd-send-message-suites-20270101.json) reuniu 220 suítes e 948.333 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-send-message-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-send-message-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-send-message-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-send-message-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-send-message-trial-20270101.json) mantém a instalação pendente.

O simulador passou a modelar a verificação de endereço do kernel. Código e vermagic diferem do original. O Module.symvers completo permanece indisponível e a ligação usa a tabela restrita de 156 versões verificadas descrita acima. A [sondagem somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original vinculado ao SPI. Sem instalação ou teste físico da candidata.

**English.** The complete send path passed modeled partial-copy checks. The candidate remains partial and uninstalled. Full equivalence and physical operation remain unverified.

## Argumento de ioctl · 01/01/2027 / Ioctl packet

**Parcial. Não instalar.** O argumento nativo de 16 bytes agora tem layout tipado, com cópias e tratamento de falhas pelos mecanismos do kernel. [Proveniência](../references/nx809j-zte-tpd/ioctl-packet-20270101.json).

[64 cenários](../validation/zte-tpd-ioctl-packet-state-20270101.json) passaram em simulação, incluindo cópias parciais. A [regressão](../validation/zte-tpd-ioctl-packet-suites-20270101.json) reuniu 221 suítes e 948.397 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-ioctl-packet-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-ioctl-packet-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-ioctl-packet-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-ioctl-packet-btf-layouts-20270101.json) passaram. A [revisão](../validation/zte-tpd-ioctl-packet-trial-20270101.json) mantém a instalação pendente.

Código e vermagic diferem do original. O Module.symvers completo permanece indisponível. A ligação usa a tabela restrita de 156 versões verificadas descrita acima. A [sondagem somente de leitura](../validation/zte-tpd-device-readonly-20270101.json) confirmou o original vinculado ao SPI. Sem instalação ou teste físico da candidata.

**English.** The native ioctl packet passed modeled checks. The candidate remains partial and uninstalled. Full equivalence and physical operation remain unverified.


## Leitura de quadros / Frame retrieval

A espera por quadros usa a rotina compartilhada. [576 cenários](../validation/zte-tpd-get-frame-state-20270101.json) passaram em simulação. A [regressão](../validation/zte-tpd-get-frame-suites-20270101.json) reuniu 222 suítes e 948.973 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-get-frame-build-20270101.json), a [compilação rigorosa](../validation/zte-tpd-get-frame-strict-20270101.json), a [compilação limpa](../validation/zte-tpd-get-frame-clean-verification-20270101.json) e os [32 layouts BTF](../validation/zte-tpd-get-frame-btf-layouts-20270101.json) passaram. [Proveniência](../references/nx809j-zte-tpd/get-frame-20270101.json). A candidata permanece parcial, sem instalação ou teste físico.

**English.** Frame waiting uses the shared routine. The modeled checks passed. Full equivalence and physical operation remain unverified.


## Cópia de quadros / Frame copy

A cópia de quadros usa a API de cópia do kernel. [360 cenários](../validation/zte-tpd-frame-copy-state-20270102.json) passaram em simulação. A [regressão](../validation/zte-tpd-frame-copy-suites-20270102.json) reuniu 223 suítes e 949.333 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-frame-copy-build-20270102.json), a [compilação rigorosa](../validation/zte-tpd-frame-copy-strict-20270102.json), a [compilação limpa](../validation/zte-tpd-frame-copy-clean-verification-20270102.json) e os [32 layouts BTF](../validation/zte-tpd-frame-copy-btf-layouts-20270102.json) passaram. [Proveniência](../references/nx809j-zte-tpd/frame-copy-20270102.json). A candidata permanece parcial, sem instalação ou teste físico.

**English.** Frame copying uses the kernel user-copy API. The modeled checks passed. Full equivalence and physical operation remain unverified.


## Tipos de relatório / Queued types

O registro agora reúne a validação do pedido, a cópia da tabela e o registro dos callbacks. [2.304 cenários](../validation/zte-tpd-queued-types-state-20270102.json) passaram em simulação. A [regressão](../validation/zte-tpd-queued-types-suites-20270102.json) reuniu 223 suítes e 949.333 verificações estáticas e simuladas. A [auditoria](../validation/zte-tpd-queued-types-build-20270102.json), a [compilação rigorosa](../validation/zte-tpd-queued-types-strict-20270102.json), a [compilação limpa](../validation/zte-tpd-queued-types-clean-verification-20270102.json) e os [32 layouts BTF](../validation/zte-tpd-queued-types-btf-layouts-20270102.json) passaram. [Proveniência](../references/nx809j-zte-tpd/queued-types-20270102.json). A candidata permanece parcial, sem instalação ou teste físico.

**English.** Queued report type registration passed modeled checks. Full equivalence and physical operation remain unverified.
