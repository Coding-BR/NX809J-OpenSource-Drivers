# zte_sensor_sensitivity · Comparação com o original / Stock comparison

## Português

A [variante de comparação](../variants/nx809j-stock-review/zte_sensor_sensitivity/) usa a fonte pública do NX769J. Foram adaptados o acesso à classe do Linux 6.12 e os números de linha das mensagens de diagnóstico. O ciclo de inicialização e liberação segue a fonte de origem para comparar o comportamento com o módulo original do NX809J.

Duas compilações em diretórios novos produziram o mesmo SHA-256. A comparação encontrou 21/21 funções com bytes brutos idênticos, runtime normalizado coincidente, 19/19 CRCs de importação gerados de fontes do kernel e metadados coincidentes. A emulação comparou 560 cenários dos callbacks sysfs sem diferenças nos resultados modelados. A saída dos logs foi ignorada.

A variante preserva o tratamento de falhas observado no original. A inicialização ignora o retorno do registro, e alguns caminhos de falha e saída deixam recursos sem liberação. A [variante anterior com limpeza adicional](../variants/nx769j-reference/zte_sensor_sensitivity/) mantém correções de ciclo de vida e difere do original. O código principal em `drivers/zte_sensor_sensitivity/` permanece como reconstrução anterior. A variante de comparação é reproduzida pelo script abaixo e exige revisão de segurança antes de qualquer ensaio no aparelho.

Nenhum módulo foi assinado ou instalado nesta rodada. O ciclo de vida no kernel, a concorrência e a operação física permanecem sem teste.

## English

The [comparison variant](../variants/nx809j-stock-review/zte_sensor_sensitivity/) uses the public NX769J source. It adapts the Linux 6.12 class API and diagnostic line numbers. Initialization and release follow the upstream source for comparison with the NX809J stock module.

Two fresh builds produced the same SHA-256. The comparison found 21/21 identical raw function bodies, matching normalized runtime, 19/19 import CRCs generated from kernel source and matching metadata. Emulation compared 560 sysfs callback scenarios with no differences in modeled results. Log output was ignored.

The variant retains the stock failure handling. Initialization ignores the registration return value, and some failure and exit paths leave resources unreleased. The [previous cleanup variant](../variants/nx769j-reference/zte_sensor_sensitivity/) contains lifecycle corrections and differs from stock. The main `drivers/zte_sensor_sensitivity/` code remains the earlier reconstruction. The comparison variant is built by the script below and needs safety review before any device trial.

No module was signed or installed in this round. Kernel lifecycle, concurrency and physical operation remain untested.

## Evidências / Evidence

[Origem e hashes / Sources and hashes](../references/nx809j-zte-sensor-sensitivity-stock-review/sources.json) · [Fontes do kernel / Kernel sources](../references/nx809j-zte-sensor-sensitivity-stock-review/kernel-source-provenance.json) · [Funções / Functions](../validation/zte-sensor-stock-functions.json) · [Runtime](../validation/zte-sensor-stock-runtime.json) · [CRCs](../validation/zte-sensor-stock-source-crcs.json) · [Emulação / Emulation](../validation/zte-sensor-stock-emulation.json) · [Reprodutibilidade / Reproducibility](../validation/zte-sensor-stock-reproducibility.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-writable-build \
STOCK=/path/zte_sensor_sensitivity.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zte_sensor_stock_review.sh
~~~

O script atualiza arquivos gerados em `KERNEL_OUT`. Requer Clang Android 19 r536225, pyelftools e Unicorn. / The script updates generated files in `KERNEL_OUT`. It requires Android Clang 19 r536225, pyelftools and Unicorn.
