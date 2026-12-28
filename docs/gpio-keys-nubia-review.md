# gpio_keys_nubia · Reconstrução parcial / Partial reconstruction

## Português

A candidata recupera o fluxo de entrada por GPIO e IRQ, a leitura dos sinais pareados, o botão de jogo e os atributos sysfs. A base é o driver Linux v5.10, adaptado com comportamento inferido do ELF original.

Os 63 CRCs de importação compartilhados e 21/21 etiquetas KCFI comparadas coincidem. O original também importa `_printk`. Dez de 24 funções coincidem em bytes brutos. As seções de execução normalizadas diferem e o `vermagic` da candidata difere do original.

A emulação ARM64 comparou 2.112 cenários de eventos, estado e interrupções, além de 2.112 cenários de inicialização com árvores de dispositivos e falhas simuladas. Nenhuma diferença apareceu nos campos observados. Os serviços do kernel e os GPIOs foram simulados. Dados de plataforma, concorrência, entrega real de IRQs e hardware permanecem sem validação. Nada foi assinado ou instalado.

## English

The candidate covers GPIO and IRQ input, paired signal handling, the game button and sysfs attributes. It uses Linux v5.10 as a base with behavior inferred from the stock ELF.

The 63 shared import CRCs and 21/21 compared KCFI tags match. Stock also imports `_printk`. Ten of 24 functions match in raw bytes. Normalized runtime sections differ and the candidate vermagic differs from stock.

ARM64 emulation compared 2,112 event, state and interrupt scenarios and 2,112 probe scenarios with mocked device trees and failures. No differences appeared in the observed fields. Kernel services and GPIOs were mocked. Platform data, concurrency, actual IRQ delivery and hardware remain unverified. Nothing was signed or installed.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-gpio-keys-nubia/SOURCE.md) · [Resumo / Summary](../validation/gpio-keys-nubia-trial.json) · [Ghidra](../validation/gpio-keys-nubia-ghidra-review.json) · [Eventos / Events](../validation/gpio-keys-nubia-offline-emulation.json) · [Inicialização / Probe](../validation/gpio-keys-nubia-offline-probe.json) · [CRCs](../validation/gpio-keys-nubia-offline-versions.json) · [KCFI](../validation/gpio-keys-nubia-offline-kcfi.json) · [Funções / Functions](../validation/gpio-keys-nubia-offline-functions.json) · [Runtime](../validation/gpio-keys-nubia-offline-runtime.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gpio_keys_nubia.ko OUT=/tmp/new-gpio-keys-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gpio_keys_nubia_review.sh
~~~

Use o Clang Android do projeto, Python com pyelftools e Unicorn, e um diretório de saída novo. / Use the project's Android Clang, Python with pyelftools and Unicorn, and a new output directory. O script não acessa o aparelho. / The script does not access the device.
