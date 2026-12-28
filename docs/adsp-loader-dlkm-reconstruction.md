# adsp_loader_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](adsp-loader-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O carregador ADSP apresentou 38/38 entradas de versão, 7/7 funções com bytes iguais e 0/0 exportações. As seções e relocações selecionadas coincidem após normalização. Quatro verificações simuladas cobrem o controle de carregamento. Nenhuma reinicialização do DSP foi executada.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-adsp-loader/SOURCE.md) · [Código](../drivers/adsp_loader_dlkm/) · [Auditoria](../validation/adsp-loader-dlkm-candidate.json) · [Funções](../validation/adsp-loader-dlkm-function-comparison.json) · [Seções](../validation/adsp-loader-dlkm-runtime-comparison.json) · [Teste](../validation/adsp-loader-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-adsp-loader-dlkm.pem).

## English

**Offline candidate.** The ADSP loader matched 38/38 version entries, 7/7 function byte sequences and 0/0 exports. Selected sections and relocations match after normalization. Four simulated checks cover the loading control. No DSP restart was performed.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-adsp-loader/SOURCE.md) · [Code](../drivers/adsp_loader_dlkm/) · [Audit](../validation/adsp-loader-dlkm-candidate.json) · [Functions](../validation/adsp-loader-dlkm-function-comparison.json) · [Sections](../validation/adsp-loader-dlkm-runtime-comparison.json) · [Test](../validation/adsp-loader-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-adsp-loader-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \\
STOCK=/path/adsp_loader_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \\
bash tools/build_vendor_offline.sh adsp_loader_dlkm
~~~
