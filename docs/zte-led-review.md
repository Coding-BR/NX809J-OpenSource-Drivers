# zte_led · Encerramento e firmware / Shutdown and firmware

[Dados / Data](../validation/zte-led-review.json) · [Fonte / Source](../drivers/zte_led/) · [Certificado público / Public certificate](../certificates/coding-br-zte-led.pem)

## Português

**Estado: candidato experimental revisado e assinado localmente. Sem instalação ou teste físico.** O módulo controla o LED RGB Awinic AW22XXX por I²C. O painel registra o estado observado no aparelho separadamente.

### Alterações

- A remoção retira as interfaces proc/sysfs e a classe LED, libera a IRQ quando solicitada, cancela o temporizador, encerra a thread de padrões e aguarda os cinco trabalhos antes de liberar o cliente zlog e a estrutura.
- As solicitações de firmware agora são síncronas dentro dos trabalhos. Assim, `cancel_work_sync` aguarda também o processamento do firmware. O encerramento pode esperar pelo tempo limite do carregador de firmware.
- Os trabalhos e o temporizador são inicializados antes da exposição das interfaces. A limpeza também cobre falhas posteriores no probe. Os nomes fixos de configuração passaram a ser constantes, eliminando sua alocação e seu vazamento.
- O caminho de programação da memória do controlador exige a opção de carga `allow_firmware_flash=1`, desativada por padrão. Falhas de I²C na pré-verificação impedem a programação. A pré-verificação ainda altera registradores voláteis do controlador.

### Evidências e limites

A compilação ARM64 passou. Dos 62 símbolos importados pelo original, 61 permanecem com CRC igual na tabela diagnóstica. `request_firmware_nowait` foi substituído por `request_firmware`. Os novos símbolos incluem os de cancelamento, thread e zlog. O CRC de `zlog_unregister_client` também aparece em módulos originais coletados. A tabela diagnóstica inclui a ponte zlog. A tabela completa do fabricante e `vmlinux` não estão disponíveis. O compilador e o `vermagic` diferem do original.

Os testes locais passaram com ASan e UBSan, incluindo erros de I²C, bloqueio da gravação, pré-verificação compatível, falha de probe e parada da thread. Um teste com pthreads simula uma solicitação bloqueada e verifica que a limpeza aguarda o trabalho. Esse teste usa implementações simuladas das primitivas do kernel. A suíte do projeto passou em 14 candidatos; `zte_tpd` continua sem suíte.

A assinatura CMS foi verificada com o certificado público Coding-BR. A confiança pelo kernel não foi demonstrada. A chave privada fica fora do repositório em `~/.local/share/nx809j/keys/zte_led/`.

**Ainda não está pronto para instalação.** O caminho de gravação opcional ainda precisa de auditoria de erros durante a programação e de exclusão mútua com outros acessos I²C. A interface de registradores e os arquivos de configuração também podem escrever no controlador. O bloqueio padrão cobre o caminho dedicado de flash, sem garantir bloqueio de toda escrita. Faltam testes no kernel real, nos ciclos de vínculo e desvínculo, suspensão e no LED físico.

## English

**Status: experimental candidate reviewed and signed locally. No installation or physical test.** The module controls the Awinic AW22XXX RGB LED over I²C. The dashboard separately records the observed device state.

### Changes

- Removal withdraws proc/sysfs and the LED class device, releases the requested IRQ, cancels the timer, stops the pattern thread and drains all five work items before releasing the zlog client and device state.
- Firmware requests now run synchronously inside work items. `cancel_work_sync` therefore also waits for firmware processing. Removal may wait for the firmware loader timeout.
- Work items and the timer are initialized before interfaces are exposed. Cleanup also covers later probe failures. Fixed configuration names are now constants, removing their allocation and leak.
- Controller flash programming requires the load option `allow_firmware_flash=1`, disabled by default. I²C failures during precheck prevent programming. The precheck still changes volatile controller registers.

### Evidence and limits

The ARM64 build passed. Of the 62 original imports, 61 remain with matching CRCs in the diagnostic table. `request_firmware_nowait` was replaced with `request_firmware`. New imports include cancellation, thread and zlog symbols. The `zlog_unregister_client` CRC also appears in collected original modules. The diagnostic table includes the zlog bridge. The complete vendor table and `vmlinux` are unavailable. The compiler and `vermagic` differ from stock.

Local ASan and UBSan tests passed, including I²C errors, flash blocking, matching precheck, probe failure and thread shutdown. A pthread test simulates a blocked firmware request and checks that cleanup waits for the work item. It uses simulated kernel primitives. The project suite passed for 14 candidates; `zte_tpd` still has no suite.

CMS verification succeeded with the Coding-BR public certificate. Kernel trust has not been demonstrated. The private key remains outside the repository at `~/.local/share/nx809j/keys/zte_led/`.

**Not ready for installation.** The optional programming path still needs an audit of errors during programming and mutual exclusion with other I²C accesses. The register interface and configuration files can also write to the controller. The default block covers the dedicated flash path and does not prevent every write. Real-kernel, bind/unbind, suspend and physical LED tests remain outstanding.

## Repetir / Reproduce

~~~sh
mkdir -p .build
gcc -std=gnu11 -O1 -g -DZTE_LED_THREADED_TEST -pthread \
  -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zte_led/tests/host_test.c -o .build/zte-led-threaded
UBSAN_OPTIONS=halt_on_error=1 .build/zte-led-threaded
python3 tests/run_host.py
~~~

For an ARM64 build, provide a prepared kernel source and output, the diagnostic symbol table including the zlog bridge, and the original module. The build script writes only to a new local directory.

~~~sh
KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/output \
SYMVERS=/path/to/diagnostic.symvers STOCK=/path/to/zte_led.ko \
OUT=/tmp/zte-led-review-new tools/build_zte_led_review.sh
~~~
