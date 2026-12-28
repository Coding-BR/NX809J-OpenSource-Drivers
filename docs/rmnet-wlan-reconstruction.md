# rmnet_wlan · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rmnet_wlan-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 70/70 CRCs, 69/69 funções e 0/0 exportações. As seções e relocações comparadas coincidem.

8 verificações simuladas de fragmentos. Comparação de identificadores e endereços IPv4 e IPv6 de fragmentos. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica e o prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/oneplus-sm8850-rmnet-wlan/SOURCE.md) · [Código](../drivers/rmnet_wlan/) · [Auditoria](../validation/rmnet_wlan-candidate.json) · [Funções](../validation/rmnet_wlan-function-comparison.json) · [Seções](../validation/rmnet_wlan-runtime-comparison.json) · [Teste](../validation/rmnet_wlan-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_wlan.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 70/70 CRCs, 69/69 functions and 0/0 exports. Compared sections and relocations match.

8 simulated fragment checks. Comparison of fragment identifiers and IPv4 and IPv6 addresses. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table and the vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/oneplus-sm8850-rmnet-wlan/SOURCE.md) · [Code](../drivers/rmnet_wlan/) · [Audit](../validation/rmnet_wlan-candidate.json) · [Functions](../validation/rmnet_wlan-function-comparison.json) · [Sections](../validation/rmnet_wlan-runtime-comparison.json) · [Test](../validation/rmnet_wlan-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_wlan.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_wlan.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_wlan
~~~
