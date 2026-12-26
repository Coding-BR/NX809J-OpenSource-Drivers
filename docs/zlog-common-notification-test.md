# zlog_common · Teste de notificação / Notification test

> [Concorrência e entrega aprovadas posteriormente / Subsequent concurrency and delivery tests](zlog-common-concurrency-delivery.md).

[Registro / Record](../validation/zlog-common-deployment.json) · [Fonte da sonda / Probe source](../tests/kernel/zlog_notify/coding_br_zlog_notify.c) · [Resultado anterior / Previous test](zlog-common-deployment.md)

## Português

**A notificação do cliente de teste passou no kernel real do NX809J.** A sonda temporária criou um cliente exclusivo, gravou uma mensagem identificada e solicitou uma notificação. Um kretprobe temporário observou a chamada correspondente a `zlog_write_internal` e confirmou que o retorno correspondia ao tamanho enviado. A sonda também observou o reset do cliente e chamou sua remoção.

O kernel registrou `Coding-BR zlog notify: PASS event written and client reset`. O módulo de teste foi descarregado, o arquivo temporário removido e a identidade do driver principal conferida novamente. Nenhuma partição foi gravada nesta etapa.

### Alcance e limites

A sonda verifica o prefixo e o marcador exclusivos do teste. Ela não armazena conteúdo de outros eventos. A escrita envia um evento à fila compartilhada de `zlog_exception`, que pode ser lido por um consumidor normal. A sonda não lê essa fila. A notificação utiliza a fila de trabalho global do driver e pode reagendar trabalho pendente de outros clientes.

O teste confirma a passagem pelo processamento e o retorno da escrita. A entrega a um leitor, a concorrência intensa e a equivalência completa continuam sem comprovação. A sonda depende de kretprobes disponíveis e encerra sem notificar se não puder registrar a instrumentação.

### Compilação local

O script compila somente no computador. Informe a árvore de kernel preparada, a saída de build, a tabela diagnóstica e a tabela da ponte de ABI. Use um diretório novo sem espaços.

~~~sh
export KERNEL_SOURCE=/caminho/para/kernel
export KERNEL_OUT=/caminho/para/build
export SYMVERS=/caminho/para/symvers-diagnostico
export BRIDGE_SYMVERS=/caminho/para/bridge-exports.symvers
export OUT="$PWD/.build/zlog-notify-new"
bash tools/build_zlog_notify.sh
~~~

O artefato do teste foi assinado com o certificado local Coding-BR. O kernel precisa aceitar a assinatura e permitir a instrumentação. Carregar a sonda altera temporariamente o estado do kernel e requer autorização específica. Em caso de timeout após o início do processamento, a sonda preserva o cliente para evitar reutilizar um slot possivelmente em uso. Uma reinicialização remove esse estado.

## English

**The private-client notification passed on the real NX809J kernel.** The temporary probe registered a private client, recorded a labeled message and requested notification. A temporary kretprobe matched the test event and checked that `zlog_write_internal` returned the submitted length. The client reset was observed and unregister was called.

The kernel logged the PASS message above. The test module was unloaded and its temporary file removed. The main driver identity was checked afterward. No partition was written.

The event enters the shared `zlog_exception` queue. Normal consumers may read it. The test does not read the queue or retain other event contents. Notification uses the driver's global workqueue and may reschedule pending work for other clients. Delivery to a reader, heavy concurrency and full equivalence remain unverified.

The build command above creates the ARM64 test module locally. It needs an accepted signature and working kretprobes. Loading it requires specific authorization. If processing times out after the worker may have taken the client, the probe retains that slot until reboot to avoid unsafe reuse.
