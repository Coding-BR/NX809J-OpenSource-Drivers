# qti_dynamic_hw_trip · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Validação offline parcial.** O candidato controla limites térmicos por cluster através de um protocolo SCMI de fornecedor. Os 16 CRCs de importação coincidem e não há exportações. Cinco das seis funções têm bytes idênticos. A inicialização ainda apresenta diferenças nas instruções e relocações.

Os 18 cenários ARM64 simulados passaram, incluindo erros de propriedade, alocação, SCMI, registro da zona e leitura e escrita de limites. Os tipos dos callbacks foram inferidos com apoio dos identificadores KCFI. A assinatura local PKCS#7 foi verificada. A aceitação pelo kernel e o comportamento térmico físico continuam sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/nx809j-qti-dynamic-hw-trip/SOURCE.md) · [Código](../drivers/qti_dynamic_hw_trip/) · [Auditoria parcial](../validation/qti-dynamic-hw-trip-candidate.json) · [Revisão estrita](../validation/qti-dynamic-hw-trip-strict-review.json) · [Funções](../validation/qti-dynamic-hw-trip-function-comparison.json) · [Seções](../validation/qti-dynamic-hw-trip-runtime-comparison.json) · [Emulação](../validation/qti-dynamic-hw-trip-emulation.json) · [Certificado](../certificates/coding-br-qti-dynamic-hw-trip.pem) · [Reprodução](../validation/qti-dynamic-hw-trip-reproducibility.json)

## English

**Scoped offline validation.** The candidate controls per-cluster thermal thresholds through a vendor SCMI protocol. All 16 import CRCs match and there are no exports. Five of six functions have identical bytes. Initialization still differs in instructions and relocations.

All 18 simulated ARM64 cases passed, including property, allocation, SCMI, zone registration and threshold read/write errors. Callback types were inferred with the aid of KCFI identifiers. The local PKCS#7 signature was verified. Kernel acceptance and physical thermal behavior remain untested. No module was installed or loaded.

[Sources](../references/nx809j-qti-dynamic-hw-trip/SOURCE.md) · [Code](../drivers/qti_dynamic_hw_trip/) · [Scoped audit](../validation/qti-dynamic-hw-trip-candidate.json) · [Strict review](../validation/qti-dynamic-hw-trip-strict-review.json) · [Functions](../validation/qti-dynamic-hw-trip-function-comparison.json) · [Sections](../validation/qti-dynamic-hw-trip-runtime-comparison.json) · [Emulation](../validation/qti-dynamic-hw-trip-emulation.json) · [Certificate](../certificates/coding-br-qti-dynamic-hw-trip.pem) · [Reproduction](../validation/qti-dynamic-hw-trip-reproducibility.json)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_dynamic_hw_trip.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_dynamic_hw_trip.sh
~~~

Android Clang 12833971, pyelftools e Unicorn / Android Clang 12833971, pyelftools and Unicorn.
