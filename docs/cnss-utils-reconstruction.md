# cnss_utils · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](cnss_utils-device-trial.md)

## Português

**Candidato offline.** 35/35 entradas de versão, 21/21 funções com bytes iguais e 16/16 exportações. As seções e relocações selecionadas coincidem após a normalização documentada. Seis verificações simuladas cobrem uma parte do comportamento.

A fonte pública LineageOS SM8750 recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/cnss_utils/) · [Auditoria](../validation/cnss_utils-candidate.json) · [Funções](../validation/cnss_utils-function-comparison.json) · [Seções](../validation/cnss_utils-runtime-comparison.json) · [Teste](../validation/cnss_utils-host-test.txt) · [Certificado](../certificates/coding-br-cnss_utils.pem).

## English

**Offline candidate.** 35/35 version entries, 21/21 matching function byte sequences and 16/16 exports. Selected sections and relocations match after documented normalization. Six simulated checks cover part of the behavior.

Public LineageOS SM8750 source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/lineage-sm8750-module-review/SOURCE.md) · [Code](../drivers/cnss_utils/) · [Audit](../validation/cnss_utils-candidate.json) · [Functions](../validation/cnss_utils-function-comparison.json) · [Sections](../validation/cnss_utils-runtime-comparison.json) · [Test](../validation/cnss_utils-host-test.txt) · [Certificate](../certificates/coding-br-cnss_utils.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/cnss_utils.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh cnss_utils
~~~
