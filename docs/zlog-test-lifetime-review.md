# zlog_test · ciclo de vida / Resource lifetime

[Correção parcial da inicialização / Partial initialization fix](zlog-test-init-review.md)

## Português

**Instalação bloqueada.** A [candidata parcial](zlog-test-review.md) e o ELF original apresentam o mesmo problema nos seis cenários de ciclo de vida simulados. A saída não destrói as cinco filas de trabalho. Com a função ativada, as cinco tarefas ainda estão pendentes no modelo. A saída também não remove os callbacks registrados em `zte_misc`.

A inicialização retorna sucesso mesmo quando a alocação de uma fila ou o registro do callback falha. No cenário de alocação com falha, a ativação tenta enfileirar uma tarefa usando uma fila nula. O teste intercepta essa chamada sem executá-la no kernel.

A [sondagem de ciclo de vida](../validation/zlog-test-lifetime-review.json) compara o original e a candidata em ARM64 com serviços simulados. O resultado não demonstra uma falha observada no aparelho. Não houve instalação ou carregamento.

O provedor original `zte_misc` examinado exporta `zte_misc_register_callback` e `zte_misc_get_node_val`, sem uma função de desregistro. A [implementação local do provedor](../drivers/zte_misc/zte_misc.c) guarda ponteiros de callback e os utiliza nos caminhos de leitura e escrita. Uma correção que permita descarregar com segurança precisa definir como impedir novas chamadas e aguardar chamadas em andamento antes de liberar o módulo. Destruir apenas as filas não resolve o tempo de vida desses ponteiros. A próxima etapa é revisar e testar essa interface em conjunto com o provedor antes de preparar qualquer ensaio físico.

## English

**Installation blocked.** The [partial candidate](zlog-test-review.md) and stock ELF exhibit the same issue in six simulated lifecycle cases. Exit does not destroy the five workqueues. When enabled, five jobs remain pending in the model. Exit also does not unregister the callbacks stored by `zte_misc`.

Initialization returns success even after queue allocation or callback registration fails. After an allocation failure, enabling attempts to queue work using a null queue. The test intercepts the call without executing it in the kernel.

The [lifecycle test](../validation/zlog-test-lifetime-review.json) compares stock and candidate in ARM64 emulation with mocked services. No device failure was observed and no module was installed or loaded.

The examined stock `zte_misc` provider exports `zte_misc_register_callback` and `zte_misc_get_node_val`, with no unregister function. The [local provider implementation](../drivers/zte_misc/zte_misc.c) stores callback pointers and invokes them on read and write paths. Safe unloading requires a way to prevent new calls and wait for in-flight calls before releasing the module. Destroying the queues alone does not resolve callback lifetime. Review and test the provider interface together with the consumer before preparing a physical trial.

## Reproduzir / Reproduce

Compile a candidata conforme o [guia anterior](zlog-test-review.md). / Build the candidate using the [previous guide](zlog-test-review.md).

~~~sh
/path/venv/bin/python tools/test_zlog_test_lifetime.py \
  --stock /path/zlog_test.ko --candidate /path/candidate/zlog_test.ko
~~~
