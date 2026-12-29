# zte_power_supply · U30 reconstruído / Rebuilt U30

## Português

A [variante reconstruída](../variants/u30-rebuilt/zte_power_supply/) deriva da referência U30 já preservada no projeto. O código histórico e a [revisão da variante antiga](zte-power-supply-source-abi.md) permanecem disponíveis.

A candidata ARM64 compilou com 66 CRCs de importação gerados das fontes do kernel e o import adicional `get_device`, também gerado de fonte. As 28 exportações coincidem sem sobrescrever metadados. A comparação encontrou 28/47 funções coincidentes em bytes e chamadas externas diretas. O runtime normalizado diverge.

A população da lista de fontes foi limitada ao tamanho alocado e passou a tratar referências repetidas. Entradas nulas são ignoradas na notificação. Os testes de host passaram com ASan, UBSan e detecção de vazamentos habilitada na nova variante. Os testes cobrem fontes distintas e repetidas, falha de alocação e falha de inicialização de wakeup.

O [ensaio físico anterior](zte-power-supply-device-trial.md) refere-se à variante histórica U30. Esta nova compilação não foi assinada, instalada ou testada no aparelho. O funcionamento real de carga permanece sem validação nesta revisão.

## English

The [rebuilt variant](../variants/u30-rebuilt/zte_power_supply/) derives from the U30 reference already preserved in the project. The historical code and [legacy-variant review](zte-power-supply-source-abi.md) remain available.

The ARM64 candidate built with 66 kernel-source-generated import CRCs and an additional source-generated `get_device` import. All 28 exports match without metadata overrides. Comparison found 28/47 functions matching in raw bytes and direct external calls. Normalized runtime differs.

Supply-list population is bounded by the allocation and handles repeated references. Null entries are skipped when notifying. Host tests passed with ASan, UBSan and leak detection enabled for the new variant. Tests cover distinct and repeated supplies, allocation failure and wakeup initialization failure.

The [earlier physical trial](zte-power-supply-device-trial.md#english) concerns the historical U30 variant. This new build was not signed, installed or tested on the device. Actual charging remains unvalidated in this review.

[Relatório / Report](../validation/zte-power-supply-u30-source-abi-candidate.json) · [Funções / Functions](../validation/zte-power-supply-u30-source-abi-functions.json) · [Runtime](../validation/zte-power-supply-u30-source-abi-runtime.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-power-supply-u30/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zte-power-supply-u30/sources.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_power_supply \
  --reference nx809j-zte-power-supply-u30 \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_power_supply.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-power-u30-source-review
SOURCE_VARIANT=source tools/test_zte_power_supply_abi.sh
~~~

Use uma pasta de saída nova. / Use a new output directory.
