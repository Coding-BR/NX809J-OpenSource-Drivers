# zlog_test · Reconstrução parcial / Partial reconstruction

[Revisão do ciclo de vida / Lifetime review](zlog-test-lifetime-review.md)

## Português

A candidata recupera a interface `zlog_enable_test`, cinco filas de trabalho, os registros de teste e os callbacks de consulta e dump. A análise usa o módulo ARM64 original e suas relocações. As [fontes](../references/nx809j-zlog-test/SOURCE.md) registram a procedência.

**Resultado parcial.** Os 18/18 CRCs de importação coincidem quando a compilação diagnóstica usa a exportação original de `zte_misc`. A recompilação do código atual de `zte_misc` confirmou o CRC `0xfd820cec` de `zte_misc_register_callback`. A integração entre as candidatas permanece sem teste. As funções em bytes e as seções de execução ainda divergem. A versão de identificação do kernel na compilação local também difere da original.

A emulação ARM64 comparou 960 sequências com serviços simulados, incluindo falhas de registro, entradas inválidas, ativação, desativação e callbacks. Os campos observados coincidiram. Logs, temporizadores reais, concorrência e hardware permanecem sem validação. Duas compilações limpas produziram o mesmo SHA-256.

O módulo original não destrói as filas no caminho de saída observado. A candidata preserva esse comportamento para comparação e exige revisão do ciclo de vida antes de qualquer uso. Nada foi assinado ou instalado.

## English

The candidate recovers the `zlog_enable_test` interface, five workqueues, test records, and polling and dump callbacks. Analysis uses the stock ARM64 module and its relocations. The [sources](../references/nx809j-zlog-test/SOURCE.md) record provenance.

**Partial result.** All 18 import CRCs match when the diagnostic build uses the stock `zte_misc` export. A fresh build of the current `zte_misc` source confirmed the stock `zte_misc_register_callback` CRC `0xfd820cec`. Integration between candidates remains untested. Raw functions and runtime sections still differ. The local kernel version string also differs from stock.

ARM64 emulation compared 960 sequences with mocked services, including registration failures, invalid inputs, enable, disable and callbacks. Observed fields matched. Logs, real timers, concurrency and hardware remain unverified. Two clean builds produced the same SHA-256.

The observed stock exit path does not destroy the workqueues. The candidate preserves this behavior for comparison and needs lifetime review before any use. Nothing was signed or installed.

[Code](../drivers/zlog_test/) · [Summary](../validation/zlog-test-trial.json) · [Emulation](../validation/zlog-test-offline-emulation.json) · [CRCs](../validation/zlog-test-offline-versions.json) · [Functions](../validation/zlog-test-offline-functions.json) · [Sections](../validation/zlog-test-offline-runtime.json) · [Provider check](../validation/zlog-test-provider-check.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zlog_test.ko ZTE_MISC_STOCK=/path/zte_misc.ko OUT=/tmp/new-zlog-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zlog_test_review.sh
~~~

A emulação exige pyelftools e Unicorn. A saída deve ser um diretório novo. Não carregue a candidata. / Emulation requires pyelftools and Unicorn. Use a new output directory. Do not load the candidate.
