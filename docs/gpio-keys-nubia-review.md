# gpio_keys_nubia · Revisão parcial / Partial review

## Português

**Parcial, sem instalação.** A candidata usa o driver Linux v5.10 como base e lógica Nubia inferida do ELF. A revisão recuperou mensagens de `GamekeyStatus` e dos auxiliares sysfs. A mensagem de escrita ocorre após a validação do bitmap, conforme a desmontagem.

Na configuração isolada, 64/64 CRCs de importação, 21/21 etiquetas KCFI e os campos de nome, licença, dependências, aliases e vermagic coincidem. Nove de 24 funções coincidem em bytes brutos. As seções normalizadas ainda diferem e outros caminhos de log permanecem incompletos.

Passaram 2.128 cenários ARM64 de eventos, estado, IRQ e atributos, e 2.112 de inicialização. Os testes adicionais cobrem a ordem dos logs e falhas de alocação e análise de bitmap. Duas compilações limpas geraram o mesmo binário sem assinatura. Os serviços do kernel foram simulados. Dados de plataforma, concorrência, carregamento e hardware permanecem sem teste. BTF foi omitido por falta de vmlinux. Os CRCs vieram do conjunto de diagnóstico.

## English

**Partial, not installed.** The candidate uses Linux v5.10 and Nubia behavior inferred from the ELF. The review restored `GamekeyStatus` and sysfs helper messages. The store message follows bitmap validation, as observed in disassembly.

In the isolated configuration, 64/64 import CRCs, 21/21 KCFI tags and name, license, dependencies, aliases and vermagic match. Nine of 24 functions match in raw bytes. Normalized sections still differ and other log paths remain incomplete.

2,128 ARM64 event, state, IRQ and attribute scenarios and 2,112 probe scenarios passed. Additional tests cover log order and allocation and bitmap parsing failures. Two clean builds produced the same unsigned binary. Kernel services were mocked. Platform data, concurrency, loading and hardware remain untested. BTF was skipped without vmlinux. CRCs came from the diagnostic set.

## Evidências / Evidence

[Resumo](../validation/gpio-keys-nubia-review-summary.json) · [CRCs](../validation/gpio-keys-nubia-review-versions.json) · [KCFI](../validation/gpio-keys-nubia-review-kcfi.json) · [Metadados](../validation/gpio-keys-nubia-review-metadata.json) · [Funções](../validation/gpio-keys-nubia-review-functions.json) · [Runtime](../validation/gpio-keys-nubia-review-runtime.json) · [Eventos](../validation/gpio-keys-nubia-review-emulation.json) · [Probe](../validation/gpio-keys-nubia-review-probe.json) · [Fontes](../references/nx809j-gpio-keys-nubia/SOURCE.md)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gpio_keys_nubia.ko OUT=/tmp/new-gpio-keys-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gpio_keys_nubia_review.sh
~~~

Use o Clang Android do projeto e Python com pyelftools e Unicorn. / Use the project's Android Clang and Python with pyelftools and Unicorn. O script não acessa o aparelho. / The script does not access the device.
