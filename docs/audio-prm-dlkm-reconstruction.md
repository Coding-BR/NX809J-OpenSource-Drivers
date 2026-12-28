# audio_prm_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](audio_prm_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte do pacote NX809J reproduziu 26/26 CRCs, 14/14 funções e 5/5 exportações. As seções e relocações comparadas coincidem. O módulo encaminha solicitações de recursos de energia e relógio para o processador de áudio.

Seis verificações simuladas cobrem a seleção de controle de suspensão e o estado de registro. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e a comunicação com o DSP permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-audio-prm/SOURCE.md) · [Código](../drivers/audio_prm_dlkm/) · [Auditoria](../validation/audio_prm_dlkm-candidate.json) · [Funções](../validation/audio_prm_dlkm-function-comparison.json) · [Seções](../validation/audio_prm_dlkm-runtime-comparison.json) · [Teste](../validation/audio_prm_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-audio_prm_dlkm.pem).

## English

**Offline candidate.** NX809J package source reproduced 26/26 CRCs, 14/14 functions and 5/5 exports. Compared sections and relocations match. The module forwards power and clock resource requests to the audio processor.

Six simulated checks cover sleep control selection and logging state. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and DSP communication remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-audio-prm/SOURCE.md) · [Code](../drivers/audio_prm_dlkm/) · [Audit](../validation/audio_prm_dlkm-candidate.json) · [Functions](../validation/audio_prm_dlkm-function-comparison.json) · [Sections](../validation/audio_prm_dlkm-runtime-comparison.json) · [Test](../validation/audio_prm_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-audio_prm_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/audio_prm_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh audio_prm_dlkm
~~~
