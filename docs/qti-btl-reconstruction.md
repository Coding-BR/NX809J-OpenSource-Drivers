# qti_btl · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-btl-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O driver registra temperaturas da bateria por meio de NVMEM e expõe atributos hwmon. As 14/14 funções, 17/17 CRCs de importação e seções e relocações normalizadas coincidem com o módulo original. Nenhuma exportação foi encontrada. A assinatura local Coding-BR PKCS#7 foi verificada.

A dependência hwmon coincide. O CRC de devm_hwmon_device_register_with_groups coincide com o provedor hwmon reconstruído e comparado offline. O binário original do provedor permanece indisponível. Os testes no computador exercitam as tabelas de 10k e 100k, conversões e limites de temperatura. O acesso NVMEM e o comportamento com a bateria real seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qti-btl/SOURCE.md) · [Código](../drivers/qti_btl/) · [Auditoria](../validation/qti-btl-candidate.json) · [Funções](../validation/qti-btl-function-comparison.json) · [Provedor](../validation/qti-btl-provider-abi.json) · [Certificado](../certificates/coding-br-qti-btl.pem)

## English

**Offline comparison passed, with ABI review pending.** The driver logs battery temperatures through NVMEM and exposes hwmon attributes. All 14 functions, 17 import CRCs, and normalized sections and relocations match the original. No exports were found. The local Coding-BR PKCS#7 signature was verified.

The hwmon dependency matches. The CRC of devm_hwmon_device_register_with_groups matches the offline-compared reconstructed hwmon provider. The original provider binary remains unavailable. Host tests exercise the 10k and 100k tables, conversions and temperature limits. NVMEM access and actual battery behavior remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the device.

[Sources](../references/nx809j-qti-btl/SOURCE.md) · [Code](../drivers/qti_btl/) · [Audit](../validation/qti-btl-candidate.json) · [Functions](../validation/qti-btl-function-comparison.json) · [Provider](../validation/qti-btl-provider-abi.json) · [Certificate](../certificates/coding-br-qti-btl.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_btl.ko HWMON_PROVIDER=/path/hwmon.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qti_btl.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qti-btl-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
