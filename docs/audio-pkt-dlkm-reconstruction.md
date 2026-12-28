# audio_pkt_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](audio_pkt_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte do pacote NX809J reproduziu 53/53 CRCs, 17/17 funções e 0 exportações. As seções e relocações comparadas coincidem. O módulo oferece a interface de pacotes de áudio para o processador de sinais.

Quatro verificações simuladas cobrem a consulta e atualização de identificadores. O cabeçalho de áudio teve um include não utilizado removido e o cabeçalho de logging IPC veio do Android MSM. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e a comunicação com o DSP permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-audio-pkt/SOURCE.md) · [Código](../drivers/audio_pkt_dlkm/) · [Auditoria](../validation/audio_pkt_dlkm-candidate.json) · [Funções](../validation/audio_pkt_dlkm-function-comparison.json) · [Seções](../validation/audio_pkt_dlkm-runtime-comparison.json) · [Teste](../validation/audio_pkt_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-audio_pkt_dlkm.pem).

## English

**Offline candidate.** NX809J package source reproduced 53/53 CRCs, 17/17 functions and 0 exports. Compared sections and relocations match. The module provides the audio packet interface to the signal processor.

Four simulated checks cover handle lookup and updates. An unused audio header include was removed and the IPC logging header came from Android MSM. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and DSP communication remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-audio-pkt/SOURCE.md) · [Code](../drivers/audio_pkt_dlkm/) · [Audit](../validation/audio_pkt_dlkm-candidate.json) · [Functions](../validation/audio_pkt_dlkm-function-comparison.json) · [Sections](../validation/audio_pkt_dlkm-runtime-comparison.json) · [Test](../validation/audio_pkt_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-audio_pkt_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/audio_pkt_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh audio_pkt_dlkm
~~~
