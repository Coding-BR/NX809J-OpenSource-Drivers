# wsa884x_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wsa884x_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte NX809J reproduziu 95/95 CRCs, 61/61 funções e 3/3 exportações. As seções e relocações comparadas coincidem após normalização do preenchimento de objetos somente leitura. O módulo controla o amplificador de áudio wsa884x via SoundWire.

Doze verificações simuladas cobrem os limites de leitura de registradores. O cabeçalho de debugfs veio do Android MSM. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento do amplificador permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-wsa884x/SOURCE.md) · [Código](../drivers/wsa884x_dlkm/) · [Auditoria](../validation/wsa884x_dlkm-candidate.json) · [Funções](../validation/wsa884x_dlkm-function-comparison.json) · [Seções](../validation/wsa884x_dlkm-runtime-comparison.json) · [Teste](../validation/wsa884x_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-wsa884x_dlkm.pem).

## English

**Offline candidate.** NX809J source reproduced 95/95 CRCs, 61/61 functions and 3/3 exports. Compared sections and relocations match after normalization of read-only object padding. The module controls the wsa884x audio amplifier over SoundWire.

Twelve simulated checks cover register read boundaries. The debugfs header came from Android MSM. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and amplifier behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-wsa884x/SOURCE.md) · [Code](../drivers/wsa884x_dlkm/) · [Audit](../validation/wsa884x_dlkm-candidate.json) · [Functions](../validation/wsa884x_dlkm-function-comparison.json) · [Sections](../validation/wsa884x_dlkm-runtime-comparison.json) · [Test](../validation/wsa884x_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-wsa884x_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wsa884x_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh wsa884x_dlkm
~~~
