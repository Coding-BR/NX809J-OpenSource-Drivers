# wcd938x_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wcd938x_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte NX809J reproduziu 103/103 CRCs, 116/116 funções e 16/16 exportações. As relocações coincidem após mapear dois intervalos anônimos de dados somente leitura. Os objetos nomeados e os intervalos foram comparados byte a byte. O preenchimento restante foi verificado como zero.

O módulo reúne controle de áudio e detecção de acessórios. Foram realizadas 8 verificações simuladas de seleção de frequência. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-wcd938x/SOURCE.md) · [Código](../drivers/wcd938x_dlkm/) · [Mapa](../drivers/wcd938x_dlkm/anonymous-rodata.json) · [Auditoria](../validation/wcd938x_dlkm-candidate.json) · [Funções](../validation/wcd938x_dlkm-function-comparison.json) · [Seções](../validation/wcd938x_dlkm-runtime-comparison.json) · [Teste](../validation/wcd938x_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-wcd938x_dlkm.pem).

## English

**Offline candidate.** NX809J source reproduced 103/103 CRCs, 116/116 functions and 16 exports. Relocations match after mapping two anonymous read-only data ranges. Named objects and ranges were compared byte for byte. Remaining padding was verified as zero.

The module combines audio control and accessory detection. The host ran 8 simulated frequency selection checks. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-wcd938x/SOURCE.md) · [Code](../drivers/wcd938x_dlkm/) · [Map](../drivers/wcd938x_dlkm/anonymous-rodata.json) · [Audit](../validation/wcd938x_dlkm-candidate.json) · [Functions](../validation/wcd938x_dlkm-function-comparison.json) · [Sections](../validation/wcd938x_dlkm-runtime-comparison.json) · [Test](../validation/wcd938x_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-wcd938x_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wcd938x_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh wcd938x_dlkm
~~~
