# Investigação dos controles de sensibilidade

[English](#english) · [Português](#português)

## Português

### Resultado

O consumidor que aplica os valores à cadeia de sensores continua **não identificado**. A variante `nx809j_sensor_probe` mantém atributos próprios. O acesso a esses atributos não comprova integração física.

### Evidências

- O APK GameSpace instalado foi identificado pelo SHA-256 `71ff8d86c24e9972ba0247e2747ee3f2a36b567aa11911a6f8232ff1de3eb3ed`. Os três DEX foram examinados com o dexdump do SDK.
- `PerformanceUtils.writeGyroSenNode` contém chamadas para escrita de `gyro_x` e `gyro_y`. `PerformanceUtils$1.run` escreve `gyro_enable` e pode chamar o método dos eixos. A busca por chamadas diretas a `enableGyroSenFun` nos três DEX não encontrou um chamador. Reflexão e chamadas externas permanecem possíveis.
- O painel `GameGyroscopeSensitivityView` emite `onGameStrengthSelected`. O callback observado em `GameControlDialogCtrl$3` encaminha valores para `saveGameStrengthenNewValueToDB`. Esse método usa a configuração global `NubiaperformanceMode`. O leitor que aplica o valor ainda não foi localizado.
- Uma captura de 90 segundos com GameSpace aberto e outra de 120 segundos com o jogo de teste em execução e a interface do GameSpace aberta monitoraram 16 callbacks show/store do módulo original. Em ambas apareceu apenas a leitura de controle de `accel_x`. As sondas foram removidas. A segunda sessão não ativou comprovadamente o controle específico de sensibilidade.
- A busca por literais em `sensors.qsh.so`, `libsensorcal.so`, `libsensorcal_vendor_vendor.so`, `libsensorapi_vendor.so` e no serviço QTI de calibração não encontrou os nomes pesquisados. A busca mais ampla de bibliotecas foi interrompida e não sustenta uma conclusão global.
- O jogo [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game) recebeu eventos dos dois sensores e validou ganho local. O GameSpace permitiu adicioná-lo e removê-lo da lista. A lista foi restaurada após o teste.

[Resumo das capturas](../validation/consumer-trace-summary.json).\n\n### Próximos passos

1. Rastrear leituras de `NubiaperformanceMode` e seguir o valor até o processo que aplica a configuração.
2. Quando o controle específico estiver disponível, registrar a ação e os callbacks com horário. O rastreamento pode ser executado como root pelo host com `adb shell sh < tools/trace-sensor-consumers.sh`. Ele cria sondas temporárias e as remove ao sair normalmente.
3. Comparar eventos e entrada processada com movimentos repetíveis. Se a função atuar apenas na entrada dos jogos, medir essa saída. Validar a variante aberta somente depois de identificar o contrato.

O jogo e o Lab fornecem observações complementares. Nenhuma alteração no kernel ou na HAL foi feita nesta investigação.

## English

The consumer that applies sensitivity to the sensor stack remains unidentified. GameSpace has a sysfs writer and a UI callback that saves values via `NubiaperformanceMode`. Direct DEX calls to `enableGyroSenFun` were not found in the three inspected DEX files. Reflection and external calls remain possible.

Two temporary callback traces recorded only the deliberate `accel_x` control read. The game session did not establish activation of the specific sensitivity control. Five selected vendor binaries lacked the searched literals. A broader scan was interrupted.

Next, trace readers of `NubiaperformanceMode`, correlate the active UI with callback events, and compare repeatable sensor motion with the actual game input. The [test game](https://github.com/Coding-BR/NX809J-Sensor-Game) validates local gain. It does not establish system-wide sensitivity or physical calibration.
