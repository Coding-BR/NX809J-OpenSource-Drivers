# QTI AMOLED ECM · Fontes / Sources

| Arquivo / File | Origem / Origin | SHA-256 |
|---|---|---|
| `drivers/qti_amoled_ecm/qti_amoled_ecm.c` | [Crisp Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/hwmon/qti_amoled_ecm.c), revisão / revision `e3790eee85fb8ebee9df53b6fe198980b5a76467`, GPL-2.0-only | `b6d9c76783a8241943d2b8a1b78c2fd3d76531c7037bd9e5522da34da2e69602` original |
| `drivers/qti_amoled_ecm/panel_event_notifier.h` | [Cabeçalho do provedor reconstruído / Reconstructed provider header](../../drivers/panel_event_notifier/panel_event_notifier.h), GPL-2.0-only. Origem e revisão em [fontes do provedor](../nx809j-panel-event-notifier/SOURCE.md). | `676d362d82512450943c435b622eb52e87169f8abc5473b68da70ef49611851f` |
| [`panel_event_notifier-public.h`](panel_event_notifier-public.h) | [Crisp Xiaomi SM8750](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/panel_event_notifier.h), GPL-2.0-only. Revisado e substituído pelo cabeçalho do provedor / Reviewed and superseded by the provider header. | `cdecf0aa8e974b1199e7bb8e1917b289e3b35083f3974f3c57ccdcd5ce12fbb5` |

O arquivo C usa o cabeçalho local e adapta o retorno de `remove` à API 6.12. A configuração de build habilita o notificador. A [alteração do C](changes.patch) é preservada. A [pesquisa anterior](header-survey.json) e o [probe anterior](../../validation/qti_amoled_ecm-public-header-abi.json) documentam a divergência histórica.

The C file uses the local header and adapts the `remove` return type to the 6.12 API. The build enables the notifier. The earlier header survey and probe retain the historical mismatch.

A comparação direta dos módulos e cabeçalhos está na [evidência de ABI](../../validation/qti_amoled_ecm-panel-abi.json). / The [ABI evidence](../../validation/qti_amoled_ecm-panel-abi.json) compares the modules and headers directly.
