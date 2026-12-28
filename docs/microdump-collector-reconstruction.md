# microdump_collector · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](microdump-collector-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 4/4 funções e os 14/14 CRCs de importação coincidem. As seções e relocações comparadas coincidem após normalização da ordem dos objetos e das linhas de alocação. Não há exportações. A assinatura PKCS#7 local foi verificada.

Quinze cenários ARM64 simulados cobriram registro, falhas, notificação de queda, leitura de SMEM e chamada de `qcom_dump`. O teste conferiu a ordem, os tamanhos e os endereços sintéticos dos segmentos e a restauração de `start_qcomdump`. A estrutura de 40 bytes da fonte tem campos `node`, `da`, `va` e `size` nos offsets 0, 16, 24 e 32. O módulo original `qcom_ramdump` lê os offsets 24 e 32 em seu caminho de cópia. O indicador de queda aparece no offset 8 da notificação em ambos os módulos comparados.

O código preserva a rotina de saída original, que desregistra o notificador e libera os dados. A retirada do driver de plataforma não foi demonstrada. Esse ciclo de vida merece revisão antes de qualquer uso real. O teste não cobre uma queda real do modem, a aceitação pelo kernel ou a gravação de dados. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/nx809j-microdump-collector/SOURCE.md) · [Código](../drivers/microdump_collector/) · [Auditoria](../validation/microdump-collector-candidate.json) · [Funções](../validation/microdump-collector-function-comparison.json) · [Seções](../validation/microdump-collector-runtime-comparison.json) · [Emulação](../validation/microdump-collector-emulation.json) · [Certificado](../certificates/coding-br-microdump-collector.pem)

## English

**Offline comparison passed.** All 4/4 functions and 14/14 import CRCs match. Compared sections and relocations match after normalization of object order and allocation source lines. There are no exports. The local PKCS#7 signature was verified.

Fifteen ARM64 simulated scenarios covered registration, failures, crash notification, SMEM reads and `qcom_dump`. Tests checked segment order, sizes, synthetic addresses and the reset of `start_qcomdump`. The public 40-byte structure has `node`, `da`, `va` and `size` at offsets 0, 16, 24 and 32. The stock `qcom_ramdump` module reads offsets 24 and 32 in its copy path. The crash indicator is at offset 8 in the notification in both compared modules.

The candidate preserves the original exit routine, which unregisters the notifier and frees its data. Platform-driver unregistration was not demonstrated. Review this lifecycle before real use. A physical modem crash, kernel acceptance and actual dump writing remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-microdump-collector/SOURCE.md) · [Code](../drivers/microdump_collector/) · [Audit](../validation/microdump-collector-candidate.json) · [Functions](../validation/microdump-collector-function-comparison.json) · [Sections](../validation/microdump-collector-runtime-comparison.json) · [Emulation](../validation/microdump-collector-emulation.json) · [Certificate](../certificates/coding-br-microdump-collector.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/microdump_collector.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_microdump_collector.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
