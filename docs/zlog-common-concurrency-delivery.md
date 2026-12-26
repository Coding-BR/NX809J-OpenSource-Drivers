# zlog_common · Concorrência e entrega / Concurrency and delivery

> [Teste posterior de notificações concorrentes aprovado / Subsequent concurrent notification test passed](zlog-common-notify-concurrency.md).

[Resultados / Results](../validation/zlog-common-concurrency-delivery.json) · [Concorrência / Concurrency](../tests/kernel/zlog_concurrency/) · [Entrega / Delivery](../tests/kernel/zlog_delivery/) · [Implantação / Deployment](zlog-common-deployment.md)

## Português

**Os dois testes passaram no kernel real do NX809J.** As sondas foram descarregadas e seus arquivos temporários removidos. O driver Coding-BR permaneceu ativo com a mesma identidade e os mesmos hashes de partição.

### Concorrência

O teste criou oito threads e nove clientes exclusivos, incluindo um cliente compartilhado pelas threads. Cada thread realizou 2.000 ciclos de gravação e reset em seu cliente e no cliente compartilhado. O resultado foi 16.000 ciclos e 64.000 chamadas de gravação ou reset. A sonda também conferiu o registro duplicado do cliente compartilhado.

O tempo observado foi 15.415.000 ns para a janela medida. Esse valor depende da carga e da instrumentação e não representa um limite de desempenho do driver. As notificações não foram disparadas durante a carga de concorrência.

### Entrega

Já havia um leitor com `/dev/zlog_exception` aberto. Uma sonda temporária observou o retorno de `zlog_read` e identificou o prefixo e o marcador do evento de teste no buffer entregue ao leitor. A sonda não abriu o dispositivo nem consumiu registros da fila. Ela pode gerar até dois eventos identificados para permitir que um leitor que já estava bloqueado inicie outra leitura.

O acesso ao buffer usa leitura sem falha de página e verifica primeiro o prefixo do teste. A sonda não guarda conteúdo de outros registros. A confirmação cobre a cópia ao buffer do leitor. O processamento posterior pelo aplicativo não foi verificado.

A notificação usa a fila de trabalho global do driver e pode reagendar trabalho pendente. A entrega depende de um leitor ativo e da disponibilidade de kretprobes. Testes concorrentes de notificações e todos os caminhos de erro continuam pendentes. A equivalência integral permanece sem comprovação.

### Recompilar as sondas

O script compila somente no computador. Informe a árvore e saída de kernel preparadas, a tabela diagnóstica de símbolos e a tabela da ponte de ABI. Use um diretório novo sem espaços para cada compilação.

~~~sh
export KERNEL_SOURCE=/caminho/para/kernel
export KERNEL_OUT=/caminho/para/build
export SYMVERS=/caminho/para/symvers-diagnostico
export BRIDGE_SYMVERS=/caminho/para/bridge-exports.symvers
TEST=concurrency OUT="$PWD/.build/zlog-concurrency-new" bash tools/build_zlog_runtime_test.sh
TEST=delivery OUT="$PWD/.build/zlog-delivery-new" bash tools/build_zlog_runtime_test.sh
~~~

As sondas usadas foram assinadas com o certificado local Coding-BR. O carregamento no kernel exige autorização específica.

## English

**Both tests passed on the real NX809J kernel.** Temporary modules were unloaded and their files removed. The main Coding-BR driver remained live with matching identity and partition hashes.

Eight threads completed 16,000 cycles across private and shared test clients, totaling 64,000 record or reset calls. Duplicate registration of the shared client was checked. The measured window was 15,415,000 ns, which is sensitive to system load. Notifications were not stressed concurrently.

An existing reader already had the shared device open. A temporary kretprobe matched the test marker in the user buffer after `zlog_read` returned. The test did not open or consume the shared device. It may emit up to two labeled events to allow an already-blocked reader to enter another read. It checks the test prefix first using no-fault access and retains no other log contents.

This verifies copying to the existing reader's buffer. Subsequent application processing, concurrent notification stress and all error paths remain unverified. Notifications use the global workqueue and can reschedule pending work. Full equivalence remains unproven.
