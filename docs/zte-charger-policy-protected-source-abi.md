# zte_charger_policy protegido · Revisão offline / Offline review

## Português

A [variante reconstruída](../variants/protected-rebuilt/zte_charger_policy/) compilou para ARM64. A exportação `charger_policy_get_status` gera o CRC original `0x5e505530` e o prefixo KCFI coincide. O símbolo foi restaurado na declaração de exportação da variante.

Dos 40 imports originais, 34 são do kernel e seis pertencem aos provedores ZTE. A candidata usa 33 dos 34 imports do kernel e cinco dos seis imports ZTE originais. Omite o registro gerenciado de energia e o callback legado. Acrescenta cinco imports do kernel e os dois callbacks com proprietário de `zte_misc`. Os CRCs são gerados das fontes do kernel e dos módulos `zte_misc` protegido e `zte_power_supply` U30 reconstruído. O registro legado `zte_misc_register_callback` foi verificado no provedor, mas não é usado pela candidata.

Os testes locais da candidata passaram com sanitizadores. Nove de 39 funções coincidem em bytes e chamadas externas diretas. A comparação normalizada de runtime diverge. O ciclo de vida dos callbacks e a liberação de recursos foram alterados, e a equivalência da política de carga ainda exige revisão. Não houve assinatura, instalação ou teste físico nesta revisão.

## English

The [rebuilt variant](../variants/protected-rebuilt/zte_charger_policy/) built for ARM64. The restored `charger_policy_get_status` export generates the original CRC `0x5e505530` and its KCFI prefix matches.

Of 40 original imports, 34 belong to the kernel and six to ZTE providers. The candidate uses 33 of the 34 kernel imports and five of the six original ZTE imports. It omits managed power registration and the legacy callback. It adds five kernel imports and two owned `zte_misc` callbacks. CRCs come from kernel sources and the rebuilt protected `zte_misc` and U30 `zte_power_supply` modules. The legacy callback export was verified in its provider but is unused by the candidate.

Local candidate tests passed with sanitizers. Nine of 39 functions match in raw bytes and direct external calls. Normalized runtime differs. Callback lifetime and resource cleanup changed, and charging-policy equivalence still needs review. This review did not sign, install or physically test the candidate.

[Relatório / Report](../validation/zte-charger-policy-protected-source-abi-candidate.json) · [Funções / Functions](../validation/zte-charger-policy-protected-source-abi-functions.json) · [Runtime](../validation/zte-charger-policy-protected-source-abi-runtime.json) · [KCFI](../validation/zte-charger-policy-protected-source-abi-kcfi.json) · [Fontes / Sources](../references/nx809j-zte-charger-policy-protected/sources.json) · [Kernel](../references/nx809j-zte-charger-policy-protected/kernel-providers.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_charger_policy \
  --reference nx809j-zte-charger-policy-protected \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_charger_policy.ko" --provider-directory "$VENDOR_DLKM" \
  --test-python "$TEST_PYTHON" --output /tmp/zte-charger-policy-source-review
KO=/tmp/zte-charger-policy-source-review/module/zte_charger_policy.ko
"$TEST_PYTHON" tools/check_zte_misc_kcfi.py --stock "$VENDOR_DLKM/zte_charger_policy.ko" \
  --candidate "$KO" --symbol charger_policy_get_status
tools/test_zte_charger_policy_rebuilt.sh
~~~

Use uma pasta de saída nova. / Use a new output directory.
