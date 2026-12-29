# zte_misc protegido · Revisão offline / Offline review

## Português

A [variante protegida](../variants/protected/zte_misc/) compilou para ARM64. Dos 27 imports originais, 24 permanecem na candidata e três não são usados. Os 24 CRCs e os 13 imports adicionais foram gerados das fontes do kernel. Os adicionais incluem a sincronização SRCU, a gestão de memória e as referências de módulos.

As três exportações legadas coincidem em CRC e prefixo KCFI. A variante acrescenta `zte_misc_register_owned` e `zte_misc_unregister_owned`, que exigem consumidores compatíveis. A comparação normalizada de runtime diverge. Seis de 20 funções coincidem em bytes e chamadas externas diretas.

Os testes locais do registro protegido e da política de carga passaram. A emulação de leitura de bateria passou em 79 cenários com serviços de kernel modelados. A comparação exata do registro legado requer um modelo dos novos auxiliares SRCU e de alocação para esta candidata. A emulação antiga do registro não valida a implementação protegida.

Sem assinatura, instalação ou teste físico nesta revisão. Os ensaios anteriores de outros artefatos continuam registrados separadamente.

## English

The [protected variant](../variants/protected/zte_misc/) built for ARM64. Of 27 original imports, 24 remain and three are unused. The 24 CRCs and 13 additional imports were generated from kernel source. The additions include SRCU synchronization, memory management and module references.

All three legacy exports match in CRC and KCFI prefix. The variant adds `zte_misc_register_owned` and `zte_misc_unregister_owned`, which require compatible consumers. Normalized runtime comparison differs. Six of 20 functions match in raw bytes and direct external calls.

Local protected-registry and charger-policy tests passed. Battery-read emulation passed 79 scenarios with modeled kernel helpers. Exact legacy-registry comparison still needs models for the new SRCU and allocation helpers for this candidate. The older registry emulation does not validate the protected implementation.

This review did not sign, install or physically test the candidate. Earlier trials of other artifacts remain documented separately.

[Relatório / Report](../validation/zte-misc-protected-source-abi-candidate.json) · [Funções / Functions](../validation/zte-misc-protected-source-abi-functions.json) · [Runtime](../validation/zte-misc-protected-source-abi-runtime.json) · [Bateria / Battery](../validation/zte-misc-protected-source-abi-battery.json) · [KCFI](../validation/zte-misc-protected-source-abi-kcfi.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-misc-protected/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zte-misc-protected/sources.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_misc \
  --reference nx809j-zte-misc-protected \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_misc.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-misc-protected-source-review
KO=/tmp/zte-misc-protected-source-review/module/zte_misc.ko
"$TEST_PYTHON" tools/test_zte_misc_battery_arm64.py --stock "$VENDOR_DLKM/zte_misc.ko" --candidate "$KO"
"$TEST_PYTHON" tools/check_zte_misc_kcfi.py --stock "$VENDOR_DLKM/zte_misc.ko" --candidate "$KO"
tools/test_zte_misc_protected.sh
~~~

Use uma pasta de saída nova. / Use a new output directory.
