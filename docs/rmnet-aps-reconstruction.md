# rmnet_aps · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rmnet_aps-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 61/61 CRCs, 27/27 funções e 0/0 exportações. As seções e relocações comparadas coincidem.

24 verificações simuladas de prioridade. Seleção de prioridade e sinalizadores LLC/LLB. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica e o prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/oneplus-sm8850-rmnet-aps/SOURCE.md) · [Código](../drivers/rmnet_aps/) · [Auditoria](../validation/rmnet_aps-candidate.json) · [Funções](../validation/rmnet_aps-function-comparison.json) · [Seções](../validation/rmnet_aps-runtime-comparison.json) · [Teste](../validation/rmnet_aps-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_aps.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 61/61 CRCs, 27/27 functions and 0/0 exports. Compared sections and relocations match.

24 simulated priority checks. Priority and LLC/LLB flag selection. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table and the vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/oneplus-sm8850-rmnet-aps/SOURCE.md) · [Code](../drivers/rmnet_aps/) · [Audit](../validation/rmnet_aps-candidate.json) · [Functions](../validation/rmnet_aps-function-comparison.json) · [Sections](../validation/rmnet_aps-runtime-comparison.json) · [Test](../validation/rmnet_aps-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_aps.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_aps.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_aps
~~~
