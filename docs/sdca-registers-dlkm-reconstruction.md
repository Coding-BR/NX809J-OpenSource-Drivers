# sdca_registers_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](sdca-registers-dlkm-device-trial.md)

## Português

**Candidato offline.** O módulo de interface de depuração dos registradores SDCA apresentou 18/18 entradas de versão, 8/8 funções com bytes iguais e 2/2 exportações. As seções e relocações selecionadas coincidem. A escrita de endereço foi simulada com entradas válidas, inválidas e falhas de cópia.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-sdca-registers/SOURCE.md) · [Código](../drivers/sdca_registers_dlkm/) · [Auditoria](../validation/sdca-registers-dlkm-candidate.json) · [Funções](../validation/sdca-registers-dlkm-function-comparison.json) · [Seções](../validation/sdca-registers-dlkm-runtime-comparison.json) · [Teste](../validation/sdca-registers-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-sdca-registers-dlkm.pem).

## English

**Offline candidate.** The SDCA register debug interface matched 18/18 version entries, 8/8 function byte sequences and 2/2 exports. Selected sections and relocations match. Address writes were simulated with valid and invalid input and copy failures.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-sdca-registers/SOURCE.md) · [Code](../drivers/sdca_registers_dlkm/) · [Audit](../validation/sdca-registers-dlkm-candidate.json) · [Functions](../validation/sdca-registers-dlkm-function-comparison.json) · [Sections](../validation/sdca-registers-dlkm-runtime-comparison.json) · [Test](../validation/sdca-registers-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-sdca-registers-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/sdca_registers_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh sdca_registers_dlkm
~~~
