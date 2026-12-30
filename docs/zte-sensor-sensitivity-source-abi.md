# zte_sensor_sensitivity · Revisão offline / Offline review

> A [nova comparação com a fonte NX769J](zte-sensor-sensitivity-stock-review.md) alcançou 21/21 funções e runtime normalizado coincidente. A revisão abaixo registra a candidata anterior. / The new NX769J source comparison matched 21/21 functions and normalized runtime. The review below records the earlier candidate.

## Português

A candidata compila para ARM64. Os 19 CRCs de importação do módulo original foram gerados a partir das fontes do kernel local. A candidata adiciona `unregister_chrdev_region` para liberar os números de dispositivo durante a limpeza, com CRC também gerado da fonte. O original não tem símbolos exportados.

A emulação comparou 560 cenários dos 16 callbacks sysfs, com diferentes níveis de log e entradas válidas e inválidas. Retorno, buffer, dados e operações de mutex coincidiram nos cenários testados. A saída de log foi ignorada e as funções auxiliares do kernel foram modeladas.

Apenas 1/21 funções coincide em bytes e chamadas externas diretas. A comparação normalizada de runtime diverge, incluindo dados e código. Os testes locais de inicialização e limpeza passaram com AddressSanitizer e UndefinedBehaviorSanitizer. O ciclo de vida no kernel e a interação com o hardware continuam sem validação. A candidata permanece parcial, sem assinatura ou instalação.

## English

The candidate builds for ARM64. All 19 stock import CRCs were generated from local kernel source. The candidate adds `unregister_chrdev_region` for device-number cleanup, with its CRC generated from source as well. The stock module has no exported symbols.

Emulation compared 560 scenarios across the 16 sysfs callbacks, using different log levels and valid and invalid inputs. Return values, buffers, data and mutex operations matched in these scenarios. Log output was ignored and kernel helpers were modeled.

Only 1/21 functions matches in raw bytes and direct external calls. Normalized runtime comparison differs, including code and data. Local initialization and cleanup tests passed with AddressSanitizer and UndefinedBehaviorSanitizer. Kernel lifecycle and hardware interaction remain unvalidated. The candidate remains partial, unsigned and uninstalled.

[Relatório / Report](../validation/zte-sensor-sensitivity-source-abi-candidate.json) · [Funções / Functions](../validation/zte-sensor-sensitivity-source-abi-functions.json) · [Runtime](../validation/zte-sensor-sensitivity-source-abi-runtime.json) · [Emulação / Emulation](../validation/zte-sensor-sensitivity-source-abi-emulation.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-sensor-sensitivity/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zte-sensor-sensitivity/sources.json) · [Código / Code](../drivers/zte_sensor_sensitivity/)

## Reproduzir / Reproduce

Use o ambiente de compilação preparado e uma pasta de saída nova. / Use the prepared build environment and a new output directory.

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_sensor_sensitivity \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_sensor_sensitivity.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-sensor-sensitivity-source-review

cc -std=gnu11 -Wall -Wextra -Wno-unused-parameter -fsanitize=address,undefined -g \
  drivers/zte_sensor_sensitivity/tests/host_test.c -o /tmp/zte-sensor-host-test
/tmp/zte-sensor-host-test
~~~
