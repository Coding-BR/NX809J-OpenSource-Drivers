# zte_power_supply · Variante antiga / Legacy variant

A [variante U30 reconstruída](zte-power-supply-u30-source-abi.md) é a referência preferida para a próxima revisão. / The rebuilt U30 variant is preferred for further review.

## Português

A candidata ARM64 compilou com os 66 CRCs de importação originais gerados das fontes do kernel. A candidata também importa `device_del` com CRC gerado da fonte para desfazer o registro após falha de inicialização de wakeup.

A comparação encontrou 28/47 funções coincidentes em bytes e chamadas externas diretas. Apenas 7/28 CRCs de exportação gerados coincidem. O runtime normalizado diverge. Nenhuma substituição de metadados de exportação foi aplicada. A candidata permanece parcial.

Esta revisão corrige a alocação da lista de fontes de alimentação, a liberação de referências a nós da árvore de dispositivos e o rollback após falha de inicialização. Também evita acessar entradas nulas na lista. Os testes locais com AddressSanitizer e UndefinedBehaviorSanitizer passaram, incluindo fontes distintas e repetidas, falha de alocação e falha de wakeup. O ambiente de teste passou a modelar recursos gerenciados e seus callbacks de liberação.

Não houve assinatura, instalação ou teste físico. Os testes não demonstram equivalência completa com o original nem validam a carga da bateria no aparelho.

## English

The ARM64 candidate built with all 66 original import CRCs generated from kernel source. It also imports source-generated `device_del` to undo device registration after wakeup initialization fails.

Comparison found 28/47 functions matching in raw bytes and direct external calls. Only 7/28 generated export CRCs match. Normalized runtime differs. No export metadata override was applied. The candidate remains partial.

This review corrects supply-list allocation, device-tree node reference release and rollback after initialization failure. It also guards against null list entries. AddressSanitizer and UndefinedBehaviorSanitizer host tests passed, including distinct and repeated supplies, allocation failure and wakeup failure. The test environment now models managed resources and their release callbacks.

No signing, installation or physical testing occurred. These tests do not establish full equivalence or validate battery charging on the device.

[Relatório / Report](../validation/zte-power-supply-source-abi-candidate.json) · [Funções / Functions](../validation/zte-power-supply-source-abi-functions.json) · [Runtime](../validation/zte-power-supply-source-abi-runtime.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-power-supply/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zte-power-supply/sources.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_power_supply \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_power_supply.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-power-supply-source-review

cc -std=gnu11 -O1 -g -fsanitize=address,undefined \
  drivers/zte_power_supply/tests/host_test.c -o /tmp/zte-power-host-test
/tmp/zte-power-host-test
~~~

Use uma pasta de saída nova e o ambiente de compilação preparado. / Use a new output directory and the prepared build environment.
