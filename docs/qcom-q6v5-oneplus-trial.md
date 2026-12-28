# qcom_q6v5 · Tentativa parcial / Partial trial

## Português

A nova tentativa ajusta também o tempo de espera do ping para 1.000 ms conforme a desmontagem do original. Usa a base OnePlus SM8850 e adapta os marcadores de subsistema, a integração ZLOG e a fila de recuperação a partir da análise do módulo original. A comparação bruta coincidiu em **18/22 funções**, contra 9/22 na tentativa OnePlus anterior. A comparação normalizada de execução ainda diverge.

Os 47/47 CRCs importados coincidem com a tabela diagnóstica usada na compilação. Os 13/13 CRCs exportados coincidem. A sondagem de 262 variantes locais encontrou `u8 get_ss_panic_buf_byte(void)` e `void set_ss_panic_buf_byte(u8 val)`, que reproduzem os CRCs e os bytes dos dois auxiliares. A revisão dos caminhos de falha e inicialização continua necessária. Os provedores de três símbolos QMP e três SMEM foram atribuídos por inferência. As dependências declaradas coincidem como conjunto.

A análise Ghidra de quatro funções orientou a ordem do registro ZLOG e do tratamento da pilha de falha. As 22/22 funções também coincidem na contagem de chamadas externas diretas por destino. Passaram 13 verificações simuladas dos marcadores e 6 cenários de interrupção com serviços simulados. Concorrência, recuperação real e integração ZLOG no kernel continuam sem teste. A candidata não foi assinada nem instalada. Nada foi gravado no smartphone.

## English

The new trial also sets the ping timeout to 1,000 ms as observed in stock disassembly. It uses the OnePlus SM8850 source and adapts subsystem markers, ZLOG integration and the recovery queue based on stock binary analysis. Raw comparison matched **18/22 functions**, up from 9/22 in the earlier OnePlus trial. Normalized runtime comparison still differs.

All 47 import CRCs match the diagnostic table used for the build. All 13 export CRCs match. A local search of 262 type variants found `u8 get_ss_panic_buf_byte(void)` and `void set_ss_panic_buf_byte(u8 val)`, matching the two helper CRCs and raw bytes. Crash and initialization paths need further review. Three QMP and three SMEM provider assignments are inferred. The declared dependency sets match.

Ghidra analysis of four functions guided ZLOG registration and crash stack ordering. All 22/22 functions also match in direct external call counts by target. Thirteen simulated marker checks and six mocked interrupt scenarios passed. Real concurrency, recovery and kernel ZLOG integration remain untested. The candidate was not signed or installed. Nothing was written to the smartphone.

[Fontes / Sources](../references/nx809j-qcom-q6v5-oneplus/SOURCE.md) · [Código / Code](../drivers/qcom-q6v5-oneplus-trial/) · [Resumo / Summary](../validation/qcom-q6v5-oneplus-trial.json) · [Funções / Functions](../validation/qcom-q6v5-oneplus-functions.json) · [Execução / Runtime](../validation/qcom-q6v5-oneplus-runtime.json) · [CRCs](../validation/qcom-q6v5-oneplus-versions.json) · [Chamadas / Calls](../validation/qcom-q6v5-oneplus-calls.json) · [Tipos / Types](../validation/qcom-q6v5-marker-type-probe.json) · [Ghidra](../validation/qcom-q6v5-ghidra-review.json) · [Interrupções / Interrupts](../validation/qcom-q6v5-oneplus-host-irq-test.txt)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_q6v5.ko PROVIDERS=/path/stock-modules OUT=/tmp/q6v5-trial \
TEST_PYTHON=python3 bash tools/build_qcom_q6v5_oneplus_trial.sh
~~~

Use uma pasta nova sem espaços ou parênteses. Nunca carregue a candidata parcial. / Use a new directory without spaces or parentheses. Never load the partial candidate.
