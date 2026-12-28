# gpr_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](gpr_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 51/51 CRCs, 23/23 funções e 8/8 exportações. As seções e relocações comparadas coincidem. O módulo implementa o barramento GPR para comunicação com processadores remotos de áudio.

A compilação habilitou `CONFIG_MSM_QDSP6_NOTIFIER` e `CONFIG_SND_EVENT`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e a comunicação com o DSP permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/oneplus-sm8850-gpr/SOURCE.md) · [Código](../drivers/gpr_dlkm/) · [Auditoria](../validation/gpr_dlkm-candidate.json) · [Funções](../validation/gpr_dlkm-function-comparison.json) · [Seções](../validation/gpr_dlkm-runtime-comparison.json) · [Teste](../validation/gpr_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-gpr_dlkm.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 51/51 CRCs, 23/23 functions and 8/8 exports. Compared sections and relocations match. The module implements the GPR bus for communication with remote audio processors.

The build enabled `CONFIG_MSM_QDSP6_NOTIFIER` and `CONFIG_SND_EVENT`. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and DSP communication remain untested. The offline assessment predates the device trial.

[Sources](../references/oneplus-sm8850-gpr/SOURCE.md) · [Code](../drivers/gpr_dlkm/) · [Audit](../validation/gpr_dlkm-candidate.json) · [Functions](../validation/gpr_dlkm-function-comparison.json) · [Sections](../validation/gpr_dlkm-runtime-comparison.json) · [Test](../validation/gpr_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-gpr_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gpr_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh gpr_dlkm
~~~
