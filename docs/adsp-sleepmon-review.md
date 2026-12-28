# adsp_sleepmon · Revisão offline / Offline review

## Português

A candidata pública OnePlus coincide em 34/34 funções e 71/71 CRCs de importação nas comparações offline existentes. A exportação também coincide. A nova sondagem do cabeçalho local reproduziu o CRC `0x869bde71` de `qcom_smem_get` observado no original. Os outros provedores foram conferidos nos módulos locais. A atribuição de `qcom_smem_get` ao provedor `smem` continua inferida pela dependência declarada e pela fonte. O binário do provedor não foi coletado.

O prefixo de `vermagic` difere. A aceitação pelo kernel, a comunicação com o DSP e o funcionamento físico permanecem sem teste. Nada foi assinado, carregado ou instalado nesta revisão.

A comparação ARM64 adicional passou em 9.184 casos sintéticos. Foram comparados 128 controles locais de panic, 1.152 controles de panic do ADSP, 128 notificações de suspensão e 7.776 combinações de atividade de áudio. Os testes verificam retorno, estado e notificações de despertar quando aplicável. As posições dos campos foram obtidas do código e das referências no binário original.

A emulação substitui serviços do kernel por respostas simuladas. Comunicação RPMsg real, leitura de SMEM real, ciclo de vida do dispositivo, concorrência e funcionamento do DSP permanecem pendentes.

## English

The public OnePlus candidate matches 34/34 functions and 71/71 import CRCs in the offline comparisons. Its export also matches. A local header probe reproduced the stock `qcom_smem_get` CRC `0x869bde71`. Other providers were checked against local modules. Ownership of `qcom_smem_get` by `smem` remains inferred from the declared dependency and source. The provider binary was not collected.

The `vermagic` prefix differs. Kernel acceptance, DSP communication and physical operation remain untested. Nothing was signed, loaded or installed in this review.

The additional ARM64 comparison passed 9,184 synthetic cases. These cover 128 local panic controls, 1,152 ADSP panic controls, 128 suspend notifications and 7,776 audio activity combinations. Tests compare return values, state and wake notifications where applicable. Field offsets were obtained from the source and references in the stock binary.

Kernel services are mocked. Real RPMsg communication, SMEM access, device lifecycle, concurrency and DSP operation remain unverified.

[Emulação / Emulation](../validation/adsp-sleepmon-offline-emulation.json) · [Teste / Test](../tools/test_adsp_sleepmon_offline.py)

[Fontes / Sources](../references/nx809j-adsp-sleepmon-review/SOURCE.md) · [Código / Code](../drivers/offline_qcom_batch/adsp_sleepmon.c) · [Auditoria / Audit](../validation/adsp-sleepmon-candidate.json) · [CRC](../validation/adsp-sleepmon-smem-review.json) · [Compilações / Builds](../validation/adsp-sleepmon-reproducibility.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/adsp_sleepmon.ko PROVIDER_DIR=/path/stock-modules OUT=/tmp/new-sleepmon-review \
TEST_PYTHON=python3 bash tools/build_adsp_sleepmon_review.sh
~~~

Use uma saída nova. Nunca carregue a sondagem. / Use a new output directory. Never load the probe.
