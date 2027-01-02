# QTI GLINK ADC · Cadeia de fontes / Source chain

## Português

**Diagnóstico parcial.** O ADC foi ligado duas vezes à versão de `qti_pmic_glink` compilada da fonte OnePlus. As duas compilações produziram o mesmo ELF. As 8 funções e o runtime normalizado coincidem com o original. Os 14 cenários simulados de ADC passaram.

Os 19 CRCs de importação do kernel vieram de objetos compilados. Os três exports do PMIC vieram do módulo compilado. O CRC de `pmic_glink_register_client` ainda difere. O ADC foi ligado com `0xe4412139`, enquanto o original importa `0xb0110b62`. Os outros dois CRCs do PMIC coincidem. O módulo diagnóstico não é compatível com a versão original do provedor quanto a esse CRC.

O [PMIC recompilado](../validation/qti-pmic-glink-source-chain-review/report.json) tem 15/15 funções e runtime normalizado coincidentes. Seus 53 imports de kernel e 8 imports de módulos vieram de fontes compiladas. O caminho transitivo ainda inclui versões parciais de remoteproc e PDR. O CRC de registro e a compatibilidade integral da cadeia permanecem pendentes. Nenhum módulo foi assinado ou instalado nesta revisão.

## English

**Partial diagnostic.** The ADC was linked twice against the OnePlus source-built `qti_pmic_glink`. Both builds produced the same ELF. All eight functions and normalized runtime match stock. Fourteen modeled ADC cases passed.

The 19 kernel import CRCs came from compiled objects. The three PMIC exports came from its compiled module. The `pmic_glink_register_client` CRC differs. The ADC was linked with `0xe4412139`, while stock imports `0xb0110b62`. The other two PMIC CRCs match. The diagnostic is incompatible with the stock provider for this CRC.

The rebuilt PMIC matches 15/15 functions and normalized runtime. Its 53 kernel imports and eight module imports came from compiled sources. The transitive chain still includes partial remoteproc and PDR providers. The registration CRC and full chain compatibility remain unresolved. No module was signed or installed in this review.

## Evidências e reprodução / Evidence and reproduction

[Relatório / Report](../validation/qti-glink-adc-source-chain-review/report.json) · [Funções / Functions](../validation/qti-glink-adc-source-chain-review/functions.json) · [Runtime](../validation/qti-glink-adc-source-chain-review/runtime.json) · [Emulação / Emulation](../validation/qti-glink-adc-source-chain-review/emulation.json)

[Fontes do ADC / ADC sources](../references/nx809j-qti-glink-adc-source-review/sources.json) · [Fontes do PMIC / PMIC sources](../references/nx809j-qti-pmic-glink-source-review/sources.json) · [Kernel ADC](../references/nx809j-qti-glink-adc-source-review/kernel-providers.json) · [Kernel PMIC](../references/nx809j-qti-pmic-glink-source-review/kernel-providers.json)

Prepare o kernel e a cadeia Clang Android 12833971. Use um cache de provedores dedicado e uma saída nova. / Prepare the kernel and Android Clang 12833971. Use a dedicated provider cache and a new output directory.

~~~sh
export NX809J_PROVIDER_CACHE_SESSION=adc-local-review
mkdir -p "$PROVIDER_CACHE"
python3 tools/build_qti_glink_consumer_source_chain.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-directory "$STOCK_DIR" --provider-cache "$PROVIDER_CACHE" \
  --output "$NEW_OUTPUT"
~~~
