# qcom_q6v5 com ZLOG reconstruído / Rebuilt ZLOG

**Revisão posterior / Later review.** [Cadeia Sysmon e Remoteproc compilada de fonte / Source-built Sysmon and Remoteproc chain](qcom-q6v5-source-remoteproc.md).

## Português

A [variante Q6V5](../variants/abi-rebuilt/qcom_q6v5/) usa a [interface ZLOG reconstruída](zlog-common-abi-rebuilt.md). O provedor gera os CRCs originais sem ponte de metadados. O cliente Q6V5 usa o campo `name` do cabeçalho público NX769J.

Os 47 CRCs de importação e 13 de exportação coincidem. Os 13 prefixos KCFI exportados também coincidem. Dos imports, 36 foram gerados do kernel e 11 dos cinco provedores compilados. `qcom_sysmon` e `rproc_qcom_common` ainda usam metadados diagnósticos para suas próprias importações. A compatibilidade completa desses provedores permanece pendente.

Os 17.115 cenários emulados passaram com serviços simulados. Dezoito de 22 funções coincidem em bytes e chamadas externas diretas. O runtime normalizado diverge. Nenhum módulo foi assinado ou instalado nesta revisão.

## English

The [Q6V5 variant](../variants/abi-rebuilt/qcom_q6v5/) uses the [rebuilt ZLOG interface](zlog-common-abi-rebuilt.md). The provider generates stock CRCs without a metadata bridge. The Q6V5 client uses the `name` field from the public NX769J header.

All 47 import and 13 export CRCs match. All 13 exported KCFI prefixes match. Kernel source generated 36 imports and five compiled providers supplied 11. `qcom_sysmon` and `rproc_qcom_common` still use diagnostic metadata for their own imports. Full compatibility of those providers remains pending.

All 17,115 emulated cases passed with modeled services. Eighteen of 22 functions match in raw bytes and direct external calls. Normalized runtime differs. No modules were signed or installed in this review.

[Relatório / Report](../validation/qcom-q6v5-zlog-rebuilt-candidate.json) · [KCFI](../validation/qcom-q6v5-zlog-rebuilt-kcfi.json) · [Emulação / Emulation](../validation/qcom-q6v5-zlog-rebuilt-emulation.json) · [Runtime](../validation/qcom-q6v5-zlog-rebuilt-runtime.json) · [Fontes / Sources](../references/nx809j-qcom-q6v5-zlog-rebuilt/)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_qcom_q6v5_source_abi.py --rebuilt-zlog \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$VENDOR_BOOT" --boot-manifest "$BOOT_MANIFEST" \
  --test-python "$TEST_PYTHON" --output /tmp/q6v5-zlog-review
Q6V5_SOURCE="$PWD/variants/abi-rebuilt/qcom_q6v5/qcom_q6v5.c" \
  python3 tools/test_qcom_q6v5_markers.py
Q6V5_SOURCE="$PWD/variants/abi-rebuilt/qcom_q6v5/qcom_q6v5.c" \
  python3 tools/test_qcom_q6v5_interrupts.py
~~~

Use uma pasta de saída nova. / Use a new output directory.
