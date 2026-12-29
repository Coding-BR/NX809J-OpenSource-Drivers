# zte_led · Revisão de ABI offline / Offline ABI review

## Português

A [variante](../variants/abi-rebuilt/zte_led/) compila para ARM64 com o [provedor ZLOG reconstruído](zlog-common-abi-rebuilt.md). Os três imports ZLOG originais coincidem com os CRCs do provedor gerado de fonte. A interface de registro usa os tipos do cabeçalho público NX769J.

Dos 62 imports originais, 61 têm CRC coincidente. A candidata substitui `request_firmware_nowait` pelo carregamento síncrono já usado na variante anterior. Há nove imports adicionais do kernel e um de liberação do ZLOG. Os testes locais de LED passaram com I²C e GPIO simulados, inclusive com sanitizadores.

A comparação normalizada de runtime diverge. A sincronização do firmware, os efeitos físicos, suspensão, concorrência e aceitação pelo kernel continuam sem validação. O ensaio histórico v2 está [documentado separadamente](zte-led-deployment-v2.md). Esta revisão não assinou ou instalou módulos.

## English

The [variant](../variants/abi-rebuilt/zte_led/) builds for ARM64 with the [rebuilt ZLOG provider](zlog-common-abi-rebuilt.md). The three original ZLOG imports match source-generated provider CRCs. The registration interface uses the public NX769J header types.

Of 62 original imports, 61 have matching CRCs. The candidate replaces `request_firmware_nowait` with the synchronous loading already used in the previous variant. It adds nine kernel imports and one ZLOG release import. Host LED tests passed with simulated I²C and GPIO, including sanitized tests.

Normalized runtime differs. Firmware timing, physical effects, suspend, concurrency and kernel acceptance remain unverified. The historical v2 trial is [documented separately](zte-led-deployment-v2.md). This review did not sign or install modules.

[Relatório / Report](../validation/zte-led-abi-rebuilt-candidate.json) · [CRCs](../validation/zte-led-abi-rebuilt-versions.json) · [Funções / Functions](../validation/zte-led-abi-rebuilt-functions.json) · [Runtime](../validation/zte-led-abi-rebuilt-runtime.json) · [Fontes / Sources](../references/nx809j-zte-led-abi-rebuilt/)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_led \
  --reference nx809j-zte-led-abi-rebuilt \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_BOOT/zte_led.ko" --provider-directory "$VENDOR_BOOT" \
  --test-python "$TEST_PYTHON" --output /tmp/zte-led-abi-review
tools/test_zte_led_abi_rebuilt.sh
~~~

Use uma pasta de saída nova. / Use a new output directory.
