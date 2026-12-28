# wlan_firmware_service · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wlan_firmware_service-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A comparação encontrou 4/4 entradas de versão, 123/123 exportações e 1/1 função com bytes iguais. Os 145 objetos de dados nomeados e as relocações selecionadas coincidem após normalização da ordem. Quatro verificações locais conferem as tabelas QMI adaptadas.

A fonte pública LineageOS SM8750 continha cinco descritores adicionais e TLVs finais adicionais em quatro tabelas. A adaptação removeu esses elementos conforme a comparação com o módulo NX809J. As constantes de comprimento máximo dos cabeçalhos foram preservadas e ainda não foram confirmadas como as constantes originais.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/lineage-sm8750-wlan-firmware/SOURCE.md) · [Código](../drivers/wlan_firmware_service/) · [Adaptação](../tools/adapt_wlan_firmware.py) · [Auditoria](../validation/wlan_firmware_service-candidate.json) · [Funções](../validation/wlan_firmware_service-function-comparison.json) · [Seções](../validation/wlan_firmware_service-runtime-comparison.json) · [Teste](../validation/wlan_firmware_service-host-test.txt) · [Certificado](../certificates/coding-br-wlan_firmware_service.pem).

## English

**Offline candidate.** Comparison found 4/4 version entries, 123/123 exports and 1/1 matching function byte sequence. The 145 named data objects and selected relocations match after order normalization. Four local checks cover the adapted QMI tables.

Public LineageOS SM8750 source contained five additional descriptors and extra trailing TLVs in four tables. The adaptation removed those elements based on comparison with the NX809J module. Header maximum-length constants remain unchanged and have yet to be confirmed as the original constants.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/lineage-sm8750-wlan-firmware/SOURCE.md) · [Code](../drivers/wlan_firmware_service/) · [Adaptation](../tools/adapt_wlan_firmware.py) · [Audit](../validation/wlan_firmware_service-candidate.json) · [Functions](../validation/wlan_firmware_service-function-comparison.json) · [Sections](../validation/wlan_firmware_service-runtime-comparison.json) · [Test](../validation/wlan_firmware_service-host-test.txt) · [Certificate](../certificates/coding-br-wlan_firmware_service.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wlan_firmware_service.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh wlan_firmware_service
~~~
