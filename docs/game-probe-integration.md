# Integração do jogo com a variante isolada

## Português

O NX809J Lab 0.4.0 expõe uma consulta Android somente de leitura em
`content://dev.nx809j.lab.probe/gyro`. A consulta retorna `available`, `enable`,
`x`, `y` e `z`. O Lab lê os atributos fixos da variante isolada, usando root
quando necessário. A permissão normal `dev.nx809j.lab.permission.READ_PROBE`
permite consultar esses cinco números. Não há comandos ou escrita pela consulta.

O [Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game) 0.2.0 consulta
o Lab em segundo plano. Com a variante habilitada, aplica X e Y aos eventos
de giroscópio recebidos pelo jogo. O eixo Z e o acelerômetro permanecem sem
esse ganho. A tela mostra a disponibilidade e os valores. O CSV registra
entradas do Android, saídas do jogo e ganhos por eixo. Se a consulta falhar,
o jogo indica indisponibilidade e usa ganho unitário.

A [validação no NX809J](https://github.com/Coding-BR/NX809J-Sensor-Game/blob/main/validation/probe-integration-device.json)
observou os estados 50/150, 100/100, 150/50 e desabilitado. Foram registrados
3.883 eventos, com zero divergências de ganho ou escala. Os valores isolados
foram restaurados. A coleta não incluiu rotação controlada e teve poucos
eventos acima de 0,005 rad/s nos eixos com ganho diferente de 1.

O teste comprova o caminho de leitura e a aplicação numérica no jogo. A HAL e
o consumidor original do Android continuam usando a interface original.
A substituição do driver e o ganho global permanecem sem validação.

Para repetir, siga o [guia do jogo](https://github.com/Coding-BR/NX809J-Sensor-Game#português).
O teste automatizado exige o módulo isolado já carregado e ADB com root.
Ele altera temporariamente apenas os atributos isolados e tenta restaurá-los
ao terminar. Em caso de desconexão ou interrupção abrupta, confira os valores
antes de continuar.

## English

Lab 0.4.0 provides a read-only Android query for the isolated gyro probe.
Sensor Game 0.2.0 polls it in the background and applies enabled X/Y gains
to gyro events inside the game. The CSV records framework input, game output
and per-axis gains. Missing data uses unity gain with an unavailable indicator.

The [device validation](https://github.com/Coding-BR/NX809J-Sensor-Game/blob/main/validation/probe-integration-device.json)
recorded 3,883 events across four states with zero scale or gain mismatches.
The isolated values were restored. Controlled rotation was not performed.
The Android HAL and original consumer remain unchanged. System-wide gain
and full driver replacement remain unverified. See the
[game guide](https://github.com/Coding-BR/NX809J-Sensor-Game#english) for repeat testing.
