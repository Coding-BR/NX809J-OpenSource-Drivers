# NX809J Lab

[English](#english) · [Português](#português)

## Português

A versão 0.4.0 funciona como serviço local de diagnóstico, sem tela, ícone no lançador ou botão de ativação. O Android exige uma notificação de serviço em primeiro plano. O aplicativo não solicita permissão de notificações.

O serviço recebe o evento de inicialização do Android e o evento de atualização do aplicativo. A ROM do NX809J bloqueou o início por autoinicialização durante uma atualização. Por isso, o cliente USB também inicia o serviço automaticamente, quando necessário, por uma atividade sem janela. A ROM bloqueou o evento de boot do Lab. O [auxiliar Magisk](../docs/boot-autostart.md) corrigiu o início automático e foi validado após reiniciar sem acionar o cliente USB.

O auxiliar independente do Magisk foi validado para iniciar o serviço após reiniciar. Veja a [configuração e remoção](../docs/boot-autostart.md).

O Lab 0.4.0 também expõe uma consulta Android somente de leitura em
`content://dev.nx809j.lab.probe/gyro` para o jogo. Ela retorna apenas os valores
fixos da variante isolada. Consulte a [integração](../docs/game-probe-integration.md).

### Consultar

Com o aparelho conectado por ADB, execute na raiz do projeto.

~~~bash
python3 lab-app/client.py status
python3 lab-app/client.py read original gyro x
python3 lab-app/client.py sample both --seconds 8
~~~

O estado informa `root_available` e `information_available`. O segundo campo verifica a leitura do atributo original `gyro_x` com root. A coleta de sensores usa o SensorManager do Android. O serviço aceita apenas consultas de atributos conhecidos e amostras de 1 a 10 segundos. Não oferece comandos livres nem escrita em atributos.

O cliente usa um socket local autenticado por token privado e remove o encaminhamento ADB ao terminar. A versão de depuração permite recuperar o token com `run-as`. O Magisk pode solicitar root se a autorização ainda não tiver sido concedida.

### Compilar e iniciar

Requer Java, Python 3, Android SDK Platform 36 e Build Tools 35.0.0.

~~~bash
./lab-app/build.sh
~~~

O APK fica em `.build/lab-app/nx809j-lab-debug.apk`. A chave de depuração em `.build/lab-app/debug.jks` deve permanecer privada. Após instalar uma versão autorizada, o cliente USB inicia o serviço se necessário. Para iniciar manualmente sem abrir uma tela

~~~bash
adb shell am start -W -n dev.nx809j.lab/.StartServiceActivity
~~~

Os [testes da versão 0.2.0](../validation/lab-app-device-tests.txt) incluíam escrita e restauração na variante isolada. A versão 0.3.3 removeu essa operação do serviço. Os registros anteriores permanecem como histórico.

## English

Version 0.4.0 runs as a local diagnostic service without a screen, launcher icon or activation button. Android requires a foreground-service notification. The app does not request notification permission.

The service handles Android boot and package-update broadcasts. The NX809J ROM blocked autostart during an update. The USB client therefore starts the service automatically through a windowless activity when needed. The ROM blocked the Lab boot broadcast. The [Magisk helper](../docs/boot-autostart.md) fixed autostart and passed a reboot test without invoking the USB client.

The standalone [Magisk helper](../docs/boot-autostart.md) passed the reboot test. Use the commands above to check root and information availability, read known attributes and sample Android sensors. `information_available` checks whether root can read the original `gyro_x` attribute. The service is read-only, with no arbitrary commands or attribute writes. The USB client uses an authenticated local socket and removes its ADB forwarding when done.

Build with `./lab-app/build.sh`. The debug signing key is private. Earlier version 0.2.0 validation included isolated probe writes and restoration. Those operations were removed from the service in 0.3.3.
