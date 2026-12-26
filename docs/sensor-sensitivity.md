# zte_sensor_sensitivity

## English

The first review corrected sysfs names to match the NX809J interfaces observed over ADB. The original exposes accel_enable, accel_x, accel_y, accel_z and corresponding gyro names under /sys/class/sensors_sensitivity/. The observed initial values were 0 for enable and 100 for each axis.

The reconstructed driver now handles class, character device region, device and sysfs creation failures, unwinds acquired resources in reverse order and returns initialization errors. Host tests cover allocation failures, each sysfs creation failure, cleanup and attribute names.

An ARM64 diagnostic build succeeded with the recorded device configuration and diagnostic symbol versions. Its imports match the original CRCs for shared symbols and add unregister_chrdev_region. The vermagic matches the observed release. This does not establish complete ABI or behavioral equivalence. No sensor module was loaded or installed. A future isolated test needs distinct sysfs names and careful review of sensor behavior.

## Português

A revisão corrigiu os nomes sysfs conforme as interfaces observadas no NX809J por ADB. O original expõe accel_enable, accel_x, accel_y, accel_z e os nomes correspondentes de gyro em /sys/class/sensors_sensitivity/. Os valores observados foram 0 para enable e 100 para cada eixo.

O código reconstruído agora trata falhas de criação da classe, dos números de dispositivo, dos dispositivos e dos arquivos sysfs. A limpeza libera os recursos na ordem inversa e a inicialização retorna erros. Os testes locais cobrem falhas de alocação, cada falha de criação sysfs, limpeza e nomes dos atributos.

A compilação diagnóstica ARM64 passou com a configuração registrada e versões diagnósticas de símbolos. Os CRCs dos imports comuns coincidem com os originais e há um novo import unregister_chrdev_region. O vermagic coincide com a versão observada. A equivalência completa de ABI e comportamento continua pendente. Nenhum módulo de sensores foi carregado ou instalado. Um futuro teste isolado exige nomes sysfs distintos e revisão do comportamento dos sensores.

## Host test

```sh
clang -std=gnu11 -O2 -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers -Wno-sign-compare drivers/zte_sensor_sensitivity/tests/host_test.c -o host-test
./host-test
```

## Isolated probe / Variante isolada

The [nx809j_sensor_probe](../drivers/nx809j_sensor_probe/) variant uses the class and device names nx809j_sensor_probe, nx809j_probe_accel and nx809j_probe_gyro. It preserves the original attribute names within the new devices. Values are independent of the original driver. No hardware calibration or sensor HAL integration has been validated.

A variante usa classe e dispositivos próprios para evitar colisões com o original. Os valores são independentes. A calibração física e a integração com a HAL de sensores continuam sem validação.

The diagnostic ARM64 build and host tests passed. See [build summary](../validation/sensor-probe.json). Loading in the kernel and Magisk packaging remain pending. A future test must confirm the active Build ID, compare initial values and exercise writes only in the isolated namespace.

A compilação diagnóstica ARM64 e os testes locais passaram. A carga no kernel e o pacote Magisk permanecem pendentes. O ensaio futuro deve confirmar o Build ID ativo, comparar valores iniciais e testar escritas somente nos dispositivos isolados.
