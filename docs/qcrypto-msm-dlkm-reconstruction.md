# qcrypto-msm_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcrypto-msm-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo de motor criptográfico Qualcomm apresentou 89/89 entradas de versão, 130/130 funções com bytes iguais e 12/12 exportações. As seções e relocações selecionadas coincidem. O mapa normaliza contadores e símbolos gerados pelo compilador. 17 verificações simuladas cobrem conversão de bytes e palavras. A operação criptográfica no hardware permanece sem teste.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-qcrypto/SOURCE.md) · [Código](../drivers/qcrypto-msm_dlkm/) · [Auditoria](../validation/qcrypto-msm-dlkm-candidate.json) · [Funções](../validation/qcrypto-msm-dlkm-function-comparison.json) · [Seções](../validation/qcrypto-msm-dlkm-runtime-comparison.json) · [Teste](../validation/qcrypto-msm-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-qcrypto-msm-dlkm.pem).

## English

**Offline candidate.** The Qualcomm crypto engine matched 89/89 version entries, 130/130 function byte sequences and 12/12 exports. Selected sections and relocations match after normalizing compiler-generated symbols. 17 simulated checks cover byte and word conversion. Hardware cryptographic operations remain untested.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-qcrypto/SOURCE.md) · [Code](../drivers/qcrypto-msm_dlkm/) · [Audit](../validation/qcrypto-msm-dlkm-candidate.json) · [Functions](../validation/qcrypto-msm-dlkm-function-comparison.json) · [Sections](../validation/qcrypto-msm-dlkm-runtime-comparison.json) · [Test](../validation/qcrypto-msm-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-qcrypto-msm-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcrypto-msm_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_secure_offline.sh qcrypto-msm_dlkm
~~~
