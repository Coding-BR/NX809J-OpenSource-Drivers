# q6_pdr_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Pré-verificação / Image preflight](q6-pdr-dlkm-image-preflight.md)

## Português

**Candidato offline.** O módulo de registro de domínio de proteção de áudio apresentou 5/5 entradas de versão, 4/4 funções com bytes iguais e 2/2 exportações. As seções e relocações selecionadas coincidem. O registro e a remoção de domínio foram simulados com IDs válidos e inválidos.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-q6-pdr/SOURCE.md) · [Código](../drivers/q6_pdr_dlkm/) · [Auditoria](../validation/q6-pdr-dlkm-candidate.json) · [Funções](../validation/q6-pdr-dlkm-function-comparison.json) · [Seções](../validation/q6-pdr-dlkm-runtime-comparison.json) · [Teste](../validation/q6-pdr-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-q6-pdr-dlkm.pem).

## English

**Offline candidate.** The audio protection-domain registration matched 5/5 version entries, 4/4 function byte sequences and 2/2 exports. Selected sections and relocations match. Domain registration and removal were simulated with valid and invalid IDs.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-q6-pdr/SOURCE.md) · [Code](../drivers/q6_pdr_dlkm/) · [Audit](../validation/q6-pdr-dlkm-candidate.json) · [Functions](../validation/q6-pdr-dlkm-function-comparison.json) · [Sections](../validation/q6-pdr-dlkm-runtime-comparison.json) · [Test](../validation/q6-pdr-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-q6-pdr-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/q6_pdr_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh q6_pdr_dlkm
~~~
