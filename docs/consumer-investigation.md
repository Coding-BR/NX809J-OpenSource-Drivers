# Investigação dos controles de sensibilidade

[English](#english) · [Português](#português)

## Português

### Resultado

O consumidor que aplica os valores à cadeia de sensores continua **não identificado**. A variante `nx809j_sensor_probe` mantém atributos próprios. O acesso a esses atributos não comprova integração física.

### Evidências

- O APK GameSpace instalado foi identificado pelo SHA-256 `71ff8d86c24e9972ba0247e2747ee3f2a36b567aa11911a6f8232ff1de3eb3ed`. Os três DEX foram examinados com o dexdump do SDK.
- `PerformanceUtils.writeGyroSenNode` contém chamadas para escrita de `gyro_x` e `gyro_y`. `PerformanceUtils$1.run` escreve `gyro_enable` e pode chamar o método dos eixos. A busca por chamadas diretas a `enableGyroSenFun` nos três DEX não encontrou um chamador. Reflexão e chamadas externas permanecem possíveis.
- O painel `GameGyroscopeSensitivityView` emite `onGameStrengthSelected`. O callback observado em `GameControlDialogCtrl$3` encaminha valores para `saveGameStrengthenNewValueToDB`. Esse método usa a configuração global `NubiaperformanceMode`. Esse caminho trata modos gerais. A busca posterior identificou uma configuração separada para o giroscópio.
- Uma captura de 90 segundos com GameSpace aberto e outra de 120 segundos com o jogo de teste em execução e a interface do GameSpace aberta monitoraram 16 callbacks show/store do módulo original. Em ambas apareceu apenas a leitura de controle de `accel_x`. As sondas foram removidas. A segunda sessão não ativou comprovadamente o controle específico de sensibilidade.
- A busca por literais em `sensors.qsh.so`, `libsensorcal.so`, `libsensorcal_vendor_vendor.so`, `libsensorapi_vendor.so` e no serviço QTI de calibração não encontrou os nomes pesquisados. A busca mais ampla de bibliotecas foi interrompida e não sustenta uma conclusão global.
- O jogo [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game) recebeu eventos dos dois sensores e validou ganho local. O GameSpace permitiu adicioná-lo e removê-lo da lista. A lista foi restaurada após o teste.

[Resumo das capturas](../validation/consumer-trace-summary.json).

### Caminhos encontrados no serviço de sistema

O `services.jar` do aparelho tem SHA-256 `79ebbec926711f811f04bfdcabccf1f051002384e8b76eabc9f3aaf42a1dfe1d`. A análise dos DEX identificou `GameStrengthenModeCtrl` e seu observador `GameStrengthenModeCtrl$5.onChange`. O caminho consulta `NubiaperformanceGyroSen` por `PerformanceUtils.getSpecificGameStrengthenGyroSen`, interpreta o valor e chama `PerformanceUtils.enableGyroSenFun`. O controlador também chama esse método ao processar o aplicativo em primeiro plano. Nesta versão, `enableGyroSenFun` retorna imediatamente, sem executar escrita.

Separadamente, `LcdTouchCtrl.setTPParmNode` contém os caminhos de `gyro_enable`, `gyro_x` e `gyro_y` e chama `setNodeStrVal`, que usa FileWriter. O método compara os valores atuais com os anteriores e escreve apenas quando mudam. Uma captura adicional de 40 segundos, com o jogo em primeiro plano e abertura do GameSpace, registrou apenas leituras feitas pelo teste. Nenhuma escrita do sistema foi observada. Uma escrita manual temporária de `gyro_enable=1` e `gyro_x=110` confirmou os callbacks de escrita e a restauração para 0 e 100. A coleta física de seis segundos antes, durante e depois registrou cerca de 60 Hz. Sem movimento controlado, os dados não demonstram efeito físico atribuível à alteração.

### Próximos passos

1. Identificar uma ação legítima que altere os parâmetros de `LcdTouchCtrl` e correlacioná-la com as escritas sysfs. O caminho de `GameStrengthenModeCtrl` termina em um método vazio nesta versão.
2. Quando o controle específico estiver disponível, registrar a ação e os callbacks com horário. O rastreamento pode ser executado como root pelo host com `adb shell sh < tools/trace-sensor-consumers.sh`. Ele cria sondas temporárias e as remove ao sair normalmente.
3. Comparar eventos e entrada processada com movimentos repetíveis. Se a função atuar apenas na entrada dos jogos, medir essa saída. Validar a variante aberta somente depois de identificar o contrato.

O jogo e o Lab fornecem observações complementares. Nenhuma alteração no kernel ou na HAL foi feita nesta investigação.

## English

The consumer that applies sensitivity to the sensor stack remains unidentified. GameSpace has a sysfs writer and a UI callback that saves values via `NubiaperformanceMode`. Direct DEX calls to `enableGyroSenFun` were not found in the three inspected DEX files. Reflection and external calls remain possible.

Two temporary callback traces recorded only the deliberate `accel_x` control read. The game session did not establish activation of the specific sensitivity control. Five selected vendor binaries lacked the searched literals. A broader scan was interrupted.

Further inspection of the device's services.jar identified separate system-side paths. `GameStrengthenModeCtrl` and its observer read `NubiaperformanceGyroSen` through `PerformanceUtils.getSpecificGameStrengthenGyroSen`, then call `enableGyroSenFun`. `LcdTouchCtrl.setTPParmNode` also references the original gyro attributes and writes through `setNodeStrVal`. In this build, `enableGyroSenFun` immediately returns. The separate `LcdTouchCtrl` writer compares old and new values. A 40-second foreground transition trace recorded only test reads. A manual, temporary sysfs write confirmed the store callbacks and restoration. Six-second physical samples before, during and after the change ran at approximately 60 Hz. Motion was uncontrolled, so physical effects remain unverified.

Next, correlate the active gyro control with callback events and compare repeatable sensor motion with the actual game input. The [test game](https://github.com/Coding-BR/NX809J-Sensor-Game) validates local gain. It does not establish system-wide sensitivity or physical calibration.
