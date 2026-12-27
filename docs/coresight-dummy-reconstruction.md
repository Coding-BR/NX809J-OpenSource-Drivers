# coresight-dummy · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Ensaio offline com diferenças pendentes.** O candidato compila e a assinatura PKCS#7 local foi verificada. Sete das nove funções têm bytes idênticos. Os 29 CRCs de importação do original coincidem, mas o candidato adiciona `kfree`, totalizando 30 importações. A comparação das seções e relocações não passou.

A base pública contém a integração QMI. O candidato adapta o controle de modo e a reserva de IDs ao código do kernel preparado. Libera a requisição temporária e reinicia o modo em caso de falha. A propriedade da memória foi conferida na implementação pública do provedor e continua pendente de confirmação para o provedor do aparelho. `dummy_probe` e `dummy_source_enable` ainda diferem. O prefixo de versão de `vermagic` também difere. Nenhum módulo foi instalado ou carregado. A aceitação pelo kernel e o funcionamento físico não foram testados.

[Fontes](../references/nx809j-coresight-dummy/SOURCE.md) · [Código](../drivers/coresight-dummy/) · [Auditoria](../validation/coresight-dummy-trial.json) · [Funções](../validation/coresight-dummy-function-comparison.json) · [Seções](../validation/coresight-dummy-runtime-comparison.json) · [Certificado](../certificates/coding-br-coresight-dummy.pem)

## English

**Offline trial with differences pending.** The candidate builds and its local PKCS#7 signature was verified. Seven of nine functions have identical bytes. All 29 stock import CRCs match, but the candidate adds `kfree`, for 30 imports. Section and relocation comparison did not pass.

The public base includes QMI integration. The candidate adapts mode handling and trace ID reservation to the prepared kernel. It frees the temporary request and clears the mode on assignment failure. Memory ownership was checked against the public provider implementation and remains unverified for the device provider. `dummy_probe` and `dummy_source_enable` still differ. The `vermagic` release prefix also differs. No module was installed or loaded. Kernel acceptance and physical operation remain untested.

[Sources](../references/nx809j-coresight-dummy/SOURCE.md) · [Code](../drivers/coresight-dummy/) · [Audit](../validation/coresight-dummy-trial.json) · [Functions](../validation/coresight-dummy-function-comparison.json) · [Sections](../validation/coresight-dummy-runtime-comparison.json) · [Certificate](../certificates/coding-br-coresight-dummy.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/coresight-dummy.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_coresight_dummy_trial.sh
~~~

Use Android Clang 12833971 and Python with pyelftools. The script produces an unsigned local trial. The private signing key remains local.
