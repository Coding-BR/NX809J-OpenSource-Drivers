# st54jese · Reconstrução parcial / Partial reconstruction

## Português

A candidata usa o driver SPI de elemento seguro ST54J como base pública. A [procedência](../references/nx809j-st54jese/SOURCE.md) registra o commit, a licença e os hashes. O código foi adaptado para os GPIOs e o controle de alimentação observados no módulo NX809J.

**Resultado parcial.** Os 49/49 CRCs importados coincidem e os metadados selecionados coincidem. A indicação da ferramenta de compilação difere. O `vermagic` coincide na compilação atual. Sete de 23 funções coincidem em bytes e as seções de execução diferem.

A emulação ARM64 comparou 4.608 cenários de alimentação, GPIO e espera com relógio e GPIO simulados. Nenhuma divergência foi observada nos campos comparados. Duas compilações limpas produziram o mesmo SHA-256.

Outros 938 casos cobrem 650 mensagens SPI e 288 comandos do auxiliar de mensagens ioctl, incluindo limites, falhas de cópia e desconexão. O despacho ioctl passou em mais 3.360 casos emulados, incluindo controles escalares, mensagens, falhas de alocação e cópia. Outros tipos de falha de memória de usuário, remoção real e concorrência ainda precisam de validação. Mais 64 cenários de abertura e fechamento passaram. A candidata corrige o retorno na falha da terceira alocação e evita consultar um ponteiro inválido quando não há dispositivo. Em dois cenários de remoção simulada, a candidata libera a memória no último fechamento, enquanto o original a mantém alocada. Em 10.240 cenários de registro e remoção simulados, a candidata passou após corrigir o limite para um dispositivo e a preparação de chip select para 20 µs. O original e a candidata ainda ignoram erros de solicitação e direção de GPIO. Esse tratamento precisa ser resolvido antes de qualquer teste físico. A compilação diagnóstica não gerou BTF. O funcionamento físico e a aceitação pelo kernel permanecem sem teste. Nada foi assinado ou instalado.

## English

The candidate uses the public ST54J secure-element SPI driver as its base. The source record identifies the commit, license and hashes. Numeric GPIOs and power control were adapted from the NX809J module.

**Partial result.** All 49 import CRCs and selected metadata match. Build-tool metadata differs. The current build matches `vermagic`. Seven of 23 functions match in raw bytes and runtime sections differ.

ARM64 emulation compared 4,608 power, GPIO and wait scenarios with a mocked clock and GPIO. No differences were observed in the compared fields. Two clean builds produced the same SHA-256.

A further 938 cases cover SPI messages and the ioctl message helper, including boundaries, copy failures and disconnection. Another 3,360 emulated ioctl dispatch cases cover scalar controls, messages and allocation and copy failures. Another 10,240 simulated registration and removal cases passed after correcting the device limit to one and the chip-select setup delay to 20 µs. Both stock and candidate still ignore GPIO request and direction errors. That handling needs resolution before physical testing. Other user-memory faults, real removal and concurrency still need validation. Another 64 open/release scenarios passed. The candidate fixes the third-allocation failure return and avoids a potentially invalid pointer on a missing device. In two simulated removal scenarios, it frees detached memory on last close while the stock code retains it. The diagnostic build lacked BTF. Physical operation and kernel acceptance remain untested. Nothing was signed or installed.

## Evidências / Evidence

[Code](../drivers/st54jese/) · [Summary](../validation/st54jese-trial.json) · [Power emulation](../validation/st54jese-offline-power.json) · [SPI and ioctl helper](../validation/st54jese-offline-spi.json) · [Ioctl dispatch](../validation/st54jese-offline-ioctl.json) · [Open and release](../validation/st54jese-offline-open.json) · [Probe and remove](../validation/st54jese-offline-probe.json) · [Layout probe](../validation/st54jese-offline-spi-layout.json) · [CRCs](../validation/st54jese-offline-versions.json) · [Functions](../validation/st54jese-offline-functions.json) · [Sections](../validation/st54jese-offline-runtime.json) · [Metadata](../validation/st54jese-offline-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/st54jese.ko OUT=/tmp/new-st54-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_st54jese_review.sh
~~~

Use o ambiente Clang Android do projeto. A emulação exige pyelftools e Unicorn. `OUT` deve ser um diretório novo. O script só compila e compara arquivos locais. / Use the project's Android Clang environment. Emulation requires pyelftools and Unicorn. `OUT` must be a new directory. The script only builds and compares local files.
