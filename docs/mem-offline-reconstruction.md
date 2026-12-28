# mem-offline · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](mem-offline-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** 46/46 entradas de versão, 21/21 funções com bytes iguais e seções e relocações normalizadas coincidentes. O certificado Coding-B e a assinatura PKCS#7 foram verificados localmente. Oito verificações simuladas cobrem a seleção de segmentos e a máscara de blocos.

O driver participa da transição de blocos de memória e comunica mudanças ao serviço QMP. A fonte pública recebeu uma adaptação para remover o temporizador ausente no original. A configuração QMP foi habilitada no build. Um número de linha de metadados de alocação difere. Os CRCs importados vieram da tabela diagnóstica e o prefixo de release de `vermagic` difere. Aceitação pelo kernel e comportamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes e alterações](../references/nx809j-mem-offline/SOURCE.md) · [Código](../drivers/mem-offline/) · [Auditoria](../validation/mem-offline-candidate.json) · [Funções](../validation/mem-offline-function-comparison.json) · [Seções](../validation/mem-offline-runtime-comparison.json) · [Teste](../validation/mem-offline-host-test.txt) · [Certificado](../certificates/coding-br-mem-offline.pem).

## English

**Offline comparison passed.** 46/46 version entries, 21/21 matching function byte sequences and matching normalized sections and relocations. The Coding-BR certificate and PKCS#7 signature were verified locally. Eight simulated checks cover segment selection and block masks.

The driver participates in memory-block transitions and communicates changes to QMP. The public source was adapted to remove the timer absent from the original. QMP was enabled for the build. One allocation-tag source line differs. Import CRCs came from the diagnostic table and the `vermagic` release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources and changes](../references/nx809j-mem-offline/SOURCE.md) · [Code](../drivers/mem-offline/) · [Audit](../validation/mem-offline-candidate.json) · [Functions](../validation/mem-offline-function-comparison.json) · [Sections](../validation/mem-offline-runtime-comparison.json) · [Test](../validation/mem-offline-host-test.txt) · [Certificate](../certificates/coding-br-mem-offline.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/mem-offline.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh mem-offline
~~~
