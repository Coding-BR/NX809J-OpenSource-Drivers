# gpio_keys_nubia · Revisão parcial / Partial review

## Português

**Revisão offline concluída.** O [ensaio no aparelho](gpio-keys-nubia-device-trial.md) confirmou boot, identidade e chave Game Space. O driver trata os botões físicos Nubia, seus eventos de entrada e fontes de despertar. A candidata usa o driver Linux v5.10 como base e lógica Nubia inferida do ELF original.

Cinco compilações limpas produziram o mesmo binário sem assinatura. Coincidiram 64/64 CRCs de importação e 21/21 etiquetas KCFI. Nome, licença, dependências e aliases coincidem. O prefixo de versão do vermagic difere do original e corresponde à versão da compilação do kernel alvo. Os demais indicadores coincidem. A aceitação pelo kernel segue sem teste.

A comparação de bytes brutos das funções encontrou 15/24 correspondências. O runtime normalizado ainda difere. Em 2.128 cenários de eventos, atributos e IRQ, 2.112 de inicialização e 18.432 de suspensão e retomada, os campos observados coincidiram. Outros 16.384 cenários de escrita e 384 de leitura de atributos coincidiram, incluindo 384 com mudanças de IRQ. Também coincidiram 15.552 sequências de IRQ e trabalho adiado e 1.600 inicializações com dados de plataforma simulados. Os serviços de GPIO, IRQ e entrada foram simulados. Callbacks de plataforma, concorrência, botões físicos e despertar permanecem sem validação. Alguns caminhos privados e de log ainda exigem revisão. BTF foi omitido por falta de vmlinux e os CRCs vieram do conjunto de diagnóstico.

Na coleta somente leitura, o arquivo em `/vendor_dlkm/lib/modules/gpio_keys_nubia.ko` coincidiu com o hash do original de referência e o módulo estava live. Isso não identifica independentemente os bytes já carregados na memória. Essa coleta antecedeu a gravação autorizada do ensaio.

## English

**Offline review completed.** The [device trial](gpio-keys-nubia-device-trial.md) confirmed boot, identity and the Game Space switch. The driver handles Nubia physical keys, input events and wake sources. The candidate uses Linux v5.10 and Nubia behavior inferred from the original ELF.

Five clean builds produced the same unsigned binary. 64/64 import CRCs and 21/21 KCFI tags match. Name, license, dependencies and aliases match. The vermagic release prefix differs from stock and matches the target kernel build release. The remaining flags match. Kernel acceptance remains untested.

Raw function bytes match for 15/24 functions. Normalized runtime still differs. The observed fields matched across 2,128 event, attribute and IRQ cases, 2,112 probe cases and 18,432 suspend/resume cases. Another 16,384 attribute writes and 384 reads matched, including 384 cases with IRQ transitions. Another 15,552 IRQ and deferred-work sequences and 1,600 platform-data probes matched. GPIO, IRQ and input services were mocked. Platform callbacks, concurrency, physical keys and wakeup remain unverified. Some private behavior and log paths need review. BTF was skipped without vmlinux and CRCs came from the diagnostic set.

A read-only collection found the on-device file hash matching the stock reference and the module live. This does not independently identify the code already loaded in memory. This collection preceded the authorized trial write.

## Evidências / Evidence

[Resumo](../validation/gpio-keys-nubia-next-summary.json) · [CRCs](../validation/gpio-keys-nubia-next-versions.json) · [KCFI](../validation/gpio-keys-nubia-next-kcfi.json) · [Metadados](../validation/gpio-keys-nubia-next-metadata.json) · [Funções](../validation/gpio-keys-nubia-next-functions.json) · [Runtime](../validation/gpio-keys-nubia-next-runtime.json) · [Eventos](../validation/gpio-keys-nubia-next-emulation.json) · [Probe](../validation/gpio-keys-nubia-next-probe.json) · [Suspensão](../validation/gpio-keys-nubia-next-pm.json) · [Atributos](../validation/gpio-keys-nubia-next-sysfs.json) · [Trabalho adiado](../validation/gpio-keys-nubia-next-work.json) · [Dados de plataforma](../validation/gpio-keys-nubia-next-platform.json) · [Fontes](../references/nx809j-gpio-keys-nubia/SOURCE.md)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gpio_keys_nubia.ko OUT=/tmp/new-gpio-keys-review \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gpio_keys_nubia_review.sh
~~~

Use o Clang Android do projeto e Python com pyelftools e Unicorn. / Use the project's Android Clang and Python with pyelftools and Unicorn. O script não acessa o aparelho. / The script does not access the device.

[Ensaio preparado / Prepared trial](gpio-keys-nubia-device-trial.md) · [Assinatura](../validation/gpio-keys-nubia-signed-trial.json) · [Pré-verificação](../validation/gpio-keys-nubia-image-preflight.json)
