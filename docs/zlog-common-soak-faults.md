# zlog_common · Ensaio prolongado e falhas / Soak and fault tests

[Resultados / Results](../validation/zlog-common-soak-faults.json) · [Sonda / Probe](../tests/kernel/zlog_soak/) · [Testes locais / Host tests](../drivers/zlog_common/tests/host_test.c)

## Português

**O ensaio de 60 segundos passou no kernel do NX809J.** Quatro threads realizaram 19.094 ciclos de gravação e reset. Foram observadas 44 notificações com 44 escritas bem-sucedidas e zero erros de escrita. A maior espera de notificação observada foi de 223,8 ms, incluindo o atraso programado da fila.

A sonda usou quatro clientes exclusivos e instrumentação temporária. Os eventos entraram na fila compartilhada. O módulo e o arquivo temporários foram removidos. Os hashes das partições e a identidade do driver foram conferidos depois do ensaio. Nenhuma partição foi gravada.

### Falhas simuladas no computador

Os testes locais passaram com AddressSanitizer e UndefinedBehaviorSanitizer. O teste adicional simulou 200 falhas de alocação no processamento e 200 erros de escrita. Conferiu que o cliente seguinte continuou sendo processado e que os buffers e flags dos clientes afetados foram reiniciados.

Nesses caminhos, o candidato reinicia o registro afetado sem repetir a escrita. Uma falha pode causar perda daquele registro. A injeção de falhas foi feita somente no computador. Não foi alterada a política de memória do smartphone.

### Reproduzir

~~~sh
bash tools/run_zlog_fault_tests.sh
~~~

Para compilar a sonda ARM64, use as variáveis de build descritas no [teste de notificações concorrentes](zlog-common-notify-concurrency.md) e execute

~~~sh
TEST=soak OUT="$PWD/.build/zlog-soak-new" bash tools/build_zlog_runtime_test.sh
~~~

O script apenas compila. O carregamento da sonda exige autorização específica.

### Limites

O ensaio cobre esta duração e carga. Falhas de alocação no kernel real, carga prolongada por horas e todas as combinações de consumidores continuam sem comprovação. A equivalência integral permanece em aberto.

## English

**The 60-second soak passed on the NX809J kernel.** Four threads completed 19,094 record/reset cycles and 44 notifications. All 44 matching writes succeeded. The maximum observed notification wait was 223.8 ms, including the configured queue delay.

The temporary probe and file were removed. The driver identity and partition hashes matched afterward. No partition was written.

Host tests passed with AddressSanitizer and UndefinedBehaviorSanitizer. They simulated 200 worker allocation failures and 200 write errors, checking that the next client still ran and affected clients were reset. The candidate resets the affected record without retrying the write, so a failure can lose that record. Fault injection was confined to the host.

The commands above reproduce the host test and build the ARM64 probe locally. Loading the probe requires specific authorization. Real-kernel allocation failures, hours of load and every consumer combination remain unverified. Full equivalence remains unproven.
