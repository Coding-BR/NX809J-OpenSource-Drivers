# msm-mmrm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-mmrm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 44/44 CRCs de versão, 7/7 exportações e 51/51 funções com bytes iguais. As seções, relocações e 22 objetos de dados nomeados coincidem após normalização da ordem dos dados. Treze verificações simuladas cobrem a conversão de níveis de tensão.

A ordem de ligação foi ajustada à observada no módulo original. O código recebeu metadados Coding-BR. Os cabeçalhos Qualcomm vieram da revisão LineageOS SM8750 e estão identificados nas fontes. As tentativas anteriores SM8650 e SM8750 coincidiram em 35/51 funções cada.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel, a integração dos consumidores e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/oneplus-sm8850-mmrm/SOURCE.md) · [Código](../drivers/msm-mmrm/) · [Auditoria](../validation/msm-mmrm-candidate.json) · [Funções](../validation/msm-mmrm-function-comparison.json) · [Seções](../validation/msm-mmrm-runtime-comparison.json) · [Teste](../validation/msm-mmrm-host-test.txt) · [Certificado](../certificates/coding-br-msm-mmrm.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 44/44 version CRCs, 7/7 exports and 51/51 matching function byte sequences. Sections, relocations and 22 named data objects match after data-order normalization. Thirteen simulated checks cover voltage-level conversion.

Object link order follows the original module. Coding-BR metadata was added. The Qualcomm headers came from the pinned LineageOS SM8750 revision. Earlier SM8650 and SM8750 trials each matched 35/51 functions.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance, consumer integration and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/oneplus-sm8850-mmrm/SOURCE.md) · [Code](../drivers/msm-mmrm/) · [Audit](../validation/msm-mmrm-candidate.json) · [Functions](../validation/msm-mmrm-function-comparison.json) · [Sections](../validation/msm-mmrm-runtime-comparison.json) · [Test](../validation/msm-mmrm-host-test.txt) · [Certificate](../certificates/coding-br-msm-mmrm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm-mmrm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh msm-mmrm
~~~

## Revisão offline adicional / Additional offline review

[Comparação com provedores recompilados / Rebuilt-provider comparison](../validation/msm-mmrm-strict-upgrade-candidate.json). Sem instalação nesta revisão. / No installation in this review.
