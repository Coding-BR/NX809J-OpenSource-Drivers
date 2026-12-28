# nvmem_qfprom · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](nvmem_qfprom-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** 45/45 entradas de versão, 9/9 funções com bytes iguais e seções e relocações normalizadas coincidentes. A assinatura PKCS#7 foi verificada localmente. Quatro testes simulados cobrem leitura alinhada, seleção da região e falha de alocação.

O driver expõe dados QFPROM pela interface NVMEM e contém caminhos de escrita de fusíveis. O patch público de leitura alinhada resolveu a divergência. As tabelas de exclusão foram recuperadas do módulo original local e conferidas na comparação das seções. O [registro de fontes](../references/nx809j-nvmem-qfprom/SOURCE.md) descreve a origem e os limites.

Os CRCs importados foram fornecidos pela tabela diagnóstica. O prefixo de release de `vermagic` difere. A aceitação pelo kernel e o funcionamento físico continuam sem teste. Nenhum módulo foi instalado ou carregado e nenhum fusível foi acessado.

[Auditoria](../validation/nvmem_qfprom-candidate.json) · [Funções](../validation/nvmem_qfprom-function-comparison.json) · [Seções](../validation/nvmem_qfprom-runtime-comparison.json) · [Teste](../validation/nvmem_qfprom-host-test.txt) · [Código](../drivers/nvmem_qfprom/) · [Certificado](../certificates/coding-br-nvmem_qfprom.pem).

## English

**Offline comparison passed.** 45/45 version entries, 9/9 matching function byte sequences and matching normalized sections and relocations. The PKCS#7 signature was verified locally. Four simulated checks cover aligned reads, region selection and allocation failure.

The driver exposes QFPROM data through NVMEM and contains fuse-writing paths. The public aligned-read patch resolved the mismatch. Keepout tables were recovered from the local original module and checked in the section comparison. The [source record](../references/nx809j-nvmem-qfprom/SOURCE.md) describes their origin and limits.

Import CRCs came from the diagnostic table. The `vermagic` release prefix differs. Kernel acceptance and physical behavior remain untested. No module was installed or loaded and no fuses were accessed.

[Audit](../validation/nvmem_qfprom-candidate.json) · [Functions](../validation/nvmem_qfprom-function-comparison.json) · [Sections](../validation/nvmem_qfprom-runtime-comparison.json) · [Test](../validation/nvmem_qfprom-host-test.txt) · [Code](../drivers/nvmem_qfprom/) · [Certificate](../certificates/coding-br-nvmem_qfprom.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/nvmem_qfprom.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh nvmem_qfprom
~~~
