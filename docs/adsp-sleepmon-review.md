# adsp_sleepmon · Revisão offline / Offline review

## Português

A candidata pública OnePlus coincide em 34/34 funções e 71/71 CRCs de importação nas comparações offline existentes. A exportação também coincide. A nova sondagem do cabeçalho local reproduziu o CRC `0x869bde71` de `qcom_smem_get` observado no original. Os outros provedores foram conferidos nos módulos locais. A atribuição de `qcom_smem_get` ao provedor `smem` continua inferida pela dependência declarada e pela fonte. O binário do provedor não foi coletado.

O prefixo de `vermagic` difere. A aceitação pelo kernel, a comunicação com o DSP e o funcionamento físico permanecem sem teste. Nada foi assinado, carregado ou instalado nesta revisão.

## English

The public OnePlus candidate matches 34/34 functions and 71/71 import CRCs in the offline comparisons. Its export also matches. A local header probe reproduced the stock `qcom_smem_get` CRC `0x869bde71`. Other providers were checked against local modules. Ownership of `qcom_smem_get` by `smem` remains inferred from the declared dependency and source. The provider binary was not collected.

The `vermagic` prefix differs. Kernel acceptance, DSP communication and physical operation remain untested. Nothing was signed, loaded or installed in this review.

[Fontes / Sources](../references/nx809j-adsp-sleepmon-review/SOURCE.md) · [Código / Code](../drivers/offline_qcom_batch/adsp_sleepmon.c) · [Auditoria / Audit](../validation/adsp-sleepmon-candidate.json) · [CRC](../validation/adsp-sleepmon-smem-review.json) · [Compilações / Builds](../validation/adsp-sleepmon-reproducibility.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/adsp_sleepmon.ko PROVIDER_DIR=/path/stock-modules OUT=/tmp/new-sleepmon-review \
TEST_PYTHON=python3 bash tools/build_adsp_sleepmon_review.sh
~~~

Use uma saída nova. Nunca carregue a sondagem. / Use a new output directory. Never load the probe.
