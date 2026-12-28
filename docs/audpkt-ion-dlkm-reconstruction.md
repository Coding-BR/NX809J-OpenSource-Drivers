# audpkt_ion_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](audpkt_ion_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte NX809J reproduziu 42/42 CRCs, 18/18 funções e 3/3 exportações. O módulo gerencia mapeamentos de memória de áudio e a associação de identificadores. O include não utilizado de msm_ion.h foi removido e o cabeçalho secure_buffer.h veio do Android MSM.

Foram realizadas 9 verificações simuladas de consulta de DMA. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-audpkt-ion/SOURCE.md) · [Código](../drivers/audpkt_ion_dlkm/) · [Auditoria](../validation/audpkt_ion_dlkm-candidate.json) · [Funções](../validation/audpkt_ion_dlkm-function-comparison.json) · [Seções](../validation/audpkt_ion_dlkm-runtime-comparison.json) · [Teste](../validation/audpkt_ion_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-audpkt_ion_dlkm.pem).

## English

**Offline candidate.** NX809J source reproduced 42/42 CRCs, 18/18 functions and 3 exports. The module manages audio memory mappings and handle associations. The unused msm_ion.h include was removed and secure_buffer.h came from Android MSM.

The host ran 9 simulated DMA lookup checks. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-audpkt-ion/SOURCE.md) · [Code](../drivers/audpkt_ion_dlkm/) · [Audit](../validation/audpkt_ion_dlkm-candidate.json) · [Functions](../validation/audpkt_ion_dlkm-function-comparison.json) · [Sections](../validation/audpkt_ion_dlkm-runtime-comparison.json) · [Test](../validation/audpkt_ion_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-audpkt_ion_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/audpkt_ion_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh audpkt_ion_dlkm
~~~
