# NX809J Lab

## Português

Protótipo Android para consultar os atributos de sensibilidade do NX809J pelo USB. O aplicativo inicia uma ponte local após o usuário tocar em **Iniciar ponte local** e conceder root ao Magisk. O cliente usa ADB para encaminhar uma porta temporária até um socket local do aplicativo. Um token aleatório autentica cada solicitação e fica no armazenamento privado do aplicativo.

### Recursos

- `sample both|accel|gyro --seconds 1..10` coleta eventos físicos pelo SensorManager do Android. O resultado inclui nome, unidade, contagem, frequência estimada e estatísticas dos três eixos. Mantenha o aplicativo visível durante a coleta.

- `status` informa a identidade root e a versão do protocolo.
- `read original|probe gyro|accel enable|x|y|z` lê um atributo conhecido.
- `test probe gyro|accel enable|x|y|z VALOR` escreve, lê e restaura o valor da variante isolada. Enable aceita 0 ou 1. Os eixos aceitam 0 a 200.

O aplicativo não aceita caminhos nem comandos livres. A interface original é somente leitura. O teste altera o estado do módulo de prova por um breve período e tenta restaurá-lo mesmo em caso de erro. Uma interrupção abrupta pode impedir a restauração. Confira o valor retornado e releia o atributo se houver falha. A variante isolada mantém valores próprios. Esses testes não comprovam calibração física nem integração com a HAL.

### Compilar

Requer Java, Python 3, Android SDK Platform 36 e Build Tools 35.0.0.

~~~bash
./lab-app/build.sh
~~~

O APK de depuração fica em `.build/lab-app/nx809j-lab-debug.apk`. A chave de depuração é criada em `.build/lab-app/debug.jks` e deve permanecer privada. O APK é assinado com essa chave local. Guarde-a se precisar atualizar a mesma instalação.

### Uso após instalação autorizada

Instale o APK somente após autorizar a instalação no aparelho. Abra NX809J Lab, toque em **Iniciar ponte local** e conceda root quando solicitado. Com o USB conectado, execute na raiz do repositório.

~~~bash
python3 lab-app/client.py status
python3 lab-app/client.py sample both --seconds 8
python3 lab-app/client.py read original gyro x
python3 lab-app/client.py read probe gyro x
python3 lab-app/client.py test probe gyro x 101
~~~

Toque em **Parar ponte** ao terminar. A ponte depende do processo do aplicativo e pode parar se o Android encerrá-lo. Não há servidor HTTP nem permissão de internet. O cliente remove o encaminhamento ADB ao concluir. O token só pode ser recuperado via `run-as` nesta versão de depuração.

### Limites de validação

O APK 0.1.1 foi instalado no NX809J com Android 16. Após a concessão de root pelo Magisk, o cliente confirmou UID 0, leituras e oito testes de escrita e restauração na variante isolada. Os controles de acesso também passaram. Veja [testes](../validation/lab-app-device-tests.txt) e [verificações de acesso](../validation/lab-app-access-checks.txt). A ponte foi desligada após os testes. SELinux permaneceu em enforcing. Uma tentativa inicial falhou porque o Magisk rejeitou root e o caminho /system/xbin/su não era acessível ao aplicativo. A versão 0.1.1 usa /debug_ramdisk/su quando disponível.

### Sensores físicos

A versão 0.2.0 foi instalada e coletou eventos do acelerômetro e do giroscópio no NX809J. Veja a [amostra](../validation/lab-app-sensor-sample.json) e a [amostra com a variante ativada](../validation/lab-app-sensor-probe-active.json). Na segunda coleta, gyro_enable=1 e gyro_x=150 foram aplicados temporariamente apenas à variante isolada e restaurados em seguida. As duas coletas não demonstram efeito físico atribuível à variante. Não houve movimento controlado nem comparação estatística suficiente para estabelecer causalidade.

## English

NX809J Lab is a debug Android prototype for accessing known sensitivity attributes over USB. Start the bridge in the app and grant Magisk root access. The Python client uses ADB forwarding and a private, random session token. Commands are listed above and in `client.py --help`.

Original attributes are read-only. Tests write and restore only the isolated probe. Enable accepts 0 or 1 and axes accept 0 through 200. An abrupt interruption can prevent restoration. The probe stores independent values and does not establish physical calibration or HAL integration.

Version 0.1.1 was installed on the NX809J. After Magisk root authorization, USB communication, UID 0, reads, eight isolated write-and-restore tests and access checks passed. The bridge was stopped afterwards. SELinux remained enforcing. The initial version could not execute su from /system/xbin; version 0.1.1 uses /debug_ramdisk/su when available.

Version 0.2.0 also samples physical accelerometer and gyroscope events through Android SensorManager. The USB command is `python3 lab-app/client.py sample both --seconds 8`. Device samples are linked above. The isolated probe has no demonstrated physical effect.
