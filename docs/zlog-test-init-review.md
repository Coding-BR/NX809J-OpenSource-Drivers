# zlog_test · correção parcial da inicialização / Partial initialization fix

## Português

A [variante](../variants/zlog-test-init-review/) verifica cada alocação de fila. Se uma falhar, destrói as filas já criadas e retorna `-ENOMEM`. Se o registro do callback falhar, destrói as cinco filas e propaga o erro. O registro ocorre depois da criação de todas as filas.

A [emulação ARM64](../validation/zlog-test-init-review/init.json) cobre as cinco posições de falha de alocação, a falha de registro e a inicialização bem-sucedida. Nas seis falhas, a variante libera os recursos criados e retorna erro. O original retorna sucesso. Duas compilações da variante foram idênticas.

**A variante continua sem condições de instalação.** O caminho de saída bem-sucedida permanece igual ao original e ainda não libera filas nem remove callbacks. A [revisão de ciclo de vida](zlog-test-lifetime-review.md) explica a dependência de uma interface segura no provedor. A variante também acrescenta a importação `destroy_workqueue`. Seu CRC `0xc3325950` foi gerado de `kernel/workqueue.c` na árvore local do projeto, SHA-256 `192be8175ff7fed8445758f98a18fc67e88245801ee75f84378af82fda3dd46e`. Os 18 CRCs anteriores coincidem na tabela de diagnóstico. As seções de execução ainda divergem.

## English

The [variant](../variants/zlog-test-init-review/) checks each workqueue allocation. On failure it destroys previously created queues and returns `-ENOMEM`. If callback registration fails, it destroys all five queues and propagates the error. Registration follows successful queue creation.

[ARM64 emulation](../validation/zlog-test-init-review/init.json) covers all five allocation failure positions, registration failure and successful initialization. In the six failure cases the variant frees created resources and returns an error. Stock returns success. Two builds of the variant matched.

**The variant remains unfit for installation.** Successful unload is unchanged and still leaves queues and callbacks behind. The [lifetime review](zlog-test-lifetime-review.md) explains the required provider interface. The variant adds the `destroy_workqueue` import. CRC `0xc3325950` was generated from the project's local `kernel/workqueue.c`, SHA-256 `192be8175ff7fed8445758f98a18fc67e88245801ee75f84378af82fda3dd46e`. The 18 previous CRCs match in the diagnostic table. Runtime sections still differ.

## Origem e reprodução / Source and reproduction

O código deriva de [zlog_test](../drivers/zlog_test/) e da [análise original](../references/nx809j-zlog-test/SOURCE.md), GPL-2.0-only. / The code derives from the local reconstruction and original ELF analysis, GPL-2.0-only.

- Fonte / Source SHA-256 `3f5294da589462c97402a2e6cd13058c64f389a479ea09bce978040e8bb01b52`
- Compilação / Build SHA-256 `f83231418e3fe3b1de7678406d3a614f765b77939f049f60cbbcf25b54266391`
- [CRCs](../validation/zlog-test-init-review/versions.json) · [Runtime](../validation/zlog-test-init-review/runtime.json)

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
PROVIDERS=/path/diagnostic-with-zte-misc.symvers STOCK=/path/zlog_test.ko \
OUT=/tmp/new-zlog-init-review TEST_PYTHON=/path/venv/bin/python \
bash tools/build_zlog_test_init_review.sh
~~~

A tabela de diagnóstico inclui o CRC original de `zte_misc_register_callback`, conforme a [revisão anterior](zlog-test-review.md). A emulação usa serviços de kernel simulados e não comprova concorrência real. / The diagnostic table includes the stock callback CRC. Kernel services are mocked and real concurrency remains untested.
