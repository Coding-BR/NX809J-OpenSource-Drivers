# q6_notifier_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](q6_notifier_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte do pacote NX809J reproduziu 32/32 CRCs, 14/14 funções e 5/5 exportações. As seções e relocações comparadas coincidem. Notificações de estado SSR e PDR para clientes de áudio.

Foram realizadas 7 verificações simuladas de roteamento. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-q6-notifier/SOURCE.md) · [Código](../drivers/q6_notifier_dlkm/) · [Auditoria](../validation/q6_notifier_dlkm-candidate.json) · [Funções](../validation/q6_notifier_dlkm-function-comparison.json) · [Seções](../validation/q6_notifier_dlkm-runtime-comparison.json) · [Teste](../validation/q6_notifier_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-q6_notifier_dlkm.pem).

## English

**Offline candidate.** NX809J package source reproduced 32/32 CRCs, 14/14 functions and 5/5 exports. Compared sections and relocations match. SSR and PDR state notifications for audio clients.

The host ran 7 simulated routing checks. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-q6-notifier/SOURCE.md) · [Code](../drivers/q6_notifier_dlkm/) · [Audit](../validation/q6_notifier_dlkm-candidate.json) · [Functions](../validation/q6_notifier_dlkm-function-comparison.json) · [Sections](../validation/q6_notifier_dlkm-runtime-comparison.json) · [Test](../validation/q6_notifier_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-q6_notifier_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/q6_notifier_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh q6_notifier_dlkm
~~~
