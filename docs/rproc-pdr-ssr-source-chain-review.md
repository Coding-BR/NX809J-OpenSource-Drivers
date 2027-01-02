# Remoteproc e PDR · Cadeia SSR / SSR source chain

## Português

A variante SSR de `rproc_qcom_common` foi recompilada duas vezes com resultados idênticos. Coincidiram 48/48 funções, 22/22 CRCs de exportação, 18 marcas KCFI e o runtime normalizado. As 74 importações do kernel e oito de módulos vieram de objetos recompilados. Dez cenários SSR simulados coincidiram.

O `pdr_interface` foi recompilado com essa variante como provedor. Duas compilações produziram o mesmo ELF. Coincidiram 14/14 funções, 4/4 CRCs de exportação e o runtime normalizado. O PDR usa 29 CRCs do kernel e 17 de módulos recompilados.

A cadeia continua parcial porque `qcom_glink` e `qcom_glink_smem` mantêm limitações documentadas. A simulação usa serviços simulados. Nenhum módulo foi instalado ou testado no aparelho.

## English

The SSR variant of `rproc_qcom_common` produced identical ELF files in two builds. All 48 functions, 22 export CRCs, 18 KCFI prefixes and normalized runtime match. The 74 kernel and eight module imports came from rebuilt objects. Ten simulated SSR cases matched.

`pdr_interface` was rebuilt with that variant as its provider. Two builds produced identical ELF files. All 14 functions, four export CRCs and normalized runtime match. PDR uses 29 kernel and 17 rebuilt module imports.

The chain remains partial because `qcom_glink` and `qcom_glink_smem` have documented limitations. Simulation uses mocked services. No module was installed or tested on the device.

## Evidências / Evidence

- [Remoteproc report](../validation/rproc-qcom-common-ssr-source-review/report.json) · [functions](../validation/rproc-qcom-common-ssr-source-review/functions.json) · [runtime](../validation/rproc-qcom-common-ssr-source-review/runtime.json) · [KCFI](../validation/rproc-qcom-common-ssr-source-review/kcfi.json) · [SSR emulation](../validation/rproc-qcom-common-ssr-source-review/emulation.json)
- [PDR report](../validation/pdr-interface-ssr-source-review/report.json) · [functions](../validation/pdr-interface-ssr-source-review/functions.json) · [runtime](../validation/pdr-interface-ssr-source-review/runtime.json)
- [Hashes de reprodução / Reproduction hashes](../validation/rproc-pdr-ssr-reproducibility.json)
- [Fontes remoteproc](../references/nx809j-rproc-qcom-common-ssr-source-review/sources.json) · [Fontes PDR](../references/nx809j-pdr-interface-ssr-source-review/sources.json) · [Alteração SSR](../references/nx809j-rproc-qcom-common-ssr-order/ssr-initializer-order.patch)

## Reprodução / Reproduction

Use o ambiente de [GLINK debug](qti-glink-debug-source-chain-review.md). O cache original precisa conter os provedores verificados da mesma sessão. O script cria um cache separado em `NEW_OUTPUT`. / Use the GLINK debug environment and a verified same-session provider cache. The script creates a separate cache under `NEW_OUTPUT`.

~~~sh
export KERNEL_SOURCE KERNEL_OUT STOCK_DIR PROVIDER_CACHE NEW_OUTPUT TEST_PYTHON
export NX809J_PROVIDER_CACHE_SESSION
bash tools/build_rproc_pdr_ssr_chain.sh
~~~
