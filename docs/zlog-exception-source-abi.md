# zlog_exception · Revisão offline / Offline review

## Português

A compilação gerou os 28 CRCs de importação originais a partir das fontes do kernel. O candidato acrescenta `misc_deregister` para liberar o dispositivo na saída, também com CRC gerado do kernel. A exportação `zlog_write_internal` coincide com o original.

Quatro de 11 funções coincidem em bytes e chamadas externas diretas. As seções de execução normalizadas divergem. O candidato preserva alterações deliberadas na inicialização, na limpeza e na sincronização da fila. Ele continua parcial.

Os testes locais com AddressSanitizer e UndefinedBehaviorSanitizer passaram, incluindo uma fila com 40.000 mensagens, quatro produtores e quatro consumidores. A compilação desta revisão não foi assinada ou instalada. Não houve teste físico.

## English

The build generated all 28 original import CRCs from kernel source. The candidate adds `misc_deregister` for device cleanup, also with a source-generated CRC. The `zlog_write_internal` export matches the original CRC.

Four of 11 functions match in raw bytes and direct external calls. Normalized runtime sections differ. Initialization, cleanup and queue synchronization contain deliberate changes. The candidate remains partial.

Host tests passed with AddressSanitizer and UndefinedBehaviorSanitizer, including 40,000 messages with four producers and four consumers. This build was unsigned and uninstalled. No physical test occurred.

[Resultado / Report](../validation/zlog-exception-source-abi-candidate.json) · [Funções / Functions](../validation/zlog-exception-source-abi-functions.json) · [Runtime](../validation/zlog-exception-source-abi-runtime.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zlog-exception/kernel-providers.json) · [Fontes / Sources](../references/nx809j-zlog-exception/sources.json) · [Código / Code](../drivers/zlog_exception/)

## Reproduzir / Reproduce

```sh
"$TEST_PYTHON" tools/build_zlog_exception_source_abi.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_BOOT/zlog_exception.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zlog-exception-source-review
```

Use o ambiente preparado e uma pasta de saída nova. / Use the prepared build environment and a new output directory.
