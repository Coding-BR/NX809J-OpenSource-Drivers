# qti_amoled_ecm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti_amoled_ecm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com ABI do notificador conferida.** As 16/16 funções, 39/39 entradas de versão e as seções e relocações normalizadas coincidem com o original. Sete cenários simulados passaram. A assinatura PKCS#7 local foi verificada.

O cabeçalho do consumidor agora é idêntico ao do candidato reconstruído de `panel_event_notifier`. Os CRCs de registro e remoção coincidem com as exportações do provedor original e compilado, e com as importações do consumidor original e reconstruído. O cabeçalho público anterior permanece arquivado. O probe sintético anterior produziu um CRC diferente para registro, pois sua definição reduzida não reproduziu o provedor completo. O resultado do provedor compilado é a referência desta verificação.

Duas compilações passaram na comparação normalizada. Os arquivos ELF completos diferem em bytes. O prefixo de release de `vermagic` difere do original. Aceitação pelo kernel, vínculo ao painel e funcionamento físico permanecem sem teste. Nenhuma instalação foi realizada.

[Fontes](../references/nx809j-qti-amoled-ecm/SOURCE.md) · [Código](../drivers/qti_amoled_ecm/) · [Auditoria](../validation/qti_amoled_ecm-candidate.json) · [ABI do provedor](../validation/qti_amoled_ecm-panel-abi.json) · [Funções](../validation/qti_amoled_ecm-function-comparison.json) · [Seções](../validation/qti_amoled_ecm-runtime-comparison.json) · [Repetição](../validation/qti_amoled_ecm-repeat.json) · [Certificado](../certificates/coding-br-qti_amoled_ecm.pem)

## English

**Offline match with notifier ABI checked.** All 16 functions, 39 version entries and normalized sections and relocations match stock. Seven simulated scenarios passed. The local PKCS#7 signature was verified.

The consumer header now matches the reconstructed `panel_event_notifier` header. Registration and unregistration CRCs match the original and compiled provider exports and the original and rebuilt consumer imports. The earlier public header is archived. The earlier synthetic probe produced a different registration CRC because its reduced definition did not reproduce the full provider. This check uses the compiled provider.

Two builds passed normalized comparison. The complete ELF files differ in bytes. The vermagic release prefix differs from stock. Kernel acceptance, panel binding and physical behavior remain untested. No installation was performed.

[Sources](../references/nx809j-qti-amoled-ecm/SOURCE.md) · [Code](../drivers/qti_amoled_ecm/) · [Audit](../validation/qti_amoled_ecm-candidate.json) · [Provider ABI](../validation/qti_amoled_ecm-panel-abi.json) · [Functions](../validation/qti_amoled_ecm-function-comparison.json) · [Sections](../validation/qti_amoled_ecm-runtime-comparison.json) · [Repeat](../validation/qti_amoled_ecm-repeat.json) · [Certificate](../certificates/coding-br-qti_amoled_ecm.pem)

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_amoled_ecm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh qti_amoled_ecm
~~~
