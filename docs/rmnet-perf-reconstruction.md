# rmnet_perf · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](rmnet_perf-device-trial.md)

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 66/66 CRCs, 48/48 funções e 0/0 exportações. As seções e relocações comparadas coincidem. O mapa de símbolos gerados pelo compilador foi conferido por conteúdo e estrutura.

6 verificações simuladas de portas quic. Classificação de portas UDP usadas pelo código para QUIC. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica e o prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. Nada foi instalado ou carregado.

[Fontes](../references/oneplus-sm8850-rmnet-perf/SOURCE.md) · [Código](../drivers/rmnet_perf/) · [Auditoria](../validation/rmnet_perf-candidate.json) · [Funções](../validation/rmnet_perf-function-comparison.json) · [Seções](../validation/rmnet_perf-runtime-comparison.json) · [Teste](../validation/rmnet_perf-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_perf.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 66/66 CRCs, 48/48 functions and 0/0 exports. Compared sections and relocations match. Compiler-generated symbol aliases were checked for content and structure.

6 simulated quic port checks. Classification of UDP ports used by the code for QUIC. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table and the vermagic release prefix differs. Kernel acceptance and device behavior remain untested. Nothing was installed or loaded.

[Sources](../references/oneplus-sm8850-rmnet-perf/SOURCE.md) · [Code](../drivers/rmnet_perf/) · [Audit](../validation/rmnet_perf-candidate.json) · [Functions](../validation/rmnet_perf-function-comparison.json) · [Sections](../validation/rmnet_perf-runtime-comparison.json) · [Test](../validation/rmnet_perf-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_perf.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_perf.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_perf
~~~
