# rmnet_mem · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rmnet_mem-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte OnePlus SM8850 reproduziu 45/45 CRCs, 34/34 funções e 10/10 exportações. As seções e relocações comparadas coincidem.

7 verificações simuladas de memória. Consulta de tamanho dos pools e tratamento de índices inválidos. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica e o prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/oneplus-sm8850-rmnet-mem/SOURCE.md) · [Código](../drivers/rmnet_mem/) · [Auditoria](../validation/rmnet_mem-candidate.json) · [Funções](../validation/rmnet_mem-function-comparison.json) · [Seções](../validation/rmnet_mem-runtime-comparison.json) · [Teste](../validation/rmnet_mem-host-test.txt) · [Certificado](../certificates/coding-br-rmnet_mem.pem).

## English

**Offline candidate.** OnePlus SM8850 source reproduced 45/45 CRCs, 34/34 functions and 10/10 exports. Compared sections and relocations match.

7 simulated memory checks. Pool size lookup and invalid index handling. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table and the vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/oneplus-sm8850-rmnet-mem/SOURCE.md) · [Code](../drivers/rmnet_mem/) · [Audit](../validation/rmnet_mem-candidate.json) · [Functions](../validation/rmnet_mem-function-comparison.json) · [Sections](../validation/rmnet_mem-runtime-comparison.json) · [Test](../validation/rmnet_mem-host-test.txt) · [Certificate](../certificates/coding-br-rmnet_mem.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_mem.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh rmnet_mem
~~~
