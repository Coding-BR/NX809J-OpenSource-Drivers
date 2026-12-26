# Inicialização automática do NX809J Lab

[Voltar ao painel](../README.md#painel-do-projeto)

## Diagnóstico

No teste de reinicialização do NX809J, a ROM entregou o evento de boot à fila, mas o AutoLaunch descartou a entrega ao `BootReceiver`. O log registrou `Broadcast SelfStart BlockResult = true` e o motivo `not using more than two days`. Essa é a justificativa registrada pela ROM. O receptor funcionou em um teste com evento enviado pelo ADB.

## Correção validada

O auxiliar independente em [lab-app/boot](../lab-app/boot/) usa a etapa de serviço do Magisk. Após a conclusão do boot e o desbloqueio do usuário 0, ele inicia a atividade sem janela do Lab, verifica o serviço e o socket local. Há até três tentativas. O auxiliar espera até 30 minutos pelo desbloqueio e grava um registro local em `/data/adb/nx809j-lab-boot.log`.

A instalação no aparelho adicionou um script executável em `/data/adb/service.d/nx809j-lab-boot.sh`. Nenhum módulo de kernel ou módulo Magisk foi instalado para essa correção. O script usa o contexto root `u:r:su:s0` para a chamada ao Android. SELinux permaneceu enforcing.

Após a reinicialização, o serviço ficou ativo antes de qualquer chamada ao cliente USB. O cliente confirmou root e leitura de informações. Consulte a [evidência resumida](../validation/boot-autostart.json).

### Instalar ou remover o auxiliar

Com Magisk e root autorizados, na raiz do projeto

~~~bash
python3 lab-app/boot/install.py install
python3 lab-app/boot/install.py remove
~~~

A remoção impede o acionamento pelo auxiliar nos próximos boots. Ela não desliga um serviço já ativo. O instalador recusa sobrescrever ou remover arquivos sem a identificação do auxiliar.

Para consultar o registro

~~~bash
adb shell 'su -c "cat /data/adb/nx809j-lab-boot.log"'
python3 lab-app/client.py status
~~~

O cliente USB também pode iniciar o serviço quando ele estiver parado. Esse acionamento conta como recuperação pelo USB e não deve ser usado para comprovar o início automático.

## English

The ROM's AutoLaunch policy skipped the boot broadcast for the Lab. A standalone Magisk late-start script now waits for boot and user unlock, starts the windowless Lab bootstrap and checks the service and local socket. It was tested across a reboot without invoking the USB client. The helper can be removed with the command above. No kernel module or Magisk module was installed for this fix.

The [Magisk boot script documentation](https://topjohnwu.github.io/Magisk/guides.html#boot-scripts) describes general scripts in `service.d`.
