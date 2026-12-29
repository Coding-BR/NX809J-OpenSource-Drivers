# zlog_common · Revisão offline / Offline review

## Português

A candidata ARM64 foi compilada com os 31 CRCs de importação do kernel gerados das fontes locais. O 32º, `zlog_write_internal`, veio da exportação do candidato `zlog_exception` compilado de fonte. A candidata acrescenta `destroy_workqueue` para limpeza, também com CRC gerado do kernel.

As cinco exportações de `zlog_common` têm CRCs gerados diferentes dos originais. Esta revisão não sobrescreve os CRCs. A ponte experimental de metadados usada em ensaios anteriores não comprova compatibilidade completa e não foi aplicada aqui. Apenas 5/13 funções coincidem em bytes e chamadas externas diretas. A comparação normalizada de runtime diverge.

A emulação verificou 31 cenários de funções de registro e ciclo de vida, incluindo oito diferenças intencionais documentadas para entradas inválidas ou clientes liberados. A auditoria estática de KCFI dos exports e dos consumidores selecionados passou. Os testes locais com sanitizadores passaram, incluindo 16.000 ciclos de registro em oito threads. Os testes usam auxiliares de kernel modelados e não validam o escalonamento real nem os consumidores no aparelho. A candidata permanece parcial, sem assinatura ou instalação.

## English

The ARM64 candidate was built with 31 kernel import CRCs generated from local source. The 32nd, `zlog_write_internal`, came from the export of the source-built `zlog_exception` candidate. The candidate adds `destroy_workqueue` for cleanup, with its CRC generated from kernel source.

All five generated `zlog_common` export CRCs differ from stock. This review does not overwrite CRCs. The experimental metadata bridge used in earlier trials does not establish full compatibility and was not applied here. Only 5/13 functions match in raw bytes and direct external calls. Normalized runtime comparison differs.

Emulation checked 31 registration and lifecycle scenarios, including eight documented intentional differences for invalid inputs or released clients. Static KCFI checks for exports and selected consumers passed. Sanitized host tests passed, including 16,000 registration cycles across eight threads. Tests model kernel helpers and do not validate actual scheduling or device consumers. The candidate remains partial, unsigned and uninstalled.

[Relatório / Report](../validation/zlog-common-source-abi-candidate.json) · [Funções / Functions](../validation/zlog-common-source-abi-functions.json) · [Runtime](../validation/zlog-common-source-abi-runtime.json) · [Ciclo de vida / Lifecycle](../validation/zlog-common-source-abi-lifecycle.json) · [Auditoria / Audit](../validation/zlog-common-source-abi-consumer-audit.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zlog-common/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zlog-common/sources.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zlog_common \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_BOOT/zlog_common.ko" \
  --provider-stock "$VENDOR_BOOT/zlog_exception.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zlog-common-source-review
~~~

Use uma pasta de saída nova e o ambiente de compilação preparado. / Use a new output directory and the prepared build environment.
