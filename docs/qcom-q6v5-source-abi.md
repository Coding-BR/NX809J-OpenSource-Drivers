# qcom_q6v5 · Revisão de provedores / Provider review

## Português

A compilação offline conferiu 47/47 CRCs de importação e 13/13 de exportação. Foram gerados 36 CRCs a partir de fontes do kernel. Os outros 11 vieram dos candidatos `qcom_aoss`, `smem`, `qcom_sysmon`, `rproc_qcom_common` e `zlog_common`.

Os candidatos auxiliares continuam sujeitos às limitações de suas próprias reconstruções. Três foram compilados com metadados diagnósticos de importação do original. O ZLOG usa a ponte experimental de CRCs de exportação. As seções executáveis do ZLOG permaneceram idênticas antes e depois da ponte.

A importação `zlog_write_internal` do `zlog_common` foi conferida também contra o [candidato `zlog_exception` compilado de fonte](zlog-exception-source-abi.md). Esse candidato permanece parcial.

As dependências declaradas coincidem. São 18/22 funções coincidentes em bytes e chamadas diretas. A comparação normalizada de execução ainda falha. Em 17.115 cenários emulados com serviços simulados, não houve divergências nos campos observados. Duas compilações limpas produziram o mesmo SHA-256 após normalizar os caminhos de depuração.

Não houve instalação ou teste físico. A revisão atual substitui a atribuição apenas inferida dos símbolos QMP e SMEM no [relatório anterior](qcom-q6v5-oneplus-trial.md).

## English

The offline build matched 47/47 import and 13/13 export CRCs. Kernel source generated 36 CRCs. The other 11 came from the five compiled candidates listed above.

The auxiliary candidates retain their own reconstruction limitations. Three used stock diagnostic import metadata. ZLOG uses an experimental export CRC bridge. Its executable sections remained unchanged by the bridge.

The `zlog_write_internal` import in `zlog_common` was also checked against the [source-built `zlog_exception` candidate](zlog-exception-source-abi.md). That candidate remains partial.

Declared dependencies match. Eighteen of 22 functions match in raw bytes and direct calls. Normalized runtime still differs. Emulation observed no differences in 17,115 scenarios with modeled services. Two clean builds produced the same SHA-256 after debug path normalization. No device installation or physical testing occurred.

[Resultado / Report](../validation/qcom-q6v5-source-abi-candidate.json) · [Funções / Functions](../validation/qcom-q6v5-source-abi-functions.json) · [Runtime](../validation/qcom-q6v5-source-abi-runtime.json) · [Emulação / Emulation](../validation/qcom-q6v5-source-abi-emulation.json) · [Reprodutibilidade / Reproducibility](../validation/qcom-q6v5-source-abi-reproducibility.json) · [Ponte ZLOG / ZLOG bridge](../validation/qcom-q6v5-source-abi-zlog-bridge.json)

## Fontes e reprodução / Sources and reproduction

[Código Q6V5](../references/nx809j-qcom-q6v5-oneplus/sources.json) · [Kernel](../references/nx809j-qcom-q6v5-oneplus/kernel-providers.json) · [Arquivos dos provedores](../references/nx809j-qcom-q6v5-oneplus/module-providers.json) · [AOSS](../references/nx809j-boot-candidates/qcom_aoss.json) · [SMEM](../references/nx809j-boot-candidates/smem.json)

```sh
"$TEST_PYTHON" tools/build_qcom_q6v5_source_abi.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$VENDOR_BOOT" --boot-manifest "$BOOT_MANIFEST" \
  --test-python "$TEST_PYTHON" --output /tmp/q6v5-source-review
```

Use o ambiente de compilação preparado e um diretório de saída novo. / Use the prepared build environment and a new output directory.
