# zte_ir · Revisão offline / Offline review

## Português

A candidata ARM64 compilou com os 28 CRCs de importação gerados a partir das fontes do kernel. O módulo original não possui exportações. A comparação de funções encontrou 0/11 correspondências em bytes e chamadas externas diretas. O runtime normalizado também diverge.

Os testes locais com AddressSanitizer e UndefinedBehaviorSanitizer passaram. A comparação do codificador no host com a rotina ARM64 original passou em 89 casos. Ela utiliza serviços de kernel modelados e não valida o hardware. A candidata desta revisão permanece parcial, sem assinatura ou instalação. Resultados históricos de instalação se referem a outros artefatos.

## English

The ARM64 candidate built with all 28 import CRCs generated from kernel source. The stock module has no exports. Function comparison found 0/11 matches in raw bytes and direct external calls. Normalized runtime also differs.

Local AddressSanitizer and UndefinedBehaviorSanitizer tests passed. The host encoder comparison against the stock ARM64 routine passed 89 cases using modeled kernel services. Hardware is unvalidated. This review's candidate remains partial, unsigned and uninstalled. Historical installation records refer to other artifacts.

[Relatório / Report](../validation/zte-ir-source-abi-candidate.json) · [Funções / Functions](../validation/zte-ir-source-abi-functions.json) · [Runtime](../validation/zte-ir-source-abi-runtime.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-ir/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zte-ir/sources.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_ir \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_ir.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-ir-source-review
"$TEST_PYTHON" tools/zte_ir/stock_write_emulator.py --stock "$VENDOR_DLKM/zte_ir.ko"
~~~

Use uma pasta de saída nova. / Use a new output directory.
