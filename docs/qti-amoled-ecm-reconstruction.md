# qti_amoled_ecm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada com ABI pendente.** 39/39 entradas de versão, 16/16 funções com bytes iguais e seções normalizadas coincidentes. Sete verificações simuladas cobrem eventos de tela. A assinatura PKCS#7 local foi verificada.

O driver controla o monitoramento ECM do painel AMOLED. O CRC de registro do notificador produzido pelo cabeçalho público difere do importado pelo original. Os valores de enumeração e a estrutura precisam de confirmação no provedor real. Os CRCs do candidato vêm da tabela diagnóstica. O prefixo de release de `vermagic` difere. Aceitação pelo kernel e funcionamento físico permanecem sem teste. Nada foi instalado ou carregado.

[Fontes e probe](../references/nx809j-qti-amoled-ecm/SOURCE.md) · [Código](../drivers/qti_amoled_ecm/) · [Auditoria](../validation/qti_amoled_ecm-candidate.json) · [Funções](../validation/qti_amoled_ecm-function-comparison.json) · [Seções](../validation/qti_amoled_ecm-runtime-comparison.json) · [Teste](../validation/qti_amoled_ecm-host-test.txt) · [Certificado](../certificates/coding-br-qti_amoled_ecm.pem).

## English

**Offline comparison passed with ABI review pending.** 39/39 version entries, 16/16 matching function byte sequences and matching normalized sections. Seven simulated checks cover display events. The local PKCS#7 signature was verified.

The driver controls AMOLED panel ECM monitoring. The public header produces a notifier registration CRC different from the original import. Enum values and structure layout need confirmation against the actual provider. Candidate CRCs come from the diagnostic table. The `vermagic` release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded.

[Sources and probe](../references/nx809j-qti-amoled-ecm/SOURCE.md) · [Code](../drivers/qti_amoled_ecm/) · [Audit](../validation/qti_amoled_ecm-candidate.json) · [Functions](../validation/qti_amoled_ecm-function-comparison.json) · [Sections](../validation/qti_amoled_ecm-runtime-comparison.json) · [Test](../validation/qti_amoled_ecm-host-test.txt) · [Certificate](../certificates/coding-br-qti_amoled_ecm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_amoled_ecm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh qti_amoled_ecm
~~~
