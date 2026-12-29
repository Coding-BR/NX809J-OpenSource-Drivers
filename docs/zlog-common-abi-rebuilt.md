# zlog_common · ABI reconstruída / Rebuilt ABI

## Português

O [cabeçalho público do NX769J](https://github.com/szescxz/android_kernel_nubia_nx769j/blob/90a9c609ce3d7eeeb38d21893555bef0e3598b64/include/vendor/comdef/zlog_common_base.h) revelou os tipos e nomes dos campos usados pelo ZLOG. A [variante reconstruída](../variants/abi-rebuilt/zlog_common/) usa essas declarações, incluindo os tipos assinados e o nome `mod_info` do parâmetro de registro. Esses detalhes afetam os CRCs gerados por `gendwarfksyms`.

Os cinco CRCs de exportação e os cinco prefixos KCFI coincidem com o módulo original, sem sobrescrever metadados. Os 31 imports do kernel e o import do provedor `zlog_exception` foram gerados de fonte. A candidata acrescenta `destroy_workqueue`.

A comparação normalizada de runtime diverge. Os testes de host passaram com sanitizadores e 16.000 ciclos de registro em oito threads. A emulação verificou 31 cenários, incluindo oito diferenças intencionais documentadas. A auditoria estática passou para sete consumidores. Concorrência real do kernel e comportamento no aparelho continuam sem teste. Nenhum módulo foi instalado ou assinado nesta revisão.

## English

The [public NX769J header](https://github.com/szescxz/android_kernel_nubia_nx769j/blob/90a9c609ce3d7eeeb38d21893555bef0e3598b64/include/vendor/comdef/zlog_common_base.h) supplied the ZLOG types and field names. The [rebuilt variant](../variants/abi-rebuilt/zlog_common/) uses these declarations, including signed types and the registration parameter name `mod_info`. These details affect `gendwarfksyms` CRCs.

All five export CRCs and KCFI prefixes match stock without metadata overrides. The 31 kernel imports and the `zlog_exception` provider import were generated from source. The candidate adds `destroy_workqueue`.

Normalized runtime differs. Sanitized host tests passed, including 16,000 registration cycles across eight threads. Emulation checked 31 scenarios with eight documented intentional differences. Static auditing passed for seven consumers. Real kernel concurrency and device behavior remain untested. No modules were signed or installed in this review.

[Relatório / Report](../validation/zlog-common-abi-rebuilt-candidate.json) · [KCFI](../validation/zlog-common-abi-rebuilt-kcfi.json) · [Consumidores / Consumers](../validation/zlog-common-abi-rebuilt-consumers.json) · [Emulação / Emulation](../validation/zlog-common-abi-rebuilt-lifecycle.json) · [Runtime](../validation/zlog-common-abi-rebuilt-runtime.json) · [Pesquisa / Research](../validation/zlog-common-nx769j-type-research.json) · [Fontes / Sources](../references/nx809j-zlog-common-abi-rebuilt/)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zlog_common \
  --reference nx809j-zlog-common-abi-rebuilt \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_BOOT/zlog_common.ko" --provider-stock "$VENDOR_BOOT/zlog_exception.ko" \
  --test-python "$TEST_PYTHON" --output /tmp/zlog-common-abi-review
tools/test_zlog_common_abi_rebuilt.sh
~~~

Use uma pasta de saída nova. / Use a new output directory.
