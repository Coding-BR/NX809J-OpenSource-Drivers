# qrng_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qrng-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo de interface de números aleatórios Qualcomm apresentou 44/44 entradas de versão, 13/13 funções com bytes iguais e 0/0 exportações. As seções e relocações selecionadas coincidem. O mapa normaliza um contador de chave gerado pelo compilador. Três verificações simuladas cobrem leitura, suspensão e reset. A qualidade da entropia permanece sem teste.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-qrng/SOURCE.md) · [Código](../drivers/qrng_dlkm/) · [Auditoria](../validation/qrng-dlkm-candidate.json) · [Funções](../validation/qrng-dlkm-function-comparison.json) · [Seções](../validation/qrng-dlkm-runtime-comparison.json) · [Teste](../validation/qrng-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-qrng-dlkm.pem).

## English

**Offline candidate.** The Qualcomm random-number interface matched 44/44 version entries, 13/13 function byte sequences and 0/0 exports. Selected sections and relocations match after normalizing compiler-generated symbols. Three simulated checks cover reads, suspension and reset. Entropy quality remains untested.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-qrng/SOURCE.md) · [Code](../drivers/qrng_dlkm/) · [Audit](../validation/qrng-dlkm-candidate.json) · [Functions](../validation/qrng-dlkm-function-comparison.json) · [Sections](../validation/qrng-dlkm-runtime-comparison.json) · [Test](../validation/qrng-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-qrng-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qrng_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_secure_offline.sh qrng_dlkm
~~~
