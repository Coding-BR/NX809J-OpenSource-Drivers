# rmnet_sch · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](rmnet_sch-device-trial.md)

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 9/9 CRCs e 9/9 funções com bytes iguais. As seções e relocações comparadas coincidem. O módulo não exporta símbolos. Doze verificações simuladas cobrem seleção de filas e cotas.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento de rede permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/oneplus-sm8850-rmnet-sch/SOURCE.md) · [Código](../drivers/rmnet_sch/) · [Auditoria](../validation/rmnet_sch-candidate.json) · [Funções](../validation/rmnet_sch-function-comparison.json) · [Seções](../validation/rmnet_sch-runtime-comparison.json) · [Teste](../validation/rmnet_sch-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_sch.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 9/9 CRCs and 9/9 matching function byte sequences. Compared sections and relocations match. The module exports no symbols. Twelve simulated checks cover queue selection and quotas.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and network behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/oneplus-sm8850-rmnet-sch/SOURCE.md) · [Code](../drivers/rmnet_sch/) · [Audit](../validation/rmnet_sch-candidate.json) · [Functions](../validation/rmnet_sch-function-comparison.json) · [Sections](../validation/rmnet_sch-runtime-comparison.json) · [Test](../validation/rmnet_sch-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_sch.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_sch.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_sch
~~~
