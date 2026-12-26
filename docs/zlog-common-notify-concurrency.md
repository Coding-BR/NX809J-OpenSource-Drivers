# zlog_common · Notificações concorrentes / Concurrent notifications

> [Ensaio posterior / Subsequent soak and fault tests](zlog-common-soak-faults.md).

[Resultados / Results](../validation/zlog-common-notify-concurrency.json) · [Fonte / Source](../tests/kernel/zlog_notify_concurrency/) · [Testes anteriores / Previous tests](zlog-common-concurrency-delivery.md)

## Português

**O teste de notificações concorrentes passou no kernel real do NX809J.** Oito threads fizeram 800 chamadas de notificação para quatro clientes exclusivos. A instrumentação observou quatro escritas correspondentes com retorno de sucesso, zero erros de escrita e reset dos clientes.

Notificações repetidas podem ser agrupadas pelo driver. O resultado confirma o processamento dos quatro clientes neste ensaio. A contagem de escritas não representa entrega individual das 800 chamadas. A sonda verificou também o término do trabalho observado e não detectou perda de instâncias dos kretprobes.

O teste usou a fila global de trabalho do driver e pode ter reagendado trabalho pendente. Os eventos de teste foram enviados à fila compartilhada. A sonda temporária foi descarregada e seu arquivo removido. O driver principal e as partições foram conferidos novamente. Nenhuma partição foi gravada nesta etapa.

A equivalência integral continua sem comprovação. Carga prolongada, falhas de alocação e todas as combinações de consumidores permanecem sem teste no aparelho.

### Compilação local

~~~sh
export KERNEL_SOURCE=/caminho/para/kernel
export KERNEL_OUT=/caminho/para/build
export SYMVERS=/caminho/para/symvers-diagnostico
export BRIDGE_SYMVERS=/caminho/para/bridge-exports.symvers
TEST=notify_concurrency OUT="$PWD/.build/zlog-notify-concurrency-new" bash tools/build_zlog_runtime_test.sh
~~~

O script apenas compila no computador. O carregamento exige autorização específica. A sonda depende de kretprobes e pode preservar clientes até a reinicialização se o processamento não terminar com segurança.

## English

**Concurrent notifications passed on the real NX809J kernel.** Eight threads made 800 notification calls for four private clients. Instrumentation observed four successful matching writes, zero write errors and client resets.

Repeated notifications may be coalesced. The result confirms processing for all four test clients in this run. It does not imply 800 individual deliveries. No missed kretprobe instances were detected.

The test used the driver's global workqueue and may have rescheduled pending work. Test events entered the shared queue. The temporary module and file were removed, and the main driver identity and partition hashes were checked again. No partition was written.

Full equivalence remains unproven. Prolonged load, allocation failures and all consumer combinations remain untested on the device. The command above builds the probe locally. Loading requires specific authorization.
