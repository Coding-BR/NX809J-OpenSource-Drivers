# Consumidor da sensibilidade do giroscópio

[English](#english) · [Português](#português) · [Painel](../README.md#painel-do-projeto)

## Português

### Identificado no NX809J

O consumidor dos atributos originais é a biblioteca `/system/lib64/libsensorservice.so`, carregada em `system_server`. O arquivo analisado tem SHA-256 `0bbda872d2daae524dc2f043e594d9b16f854c3098d3724ebe825d4f7b34d0b9`.

- `android::MonitorSensitive::MonitorModeFileChange` observa a pasta `/sys/class/sensors_sensitivity/gyro/` por inotify.
- `android::MonitorSensitive::ReadModule` lê `gyro_enable` e os três eixos quando habilitado. Com a opção desabilitada, os valores internos voltam a 100.
- `SensitiveConvertToSensorEvent` aplica os valores na conversão de eventos do giroscópio tipo 4. No caminho AIDL analisado, os eixos X e Y são multiplicados pelo ganho de cada eixo dividido por 100. Valores absolutos inferiores a aproximadamente 0,005 rad/s são zerados. O eixo Z não é multiplicado nessa função.
- A função equivalente HIDL também contém escala para X e Y, com limiar aproximado de 0,0025 rad/s. O teste em execução confirmou o caminho AIDL nesta ROM.

O processamento identificado ocorre no framework Android. Ele não comprova calibração física do sensor nem integração da variante aberta `nx809j_sensor_probe`. O comportamento de acelerômetro permanece sem identificação.

### Evidência no aparelho

1. Um rastreamento dos callbacks sysfs identificou a thread `m.sensitive` de `system_server` lendo `gyro_enable` e os eixos após escritas controladas.
2. Com `gyro_enable=1` e `gyro_x=150` temporários, o serviço registrou `ReadModule, gyro x 150, y 100, z 100`.
3. Um rastreamento da função AIDL registrou 725 chamadas com tipo 4, ganho X 150 e ganho Y 100. Uma segunda captura observou entrada e saída do eixo X. As 725 amostras ficaram abaixo do limiar e saíram zeradas. O fator 1,5× acima do limiar foi identificado no código, mas não medido com movimento suficiente.
4. Os valores originais foram restaurados para `0, 100, 100, 100`. As sondas foram removidas. SELinux permaneceu enforcing.

[Resumo verificável](../validation/sensor-consumer-runtime.json). As capturas anteriores e a investigação dos possíveis escritores permanecem no [resumo histórico](../validation/consumer-trace-summary.json).

### Escritores e limites

O `LcdTouchCtrl.setTPParmNode` de `services.jar` contém um caminho de escrita para os atributos originais. O método `PerformanceUtils.enableGyroSenFun` do serviço de sistema retorna imediatamente nesta versão. As sessões anteriores com GameSpace não demonstraram uma escrita automática do sistema. O teste controlado acima usou escrita manual.

A busca por bibliotecas mapeadas encontrou a referência literal em `libsensorservice.so`. Ela cobriu 1.828 bibliotecas compartilhadas mapeadas no momento da coleta, com caminhos em partições do sistema. Não cobre todos os arquivos do aparelho nem referências construídas em tempo de execução.

### Repetir a observação

O script abaixo observa chamadas AIDL com o recurso já habilitado. Ele não altera os atributos. Exige root, tracefs e o hash de biblioteca identificado acima.

~~~bash
adb shell sh < tools/trace-sensor-converter.sh
~~~

A captura dura 15 segundos. Com `gyro_enable=0`, não são esperados eventos filtrados. Uma medição do ganho acima do limiar exige rotação controlada e comparação com a entrada correspondente. A integração da variante aberta exige um plano separado.

## English

The original sysfs consumer is `libsensorservice.so` in `system_server`. Its `MonitorSensitive` thread watches the gyro directory and reads the enable and axis values. The AIDL conversion function scales the X and Y components of type-4 gyroscope events by their respective gains divided by 100. Values below approximately 0.005 rad/s are zeroed. The inspected HIDL counterpart uses an approximately 0.0025 rad/s threshold.

Runtime tracing confirmed sysfs reads by `m.sensitive` and 725 AIDL conversion calls with X gain 150 and Y gain 100. All sampled X values were below the threshold, so the numerical 1.5× response remains unmeasured above it. The original values were restored and probes removed.

The isolated open-source probe has its own attributes. Integration with the original consumer and physical calibration remain unverified. The [runtime summary](../validation/sensor-consumer-runtime.json) records the scope and limits of the test.
