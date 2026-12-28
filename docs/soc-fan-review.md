# soc_fan · Reconstrução parcial / Partial reconstruction

## Português

A candidata recupera o registro da plataforma `soc,fan`, a leitura da árvore de dispositivos, a configuração PWM, os níveis, a alimentação e a contagem de pulsos por interrupção e temporizador. Os atributos sysfs ficam no grupo `fan`. A implementação foi inferida do módulo original e das interfaces da árvore local. Consulte a [procedência](../references/nx809j-soc-fan/SOURCE.md).

**Resultado parcial.** Os 41/41 CRCs importados coincidem. Os metadados selecionados coincidem, com a versão do kernel diferente. Quatro de 15 funções coincidem em bytes e as seções de execução diferem. Duas compilações limpas produziram o mesmo SHA-256.

A emulação ARM64 comparou 3.072 cenários de controle e 204 cenários de inicialização e remoção. Os resultados observados coincidiram com PWM, GPIO, regulador, interrupções, temporizadores e árvore de dispositivos simulados. A emulação não mede rotação real, temporização ou concorrência. O acesso direto ao callback do provedor PWM segue o comportamento observado no original.

A liberação de recursos em falhas e na remoção precisa de revisão. Os layouts privados foram inferidos. A compilação diagnóstica não gerou BTF e a aceitação pelo kernel do aparelho não foi verificada. Nenhum módulo foi assinado, carregado ou instalado.

## English

The candidate recovers the `soc,fan` platform registration, device-tree parsing, PWM configuration, levels, power control, and interrupt/timer pulse counting. Sysfs attributes use the `fan` group. The implementation was inferred from the stock module and local kernel interfaces.

**Partial result.** All 41 import CRCs match. Selected metadata matches except for the kernel release string. Four of 15 functions match in raw bytes and runtime sections differ. Two clean builds produced the same SHA-256.

ARM64 emulation compared 3,072 control scenarios and 204 probe/removal scenarios with mocked PWM, GPIO, regulator, interrupt, timer and device-tree services. Observed results matched. Real rotation, timing and concurrency remain untested. Direct use of the PWM provider callback follows the observed stock behavior.

Resource cleanup on failure and removal requires review. Private layouts are inferred. The diagnostic build lacked BTF and kernel acceptance on the device is unverified. Nothing was signed, loaded or installed.

## Evidências / Evidence

[Code](../drivers/soc_fan/) · [Summary](../validation/soc-fan-trial.json) · [Ghidra](../validation/soc-fan-ghidra-review.json) · [Control](../validation/soc-fan-offline-emulation.json) · [Probe and removal](../validation/soc-fan-offline-probe-emulation.json) · [CRCs](../validation/soc-fan-offline-versions.json) · [Functions](../validation/soc-fan-offline-functions.json) · [Sections](../validation/soc-fan-offline-runtime.json) · [Metadata](../validation/soc-fan-offline-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/soc_fan.ko OUT=/tmp/new-fan-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_soc_fan_review.sh
~~~

A emulação exige pyelftools e Unicorn. Use a ferramenta Clang Android e o ambiente de compilação do projeto. `OUT` deve ser um diretório novo. A ferramenta só compila e compara arquivos locais. / Emulation requires pyelftools and Unicorn. Use the project's Android Clang toolchain and build environment. `OUT` must be a new directory. The script only builds and compares local files.
