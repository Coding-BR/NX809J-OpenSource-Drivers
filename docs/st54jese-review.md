# st54jese · Reconstrução parcial / Partial reconstruction

## Português

A candidata usa o driver SPI de elemento seguro ST54J como base pública. A [procedência](../references/nx809j-st54jese/SOURCE.md) registra o commit, a licença e os hashes. Os GPIOs e a sequência de alimentação foram adaptados a partir do módulo NX809J.

**Resultado parcial.** Os 49 CRCs de importação do original coincidem. A candidata acrescenta `gpio_free` para liberar os pinos. O `vermagic` coincide, a indicação da ferramenta de compilação difere e quatro de 23 funções coincidem em bytes. As seções de execução diferem.

Passaram 4.608 cenários de alimentação, 938 de mensagens SPI e auxiliar ioctl e 3.360 de despacho ioctl. A abertura e o fechamento cobriram 64 cenários. A candidata corrige a falha da terceira alocação e a liberação no último fechamento após remoção simulada.

O registro e a remoção passaram em 25.920 cenários da candidata, incluindo 240 comparações com o original em configurações válidas. A candidata agora propaga erros de GPIO, aceita o número zero, desfaz solicitações parciais e libera os pinos na remoção. A publicação do dispositivo ocorre após configurar os GPIOs. Foram verificados seis cenários de desconexão e ordem dos bloqueios, além de 40 casos de leitura e escrita com o dispositivo conectado e 40 após desconexão.

Duas compilações limpas produziram o mesmo SHA-256. A compilação diagnóstica não gerou BTF. As chamadas ao kernel e os bloqueios foram simulados. Concorrência real, comportamento elétrico, aceitação pelo kernel e funcionamento físico permanecem sem teste. Nada foi assinado ou instalado.

## English

The candidate uses the public ST54J secure-element SPI driver as its base. The source record identifies the commit, license and hashes. GPIOs and power sequencing were adapted from the NX809J module.

**Partial result.** All 49 stock import CRCs match. The candidate adds `gpio_free` for release. `vermagic` matches, build-tool metadata differs, and four of 23 functions match in raw bytes. Runtime sections differ.

The tests passed 4,608 power scenarios, 938 SPI message and ioctl-helper cases, 3,360 ioctl dispatch cases and 64 open/release scenarios. The candidate fixes the third-allocation failure return and frees detached memory on last close in simulated removal.

Registration and removal passed 25,920 candidate scenarios, including 240 comparisons with stock in valid configurations. The candidate propagates GPIO errors, supports GPIO zero, unwinds partial requests and releases pins on removal. Device publication follows GPIO configuration. Six detach and lock-order scenarios passed, along with 40 connected read/write cases and 40 detached cases.

Two clean builds produced the same SHA-256. The diagnostic build lacked BTF. Kernel services and locks were mocked. Real concurrency, electrical behavior, kernel acceptance and physical operation remain untested. Nothing was signed or installed.

## Evidências / Evidence

[Code](../drivers/st54jese/) · [Summary](../validation/st54jese-trial.json) · [Power emulation](../validation/st54jese-offline-power.json) · [SPI and ioctl helper](../validation/st54jese-offline-spi.json) · [Ioctl dispatch](../validation/st54jese-offline-ioctl.json) · [Open and release](../validation/st54jese-offline-open.json) · [Probe and remove](../validation/st54jese-offline-probe.json) · [Detach](../validation/st54jese-offline-detach.json) · [Read and write](../validation/st54jese-offline-io.json) · [Layout probe](../validation/st54jese-offline-spi-layout.json) · [CRCs](../validation/st54jese-offline-versions.json) · [Functions](../validation/st54jese-offline-functions.json) · [Sections](../validation/st54jese-offline-runtime.json) · [Metadata](../validation/st54jese-offline-metadata.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/st54jese.ko OUT=/tmp/new-st54-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_st54jese_review.sh
~~~

Use o ambiente Clang Android do projeto. A emulação exige pyelftools e Unicorn. `OUT` deve ser um diretório novo. O script só compila e compara arquivos locais. / Use the project's Android Clang environment. Emulation requires pyelftools and Unicorn. `OUT` must be a new directory. The script only builds and compares local files.
