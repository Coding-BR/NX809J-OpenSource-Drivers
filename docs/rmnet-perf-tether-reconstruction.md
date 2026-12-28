# rmnet_perf_tether · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](rmnet_perf_tether-device-trial.md)

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 27/27 CRCs e 12/12 funções com bytes iguais. O módulo não exporta símbolos. As seções e relocações coincidem após mapear dois nomes de símbolos de alocação gerados pelo compilador. Seis verificações simuladas cobrem a manipulação de opções TCP.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel, a integração com rmnet_core e o comportamento de rede permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/oneplus-sm8850-rmnet-tether/SOURCE.md) · [Código](../drivers/rmnet_perf_tether/) · [Auditoria](../validation/rmnet_perf_tether-candidate.json) · [Funções](../validation/rmnet_perf_tether-function-comparison.json) · [Seções](../validation/rmnet_perf_tether-runtime-comparison.json) · [Teste](../validation/rmnet_perf_tether-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_perf_tether.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 27/27 CRCs and 12/12 matching function byte sequences. The module exports no symbols. Sections and relocations match after mapping two compiler-generated allocation symbols. Six simulated checks cover TCP option handling.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance, integration with rmnet_core and network behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/oneplus-sm8850-rmnet-tether/SOURCE.md) · [Code](../drivers/rmnet_perf_tether/) · [Audit](../validation/rmnet_perf_tether-candidate.json) · [Functions](../validation/rmnet_perf_tether-function-comparison.json) · [Sections](../validation/rmnet_perf_tether-runtime-comparison.json) · [Test](../validation/rmnet_perf_tether-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_perf_tether.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_perf_tether.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_perf_tether
~~~
