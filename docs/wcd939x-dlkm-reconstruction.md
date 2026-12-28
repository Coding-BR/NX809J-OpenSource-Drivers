# wcd939x_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wcd939x_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte NX809J reproduziu 135/135 CRCs, 147/147 funções e 16/16 exportações. O módulo reúne controle de áudio e detecção de acessórios. Foi removida uma chamada adicional de seleção de calibração USBSS ausente no binário original. Os objetos nomeados e dois intervalos anônimos de dados somente leitura foram comparados byte a byte, com relocações e preenchimento verificados.

Foram realizadas 8 verificações simuladas de frequência. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-wcd939x/SOURCE.md) · [Código](../drivers/wcd939x_dlkm/) · [Auditoria](../validation/wcd939x_dlkm-candidate.json) · [Funções](../validation/wcd939x_dlkm-function-comparison.json) · [Seções](../validation/wcd939x_dlkm-runtime-comparison.json) · [Teste](../validation/wcd939x_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-wcd939x_dlkm.pem).

## English

**Offline candidate.** NX809J source reproduced 135/135 CRCs, 147/147 functions and 16 exports. The module combines audio control and accessory detection. An additional USBSS calibration selection call absent from the stock binary was removed. Named objects and two anonymous read-only data ranges were compared byte for byte, with relocations and padding checked.

The host ran 8 simulated frequency checks. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-wcd939x/SOURCE.md) · [Code](../drivers/wcd939x_dlkm/) · [Audit](../validation/wcd939x_dlkm-candidate.json) · [Functions](../validation/wcd939x_dlkm-function-comparison.json) · [Sections](../validation/wcd939x_dlkm-runtime-comparison.json) · [Test](../validation/wcd939x_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-wcd939x_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wcd939x_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh wcd939x_dlkm
~~~
