# rmnet_shs · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rmnet_shs-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 138/138 CRCs, 144/144 funções e 0/0 exportações. As seções e relocações comparadas coincidem.

2304 verificações simuladas de máscaras de cpu. Seleção de índice e contagem em máscaras de oito CPUs. A compilação habilitou CONFIG_SCHED_WALT e usou o cabeçalho OnePlus registrado nas fontes. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica e o prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/oneplus-sm8850-rmnet-shs/SOURCE.md) · [Código](../drivers/rmnet_shs/) · [Auditoria](../validation/rmnet_shs-candidate.json) · [Funções](../validation/rmnet_shs-function-comparison.json) · [Seções](../validation/rmnet_shs-runtime-comparison.json) · [Teste](../validation/rmnet_shs-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_shs.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 138/138 CRCs, 144/144 functions and 0/0 exports. Compared sections and relocations match.

2304 simulated cpu mask checks. Index selection and population count for eight-CPU masks. The build enabled CONFIG_SCHED_WALT and used the OnePlus header recorded in the sources. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table and the vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/oneplus-sm8850-rmnet-shs/SOURCE.md) · [Code](../drivers/rmnet_shs/) · [Audit](../validation/rmnet_shs-candidate.json) · [Functions](../validation/rmnet_shs-function-comparison.json) · [Sections](../validation/rmnet_shs-runtime-comparison.json) · [Test](../validation/rmnet_shs-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_shs.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_shs.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_shs
~~~
