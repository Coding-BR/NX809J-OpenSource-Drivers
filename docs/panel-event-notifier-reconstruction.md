# panel_event_notifier · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Pré-verificação / Image preflight](panel-event-notifier-image-preflight.md)

[Ensaio no aparelho / Device trial](panel-event-notifier-device-trial.md)

## Português

**Comparação offline aprovada.** As 5/5 funções, os 4/4 CRCs de importação e as 3/3 exportações com CRCs coincidem. As seções e relocações comparadas coincidem. A assinatura PKCS#7 local foi verificada. Doze cenários emulados cobriram registro, entradas inválidas, duplicação, entrega por painel e etiqueta e cancelamento.

O cabeçalho público foi adaptado para quatro clientes conforme o tamanho da tabela e os limites observados no original. Os CRCs das três exportações coincidem com os do original. O prefixo de versão de `vermagic` difere. A aceitação pelo kernel e a integração com o painel real continuam sem teste. Nada foi instalado ou carregado.

[Fontes](../references/nx809j-panel-event-notifier/SOURCE.md) · [Código](../drivers/panel_event_notifier/) · [Auditoria](../validation/panel-event-notifier-candidate.json) · [Funções](../validation/panel-event-notifier-function-comparison.json) · [Seções](../validation/panel-event-notifier-runtime-comparison.json) · [Emulação](../validation/panel-event-notifier-emulation.json) · [Certificado](../certificates/coding-br-panel-event-notifier.pem)

## English

**Offline comparison passed.** All 5/5 functions, 4/4 import CRCs and 3/3 exports with CRCs match. Compared sections and relocations match. The local PKCS#7 signature was verified. Twelve emulated cases covered registration, invalid inputs, duplication, panel and tag routing, and unregistration.

The public header was adapted to four clients based on the stock table size and bounds. All three export CRCs match stock. The `vermagic` release prefix differs. Kernel acceptance and real panel integration remain untested. Nothing was installed or loaded.

[Sources](../references/nx809j-panel-event-notifier/SOURCE.md) · [Code](../drivers/panel_event_notifier/) · [Audit](../validation/panel-event-notifier-candidate.json) · [Functions](../validation/panel-event-notifier-function-comparison.json) · [Sections](../validation/panel-event-notifier-runtime-comparison.json) · [Emulation](../validation/panel-event-notifier-emulation.json) · [Certificate](../certificates/coding-br-panel-event-notifier.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/panel_event_notifier.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_panel_event_notifier.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
